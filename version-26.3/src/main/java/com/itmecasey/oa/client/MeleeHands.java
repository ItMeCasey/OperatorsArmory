package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.fire.SwingPayload;
import com.itmecasey.oa.fire.SwingPayload.Act;
import com.itmecasey.oa.gun.Melee;
import com.itmecasey.oa.item.Rounds;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** The melee weapon in the player's own hand. The attack button is left to the game, and a knife slashes with it; the use button winds up and hits when it is let go. */
public final class MeleeHands {
    /** How long the hit is seen. */
    private static final float SEEN = 9;
    private static final float SLASH_SEEN = 7;
    /** Ticks in which another slash belongs to the last one. */
    private static final int TOGETHER = 16;

    private static boolean raised;
    private static boolean letGo;
    /** A press the game reported since the last tick, so that a quick click is not missed. */
    private static boolean use;
    /** This press of the use button went to a door or a chest. */
    private static boolean interacting;
    /** The button has to be up once before the next one. */
    private static boolean waiting;
    private static int slot;
    private static int again;
    private static Melee.@Nullable Heavy heavy;
    private static float back;
    private static float backBefore;
    private static float hit;
    private static float hitBefore;
    private static float slash;
    private static float slashBefore;
    /** This one goes the other way. */
    private static boolean backhand;
    private static int since;
    /** The attack button is still down from the last slash. */
    private static boolean attacking;

    private MeleeHands() {
    }

    static void reset() {
        raised = letGo = use = interacting = waiting = attacking = backhand = false;
        again = since = 0;
        back = backBefore = hit = hitBefore = slash = slashBefore = 0;
    }

    private static @Nullable Melee held(@Nullable LocalPlayer player) {
        return player == null || player.isSpectator() ? null : Melee.of(Rounds.id(player.getMainHandItem()));
    }

    /** Returns whether the click was taken. It is while the weapon is up. */
    public static boolean onAttack() {
        LocalPlayer player = Minecraft.getInstance().player;
        Melee melee = held(player);
        if (melee != null && !raised && melee.knife() && !attacking) {
            slash(player);
        }
        // the game asks again every tick while a block is being broken
        attacking = true;
        return raised && melee != null;
    }

    private static void slash(LocalPlayer player) {
        // one right after another goes back the way it came
        backhand = since > 0 && !backhand;
        since = TOGETHER;
        slash = slashBefore = 1;
        hit = hitBefore = 0;
        send(Act.SLASH);
        player.level().playLocalSound(player.getX(), player.getY(), player.getZ(), ModContent.sound("slash"), SoundSource.PLAYERS, .7F, .95F + player.getRandom().nextFloat() * .1F, false);
    }

    /** The use button still opens doors and chests. */
    public static boolean onUse() {
        Minecraft minecraft = Minecraft.getInstance();
        if (held(minecraft.player) == null) {
            return false;
        }
        if (!use && !raised && !waiting) {
            interacting = GunHands.canUse(minecraft);
        }
        use = !interacting;
        return !interacting;
    }

    static void tick(Minecraft minecraft) {
        LocalPlayer player = minecraft.player;
        if (player == null) {
            reset();
            return;
        }
        backBefore = back;
        hitBefore = hit;
        slashBefore = slash;
        slash = Math.max(0, slash - 1 / SLASH_SEEN);
        since = Math.max(0, since - 1);
        attacking = minecraft.options.keyAttack.isDown();
        again = Math.max(0, again - 1);
        Melee melee = held(player);
        boolean active = melee != null && player.isAlive() && minecraft.gui.screen() == null;
        boolean down = minecraft.options.keyUse.isDown();
        if (raised) {
            if (melee == null || !player.isAlive() || player.getInventory().getSelectedSlot() != slot || !letGo && !active) {
                raised = letGo = false;
                waiting = true;
                send(Act.LOWER);
            } else if (!letGo && !down) {
                letGo = true;
                send(Act.STRIKE);
            }
        } else if (active && !waiting && again == 0 && (use || down && !interacting)) {
            raised = true;
            slash = slashBefore = 0;
            letGo = false;
            slot = player.getInventory().getSelectedSlot();
            heavy = melee.heavy();
            send(Act.RAISE);
        }
        if (!down) {
            waiting = false;
            interacting = false;
        }
        use = false;
        hit = Math.max(0, hit - 1 / SEEN);
        if (raised && letGo && back >= 1) {
            // as on the server: never before it is all the way up
            raised = letGo = false;
            waiting = down;
            again = melee.recovery();
            back = 0;
            hit = hitBefore = 1;
        } else {
            back = raised ? Math.min(1, back + 1F / heavy.windup()) : Math.max(0, back - .25F);
        }
    }

