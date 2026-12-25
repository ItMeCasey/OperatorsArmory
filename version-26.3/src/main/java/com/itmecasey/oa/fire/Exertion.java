package com.itmecasey.oa.fire;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.Stamina;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;

/** The stamina of every player. */
public final class Exertion {
    private static final StaminaPayload FULL = new StaminaPayload(1, 1, false);
    private static final EquipmentSlot[] CARRIED = {EquipmentSlot.MAINHAND, EquipmentSlot.OFFHAND, EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};

    private static final class Entry {
        final Stamina stamina = new Stamina();
        StaminaPayload sent = FULL;
    }

    private static final Map<UUID, Entry> ALL = new HashMap<>();

    private Exertion() {
    }

    public static void clear() {
        ALL.clear();
    }

    public static void leave(ServerPlayer player) {
        ALL.remove(player.getUUID());
    }

    /** Somebody who comes back from the dead is fresh again. */
    public static void respawn(ServerPlayer player) {
        ALL.remove(player.getUUID());
        BarelyCorePayloads.sendToPlayer(player, FULL);
    }

    private static boolean counts(ServerPlayer player) {
        return OaConfig.stamina.get() && player.isAlive() && !player.hasInfiniteMaterials() && !player.isSpectator();
    }

    public static Stamina of(ServerPlayer player) {
        return ALL.computeIfAbsent(player.getUUID(), id -> new Entry()).stamina;
    }

    /** What is left right now; whoever does not tire has everything. */
    public static StaminaPayload now(ServerPlayer player) {
        Entry entry = counts(player) ? ALL.get(player.getUUID()) : null;
        return entry == null ? FULL : new StaminaPayload(entry.stamina.legs(), entry.stamina.arms(), entry.stamina.winded());
    }

    public static void tick(MinecraftServer server) {
        server.getPlayerList().getPlayers().forEach(Exertion::tick);
    }

    public static void tick(ServerPlayer player) {
        if (!counts(player)) {
            if (ALL.remove(player.getUUID()) != null) {
                BarelyCorePayloads.sendToPlayer(player, FULL);
            }
            return;
        }
        Entry entry = ALL.computeIfAbsent(player.getUUID(), id -> new Entry());
        Stamina stamina = entry.stamina;
        stamina.tick(player.isSprinting() && !player.isPassenger(), held(player), kilograms(player));
        if (stamina.winded() && player.isSprinting() && !player.isPassenger()) {
            player.setSprinting(false);
        }
        StaminaPayload now = new StaminaPayload(stamina.legs(), stamina.arms(), stamina.winded());
        StaminaPayload sent = entry.sent;
        // the last step to full or empty always, the ones between when they can be seen
        if (now.winded() != sent.winded() || changed(now.legs(), sent.legs()) || changed(now.arms(), sent.arms())) {
            entry.sent = now;
            BarelyCorePayloads.sendToPlayer(player, now);
        }
    }

    private static boolean changed(float now, float sent) {
        return now != sent && (now == 0 || now == 1 || Math.abs(now - sent) > .015F);
    }

    /** The share of the effort of holding a gun up to the eye. */
    private static double held(ServerPlayer player) {
        return !Shooters.aiming(player) || !GunItem.isGun(player.getMainHandItem()) || Shooters.rested(player) ? 0 : player.isCrouching() ? .6 : 1;
    }

    /** The guns in the hands and the armor that is worn. */
    private static double kilograms(ServerPlayer player) {
        double all = Carry.weight(player);
        for (EquipmentSlot slot : CARRIED) {
            ItemStack stack = player.getItemBySlot(slot);
            if (GunItem.isGun(stack)) {
                all += GunItem.stats(stack).weight();
            } else if (ArmorItem.isWorn(stack)) {
                all += GunParts.place(GunItem.tree(stack)).stream().mapToDouble(placed -> GunParts.known(placed.part()).stat("weight")).sum();
            }
        }
        return OaConfig.weight.get() ? all : 0;
    }

    public static void jumped(ServerPlayer player) {
        if (counts(player)) {
            of(player).jump(kilograms(player));
        }
    }

    /** The share of its strength a blow that takes this much out of the arms has. */
    static float strike(ServerPlayer player, float cost) {
        return counts(player) ? of(player).strike(cost) : 1;
    }
}
