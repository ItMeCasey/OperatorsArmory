package com.itmecasey.oa.client;

import com.itmecasey.oa.item.ArmorItem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/** Draws worn armor from the same models as the item, each piece following the part of the body it is on. */
public final class ArmorLayer<S extends HumanoidRenderState, M extends HumanoidModel<S>> extends RenderLayer<S, M> {
    public ArmorLayer(RenderLayerParent<S, M> parent) {
        super(parent);
    }

    @Override
    public void submit(PoseStack pose, SubmitNodeCollector collector, int light, S state, float yRot, float xRot) {
        if (!state.isInvisible) {
            M model = getParentModel();
            piece(pose, collector, light, state, state.headEquipment, "", model.head, 28);
            piece(pose, collector, light, state, state.chestEquipment, "", model.body, 18);
            limbs(pose, collector, light, state, state.chestEquipment, "arm", model.rightArm, model.leftArm, 18);
            piece(pose, collector, light, state, state.legsEquipment, "body", model.body, 7);
            limbs(pose, collector, light, state, state.legsEquipment, "leg", model.rightLeg, model.leftLeg, 7);
            limbs(pose, collector, light, state, state.feetEquipment, "leg", model.rightLeg, model.leftLeg, 3);
        }
    }

    private void limbs(PoseStack pose, SubmitNodeCollector collector, int light, S state, ItemStack stack, String limb, ModelPart right, ModelPart left, int middle) {
        piece(pose, collector, light, state, stack, "right_" + limb, right, middle);
        piece(pose, collector, light, state, stack, "left_" + limb, left, middle);
    }

    /** {@code only}: the part of the body to draw, or empty for everything that is on no limb. {@code middle}: how high above the feet the origin of the piece is, in pixels; armor.py has the same numbers. */
    private void piece(PoseStack pose, SubmitNodeCollector collector, int light, S state, ItemStack stack, String only, ModelPart bone, int middle) {
        if (!ArmorItem.isWorn(stack)) {
            return;
        }
        ItemStackRenderState model = new ItemStackRenderState();
        AssembledModel.onlyOn(only, () -> Minecraft.getInstance().getItemModelResolver().updateForTopItem(model, stack, ItemDisplayContext.HEAD, null, null, 0));
        if (model.isEmpty()) {
            return;
        }
        pose.pushPose();
        bone.translateAndRotate(pose);
        // limbs turn around their own joint, the parts are measured from the middle of the body
        pose.translate(-bone.getInitialPose().x() / 16, -bone.getInitialPose().y() / 16, -bone.getInitialPose().z() / 16);
        // the parts are measured upward, the game's models down from the neck, which is 24 pixels high
        pose.translate(0, (24 - middle) / 16F, 0);
        pose.rotateDegrees(Axis.ZP, 180);
        model.submit(pose, collector, light, OverlayTexture.NO_OVERLAY, state.outlineColor);
        pose.popPose();
    }
}
