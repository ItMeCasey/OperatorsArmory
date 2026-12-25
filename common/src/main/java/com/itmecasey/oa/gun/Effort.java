package com.itmecasey.oa.gun;

/**
 * What changes how somebody tires. {@code legs} and {@code arms} multiply what effort costs them, {@code back} how fast strength returns and {@code sway}
 * how far tired arms move the sights; all are 1 for no change. {@code shake}, from 0 to 1, moves the sights of rested arms too.
 */
public record Effort(float legs, float arms, float back, float sway, float shake) {
    public static final Effort NONE = new Effort(1, 1, 1, 1, 0);
    private static final float MOST = 100;

    public Effort {
        if (!(in(legs, MOST) && in(arms, MOST) && in(back, MOST) && in(sway, MOST) && in(shake, 1))) {
            throw new IllegalArgumentException("legs, arms, back and sway must be from 0 to 100 and shake from 0 to 1");
        }
    }

    private static boolean in(float value, float most) {
        return value >= 0 && value <= most;
    }

    /** How far off a mob aims under this, 0 to 1: its arms never tire, so what would widen a tired player's sway counts for itself. */
    public float astray() {
        return Math.min(1, shake + Math.max(0, sway - 1) * .5F);
    }

    /** Both at once. */
    public Effort and(Effort other) {
        return new Effort(Math.min(MOST, legs * other.legs), Math.min(MOST, arms * other.arms), Math.min(MOST, back * other.back), Math.min(MOST, sway * other.sway),
                Math.min(1, shake + other.shake));
    }

    /** How much the sights move, 0 to 1, for arms that shake this much by themselves. */
    public static float shake(float tired, float sway, float shake) {
        return Math.clamp(tired * sway + shake, 0, 1);
    }
}
