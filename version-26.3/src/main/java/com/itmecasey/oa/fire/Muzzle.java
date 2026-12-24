package com.itmecasey.oa.fire;

import com.itmecasey.arceffects.api.Anchor;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.PartTree;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/** A point on a held gun, as right, up and forward of the eyes: once as the holder sees it and once as everybody else does. */
public record Muzzle(Vec3 first, Vec3 third) {
    /** Where the hand holds the gun when it is not aimed, in blocks. */
    public static final Vec3 HIP = new Vec3(.56, -.52, -.72);
    /** How far in front of the eye a sight is held. */
    public static final double RELIEF = .55;

    public static Muzzle of(PartTree gun, boolean aiming) {
        return at(gun, GunStats.muzzle(gun), aiming);
    }

    static Muzzle at(PartTree gun, GunParts.Placed part, boolean aiming) {
        return at(gun, new float[] {part.x(), part.y(), part.bounds().z0()}, aiming);
    }

    /** Where the gun's seam is drawn when it is aimed, so that the sight is in front of the eye. */
    public static Vec3 aimed(PartTree gun, GunPart.View view) {
        GunParts.Placed sight = GunStats.sight(gun);
        double s = view.scale() / 16;
        GunPart.Sight eye = sight == null ? null : GunParts.known(sight.part()).sight();
        if (eye == null) {
            return new Vec3(0, -4 * s, -RELIEF);
        }
        return new Vec3(-(sight.x() + eye.x()) * s, -(sight.y() + eye.y()) * s, -RELIEF - (sight.z() + eye.z()) * s);
    }

    private static Muzzle at(PartTree gun, float[] point, boolean aiming) {
        GunPart.View view = view(gun);
        double s = view.scale() / 16;
        Vec3 seam = aiming ? aimed(gun, view) : HIP.add(view.x() / 16, view.y() / 16, view.z() / 16);
        return new Muzzle(new Vec3(seam.x + point[0] * s, seam.y + point[1] * s, -(seam.z + point[2] * s)), new Vec3(.3 + point[0] / 28, -.3 + point[1] / 28, .55 - point[2] / 28));
    }

    public static GunPart.View view(PartTree gun) {
        GunPart root = GunParts.known(gun.part());
        return root == null || root.view() == null ? new GunPart.View(0, 3, 0, .55F) : root.view();
    }

    public Anchor anchor(Player player, double forward) {
        return Anchor.hand(player, InteractionHand.MAIN_HAND, first.add(0, 0, forward), third.add(0, 0, forward));
    }

    /** Where that is in the world, as the holder sees it. */
    Vec3 world(Player player) {
        Vec3 look = player.getLookAngle();
        Vec3 right = Math.abs(look.y) > .99 ? new Vec3(1, 0, 0) : look.cross(new Vec3(0, 1, 0)).normalize();
        return player.getEyePosition().add(right.scale(first.x)).add(right.cross(look).scale(first.y)).add(look.scale(first.z));
    }
}
