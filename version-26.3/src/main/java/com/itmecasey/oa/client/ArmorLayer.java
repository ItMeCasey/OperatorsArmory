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
            piece(pose, collector, light, state, state.headEquipment, getParentModel().head, 28);
            piece(pose, collector, light, state, state.chestEquipment, getParentModel().body, 18);
        }
    }

    /** {@code middle}: how high above the feet the origin of the piece is, in pixels; armor.py has the same numbers. */
    private void piece(PoseStack pose, SubmitNodeCollector collector, int light, S state, ItemStack stack, ModelPart bone, int middle) {
        if (!ArmorItem.isWorn(stack)) {
            return;
        }
        ItemStackRenderState model = new ItemStackRenderState();
        Minecraft.getInstance().getItemModelResolver().updateForTopItem(model, stack, ItemDisplayContext.HEAD, null, null, 0);
        pose.pushPose();
        bone.translateAndRotate(pose);
        // the parts are measured upward, the game's models down from the neck, which is 24 pixels high
        pose.translate(0, (24 - middle) / 16F, 0);
        pose.rotateDegrees(Axis.ZP, 180);
        model.submit(pose, collector, light, OverlayTexture.NO_OVERLAY, state.outlineColor);
        pose.popPose();
    }
}
