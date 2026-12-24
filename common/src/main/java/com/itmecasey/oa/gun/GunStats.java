package com.itmecasey.oa.gun;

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
}
