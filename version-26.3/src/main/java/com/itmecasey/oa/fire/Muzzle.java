package com.itmecasey.oa.fire;

import com.itmecasey.arceffects.api.Anchor;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.PartTree;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3d;

/** A point on a held gun, as right, up and forward of the eyes: once as the holder sees it and once as everybody else does. */
public record Muzzle(Vec3 first, Vec3 third) {
    /** Where the hand holds the gun when it is not aimed, in blocks. */
    public static final Vec3 HIP = new Vec3(.56, -.52, -.72);
    /** How far in front of the eye a sight is held. */
    public static final double RELIEF = .55;

    static Muzzle of(PartTree gun, boolean aiming, LivingEntity player) {
        return at(gun, GunStats.muzzle(gun), aiming, player);
    }

    /** The muzzle as the holder sees it with the gun this far raised to the eye, 0 to 1: right, up and forward of the eyes. */
    public static Vec3 raised(PartTree gun, double aimed) {
        GunPart.Held view = view(gun).first();
        double s = view.scale() / 16;
        float[] point = GunStats.muzzle(gun);
        Vec3 seam = HIP.add(view.x() / 16, view.y() / 16, view.z() / 16).lerp(aimed(gun, view), aimed);
        return new Vec3(seam.x + point[0] * s, seam.y + point[1] * s, -(seam.z + point[2] * s));
    }

    /** Where empty cases leave the gun: the right side of the action, or the bottom of an open cylinder. */
    static Muzzle port(PartTree gun, boolean cylinder, boolean aiming, LivingEntity player) {
        return at(gun, cylinder ? new float[] {0, -2, .5F} : new float[] {1.7F, 0, -2}, aiming, player);
    }

    /** Where the gun's seam is drawn when it is aimed, so that the sight is in front of the eye. */
    public static Vec3 aimed(PartTree gun, GunPart.Held view) {
        GunParts.Placed sight = GunStats.sight(gun);
        double s = view.scale() / 16;
        GunPart.Sight eye = sight == null ? null : GunParts.known(sight.part()).sight();
        if (eye == null) {
            return new Vec3(0, -4 * s, -RELIEF);
        }
        return new Vec3(-(sight.x() + eye.x()) * s, -(sight.y() + eye.y()) * s, -RELIEF - (sight.z() + eye.z()) * s);
    }

    private static Muzzle at(PartTree gun, float[] point, boolean aiming, LivingEntity player) {
        GunPart.Held view = view(gun).first();
        double s = view.scale() / 16;
        Vec3 seam = aiming ? aimed(gun, view) : HIP.add(view.x() / 16, view.y() / 16, view.z() / 16);
        return new Muzzle(new Vec3(seam.x + point[0] * s, seam.y + point[1] * s, -(seam.z + point[2] * s)), third(view(gun).third(), point, player.getXRot(), player.isCrouching()));
    }

    /**
     * Follows the game's own steps from a point on the gun to the hand, the arm in the two-handed hold and the body, and turns
     * the result into right, up and forward of the eyes.
     */
    static Vec3 third(GunPart.Held held, float[] point, float pitch, boolean crouching) {
        double down = Math.toRadians(pitch);
        // the turn the item has in the hand, as in make_assets.py
        Vector3d p = new Vector3d(point[0], point[1], point[2]).mul(held.scale()).rotateY(Math.toRadians(-17)).rotateX(Math.toRadians(6))
                .add(held.x(), held.y(), held.z()).add(1, 2, -10)
                .rotateY(Math.PI).rotateX(-Math.PI / 2)
                .rotateX(-Math.PI / 2 + .1 + down + (crouching ? .4 : 0)).rotateY(-.3)
                .add(-5, crouching ? 5.2 : 2, 0).mul(.9375 / 16);
        double up = 1.501 * .9375 - p.y - (crouching ? .125 * .9375 + 1.27 : 1.62);
        return new Vec3(-p.x, up * Math.cos(down) - p.z * Math.sin(down), -up * Math.sin(down) - p.z * Math.cos(down));
    }

    public static GunPart.View view(PartTree gun) {
        GunPart root = GunParts.known(gun.part());
        return root == null || root.view() == null ? new GunPart.View(new GunPart.Held(0, 3, 0, .55F), new GunPart.Held(.565F, 1.015F, -.436F, .42F)) : root.view();
    }

    public Anchor anchor(LivingEntity player, double forward) {
        double lean = side(player) * (player.getMainArm() == HumanoidArm.RIGHT ? 1 : -1);
        return Anchor.hand(player, InteractionHand.MAIN_HAND, first.add(lean, 0, forward), third.add(lean, 0, forward));
    }

    /** Where that is in the world, as the holder sees it. */
    Vec3 world(LivingEntity player) {
        return world(player, first.add(side(player), 0, 0));
    }

    private static double side(LivingEntity player) {
        return player instanceof ServerPlayer shooter ? Shooters.shift(shooter) : 0;
    }

    /** Where they look. A mob turns its head without its body, and a player's look is the exact one. */
    public static Vec3 look(LivingEntity entity) {
        return entity instanceof Player ? entity.getLookAngle() : entity.getViewVector(1);
    }

    /** Where a point that is right, up and forward of the player's eyes is in the world. */
    public static Vec3 world(LivingEntity player, Vec3 first) {
        Vec3 look = look(player);
        Vec3 right = Math.abs(look.y) > .99 ? new Vec3(1, 0, 0) : look.cross(new Vec3(0, 1, 0)).normalize();
        return player.getEyePosition().add(right.scale(first.x)).add(right.cross(look).scale(first.y)).add(look.scale(first.z));
    }
}
