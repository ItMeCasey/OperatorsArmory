package com.itmecasey.oa.client;

import org.jspecify.annotations.Nullable;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.EyeBox;
import com.itmecasey.oa.gun.Feed;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.Handling;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.item.Rounds;
import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.util.ARGB;
import net.minecraft.world.item.ItemStack;

/** The rounds left and what is wrong with the gun, in the bottom right corner, and the view through a scope. */
final class GunHud {
    private static final int WHITE = 0xFFFFFFFF;
    private static final int MUTED = 0xFFB8BCC4;
    private static final int RED = 0xFFE0563C;
    private static final int AMBER = 0xFFF0A83C;
    private static final int BLACK = 0xFF000000;

    private static final EyeBox EYE_BOX = new EyeBox();
    private static long lastScopeNanos;
    private static boolean wasScoped;

    private GunHud() {
    }

    static void draw(Canvas canvas, float partialTick) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (!GunHands.holding(player)) {
            modeSlot = -1;
            if (wasScoped) {
                EYE_BOX.reset();
                wasScoped = false;
            }
            return;
        }
        int width = canvas.raw().guiWidth();
        int height = canvas.raw().guiHeight();
        if (GunHands.scoped(partialTick)) {
            scope(canvas, player, width, height, partialTick);
            wasScoped = true;
        } else if (wasScoped) {
            EYE_BOX.reset();
            wasScoped = false;
        }
        switched(canvas, player, width / 2, height / 2 + 24);
        if (OaConfig.hud.get()) {
            rounds(canvas, player, width - 8, height - 8);
        }
    }

    private static final long MODE_SHOWN = 1_200_000_000L;
    private static int modeSlot = -1;
    private static int lastMode;
    private static long switchedAt;

    /** Names the fire mode under the crosshair for a moment after the gun in hand changes it. */
    private static void switched(Canvas canvas, LocalPlayer player, int middle, int y) {
        ItemStack gun = player.getMainHandItem();
        GunState state = GunItem.state(gun);
        int slot = player.getInventory().getSelectedSlot();
        long now = System.nanoTime();
        if (slot != modeSlot) {
            // another gun has its own setting: that is not a switch
            switchedAt = now - MODE_SHOWN;
        } else if (state.mode() != lastMode) {
            switchedAt = now;
        }
        modeSlot = slot;
        lastMode = state.mode();
        if (now - switchedAt < MODE_SHOWN) {
            Component name = Component.translatable("mode.oa." + GunItem.mode(GunItem.tree(gun), state));
            canvas.raw().text(canvas.font(), name, middle - canvas.font().width(name) / 2, y, WHITE, true);
        }
    }

    private static void scope(Canvas canvas, LocalPlayer player, int width, int height, float partialTick) {
        int size = Math.min(width, height);
        int left = (width - size) / 2;
        int top = (height - size) / 2;
        float mag = GunHands.magnification();
        long now = System.nanoTime();
        double dt = wasScoped ? (now - lastScopeNanos) / 1_000_000_000.0 : 0.016;
        lastScopeNanos = now;

        // Convert world velocity into player-local strafe/forward speed for realistic ocular lag.
        var vel = player.getDeltaMovement();
        double rad = Math.toRadians(player.getYRot());
        double sin = Math.sin(rad);
        double cos = Math.cos(rad);
        double strafe = vel.x * cos + vel.z * sin;
        double forward = -vel.x * sin + vel.z * cos;
        EYE_BOX.step(dt, player.getYRot(), player.getXRot(), strafe * 6.0, forward * 6.0, GunHands.kick(partialTick), Body.shake(), mag);

        canvas.fill(0, 0, left, height, BLACK);
        canvas.fill(left + size, 0, width, height, BLACK);
        canvas.fill(left, 0, left + size, top, BLACK);
        canvas.fill(left, top + size, left + size, height, BLACK);

        // Reticle stays dead-center where the round hits; the exit-pupil shadow drifts around it.
        int sx = Math.round((float) (EYE_BOX.x() * size));
        int sy = Math.round((float) (EYE_BOX.y() * size));
        float shrink = (float) (1.0 - EYE_BOX.pinch() * 0.40);
        int shadowSize = Math.max(Math.round(size * 0.55F), Math.round(size * shrink));
        int sLeft = (width - shadowSize) / 2 + sx;
        int sTop = (height - shadowSize) / 2 + sy;

        canvas.image(ModInfo.ID, "textures/gui/scope.png", left, top, size, size, 512, WHITE);
        // Fill any gaps outside the shifted/pinched shadow box with solid black before drawing the radial vignette.
        if (sLeft > left) {
            canvas.fill(left, top, sLeft, top + size, BLACK);
        }
        if (sLeft + shadowSize < left + size) {
            canvas.fill(sLeft + shadowSize, top, left + size, top + size, BLACK);
        }
        if (sTop > top) {
            canvas.fill(left, top, left + size, sTop, BLACK);
        }
        if (sTop + shadowSize < top + size) {
            canvas.fill(left, sTop + shadowSize, left + size, top + size, BLACK);
        }
        canvas.image(ModInfo.ID, "textures/gui/scope_shadow.png", sLeft, sTop, shadowSize, shadowSize, 512, WHITE);

        Component zoom = Component.literal(String.format(Locale.ROOT, "%.0f\u00d7", mag));
        canvas.raw().text(canvas.font(), zoom, width / 2 + size / 4, height / 2 + size / 4, MUTED, false);
    }

    /** The gun the missing part was last looked up for: it takes laying the whole gun out. */
    private static @Nullable PartTree checked;
    private static @Nullable Object checkedWith;
    private static @Nullable Component missing;

    private static void rounds(Canvas canvas, LocalPlayer player, int right, int bottom) {
        ItemStack gun = player.getMainHandItem();
        GunState state = GunItem.state(gun);
        PartTree tree = GunItem.tree(gun);
        GunPart magazine = GunItem.magazine(tree);
        Component mode = Component.translatable("mode.oa." + GunItem.mode(tree, state));
        line(canvas, mode, right, bottom - 9, MUTED);
        String next = !state.chamber().isEmpty() ? state.chamber() : state.rounds().isEmpty() ? "" : state.rounds().getLast();
        boolean counted = GunHands.counted();
        if (Round.of(next) != null && counted) {
            line(canvas, Rounds.name(next), right, bottom - 20, MUTED);
        }
        // the round in the chamber is counted on its own, as "30+1"
        Component count = Component.literal(state.rounds().size() + (state.chamber().isEmpty() ? "" : "+1") + " / " + (magazine == null ? 0 : magazine.capacity()));
        int y = bottom - 20;
        if (counted) {
            line(canvas, count, right, bottom - 31, Feed.next(state, magazine).isEmpty() ? RED : WHITE);
            y = bottom - 42;
        }
        if (Body.rested()) {
            line(canvas, Component.translatable("gui.oa.rested"), right, y, MUTED);
            y -= 11;
        }
        if (state.jam() != GunState.Jam.NONE) {
            line(canvas, Component.translatable("jam.oa." + state.jam().name().toLowerCase(Locale.ROOT)), right, y, RED);
            y -= 11;
        }
        if (!tree.equals(checked) || checkedWith != GunParts.all()) {
            checked = tree;
            checkedWith = GunParts.all();
            missing = GunBuild.missing(tree).stream().findFirst().map(spot -> GunsmithScreen.socketName(spot.path())).orElse(null);
        }
        if (missing != null) {
            line(canvas, Component.translatable("gui.oa.missing_part", missing), right, y, RED);
            y -= 11;
        }
        if (OaConfig.wear.get() && state.condition() < Handling.WORN) {
            line(canvas, Component.translatable("stat.oa.condition").append(" " + Math.round(state.condition() * 100) + "%"), right, y, state.condition() < .5F ? RED : AMBER);
        }
        float heat = OaConfig.heat.get() ? state.heatNow(player.level().getGameTime()) : 0;
        if (heat > .05F) {
            int from = right - 60;
            canvas.fill(from, bottom + 2, right, bottom + 4, 0x80000000);
            canvas.fill(from, bottom + 2, from + Math.round(60 * heat), bottom + 4, heat > Handling.HOT ? RED : ARGB.srgbLerp(heat, MUTED, AMBER));
        }
    }

    private static void line(Canvas canvas, Component text, int right, int y, int color) {
        canvas.raw().text(canvas.font(), text, right - canvas.textWidth(text), y, color, true);
    }
}
