package com.itmecasey.oa.gun;

/**
 * Pure-Java additive third-person animation poses that complement vanilla movement without
 * overriding OperatorsArmory weapon poses, stances, or OperatorsInfirmary item-use animations.
 * Zero-NaN and finite across all inputs.
 */
public final class ExtraPoses {
    /**
     * Joint rotation deltas in radians (Minecraft model space).
     * Negative {@code xRot} on an arm/forearm raises or bends it forward/upward;
     * positive {@code xRot} on a shin bends the knee backward.
     */
    public record Pose(
            float rightArmX,
            float rightArmY,
            float rightArmZ,
            float leftArmX,
            float leftArmY,
            float leftArmZ,
            float rightLegX,
            float leftLegX,
            float rightElbowX,
            float leftElbowX,
            float rightKneeX,
            float leftKneeX
    ) {
        public static final Pose ZERO = new Pose(
                0.0F, 0.0F, 0.0F,
                0.0F, 0.0F, 0.0F,
                0.0F, 0.0F,
                0.0F, 0.0F,
                0.0F, 0.0F
        );

        /** Mirrors left and right arm/leg channels (negating yaw and roll for symmetry). */
        public Pose mirror() {
            return new Pose(
                    leftArmX, -leftArmY, -leftArmZ,
                    rightArmX, -rightArmY, -rightArmZ,
                    leftLegX, rightLegX,
                    leftElbowX, rightElbowX,
                    leftKneeX, rightKneeX
            );
        }
    }

    private ExtraPoses() {
    }

    /**
     * Ladder climbing pose: alternating contralateral arm reach and knee/leg drive scaled smoothly
     * by vertical climb speed. Returns {@link Pose#ZERO} when paused ({@code speed <= 0}).
     *
     * @param phase climb cycle phase in radians (typically proportional to entity Y position)
     * @param speed normalized climb speed in {@code [0, 1]} (0 = paused on ladder, 1 = full climb)
     */
    public static Pose climb(float phase, float speed) {
        if (!Float.isFinite(speed) || speed <= 1e-4F) {
            return Pose.ZERO;
        }
        float p = Float.isFinite(phase) ? phase : 0.0F;
        float w = smoothstep(clamp01(speed));

        float reach = (float) Math.sin(p);
        float rArmUp = reach;
        float lArmUp = -reach;
        // Contralateral leg drive: right leg lifts as left arm reaches up, and vice versa
        float rLegUp = -reach;
        float lLegUp = reach;

        float rightArmX = (-1.55F - 0.55F * rArmUp) * w;
        float leftArmX = (-1.55F - 0.55F * lArmUp) * w;
        float rightArmZ = 0.10F * w;
        float leftArmZ = -0.10F * w;

        float rightLegX = (-0.28F - 0.52F * rLegUp) * w;
        float leftLegX = (-0.28F - 0.52F * lLegUp) * w;

        float rightElbowX = (-0.35F - 0.25F * Math.max(0.0F, -rArmUp)) * w;
        float leftElbowX = (-0.35F - 0.25F * Math.max(0.0F, -lArmUp)) * w;
        float rightKneeX = (0.30F + 0.55F * Math.max(0.0F, rLegUp)) * w;
        float leftKneeX = (0.30F + 0.55F * Math.max(0.0F, lLegUp)) * w;

        return new Pose(
                rightArmX, 0.0F, rightArmZ,
                leftArmX, 0.0F, leftArmZ,
                rightLegX, leftLegX,
                rightElbowX, leftElbowX,
                rightKneeX, leftKneeX
        );
    }

    /**
     * Subtle raised forearm carry pose for torches and lanterns so they stay clear of the body.
     *
     * @param rightHand {@code true} for the right arm, {@code false} for the left arm
     */
    public static Pose holdLight(boolean rightHand) {
        if (rightHand) {
            return new Pose(
                    -0.52F, -0.08F, 0.06F,
                    0.0F, 0.0F, 0.0F,
                    0.0F, 0.0F,
                    -0.45F, 0.0F,
                    0.0F, 0.0F
            );
        }
        return new Pose(
                0.0F, 0.0F, 0.0F,
                -0.52F, 0.08F, -0.06F,
                0.0F, 0.0F,
                0.0F, -0.45F,
                0.0F, 0.0F
        );
    }

    /**
     * Gentle bobbing hand-to-mouth pose for vanilla food/drink items (right-hand canonical).
     * Call {@link Pose#mirror()} when the item is held in the offhand.
     * Returns {@link Pose#ZERO} when {@code useTicks <= 0}.
     *
     * @param useTicks ticks elapsed since starting to use the item
     * @param isDrink  {@code true} for steady high drinking motion, {@code false} for rhythmic eating bob
     */
    public static Pose consume(float useTicks, boolean isDrink) {
        if (!Float.isFinite(useTicks) || useTicks <= 1e-4F) {
            return Pose.ZERO;
        }
        float ramp = smoothstep(clamp01(useTicks / 4.0F));
        float armX;
        float armY;
        float armZ;
        float elbowX;

        if (isDrink) {
            float sip = (float) Math.sin(useTicks * 0.42F);
            armX = (-1.58F - 0.05F * sip) * ramp;
            armY = -0.42F * ramp;
            armZ = 0.10F * ramp;
            elbowX = (-0.68F - 0.04F * sip) * ramp;
        } else {
            float bob = (float) Math.sin(useTicks * 0.95F);
            armX = (-1.25F - 0.14F * bob) * ramp;
            armY = -0.35F * ramp;
            armZ = 0.04F * ramp;
            elbowX = (-0.55F - 0.12F * bob) * ramp;
        }

        return new Pose(
                armX, armY, armZ,
                0.0F, 0.0F, 0.0F,
                0.0F, 0.0F,
                elbowX, 0.0F,
                0.0F, 0.0F
        );
    }

    private static float clamp01(float x) {
        return x < 0.0F ? 0.0F : Math.min(1.0F, x);
    }

    private static float smoothstep(float x) {
        float c = clamp01(x);
        return c * c * (3.0F - 2.0F * c);
    }
}
