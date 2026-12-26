package com.itmecasey.oa.gun;

/**
 * Pure-Java subtle idle breathing and micro-sway offsets for first-person and third-person views.
 * Zero-NaN and smooth across all inputs; fades out when moving or aiming and softens when crouched or prone.
 */
public final class IdleAnim {
    public record Offsets(
            float chestPitch,
            float armDrop,
            float headYaw,
            float fpBobX,
            float fpBobY,
            float fpRoll
    ) {
        public static final Offsets ZERO = new Offsets(0.0F, 0.0F, 0.0F, 0.0F, 0.0F, 0.0F);
    }

    /** Breathing cycle frequency in Hz (roughly one calm breath every ~3.4 seconds). */
    public static final float BREATH_FREQ_HZ = 0.295F;
    /** Subtle weight-shift / drift frequency in Hz (slower than breathing so motion never feels robotic). */
    public static final float DRIFT_FREQ_HZ = 0.14F;

    private static final float TWO_PI = (float) (Math.PI * 2.0);

    private IdleAnim() {
    }

    /**
     * Computes idle offsets with no aiming suppression (convenience overload for third-person or hip-fire).
     *
     * @param timeSeconds  monotonically increasing time in seconds
     * @param movingFactor 0 when standing still, 1 when moving at full walk/sprint speed
     * @param stanceIndex  0 = STAND, 1 = CROUCH, 2 = PRONE (invalid values clamp safely to STAND)
     */
    public static Offsets sample(double timeSeconds, float movingFactor, int stanceIndex) {
        return sample(timeSeconds, movingFactor, stanceIndex, 0.0F);
    }

    /**
     * Computes idle breathing and micro-sway offsets.
     *
     * @param timeSeconds  monotonically increasing time in seconds
     * @param movingFactor 0 when standing still, 1 when moving at full walk/sprint speed
     * @param stanceIndex  0 = STAND, 1 = CROUCH, 2 = PRONE (invalid values clamp safely to STAND)
     * @param aimFactor    0 when not aiming (hip), 1 when fully aiming down sights (suppresses micro-sway)
     */
    public static Offsets sample(double timeSeconds, float movingFactor, int stanceIndex, float aimFactor) {
        double t = Double.isFinite(timeSeconds) ? timeSeconds : 0.0;
        float move = Float.isFinite(movingFactor) ? clamp01(movingFactor) : 1.0F;
        float aim = Float.isFinite(aimFactor) ? clamp01(aimFactor) : 1.0F;

        // Smooth fade-out as player moves (zero once movingFactor >= 1)
        float idleWeight = smoothstep(1.0F - move);
        // Aiming suppresses micro-sway strongly so shots stay dead steady
        float aimSuppress = 1.0F - smoothstep(aim);
        // Soften further in crouch and prone so prone stays rock-solid
        float stanceWeight = stanceScale(stanceIndex);

        float tpWeight = idleWeight * stanceWeight;
        float fpWeight = tpWeight * aimSuppress;

        if (tpWeight <= 1e-6F) {
            return Offsets.ZERO;
        }

        // Wrap phase with modulo to preserve precision even after long uptime
        double breathPhase = (t * BREATH_FREQ_HZ) % 1.0;
        double driftPhase = (t * DRIFT_FREQ_HZ) % 1.0;
        if (breathPhase < 0.0) {
            breathPhase += 1.0;
        }
        if (driftPhase < 0.0) {
            driftPhase += 1.0;
        }

        float b = (float) Math.sin(breathPhase * TWO_PI);
        float d = (float) Math.sin(driftPhase * TWO_PI + 0.7);
        float d2 = (float) Math.cos(driftPhase * TWO_PI * 1.5 + 1.9);

        // Third-person gentle breathing (radians for rotations, model pixels for arm drop)
        float chestPitch = b * 0.022F * tpWeight;
        float armDrop = b * 0.14F * tpWeight;
        float headYaw = (d * 0.045F + d2 * 0.015F) * tpWeight;

        // First-person held-gun subtle breathing & micro-sway (blocks and degrees)
        float fpBobX = d * 0.0045F * fpWeight;
        float fpBobY = (b * 0.0065F + d2 * 0.0015F) * fpWeight;
        float fpRoll = (d * 0.35F + b * 0.12F) * fpWeight;

        return new Offsets(chestPitch, armDrop, headYaw, fpBobX, fpBobY, fpRoll);
    }

    /** Softens idle amplitude by stance: STAND = 1.0, CROUCH = 0.65, PRONE = 0.28. */
    public static float stanceScale(int stanceIndex) {
        return switch (stanceIndex) {
            case 1 -> 0.65F; // CROUCH
            case 2 -> 0.28F; // PRONE
            default -> 1.0F; // STAND (and safe fallback)
        };
    }

    private static float clamp01(float x) {
        return x < 0.0F ? 0.0F : Math.min(1.0F, x);
    }

    private static float smoothstep(float x) {
        float c = clamp01(x);
        return c * c * (3.0F - 2.0F * c);
    }
}
