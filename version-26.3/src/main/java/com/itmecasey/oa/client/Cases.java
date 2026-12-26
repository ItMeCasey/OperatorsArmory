package com.itmecasey.oa.client;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.fire.CasePayload;
import com.itmecasey.oa.fire.Muzzle;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Empty cases that fly out of guns, bounce and lie on the ground for a while. */
public final class Cases {
    private static final int LIFE = 200;
    /** A machine gun fills the floor quickly: the oldest go first. */
    private static final int MOST = 200;
    private static final int BRASS = 0xFFD0A44C;
    private static final int RIM = 0xFF9A7530;
    private static final int MOUTH = 0xFF2B2417;
    private static final int HULL = 0xFFB3302A;
    private static final List<Case> ALL = new ArrayList<>();
    private static final List<Waiting> WAITING = new ArrayList<>();

    /** Length and width in blocks, a little larger than life like the guns, and what it sounds like. */
    private record Shape(float length, float width, boolean neck, boolean shell, String sound) {
        static Shape of(String caliber) {
            return switch (caliber) {
                case "9x19", "5.8x21" -> new Shape(.05F, .026F, false, false, "case_pistol");
                case ".357 Magnum" -> new Shape(.08F, .026F, false, false, "case_pistol");
                case "12 gauge" -> new Shape(.14F, .046F, false, true, "case_shell");
                case "7.62x39" -> new Shape(.085F, .03F, true, false, "case_rifle");
                case "7.62x51" -> new Shape(.11F, .032F, true, false, "case_rifle");
                default -> new Shape(.09F, .026F, true, false, "case_rifle");
            };
        }
    }

    private static final class Case {
        final Shape shape;
        Vec3 at;
        Vec3 before;
        Vec3 way;
        float yaw;
        float yawBefore;
        float pitch;
        float pitchBefore;
        float turn;
        float tumble;
        boolean landed;
        int age;

        Case(Shape shape, Vec3 at, Vec3 way, RandomSource random) {
            this.shape = shape;
            this.at = at;
            this.before = at;
            this.way = way;
            yaw = yawBefore = random.nextFloat() * Mth.TWO_PI;
            pitch = pitchBefore = random.nextFloat() * Mth.TWO_PI;
            turn = (random.nextFloat() - .5F) * .8F;
            tumble = .5F + random.nextFloat() * .6F;
        }

        AABB box() {
            double w = shape.width / 2;
            return new AABB(at.x - w, at.y, at.z - w, at.x + w, at.y + shape.width, at.z + w);
        }
    }

    private static final class Waiting {
        final CasePayload cases;
        int left;

        Waiting(CasePayload cases) {
            this.cases = cases;
            left = cases.delay();
        }
    }

    private record Drawn(Matrix4f pose, Shape shape, int light) {
    }

    private Cases() {
    }

    static void add(CasePayload cases) {
        if (!com.itmecasey.oa.OaConfig.casings.get()) {
            return;
        }
        WAITING.add(new Waiting(cases));
    }

    static void clear() {
        ALL.clear();
        WAITING.clear();
    }

    /** How many lie or fly around, for the tests. */
    public static int count() {
        return ALL.size();
    }

    static void tick(Minecraft minecraft) {
        ClientLevel level = minecraft.level;
        if (level == null) {
            clear();
            return;
        }
        if (minecraft.isPaused()) {
            return;
        }
        WAITING.removeIf(waiting -> {
            if (waiting.left-- > 0) {
                return false;
            }
            drop(minecraft, level, waiting.cases);
            return true;
        });
        ALL.removeIf(one -> one.age++ >= LIFE);
        ALL.forEach(one -> move(level, one));
    }

    private static void drop(Minecraft minecraft, ClientLevel level, CasePayload cases) {
        if (!(level.getEntity(cases.shooter()) instanceof LivingEntity player)) {
            return;
        }
        RandomSource random = level.getRandom();
        boolean own = player == minecraft.getCameraEntity() && minecraft.options.getCameraType().isFirstPerson();
        // sent for the hip: one's own gun is drawn somewhere between there and the eye
        Vec3 at = Muzzle.world(player, own ? cases.first().add(GunHands.muzzleShift(1)) : cases.third());
        Vec3 look = Muzzle.look(player);
        Vec3 right = Math.abs(look.y) > .99 ? new Vec3(1, 0, 0) : look.cross(new Vec3(0, 1, 0)).normalize();
        Shape shape = Shape.of(cases.caliber());
        for (int i = 0; i < cases.count(); i++) {
            Vec3 way = cases.down()
                    ? new Vec3((random.nextDouble() - .5) * .06, -.04 - random.nextDouble() * .04, (random.nextDouble() - .5) * .06)
                    : right.scale(.13 + random.nextDouble() * .07).add(look.scale(-.01 - random.nextDouble() * .03)).add(0, .1 + random.nextDouble() * .06, 0);
            ALL.add(new Case(shape, at, way.add(player.getDeltaMovement().multiply(1, 0, 1)), random));
        }
        while (ALL.size() > MOST) {
            ALL.removeFirst();
        }
    }

