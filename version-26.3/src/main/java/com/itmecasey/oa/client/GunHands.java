package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.fire.ActionPayload;
import com.itmecasey.oa.fire.InputPayload;
import com.itmecasey.oa.fire.InputPayload.Act;
import com.itmecasey.oa.fire.Muzzle;
import com.itmecasey.oa.fire.Shooters.Doing;
import com.itmecasey.oa.fire.ShotPayload;
import com.itmecasey.oa.gun.GunInspect;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.Handling;
import com.itmecasey.oa.gun.IdleAnim;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.ArmorItem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import java.util.function.Predicate;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.entity.ItemSteerable;
import net.minecraft.world.entity.PlayerRideable;
import net.minecraft.world.entity.animal.happyghast.HappyGhast;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.decoration.ItemFrame;
import net.minecraft.world.entity.npc.villager.AbstractVillager;
import net.minecraft.world.entity.vehicle.VehicleEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.BedBlock;
import net.minecraft.world.level.block.ButtonBlock;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.LeverBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** The gun in the player's own hands: which buttons are down, how far it is raised to the eye, and how it moves when it fires. */
public final class GunHands {
    private static final float[] ZOOMS = {2, 3, 4, 6, 8, 10, 12, 16};
    /** How much closer everything looks when aiming without a scope. */
    private static final float PLAIN_ZOOM = 1.0F;
    /** The share of a shot's climb that comes back down by itself. */
    private static final float RETURNS = .45F;
    /** How long the rounds left are shown after a look at them, in ticks. */
    private static final int COUNTED = 70;
    /** Degrees that arms with nothing left in them wander. */
    private static final double WANDER = .9;

    private static Predicate<HitResult> usable = hit -> false;
    private static boolean firing;
    private static boolean clicked;
    private static boolean using;
    /** This press of the use button went to a door or a chest, so it does not aim. */
    private static boolean interacting;
    private static boolean aimed;
    private static int sent;
    private static float aim;
    private static float aimBefore;
    private static float kick;
    private static float kickBefore;
    private static float up;
    private static float side;
    private static float down;
    private static long shotAt;
    private static long frameAt;
    private static Doing doing = Doing.NOTHING;
    private static float doingTime;
    private static float doingLeft;
    private static int zoom = ZOOMS.length;
    /** The magnifier is flipped out of the way. */
    private static boolean aside;
    /** How far the gun is tipped over to put loose rounds in. It stays there from one round to the next. */
    private static float tipped;
    private static float tippedBefore;
    /** Ticks the rounds left are still shown. */
    private static int counted;
    private static int countedSlot;
    /** Ticks left in the client-only weapon inspect animation. */
    private static int inspectLeft;
    private static int inspectSlot = -1;
    private static double swayX;
    private static double swayY;

    private GunHands() {
    }

    static void reset() {
        firing = clicked = using = interacting = aimed = false;
        sent = counted = inspectLeft = 0;
        inspectSlot = -1;
        swayX = swayY = 0;
        aim = aimBefore = kick = kickBefore = up = side = down = tipped = tippedBefore = 0;
        doing = Doing.NOTHING;
    }

    public static boolean holding(@Nullable LocalPlayer player) {
        return player != null && GunItem.isGun(player.getMainHandItem()) && !player.isSpectator();
    }

    /** The attack button does nothing else while a gun is held. Returns whether the click was taken. */
    public static boolean onAttack() {
        if (!holding(Minecraft.getInstance().player)) {
            return false;
        }
        clicked |= !firing;
        return true;
    }

    /** The use button aims, unless it was pressed on something that can be used. */
    public static boolean onUse() {
        Minecraft minecraft = Minecraft.getInstance();
        if (!holding(minecraft.player)) {
            return false;
        }
        if (!using) {
            using = true;
            interacting = aim < .5F && canUse(minecraft);
            aimed ^= OaConfig.toggleAim.get() && !interacting;
        }
        return !interacting;
    }

    /** For other mods: what else the use button is for with a weapon in the hand, like loot that lies around. */
    public static void usable(Predicate<HitResult> more) {
        usable = usable.or(more);
    }

