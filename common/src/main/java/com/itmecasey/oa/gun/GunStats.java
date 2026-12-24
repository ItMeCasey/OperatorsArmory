package com.itmecasey.oa.gun;

import org.jspecify.annotations.Nullable;

/**
 * What a gun's parts add up to. Recoil and noise are the root's numbers changed by percent; velocity and accuracy come from the barrel.
 * {@code pattern} is how far pellets spread and {@code heating} how much a shot heats the gun, both as factors.
 */
public record GunStats(float ergonomics, float verticalRecoil, float horizontalRecoil, float velocity, float accuracy, float weight, float noise, float pattern, float heating) {
    private static final String MAGNIFIER = "magnifier";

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
        float pattern = 0;
        float heat = 0;
        for (GunParts.Placed placed : GunParts.place(gun)) {
            GunPart part = GunParts.known(placed.part());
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
            pattern += part.stat("pattern");
            heat += part.stat("heat");
            if (part.isRoot()) {
                loud = part.stat("noise");
            } else {
                noise += part.stat("noise");
            }
        }
        float kick = Math.max(.1F, 1 + recoil / 100);
        boolean barrel = velocity > 0 && accuracy > 0;
        return new GunStats(Math.clamp(ergonomics, 0, 100), vertical * kick, horizontal * kick, barrel ? velocity : 0, barrel ? accuracy : 0, weight,
                Math.max(1, loud * (1 + noise / 100)), Math.max(.1F, 1 + pattern / 100), Math.max(.1F, 1 + heat / 100));
    }

    /** The part to aim through: a sight on a rail or an optic mount before the ones built into the gun. */
    public static GunParts.@Nullable Placed sight(PartTree gun) {
        GunParts.Placed best = null;
        for (GunParts.Placed placed : GunParts.place(gun)) {
            GunPart part = GunParts.known(placed.part());
            if (part.sight() != null && !part.has(MAGNIFIER) && placed.roll() == 0 && (best == null || part.clamp() != null && GunParts.known(best.part()).clamp() == null)) {
                best = placed;
            }
        }
        return best;
    }

    /** How many times larger things look when aiming. A magnifier works behind a sight on a rail that does not magnify by itself. */
    public static float zoom(PartTree gun) {
        GunParts.Placed sight = sight(gun);
        GunPart through = sight == null ? null : GunParts.known(sight.part());
        if (through == null || through.sight().zoom() > 1 || through.clamp() == null) {
            return through == null ? 1 : through.sight().zoom();
        }
        return GunParts.place(gun).stream().filter(p -> p.roll() == 0 && p.z() > sight.z() && GunParts.known(p.part()).has(MAGNIFIER) && GunParts.known(p.part()).sight() != null)
                .map(p -> GunParts.known(p.part()).sight().zoom()).findFirst().orElse(1F);
    }

    /** Where the bullet leaves the gun, in units from the root's seam. */
    public static float[] muzzle(PartTree gun) {
        float[] out = {0, 0, 0};
        for (GunParts.Placed placed : GunParts.place(gun)) {
            if (placed.bounds().z0() < out[2] && (GunParts.known(placed.part()).length() > 0 && placed.path().getLast().equals("barrel") || "muzzle".equals(placed.accepts()))) {
                out = new float[] {placed.x(), placed.y(), placed.bounds().z0()};
            }
        }
        return out;
    }

    public static boolean has(PartTree gun, String tag) {
        return find(gun, tag) != null;
    }

    public static GunParts.@Nullable Placed find(PartTree gun, String tag) {
        return GunParts.place(gun).stream().filter(p -> GunParts.known(p.part()).has(tag)).findFirst().orElse(null);
    }
}
