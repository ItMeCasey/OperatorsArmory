package com.itmecasey.oa.client;

import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Wardrobe;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import java.util.List;
import java.util.function.Function;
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

/** Draws clothing, and over it worn armor, from the same models as the item, each piece following the part of the body it is on. */
public final class ArmorLayer<S extends HumanoidRenderState, M extends HumanoidModel<S>> extends RenderLayer<S, M> {
    /** The arms of a slim body are a quarter thinner; a sleeve keeps a little room around them. */
    private static final float SLIM = 3.28F / 4.28F;

    private final Function<S, List<ItemStack>> clothes;
    private final boolean slim;

    /** {@code clothes}: what of {@link Wardrobe} is on the body that is drawn. */
    public ArmorLayer(RenderLayerParent<S, M> parent, Function<S, List<ItemStack>> clothes, boolean slim) {
        super(parent);
        this.clothes = clothes;
        this.slim = slim;
    }

    @Override
    public void submit(PoseStack pose, SubmitNodeCollector collector, int light, S state, float yRot, float xRot) {
        if (!state.isInvisible) {
            M model = getParentModel();
            clothes(pose, collector, light, state, model, clothes.apply(state));
            piece(pose, collector, light, state, state.headEquipment, "", model.head, 28);
            piece(pose, collector, light, state, state.chestEquipment, "", model.body, 18);
            limbs(pose, collector, light, state, state.chestEquipment, "arm", model.rightArm, model.leftArm, 18);
            piece(pose, collector, light, state, state.legsEquipment, "body", model.body, 7);
            limbs(pose, collector, light, state, state.legsEquipment, "leg", model.rightLeg, model.leftLeg, 7);
            limbs(pose, collector, light, state, state.feetEquipment, "leg", model.rightLeg, model.leftLeg, 3);
        }
    }

    private void clothes(PoseStack pose, SubmitNodeCollector collector, int light, S state, M model, List<ItemStack> worn) {
        for (int i = 0; i < worn.size(); i++) {
            ItemStack stack = worn.get(i);
            if (stack.isEmpty()) {
                continue;
            }
            switch (Wardrobe.SLOTS.get(i)) {
                case HAT -> {
                    // there is no room for it in a helmet
                    if (state.headEquipment.isEmpty()) {
                        piece(pose, collector, light, state, stack, "", model.head, 28);
                    }
                }
                case EYES -> piece(pose, collector, light, state, stack, "", model.head, 28);
                case FACE -> {
                    piece(pose, collector, light, state, stack, "", model.head, 28);
                    piece(pose, collector, light, state, stack, "body", model.body, 28);
                }
                case TOP -> {
                    piece(pose, collector, light, state, stack, "body", model.body, 18);
                    sleeves(pose, collector, light, state.outlineColor, stack, model, 18);
                }
                default -> sleeves(pose, collector, light, state.outlineColor, stack, model, 13);
            }
        }
    }

    private void sleeves(PoseStack pose, SubmitNodeCollector collector, int light, int outline, ItemStack stack, M model, int middle) {
        draw(pose, collector, light, outline, stack, "right_arm", model.rightArm, middle, slim ? 1 : 0);
        draw(pose, collector, light, outline, stack, "left_arm", model.leftArm, middle, slim ? -1 : 0);
    }

    /** The sleeves and gloves on the arm the holder sees. */
    public static void arm(PoseStack pose, SubmitNodeCollector collector, int light, List<ItemStack> worn, ModelPart arm, boolean right, boolean slim) {
        for (GunPart.Slot slot : List.of(GunPart.Slot.TOP, GunPart.Slot.HANDS)) {
            int at = Wardrobe.SLOTS.indexOf(slot);
            if (at < worn.size() && !worn.get(at).isEmpty()) {
                draw(pose, collector, light, 0, worn.get(at), right ? "right_arm" : "left_arm", arm, slot == GunPart.Slot.TOP ? 18 : 13, !slim ? 0 : right ? 1 : -1);
            }
        }
    }

    private void limbs(PoseStack pose, SubmitNodeCollector collector, int light, S state, ItemStack stack, String limb, ModelPart right, ModelPart left, int middle) {
        piece(pose, collector, light, state, stack, "right_" + limb, right, middle);
        piece(pose, collector, light, state, stack, "left_" + limb, left, middle);
    }

    /** {@code only}: the part of the body to draw, or empty for everything that is on no limb. {@code middle}: how high above the feet the origin of the piece is, in pixels; armor.py has the same numbers. */
    private void piece(PoseStack pose, SubmitNodeCollector collector, int light, S state, ItemStack stack, String only, ModelPart bone, int middle) {
        if (ArmorItem.isWorn(stack) || stack.getItem() instanceof ClothingItem) {
            draw(pose, collector, light, state.outlineColor, stack, only, bone, middle, 0);
        }
    }

    /** {@code thin}: 1 for the right arm of a slim body, -1 for its left one, 0 for anything else. */
    private static void draw(PoseStack pose, SubmitNodeCollector collector, int light, int outline, ItemStack stack, String only, ModelPart bone, int middle, int thin) {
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
        if (thin != 0) {
            // toward the body, where both kinds of arm begin
            pose.translate(thin * 4 / 16F * (1 - SLIM), 0, 0);
            pose.scale(SLIM, 1, 1);
        }
        model.submit(pose, collector, light, OverlayTexture.NO_OVERLAY, outline);
        pose.popPose();
    }
}
