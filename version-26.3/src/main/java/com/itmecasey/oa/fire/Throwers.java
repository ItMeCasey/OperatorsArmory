package com.itmecasey.oa.fire;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.item.Pouches;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.script.ScriptEvents;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.SwingAnimation;

/** Everybody who has pulled a pin. The fuse only starts when the grenade leaves the hand. */
public final class Throwers {
    /** A quick click still takes this long: the pin has to come out first. */
    public static final int PIN = 6;
    /** From one throw to the next pin. */
    public static final int AGAIN = 12;
    private static final float OVERHAND = 1.25F;
    private static final float UNDERHAND = .6F;

    private static final class Thrower {
        boolean underhand;
        boolean letGo;
        int slot;
        long pulled;
    }

    private static final Map<UUID, Thrower> ALL = new HashMap<>();
    private static final Map<UUID, Long> NEXT = new HashMap<>();

    private Throwers() {
    }

    public static void clear() {
        ALL.clear();
        NEXT.clear();
    }

    public static void leave(ServerPlayer player) {
        putBack(player);
        NEXT.remove(player.getUUID());
    }

    public static boolean pulled(ServerPlayer player) {
        return ALL.containsKey(player.getUUID());
    }

    public static void input(PinPayload input, ServerPlayer player) {
        if (input.act() < 0 || input.act() >= PinPayload.Act.values().length) {
            return;
        }
        PinPayload.Act act = PinPayload.Act.values()[input.act()];
        Thrower thrower = ALL.get(player.getUUID());
        switch (act) {
            case PULL, PULL_UNDERHAND -> {
                if (thrower == null && ready(player)) {
                    thrower = new Thrower();
                    thrower.underhand = act == PinPayload.Act.PULL_UNDERHAND;
                    thrower.slot = player.getInventory().getSelectedSlot();
                    thrower.pulled = player.level().getGameTime();
                    ALL.put(player.getUUID(), thrower);
                    player.getMainHandItem().set(ModContent.PULLED, thrower.underhand);
                    sound(player, "pin", .6F);
                }
            }
            case THROW -> {
                if (thrower != null) {
                    thrower.letGo = true;
                }
            }
            case PUT_BACK -> putBack(player);
        }
    }

    private static boolean ready(ServerPlayer player) {
        return usable(player) && Grenade.of(Rounds.id(player.getMainHandItem())) != null && player.level().getGameTime() >= NEXT.getOrDefault(player.getUUID(), 0L);
    }

    private static boolean usable(ServerPlayer player) {
        return player.isAlive() && !player.isSpectator() && !player.isSleeping();
    }

    private static void putBack(ServerPlayer player) {
        if (ALL.remove(player.getUUID()) == null) {
            return;
        }
        Inventory inventory = player.getInventory();
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            inventory.getItem(i).remove(ModContent.PULLED);
        }
        player.containerMenu.getCarried().remove(ModContent.PULLED);
    }

    public static void tick(MinecraftServer server) {
        if (!ALL.isEmpty()) {
            server.getPlayerList().getPlayers().forEach(Throwers::tick);
        }
    }

    public static void tick(ServerPlayer player) {
        Thrower thrower = ALL.get(player.getUUID());
        if (thrower != null) {
            if (!usable(player) || player.getInventory().getSelectedSlot() != thrower.slot || !player.getMainHandItem().has(ModContent.PULLED)
                    || Grenade.of(Rounds.id(player.getMainHandItem())) == null) {
                putBack(player);
            } else if (thrower.letGo && player.level().getGameTime() - thrower.pulled >= PIN) {
                launch(player, thrower);
            }
        }
    }

    private static void launch(ServerPlayer player, Thrower thrower) {
        ServerLevel level = player.level();
        ItemStack held = player.getMainHandItem();
        putBack(player);
        String id = Rounds.id(held);
        ThrownGrenade grenade = new ThrownGrenade(level, player, held.copyWithCount(1));
        grenade.setPos(player.getX(), player.getEyeY() - (thrower.underhand ? .55 : .15), player.getZ());
        // a toss from below goes up a little, or it would land at the player's feet
        grenade.shootFromRotation(player, player.getXRot(), player.getYRot(), thrower.underhand ? -14 : -4, (thrower.underhand ? UNDERHAND : OVERHAND) * Grenade.of(id).speed(), .5F);
        level.addFreshEntity(grenade);
        held.consume(1, player);
        if (held.isEmpty()) {
            int next = Pouches.find(player, stack -> Rounds.id(stack).equals(id));
            if (next >= 0) {
                player.getInventory().setItem(thrower.slot, Pouches.get(player, next));
                Pouches.set(player, next, ItemStack.EMPTY);
            }
        }
        NEXT.put(player.getUUID(), level.getGameTime() + AGAIN);
        player.swing(InteractionHand.MAIN_HAND, SwingAnimation.DEFAULT, false);
        sound(player, "throw", .7F);
        if (ScriptEvents.heard("throw")) {
            ScriptEvents.fire(new ScriptEvents.Event("throw", player.getGameProfile().name(), level.dimension().identifier().toString(), player.getX(), player.getY(), player.getZ(), "", id, "", 0, 0, false));
        }
    }

    private static void sound(ServerPlayer player, String name, float volume) {
        player.level().playSound(null, player, ModContent.sound(name), SoundSource.PLAYERS, volume, .95F + player.getRandom().nextFloat() * .1F);
    }
}
