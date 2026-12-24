package com.itmecasey.oa.client;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlock;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Quaternionf;
import org.jspecify.annotations.Nullable;

/** The gun lying on its side on the bench's mat, muzzle to the left. */
final class WorkbenchRenderer implements BlockEntityRenderer<GunsmithWorkbenchBlockEntity, WorkbenchRenderer.State> {
    /** The middle of the mat in the left block of a bench facing north, in blocks. */
    private static final float MAT_X = -2.5F / 16;
    private static final float MAT_Y = 14.64F / 16;
    private static final float MAT_Z = 6.9F / 16;
    private static final float MAT_LENGTH = 17;
    private static final float MAT_DEPTH = 9;
    private static final float LARGEST = .5F;
    /** Muzzle to the left, sights to the back, left side up. */
    private static final Quaternionf ON_ITS_SIDE = new Quaternionf().setFromNormalized(new Matrix3f(0, -1, 0, 0, 0, 1, -1, 0, 0));

    static final class State extends BlockEntityRenderState {
        final ItemStackRenderState gun = new ItemStackRenderState();
        float turn;
        float scale;
        float x1;
        float middleY;
        float middleZ;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(GunsmithWorkbenchBlockEntity bench, State state, float partialTicks, Vec3 camera, ModelFeatureRenderer.@Nullable CrumblingOverlay breaking) {
        BlockEntityRenderState.extractBase(bench, state, breaking);
        state.gun.clear();
        if (!(bench.gun().getItem() instanceof GunItem)) {
            return;
        }
        Minecraft.getInstance().getItemModelResolver().updateForTopItem(state.gun, bench.gun(), ItemDisplayContext.NONE, bench.getLevel(), null, 0);
        GunBox box = GunBox.of(GunItem.tree(bench.gun()));
        state.turn = -(bench.getBlockState().getValue(GunsmithWorkbenchBlock.FACING).toYRot() + 180);
        state.scale = Math.min(LARGEST, Math.min(MAT_LENGTH / box.length(), MAT_DEPTH / box.height()));
        state.x1 = box.x1();
        state.middleY = box.middleY();
        state.middleZ = box.middleZ();
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        if (state.gun.isEmpty()) {
            return;
        }
        pose.pushPose();
        pose.translate(.5F, 0, .5F);
        pose.rotate(new Quaternionf().rotationY((float) Math.toRadians(state.turn)));
        // the gun's right side is down, so that side's edge touches the mat
        pose.translate(MAT_X - .5F, MAT_Y, MAT_Z - .5F);
        pose.scale(state.scale, state.scale, state.scale);
        pose.rotate(ON_ITS_SIDE);
        pose.translate(-state.x1 / 16, -state.middleY / 16, -state.middleZ / 16);
        state.gun.submit(pose, collector, state.lightCoords, OverlayTexture.NO_OVERLAY, 0);
        pose.popPose();
    }

    // no @Override: only NeoForge has this on the renderer
    public AABB getRenderBoundingBox(GunsmithWorkbenchBlockEntity bench) {
        return new AABB(bench.getBlockPos()).inflate(1);
    }
}
