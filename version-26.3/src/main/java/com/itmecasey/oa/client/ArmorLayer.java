package com.itmecasey.oa.client;

import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.item.Wardrobe;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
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

    /** {@code clothes}: what of {@link Wardrobe} is on the body that is drawn, and after that what is seen of {@link Carry}. */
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
            carried(pose, collector, light, state, model, clothes.apply(state));
        }
    }

    private void clothes(PoseStack pose, SubmitNodeCollector collector, int light, S state, M model, List<ItemStack> worn) {
        for (int i = 0; i < Math.min(worn.size(), Wardrobe.SLOTS.size()); i++) {
            ItemStack stack = worn.get(i);
            if (stack.isEmpty()) {
                continue;
            }
            switch (Wardrobe.SLOTS.get(i)) {
                case HAT, EARS -> {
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

    /** The rig and the backpack lie on whatever is under them: what is in front of the body and behind it moves out as far as that is thick, and the straps over the shoulders reach from one to the other. */
    private void carried(PoseStack pose, SubmitNodeCollector collector, int light, S state, M model, List<ItemStack> worn) {
        ItemStack rig = at(worn, Carry.RIG);
        ItemStack bag = at(worn, Carry.BACK);
        ItemStack top = worn.isEmpty() ? ItemStack.EMPTY : worn.get(Wardrobe.SLOTS.indexOf(GunPart.Slot.TOP));
        Thick under = Thick.of(top).or(Thick.of(state.chestEquipment));
        if (!rig.isEmpty()) {
            laid(pose, collector, light, state.outlineColor, rig, model.body, under.chest(), under.back());
            under = new Thick(under.chest() + Thick.RIG, under.shoulder() + Thick.RIG, under.back() + Thick.RIG);
        }
        if (!bag.isEmpty()) {
            laid(pose, collector, light, state.outlineColor, bag, model.body, under.shoulder(), under.back());
        }
    }

    private static ItemStack at(List<ItemStack> worn, int place) {
        return Wardrobe.SLOTS.size() + place < worn.size() ? worn.get(Wardrobe.SLOTS.size() + place) : ItemStack.EMPTY;
    }

    private static void laid(PoseStack pose, SubmitNodeCollector collector, int light, int outline, ItemStack stack, ModelPart body, float front, float back) {
        draw(pose, collector, light, outline, stack, "front", body, 18, new Fit(0, 0, -front, 1, 1));
        draw(pose, collector, light, outline, stack, "rear", body, 18, new Fit(0, 0, back, 1, 1));
        float deep = (2 * STRAP + front + back) / (2 * STRAP);
        draw(pose, collector, light, outline, stack, "straps", body, 18, new Fit(0, Math.min(.35F, Math.max(front, back) * .3F), (back - front) / 2, 1 + Math.min(.08F, Math.max(front, back) * .06F), deep));
    }

    /** How far from the middle of the body the straps of rigs and backpacks reach to the front and to the rear, in pixels; carry.py draws them so. */
    private static final float STRAP = 2.6F;

    /** Moved and stretched, in pixels and as factors, after everything else. */
    private record Fit(float x, float y, float z, float wide, float deep) {
        static final Fit NONE = new Fit(0, 0, 0, 1, 1);
    }

    /** How far something worn on the body stands out from where rigs and backpacks begin, in pixels: in front at the height of the belly, in front under the straps of a backpack, and at the back. */
    private record Thick(float chest, float shoulder, float back) {
        /** How thick the straps of a rig are. */
        static final float RIG = .62F;
        /** Where the front and the rear of a rig begin without anything under them. */
        private static final float SKIN = 2.38F;
        private static final Thick NONE = new Thick(0, 0, 0);
        private static final Thick VANILLA = new Thick(.7F, .7F, .7F);
        private static final Map<GunPart, Thick> KNOWN = new ConcurrentHashMap<>();

        static Thick of(ItemStack stack) {
            if (stack.isEmpty()) {
                return NONE;
            }
            GunPart part = GunParts.all().get(Rounds.id(stack));
            return part == null || part.worn() == null ? VANILLA : KNOWN.computeIfAbsent(part, p -> new Thick(out(p, 0, 4, -5, 0, -1), out(p, 2.7F, 3.8F, 2, 5, -1), out(p, 0, 4, -6, 5, 1)));
        }

        /** The farthest any box of the part reaches there. Heights are from the origin of a vest, 18 pixels above the feet. */
        private static float out(GunPart part, float x0, float x1, float y0, float y1, int way) {
            float most = 0;
            for (GunPart.Bounds b : part.solid()) {
                if (b.x1() > x0 && b.x0() < x1 && b.y1() > y0 && b.y0() < y1) {
                    most = Math.max(most, (way < 0 ? -b.z0() : b.z1()) - SKIN);
                }
            }
            return most;
        }

        Thick or(Thick o) {
            return new Thick(Math.max(chest, o.chest), Math.max(shoulder, o.shoulder), Math.max(back, o.back));
        }
    }

    private void sleeves(PoseStack pose, SubmitNodeCollector collector, int light, int outline, ItemStack stack, M model, int middle) {
        boolean seg = SegmentedLimbs.enabled();
        Fit rFit = slim(slim ? 1 : 0);
        Fit lFit = slim(slim ? -1 : 0);
        ModelPart rForearm = seg ? SegmentedLimbs.child(model.rightArm, SegmentedLimbs.RIGHT_FOREARM) : null;
        ModelPart lForearm = seg ? SegmentedLimbs.child(model.leftArm, SegmentedLimbs.LEFT_FOREARM) : null;
        draw(pose, collector, light, outline, stack, "right_arm", model.rightArm, null, middle, rFit);
        draw(pose, collector, light, outline, stack, "right_forearm", model.rightArm, rForearm, middle, rFit);
        draw(pose, collector, light, outline, stack, "left_arm", model.leftArm, null, middle, lFit);
        draw(pose, collector, light, outline, stack, "left_forearm", model.leftArm, lForearm, middle, lFit);
    }

    /** The sleeves and gloves on the arm the holder sees. */
    public static void arm(PoseStack pose, SubmitNodeCollector collector, int light, List<ItemStack> worn, ModelPart arm, boolean right, boolean slim) {
        String side = right ? "right" : "left";
        for (GunPart.Slot slot : List.of(GunPart.Slot.TOP, GunPart.Slot.HANDS)) {
            int at = Wardrobe.SLOTS.indexOf(slot);
            if (at < worn.size() && !worn.get(at).isEmpty()) {
                int mid = slot == GunPart.Slot.TOP ? 18 : 13;
                Fit fit = slim(!slim ? 0 : right ? 1 : -1);
                draw(pose, collector, light, 0, worn.get(at), side + "_arm", arm, null, mid, fit);
                draw(pose, collector, light, 0, worn.get(at), side + "_forearm", arm, null, mid, fit);
            }
        }
    }

    private void limbs(PoseStack pose, SubmitNodeCollector collector, int light, S state, ItemStack stack, String limb, ModelPart right, ModelPart left, int middle) {
        piece(pose, collector, light, state, stack, "right_" + limb, right, middle);
        piece(pose, collector, light, state, stack, "left_" + limb, left, middle);
        String lower = limb.equals("arm") ? "forearm" : limb.equals("leg") ? "shin" : null;
        if (lower != null) {
            boolean seg = SegmentedLimbs.enabled();
            String rChildName = limb.equals("arm") ? SegmentedLimbs.RIGHT_FOREARM : SegmentedLimbs.RIGHT_SHIN;
            String lChildName = limb.equals("arm") ? SegmentedLimbs.LEFT_FOREARM : SegmentedLimbs.LEFT_SHIN;
            ModelPart rChild = seg ? SegmentedLimbs.child(right, rChildName) : null;
            ModelPart lChild = seg ? SegmentedLimbs.child(left, lChildName) : null;
            piece(pose, collector, light, state, stack, "right_" + lower, right, rChild, middle);
            piece(pose, collector, light, state, stack, "left_" + lower, left, lChild, middle);
        }
    }

    /** {@code only}: the part of the body to draw, or empty for everything that is on no limb. {@code middle}: how high above the feet the origin of the piece is, in pixels; armor.py has the same numbers. */
    private void piece(PoseStack pose, SubmitNodeCollector collector, int light, S state, ItemStack stack, String only, ModelPart bone, int middle) {
        piece(pose, collector, light, state, stack, only, bone, null, middle);
    }

    private void piece(PoseStack pose, SubmitNodeCollector collector, int light, S state, ItemStack stack, String only, ModelPart bone, ModelPart child, int middle) {
        if (ArmorItem.isWorn(stack) || stack.getItem() instanceof ClothingItem) {
            draw(pose, collector, light, state.outlineColor, stack, only, bone, child, middle, Fit.NONE);
        }
    }

    /** {@code side}: 1 for the right arm of a slim body, -1 for its left one, 0 for anything else. It goes toward the body, where both kinds of arm begin. */
    private static Fit slim(int side) {
        return side == 0 ? Fit.NONE : new Fit(side * 4 * (1 - SLIM), 0, 0, SLIM, 1);
    }

    private static void draw(PoseStack pose, SubmitNodeCollector collector, int light, int outline, ItemStack stack, String only, ModelPart bone, int middle, Fit fit) {
        draw(pose, collector, light, outline, stack, only, bone, null, middle, fit);
    }

    private static void draw(PoseStack pose, SubmitNodeCollector collector, int light, int outline, ItemStack stack, String only, ModelPart bone, ModelPart child, int middle, Fit fit) {
        ItemStackRenderState model = new ItemStackRenderState();
        AssembledModel.onlyOn(only, () -> Minecraft.getInstance().getItemModelResolver().updateForTopItem(model, stack, ItemDisplayContext.HEAD, null, null, 0));
        if (model.isEmpty()) {
            return;
        }
        pose.pushPose();
        bone.translateAndRotate(pose);
        float ix = bone.getInitialPose().x();
        float iy = bone.getInitialPose().y();
        float iz = bone.getInitialPose().z();
        if (child != null) {
            child.translateAndRotate(pose);
            ix += child.getInitialPose().x();
            iy += child.getInitialPose().y();
            iz += child.getInitialPose().z();
        }
        // limbs turn around their own joint, the parts are measured from the middle of the body
        pose.translate(-ix / 16, -iy / 16, -iz / 16);
        // the parts are measured upward, the game's models down from the neck, which is 24 pixels high
        pose.translate(0, (24 - middle) / 16F, 0);
        pose.rotateDegrees(Axis.ZP, 180);
        if (fit != Fit.NONE) {
            pose.translate(fit.x() / 16, fit.y() / 16, fit.z() / 16);
            pose.scale(fit.wide(), 1, fit.deep());
        }
        model.submit(pose, collector, light, OverlayTexture.NO_OVERLAY, outline);
        pose.popPose();
    }
}
