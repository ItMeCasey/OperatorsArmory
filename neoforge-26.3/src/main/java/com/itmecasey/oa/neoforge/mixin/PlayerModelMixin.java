package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.Body;
import com.itmecasey.oa.gun.IdleAnim;
import com.itmecasey.oa.gun.Stance;
import com.itmecasey.oa.neoforge.NeoForgeClient;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.util.Mth;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Applies Tarkov-style crouch/prone body poses and per-weapon-class third-person arm poses. */
@Mixin(PlayerModel.class)
abstract class PlayerModelMixin {
    @Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V", at = @At("TAIL"))
    private void oa$stanceAndHold(AvatarRenderState state, CallbackInfo info) {
        HumanoidModel<?> model = (HumanoidModel<?>) (Object) this;
        Stance stance = state.getRenderDataOrDefault(NeoForgeClient.STANCE, Stance.STAND);
        Body.HoldPose hold = state.getRenderDataOrDefault(NeoForgeClient.HOLD_POSE, Body.HoldPose.NONE);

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

        if (hold == Body.HoldPose.NONE) {
            return;
        }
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
    }
}
