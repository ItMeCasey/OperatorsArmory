package com.itmecasey.oa.fire;

import com.itmecasey.oa.item.NightGear;
import com.itmecasey.arceffects.api.ArcEffects;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.Handling;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.Load;
import com.itmecasey.oa.item.Wardrobe;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** What worn armor does besides stopping bullets: its weight, the goggles, the headlamp and the ear protection. */
public final class Gear {
    /** What is left of loud noise behind ear protection, and of a flash behind a visor. */
    static final double QUIET = .35;
    static final double SHADED = .6;
    private static final int LASTS = 300;
    /** Below this the game makes night vision flicker. */
    private static final int RENEW = 220;

    private Gear() {
    }

    /** Whether something with this tag is mounted on what the body wears, or worn in a dedicated slot (e.g. headset). */
    public static boolean wears(LivingEntity body, String tag) {
        if (find(body, tag) != null) {
            return true;
        }
        for (ItemStack worn : Wardrobe.all(body)) {
            if (!worn.isEmpty() && GunParts.known(com.itmecasey.oa.item.Rounds.id(worn)).has(tag)) {
                return true;
            }
        }
        return false;
    }

    private static @Nullable EquipmentSlot find(LivingEntity body, String tag) {
        for (EquipmentSlot slot : ArmorItem.SLOTS) {
            ItemStack worn = body.getItemBySlot(slot);
            if (ArmorItem.isWorn(worn) && !GunItem.tree(worn).parts().isEmpty() && GunParts.place(GunItem.tree(worn)).stream().anyMatch(p -> GunParts.known(p.part()).has(tag))) {
                return slot;
            }
        }
        return null;
    }

    private static boolean on(ServerPlayer player, String tag, net.minecraft.core.component.DataComponentType<Boolean> state) {
        EquipmentSlot slot = player.isAlive() && !player.isSpectator() ? find(player, tag) : null;
        return slot != null && player.getItemBySlot(slot).getOrDefault(state, false);
    }

    public static boolean goggles(ServerPlayer player) {
        return on(player, "goggles", ModContent.GOGGLES);
    }

    public static boolean headlamp(ServerPlayer player) {
        return on(player, "headlamp", ModContent.HEADLAMP);
    }

    static void toggle(ServerPlayer player, String tag, net.minecraft.core.component.DataComponentType<Boolean> state, String sound) {
        EquipmentSlot slot = player.isAlive() && !player.isSpectator() ? find(player, tag) : null;
        if (slot != null) {
            ItemStack worn = player.getItemBySlot(slot);
            boolean now = !worn.getOrDefault(state, false);
            worn.set(state, now);
            player.level().playSound(null, player, ModContent.sound(sound), SoundSource.PLAYERS, .5F, now ? 1.2F : 1);
        }
    }

    public static void input(GearPayload input, ServerPlayer player) {
        switch (input.act()) {
            case GearPayload.GOGGLES -> toggle(player, "goggles", ModContent.GOGGLES, "goggles");
            case GearPayload.HEADLAMP -> toggle(player, "headlamp", ModContent.HEADLAMP, "mode");
            case GearPayload.OPEN -> com.itmecasey.oa.bench.GearMenu.open(player);
            default -> {
            }
        }
    }

    public static void tick(MinecraftServer server) {
        server.getPlayerList().getPlayers().forEach(Gear::tick);
    }

    public static void tick(ServerPlayer player) {
        Carry.tick(player);
        double burden = Handling.burden(Exertion.kilograms(player), OaConfig.weight.get(), OaConfig.carryLightKg.get(), OaConfig.carryHeavyKg.get(), OaConfig.carryMaxKg.get());
        Shooters.slow(player, "armor_weight", Math.min(0.85, burden * OaConfig.weightPenalty.get()));
        night(player, view(player));
    }

    /** What their picture is made through now: the thermal sight they aim with, else the goggles. */
    private static NightGear.@Nullable View view(ServerPlayer player) {
        if (!player.isAlive() || player.isSpectator()) {
            return null;
        }
        NightGear.View worn = NightGear.goggles(player);
        if (Shooters.aiming(player)) {
            return NightGear.thermalSight(player) ? NightGear.clipOn(player) ? NightGear.View.THERMAL_CLIP : NightGear.View.THERMAL_SIGHT : NightGear.nightSight(player) && worn == null ? NightGear.View.NIGHT_SIGHT : worn;
        }
        return worn;
    }

    private static final Map<NightGear.View, Identifier> PICTURES = new EnumMap<>(NightGear.View.class);

