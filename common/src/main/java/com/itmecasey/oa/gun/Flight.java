package com.itmecasey.oa.gun;

/** A bullet's speed, in blocks a tick. A block is a meter, so 20 m/s is one block a tick. */
public final class Flight {
    /** Blocks a tick, gained every tick. */
    public static final double GRAVITY = 9.81 / 400;

    private Flight() {
    }

    public static double perTick(double metersPerSecond) {
        return metersPerSecond / 20;
    }

    /** Speed left after a distance in blocks: air takes the same share each meter. */
    public static double slowed(double speed, double drag, double blocks) {
        return speed * Math.exp(-drag * blocks);
    }

    /** What a bullet can go through, and how many armor levels a block of it costs. */
    public enum Cover {
        BRITTLE(.3), SOFT(.6), WOOD(2.5), METAL(8);

        private final double levels;

        Cover(double levels) {
            this.levels = levels;
        }

        /** The levels it takes to get through this much of it, in blocks. */
        public double cost(double blocks) {
            return levels * blocks;
        }
    }

    /** The share of its speed a bullet comes out with, or 0 when it is stuck. It has to be better than what is in its way. */
    public static double through(double pierce, double cost) {
        return pierce <= cost ? 0 : 1 - .5 * cost / pierce;
    }

    /** What a hit does: energy goes with the square of the speed, wounding with a little less than that. */
    public static float damage(Round round, double metersPerSecond) {
        double share = metersPerSecond / round.speed();
        return (float) (round.damage() * Math.clamp(Math.pow(share, 1.4), .1, 1.25));
    }

    /** The armor level that just stops the round at this speed. Half of the speed it is made for costs one level; more than that speed gains none. */
    public static double pierce(Round round, double metersPerSecond) {
        return Math.max(0, round.pierce() - 2 * (1 - Math.min(1, metersPerSecond / (round.speed() * round.velocity()))));
    }
}
