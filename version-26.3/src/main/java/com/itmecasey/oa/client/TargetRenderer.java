package com.itmecasey.oa.client;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.range.TargetBlock;
import com.itmecasey.oa.range.TargetBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.jspecify.annotations.Nullable;

/** The holes in a target, and the numbers of the last shot over it. They grow with the distance, so that the shooter can read them,
 * and show only over the target in front of the crosshair, so that a row of targets does not write over itself. */
final class TargetRenderer implements BlockEntityRenderer<TargetBlockEntity, TargetRenderer.State> {
    private static final int FULL = 0xF000F0;
    private static final int HOLE = 0xFF141416;
    private static final int TORN = 0xFFB8AC8E;
    private static final int SPLASH = 0xFF8C929C;
    private static final int BARE = 0xFF5A5F69;
    private static final int BACK = 0x60000000;
    private static final float FRONT = 7.2F;
    private static final float TEXT = .02F;
    /** Blocks from which on the numbers grow. */
    private static final double GROWS = 7;
    /** Blocks beside the crosshair up to which the numbers show, for numbers that have not grown. */
    private static final float BESIDE = .95F;
    private static final int LINE = 10;
    private static final int SEEN = 256;

    static final class State extends BlockEntityRenderState {
        List<TargetBlockEntity.Mark> marks = List.of();
        final List<Component> lines = new ArrayList<>();
        boolean steel;
        float turn;
        float size;
        float east;
        float south;
    }

    private final Font font;

    TargetRenderer(Font font) {
        this.font = font;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(TargetBlockEntity target, State state, float partialTicks, Vec3 camera, ModelFeatureRenderer.@Nullable CrumblingOverlay breaking) {
        BlockEntityRenderState.extractBase(target, state, breaking);
        state.marks = List.copyOf(target.marks());
        state.lines.clear();
        state.steel = target.getBlockState().getBlock() instanceof TargetBlock block && block.steel();
        state.turn = -(target.getBlockState().getValue(TargetBlock.FACING).toYRot() + 180);
        if (state.marks.isEmpty()) {
            return;
        }
        Vec3 from = Vec3.atCenterOf(target.getBlockPos()).subtract(camera);
        state.size = TEXT * (float) Math.max(1, from.length() / GROWS);
        state.east = (float) from.x;
        state.south = (float) from.z;
        Component zone = Component.translatable(target.zone() == null ? "zone.oa.none" : "zone.oa." + target.zone().name().toLowerCase(Locale.ROOT));
        state.lines.add(Component.translatable("gui.oa.target.damage", zone, String.format(Locale.ROOT, "%.1f", target.damage())));
        state.lines.add(Component.translatable("gui.oa.target.distance", String.format(Locale.ROOT, "%.0f", target.meters())));
        if (state.marks.size() > 1) {
            state.lines.add(Component.translatable("gui.oa.target.group", state.marks.size(), String.format(Locale.ROOT, "%.1f", target.group())));
        }
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        if (state.marks.isEmpty()) {
            return;
        }
        pose.pushPose();
        pose.translate(.5F, 0, .5F);
        pose.pushPose();
        pose.rotate(new Quaternionf().rotationY((float) Math.toRadians(state.turn)));
        pose.scale(1 / 16F, 1 / 16F, 1 / 16F);
        List<TargetBlockEntity.Mark> marks = state.marks;
        boolean steel = state.steel;
        int light = state.lightCoords;
        collector.submitCustomGeometry(pose, RenderTypes.entityCutout(ModContent.id("textures/misc/white.png")), (last, out) -> {
            for (int i = 0; i < marks.size(); i++) {
                TargetBlockEntity.Mark mark = marks.get(i);
                // each a hair in front of the one before
                float z = FRONT - 8 - i * .0015F;
                spot(last, out, mark, .42F, z, steel ? SPLASH : TORN, light);
                spot(last, out, mark, .26F, z - .004F, steel ? BARE : HOLE, light);
                if (!steel) {
                    behind(last, out, mark, .34F, .3F + i * .0015F, light);
                }
            }
        });
        pose.popPose();
        if (!aimedAt(state, camera)) {
            pose.popPose();
            return;
        }
        pose.translate(0, 2.1F, 0);
        pose.rotate(camera.orientation);
        pose.scale(state.size, -state.size, state.size);
        for (int i = 0; i < state.lines.size(); i++) {
            Component line = state.lines.get(i);
            collector.submitText(pose, -font.width(line) / 2F, (i - state.lines.size()) * LINE, line.getVisualOrderText(), false, Font.DisplayMode.NORMAL, FULL, 0xFFFFFFFF, BACK, 0);
        }
        pose.popPose();
    }

    private static boolean aimedAt(State state, CameraRenderState camera) {
        Vector3f look = camera.orientation.transform(new Vector3f(0, 0, -1));
        float flat = (float) Math.hypot(look.x, look.z);
        float ahead = state.east * look.x + state.south * look.z;
        float beside = Math.abs(state.east * look.z - state.south * look.x);
        return ahead > 0 && beside < flat * BESIDE * state.size / TEXT;
    }

    private static void spot(PoseStack.Pose pose, VertexConsumer out, TargetBlockEntity.Mark mark, float r, float z, int color, int light) {
        float x = mark.across();
        float y = mark.up();
        quad(pose, out, color, light, -1, z, x + r, y + r, x + r, y - r, x - r, y - r, x - r, y + r);
    }

    private static void behind(PoseStack.Pose pose, VertexConsumer out, TargetBlockEntity.Mark mark, float r, float z, int light) {
        float x = mark.across();
        float y = mark.up();
        quad(pose, out, HOLE, light, 1, z, x - r, y + r, x - r, y - r, x + r, y - r, x + r, y + r);
    }

    private static void quad(PoseStack.Pose pose, VertexConsumer out, int color, int light, float normal, float z, float... at) {
        for (int i = 0; i < 8; i += 2) {
            out.addVertex(pose, at[i], at[i + 1], z).setColor(color).setUv(i < 4 ? 0 : 1, i == 2 || i == 4 ? 1 : 0).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose, 0, 0, normal);
        }
    }

    @Override
    public int getViewDistance() {
        return SEEN;
    }

    // no @Override: only NeoForge has this on the renderer
    public AABB getRenderBoundingBox(TargetBlockEntity target) {
        return new AABB(target.getBlockPos()).expandTowards(0, 1, 0).inflate(3);
    }
}
