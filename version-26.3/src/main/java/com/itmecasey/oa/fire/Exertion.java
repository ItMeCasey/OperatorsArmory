package com.itmecasey.oa.fire;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.Effort;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.Stamina;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.Load;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;

/** The stamina of every player. */
public final class Exertion {
    private static final StaminaPayload FULL = StaminaPayload.FULL;
    private static final EquipmentSlot[] CARRIED = {EquipmentSlot.MAINHAND, EquipmentSlot.OFFHAND, EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};

    private static final class Entry {
        final Stamina stamina = new Stamina();
        StaminaPayload sent = FULL;
        long kgTick = Long.MIN_VALUE;
        double kg;
    }

    private static final class Lasting {
        final Effort effort;
        int ticks;

        Lasting(Effort effort, int ticks) {
            this.effort = effort;
            this.ticks = ticks;
        }
    }

    private static final Map<UUID, Entry> ALL = new HashMap<>();
    /** By player, then by the name of what changes it. */
    private static final Map<UUID, Map<String, Lasting>> EFFORTS = new HashMap<>();

    private Exertion() {
    }

    public static void clear() {
        ALL.clear();
        Load.clear();
        EFFORTS.clear();
    }

    public static void leave(ServerPlayer player) {
        Load.leave(player);
        EFFORTS.remove(player.getUUID());
        ALL.remove(player.getUUID());
    }

    /** Somebody who comes back from the dead is fresh again. */
    public static void respawn(ServerPlayer player) {
        EFFORTS.remove(player.getUUID());
        ALL.remove(player.getUUID());
        BarelyCorePayloads.sendToPlayer(player, FULL);
    }

    /** For this many ticks. The same name again replaces what it did before; 0 ticks end it. */
    public static void affect(ServerPlayer player, String name, Effort effort, int ticks) {
        if (ticks > 0) {
            EFFORTS.computeIfAbsent(player.getUUID(), id -> new HashMap<>()).put(name, new Lasting(effort, ticks));
        } else if (EFFORTS.containsKey(player.getUUID())) {
            EFFORTS.get(player.getUUID()).remove(name);
        }
    }

    /** Everything that changes it now, together. */
    public static Effort effort(ServerPlayer player) {
        return EFFORTS.getOrDefault(player.getUUID(), Map.of()).values().stream().map(lasting -> lasting.effort).reduce(Effort.NONE, Effort::and);
    }

    private static void pass(ServerPlayer player) {
        Map<String, Lasting> lasting = EFFORTS.get(player.getUUID());
        if (lasting != null) {
            lasting.values().removeIf(one -> --one.ticks < 0);
            if (lasting.isEmpty()) {
                EFFORTS.remove(player.getUUID());
            }
        }
    }

    private static boolean counts(ServerPlayer player) {
        return OaConfig.stamina.get() && mortal(player);
    }

    private static boolean mortal(ServerPlayer player) {
        return player.isAlive() && !player.hasInfiniteMaterials() && !player.isSpectator();
    }

    public static Stamina of(ServerPlayer player) {
        return ALL.computeIfAbsent(player.getUUID(), id -> new Entry()).stamina;
    }

    /** What is left right now; whoever does not tire has everything. */
    public static StaminaPayload now(ServerPlayer player) {
        Entry entry = counts(player) ? ALL.get(player.getUUID()) : null;
        return entry == null ? FULL : payload(entry.stamina, effort(player));
    }

    private static StaminaPayload payload(Stamina stamina, Effort effort) {
        return new StaminaPayload(stamina.legs(), stamina.arms(), stamina.winded(), effort.sway(), effort.shake());
    }

    public static void tick(MinecraftServer server) {
        server.getPlayerList().getPlayers().forEach(Exertion::tick);
    }

    public static void tick(ServerPlayer player) {
        pass(player);
        if (!mortal(player)) {
            if (ALL.remove(player.getUUID()) != null) {
                BarelyCorePayloads.sendToPlayer(player, FULL);
            }
            return;
        }
        Entry entry = ALL.computeIfAbsent(player.getUUID(), id -> new Entry());
        Stamina stamina = entry.stamina;
        Effort effort = tuned(effort(player));
        double kg = kilograms(player);
        // without stamina nobody tires, and the sights can still be made to move
        if (OaConfig.stamina.get()) {
            stamina.tick(player.isSprinting() && !player.isPassenger(), held(player), kg, effort, OaConfig.carryLightKg.get(), OaConfig.carryHeavyKg.get(), OaConfig.carryMaxKg.get());
        } else {
            stamina = new Stamina();
        }
        boolean tooHeavy = OaConfig.weight.get() && kg >= OaConfig.carryHeavyKg.get();
        if ((stamina.winded() || tooHeavy) && player.isSprinting() && !player.isPassenger()) {
            player.setSprinting(false);
        }
        StaminaPayload now = payload(stamina, effort);
        StaminaPayload sent = entry.sent;
        // the last step to full or empty always, the ones between when they can be seen
        if (now.winded() != sent.winded() || now.sway() != sent.sway() || now.shake() != sent.shake() || changed(now.legs(), sent.legs()) || changed(now.arms(), sent.arms())) {
            entry.sent = now;
            BarelyCorePayloads.sendToPlayer(player, now);
        }
    }

    private static Effort tuned(Effort effort) {
        float drain = OaConfig.staminaDrain.get().floatValue();
        return new Effort(effort.legs() * drain, effort.arms() * drain, effort.back() * OaConfig.staminaRecovery.get().floatValue(), effort.sway(), effort.shake());
    }

    private static boolean changed(float now, float sent) {
        return now != sent && (now == 0 || now == 1 || Math.abs(now - sent) > .015F);
    }

    /** The share of the effort of holding a gun up to the eye. */
    private static double held(ServerPlayer player) {
        return !Shooters.aiming(player) || !GunItem.isGun(player.getMainHandItem()) || Shooters.rested(player) ? 0 : player.isCrouching() ? .6 : 1;
    }

    /** The guns in the hands (with ammo), the armor that is worn, the rig/pack, and everything carried in inventory and pouches. */
    public static double kilograms(ServerPlayer player) {
        if (!OaConfig.weight.get()) {
            return 0;
        }
        long now = player.level().getGameTime();
        Entry entry = ALL.get(player.getUUID());
        if (entry != null && entry.kgTick == now) {
            return entry.kg;
        }
        double scale = OaConfig.weightScale.get();
        double all = Carry.weight(player) * scale + Load.weight(player);
        for (EquipmentSlot slot : CARRIED) {
            ItemStack stack = player.getItemBySlot(slot);
            if (GunItem.isGun(stack)) {
                all += GunItem.stats(stack).weight() * scale + Load.ammoWeight(stack);
            } else if (ArmorItem.isWorn(stack)) {
                all += GunParts.place(GunItem.tree(stack)).stream().mapToDouble(placed -> GunParts.known(placed.part()).stat("weight")).sum() * scale;
            }
        }
        if (entry != null) {
            entry.kgTick = now;
            entry.kg = all;
        }
        return all;
    }

    public static void jumped(ServerPlayer player) {
        if (counts(player)) {
            of(player).jump(kilograms(player), tuned(effort(player)), OaConfig.carryLightKg.get(), OaConfig.carryHeavyKg.get(), OaConfig.carryMaxKg.get());
        }
    }

    /** The share of its strength a blow that takes this much out of the arms has. */
    static float strike(ServerPlayer player, float cost) {
        return counts(player) ? of(player).strike(cost, effort(player)) : 1;
    }
}
