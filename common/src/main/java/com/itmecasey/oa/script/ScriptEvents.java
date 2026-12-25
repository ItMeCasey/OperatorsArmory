package com.itmecasey.oa.script;

import java.util.List;
import java.util.Set;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;
import java.util.logging.Logger;

/** Events scripts listen to. A listener that throws is logged as one line and skipped. */
public final class ScriptEvents {
    public static final Set<String> NAMES = Set.of("shot", "hit", "kill", "reload", "jam", "throw", "explode", "strike", "armor_hit", "plate_broken", "target_hit");
    private static final Logger LOG = Logger.getLogger("oa");
    private static final List<Listener> LISTENERS = new CopyOnWriteArrayList<>();

    private record Listener(String owner, String name, Consumer<Event> call) {
    }

    /**
     * What a listener receives. {@code player} is empty when a mob fired the gun. {@code gun} is the id of the gun's root part, {@code round} the round fired (on a reload, the next one to fire).
     * {@code target} is the entity type on hit and kill and the kind of jam on jam. {@code value} is the damage on hit and kill and the rounds in
     * the magazine on reload. For a grenade {@code gun} is empty and {@code round} the grenade, for a heavy melee hit {@code round} is the weapon and for a gun butt it is empty; {@code distance} and {@code headshot} are for hit and kill. The place is the player's, or on hit and kill the target's.
     * {@code armor} is the armor part a bullet hit, {@code zone} the place on the body such as {@code chest}, {@code level} the level the part had, and {@code stopped}
     * whether it held; they are for armor_hit and plate_broken, which are otherwise like hit, with {@code value} the damage that got through.
     * On target_hit {@code target} is the block, {@code value} what the bullet would have done to a body and {@code zone} the place on the figure, empty beside it.
     * Hit and kill have {@code armor}, {@code zone}, {@code level} and {@code stopped} too, and {@code victim}, the name of the player who was hit or empty.
     */
    public record Event(String name, String player, String dimension, double x, double y, double z, String gun, String round, String target, double value, double distance,
            boolean headshot, String armor, String zone, int level, boolean stopped, String victim) {
        public Event(String name, String player, String dimension, double x, double y, double z, String gun, String round, String target, double value, double distance, boolean headshot,
                String armor, String zone, int level, boolean stopped) {
            this(name, player, dimension, x, y, z, gun, round, target, value, distance, headshot, armor, zone, level, stopped, "");
        }

        public Event(String name, String player, String dimension, double x, double y, double z, String gun, String round, String target, double value, double distance, boolean headshot) {
            this(name, player, dimension, x, y, z, gun, round, target, value, distance, headshot, "", "", 0, false);
        }
    }

    private ScriptEvents() {
    }

    static void on(String owner, String name, Consumer<Event> listener) {
        if (!NAMES.contains(name)) {
            throw new IllegalArgumentException("OperatorsArmory: unknown event " + name + ", use one of shot, hit, kill, reload, jam, throw, explode, strike, armor_hit, plate_broken, target_hit");
        }
        LISTENERS.add(new Listener(owner, name, listener));
    }

    /** Drops the listeners one kind of script registered, so that a reload does not stack them. */
    public static void clear(String owner) {
        LISTENERS.removeIf(listener -> listener.owner().equals(owner));
    }

    /** Cheap when nobody listens, so that the game code can skip collecting the values. */
    public static boolean heard(String name) {
        return LISTENERS.stream().anyMatch(listener -> listener.name().equals(name));
    }

    public static void fire(Event event) {
        for (Listener listener : LISTENERS) {
            if (listener.name().equals(event.name())) {
                try {
                    listener.call().accept(event);
                } catch (RuntimeException | LinkageError e) {
                    LOG.warning("Operator's Armory: a script listener for " + event.name() + " failed: " + e);
                }
            }
        }
    }
}
