package com.itmecasey.oa.client;

import com.itmecasey.oa.OaConfig;
import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.fire.Gear;
import com.itmecasey.oa.fire.ThrownGrenade;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.RangefinderItem;
import com.itmecasey.oa.item.Wardrobe;
import com.itmecasey.oa.item.NightGear;
import com.itmecasey.oa.item.Rounds;
import net.minecraft.client.Minecraft;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import org.jspecify.annotations.Nullable;

/** What one's own goggles and thermal sight add to the picture: outlines, the invisible lights, and the edge of the tubes. */
public final class Night {
    private Night() {
    }

    private static NightGear.@Nullable View view() {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (player == null || player.isSpectator()) {
            return null;
        }
        NightGear.View worn = NightGear.goggles(player);
        if (minecraft.options.getCameraType().isFirstPerson() && GunHands.aim(1) > .9F) {
            return NightGear.thermalSight(player) ? NightGear.clipOn(player) ? NightGear.View.THERMAL_CLIP : NightGear.View.THERMAL_SIGHT : worn == null && NightGear.nightSight(player) ? NightGear.View.NIGHT_SIGHT : worn;
        }
        return worn;
    }

    /** Whether infrared light shows to this player. */
    static boolean sees() {
        NightGear.View view = view();
        return view != null && view.night();
    }

    /** Whether the goggles put an outline on this: a warm body in sight through thermal, a burning infrared flare through night vision. */
    public static boolean outlines(Entity entity) {
        if (!OaConfig.thermalOutlines.get()) {
            return false;
        }
        NightGear.View view = view();
        LocalPlayer player = Minecraft.getInstance().player;
        if (view == null || entity == player || entity.distanceToSqr(player) > reach(view) * reach(view)) {
            return false;
        }
        // a strobe blinks and reaches far, a patch only shows close by
        if (view.night() && entity instanceof LivingEntity marked && (Gear.wears(marked, "ir_strobe") && marked.level().getGameTime() % 20 < 6 || Gear.wears(marked, "ir_patch") && entity.distanceToSqr(player) < 24 * 24)) {
            return player.hasLineOfSight(entity);
        }
        boolean flare = view.night() && entity instanceof ThrownGrenade grenade && Grenade.of(Rounds.id(grenade.getItem())) instanceof Grenade thrown && thrown.kind() == Grenade.Kind.FLARE;
        if (!view.throughSmoke() && smoked(player, entity)) {
            return false;
        }
        return (flare || view.thermal() && entity instanceof LivingEntity living && living.isAlive() && !living.isInvisible() && !NightGear.thermalHidden(living)) && player.hasLineOfSight(entity);
    }

    /** How far this picks out warm bodies, and markers. */
    private static double reach(NightGear.View view) {
        return switch (view) {
            case THERMAL -> OaConfig.thermalReach.get();
            case FUSED -> OaConfig.fusedReach.get();
            case ENHANCED -> OaConfig.enhancedReach.get();
            case THERMAL_CLIP -> OaConfig.clipReach.get();
            case THERMAL_SIGHT -> OaConfig.scopeReach.get();
            default -> 96;
        };
    }

    private static boolean smoked(LocalPlayer player, Entity seen) {
        var from = player.getEyePosition();
        var to = seen.getEyePosition();
        for (ThrownGrenade can : player.level().getEntitiesOfClass(ThrownGrenade.class, player.getBoundingBox().inflate(96))) {
            Grenade grenade = Grenade.of(Rounds.id(can.getItem()));
            if (grenade != null && grenade.kind() == Grenade.Kind.SMOKE && can.tickCount >= grenade.fuse()) {
                double radius = grenade.cloud(can.tickCount - grenade.fuse());
                var middle = can.position().add(0, radius * .35, 0);
                if (radius > 0 && Grenade.inside(from.x, from.y, from.z, to.x, to.y, to.z, middle.x, middle.y, middle.z, radius) >= Grenade.HIDES) {
                    return true;
                }
            }
        }
        return false;
    }

    /** The dark edges of everything looked through now, back to front. They are drawn under the HUD. */
    public static List<String> masks(float partialTick) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        List<String> masks = new ArrayList<>();
        if (player == null || player.isSpectator() || !OaConfig.masks.get() || !minecraft.options.getCameraType().isFirstPerson()) {
            return masks;
        }
        for (ItemStack worn : List.of(player.getItemBySlot(EquipmentSlot.HEAD), Wardrobe.get(player, Wardrobe.SLOTS.indexOf(GunPart.Slot.FACE)))) {
            if (worn.isEmpty()) {
                continue;
            }
            List<String> parts = ArmorItem.isWorn(worn) ? GunParts.place(GunItem.tree(worn)).stream().map(GunParts.Placed::part).toList() : List.of(Rounds.id(worn));
            if (parts.contains("oa:gas_mask")) {
                masks.add("gas_mask");
            } else if (parts.contains("oa:visor") || parts.contains("oa:face_shield") || parts.contains("oa:ballistic_mask")) {
                masks.add("visor");
            }
        }
        NightGear.View view = view();
        // a magnified scope brings its own edge
        if (view != null && !GunHands.scoped(partialTick)) {
            masks.add(view.mask);
        }
        if (ranging(player)) {
            masks.add("rangefinder");
        }
        return masks;
    }

    private static boolean ranging(LocalPlayer player) {
        return player.isUsingItem() && player.getUseItem().getItem() instanceof RangefinderItem;
    }

    private static float windX;
    private static float windZ;

    static void wind(float x, float z) {
        windX = x;
        windZ = z;
    }

    /** The wind as it crosses the view: which way it pushes, and how fast. */
    private static String crosswind(LocalPlayer player) {
        double yaw = Math.toRadians(player.getYRot());
        // to the right of where the player looks
        double across = windX * -Math.cos(yaw) + windZ * -Math.sin(yaw);
        double all = Math.hypot(windX, windZ);
        return all < .1 ? "" : String.format(java.util.Locale.ROOT, "%s %.1f m/s", across > .3 ? ">" : across < -.3 ? "<" : "|", all);
    }

    /** What the rangefinder reads, under its cross. */
    static void draw(Canvas canvas, float partialTick) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || !ranging(player)) {
            return;
        }
        HitResult hit = player.pick(OaConfig.rangefinderRange.get(), partialTick, false);
        Component far = Component.literal(hit.getType() == HitResult.Type.MISS ? "- m" : Math.round(hit.getLocation().distanceTo(player.getEyePosition(partialTick))) + " m");
        canvas.raw().text(canvas.font(), far, (canvas.raw().guiWidth() - canvas.textWidth(far)) / 2, canvas.raw().guiHeight() / 2 + 24, 0xFFFF5040, true);
        Component air = Component.literal(crosswind(player));
        canvas.raw().text(canvas.font(), air, (canvas.raw().guiWidth() - canvas.textWidth(air)) / 2, canvas.raw().guiHeight() / 2 + 36, 0xFFFF5040, true);
    }
}
