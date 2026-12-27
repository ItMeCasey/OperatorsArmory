package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.itmecasey.oa.gun.QuickMoveRules.Kind;
import com.itmecasey.oa.gun.QuickMoveRules.Target;
import java.util.List;
import org.junit.jupiter.api.Test;

class QuickMoveRulesTest {
    @Test
    void gunsPrioritizeWeaponSlotsThenFallback() {
        Kind kind = QuickMoveRules.classify(true, false, false, "oa", "iw4");
        assertEquals(Kind.GUN, kind);
        assertEquals(
                List.of(Target.WEAPON_SLOTS, Target.BACKPACK, Target.RIG, Target.POCKETS, Target.SECURE, Target.INVENTORY),
                QuickMoveRules.priority(kind, false));
    }

    @Test
    void magsAmmoAndGrenadesPrioritizeRigThenFallback() {
        Kind mag = QuickMoveRules.classify(false, true, false, "oa", "iw4_magazine");
        assertEquals(Kind.COMBAT_SUPPLY, mag);
        assertEquals(
                List.of(Target.RIG, Target.POCKETS, Target.BACKPACK, Target.SECURE, Target.WEAPON_SLOTS, Target.INVENTORY),
                QuickMoveRules.priority(mag, false));

        // Even if a grenade/supply somehow matches a food keyword or consumable flag, combat supply wins.
        Kind grenade = QuickMoveRules.classify(false, true, true, "oa", "smoke_grenade");
        assertEquals(Kind.COMBAT_SUPPLY, grenade);
    }

    @Test
    void medsFoodAndWaterPrioritizePocketsThenFallback() {
        Kind oiItem = QuickMoveRules.classify(false, false, false, "oi", "splint_kit");
        assertEquals(Kind.AID_OR_PROVISION, oiItem);
        assertEquals(
                List.of(Target.POCKETS, Target.RIG, Target.BACKPACK, Target.SECURE, Target.INVENTORY),
                QuickMoveRules.priority(oiItem, false));

        Kind food = QuickMoveRules.classify(false, false, true, "minecraft", "bread");
        assertEquals(Kind.AID_OR_PROVISION, food);

        Kind water = QuickMoveRules.classify(false, false, false, "mod", "water_pouch");
        assertEquals(Kind.AID_OR_PROVISION, water);
    }

    @Test
    void everythingElsePrioritizesBackpackThenFallback() {
        Kind misc = QuickMoveRules.classify(false, false, false, "ot", "circuit_board");
        assertEquals(Kind.OTHER, misc);
        assertEquals(
                List.of(Target.BACKPACK, Target.RIG, Target.POCKETS, Target.SECURE, Target.INVENTORY),
                QuickMoveRules.priority(misc, false));
    }

    @Test
    void wearablesTryEquipFirstAndKeepCategoryFallback() {
        assertEquals(
                List.of(Target.EQUIP, Target.BACKPACK, Target.RIG, Target.POCKETS, Target.SECURE, Target.INVENTORY),
                QuickMoveRules.priority(Kind.OTHER, true));
        assertTrue(QuickMoveRules.isAidOrProvisionId("oi", "anything"));
        assertTrue(QuickMoveRules.isAidOrProvisionId("other", "field_bandage"));
        assertFalse(QuickMoveRules.isAidOrProvisionId("ot", "steel_plate"));
    }
}
