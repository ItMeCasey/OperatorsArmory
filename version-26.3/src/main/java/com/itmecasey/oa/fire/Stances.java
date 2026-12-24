package com.itmecasey.oa.fire;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Leaning and resting a gun on something. The same on both sides, so that the holder sees what the server does. */
public final class Stances {
    /** How far the eyes go to the side, in blocks. */
    public static final double LEAN = .45;
    /** What stays free between the eyes and a wall. */
    private static final double ROOM = .2;
    /** The share of a lean done in a tick. */
    private static final float QUICK = .2F;
    private static final double AHEAD = .75;
    /** How far under the eyes something can be to rest a gun on. */
    private static final double UNDER = .68;

    private Stances() {
    }

    /** The next step of a lean, from -1 on the left to 1 on the right. */
    public static float step(float lean, int wanted) {
        return lean < wanted ? Math.min(wanted, lean + QUICK) : Math.max(wanted, lean - QUICK);
    }

    /** To the right of where the player looks, level. */
    public static Vec3 right(Player player) {
        double yaw = Math.toRadians(player.getYRot());
        return new Vec3(-Math.cos(yaw), 0, -Math.sin(yaw));
    }

    /** How far the eyes are to the right for this much of a lean: never into a wall. */
    public static double shift(Player player, float lean) {
        if (lean == 0) {
            return 0;
        }
        Vec3 eye = player.getEyePosition();
        Vec3 way = right(player).scale(Math.signum(lean));
        BlockHitResult hit = player.level().clip(new ClipContext(eye, eye.add(way.scale(LEAN + ROOM)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        double free = hit.getType() == HitResult.Type.MISS ? LEAN : Math.max(0, hit.getLocation().distanceTo(eye) - ROOM);
        return Math.signum(lean) * Math.min(free, LEAN * Math.abs(lean));
    }

    /** Whether there is something right under the front of the gun to rest it on. */
    public static boolean rested(Player player, double shift) {
        if (!player.onGround() || player.isSprinting() || Math.abs(player.getXRot()) > 50) {
            return false;
        }
        double yaw = Math.toRadians(player.getYRot());
        Vec3 from = player.getEyePosition().add(right(player).scale(shift)).add(-Math.sin(yaw) * AHEAD, -.04, Math.cos(yaw) * AHEAD);
        BlockHitResult hit = player.level().clip(new ClipContext(from, from.add(0, -UNDER, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        return hit.getType() == HitResult.Type.BLOCK && !hit.isInside();
    }
}