    private static void move(ClientLevel level, Case one) {
        one.before = one.at;
        one.yawBefore = one.yaw;
        one.pitchBefore = one.pitch;
        boolean wet = !level.getFluidState(BlockPos.containing(one.at)).isEmpty();
        Vec3 way = wet ? one.way.scale(.7).add(0, -.012, 0) : one.way.scale(.98).add(0, -.045, 0);
        Vec3 free = Entity.collideBoundingBox(CollisionContext.positionContext(one.at.y), way, one.box(), level, List.of());
        one.at = one.at.add(free);
        boolean ground = free.y != way.y && way.y < 0;
        double x = free.x != way.x ? -way.x * .4 : way.x;
        double z = free.z != way.z ? -way.z * .4 : way.z;
        double y = free.y != way.y ? 0 : way.y;
        if (ground) {
            if (!one.landed && !wet) {
                level.playLocalSound(one.at.x, one.at.y, one.at.z, ModContent.sound(one.shape.sound), SoundSource.PLAYERS, .35F, .92F + level.getRandom().nextFloat() * .16F, false);
            }
            one.landed = true;
            y = way.y < -.09 ? -way.y * .38 : 0;
            x *= .6;
            z *= .6;
            one.turn *= .6F;
            one.tumble *= .5F;
        }
        one.way = new Vec3(x, y, z);
        one.yaw += one.turn;
        if (ground && y == 0) {
            // it comes to rest on its side
            one.pitch = Mth.lerp(.6F, one.pitch, Math.round(one.pitch / Mth.PI) * Mth.PI);
        } else {
            one.pitch += one.tumble;
        }
    }

    /** {@code pose} starts at the camera. */
    public static void submit(PoseStack pose, SubmitNodeCollector collector, Vec3 camera) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level == null || ALL.isEmpty()) {
            return;
        }
        float partialTick = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(false);
        List<Drawn> drawn = new ArrayList<>();
        for (Case one : ALL) {
            Vec3 at = one.before.lerp(one.at, partialTick);
            BlockPos block = BlockPos.containing(at.x, at.y + .02, at.z);
            Vector3f from = at.subtract(camera).add(0, one.shape.width / 2, 0).toVector3f();
            drawn.add(new Drawn(new Matrix4f().translate(from).rotateY(Mth.lerp(partialTick, one.yawBefore, one.yaw)).rotateX(Mth.lerp(partialTick, one.pitchBefore, one.pitch)),
                    one.shape, LightCoordsUtil.getLightCoords(level, block)));
        }
        collector.submitCustomGeometry(pose, RenderTypes.entityCutout(ModContent.id("textures/misc/white.png")), (last, out) -> drawn.forEach(one -> draw(last, out, one)));
    }

    /** The case lies along Z, its mouth at the front. */
    private static void draw(PoseStack.Pose pose, VertexConsumer out, Drawn one) {
        float w = one.shape.width / 2;
        float l = one.shape.length / 2;
        if (one.shape.shell) {
            box(pose, out, one, w * 1.08F, l - l * .12F, l, RIM);
            box(pose, out, one, w, l * .4F, l - l * .12F, BRASS);
            box(pose, out, one, w * .94F, -l, l * .4F, HULL);
        } else {
            box(pose, out, one, w * 1.06F, l - l * .14F, l, RIM);
            float shoulder = one.shape.neck ? -l * .5F : -l;
            box(pose, out, one, w, shoulder, l - l * .14F, BRASS);
            if (one.shape.neck) {
                box(pose, out, one, w * .66F, -l, shoulder, BRASS);
            }
        }
        box(pose, out, one, w * (one.shape.neck ? .42F : .7F), -l - .001F, -l + .001F, MOUTH);
    }

    private static void box(PoseStack.Pose pose, VertexConsumer out, Drawn one, float w, float z0, float z1, int color) {
        quad(pose, out, one, color, 0, 0, -1, w, w, z0, w, -w, z0, -w, -w, z0, -w, w, z0);
        quad(pose, out, one, color, 0, 0, 1, -w, w, z1, -w, -w, z1, w, -w, z1, w, w, z1);
        quad(pose, out, one, color, 1, 0, 0, w, w, z1, w, -w, z1, w, -w, z0, w, w, z0);
        quad(pose, out, one, color, -1, 0, 0, -w, w, z0, -w, -w, z0, -w, -w, z1, -w, w, z1);
        quad(pose, out, one, color, 0, 1, 0, -w, w, z0, -w, w, z1, w, w, z1, w, w, z0);
        quad(pose, out, one, color, 0, -1, 0, -w, -w, z1, -w, -w, z0, w, -w, z0, w, -w, z1);
    }

    private static void quad(PoseStack.Pose pose, VertexConsumer out, Drawn one, int color, float nx, float ny, float nz, float... at) {
        Vector3f normal = one.pose.transformDirection(new Vector3f(nx, ny, nz));
        for (int i = 0; i < 12; i += 3) {
            Vector3f p = one.pose.transformPosition(new Vector3f(at[i], at[i + 1], at[i + 2]));
            out.addVertex(pose, p.x, p.y, p.z).setColor(color).setUv(i < 6 ? 0 : 1, i == 3 || i == 6 ? 1 : 0).setOverlay(OverlayTexture.NO_OVERLAY).setLight(one.light).setNormal(pose, normal.x, normal.y, normal.z);
        }
    }
}
