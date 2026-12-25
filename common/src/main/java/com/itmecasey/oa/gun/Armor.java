package com.itmecasey.oa.gun;

import java.util.List;
import java.util.function.ToDoubleFunction;
import org.jspecify.annotations.Nullable;

/** What armor does to a bullet: where it hit, which part covers that place, how much gets through and how much the part wears. */
public final class Armor {
    /** What a stopped bullet still does. */
    public static final double BLUNT = .15;
    /** What a level as high as the round's own would take off a round that goes through. */
    private static final double TAKEN = .5;
    /** A plate wears this much more from a round that goes through it. */
    private static final double HOLED = 1.5;
    /** Levels a new part takes off a blast, each. */
    private static final double BLAST = .05;

    /** The places on a body that armor can cover. Arms are part of the sides. */
    public enum Zone {
        HEAD(GunPart.Slot.HEAD), FACE(GunPart.Slot.HEAD), NECK(GunPart.Slot.CHEST), CHEST(GunPart.Slot.CHEST), BACK(GunPart.Slot.CHEST), SIDES(GunPart.Slot.CHEST),
        GROIN(GunPart.Slot.CHEST), THIGHS(GunPart.Slot.LEGS), SHINS(GunPart.Slot.LEGS);

        private final GunPart.Slot slot;

        Zone(GunPart.Slot slot) {
            this.slot = slot;
        }

        /** The piece that normal armor has over this place. */
        public GunPart.Slot slot() {
            return slot;
        }
    }

    /** A mounted part that covers a place, by the sockets from the root to it, and its wear from 0 to 1. */
    public record Cover(List<String> path, GunPart part, double wear) {
        public int level() {
            return Armor.level(part.guard(), wear);
        }
    }

    /** {@code share} is how much of the damage gets through, {@code wear} what the part's wear goes up by. */
    public record Outcome(double share, boolean stopped, double wear) {
    }

    private Armor() {
    }

    /**
     * The place a bullet hit. {@code height} is measured from the feet with the eyes at 1, {@code facing} is 1 when the bullet flies the way the body
     * looks and -1 when it comes from the front, {@code aside} how far from the middle it passes, with the edge of the body's box at 1.
     */
    public static Zone zone(boolean head, double height, double facing, double aside) {
        if (head) {
            return facing < -.5 && height < 1.06 ? Zone.FACE : Zone.HEAD;
        }
        if (height >= .78) {
            return Zone.NECK;
        }
        if (height >= .56) {
            return Math.abs(facing) < .5 || Math.abs(aside) > .8 ? Zone.SIDES : facing < 0 ? Zone.CHEST : Zone.BACK;
        }
        return height >= .43 ? Zone.GROIN : height >= .2 ? Zone.THIGHS : Zone.SHINS;
    }

    /**
     * The part of the body a place belongs to, for what keeps health by limb: {@code head}, {@code chest}, {@code stomach}, {@code arms} or {@code legs}. The sides
     * are where the arms hang, and the groin is the lower belly.
     */
    public static String part(Zone zone) {
        return switch (zone) {
            case HEAD, FACE, NECK -> "head";
            case CHEST, BACK -> "chest";
            case GROIN -> "stomach";
            case SIDES -> "arms";
            case THIGHS, SHINS -> "legs";
        };
    }

    /** What is left of a part's level: one less below half of its durability, two below a quarter, nothing at the end. */
    public static int level(GunPart.Guard guard, double wear) {
        return wear >= 1 ? 0 : Math.max(0, guard.level() - (wear > .75 ? 2 : wear > .5 ? 1 : 0));
    }

    /** The places a piece for this slot can cover. */
    public static List<Zone> zones(GunPart.Slot slot) {
        return switch (slot) {
            case HEAD -> List.of(Zone.HEAD, Zone.FACE, Zone.NECK);
            case CHEST -> List.of(Zone.NECK, Zone.CHEST, Zone.BACK, Zone.SIDES, Zone.GROIN);
            case LEGS -> List.of(Zone.THIGHS, Zone.SHINS);
            default -> List.of();
        };
    }

    /** The level over a place when nothing is worn yet. */
    public static int level(PartTree armor, Zone zone) {
        Cover cover = cover(armor, zone, path -> 0);
        return cover == null ? 0 : cover.level();
    }

    /** The best part over a place, or null when nothing there stops bullets. Layers do not add up. */
    public static @Nullable Cover cover(PartTree armor, Zone zone, ToDoubleFunction<List<String>> wear) {
        Cover best = null;
        for (GunParts.Placed placed : GunParts.place(armor)) {
            GunPart part = GunParts.known(placed.part());
            if (part.guard() != null && part.guard().zones().contains(zone) && covers(placed, zone)) {
                Cover cover = new Cover(placed.path(), part, wear.applyAsDouble(placed.path()));
                if (cover.level() > (best == null ? 0 : best.level())) {
                    best = cover;
                }
            }
        }
        return best;
    }

    /** A socket can say which side of the body it is on, so that the same plate goes in front or in the back. */
    private static boolean covers(GunParts.Placed placed, Zone zone) {
        GunPart.Socket on = placed.parent() == null ? null : GunParts.known(placed.parent()).socket(placed.path().getLast());
        return on == null || on.covers().isEmpty() || on.covers().contains(zone);
    }

    /** {@code pierce} from {@link Flight#pierce}, {@code damage} what the round would do without armor. */
    public static Outcome hit(Cover cover, double pierce, double damage) {
        int level = cover.level();
        boolean stopped = pierce <= level + 1e-4;
        double share = stopped ? BLUNT : 1 - TAKEN * level / pierce;
        return new Outcome(share, stopped, damage * (stopped ? 1 : HOLED) / cover.part().guard().durability());
    }

    /** How much of a blast gets through, for the levels on the chest and the head. The vest does most of it. */
    public static double blast(int chest, int head) {
        return Math.max(.3, 1 - BLAST * (chest + head * .4));
    }
}
