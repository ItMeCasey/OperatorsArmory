package com.itmecasey.oa.gun;

import java.util.List;
import java.util.Locale;

/** Pure rules for Shift+click destination priority in the gear/loot screen. */
public final class QuickMoveRules {
    /** Logical destination buckets in {@code GearMenu}. */
    public enum Target {
        EQUIP,
        WEAPON_SLOTS,
        RIG,
        POCKETS,
        BACKPACK,
        SECURE,
        INVENTORY
    }

    /** High-level item category used to pick preferred Shift+click destinations. */
    public enum Kind {
        GUN,
        COMBAT_SUPPLY,
        AID_OR_PROVISION,
        OTHER
    }

    private static final List<String> AID_AND_PROVISION_KEYWORDS = List.of(
            "bandage",
            "gauze",
            "medkit",
            "med_",
            "ifak",
            "afak",
            "splint",
            "tourniquet",
            "painkiller",
            "injector",
            "syringe",
            "morphine",
            "saline",
            "stim",
            "water",
            "juice",
            "milk",
            "soda",
            "cola",
            "tea",
            "coffee",
            "drink",
            "canteen",
            "ration",
            "food",
            "soup",
            "stew",
            "jerky",
            "chocolate",
            "cookie",
            "cracker",
            "granola",
            "candy",
            "chips",
            "protein_bar",
            "trail_mix"
    );

    private static final List<Target> GUN_ORDER = List.of(
            Target.WEAPON_SLOTS, Target.BACKPACK, Target.RIG, Target.POCKETS, Target.SECURE, Target.INVENTORY);
    private static final List<Target> COMBAT_SUPPLY_ORDER = List.of(
            Target.RIG, Target.POCKETS, Target.BACKPACK, Target.SECURE, Target.WEAPON_SLOTS, Target.INVENTORY);
    private static final List<Target> AID_ORDER = List.of(
            Target.POCKETS, Target.RIG, Target.BACKPACK, Target.SECURE, Target.INVENTORY);
    private static final List<Target> OTHER_ORDER = List.of(
            Target.BACKPACK, Target.RIG, Target.POCKETS, Target.SECURE, Target.INVENTORY);

    private static final List<Target> WEARABLE_GUN_ORDER = prependEquip(GUN_ORDER);
    private static final List<Target> WEARABLE_COMBAT_SUPPLY_ORDER = prependEquip(COMBAT_SUPPLY_ORDER);
    private static final List<Target> WEARABLE_AID_ORDER = prependEquip(AID_ORDER);
    private static final List<Target> WEARABLE_OTHER_ORDER = prependEquip(OTHER_ORDER);

    private QuickMoveRules() {
    }

    private static List<Target> prependEquip(List<Target> rest) {
        Target[] out = new Target[rest.size() + 1];
        out[0] = Target.EQUIP;
        for (int i = 0; i < rest.size(); i++) {
            out[i + 1] = rest.get(i);
        }
        return List.of(out);
    }

    /** Classifies an item from its gameplay flags and registry id. */
    public static Kind classify(
            boolean isGunOrMelee,
            boolean isMagazineAmmoOrGrenade,
            boolean isFoodOrConsumable,
            String namespace,
            String path) {
        if (isGunOrMelee) {
            return Kind.GUN;
        }
        if (isMagazineAmmoOrGrenade) {
            return Kind.COMBAT_SUPPLY;
        }
        if (isFoodOrConsumable || isAidOrProvisionId(namespace, path)) {
            return Kind.AID_OR_PROVISION;
        }
        return Kind.OTHER;
    }

    /** Returns true when a registry id looks like medical supplies, food, or drink (e.g. {@code oi:*} items). */
    public static boolean isAidOrProvisionId(String namespace, String path) {
        if (namespace != null && namespace.equalsIgnoreCase("oi")) {
            return true;
        }
        if (path == null || path.isEmpty()) {
            return false;
        }
        String lower = path.toLowerCase(Locale.ROOT);
        for (String keyword : AID_AND_PROVISION_KEYWORDS) {
            if (lower.contains(keyword)) {
                return true;
            }
        }
        return false;
    }

    /** Returns the ordered destination buckets for Shift+clicking an item into player gear. */
    public static List<Target> priority(Kind kind, boolean wearable) {
        return switch (kind) {
            case GUN -> wearable ? WEARABLE_GUN_ORDER : GUN_ORDER;
            case COMBAT_SUPPLY -> wearable ? WEARABLE_COMBAT_SUPPLY_ORDER : COMBAT_SUPPLY_ORDER;
            case AID_OR_PROVISION -> wearable ? WEARABLE_AID_ORDER : AID_ORDER;
            case OTHER -> wearable ? WEARABLE_OTHER_ORDER : OTHER_ORDER;
        };
    }
}
