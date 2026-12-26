package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.Body;
import com.itmecasey.oa.client.SegmentedLimbs;
import com.itmecasey.oa.gun.ExtraPoses;
import com.itmecasey.oa.gun.IdleAnim;
import com.itmecasey.oa.gun.LimbJoints;
import com.itmecasey.oa.gun.Stance;
import com.itmecasey.oa.neoforge.NeoForgeClient;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.util.Mth;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Applies Tarkov-style crouch/prone body poses, per-weapon-class arm poses, and segmented elbow/knee joints. */
@Mixin(PlayerModel.class)
abstract class PlayerModelMixin {
    @Unique
    private boolean oa$jointsBuilt;
    @Unique
    private boolean oa$jointsActive;
    @Unique
    private List<ModelPart.Cube> oa$origRightArm, oa$origLeftArm, oa$origRightLeg, oa$origLeftLeg;
    @Unique
    private List<ModelPart.Cube> oa$origRightSleeve, oa$origLeftSleeve, oa$origRightPants, oa$origLeftPants;
    @Unique
    private SegmentedLimbs.Split oa$splitRightArm, oa$splitLeftArm, oa$splitRightLeg, oa$splitLeftLeg;
    @Unique
    private SegmentedLimbs.Split oa$splitRightSleeve, oa$splitLeftSleeve, oa$splitRightPants, oa$splitLeftPants;
    @Unique
    private ModelPart oa$rightForearm, oa$leftForearm, oa$rightShin, oa$leftShin;
    @Unique
    private ModelPart oa$rightSleeveLower, oa$leftSleeveLower, oa$rightPantsLower, oa$leftPantsLower;

