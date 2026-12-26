package com.itmecasey.oa.gun;

/** What is left in somebody's legs and arms, each from 0 to 1. Changes once a tick. */
public final class Stamina {
    /** Legs that ran out sprint again when they are back to this. */
    private static final float RESTED = .25F;
    /** Arms under this begin to shake. */
    private static final float SHAKY = .35F;
    private static final float SPRINT = 1 / 440F;
    private static final float JUMP = 1 / 22F;
    private static final float AIM = 1 / 420F;
    private static final float LEGS_BACK = 1 / 180F;
    private static final float ARMS_BACK = 1 / 110F;
    /** Ticks before anything comes back. */
    private static final int LEGS_WAIT = 20;
    private static final int ARMS_WAIT = 10;

    private float legs = 1;
    private float arms = 1;
    private int legsWait;
    private int armsWait;
    private boolean winded;

    public float legs() {
        return legs;
    }

    public float arms() {
        return arms;
    }

    /** Too tired to sprint. */
    public boolean winded() {
        return winded;
    }

    public void tick(boolean sprinting, double held, double kilograms) {
        tick(sprinting, held, kilograms, Effort.NONE);
    }

    /** {@code held} is the share of the full effort that aiming takes: 0 when not aiming or when something else carries the gun. {@code kilograms} is all that is carried. */
    public void tick(boolean sprinting, double held, double kilograms, Effort effort) {
        tick(sprinting, held, kilograms, effort, 0, 0, 0);
    }

    /** Same as {@link #tick(boolean, double, double, Effort)}, with configurable encumbrance thresholds when {@code maxKg > 0}. */
    public void tick(boolean sprinting, double held, double kilograms, Effort effort, double lightKg, double heavyKg, double maxKg) {
        float loadFactor = maxKg > 0 ? load(kilograms, lightKg, heavyKg, maxKg) : load(kilograms);
        if (sprinting && !winded) {
            legs(SPRINT * loadFactor * effort.legs());
        } else if (--legsWait < 0) {
            legs = Math.min(1, legs + LEGS_BACK * effort.back());
            winded &= legs < RESTED;
        }
        if (held > 0) {
            arms((float) (AIM * held * loadFactor * effort.arms()));
        } else if (--armsWait < 0) {
            arms = Math.min(1, arms + ARMS_BACK * effort.back());
        }
    }

    public void jump(double kilograms) {
        jump(kilograms, Effort.NONE);
    }

    public void jump(double kilograms, Effort effort) {
        jump(kilograms, effort, 0, 0, 0);
    }

    public void jump(double kilograms, Effort effort, double lightKg, double heavyKg, double maxKg) {
        float loadFactor = maxKg > 0 ? load(kilograms, lightKg, heavyKg, maxKg) : load(kilograms);
        legs(JUMP * loadFactor * effort.legs());
    }

    /** Takes a blow out of the arms. The share of its strength that is left for it: half when there was nothing in them. */
    public float strike(float cost) {
        return strike(cost, Effort.NONE);
    }

    public float strike(float cost, Effort effort) {
        float share = cost <= 0 ? 1 : .5F + .5F * Math.min(1, arms / cost);
        arms(cost * effort.arms());
        return share;
    }

    /** How much arms with this left in them shake, 0 to 1. */
    public static float shake(float arms) {
        return Math.clamp(1 - arms / SHAKY, 0, 1);
    }

    private static float load(double kilograms) {
        return (float) (1 + Math.clamp(kilograms, 0, 40) * .06);
    }

    private static float load(double kilograms, double lightKg, double heavyKg, double maxKg) {
        if (kilograms <= 0) {
            return 1;
        }
        double light = Math.max(1.0, lightKg);
        double heavy = Math.max(light + 0.01, heavyKg);
        double max = Math.max(heavy + 0.01, maxKg);
        if (kilograms <= light) {
            return (float) (1 + (kilograms / light) * 0.8);
        }
        if (kilograms <= heavy) {
            return (float) (1.8 + ((kilograms - light) / (heavy - light)) * 1.2);
        }
        if (kilograms <= max) {
            return (float) (3.0 + ((kilograms - heavy) / (max - heavy)) * 2.0);
        }
        return 5.0F;
    }

    private void legs(float cost) {
        legs = Math.max(0, legs - cost);
        legsWait = LEGS_WAIT;
        winded |= legs == 0;
    }

    private void arms(float cost) {
        arms = Math.max(0, arms - cost);
        armsWait = ARMS_WAIT;
    }
}
