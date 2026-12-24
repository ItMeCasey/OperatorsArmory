package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.fire.PinPayload;
import com.itmecasey.oa.fire.PinPayload.Act;
import com.itmecasey.oa.fire.Throwers;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.item.Rounds;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** The grenade in the player's own hand. Either button pulls the pin while it is held down and throws when it is let go. */
public final class GrenadeHands {
    private static boolean pulled;
    private static boolean underhand;
    /** A press the game reported since the last tick, so that a quick click is not missed. */
    private static boolean attack;
    private static boolean use;
    /** This press of the use button went to a door or a chest. */
    private static boolean interacting;
    /** Both buttons have to be up once before the next pin. */
    private static boolean waiting;
    private static int slot;
    private static int again;
    private static float back;
    private static float backBefore;
    private static float gone;
    private static float goneBefore;

    private GrenadeHands() {
    }

    static void reset() {
        pulled = attack = use = interacting = waiting = false;
        again = 0;
        back = backBefore = gone = goneBefore = 0;
    }

    private static boolean holding(@Nullable LocalPlayer player) {
        return player != null && !player.isSpectator() && Grenade.of(Rounds.id(player.getMainHandItem())) != null;
    }

    /** Returns whether the click was taken. */
    public static boolean onAttack() {
        if (!holding(Minecraft.getInstance().player)) {
            return false;
        }
        attack = true;
        return true;
    }

    /** The use button still opens doors and chests. */
    public static boolean onUse() {
        Minecraft minecraft = Minecraft.getInstance();
        if (!holding(minecraft.player)) {
            return false;
        }
        if (!use && !pulled && !waiting) {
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
        goneBefore = gone;
        again = Math.max(0, again - 1);
        boolean active = holding(player) && player.isAlive() && minecraft.gui.screen() == null;
        KeyMapping over = minecraft.options.keyAttack;
        KeyMapping under = minecraft.options.keyUse;
        if (pulled) {
            if (!active || player.getInventory().getSelectedSlot() != slot) {
                pulled = false;
                waiting = true;
                send(Act.PUT_BACK);
            } else if (!(underhand ? under : over).isDown()) {
                pulled = false;
                waiting = true;
                again = Throwers.AGAIN;
                gone = goneBefore = 1;
                send(Act.THROW);
                Quick.thrown();
            }
        } else if (active && !waiting && again == 0 && (attack || over.isDown() || use || under.isDown() && !interacting)) {
            pulled = true;
            underhand = !attack && !over.isDown();
            slot = player.getInventory().getSelectedSlot();
            send(underhand ? Act.PULL_UNDERHAND : Act.PULL);
        }
        if (!over.isDown() && !under.isDown()) {
            waiting = false;
            interacting = false;
        }
        attack = use = false;
        back = pulled ? Math.min(1, back + 1F / Throwers.PIN) : Math.max(0, back - .5F);
        gone = Math.max(0, gone - 1F / Throwers.AGAIN);
    }

    private static void send(Act act) {
        BarelyCorePayloads.sendToServer(new PinPayload(act.ordinal()));
    }

    /** Puts the grenade where it is held. Its own first person transform is applied after this. */
    public static void hold(PoseStack pose, HumanoidArm arm, ItemStack stack, float partialTick, float equip) {
        int hand = arm == HumanoidArm.RIGHT ? 1 : -1;
        LocalPlayer player = Minecraft.getInstance().player;
        boolean mine = player != null && player.getMainHandItem().getItem() == stack.getItem() && arm == player.getMainArm();
        float t = mine ? smooth(Mth.lerp(partialTick, backBefore, back)) : 0;
        // the next one comes up after a throw
        float low = mine ? smooth(Mth.lerp(partialTick, goneBefore, gone) * 1.6F) : 0;
        pose.translate(hand * .56, -.52 - equip * .6 - low * .8, -.72);
        if (underhand) {
            pose.translate(-hand * .14 * t, .02 * t, -.04 * t);
            pose.rotateDegrees(Axis.XP, 48 * t);
        } else {
            pose.translate(-hand * .14 * t, .3 * t, .04 * t);
            pose.rotateDegrees(Axis.XP, 30 * t);
            pose.rotateDegrees(Axis.ZP, hand * -14 * t);
        }
    }

    private static float smooth(float x) {
        float c = Mth.clamp(x, 0, 1);
        return c * c * (3 - 2 * c);
    }
}
