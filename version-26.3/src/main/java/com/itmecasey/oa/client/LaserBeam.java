package com.itmecasey.oa.client;

import com.itmecasey.arceffects.client.RenderTypes;
import com.itmecasey.arceffects.core.Canvas;
import com.itmecasey.arceffects.core.Catalog;
import com.itmecasey.arceffects.core.Ctx;
import com.itmecasey.arceffects.core.Spec;
import com.itmecasey.arceffects.core.V;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.special.SpecialModelRenderer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import org.joml.Matrix4f;
import org.joml.Quaterniond;
import org.joml.Vector3d;
import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.jspecify.annotations.Nullable;

/** The beam of a laser. It is drawn as a piece of the gun, so it leaves the lens along the barrel however the gun is held. */
final class LaserBeam implements SpecialModelRenderer<LaserBeam.Lasers> {
    static final LaserBeam INSTANCE = new LaserBeam();
    /** The red lens, in units from the seam of the laser. */
    private static final GunPart.Bounds LENS = new GunPart.Bounds(.85F, .75F, -1.98F, .85F, .75F, -1.98F);
    private static final int COLOR = 0xFF2A1A;
    private static final Spec BEAM = Spec.beam("straight", "laser", COLOR).width(.22F).intensity(.7F).life(0).without(Spec.END_GLOW);
    private static final double RANGE = 48;

    /** The lenses, in the space of the gun's model, and what is known about who holds them. */
    record Lasers(List<Vector3f> lenses, boolean firstPerson, @Nullable Entity holder) {
    }

    private LaserBeam() {
    }

    static @Nullable Lasers of(PartTree gun, boolean firstPerson, @Nullable Entity holder) {
        List<Vector3f> lenses = new ArrayList<>();
        for (GunParts.Placed part : GunParts.place(gun)) {
            if (GunParts.known(part.part()).has("laser")) {
                GunPart.Bounds lens = LENS.turned(part.roll()).moved(part.x(), part.y(), part.z());
                lenses.add(new Vector3f(lens.x0() + 8, lens.y0() + 8, lens.z0() + 8).div(16));
            }
        }
        return lenses.isEmpty() ? null : new Lasers(lenses, firstPerson, holder);
    }

    @Override
    public void submit(@Nullable Lasers lasers, PoseStack poseStack, SubmitNodeCollector collector, int light, int overlay, boolean foil, int outline) {
        Minecraft minecraft = Minecraft.getInstance();
        ClientLevel level = minecraft.level;
        if (lasers == null || level == null) {
            return;
        }
        Matrix4f gun = poseStack.last().pose();
        Vector3f barrel = gun.transformDirection(new Vector3f(0, 0, -1));
        if (barrel.length() > 4) {
            // the player's picture in a menu
            return;
        }
        barrel.normalize();
        float partialTick = minecraft.getDeltaTracker().getGameTimeDeltaPartialTick(false);
        boolean scoped = lasers.firstPerson() && GunHands.scoped(partialTick);
        Canvas canvas = new Canvas(new V(0, 0, 0));
        for (Vector3f lens : lasers.lenses()) {
            Vector3f from = scoped ? new Vector3f() : gun.transformPosition(new Vector3f(lens));
            double reach = reach(minecraft, level, lasers, from, barrel, partialTick);
            V start = new V(from.x, from.y, from.z);
            V end = start.add(new V(barrel.x, barrel.y, barrel.z).mul(Math.abs(reach)));
            if (!scoped) {
                double time = level.getGameTime() + partialTick;
                Catalog.draw(canvas, new Ctx(BEAM.tune(BEAM.tune().spread((float) (1 + Math.abs(reach) * .2))), List.of(start, end), 100 + time % 100000, 1e6, 0, Ctx.World.EMPTY, time));
            }
            if (reach > 0) {
                // as large on the screen from anywhere, and in front of the surface it is on
                double size = .06 + end.len() * .012;
                canvas.spark(end.mul(Math.max(0, 1 - size / Math.max(size, end.len()))), size, COLOR, 1);
            }
        }
        // the points are already where they are drawn
        collector.order(2).submitCustomGeometry(new PoseStack(), RenderTypes.GLOW, (pose, out) -> write(pose, out, canvas.glow));
        if (canvas.shade.vertices() > 0) {
            collector.order(1).submitCustomGeometry(new PoseStack(), RenderTypes.SHADE, (pose, out) -> write(pose, out, canvas.shade));
        }
    }

    /** How far the light goes before it meets something, or minus the full range when it meets nothing. */
    private static double reach(Minecraft minecraft, ClientLevel level, Lasers lasers, Vector3f from, Vector3f barrel, float partialTick) {
        Camera camera = minecraft.gameRenderer.mainCamera();
        Vec3 start;
        Vec3 way;
        if (lasers.firstPerson()) {
            // the hand is drawn with its own field of view, seen along the camera
            double wide = Math.tan(Math.toRadians(camera.getFov() / 2)) / Math.tan(Math.toRadians(Camera.BASE_HUD_FOV / 2));
            start = camera.position().add(seen(camera, from, wide));
            way = seen(camera, barrel, wide);
        } else {
            start = camera.position().add(from.x, from.y, from.z);
            way = new Vec3(barrel.x, barrel.y, barrel.z);
        }
        Vec3 end = start.add(way.scale(RANGE));
        HitResult hit = level.clip(new ClipContext(start, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty()));
        if (hit.getType() != HitResult.Type.MISS) {
            end = hit.getLocation();
        }
        if (lasers.holder() != null) {
            HitResult body = ProjectileUtil.getEntityHitResult(level, lasers.holder(), start, end, new AABB(start, end).inflate(1), e -> e.isPickable() && !e.isSpectator(), 0);
            hit = body == null ? hit : body;
        }
        return hit.getType() == HitResult.Type.MISS ? -RANGE : hit.getLocation().distanceTo(start) / way.length();
    }

    private static Vec3 seen(Camera camera, Vector3f p, double wide) {
        Quaterniond turn = new Quaterniond(camera.rotation());
        Vector3d at = new Vector3d(p).rotate(turn.conjugate(new Quaterniond())).mul(wide, wide, 1).rotate(turn);
        return new Vec3(at.x, at.y, at.z);
    }

    private static void write(PoseStack.Pose pose, VertexConsumer out, Canvas.Buffer buffer) {
        float[] at = buffer.data();
        for (int q = 0; q < buffer.vertices() / 4; q++) {
            int first = buffer.quad(q);
            for (int n = first; n < first + 4; n++) {
                out.addVertex(pose, at[n * 3], at[n * 3 + 1], at[n * 3 + 2]).setColor(buffer.colors()[n]);
            }
        }
    }

    @Override
    public void getExtents(Consumer<Vector3fc> output) {
    }

    @Override
    public @Nullable Lasers extractArgument(ItemStack stack) {
        return null;
    }
}
