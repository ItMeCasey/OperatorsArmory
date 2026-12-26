package com.itmecasey.oa.client;

import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.item.NightGear;
import com.itmecasey.arceffects.client.RenderTypes;
import com.itmecasey.arceffects.core.Canvas;
import com.itmecasey.arceffects.core.Catalog;
import com.itmecasey.arceffects.core.Ctx;
import com.itmecasey.arceffects.core.Spec;
import com.itmecasey.arceffects.core.V;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.special.SpecialModelRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.jspecify.annotations.Nullable;

/** The beams of the lasers on a gun. They are drawn as a piece of the gun, so each leaves its lens along the barrel however the gun is held. */
public final class LaserBeam implements SpecialModelRenderer<LaserBeam.Lasers> {
    static final LaserBeam INSTANCE = new LaserBeam();
    private static final Spec BEAM = Spec.beam("straight", "laser", 0xFFFFFF).width(.22F).intensity(.7F).life(0).without(Spec.END_GLOW);
    /** Filled again for every use: the game draws one thing at a time. */
    private static final Canvas CANVAS = new Canvas(new V(0, 0, 0));

    /** Where light comes out, in the space of the gun's model, and its color. */
    record Lens(Vector3f at, int color) {
    }

    /** The lenses, and what is known about who holds them. */
    record Lasers(List<Lens> lenses, boolean firstPerson, @Nullable Entity holder) {
    }

    /** One beam as it is drawn. {@code end} is null when the light is stopped before it leaves the gun, {@code dot} is 0 when it meets nothing. */
    private record Ray(V start, @Nullable V end, double dot, int color) {
    }

    private LaserBeam() {
    }

    static List<Lens> lenses(List<GunParts.Placed> gun) {
        List<Lens> lenses = new ArrayList<>();
        for (GunParts.Placed part : gun) {
            GunPart.Beam beam = GunParts.known(part.part()).beam();
            if (beam != null) {
                GunPart.Bounds at = new GunPart.Bounds(beam.x(), beam.y(), beam.z(), beam.x(), beam.y(), beam.z()).turned(part.roll()).moved(part.x(), part.y(), part.z());
                lenses.add(new Lens(new Vector3f(at.x0() + 8, at.y0() + 8, at.z0() + 8).div(16), beam.color()));
            }
        }
        return List.copyOf(lenses);
    }

    /** Whether a player who is out of sight has a beam that may be in sight. The beam is only drawn when its holder is. */
    public static boolean inSight(Entity entity, Frustum view, float partialTick) {
        if (!(entity instanceof Player player) || !shines(player.getMainHandItem()) && !shines(player.getOffhandItem())) {
            return false;
        }
        // crouching tilts the gun away from where the player looks
        return view.isVisible(player.getInterpolatedBoundingBox(partialTick).expandTowards(player.getViewVector(partialTick).scale(OaConfig.laserRange.get())).inflate(player.isCrouching() ? OaConfig.laserRange.get() / 2 : 2));
    }

    private static boolean shines(ItemStack stack) {
        return GunItem.isGun(stack) && GunItem.state(stack).lamp() && shines(GunItem.tree(stack));
    }

    private static boolean shines(PartTree tree) {
        GunPart part = GunParts.known(tree.part());
        return part != null && part.beam() != null || tree.parts().values().stream().anyMatch(LaserBeam::shines);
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
        if (!lasers.firstPerson() && barrel.length() > .7F * (lasers.holder() instanceof LivingEntity holder ? Math.max(1, holder.getScale()) : 1)) {
            // the player's picture in a menu
            return;
        }
        barrel.normalize();
        float partialTick = minecraft.getDeltaTracker().getGameTimeDeltaPartialTick(false);
        // only the gun whose scope is looked through is moved out of the picture, not one in the other hand
        boolean scoped = lasers.firstPerson() && gun.transformPosition(new Vector3f()).dot(barrel) < -GunHands.BEHIND / 2;
        CameraRenderState camera = minecraft.gameRenderer.gameRenderState().levelRenderState.cameraRenderState;
        Matrix4f toWorld = lasers.firstPerson() ? handToWorld(minecraft, camera) : new Matrix4f();
        Vec3 way = vec(toWorld.transformDirection(new Vector3f(barrel)));
        Vec3 eye = lasers.firstPerson() || lasers.holder() == null ? minecraft.gameRenderer.mainCamera().position() : lasers.holder().getEyePosition(partialTick);
        // as large on the screen from anywhere, also when the view is magnified
        double zoom = Math.min(1, half(lasers.firstPerson() ? camera.hudFov : minecraft.gameRenderer.mainCamera().getFov()) / half(70));
        List<Ray> rays = new ArrayList<>();
        boolean infrared = Night.sees();
        for (Lens lens : lasers.lenses()) {
            if ((lens.color() & 0xFFFFFF) == NightGear.IR_FLOOD || NightGear.infrared(lens.color()) && !infrared) {
                continue;
            }
            Vector3f from = gun.transformPosition(new Vector3f(lens.at()));
            if (scoped) {
                from.fma(GunHands.BEHIND, barrel);
            }
            V start = new V(from.x, from.y, from.z);
            Vec3 real = minecraft.gameRenderer.mainCamera().position().add(vec(toWorld.transformPosition(new Vector3f(from))));
            if (lasers.holder() != null && hit(level, lasers.holder(), eye, real) != null) {
                // the lens is in or behind something: the light stops right there
                rays.add(new Ray(start, null, size(start, zoom), lens.color()));
                continue;
            }
            Vec3 stop = hit(level, lasers.holder(), real, real.add(way.normalize().scale(OaConfig.laserRange.get())));
            V end = start.add(new V(barrel.x, barrel.y, barrel.z).mul(stop == null ? OaConfig.laserRange.get() : stop.distanceTo(real) / way.length()));
            rays.add(new Ray(start, end, stop == null ? 0 : size(end, zoom), lens.color()));
        }
        double time = level.getGameTime() + partialTick;
        // the points are already where they are drawn
        collector.order(1).submitCustomGeometry(new PoseStack(), RenderTypes.SHADE, (pose, out) -> write(pose, out, draw(rays, scoped, time).shade));
        collector.order(2).submitCustomGeometry(new PoseStack(), RenderTypes.GLOW, (pose, out) -> write(pose, out, draw(rays, scoped, time).glow));
    }

