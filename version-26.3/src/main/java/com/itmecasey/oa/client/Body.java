package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.fire.LeanPayload;
import com.itmecasey.oa.fire.StaminaPayload;
import com.itmecasey.oa.fire.StanceInputPayload;
import com.itmecasey.oa.fire.StancePayload;
import com.itmecasey.oa.fire.Stances;
import com.itmecasey.oa.gun.Effort;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.Stamina;
import com.itmecasey.oa.gun.Stance;
import com.itmecasey.oa.item.GrenadeItem;
import com.itmecasey.oa.item.MeleeItem;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;

/** How players lean, hold weapons, crouch/go prone, walk speed, and what is left in the player's own legs and arms. */
public final class Body {
    private static final int LEGS = 0xFF7FB069;
    private static final int ARMS = 0xFFD9A441;
    private static final int LOW = 0xFFE0563C;
    private static final int WIDTH = 60;
    /** Degrees the view tips over when leaning. */
    private static final float TIP = 7;
    /** Blend speed per tick for crouch/prone visual transitions. */
    private static final float BLEND = 0.25F;

    /** Third-person arm holding poses classified by weapon type. */
    public enum HoldPose {
        NONE, PISTOL, RIFLE, BULLPUP, SHOTGUN, LMG, MELEE, GRENADE
    }

    /** Snapshot of lightweight additive third-person animations for a rendered player. */
    public record ExtraAnim(
            boolean climbing,
            float climbPhase,
            float climbSpeed,
            boolean lightRight,
            boolean lightLeft,
            boolean consuming,
            boolean consumeDrink,
            boolean consumeRightHand,
            float consumeTicks
    ) {
        public static final ExtraAnim NONE = new ExtraAnim(false, 0.0F, 0.0F, false, false, false, false, true, 0.0F);
    }

    private static final class Lean {
        int wanted;
        float now;
        float before;
    }

    private static final class Posture {
        Stance stance = Stance.STAND;
        float walkSpeed = Stance.DEFAULT_WALK_SPEED;
        float prone;
        float proneBefore;
        float crouch;
        float crouchBefore;

        void step() {
            proneBefore = prone;
            crouchBefore = crouch;
            float pTarget = stance == Stance.PRONE ? 1F : 0F;
            float cTarget = stance == Stance.CROUCH ? 1F : 0F;
            prone += (pTarget - prone) * BLEND;
            crouch += (cTarget - crouch) * BLEND;
            if (Math.abs(prone - pTarget) < 0.005F) {
                prone = pTarget;
            }
            if (Math.abs(crouch - cTarget) < 0.005F) {
                crouch = cTarget;
            }
        }
    }

    private static final Map<Integer, Lean> LEANS = new HashMap<>();
    private static final Map<Integer, Posture> POSTURES = new HashMap<>();
    private static final Lean MINE = new Lean();
    private static final Posture MINE_POSTURE = new Posture();
    private static float lastWalkSpeed = Stance.DEFAULT_WALK_SPEED;
    private static StaminaPayload stamina = StaminaPayload.FULL;
    private static float legs = 1;
    private static float arms = 1;
    private static boolean rested;

    static {
        Stances.CLIENT_STANCE = Body::stance;
        Stances.CLIENT_WALK_SPEED = Body::walkSpeed;
    }

    private Body() {
    }

