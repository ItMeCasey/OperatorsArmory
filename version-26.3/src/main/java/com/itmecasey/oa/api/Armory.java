package com.itmecasey.oa.api;

import com.itmecasey.oa.fire.Exertion;
import com.itmecasey.oa.fire.MobGuns;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.Effort;
import com.itmecasey.oa.item.Load;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;
import java.util.logging.Logger;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** What other mods can call. Names and arguments here stay as they are. Everything runs on the server thread. */
public final class Armory {
    private static final Logger LOG = Logger.getLogger("oa");
    private static final List<Consumer<Hit>> HITS = new CopyOnWriteArrayList<>();
    private static final List<java.util.function.Predicate<ServerPlayer>> FIRE_GUARDS = new CopyOnWriteArrayList<>();

    /** Registers a guard that can prevent a player from firing (return false to block the shot). */
    public static void onCanFire(java.util.function.Predicate<ServerPlayer> guard) {
        FIRE_GUARDS.add(guard);
    }

    /** True when no registered mod guard blocks this player from firing. */
    public static boolean canFire(ServerPlayer player) {
        for (var guard : FIRE_GUARDS) {
            if (!guard.test(player)) {
                return false;
            }
        }
        return true;
    }

    /**
     * A bullet that hurt somebody. {@code zone} is {@code head}, {@code face}, {@code neck}, {@code chest}, {@code back}, {@code sides}, {@code groin}, {@code thighs} or
     * {@code shins}. {@code through} is false when the mod's armor stopped it, {@code armor} the part that was hit, such as {@code oa:plate_steel}, or empty.
     * {@code damage} is the health it took. Every pellet of a shell is a hit of its own.
     */
    public record Hit(LivingEntity target, @Nullable LivingEntity shooter, String zone, boolean through, String armor, double damage, String gun, String round, Vec3 at) {
        /** The part of the body: {@code head}, {@code chest}, {@code stomach}, {@code arms} or {@code legs}. */
        public String part() {
            return Armor.part(Armor.Zone.valueOf(zone.toUpperCase(Locale.ROOT)));
        }
    }

    private static @Nullable Hit dealing;

    private Armory() {
    }