    private static Canvas draw(List<Ray> rays, boolean scoped, double time) {
        CANVAS.reset(new V(0, 0, 0));
        for (Ray ray : rays) {
            if (ray.end() != null && !scoped) {
                Catalog.draw(CANVAS, new Ctx(BEAM.color(ray.color()), List.of(ray.start(), ray.end()), 100 + time % 100000, 1e6, 0, Ctx.World.EMPTY, time));
            }
            if (ray.dot() > 0) {
                V at = ray.end() == null ? ray.start() : ray.end();
                // in front of the surface it is on
                CANVAS.spark(at.mul(Math.max(0, 1 - ray.dot() / Math.max(ray.dot(), at.len()))), ray.dot(), ray.color(), 1);
            }
        }
        return CANVAS;
    }

    private static double size(V at, double zoom) {
        return (.06 + at.len() * .012) * zoom;
    }

    /** What stops the light, as it would stop a bullet. */
    private static @Nullable Vec3 hit(ClientLevel level, @Nullable Entity holder, Vec3 from, Vec3 to) {
        HitResult block = level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty()));
        Vec3 end = block.getType() == HitResult.Type.MISS ? null : block.getLocation();
        if (holder != null) {
            Vec3 last = end == null ? to : end;
            HitResult body = ProjectileUtil.getEntityHitResult(level, holder, from, last, new AABB(from, last).inflate(1),
                    e -> e.isPickable() && e.isAlive() && !e.isSpectator() && e.getRootVehicle() != holder.getRootVehicle(), 0);
            return body == null ? end : body.getLocation();
        }
        return end;
    }

    /** The hand is drawn with its own field of view and sways with the steps of the player. This turns a place as it is drawn there into the place it is seen at. */
    private static Matrix4f handToWorld(Minecraft minecraft, CameraRenderState camera) {
        float wide = (float) (half(minecraft.gameRenderer.mainCamera().getFov()) / half(camera.hudFov));
        var options = minecraft.gameRenderer.gameRenderState().optionsRenderState;
        return new Matrix4f(camera.viewRotationMatrix).invert().mul(sway(camera, options.bobView, options.damageTiltStrength).invert()).scale(wide, wide, 1).mul(camera.viewRotationMatrix);
    }

    /** What the game does to the view when the player is hurt and walks. */
    private static Matrix4f sway(CameraRenderState camera, boolean bobbing, double tilt) {
        var seen = camera.entityRenderState;
        PoseStack pose = new PoseStack();
        if (seen.isLiving && seen.hurtTime >= 0 && seen.hurtDuration > 0 && !seen.preventFlinch) {
            float hurt = seen.hurtTime / seen.hurtDuration;
            hurt = Mth.sin(hurt * hurt * hurt * hurt * Mth.PI);
            pose.rotateDegrees(Axis.YP, -seen.hurtDir);
            pose.rotateDegrees(Axis.ZP, (float) (-hurt * 14 * tilt));
            pose.rotateDegrees(Axis.YP, seen.hurtDir);
        }
        if (bobbing && seen.isPlayer) {
            float step = seen.backwardsInterpolatedWalkDistance * Mth.PI;
            pose.translate(Mth.sin(step) * seen.bob * .5F, -Math.abs(Mth.cos(step) * seen.bob), 0);
            pose.rotateDegrees(Axis.ZP, Mth.sin(step) * seen.bob * 3);
            pose.rotateDegrees(Axis.XP, Math.abs(Mth.cos(step - .2F) * seen.bob) * 5);
        }
        return new Matrix4f(pose.last().pose());
    }

    private static double half(float fov) {
        return Math.tan(Math.toRadians(fov / 2));
    }

    private static Vec3 vec(Vector3f p) {
        return new Vec3(p.x, p.y, p.z);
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
