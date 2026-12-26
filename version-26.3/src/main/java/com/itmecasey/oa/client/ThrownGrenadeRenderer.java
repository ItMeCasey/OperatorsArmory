package com.itmecasey.oa.client;

import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.fire.ThrownGrenade;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;

/** Draws the grenade's own model, tumbling the way it flies. */
final class ThrownGrenadeRenderer extends EntityRenderer<ThrownGrenade, ThrownGrenadeRenderer.State> {
    static final class State extends EntityRenderState {
        final ItemStackRenderState item = new ItemStackRenderState();
        float yaw;
        float spin;
        /** A lit flare stands on end, so its flame is at the top of the stick. */
        boolean standing;
    }

    private static final float SIZE = 1.1F;
    private final ItemModelResolver models;

    ThrownGrenadeRenderer(EntityRendererProvider.Context context) {
        super(context);
        models = context.getItemModelResolver();
        shadowRadius = .1F;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(ThrownGrenade grenade, State state, float partialTick) {
        super.extractRenderState(grenade, state, partialTick);
        state.yaw = grenade.getYRot();
        state.spin = Mth.lerp(partialTick, grenade.spinBefore, grenade.spin);
        Grenade kind = Grenade.of(Rounds.id(grenade.getItem()));
        state.standing = kind != null && kind.kind() == Grenade.Kind.FLARE && grenade.tickCount >= kind.fuse();
        models.updateForNonLiving(state.item, grenade.getItem(), ItemDisplayContext.GROUND, grenade);
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector out, CameraRenderState camera) {
        pose.pushPose();
        if (state.standing) {
            // the stick's foot on the ground
            pose.translate(0, .172, 0);
            pose.rotateDegrees(Axis.YP, state.yaw);
            pose.scale(SIZE, SIZE, SIZE);
            state.item.submit(pose, out, state.lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
            pose.popPose();
            super.submit(state, pose, out, camera);
            return;
        }
        pose.translate(0, .1, 0);
        pose.rotateDegrees(Axis.YP, state.yaw);
        // it comes to rest on its side
        pose.rotateDegrees(Axis.XP, 90 + state.spin);
        pose.scale(SIZE, SIZE, SIZE);
        // the item's own place on the ground is a little above it
        pose.translate(0, -1 / 16F, 0);
        state.item.submit(pose, out, state.lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
        pose.popPose();
        super.submit(state, pose, out, camera);
    }
}