    @Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V", at = @At("TAIL"))
    private void oa$stanceAndHold(AvatarRenderState state, CallbackInfo info) {
        PlayerModel model = (PlayerModel) (Object) this;
        Stance stance = state.getRenderDataOrDefault(NeoForgeClient.STANCE, Stance.STAND);
        Body.HoldPose hold = state.getRenderDataOrDefault(NeoForgeClient.HOLD_POSE, Body.HoldPose.NONE);
        Body.ExtraAnim extra = state.getRenderDataOrDefault(NeoForgeClient.EXTRA_ANIM, Body.ExtraAnim.NONE);
        ExtraPoses.Pose extraPose = ExtraPoses.Pose.ZERO;

        if (stance == Stance.CROUCH && !state.isCrouching) {
            model.body.xRot = 0.45F;
            model.rightLeg.z = 4.0F;
            model.leftLeg.z = 4.0F;
            model.rightLeg.y = 12.2F;
            model.leftLeg.y = 12.2F;
            model.rightLeg.xRot -= 0.35F;
            model.leftLeg.xRot -= 0.35F;
            model.head.y = 3.2F;
            model.body.y = 3.2F;
            model.rightArm.y = 5.2F;
            model.leftArm.y = 5.2F;
        } else if (stance == Stance.PRONE) {
            // Player is rotated horizontal in Body.tip; tilt head back so they look forward along the ground
            model.head.xRot -= 0.72F;
            model.body.xRot = 0.0F;
            model.rightLeg.xRot *= 0.25F;
            model.leftLeg.xRot *= 0.25F;
        }

        // Subtle third-person breathing chest/shoulder/arm bob and relaxed head drift when standing still
        float move = Mth.clamp(state.walkAnimationSpeed * 2.5F, 0.0F, 1.0F);
        IdleAnim.Offsets idle = IdleAnim.sample(state.ageInTicks / 20.0, move, stance.id());
        if (idle.chestPitch() != 0.0F || idle.armDrop() != 0.0F || idle.headYaw() != 0.0F) {
            model.body.xRot += idle.chestPitch();
            model.head.yRot += idle.headYaw();
            model.rightArm.y += idle.armDrop();
            model.leftArm.y += idle.armDrop();
        }

        if (hold != Body.HoldPose.NONE) {
            float pitch = state.xRot * Mth.DEG_TO_RAD;
            ModelPart right = model.rightArm;
            ModelPart left = model.leftArm;
            switch (hold) {
                case PISTOL -> {
                    right.xRot = -1.45F + pitch;
                    right.yRot = -0.10F;
                    right.zRot = 0.0F;
                    left.xRot = -1.42F + pitch;
                    left.yRot = 0.42F;
                    left.zRot = 0.0F;
                }
                case RIFLE -> {
                    right.xRot = -1.42F + pitch;
                    right.yRot = -0.15F;
                    right.zRot = 0.0F;
                    left.xRot = -1.35F + pitch;
                    left.yRot = 0.55F;
                    left.zRot = 0.0F;
                }
                case BULLPUP -> {
                    right.xRot = -1.38F + pitch;
                    right.yRot = -0.18F;
                    right.zRot = 0.0F;
                    left.xRot = -1.32F + pitch;
                    left.yRot = 0.62F;
                    left.zRot = 0.0F;
                }
                case SHOTGUN -> {
                    right.xRot = -1.32F + pitch;
                    right.yRot = -0.12F;
                    right.zRot = 0.02F;
                    left.xRot = -1.24F + pitch;
                    left.yRot = 0.48F;
                    left.zRot = -0.10F;
                }
                case LMG -> {
                    right.xRot = -1.20F + pitch;
                    right.yRot = -0.10F;
                    right.zRot = 0.06F;
                    left.xRot = -1.16F + pitch;
                    left.yRot = 0.45F;
                    left.zRot = -0.08F;
                }
                case MELEE -> {
                    right.xRot = -0.85F + pitch * 0.35F;
                    right.yRot = -0.25F;
                    right.zRot = 0.15F;
                    left.xRot = -0.55F;
                    left.yRot = 0.30F;
                    left.zRot = 0.0F;
                }
                case GRENADE -> {
                    right.xRot = -1.75F + pitch * 0.3F;
                    right.yRot = -0.10F;
                    right.zRot = 0.25F;
                    left.xRot = -0.95F;
                    left.yRot = 0.35F;
                    left.zRot = 0.0F;
                }
                default -> {
                }
            }
        } else if (extra != Body.ExtraAnim.NONE && stance != Stance.PRONE) {
            if (extra.climbing() && stance == Stance.STAND && !extra.consuming()) {
                extraPose = ExtraPoses.climb(extra.climbPhase(), extra.climbSpeed());
                if (extraPose != ExtraPoses.Pose.ZERO) {
                    float w = Mth.clamp(extra.climbSpeed(), 0.0F, 1.0F);
                    model.rightArm.xRot = Mth.lerp(w, model.rightArm.xRot, extraPose.rightArmX());
                    model.rightArm.zRot += extraPose.rightArmZ();
                    model.leftArm.xRot = Mth.lerp(w, model.leftArm.xRot, extraPose.leftArmX());
                    model.leftArm.zRot += extraPose.leftArmZ();
                    model.rightLeg.xRot = Mth.lerp(w, model.rightLeg.xRot, extraPose.rightLegX());
                    model.leftLeg.xRot = Mth.lerp(w, model.leftLeg.xRot, extraPose.leftLegX());
                }
            } else {
                float rElbow = 0.0F;
                float lElbow = 0.0F;
                float rArmX = 0.0F, rArmY = 0.0F, rArmZ = 0.0F;
                float lArmX = 0.0F, lArmY = 0.0F, lArmZ = 0.0F;
                boolean applyRight = false;
                boolean applyLeft = false;

                if (extra.lightRight() && !(extra.consuming() && extra.consumeRightHand())) {
                    ExtraPoses.Pose light = ExtraPoses.holdLight(true);
                    rArmX = light.rightArmX();
                    rArmY = light.rightArmY();
                    rArmZ = light.rightArmZ();
                    rElbow = light.rightElbowX();
                    applyRight = true;
                }
                if (extra.lightLeft() && !(extra.consuming() && !extra.consumeRightHand())) {
                    ExtraPoses.Pose light = ExtraPoses.holdLight(false);
                    lArmX = light.leftArmX();
                    lArmY = light.leftArmY();
                    lArmZ = light.leftArmZ();
                    lElbow = light.leftElbowX();
                    applyLeft = true;
                }
                if (extra.consuming()) {
                    ExtraPoses.Pose c = ExtraPoses.consume(extra.consumeTicks(), extra.consumeDrink());
                    if (c != ExtraPoses.Pose.ZERO) {
                        if (extra.consumeRightHand()) {
                            rArmX = c.rightArmX();
                            rArmY = c.rightArmY();
                            rArmZ = c.rightArmZ();
                            rElbow = c.rightElbowX();
                            applyRight = true;
                        } else {
                            ExtraPoses.Pose cm = c.mirror();
                            lArmX = cm.leftArmX();
                            lArmY = cm.leftArmY();
                            lArmZ = cm.leftArmZ();
                            lElbow = cm.leftElbowX();
                            applyLeft = true;
                        }
                    }
                }
                if (applyRight) {
                    model.rightArm.xRot = Mth.lerp(0.85F, model.rightArm.xRot, rArmX);
                    model.rightArm.yRot += rArmY;
                    model.rightArm.zRot += rArmZ;
                }
                if (applyLeft) {
                    model.leftArm.xRot = Mth.lerp(0.85F, model.leftArm.xRot, lArmX);
                    model.leftArm.yRot += lArmY;
                    model.leftArm.zRot += lArmZ;
                }
                if (applyRight || applyLeft) {
                    extraPose = new ExtraPoses.Pose(
                            rArmX, rArmY, rArmZ,
                            lArmX, lArmY, lArmZ,
                            0.0F, 0.0F,
                            rElbow, lElbow,
                            0.0F, 0.0F
                    );
                }
            }
        }

        oa$updateSegmentedLimbs(model, state, stance, hold, extraPose);
    }

