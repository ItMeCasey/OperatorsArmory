package com.itmecasey.oa.gun;

/**
 * Pure-Java elbow and knee bend solver for segmented player limbs.
 * Angles are in radians in Minecraft model space:
 * <ul>
 *   <li>Negative {@code xRot} on a forearm bends the elbow forward/upward toward the chest.</li>
 *   <li>Positive {@code xRot} on a shin bends the knee backward (calf toward thigh).</li>
 * </ul>
 */
public final class LimbJoints {
    public record Angles(
            float rightElbowX,
            float rightElbowY,
            float rightElbowZ,
            float leftElbowX,
            float leftElbowY,
            float leftElbowZ,
            float rightKneeX,
            float leftKneeX
    ) {
        public static final Angles ZERO = new Angles(0.0F, 0.0F, 0.0F, 0.0F, 0.0F, 0.0F, 0.0F, 0.0F);
    }

    private LimbJoints() {
    }

    /**
     * Computes natural elbow and knee bends from stance, walk cycle, and weapon hold pose name.
     *
     * @param stanceIndex  0 = STAND, 1 = CROUCH, 2 = PRONE
     * @param walkPos      entity walk animation position in radians
     * @param walkSpeed    entity walk animation speed (0 when standing still, up to ~1 when sprinting)
     * @param holdPoseName enum name of {@code Body.HoldPose} ({@code "NONE"}, {@code "PISTOL"}, {@code "RIFLE"}, etc.)
     * @param crouched     true when vanilla sneak pose is active
     */
    public static Angles sample(int stanceIndex, float walkPos, float walkSpeed, String holdPoseName, boolean crouched) {
        float pos = Float.isFinite(walkPos) ? walkPos : 0.0F;
        float speed = Float.isFinite(walkSpeed) ? Math.max(0.0F, Math.min(1.5F, walkSpeed)) : 0.0F;
        float walkWeight = Math.min(1.0F, speed);

        // Subtle natural resting elbow curve
        float rElbowX = -0.16F;
        float rElbowY = 0.0F;
        float rElbowZ = 0.0F;
        float lElbowX = -0.16F;
        float lElbowY = 0.0F;
        float lElbowZ = 0.0F;

        // Subtle stride knee flexion: each knee bends backward during its swing/recovery phase
        float rStride = (float) Math.max(0.0, Math.sin(pos));
        float lStride = (float) Math.max(0.0, -Math.sin(pos));
        float rKneeX = 0.05F + rStride * 0.52F * walkWeight;
        float lKneeX = 0.05F + lStride * 0.52F * walkWeight;

        // Stance adjustments
        if (stanceIndex == Stance.CROUCH.id() || crouched) {
            rKneeX += 0.58F;
            lKneeX += 0.58F;
            rElbowX -= 0.12F;
            lElbowX -= 0.12F;
        } else if (stanceIndex == Stance.PRONE.id()) {
            // Natural prone resting elbows and slightly bent trailing knees
            rElbowX = -0.68F;
            lElbowX = -0.68F;
            rKneeX = 0.22F + rStride * 0.18F * walkWeight;
            lKneeX = 0.22F + lStride * 0.18F * walkWeight;
        }

        // Weapon hold pose elbow bends (trigger arm slightly bent, support arm bent across to handguard/slide)
        if (holdPoseName != null) {
            switch (holdPoseName) {
                case "PISTOL" -> {
                    rElbowX = -0.14F;
                    rElbowY = -0.06F;
                    lElbowX = -0.26F;
                    lElbowY = 0.18F;
                }
                case "RIFLE" -> {
                    rElbowX = -0.20F;
                    rElbowY = -0.08F;
                    lElbowX = -0.44F;
                    lElbowY = 0.26F;
                }
                case "BULLPUP" -> {
                    rElbowX = -0.24F;
                    rElbowY = -0.10F;
                    lElbowX = -0.48F;
                    lElbowY = 0.30F;
                }
                case "SHOTGUN" -> {
                    rElbowX = -0.22F;
                    rElbowY = -0.08F;
                    lElbowX = -0.42F;
                    lElbowY = 0.22F;
                }
                case "LMG" -> {
                    rElbowX = -0.26F;
                    rElbowY = -0.06F;
                    lElbowX = -0.50F;
                    lElbowY = 0.20F;
                }
                case "MELEE" -> {
                    rElbowX = -0.42F;
                    rElbowZ = -0.08F;
                    lElbowX = -0.28F;
                }
                case "GRENADE" -> {
                    rElbowX = -0.52F;
                    rElbowZ = -0.12F;
                    lElbowX = -0.34F;
                    lElbowY = 0.16F;
                }
                default -> {
                    // NONE: keep resting / stance / walk elbow bend
                }
            }
        }

        return new Angles(
                clamp(rElbowX, -1.6F, 0.2F),
                clamp(rElbowY, -0.8F, 0.8F),
                clamp(rElbowZ, -0.8F, 0.8F),
                clamp(lElbowX, -1.6F, 0.2F),
                clamp(lElbowY, -0.8F, 0.8F),
                clamp(lElbowZ, -0.8F, 0.8F),
                clamp(rKneeX, 0.0F, 1.8F),
                clamp(lKneeX, 0.0F, 1.8F)
        );
    }

    private static float clamp(float x, float min, float max) {
        if (!Float.isFinite(x)) {
            return 0.0F;
        }
        return x < min ? min : Math.min(max, x);
    }
}
