package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.itmecasey.oa.gun.ItemActionRules.Bounds;
import com.itmecasey.oa.gun.ItemActionRules.BuiltIn;
import com.itmecasey.oa.gun.ItemActionRules.ItemFacts;
import java.util.List;
import org.junit.jupiter.api.Test;

class ItemActionRulesTest {
    @Test
    void plainItemShowsOnlyCommonActions() {
        ItemFacts facts = new ItemFacts(false, false, 0, false, false, 0, false, false);
        assertFalse(facts.canUnload());
        assertFalse(facts.canEquip());
        assertFalse(facts.canUnequip());
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.DROP, BuiltIn.DELETE), ItemActionRules.allActions(facts));
    }

    @Test
    void loadedGunShowsUnload() {
        ItemFacts withMag = new ItemFacts(true, true, 0, false, false, 0, false, false);
        assertTrue(withMag.canUnload());
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.UNLOAD), ItemActionRules.topActions(withMag));

        ItemFacts withChamber = new ItemFacts(true, false, 0, true, false, 0, false, false);
        assertTrue(withChamber.canUnload());

        ItemFacts unloadedNoMag = new ItemFacts(true, false, 0, false, false, 0, false, false);
        assertFalse(unloadedNoMag.canUnload());
    }

    @Test
    void magazineShowsUnloadOnlyWhenContainingRounds() {
        ItemFacts emptyMag = new ItemFacts(false, false, 0, false, true, 0, false, false);
        assertFalse(emptyMag.canUnload());

        ItemFacts loadedMag = new ItemFacts(false, false, 0, false, true, 15, false, false);
        assertTrue(loadedMag.canUnload());
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.UNLOAD, BuiltIn.DROP, BuiltIn.DELETE), ItemActionRules.allActions(loadedMag));
    }

    @Test
    void wearableTogglesEquipAndUnequip() {
        ItemFacts inBag = new ItemFacts(false, false, 0, false, false, 0, true, false);
        assertTrue(inBag.canEquip());
        assertFalse(inBag.canUnequip());
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.EQUIP), ItemActionRules.topActions(inBag));

        ItemFacts worn = new ItemFacts(false, false, 0, false, false, 0, true, true);
        assertFalse(worn.canEquip());
        assertTrue(worn.canUnequip());
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.UNEQUIP), ItemActionRules.topActions(worn));
    }

    @Test
    void clampKeepsMenuInsideScreenBounds() {
        assertEquals(new Bounds(100, 80), ItemActionRules.clamp(100, 80, 90, 60, 480, 270, 4));
        assertEquals(new Bounds(386, 206), ItemActionRules.clamp(470, 260, 90, 60, 480, 270, 4));
        assertEquals(new Bounds(4, 4), ItemActionRules.clamp(-10, -5, 90, 60, 480, 270, 4));
        assertEquals(new Bounds(4, 4), ItemActionRules.clamp(20, 20, 500, 300, 480, 270, 4));
    }

    @Test
    void installAndUseAppearInExpectedOrder() {
        ItemFacts part = new ItemFacts(false, false, 0, false, true, 10, false, false, true, false);
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.INSTALL, BuiltIn.UNLOAD), ItemActionRules.topActions(part));

        ItemFacts usable = new ItemFacts(false, false, 0, false, false, 0, false, false, false, true);
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.USE), ItemActionRules.topActions(usable));
    }

    @Test
    void stripAttachmentsAppearsForGunsAndArmorWithRemovableParts() {
        ItemFacts gunWithParts = new ItemFacts(true, true, 10, true, false, 0, false, false, false, false, true);
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.UNLOAD, BuiltIn.STRIP), ItemActionRules.topActions(gunWithParts));

        ItemFacts bareGun = new ItemFacts(true, false, 0, false, false, 0, false, false, false, false, false);
        assertFalse(ItemActionRules.topActions(bareGun).contains(BuiltIn.STRIP));

        ItemFacts plateCarrier = new ItemFacts(false, false, 0, false, false, 0, true, true, false, false, true);
        assertEquals(List.of(BuiltIn.INSPECT, BuiltIn.VIEW, BuiltIn.STRIP, BuiltIn.UNEQUIP), ItemActionRules.topActions(plateCarrier));
    }
}