    private static void send(Act act) {
        BarelyCorePayloads.sendToServer(new SwingPayload(act.ordinal()));
    }

    /** Puts a weapon that is wound up or hitting where it is seen. Otherwise the game does. */
    public static boolean hold(PoseStack pose, HumanoidArm arm, ItemStack stack, float partialTick, float equip) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || player.getMainHandItem().getItem() != stack.getItem() || arm != player.getMainArm()) {
            return false;
        }
        int hand = arm == HumanoidArm.RIGHT ? 1 : -1;
        Melee melee = held(player);
        if (slashBefore > 0 && melee != null && melee.knife()) {
            slashing(pose, hand, 1 - Mth.lerp(partialTick, slashBefore, slash), equip);
            return true;
        }
        if (heavy == null || back == 0 && backBefore == 0 && hitBefore == 0) {
            return false;
        }
        float t = hitBefore > 0 ? 0 : smooth(Mth.lerp(partialTick, backBefore, back));
        float p = hitBefore > 0 ? 1 - Mth.lerp(partialTick, hitBefore, hit) : 1;
        // it starts from where it was held back, goes through, and comes to rest
        float held = hitBefore > 0 ? smooth(1 - p / .2F) : t;
        float through = smooth(p / .3F) * smooth((1 - p) / .6F);
        // the game lowers the hand after every hit, which would hide this one
        pose.translate(hand * .56, -.52 - (hitBefore > 0 ? equip * smooth((p - .6F) / .4F) : equip) * .6, -.72);
        if (heavy.blow() == Melee.Blow.STAB) {
            pose.translate(-hand * (.05 * held + .3 * through), .16 * held + .24 * through, .3 * held - .4 * through);
            pose.rotateDegrees(Axis.XP, -38 * held - 58 * through);
            pose.rotateDegrees(Axis.ZP, hand * 10 * held);
        } else {
            pose.translate(-hand * (.1 * held + .34 * through), -.04 * held + .16 * through, -.12 * held - .2 * through);
            pose.rotateDegrees(Axis.XP, 9 * held - 62 * through);
            pose.rotateDegrees(Axis.ZP, hand * (-8 * held + 14 * through));
        }
        return true;
    }

    /** The blade is laid over and drawn across the view, one way or the other. */
    private static void slashing(PoseStack pose, int hand, float p, float equip) {
        float out = smooth(p / .15F) * smooth((1 - p) / .4F);
        float across = smooth((p - .08F) / .45F) * 2 - 1;
        float way = backhand ? -across : across;
        pose.translate(hand * .56 - hand * out * (.32 + .34 * way), -.52 - equip * smooth((p - .6F) / .4F) * .6 + out * (.2 - .1 * across), -.72 - .14 * out * (1 - across * across));
        pose.rotateDegrees(Axis.YP, hand * 58 * way * out);
        pose.rotateDegrees(Axis.XP, -52 * out);
        pose.rotateDegrees(Axis.ZP, hand * (backhand ? -40 : 40) * out);
    }

    private static float smooth(float x) {
        float c = Mth.clamp(x, 0, 1);
        return c * c * (3 - 2 * c);
    }
}