    static {
        for (NightGear.View view : NightGear.View.values()) {
            PICTURES.put(view, Ids.id(view.picture));
        }
    }

    /** What each player has lowered, and since when. */
    private static final Map<ServerPlayer, Map.Entry<NightGear.View, Long>> LOWERED = new WeakHashMap<>();
    /** The active post-effect view last applied to each player. */
    private static final Map<ServerPlayer, NightGear.View> APPLIED = new WeakHashMap<>();

    public static void leave(ServerPlayer player) {
        LOWERED.remove(player);
        APPLIED.remove(player);
    }

    /** Whether it has had its time to come on. */
    private static boolean started(ServerPlayer player, NightGear.@Nullable View view) {
        if (view == null) {
            LOWERED.remove(player);
            return false;
        }
        long now = player.level().getGameTime();
        var since = LOWERED.get(player);
        if (since == null || since.getKey() != view) {
            since = Map.entry(view, now);
            LOWERED.put(player, since);
        }
        return now - since.getValue() >= view.starts * OaConfig.nightStartTime.get();
    }

    private static void night(ServerPlayer player, NightGear.@Nullable View view) {
        boolean on = started(player, view);
        NightGear.View active = on ? view : null;
        NightGear.View previous = APPLIED.get(player);
        if (active != previous) {
            if (active == null) {
                APPLIED.remove(player);
            } else {
                APPLIED.put(player, active);
            }
            if (previous != null) {
                player.removePostEffect(PICTURES.get(previous));
            }
            if (active != null) {
                player.addPostEffect(PICTURES.get(active));
            }
        }
        MobEffectInstance now = player.getEffect(MobEffects.NIGHT_VISION);
        // the one from the goggles shows nowhere, so it is never mistaken for a potion
        boolean ours = now != null && now.isAmbient() && !now.isVisible() && !now.showIcon();
        if (on) {
            if (now == null || ours && now.getDuration() < RENEW) {
                player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, LASTS, 0, true, false, false));
            }
        } else {
            if (ours) {
                player.removeEffect(MobEffects.NIGHT_VISION);
            }
        }
    }

    /** A shot, for everybody near. Uses realistic inverse-distance falloff + slight pitch darkening; ear protection quiets it further while preserving direction. */
    static void loud(ServerLevel level, LivingEntity from, SoundEvent sound, float volume, float pitch) {
        double range = sound.getRange(volume);
        List<ServerPlayer> near = level.players().stream().filter(p -> p.distanceToSqr(from) < range * range).toList();
        if (near.isEmpty()) {
            return;
        }
        long seed = level.getRandom().nextLong();
        for (ServerPlayer player : near) {
            Vec3 way = from.position().subtract(player.position());
            double dist = way.length();
            // Steeper curve than Minecraft's flat linear ramp so 20-40 m feels genuinely distant instead of right on top of the ear.
            double falloff = 1.0 / (1.0 + Math.pow(dist / 12.0, 1.35));
            double edge = dist > range * 0.8 ? Math.max(0.0, (range - dist) / (range * 0.2)) : 1.0;
            float heard = (float) (Math.min(1.0F, volume) * falloff * edge);
            if (wears(player, "ear_protection")) {
                heard *= QUIET;
            }
            if (heard <= 0.005F) {
                continue;
            }
            float heardPitch = (float) Math.max(0.65, pitch * (1.0 - Math.min(0.20, dist / 180.0)));
            // Keep the virtual origin close along the true bearing so OpenAL HRTF pans cleanly without double-applying linear attenuation.
            Vec3 at = dist > 2.0 ? player.position().add(way.normalize().scale(2.0)) : from.position();
            player.connection.send(new ClientboundSoundPacket(BuiltInRegistries.SOUND_EVENT.wrapAsHolder(sound), from.getSoundSource(), at.x, at.y, at.z, heard, heardPitch, seed)); // core-bypass: the same sound at another volume for each listener
        }
    }

    private static final java.util.Map<String, String> CALIBER_ALIASES = java.util.Map.ofEntries(
            java.util.Map.entry("22_lr", "4_6x30"),
            java.util.Map.entry("30_06", "7_62x51"),
            java.util.Map.entry("300_blk", "7_62x39"),
            java.util.Map.entry("38_special", "9x19"),
            java.util.Map.entry("410_bore", "12_gauge"),
            java.util.Map.entry("44_magnum", "357_magnum"),
            java.util.Map.entry("50_ae", "357_magnum"),
            java.util.Map.entry("10_gauge", "12_gauge"),
            java.util.Map.entry("10mm", "45"),
            java.util.Map.entry("20_gauge", "12_gauge"),
            java.util.Map.entry("5_45x39", "5_56x45"),
            java.util.Map.entry("5_7x28", "4_6x30"),
            java.util.Map.entry("6_5_cm", "7_62x51"),
            java.util.Map.entry("7_62x54r", "338"));

    /**
     * 4-layer dry gunshot crossfade (crack + punch + mech + distant).
     * Returns false when the caliber has no layered events registered yet.
     */
    static boolean loudLayered(ServerLevel level, LivingEntity from, String caliberKey, float volume, float pitch) {
        String key = CALIBER_ALIASES.getOrDefault(caliberKey, caliberKey);
        String base = "shot_" + key + "_";
        SoundEvent crack = ModContent.sound(base + "crack");
        SoundEvent punch = ModContent.sound(base + "punch");
        SoundEvent mech = ModContent.sound(base + "mech");
        SoundEvent distant = ModContent.sound(base + "distant");
        if (crack == null || punch == null || mech == null || distant == null) {
            return false;
        }
        double maxRange = 240.0;
        List<ServerPlayer> near = level.players().stream().filter(p -> p.distanceToSqr(from) < maxRange * maxRange).toList();
        if (near.isEmpty()) {
            return true;
        }
        long seed = level.getRandom().nextLong();
        float gainScale = Math.min(1.0F, Math.max(0.65F, volume / 4.5F));
        for (ServerPlayer player : near) {
            Vec3 way = from.position().subtract(player.position());
            double dist = way.length();
            boolean earPro = wears(player, "ear_protection");
            double pro = earPro ? QUIET : 1.0;
            Vec3 at = dist > 2.0 ? player.position().add(way.normalize().scale(2.0)) : from.position();

            // 1. Crack (200 Hz+ snap/bark): visceral 0-18m, tapers cleanly out by 85m
            double crackAmt = dist < 12 ? 1.0 : dist < 85 ? Math.pow(1.0 - (dist - 12.0) / 73.0, 1.8) : 0.0;
            // 2. Punch (sub-200 Hz chest thump): visceral 0-10m, gone by 38m (zero CQB pileup)
            double punchAmt = dist < 8 ? 1.0 : dist < 38 ? Math.pow(1.0 - (dist - 8.0) / 30.0, 1.8) : 0.0;
            // 3. Mech (24ms-delayed 1.2 kHz+ BCG clack): close-up gun identity 0-20m
            double mechAmt = dist < 5 ? 1.0 : dist < 20 ? Math.pow(1.0 - (dist - 5.0) / 15.0, 1.6) : 0.0;
            // 4. Distant (340 Hz-3.35 kHz open-air report): fades in 22-50m (zero mid-range double snap), carries out to 240m
            double farIn = dist <= 22 ? 0.0 : dist < 50 ? (dist - 22.0) / 28.0 : 1.0;
            double farOut = dist < 50 ? 1.0 : 1.0 / (1.0 + Math.pow((dist - 50.0) / 62.0, 1.2));
            double farEdge = dist > 200 ? Math.max(0.0, (maxRange - dist) / 40.0) : 1.0;
            double farAmt = farIn * farOut * farEdge;

            float farPitch = (float) Math.max(0.72, pitch * (1.0 - Math.min(0.24, dist / 260.0)));
            sendLayer(player, from, crack, (float) (0.68 * gainScale * crackAmt * pro), pitch, at, seed);
            sendLayer(player, from, punch, (float) (0.58 * gainScale * punchAmt * pro), pitch, at, seed + 1);
            sendLayer(player, from, mech, (float) (0.34 * gainScale * mechAmt * (earPro ? 0.45 : 1.0)), pitch, at, seed + 2);
            sendLayer(player, from, distant, (float) (0.82 * gainScale * farAmt * pro), farPitch, at, seed + 3);
        }
        return true;
    }

    private static void sendLayer(ServerPlayer player, LivingEntity from, SoundEvent sound, float vol, float pitch, Vec3 at, long seed) {
        if (vol > 0.008F) {
            player.connection.send(new ClientboundSoundPacket(BuiltInRegistries.SOUND_EVENT.wrapAsHolder(sound), from.getSoundSource(), at.x, at.y, at.z, vol, pitch, seed)); // core-bypass: per-listener layered gunshot
        }
    }
}
