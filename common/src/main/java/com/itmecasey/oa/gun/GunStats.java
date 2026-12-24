package com.itmecasey.oa.gun;

import org.jspecify.annotations.Nullable;

/** What a gun's parts add up to. Recoil and noise are the root's numbers changed by percent; velocity and accuracy come from the barrel. */
public record GunStats(float ergonomics, float verticalRecoil, float horizontalRecoil, float velocity, float accuracy, float weight, float noise) {
    public static GunStats of(PartTree gun) {
        float ergonomics = 0;
        float recoil = 0;
        float vertical = 0;
        float horizontal = 0;
        float velocity = 0;
        float accuracy = 0;
        float weight = 0;
        float noise = 0;
        float loud = 0;
        for (GunParts.Placed placed : GunParts.place(gun)) {
            GunPart part = GunParts.all().get(placed.part());
            if (part == null) {
                continue;
            }
            ergonomics += part.stat("ergonomics");
            recoil += part.stat("recoil");
            vertical += part.stat("vertical_recoil");
            horizontal += part.stat("horizontal_recoil");
            velocity += part.stat("velocity");
            accuracy += part.stat("accuracy");
            weight += part.stat("weight");
            if (part.isRoot()) {
                loud = part.stat("noise");
            } else {
                noise += part.stat("noise");
            }
        }
        float kick = Math.max(.1F, 1 + recoil / 100);
        boolean barrel = velocity > 0 && accuracy > 0;
        return new GunStats(Math.clamp(ergonomics, 0, 100), vertical * kick, horizontal * kick, barrel ? velocity : 0, barrel ? accuracy : 0, weight,
                Math.max(1, loud * (1 + noise / 100)));
    }

    /** The part to aim through: a sight on a rail or an optic mount before the ones built into the gun. */
    public static GunParts.@Nullable Placed sight(PartTree gun) {
        GunParts.Placed best = null;
        for (GunParts.Placed placed : GunParts.place(gun)) {
            GunPart part = GunParts.all().get(placed.part());
            if (part.sight() != null && placed.roll() == 0 && (best == null || part.clamp() != null && GunParts.all().get(best.part()).clamp() == null)) {
                best = placed;
            }
        }
        return best;
    }

    /** Where the bullet leaves the gun, in units from the root's seam. */
    public static float[] muzzle(PartTree gun) {
        float[] out = {0, 0, 0};
        for (GunParts.Placed placed : GunParts.place(gun)) {
            if (placed.bounds().z0() < out[2] && (GunParts.all().get(placed.part()).length() > 0 && placed.path().getLast().equals("barrel") || "muzzle".equals(placed.accepts()))) {
                out = new float[] {placed.x(), placed.y(), placed.bounds().z0()};
            }
        }
        return out;
    }

    public static boolean has(PartTree gun, String tag) {
        return find(gun, tag) != null;
    }

    public static GunParts.@Nullable Placed find(PartTree gun, String tag) {
        return GunParts.place(gun).stream().filter(p -> GunParts.all().get(p.part()).has(tag)).findFirst().orElse(null);
    }

    /** The socket on the root that takes magazines, and is it filled. */
    public static @Nullable String magazineSocket(PartTree gun) {
        GunPart root = GunParts.all().get(gun.part());
        return root == null ? null : root.sockets().entrySet().stream().filter(s -> GunParts.all().values().stream().anyMatch(p -> p.capacity() > 0 && p.slots().contains(s.getValue().accepts())))
                .map(java.util.Map.Entry::getKey).findFirst().orElse(null);
    }
}
