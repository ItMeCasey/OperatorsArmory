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

    /** Whether something with this tag is mounted on what the body wears. */
    public static boolean wears(LivingEntity body, String tag) {
        return find(body, tag) != null;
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

    /** A shot, for everybody near. Ear protection makes it quiet and still tells where it came from. */
    static void loud(ServerLevel level, LivingEntity from, SoundEvent sound, float volume, float pitch) {
        double range = sound.getRange(volume);
        List<ServerPlayer> near = level.players().stream().filter(p -> p.distanceToSqr(from) < range * range).toList();
        if (near.stream().noneMatch(p -> wears(p, "ear_protection"))) {
            level.playSound(null, from, sound, from.getSoundSource(), volume, pitch);
            return;
        }
        long seed = level.getRandom().nextLong();
        for (ServerPlayer player : near) {
            Vec3 at = from.position();
            float heard = volume;
            if (wears(player, "ear_protection")) {
                Vec3 way = at.subtract(player.position());
                heard = (float) (Math.min(1, volume) * (1 - way.length() / range) * QUIET);
                at = player.position().add(way.length() > 2 ? way.normalize().scale(2) : way);
            }
            player.connection.send(new ClientboundSoundPacket(BuiltInRegistries.SOUND_EVENT.wrapAsHolder(sound), from.getSoundSource(), at.x, at.y, at.z, heard, pitch, seed)); // core-bypass: the same sound at another volume for each listener
        }
    }
}
