package com.itmecasey.oa.gun;

/**
 * Pure-Java spring-damper aim punch (camera flinch/kick on taking damage).
 * Zero-NaN, strictly bounded so it never flips the camera, and recovers smoothly
 * back to zero within roughly 0.25-0.45 seconds.
 *
 * <p>Sign convention: positive {@code pitch} represents an upward kick (callers using
 * Minecraft's screen pitch subtract it). {@code yaw} and {@code roll} swing either side
 * deterministically based on the impulse seed.
 */
public final class AimPunch {
    public record Offsets(float pitch, float yaw, float roll) {
        public static final Offsets ZERO = new Offsets(0.0F, 0.0F, 0.0F);
    }

    /** Hard bounds in degrees so heavy/repeated hits never flip the camera absurdly. */
    public static final float MAX_PITCH = 9.0F;
    public static final float MAX_YAW = 6.0F;
    public static final float MAX_ROLL = 7.0F;

    /** Spring natural frequency (rad/s) and damping ratio for crisp snap-and-settle. */
    public static final float OMEGA = 18.0F;
    public static final float STIFFNESS = OMEGA * OMEGA;
    public static final float DAMPING_RATIO = 0.92F;
    public static final float DAMPING = 2.0F * DAMPING_RATIO * OMEGA;

    /** Maximum substep for numerical stability even across frame hitches. */
    private static final float MAX_SUBSTEP = 1.0F / 120.0F;
    private static final float MAX_DT = 0.1F;
    private static final float SETTLE_POS = 1.0e-3F;
    private static final float SETTLE_VEL = 1.0e-2F;

    /** Damage value (half-hearts) that yields a full baseline punch before heavy scaling. */
    public static final float REFERENCE_DAMAGE = 8.0F;
    /** Multiplier applied when a hit is classified as heavy (big hit / armor crack). */
    public static final float HEAVY_MULTIPLIER = 1.45F;

    private float pitch;
    private float yaw;
    private float roll;
    private float pitchVel;
    private float yawVel;
    private float rollVel;

    public AimPunch() {
    }

    /**
     * Applies a crisp directional kick for an incoming hit.
     *
     * @param damage raw damage taken in half-hearts (values <= 0 or non-finite are ignored)
     * @param heavy  true for heavy hits / big damage / armor cracks
     * @param seed   deterministic seed varying yaw/roll direction and subtle pitch magnitude
     */
    public void impulse(float damage, boolean heavy, long seed) {
        if (!Float.isFinite(damage) || damage <= 0.0F) {
            return;
        }

        // Non-linear curve: light grazes give a subtle jolt, heavy hits punch noticeably harder.
        float norm = Math.min(2.5F, damage / REFERENCE_DAMAGE);
        float strength = (float) Math.sqrt(norm);
        if (heavy) {
            strength *= HEAVY_MULTIPLIER;
        }

        long h1 = mix(seed);
        long h2 = mix(seed ^ 0x9E3779B97F4A7C15L);
        long h3 = mix(seed ^ 0xD1B54A32D192ED03L);

        float pitchVar = 0.80F + 0.35F * unit(h1);
        float yawMag = 0.45F + 0.55F * unit(h2);
        float rollMag = 0.55F + 0.45F * unit(h3);

        float yawSign = (h2 & 1L) == 0L ? 1.0F : -1.0F;
        // Tilt roll in the same direction as yaw snap most of the time for visceral head-whip feel.
        float rollSign = (h3 & 3L) == 0L ? -yawSign : yawSign;

        float dPitch = 4.6F * strength * pitchVar;
        float dYaw = 2.8F * strength * yawMag * yawSign;
        float dRoll = 3.6F * strength * rollMag * rollSign;

        // Instant positional snap so the very first frame shows immediate impact.
        pitch = clamp(pitch + dPitch, -MAX_PITCH, MAX_PITCH);
        yaw = clamp(yaw + dYaw, -MAX_YAW, MAX_YAW);
        roll = clamp(roll + dRoll, -MAX_ROLL, MAX_ROLL);

        // Add subtle follow-through velocity, capped to avoid overshooting hard limits.
        pitchVel = clamp(pitchVel + dPitch * 3.5F, -MAX_PITCH * 12.0F, MAX_PITCH * 12.0F);
        yawVel = clamp(yawVel + dYaw * 3.0F, -MAX_YAW * 12.0F, MAX_YAW * 12.0F);
        rollVel = clamp(rollVel + dRoll * 3.2F, -MAX_ROLL * 12.0F, MAX_ROLL * 12.0F);
    }

    /**
     * Advances the spring-damper recovery model by {@code dt} seconds.
     */
    public void tick(float dt) {
        if (!Float.isFinite(dt) || dt <= 0.0F) {
            return;
        }
        if (!isActive()) {
            return;
        }

        float remaining = Math.min(dt, MAX_DT);
        while (remaining > 0.0F) {
            float step = Math.min(remaining, MAX_SUBSTEP);
            remaining -= step;

            pitchVel += (-STIFFNESS * pitch - DAMPING * pitchVel) * step;
            pitch = clamp(pitch + pitchVel * step, -MAX_PITCH, MAX_PITCH);

            yawVel += (-STIFFNESS * yaw - DAMPING * yawVel) * step;
            yaw = clamp(yaw + yawVel * step, -MAX_YAW, MAX_YAW);

            rollVel += (-STIFFNESS * roll - DAMPING * rollVel) * step;
            roll = clamp(roll + rollVel * step, -MAX_ROLL, MAX_ROLL);
        }

        if (isSettled(pitch, pitchVel)) {
            pitch = 0.0F;
            pitchVel = 0.0F;
        }
        if (isSettled(yaw, yawVel)) {
            yaw = 0.0F;
            yawVel = 0.0F;
        }
        if (isSettled(roll, rollVel)) {
            roll = 0.0F;
            rollVel = 0.0F;
        }
    }

    public float pitch() {
        return pitch;
    }

    public float yaw() {
        return yaw;
    }

    public float roll() {
        return roll;
    }

    public Offsets offsets() {
        return isActive() ? new Offsets(pitch, yaw, roll) : Offsets.ZERO;
    }

    public boolean isActive() {
        return pitch != 0.0F || yaw != 0.0F || roll != 0.0F
                || pitchVel != 0.0F || yawVel != 0.0F || rollVel != 0.0F;
    }

    public void reset() {
        pitch = 0.0F;
        yaw = 0.0F;
        roll = 0.0F;
        pitchVel = 0.0F;
        yawVel = 0.0F;
        rollVel = 0.0F;
    }

    private static boolean isSettled(float pos, float vel) {
        return Math.abs(pos) < SETTLE_POS && Math.abs(vel) < SETTLE_VEL;
    }

    private static float clamp(float value, float min, float max) {
        if (!Float.isFinite(value)) {
            return 0.0F;
        }
        return value < min ? min : Math.min(max, value);
    }

    /** SplitMix64 finalizer for clean deterministic bit dispersion. */
    private static long mix(long z) {
        z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L;
        z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
        return z ^ (z >>> 31);
    }

    /** Maps mixed bits deterministically into [0, 1). */
    private static float unit(long h) {
        return ((h >>> 40) & 0xFFFFFFL) / (float) (1 << 24);
    }
}
