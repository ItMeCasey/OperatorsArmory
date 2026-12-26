package com.itmecasey.oa.item;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** What somebody sees through and what light they carry that the eye cannot see. The same on the server and for what the client knows of others. */
public final class NightGear {
    /** The colors in a part's beam that mean infrared: a pointer and a flood light. */
    public static final int IR = 0xD8FFD8;
    public static final int IR_FLOOD = 0xE8FFE8;

    /** What is looked through: lowered goggles, or a sight while aiming. Each has its own picture, edge, reach and time to come on. */
    public enum View {
        MONO("night_mono", "mono", 4),
        DUAL("night_vision", "dual", 8),
        QUAD("night_white", "quad", 14),
        THERMAL("thermal", "thermal", 30),
        FUSED("fused", "fused", 24),
        /** Night vision with thin thermal outlines laid over it. */
        ENHANCED("enhanced", "enhanced", 16),
        /** A night clip-on, a thermal clip-on and a thermal scope, while aiming. */
        NIGHT_SIGHT("night_sight", "clip", 0),
        THERMAL_CLIP("thermal_clip", "thermal_clip", 0),
        THERMAL_SIGHT("thermal_sight", "clip", 0);

        public final String picture;
        public final String mask;
        /** Ticks from lowering it to seeing through it. */
        public final int starts;

        View(String picture, String mask, int starts) {
            this.picture = picture;
            this.mask = mask;
            this.starts = starts;
        }

        /** Whether infrared light shows. */
        public boolean night() {
            return this != THERMAL && this != THERMAL_SIGHT && this != THERMAL_CLIP;
        }

        public boolean thermal() {
            return !night() || this == FUSED || this == ENHANCED;
        }

        /** Whether warmth shows through smoke. */
        public boolean throughSmoke() {
            return !night() || this == FUSED;
        }
    }

    private NightGear() {
    }

    public static boolean infrared(int color) {
        int rgb = color & 0xFFFFFF;
        return rgb == IR || rgb == IR_FLOOD;
    }

    /** The goggles that are down on their head, or null. */
    public static @Nullable View goggles(LivingEntity body) {
        for (net.minecraft.world.entity.EquipmentSlot slot : ArmorItem.SLOTS) {
            ItemStack worn = body.getItemBySlot(slot);
            if (!ArmorItem.isWorn(worn) || !worn.getOrDefault(ModContent.GOGGLES, false)) {
                continue;
            }
            for (var placed : GunParts.place(GunItem.tree(worn))) {
                GunPart part = GunParts.known(placed.part());
                if (part != null && part.has("goggles")) {
                    return part.has("enhanced") ? View.ENHANCED : part.has("fused") ? View.FUSED : part.has("thermal") ? View.THERMAL : part.has("quad") ? View.QUAD : part.has("mono") ? View.MONO : View.DUAL;
                }
            }
        }
        return null;
    }

    /** Whether what they wear hides their warmth. */
    public static boolean thermalHidden(LivingEntity body) {
        GunPart top = GunParts.known(Rounds.id(Wardrobe.get(body, Wardrobe.SLOTS.indexOf(GunPart.Slot.TOP))));
        return top != null && top.has("anti_thermal");
    }

    /** Whether the gun in their main hand has a night vision clip-on: it shows while they aim. */
    public static boolean nightSight(LivingEntity body) {
        ItemStack gun = body.getMainHandItem();
        return GunItem.isGun(gun) && has(GunItem.tree(gun), "night_sight");
    }

    /** Whether the gun in their main hand has a thermal sight or clip-on: it shows while they aim. */
    public static boolean thermalSight(LivingEntity body) {
        ItemStack gun = body.getMainHandItem();
        return GunItem.isGun(gun) && has(GunItem.tree(gun), "thermal");
    }

    /** Whether the thermal sight on their gun is a clip-on in front of another sight. */
    public static boolean clipOn(LivingEntity body) {
        ItemStack gun = body.getMainHandItem();
        return GunItem.isGun(gun) && has(GunItem.tree(gun), "clip");
    }

    private static boolean has(PartTree tree, String tag) {
        GunPart part = GunParts.known(tree.part());
        return part != null && part.has(tag) || tree.parts().values().stream().anyMatch(child -> has(child, tag));
    }

    /** Whether an infrared pointer or light on a gun they hold is switched on. */
    public static boolean irLight(LivingEntity body) {
        for (InteractionHand hand : InteractionHand.values()) {
            ItemStack gun = body.getItemInHand(hand);
            if (GunItem.isGun(gun) && GunItem.state(gun).lamp() && shines(GunItem.tree(gun))) {
                return true;
            }
        }
        return false;
    }

    private static boolean shines(PartTree tree) {
        GunPart part = GunParts.known(tree.part());
        return part != null && part.beam() != null && infrared(part.beam().color()) || tree.parts().values().stream().anyMatch(NightGear::shines);
    }
}
