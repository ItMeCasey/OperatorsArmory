package com.itmecasey.oa.gun;

import java.util.ArrayList;
import java.util.List;
import org.jspecify.annotations.Nullable;

/** How rounds get from a gun's magazine to its barrel. */
public final class Feed {
    /** A magazine with this tag stays on the gun and takes rounds one at a time. */
    public static final String LOOSE = "loose";
    /** Rounds are fired right from a magazine with this tag; the gun has no chamber. */
    public static final String CYLINDER = "cylinder";
    /** Shots for one pull of the trigger in the burst mode. */
    public static final int BURST = 3;

    private Feed() {
    }

    /** The mounted magazine, on the gun itself or on one of its parts, or null. */
    public static @Nullable GunPart magazine(PartTree gun) {
        for (PartTree child : gun.parts().values()) {
            GunPart part = GunParts.all().get(child.part());
            GunPart found = part != null && part.capacity() > 0 ? part : magazine(child);
            if (found != null) {
                return found;
            }
        }
        return null;
    }

    public static boolean loose(@Nullable GunPart magazine) {
        return magazine != null && magazine.has(LOOSE);
    }

    public static boolean cylinder(@Nullable GunPart magazine) {
        return magazine != null && magazine.has(CYLINDER);
    }

    /** In these modes the holder works the action after every shot. */
    public static boolean manual(String mode) {
        return mode.equals("pump") || mode.equals("bolt");
    }

    /** The round the next pull of the trigger fires, or empty. */
    public static String next(GunState state, @Nullable GunPart magazine) {
        return !cylinder(magazine) ? state.chamber() : state.rounds().isEmpty() ? "" : state.rounds().getLast();
    }

    /** The gun after a shot. A pump or a bolt keeps the empty case until it is worked, a cylinder until it is opened. */
    public static GunState shot(GunState state, @Nullable GunPart magazine, String mode) {
        return cylinder(magazine) ? state.withRounds(state.rounds().subList(0, state.rounds().size() - 1)).withSpent(state.spent() + 1) : manual(mode) ? state.withChamber("").withSpent(1) : state.feed();
    }

    /** A cylinder turns past a round that did not go off. */
    public static GunState turned(GunState state) {
        List<String> rounds = new ArrayList<>(state.rounds());
        rounds.addFirst(rounds.removeLast());
        return state.withRounds(rounds);
    }

    /** Whether the chamber is empty and the action can fill it. */
    public static boolean hungry(GunState state, @Nullable GunPart magazine) {
        return !cylinder(magazine) && state.jam() == GunState.Jam.NONE && state.chamber().isEmpty() && !state.rounds().isEmpty();
    }

    /** Whether there is room for one more loose round. */
    public static boolean room(GunState state, @Nullable GunPart magazine) {
        return loose(magazine) && (state.rounds().size() < magazine.capacity() || !cylinder(magazine) && state.chamber().isEmpty());
    }

    /** The gun with one more loose round in it. With nothing in the gun the first one goes into the chamber. */
    public static GunState insert(GunState state, @Nullable GunPart magazine, String round) {
        return !cylinder(magazine) && state.chamber().isEmpty() && state.rounds().isEmpty() ? state.withChamber(round) : state.withRounds(GunState.load(state.rounds(), round));
    }

    /** A gun with this magazine filled to the top. */
    public static GunState full(GunPart magazine, String round) {
        return GunState.EMPTY.withRounds(java.util.Collections.nCopies(magazine.capacity(), round)).withChamber(cylinder(magazine) ? "" : round);
    }

    /** What jams the gun: two rounds cannot get stuck where no magazine comes out. */
    public static GunState.Jam jam(@Nullable GunPart magazine, float roll) {
        GunState.Jam jam = cylinder(magazine) ? GunState.Jam.MISFIRE : Handling.jam(roll);
        return jam == GunState.Jam.DOUBLE_FEED && loose(magazine) ? GunState.Jam.STOVEPIPE : jam;
    }
}