    /** Whether something is worn over the eyes: goggles that are down, glasses, a mask, a face shield or a visor. */
    public static boolean coversEyes(LivingEntity body) {
        if (com.itmecasey.oa.item.NightGear.goggles(body) != null) {
            return true;
        }
        for (var place : java.util.List.of(com.itmecasey.oa.gun.GunPart.Slot.EYES, com.itmecasey.oa.gun.GunPart.Slot.FACE)) {
            var worn = com.itmecasey.oa.item.Wardrobe.get(body, com.itmecasey.oa.item.Wardrobe.SLOTS.indexOf(place));
            // a balaclava or a scarf leaves the eyes free
            String id = com.itmecasey.oa.item.Rounds.id(worn);
            if (!worn.isEmpty() && !id.endsWith("balaclava") && !id.endsWith("shemagh")) {
                return true;
            }
        }
        var head = body.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.HEAD);
        if (!(head.getItem() instanceof com.itmecasey.oa.item.ArmorItem)) {
            return false;
        }
        return com.itmecasey.oa.gun.GunParts.place(com.itmecasey.oa.GunItem.tree(head)).stream().anyMatch(part -> com.itmecasey.oa.gun.GunParts.known(part.part()).has("visor"));
    }

    /** A noise that is not a shot: a grenade, pouring smoke, prying. {@code from} may be null. */
    @FunctionalInterface
    public interface NoiseListener {
        void heard(net.minecraft.server.level.ServerLevel level, @Nullable LivingEntity from, Vec3 at, double radius);
    }

    /** Every shot of one of the mod's guns. {@code near} is how many blocks the mod's own sound of it reaches. */
    @FunctionalInterface
    public interface ShotListener {
        void shot(net.minecraft.server.level.ServerLevel level, LivingEntity from, Vec3 at, String caliber, boolean suppressed, boolean subsonic, net.minecraft.sounds.SoundEvent sound, double near);
    }

    private static final java.util.List<NoiseListener> NOISE = new java.util.concurrent.CopyOnWriteArrayList<>();
    private static final java.util.List<ShotListener> SHOTS = new java.util.concurrent.CopyOnWriteArrayList<>();

    /** Sets the wind of a level: meters a second, and the compass bearing it blows from (0 north, 90 east). Gusts come on top. */
    public static void setWind(net.minecraft.server.level.ServerLevel level, double speed, double from) {
        com.itmecasey.oa.fire.Wind.set(level, speed, from);
    }

    /** Back to the wind that follows the weather. */
    public static void clearWind(net.minecraft.server.level.ServerLevel level) {
        com.itmecasey.oa.fire.Wind.clear(level);
    }

    /** Where the air of a level goes now, in meters a second. */
    public static Vec3 wind(net.minecraft.server.level.ServerLevel level) {
        return com.itmecasey.oa.fire.Wind.at(level);
    }

    /** Mobs in the entity type tag {@code oa:deaf} are never moved by the mod's noises; their own mod hears for them. */
    public static void onNoise(NoiseListener listener) {
        NOISE.add(listener);
    }

    public static void onShot(ShotListener listener) {
        SHOTS.add(listener);
    }

    /** For the mod's own use. */
    public static void noise(net.minecraft.server.level.ServerLevel level, @Nullable LivingEntity from, Vec3 at, double radius) {
        NOISE.forEach(listener -> listener.heard(level, from, at, radius));
    }

    /** For the mod's own use. */
    public static void shot(net.minecraft.server.level.ServerLevel level, LivingEntity from, Vec3 at, String caliber, boolean suppressed, boolean subsonic, net.minecraft.sounds.SoundEvent sound, double near) {
        SHOTS.forEach(listener -> listener.shot(level, from, at, caliber, suppressed, subsonic, sound, near));
    }

    /** Whether they see in the dark through lowered night vision or fused goggles. */
    public static boolean nightVision(LivingEntity body) {
        var view = com.itmecasey.oa.item.NightGear.goggles(body);
        return view != null && view.night();
    }

    /** Whether they pick out warm bodies: thermal or fused goggles, or a player aiming a thermal sight. */
    public static boolean thermal(LivingEntity body) {
        var view = com.itmecasey.oa.item.NightGear.goggles(body);
        return view != null && view.thermal() || body instanceof ServerPlayer player && com.itmecasey.oa.fire.Shooters.aiming(player) && com.itmecasey.oa.item.NightGear.thermalSight(player);
    }

    /** Whether what they wear hides them from thermal. */
    public static boolean thermalHidden(LivingEntity body) {
        return com.itmecasey.oa.item.NightGear.thermalHidden(body);
    }

    /** Whether a burning flare lights this spot: a road flare or a flare gun round for anybody, an infrared flare only when {@code nightVision}. */
    public static boolean flareLit(net.minecraft.world.level.Level level, Vec3 at, boolean nightVision) {
        return com.itmecasey.oa.fire.ThrownGrenade.flareLit(level, at, nightVision);
    }

    /** Whether the light or laser they have switched on is infrared, so only night vision shows it. Other lights and lasers are plain to see. */
    public static boolean infraredLight(LivingEntity body) {
        return com.itmecasey.oa.item.NightGear.irLight(body);
    }

    /**
     * The bullet hit whose damage is being dealt right now, for damage events: null outside of that. Its {@code damage} is what the bullet deals to the body before
     * the game takes anything off it, since what it takes is not known yet.
     */
    public static @Nullable Hit current() {
        return dealing;
    }

    /** For the mod itself: what {@link #current} says from now on. Returns what it said before. */
    public static @Nullable Hit dealing(@Nullable Hit hit) {
        Hit before = dealing;
        dealing = hit;
        return before;
    }

    /** Called right after every hit, for as long as the game runs. */
    public static void onHit(Consumer<Hit> listener) {
        HITS.add(listener);
    }

    /**
     * Changes how a player tires, for this many ticks. {@code legs} and {@code arms} multiply what effort costs, {@code back} how fast strength returns and
     * {@code sway} how far tired arms move the sights; 1 changes nothing. {@code shake}, from 0 to 1, moves the sights of rested arms too. Different names add up,
     * the same name replaces what it did before. Death and leaving the game end it.
     */
    public static void affect(ServerPlayer player, String name, float legs, float arms, float back, float sway, float shake, int ticks) {
        Exertion.affect(player, name, new Effort(legs, arms, back, sway, shake), ticks);
    }

    /**
     * The same for a mob that shoots through {@code MobGuns}: {@code sway} above 1 and {@code shake}, 0 to 1, pull its shots off where it aims, for this many ticks.
     */
    public static void affectMob(Mob mob, String name, float sway, float shake, int ticks) {
        MobGuns.affect(mob, name, sway, shake, ticks);
    }

    public static void endMobEffect(Mob mob, String name) {
        MobGuns.affect(mob, name, 1, 0, 0);
    }

    /** Ends it early. */
    public static void endEffect(ServerPlayer player, String name) {
        Exertion.affect(player, name, Effort.NONE, 0);
    }

    /** What a stack weighs in kilograms by {@code data/<namespace>/item_weight/<item>.json}, 0 without one. */
    public static double weight(ItemStack stack) {
        return Load.of(stack);
    }

    /** Current Tarkov-style stance ({@code STAND}, {@code CROUCH}, {@code PRONE}) of a player on either side. */
    public static com.itmecasey.oa.gun.Stance stance(net.minecraft.world.entity.player.Player player) {
        return com.itmecasey.oa.fire.Stances.stance(player);
    }

    /** Current stance ID ({@code 0}=STAND, {@code 1}=CROUCH, {@code 2}=PRONE) of a player on either side. */
    public static int stanceIndex(net.minecraft.world.entity.player.Player player) {
        return com.itmecasey.oa.fire.Stances.stance(player).id();
    }

    /** Current variable walk speed ({@code 0.25}–{@code 1.0}) of a player on either side. */
    public static float walkSpeed(net.minecraft.world.entity.player.Player player) {
        return com.itmecasey.oa.fire.Stances.walkSpeed(player);
    }

    /** For the mod itself. */
    public static void tell(Hit hit) {
        for (Consumer<Hit> listener : HITS) {
            try {
                listener.accept(hit);
            } catch (RuntimeException | LinkageError e) {
                LOG.warning("Operator's Armory: a mod that listens for hits failed: " + e);
            }
        }
    }
}
