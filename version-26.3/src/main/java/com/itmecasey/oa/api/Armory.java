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
