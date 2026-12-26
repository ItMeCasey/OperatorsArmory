package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.oa.fire.LeanPayload;
import com.itmecasey.oa.fire.StaminaPayload;
import com.itmecasey.oa.fire.Stances;
import com.itmecasey.oa.gun.Effort;
import com.itmecasey.oa.gun.Stamina;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;

/** How players lean, and what is left in the player's own legs and arms. */
public final class Body {
    private static final int LEGS = 0xFF7FB069;
    private static final int ARMS = 0xFFD9A441;
    private static final int LOW = 0xFFE0563C;
    private static final int WIDTH = 60;
    /** Degrees the view tips over. */
    private static final float TIP = 7;

    private static final class Lean {
        int wanted;
        float now;
        float before;
    }

    private static final Map<Integer, Lean> LEANS = new HashMap<>();
    private static final Lean MINE = new Lean();
    private static StaminaPayload stamina = StaminaPayload.FULL;
    private static float legs = 1;
    private static float arms = 1;
    private static boolean rested;

    private Body() {
    }

    static void reset() {
        LEANS.clear();
        MINE.wanted = 0;
        MINE.now = MINE.before = 0;
        stamina = StaminaPayload.FULL;
        legs = arms = 1;
        rested = false;
    }

    static void stamina(StaminaPayload now) {
        stamina = now;
    }

    static void lean(LeanPayload lean) {
        LocalPlayer player = Minecraft.getInstance().player;
        // the player's own is known before the server says so
        if (player == null || lean.player() != player.getId()) {
            LEANS.computeIfAbsent(lean.player(), id -> new Lean()).wanted = Mth.clamp(lean.side(), -1, 1);
        }
    }

    static void tick(Minecraft minecraft) {
        LocalPlayer player = minecraft.player;
        if (player == null) {
            reset();
            return;
        }
        step(MINE);
        LEANS.values().removeIf(lean -> {
            step(lean);
            return lean.wanted == 0 && lean.now == 0 && lean.before == 0;
        });
        legs += (stamina.legs() - legs) * .3F;
        arms += (stamina.arms() - arms) * .3F;
        rested = GunHands.holding(player) && Stances.rested(player, Stances.shift(player, MINE.now));
        if (stamina.winded() && player.isSprinting() && !player.isPassenger()) {
            player.setSprinting(false);
        }
    }

    private static void step(Lean lean) {
        lean.before = lean.now;
        lean.now = Stances.step(lean.now, lean.wanted);
    }

    static void want(int side) {
        MINE.wanted = side;
    }

    static boolean rested() {
        return rested;
    }

    /** Too tired to sprint. */
    public static boolean winded() {
        return stamina.winded();
    }

    /** How much the arms shake, 0 to 1. */
    static float shake() {
        return rested ? 0 : Effort.shake(Stamina.shake(arms), stamina.sway(), stamina.shake());
    }

    private static float smooth(Lean lean, float partialTick) {
        return Mth.lerp(partialTick, lean.before, lean.now);
    }

    /** How far the player's own eyes are moved in the world. */
    public static Vec3 eyes(Player player, float partialTick) {
        float lean = smooth(MINE, partialTick);
        return lean == 0 ? Vec3.ZERO : Stances.right(player).scale(Stances.shift(player, lean));
    }

    public static float roll(float partialTick) {
        return TIP * smooth(MINE, partialTick);
    }

    /** Tips a player over at the feet, as far as they lean. */
    public static void tip(PoseStack pose, int id, float partialTick) {
        Minecraft minecraft = Minecraft.getInstance();
        Lean lean = minecraft.player != null && minecraft.player.getId() == id ? MINE : LEANS.get(id);
        if (lean == null || lean.now == 0 && lean.before == 0 || minecraft.level == null || !(minecraft.level.getEntity(id) instanceof Player player)) {
            return;
        }
        double yaw = Math.toRadians(player.getViewYRot(partialTick));
        double angle = Math.atan2(Stances.shift(player, smooth(lean, partialTick)), player.getEyeHeight());
        // around the way the player looks
        pose.rotate(new Quaternionf().rotationAxis((float) angle, (float) -Math.sin(yaw), 0, (float) Math.cos(yaw)));
    }

    static void draw(Canvas canvas, float partialTick) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || player.isSpectator() || !com.itmecasey.oa.OaConfig.staminaFigure.get()) {
            return;
        }
        int bottom = canvas.raw().guiHeight() - 8;
        bar(canvas, legs, LEGS, bottom - 3, stamina.winded());
        bar(canvas, arms, ARMS, bottom - 8, false);
    }

    private static void bar(Canvas canvas, float left, int color, int y, boolean out) {
        if (left < .995F) {
            canvas.fill(8, y, 8 + WIDTH, y + 3, 0x80000000);
            canvas.fill(8, y, 8 + Math.round(WIDTH * left), y + 3, out || left < .2F ? LOW : color);
        }
    }
}
