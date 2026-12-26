package com.itmecasey.oa.gun;

/**
 * Tarkov-style player stances and variable walk speed math.
 * Pure Java so both common unit tests and game modules share the exact numbers.
 */
public enum Stance {
    STAND(1.8F, 1.62F, 1.0F, 1.0F, 1.0F, 1.0F),
    CROUCH(1.35F, 1.18F, 0.62F, 0.78F, 0.75F, 0.55F),
    PRONE(0.60F, 0.45F, 0.30F, 0.52F, 0.45F, 0.30F);

    public static final float MIN_WALK_SPEED = 0.25F;
    public static final float MAX_WALK_SPEED = 1.0F;
    public static final float WALK_SPEED_STEP = 0.075F;
    public static final float DEFAULT_WALK_SPEED = 1.0F;

    private final float height;
    private final float eyeHeight;
    private final float speedMultiplier;
    private final float recoilMultiplier;
    private final float swayMultiplier;
    private final float noiseMultiplier;

    Stance(float height, float eyeHeight, float speedMultiplier, float recoilMultiplier, float swayMultiplier, float noiseMultiplier) {
        this.height = height;
        this.eyeHeight = eyeHeight;
        this.speedMultiplier = speedMultiplier;
        this.recoilMultiplier = recoilMultiplier;
        this.swayMultiplier = swayMultiplier;
        this.noiseMultiplier = noiseMultiplier;
    }

    public float height() {
        return height;
    }

    public float eyeHeight() {
        return eyeHeight;
    }

    public float speedMultiplier() {
        return speedMultiplier;
    }

    public float recoilMultiplier() {
        return recoilMultiplier;
    }

    public float swayMultiplier() {
        return swayMultiplier;
    }

    public float noiseMultiplier() {
        return noiseMultiplier;
    }

    /** Numeric wire ID (0 = STAND, 1 = CROUCH, 2 = PRONE). */
    public int id() {
        return ordinal();
    }

    public static Stance fromId(int id) {
        Stance[] values = values();
        return id >= 0 && id < values.length ? values[id] : STAND;
    }

    /** Pressing the key for the current stance stands back up; otherwise switches to the target stance. */
    public Stance toggle(Stance target) {
        return this == target ? STAND : target;
    }

    /** Combined movement speed factor from stance and variable walk speed slider. */
    public float combinedSpeed(float walkSpeed) {
        return speedMultiplier * clampWalkSpeed(walkSpeed);
    }

    /** Combined footstep/movement noise factor from stance and variable walk speed slider. */
    public float combinedNoise(float walkSpeed) {
        return noiseMultiplier * clampWalkSpeed(walkSpeed);
    }

    /** Clamps a variable walk speed into [{@link #MIN_WALK_SPEED}, {@link #MAX_WALK_SPEED}]. */
    public static float clampWalkSpeed(float speed) {
        if (!Float.isFinite(speed)) {
            return DEFAULT_WALK_SPEED;
        }
        return Math.max(MIN_WALK_SPEED, Math.min(MAX_WALK_SPEED, speed));
    }

    /** Steps walk speed up or down from a mouse wheel delta. */
    public static float stepWalkSpeed(float current, double scrollDelta) {
        float clamped = clampWalkSpeed(current);
        if (scrollDelta == 0.0 || !Double.isFinite(scrollDelta)) {
            return clamped;
        }
        float dir = scrollDelta > 0.0 ? 1.0F : -1.0F;
        return clampWalkSpeed(clamped + dir * WALK_SPEED_STEP);
    }

    /**
     * Toggles between minimum quiet speed and the player's last non-minimum speed.
     * If already at minimum (within epsilon), restores {@code lastSpeed} (or {@link #DEFAULT_WALK_SPEED} if that was also minimum).
     */
    public static float toggleSlowWalk(float current, float lastSpeed) {
        float c = clampWalkSpeed(current);
        if (c <= MIN_WALK_SPEED + 1e-4F) {
            float restore = clampWalkSpeed(lastSpeed);
            return restore <= MIN_WALK_SPEED + 1e-4F ? DEFAULT_WALK_SPEED : restore;
        }
        return MIN_WALK_SPEED;
    }
}