    static boolean canUse(Minecraft minecraft) {
        HitResult hit = minecraft.hitResult;
        if (hit != null && hit.getType() != HitResult.Type.MISS && usable.test(hit)) {
            return true;
        }
        if (hit instanceof EntityHitResult entity) {
            // things whose use matters more than aiming: trades, rides, frames and stands
            return entity.getEntity() instanceof AbstractVillager || entity.getEntity() instanceof VehicleEntity || entity.getEntity() instanceof PlayerRideable
                    || entity.getEntity() instanceof ItemSteerable || entity.getEntity() instanceof HappyGhast
                    || entity.getEntity() instanceof ItemFrame || entity.getEntity() instanceof ArmorStand || entity.getEntity() instanceof Interaction;
        }
        if (!(hit instanceof BlockHitResult block) || hit.getType() == HitResult.Type.MISS || minecraft.player.isSecondaryUseActive()) {
            return false;
        }
        BlockPos pos = block.getBlockPos();
        BlockState state = minecraft.level.getBlockState(pos);
        return state.getBlock() instanceof EntityBlock || state.getMenuProvider(minecraft.level, pos) != null || state.getBlock() instanceof DoorBlock || state.getBlock() instanceof TrapDoorBlock
                || state.getBlock() instanceof FenceGateBlock || state.getBlock() instanceof ButtonBlock || state.getBlock() instanceof LeverBlock || state.getBlock() instanceof BedBlock;
    }

    static void check() {
        act(Act.CHECK);
    }

    /** Starts the client-only weapon inspect animation if idle and holding a gun. */
    static void inspect() {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (!holding(player) || !player.isAlive() || minecraft.gui.screen() != null || doing != Doing.NOTHING || aimed || aim > 0.05F || player.isSprinting() || tipped > 0.0F) {
            return;
        }
        inspectLeft = GunInspect.INSPECT_TICKS;
        inspectSlot = player.getInventory().getSelectedSlot();
    }

    /** Whether the rounds left are known right now. */
    static boolean counted() {
        LocalPlayer player = Minecraft.getInstance().player;
        return OaConfig.showRounds.get() || counted > 0 || player != null && player.hasInfiniteMaterials();
    }

    static void act(Act act) {
        if (holding(Minecraft.getInstance().player)) {
            BarelyCorePayloads.sendToServer(new InputPayload(held(), act.ordinal()));
        }
    }

    private static int held() {
        return sent & ~InputPayload.PULLED;
    }

    static void tick(Minecraft minecraft) {
        LocalPlayer player = minecraft.player;
        if (player == null) {
            reset();
            return;
        }
        boolean active = holding(player) && player.isAlive() && minecraft.gui.screen() == null;
        boolean trigger = active && minecraft.options.keyAttack.isDown();
        boolean use = active && minecraft.options.keyUse.isDown();
        if (use && !using) {
            onUse();
        }
        if (OaConfig.toggleAim.get()) {
            aimed = active && aimed;
        } else {
            aimed = use && !interacting;
        }
        step(minecraft, player, active, trigger, aimed && (doing == Doing.NOTHING || doing == Doing.CYCLE) && tipped < .7F, clicked || trigger && !firing);
        firing = trigger;
        clicked = false;
        if (!use) {
            using = false;
            interacting = false;
        }
    }

    private static void step(Minecraft minecraft, LocalPlayer player, boolean active, boolean trigger, boolean aiming, boolean pulled) {
        aimBefore = aim;
        kickBefore = kick;
        tippedBefore = tipped;
        tipped = Mth.clamp(tipped + (doing == Doing.LOAD ? .2F : -.2F), 0, 1);
        kick *= .55F;
        ItemStack gun = player.getMainHandItem();
        float time = active || aim > 0 && holding(player) ? Handling.aimTime(GunItem.stats(gun)) + Handling.drawn(ArmorItem.weight(player), OaConfig.weight.get()) : 4;
        aim = Mth.clamp(aim + (aiming ? 1 : -1) / time, 0, 1);
        if (!holding(player)) {
            aim = 0;
        }
        if (aiming && player.isSprinting()) {
            player.setSprinting(false);
        }
        if (doing != Doing.NOTHING && --doingLeft <= 0) {
            if (doing == Doing.CHECK || doing == Doing.RELOAD || doing == Doing.LOAD) {
                counted = COUNTED;
                countedSlot = player.getInventory().getSelectedSlot();
            }
            doing = Doing.NOTHING;
        }
        counted = !holding(player) || player.getInventory().getSelectedSlot() != countedSlot ? 0 : Math.max(0, counted - 1);
        if (inspectLeft > 0) {
            if (!active || trigger || pulled || aiming || aimed || doing != Doing.NOTHING || player.isSprinting() || player.getInventory().getSelectedSlot() != inspectSlot || tipped > 0.0F) {
                inspectLeft = 0;
                inspectSlot = -1;
            } else {
                inspectLeft--;
            }
        }
        int lean = !active || player.isSprinting() ? 0 : (OaClient.LEAN_RIGHT.isDown() ? 1 : 0) - (OaClient.LEAN_LEFT.isDown() ? 1 : 0);
        Body.want(lean);
        int now = (active && trigger ? InputPayload.TRIGGER : 0) | (active && aiming ? InputPayload.AIM : 0) | (lean < 0 ? InputPayload.LEFT : lean > 0 ? InputPayload.RIGHT : 0);
        if (now != sent || active && pulled) {
            sent = now;
            BarelyCorePayloads.sendToServer(new InputPayload(now | (active && pulled ? InputPayload.PULLED : 0), -1));
        }
    }