    static void reset() {
        LEANS.clear();
        POSTURES.clear();
        MINE.wanted = 0;
        MINE.now = MINE.before = 0;
        MINE_POSTURE.stance = Stance.STAND;
        MINE_POSTURE.walkSpeed = Stance.DEFAULT_WALK_SPEED;
        MINE_POSTURE.prone = MINE_POSTURE.proneBefore = 0;
        MINE_POSTURE.crouch = MINE_POSTURE.crouchBefore = 0;
        lastWalkSpeed = Stance.DEFAULT_WALK_SPEED;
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

    static void stance(StancePayload payload) {
        LocalPlayer player = Minecraft.getInstance().player;
        Stance next = Stance.fromId(payload.stance());
        float speed = Stance.clampWalkSpeed(payload.walkSpeed());
        if (player != null && payload.player() == player.getId()) {
            MINE_POSTURE.stance = next;
            MINE_POSTURE.walkSpeed = speed;
            if (speed > Stance.MIN_WALK_SPEED + 1e-4F) {
                lastWalkSpeed = speed;
            }
            player.refreshDimensions();
        } else {
            Posture p = POSTURES.computeIfAbsent(payload.player(), id -> new Posture());
            p.stance = next;
            p.walkSpeed = speed;
        }
    }

    private static Posture posture(Player player) {
        int id;
        try {
            id = player.getId();
        } catch (IllegalStateException e) {
            return null;
        }
        LocalPlayer mine = Minecraft.getInstance().player;
        if (mine != null) {
            if (player == mine) {
                return MINE_POSTURE;
            }
            try {
                if (id == mine.getId()) {
                    return MINE_POSTURE;
                }
            } catch (IllegalStateException e) {
                // LocalPlayer ID not yet assigned
            }
        }
        return POSTURES.get(id);
    }

    public static Stance stance(Player player) {
        Posture p = posture(player);
        return p == null ? Stance.STAND : p.stance;
    }

    public static Stance renderStance(int id) {
        LocalPlayer mine = Minecraft.getInstance().player;
        if (mine != null && id == mine.getId()) {
            return MINE_POSTURE.stance;
        }
        Posture p = POSTURES.get(id);
        return p == null ? Stance.STAND : p.stance;
    }

    public static float walkSpeed(Player player) {
        Posture p = posture(player);
        return p == null ? Stance.DEFAULT_WALK_SPEED : p.walkSpeed;
    }

    /** Toggles between standing and {@code target} in Raid worlds / locked-inventory mode. */
    static void toggleStance(Stance target) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.gui.screen() != null || player.isSpectator() || !OaClient.raidMode()) {
            return;
        }
        Stance next = MINE_POSTURE.stance.toggle(target);
        if (next != MINE_POSTURE.stance && !Stances.canFit(player, next)) {
            if (next == Stance.STAND && MINE_POSTURE.stance == Stance.PRONE && Stances.canFit(player, Stance.CROUCH)) {
                next = Stance.CROUCH;
            } else {
                return;
            }
        }
        MINE_POSTURE.stance = next;
        player.refreshDimensions();
        sendPosture();
    }

    /** Toggles between minimum quiet walk speed and the player's last non-minimum speed. */
    static void toggleSlowWalk() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.gui.screen() != null || player.isSpectator() || !OaClient.raidMode()) {
            return;
        }
        float current = MINE_POSTURE.walkSpeed;
        float next = Stance.toggleSlowWalk(current, lastWalkSpeed);
        if (current > Stance.MIN_WALK_SPEED + 1e-4F) {
            lastWalkSpeed = current;
        }
        MINE_POSTURE.walkSpeed = next;
        sendPosture();
    }

    /**
     * Tarkov Shift+mouse-wheel variable walk speed adjustment.
     * Active only while holding Shift in Raid worlds / Carry.locked, with no screen open, not zooming a scope, and not cycling OT's interact menu.
     * Plain scroll passes through to vanilla hotbar slot selection.
     */
    public static boolean onScroll(double deltaY) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.gui.screen() != null || !mc.hasShiftDown() || player.isSpectator() || deltaY == 0.0) {
            return false;
        }
        if (!OaClient.raidMode() || OaClient.raidInteractMenuOpen()) {
            return false;
        }
        float next = Stance.stepWalkSpeed(MINE_POSTURE.walkSpeed, deltaY);
        if (Math.abs(next - MINE_POSTURE.walkSpeed) > 1e-4F) {
            MINE_POSTURE.walkSpeed = next;
            if (next > Stance.MIN_WALK_SPEED + 1e-4F) {
                lastWalkSpeed = next;
            }
            sendPosture();
        }
        return true;
    }

    private static void sendPosture() {
        BarelyCorePayloads.sendToServer(new StanceInputPayload(MINE_POSTURE.stance.id(), MINE_POSTURE.walkSpeed));
    }

    /** Classifies an item stack into a third-person holding pose. */
    public static HoldPose holdPose(ItemStack stack) {
        if (stack.isEmpty()) {
            return HoldPose.NONE;
        }
        if (stack.getItem() instanceof GrenadeItem) {
            return HoldPose.GRENADE;
        }
        if (stack.getItem() instanceof MeleeItem) {
            return HoldPose.MELEE;
        }
        if (!GunItem.isGun(stack) || !stack.has(ModContent.PARTS)) {
            return HoldPose.NONE;
        }
        GunPart receiver = GunParts.known(GunItem.tree(stack).part());
        if (receiver.id().endsWith("_frame") || receiver.has("pistol")) {
            return HoldPose.PISTOL;
        }
        if (receiver.caliber().contains("gauge") || receiver.has("shotgun")) {
            return HoldPose.SHOTGUN;
        }
        if (receiver.has("bullpup")) {
            return HoldPose.BULLPUP;
        }
        if (receiver.has("lmg") || receiver.gun().equals("iw60") || receiver.gun().equals("mg51") || receiver.gun().equals("hmg12")
                || receiver.stat("weight") >= 2.8F && receiver.modes().contains("auto")) {
            return HoldPose.LMG;
        }
        return HoldPose.RIFLE;
    }

    /** Captures additive ladder climb, light carry, and non-OI vanilla consume state for third-person rendering. */
    public static ExtraAnim extraAnim(LivingEntity entity) {
        boolean climbing = entity.onClimbable() && !entity.onGround();
        float climbPhase = 0.0F;
        float climbSpeed = 0.0F;
        if (climbing) {
            double vy = Math.max(Math.abs(entity.getDeltaMovement().y), Math.abs(entity.getY() - entity.yo));
            climbSpeed = (float) Math.min(1.0, vy / 0.11);
            climbPhase = (float) (entity.getY() * 4.5);
        }

        boolean rightHanded = entity.getMainArm() == HumanoidArm.RIGHT;
        boolean mainLight = isLightItem(entity.getMainHandItem());
        boolean offLight = isLightItem(entity.getOffhandItem());
        boolean lightRight = rightHanded ? mainLight : offLight;
        boolean lightLeft = rightHanded ? offLight : mainLight;

        boolean consuming = false;
        boolean consumeDrink = false;
        boolean consumeRightHand = true;
        float consumeTicks = 0.0F;
        if (entity.isUsingItem()) {
            ItemStack useItem = entity.getUseItem();
            ItemUseAnimation anim = useItem.getUseAnimation();
            if (anim == ItemUseAnimation.EAT || anim == ItemUseAnimation.DRINK) {
                Identifier key = BuiltInRegistries.ITEM.getKey(useItem.getItem());
                if (!"oi".equals(key.getNamespace())) {
                    consuming = true;
                    consumeDrink = anim == ItemUseAnimation.DRINK;
                    boolean usingMain = entity.getUsedItemHand() == InteractionHand.MAIN_HAND;
                    consumeRightHand = rightHanded == usingMain;
                    consumeTicks = (float) entity.getTicksUsingItem();
                }
            }
        }

        if (!climbing && !lightRight && !lightLeft && !consuming) {
            return ExtraAnim.NONE;
        }
        return new ExtraAnim(climbing, climbPhase, climbSpeed, lightRight, lightLeft, consuming, consumeDrink, consumeRightHand, consumeTicks);
    }

    private static boolean isLightItem(ItemStack stack) {
        if (stack.isEmpty()) {
            return false;
        }
        String path = BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath();
        return path.equals("torch")
                || path.endsWith("_torch")
                || path.equals("lantern")
                || path.endsWith("_lantern");
    }

    static void tick(Minecraft minecraft) {
        LocalPlayer player = minecraft.player;
        if (player == null) {
            reset();
            return;
        }
        step(MINE);
        MINE_POSTURE.step();
        if (player.isSprinting() && MINE_POSTURE.stance != Stance.STAND && Stances.canFit(player, Stance.STAND)) {
            MINE_POSTURE.stance = Stance.STAND;
            player.refreshDimensions();
            sendPosture();
        }
        LEANS.values().removeIf(lean -> {
            step(lean);
            return lean.wanted == 0 && lean.now == 0 && lean.before == 0;
        });
        POSTURES.values().removeIf(p -> {
            p.step();
            return p.stance == Stance.STAND && p.walkSpeed >= 0.999F && p.prone == 0 && p.crouch == 0;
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

    /** How much the arms shake, 0 to 1, scaled by stance stability. */
    static float shake() {
        return rested ? 0 : Effort.shake(Stamina.shake(arms), stamina.sway(), stamina.shake()) * MINE_POSTURE.stance.swayMultiplier();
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

    /** Tips a player over at the feet as far as they lean, and rotates smoothly flat when prone. */
    public static void tip(PoseStack pose, int id, float partialTick) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null || !(minecraft.level.getEntity(id) instanceof Player player)) {
            return;
        }
        double yaw = Math.toRadians(player.getViewYRot(partialTick));
        Posture posture = minecraft.player != null && minecraft.player.getId() == id ? MINE_POSTURE : POSTURES.get(id);
        if (posture != null && (posture.prone > 0.001F || posture.proneBefore > 0.001F)) {
            float p = Mth.lerp(partialTick, posture.proneBefore, posture.prone);
            pose.translate(0, 0.22F * p, 0);
            // Rotate face-down along the player's facing direction (around the horizontal right axis)
            pose.rotate(new Quaternionf().rotationAxis(-Mth.HALF_PI * p, (float) -Math.cos(yaw), 0, (float) -Math.sin(yaw)));
        }
        Lean lean = minecraft.player != null && minecraft.player.getId() == id ? MINE : LEANS.get(id);
        if (lean == null || lean.now == 0 && lean.before == 0) {
            return;
        }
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