    @Unique
    private void oa$updateSegmentedLimbs(PlayerModel model, AvatarRenderState state, Stance stance, Body.HoldPose hold, ExtraPoses.Pose extraPose) {
        boolean want = SegmentedLimbs.enabled();
        if (!want && !oa$jointsBuilt) {
            return;
        }
        if (!oa$jointsBuilt) {
            oa$initJoints(model);
        }
        if (want != oa$jointsActive) {
            oa$setSegmented(model, want);
        }
        if (!want) {
            oa$rightForearm.visible = false;
            oa$leftForearm.visible = false;
            oa$rightShin.visible = false;
            oa$leftShin.visible = false;
            return;
        }

        boolean showBody = !state.isSpectator;
        oa$rightForearm.visible = showBody;
        oa$leftForearm.visible = showBody;
        oa$rightShin.visible = showBody;
        oa$leftShin.visible = showBody;
        oa$rightSleeveLower.visible = state.showRightSleeve;
        oa$leftSleeveLower.visible = state.showLeftSleeve;
        oa$rightPantsLower.visible = state.showRightPants;
        oa$leftPantsLower.visible = state.showLeftPants;

        LimbJoints.Angles a = LimbJoints.sample(
                stance.id(),
                state.walkAnimationPos,
                state.walkAnimationSpeed,
                hold.name(),
                state.isCrouching
        );

        oa$rightForearm.setRotation(a.rightElbowX() + extraPose.rightElbowX() + SegmentedLimbs.extraRightElbowX(), a.rightElbowY(), a.rightElbowZ());
        oa$leftForearm.setRotation(a.leftElbowX() + extraPose.leftElbowX() + SegmentedLimbs.extraLeftElbowX(), a.leftElbowY(), a.leftElbowZ());
        oa$rightShin.setRotation(a.rightKneeX() + extraPose.rightKneeX() + SegmentedLimbs.extraRightKneeX(), 0.0F, 0.0F);
        oa$leftShin.setRotation(a.leftKneeX() + extraPose.leftKneeX() + SegmentedLimbs.extraLeftKneeX(), 0.0F, 0.0F);
    }