    static void shot(ShotPayload shot) {
        kick = Math.min(1.4F, kick + 1);
        up += shot.up();
        side += shot.side();
        shotAt = System.nanoTime();
    }

    static void action(ActionPayload action) {
        doing = action.kind() >= 0 && action.kind() < Doing.values().length ? Doing.values()[action.kind()] : Doing.NOTHING;
        doingTime = Math.max(1, action.ticks());
        doingLeft = action.ticks();
        if (doing != Doing.NOTHING) {
            inspectLeft = 0;
            inspectSlot = -1;
        }
    }

    /** Every frame: the view climbs quickly after a shot and sinks back partway. */
    public static void frame() {
        long now = System.nanoTime();
        float seconds = Math.min(.1F, (now - frameAt) / 1e9F);
        frameAt = now;
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return;
        }
        wander(player, now / 1e9);
        if (up == 0 && side == 0 && down == 0) {
            return;
        }
        float share = 1 - (float) Math.exp(-seconds * 28);
        float y = up * share;
        float x = side * share;
        up = up < .002F ? 0 : up - y;
        side = Math.abs(side) < .002F ? 0 : side - x;
        down += y * RETURNS;
        float back = 0;
        if (now - shotAt > 90_000_000L) {
            back = down * (1 - (float) Math.exp(-seconds * 9));
            down = down < .002F ? 0 : down - back;
        }
        player.turn(x / .15, (back - y) / .15);
    }

    /** Tired arms do not hold the sight still. */
    private static void wander(LocalPlayer player, double seconds) {
        double far = holding(player) ? WANDER * Body.shake() * aim(1) : 0;
        if (far == 0 && swayX == 0 && swayY == 0) {
            return;
        }
        double x = far * (Math.sin(seconds * 1.7) + .35 * Math.sin(seconds * 4.3));
        double y = far * (.7 * Math.sin(seconds * 2.3 + 1) + .3 * Math.sin(seconds * 5.1));
        player.turn((x - swayX) / .15, (y - swayY) / .15);
        swayX = x;
        swayY = y;
    }

    public static float aim(float partialTick) {
        float t = Mth.lerp(partialTick, aimBefore, aim);
        return t * t * (3 - 2 * t);
    }

    /** What takes the muzzle of the gun in hand from where it is at the hip to where it is drawn now: right, up and forward of the eyes. */
    public static Vec3 muzzleShift(float partialTick) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (!holding(player)) {
            return Vec3.ZERO;
        }
        PartTree tree = GunItem.tree(player.getMainHandItem());
        float t = aim(partialTick);
        float push = Mth.lerp(partialTick, kickBefore, kick);
        GunPart.Held view = Muzzle.view(tree).first();
        // the kick also turns the gun about the point it is held at, which lifts a muzzle far out in front of that
        double out = -(view.z() + GunStats.muzzle(tree)[2] * view.scale()) / 16;
        double up = push * .012 * (1 - t) + out * Math.sin(Math.toRadians(push * Mth.lerp(t, 2.2F, .25F)));
        return Muzzle.raised(tree, t).subtract(Muzzle.raised(tree, 0)).add(0, up, -push * Mth.lerp(t, .07, .045));
    }

    static boolean busy() {
        return doing != Doing.NOTHING;
    }

    private static GunPart.@Nullable Sight sight(@Nullable LocalPlayer player) {
        GunParts.Placed placed = holding(player) ? GunStats.sight(GunItem.tree(player.getMainHandItem())) : null;
        return placed == null ? null : GunParts.known(placed.part()).sight();
    }

    /** The most the sights of the held gun magnify, or 1. */
    private static float power(@Nullable LocalPlayer player) {
        return !holding(player) ? 1 : aside && magnifier(player) ? 1 : GunStats.zoom(GunItem.tree(player.getMainHandItem()));
    }

    /** Whether it is a magnifier behind the sight that magnifies. */
    private static boolean magnifier(@Nullable LocalPlayer player) {
        GunPart.Sight sight = sight(player);
        return sight != null && sight.zoom() <= 1 && GunStats.zoom(GunItem.tree(player.getMainHandItem())) > 1;
    }

    /** Whether the player is looking through a magnifying scope right now. */
    public static boolean scoped(float partialTick) {
        return aim(partialTick) > .85F && Minecraft.getInstance().options.getCameraType().isFirstPerson() && power(Minecraft.getInstance().player) > 1;
    }

    /** How far back the gun is kicking right now, for the eye-box shadow. */
    static float kick(float partialTick) {
        return Mth.lerp(partialTick, kickBefore, kick);
    }

    /** How many times larger things look when the gun is all the way up. */
    static float magnification() {
        float best = power(Minecraft.getInstance().player);
        if (best <= 1) {
            return PLAIN_ZOOM;
        }
        return zoom < ZOOMS.length ? Math.min(best, ZOOMS[zoom]) : best;
    }

    /** Turning the wheel while aiming through a scope changes how far it magnifies, and flips a magnifier in or out of the way. */
    public static boolean onScroll(double way) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (aim < .5F || Minecraft.getInstance().gui.screen() != null || way == 0) {
            return false;
        }
        if (magnifier(player)) {
            aside = way < 0;
            return true;
        }
        float best = power(player);
        if (best <= 1) {
            return false;
        }
        int most = 0;
        while (most < ZOOMS.length - 1 && ZOOMS[most] < best) {
            most++;
        }
        zoom = Mth.clamp(Math.min(zoom, most) + (way > 0 ? 1 : -1), 0, most);
        return true;
    }

    /** The zoom now, on its way from 1 to all of it. */
    private static float zoomNow(float partialTick) {
        return Mth.lerp(aim(partialTick), 1, magnification());
    }

    public static float fov(float fov, float partialTick) {
        LocalPlayer player = Minecraft.getInstance().player;
        return !holding(player) || aim == 0 && aimBefore == 0 ? fov : (float) Math.toDegrees(2 * Math.atan(Math.tan(Math.toRadians(fov) / 2) / zoomNow(partialTick)));
    }

    /** The mouse turns the view more slowly the more it is magnified. The game cubes this number after adding to it. */
    public static double sensitivity(double slider) {
        return !holding(Minecraft.getInstance().player) || aim == 0 ? slider : ((slider * .6 + .2) * Math.cbrt(1 / zoomNow(1)) - .2) / .6;
    }

    /** Carrying a gun or adjusting walk speed would make vanilla zoom the camera; keep Raid FOV locked and compensate elsewhere. */
    public static float walkingFov(float modifier) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return modifier;
        }
        if (com.itmecasey.oa.item.Carry.locked(player)) {
            return 1.0F;
        }
        double slow = holding(player) ? Handling.slowdown(GunItem.stats(player.getMainHandItem()), (sent & InputPayload.AIM) != 0, OaConfig.weight.get()) : 0.0;
        double walk = Math.max(0.05, com.itmecasey.oa.fire.Stances.walkSpeed(player));
        double factor = (1.0 - slow) * walk;
        return (float) (((modifier * 2 - 1) / factor + 1) / 2);
    }

    /** How far back the gun is moved to get it out of the picture while looking through a scope, in blocks. */
    static final float BEHIND = 50;

    /** Puts the gun where it is held. Its own first person transform is applied after this. */
    public static void hold(PoseStack pose, HumanoidArm arm, ItemStack stack, float partialTick, float equip) {
        int hand = arm == HumanoidArm.RIGHT ? 1 : -1;
        LocalPlayer player = Minecraft.getInstance().player;
        boolean mine = player != null && player.getMainHandItem().getItem() == stack.getItem() && arm == player.getMainArm();
        float t = mine ? aim(partialTick) : 0;
        PartTree tree = GunItem.tree(stack);
        GunPart.Held view = Muzzle.view(tree).first();
        Vec3 hip = Muzzle.HIP.add(0, -equip * .6, 0);
        Vec3 aimed = Muzzle.aimed(tree, view).subtract(view.x() / 16, view.y() / 16, view.z() / 16);
        if (mine && scoped(partialTick)) {
            // behind the eye: only the view through the scope is left
            pose.translate(hand * aimed.x, aimed.y, aimed.z + BEHIND);
            return;
        }
        Vec3 at = hip.lerp(aimed, t);
        float push = mine ? Mth.lerp(partialTick, kickBefore, kick) : 0;
        pose.translate(hand * at.x, at.y + push * .012 * (1 - t), at.z + push * Mth.lerp(t, .07, .045));
        pose.rotateDegrees(Axis.XP, push * Mth.lerp(t, 2.2F, .25F));
        float tip = mine ? smooth(Mth.lerp(partialTick, tippedBefore, tipped)) : 0;
        if (mine && doing == Doing.NOTHING && push < 0.05F && tip <= 0.0F && t < 0.99F && inspectLeft <= 0) {
            float swayScale = OaConfig.movementSway.get().floatValue();
            if (swayScale > 0.0F) {
                float walkSpeed = Mth.clamp(player.walkAnimation.speed(partialTick), 0.0F, 1.5F);
                float walkPos = player.walkAnimation.position(partialTick);
                float moveBlend = Mth.clamp(walkSpeed / 0.6F, 0.0F, 1.0F);
                float aimDamp = Mth.lerp(t, 1.0F, 0.15F);
                IdleAnim.Offsets idle = IdleAnim.sample((player.tickCount + partialTick) / 20.0, moveBlend * 0.85F, Body.stance(player).id(), t);
                double idleBoost = 1.6;
                float bobX = (float) (idle.fpBobX() * idleBoost);
                float bobY = (float) (idle.fpBobY() * idleBoost);
                float roll = (float) (idle.fpRoll() * idleBoost);
                float pitch = 0.0F;
                float bobZ = 0.0F;
                if (walkSpeed > 0.01F) {
                    float sprintBoost = player.isSprinting() ? 1.45F : 1.0F;
                    float amp = walkSpeed * sprintBoost * aimDamp;
                    float figX = Mth.cos(walkPos * 0.6662F);
                    float figY = Math.abs(Mth.sin(walkPos * 0.6662F)) - 0.5F;
                    bobX += figX * 0.018F * amp;
                    bobY += figY * 0.016F * amp;
                    bobZ += Mth.sin(walkPos * 1.3324F) * 0.008F * amp;
                    roll += figX * 1.35F * amp;
                    pitch += figY * 0.9F * amp;
                }
                pose.translate(hand * bobX * swayScale, bobY * swayScale, bobZ * swayScale);
                pose.rotateDegrees(Axis.ZP, hand * roll * swayScale);
                pose.rotateDegrees(Axis.XP, pitch * swayScale);
            }
        }
        if (mine && inspectLeft > 0 && doing == Doing.NOTHING && tip <= 0.0F && t < 0.1F) {
            float p = Mth.clamp(1.0F - (inspectLeft - partialTick) / GunInspect.INSPECT_TICKS, 0.0F, 1.0F);
            applyPose(pose, hand, GunInspect.inspect(p));
        }
        if (tip > 0) {
            pose.translate(-hand * .08 * tip, .04 * tip, .06 * tip);
            pose.rotateDegrees(Axis.XP, 12 * tip);
            pose.rotateDegrees(Axis.ZP, hand * 38 * tip);
        }
        if (mine && doing == Doing.CYCLE) {
            float pull = worked(progress(partialTick)) * Mth.lerp(t, 1, .35F);
            pose.translate(0, -.015 * pull, .05 * pull);
            pose.rotateDegrees(Axis.XP, 3 * pull);
            pose.rotateDegrees(Axis.ZP, hand * -5 * pull);
        } else if (mine && doing == Doing.STRIKE) {
            butt(pose, hand, progress(partialTick));
        } else if (mine && doing != Doing.NOTHING && doing != Doing.LOAD) {
            float p = progress(partialTick);
            motion(pose, hand, p, GunItem.isGun(stack) && GunParts.known(GunItem.tree(stack).part()).has("bullpup"));
            if ((doing == Doing.RACK || doing == Doing.MAGAZINE_OUT) && GunItem.isGun(stack)) {
                GunState.Jam jam = GunItem.state(stack).jam();
                if (jam != GunState.Jam.NONE) {
                    applyPose(pose, hand, GunInspect.jamFlair(jam, p));
                }
            }
        }
    }

    /** The gun is turned across and its butt pushed forward. */
    private static void butt(PoseStack pose, int hand, float p) {
        float turned = smooth(p / .22F) * smooth((1 - p) / .5F);
        float push = bump(p, .3F, .2F);
        pose.translate(-hand * .3 * turned, .12 * turned, -.1 * turned - .3 * push);
        pose.rotateDegrees(Axis.YP, hand * 125 * turned);
        pose.rotateDegrees(Axis.XP, 12 * turned);
    }

    /** A reload tips the gun over and brings it back; the bolt is pulled near the end of it. */
    private static void motion(PoseStack pose, int hand, float p, boolean bullpup) {
        float in = smooth(p / .25F) * smooth((1 - p) / .22F);
        float reach = doing == Doing.RACK ? .5F : 1;
        pose.translate(-hand * .1 * in * reach, -.1 * in * reach, .1 * in * reach);
        pose.rotateDegrees(Axis.XP, 16 * in * reach);
        pose.rotateDegrees(Axis.ZP, hand * -26 * in * reach);
        // its magazine is behind the hand: the gun goes out and up to where that can be seen
        if (bullpup && doing != Doing.RACK) {
            pose.translate(-hand * .12 * in, .1 * in, -.42 * in);
            pose.rotateDegrees(Axis.YP, hand * 22 * in);
        }
        float pull = doing == Doing.CHECK ? 0 : doing == Doing.RACK ? bump(p, .5F, .22F) : bump(p, .4F, .08F) + bump(p, .72F, .06F);
        pose.translate(0, doing == Doing.RACK ? 0 : -.05 * pull, .07 * pull);
    }

    /** How far the magazine is out of the gun in the player's hand: 0 is in, 1 is gone. */
    static float magazineOut(ItemStack stack, float partialTick) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (doing != Doing.RELOAD && doing != Doing.MAGAZINE_OUT && doing != Doing.CHECK || player == null || player.getMainHandItem() != stack) {
            return 0;
        }
        float p = progress(partialTick);
        if (doing == Doing.CHECK) {
            return .45F * smooth((p - .22F) / .2F) * smooth((.85F - p) / .18F);
        }
        return doing == Doing.MAGAZINE_OUT ? smooth((p - .4F) / .4F) : smooth((p - .2F) / .2F) * smooth((.72F - p) / .2F);
    }

    private static float progress(float partialTick) {
        return Mth.clamp(1 - (doingLeft - partialTick) / doingTime, 0, 1);
    }

    /** How far back a pump or a bolt is, from how far along the work is. */
    private static float worked(float p) {
        return smooth((p - .15F) / .3F) * smooth((.9F - p) / .3F);
    }

    /** How far a moving part of the gun in the player's hand is from its place, 0 to 1. */
    static float moved(AssembledModel.Motion motion, ItemStack stack, float partialTick) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (motion == AssembledModel.Motion.NONE || player == null || player.getMainHandItem() != stack) {
            return 0;
        }
        return switch (motion) {
            case MAGAZINE -> magazineOut(stack, partialTick);
            case PUMP, BOLT -> doing == Doing.CYCLE || doing == Doing.RACK ? worked(progress(partialTick)) : 0;
            case CYLINDER -> smooth(Mth.lerp(partialTick, tippedBefore, tipped));
            case COVER -> doing == Doing.RELOAD || doing == Doing.MAGAZINE_OUT ? smooth(progress(partialTick) / .18F) * smooth((1 - progress(partialTick)) / .16F) : 0;
            case MAGNIFIER -> aside ? 1 : 0;
            default -> 0;
        };
    }

    private static void applyPose(PoseStack pose, int hand, GunInspect.Pose offset) {
        pose.translate(hand * offset.tx(), offset.ty(), offset.tz());
        pose.rotateDegrees(Axis.XP, offset.rx());
        pose.rotateDegrees(Axis.YP, hand * offset.ry());
        pose.rotateDegrees(Axis.ZP, hand * offset.rz());
    }

    private static float smooth(float x) {
        float c = Mth.clamp(x, 0, 1);
        return c * c * (3 - 2 * c);
    }

    private static float bump(float p, float at, float width) {
        return smooth(1 - Math.abs(p - at) / width);
    }
}
