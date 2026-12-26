package com.itmecasey.oa.gun;

/** How a gun behaves in the hand, worked out from its numbers. Angles are in degrees, times in ticks. */
public final class Handling {
    /** Under this condition, or over this heat, a gun can jam. */
    public static final float WORN = .9F;
    public static final float HOT = .8F;

    private Handling() {
    }

    /** What the shooter is doing. {@code moving} is 0 standing still to 1 at a run, {@code bipod} whether the gun has one, {@code rested} whether it lies on something. */
    public record Stance(boolean aiming, boolean crouching, boolean airborne, float moving, boolean bipod, boolean rested) {
        public Stance(boolean aiming, boolean crouching, boolean airborne, float moving, boolean bipod) {
            this(aiming, crouching, airborne, moving, bipod, false);
        }

        private boolean still() {
            return !airborne && moving < .05F;
        }

        /** A bipod holds the gun up only for someone still who is low or has something to put it on. */
        public boolean braced() {
            return bipod && (crouching || rested) && still();
        }

        /** The gun lies on something without a bipod. */
        public boolean propped() {
            return rested && still();
        }
    }

    /** How far a shot can stray from where the gun points. {@code round} is the round's own factor. */
    public static double spread(GunStats stats, Stance stance, boolean laser, float heat, float wear, float round) {
        double group = stats.accuracy() * round / 120 * (1 + Math.max(0, heat - .3) * 2) * (1 + wear * 1.5);
        double hip = stance.aiming() ? 0 : 2.6 * (1.3 - stats.ergonomics() / 160) * (laser ? .5 : 1);
        double shaken = (stance.aiming() ? .35 : 1.4) * Math.clamp(stance.moving(), 0, 1) + (stance.airborne() ? 2.5 : 0);
        return group + (hip + shaken) * (stance.braced() ? .35 : stance.propped() ? .5 : stance.crouching() ? .7 : 1);
    }

    /** How far one pellet strays from the shot it is part of. */
    public static double scatter(GunStats stats, Round round) {
        return round.spread() / 120 * stats.pattern();
    }

    /** How far one shot lifts the view. */
    public static float climb(GunStats stats, Stance stance) {
        return stats.verticalRecoil() * .0085F * steady(stance);
    }

    /** How far one shot can push the view to either side. */
    public static float sway(GunStats stats, Stance stance) {
        return stats.horizontalRecoil() * .0013F * steady(stance);
    }

    private static float steady(Stance stance) {
        return (stance.aiming() ? .75F : 1) * (stance.braced() ? .4F : stance.propped() ? .6F : stance.crouching() ? .8F : 1);
    }

    /** Ticks to bring the gun up to the eye. */
    public static float aimTime(GunStats stats) {
        return Math.max(2.5F, 8 - stats.ergonomics() * .045F + stats.weight() * .4F);
    }

    /** The share of walking speed a gun costs. */
    public static double slowdown(GunStats stats, boolean aiming, boolean weight) {
        return (weight ? Math.min(.25, stats.weight() * .018) : 0) + (aiming ? .3 : 0);
    }

    /** The share of walking speed that armor of this weight costs. */
    public static double burden(double kilograms, boolean weight) {
        return weight ? Math.min(.3, kilograms * .009) : 0;
    }

    /**
     * The share of walking speed that total carried weight costs using configurable encumbrance thresholds.
     * Ramps from 0 at 0 kg to 0.08 at {@code lightKg}, 0.32 at {@code heavyKg}, and 0.70 at {@code maxKg}.
     */
    public static double burden(double kilograms, boolean weight, double lightKg, double heavyKg, double maxKg) {
        if (!weight || kilograms <= 0) {
            return 0;
        }
        double light = Math.max(1.0, lightKg);
        double heavy = Math.max(light + 0.01, heavyKg);
        double max = Math.max(heavy + 0.01, maxKg);
        if (kilograms <= light) {
            return (kilograms / light) * 0.08;
        }
        if (kilograms <= heavy) {
            return 0.08 + ((kilograms - light) / (heavy - light)) * 0.24;
        }
        if (kilograms <= max) {
            return 0.32 + ((kilograms - heavy) / (max - heavy)) * 0.38;
        }
        return 0.70;
    }

    /** Ticks that armor of this weight adds to bringing the gun up. */
    public static float drawn(double kilograms, boolean weight) {
        return weight ? (float) Math.min(2, kilograms * .06) : 0;
    }

    /** From a pouch it goes faster. */
    public static int fromPouch(int ticks) {
        return Math.round(ticks * .8F);
    }

    public static int reloadTime(float base, GunStats stats, boolean empty) {
        return Math.round(base * (1.25F - stats.ergonomics() / 200)) + (empty ? 8 : 0);
    }

    /** The chance that a shot jams the gun. {@code reliability} above 1 is a gun that takes neglect better. */
    public static float jamChance(float condition, float heat, float reliability) {
        float worn = condition < WORN ? .001F + (WORN - condition) * .045F : 0;
        float hot = heat > HOT ? .002F + (heat - HOT) * .12F : 0;
        return (worn + hot) / Math.max(.1F, reliability);
    }

    /** Which jam it is, from a number 0 to 1. */
    public static GunState.Jam jam(float roll) {
        return roll < .5F ? GunState.Jam.MISFIRE : roll < .85F ? GunState.Jam.STOVEPIPE : GunState.Jam.DOUBLE_FEED;
    }
}