    @Unique
    private void oa$initJoints(PlayerModel model) {
        oa$origRightArm = ((ModelPartAccessor) (Object) model.rightArm).oa$cubes();
        oa$origLeftArm = ((ModelPartAccessor) (Object) model.leftArm).oa$cubes();
        oa$origRightLeg = ((ModelPartAccessor) (Object) model.rightLeg).oa$cubes();
        oa$origLeftLeg = ((ModelPartAccessor) (Object) model.leftLeg).oa$cubes();
        oa$origRightSleeve = ((ModelPartAccessor) (Object) model.rightSleeve).oa$cubes();
        oa$origLeftSleeve = ((ModelPartAccessor) (Object) model.leftSleeve).oa$cubes();
        oa$origRightPants = ((ModelPartAccessor) (Object) model.rightPants).oa$cubes();
        oa$origLeftPants = ((ModelPartAccessor) (Object) model.leftPants).oa$cubes();

        oa$splitRightArm = SegmentedLimbs.splitCubes(oa$origRightArm, SegmentedLimbs.ELBOW_PIVOT_Y);
        oa$splitLeftArm = SegmentedLimbs.splitCubes(oa$origLeftArm, SegmentedLimbs.ELBOW_PIVOT_Y);
        oa$splitRightLeg = SegmentedLimbs.splitCubes(oa$origRightLeg, SegmentedLimbs.KNEE_PIVOT_Y);
        oa$splitLeftLeg = SegmentedLimbs.splitCubes(oa$origLeftLeg, SegmentedLimbs.KNEE_PIVOT_Y);

        oa$splitRightSleeve = SegmentedLimbs.splitCubes(oa$origRightSleeve, SegmentedLimbs.ELBOW_PIVOT_Y);
        oa$splitLeftSleeve = SegmentedLimbs.splitCubes(oa$origLeftSleeve, SegmentedLimbs.ELBOW_PIVOT_Y);
        oa$splitRightPants = SegmentedLimbs.splitCubes(oa$origRightPants, SegmentedLimbs.KNEE_PIVOT_Y);
        oa$splitLeftPants = SegmentedLimbs.splitCubes(oa$origLeftPants, SegmentedLimbs.KNEE_PIVOT_Y);

        oa$rightSleeveLower = SegmentedLimbs.createJoint(oa$splitRightSleeve.lower(), Map.of(), 0.0F);
        oa$leftSleeveLower = SegmentedLimbs.createJoint(oa$splitLeftSleeve.lower(), Map.of(), 0.0F);
        oa$rightPantsLower = SegmentedLimbs.createJoint(oa$splitRightPants.lower(), Map.of(), 0.0F);
        oa$leftPantsLower = SegmentedLimbs.createJoint(oa$splitLeftPants.lower(), Map.of(), 0.0F);

        oa$rightForearm = SegmentedLimbs.createJoint(oa$splitRightArm.lower(), Map.of(SegmentedLimbs.RIGHT_SLEEVE_LOWER, oa$rightSleeveLower), SegmentedLimbs.ELBOW_PIVOT_Y);
        oa$leftForearm = SegmentedLimbs.createJoint(oa$splitLeftArm.lower(), Map.of(SegmentedLimbs.LEFT_SLEEVE_LOWER, oa$leftSleeveLower), SegmentedLimbs.ELBOW_PIVOT_Y);
        oa$rightShin = SegmentedLimbs.createJoint(oa$splitRightLeg.lower(), Map.of(SegmentedLimbs.RIGHT_PANTS_LOWER, oa$rightPantsLower), SegmentedLimbs.KNEE_PIVOT_Y);
        oa$leftShin = SegmentedLimbs.createJoint(oa$splitLeftLeg.lower(), Map.of(SegmentedLimbs.LEFT_PANTS_LOWER, oa$leftPantsLower), SegmentedLimbs.KNEE_PIVOT_Y);

        oa$attachChild(model.rightArm, SegmentedLimbs.RIGHT_FOREARM, oa$rightForearm);
        oa$attachChild(model.leftArm, SegmentedLimbs.LEFT_FOREARM, oa$leftForearm);
        oa$attachChild(model.rightLeg, SegmentedLimbs.RIGHT_SHIN, oa$rightShin);
        oa$attachChild(model.leftLeg, SegmentedLimbs.LEFT_SHIN, oa$leftShin);

        oa$jointsBuilt = true;
    }

    @Unique
    private void oa$setSegmented(PlayerModel model, boolean active) {
        ((ModelPartAccessor) (Object) model.rightArm).oa$setCubes(active ? oa$splitRightArm.upper() : oa$origRightArm);
        ((ModelPartAccessor) (Object) model.leftArm).oa$setCubes(active ? oa$splitLeftArm.upper() : oa$origLeftArm);
        ((ModelPartAccessor) (Object) model.rightLeg).oa$setCubes(active ? oa$splitRightLeg.upper() : oa$origRightLeg);
        ((ModelPartAccessor) (Object) model.leftLeg).oa$setCubes(active ? oa$splitLeftLeg.upper() : oa$origLeftLeg);

        ((ModelPartAccessor) (Object) model.rightSleeve).oa$setCubes(active ? oa$splitRightSleeve.upper() : oa$origRightSleeve);
        ((ModelPartAccessor) (Object) model.leftSleeve).oa$setCubes(active ? oa$splitLeftSleeve.upper() : oa$origLeftSleeve);
        ((ModelPartAccessor) (Object) model.rightPants).oa$setCubes(active ? oa$splitRightPants.upper() : oa$origRightPants);
        ((ModelPartAccessor) (Object) model.leftPants).oa$setCubes(active ? oa$splitLeftPants.upper() : oa$origLeftPants);

        if (!active) {
            oa$rightForearm.setRotation(0.0F, 0.0F, 0.0F);
            oa$leftForearm.setRotation(0.0F, 0.0F, 0.0F);
            oa$rightShin.setRotation(0.0F, 0.0F, 0.0F);
            oa$leftShin.setRotation(0.0F, 0.0F, 0.0F);
        }
        oa$jointsActive = active;
    }

    @Unique
    private static void oa$attachChild(ModelPart parent, String name, ModelPart child) {
        ModelPartAccessor acc = (ModelPartAccessor) (Object) parent;
        Map<String, ModelPart> next = new HashMap<>(acc.oa$children());
        next.put(name, child);
        acc.oa$setChildren(next);
    }
}
