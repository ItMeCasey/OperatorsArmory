package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.itmecasey.oa.gun.Armor.Zone;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class ArmorTest {
    private static final PartTree CARRIER = GunParts.armor().get("plate_carrier");

    private static Armor.Cover plate(int level, double wear) {
        GunPart any = GunParts.all().get("oa:plate_ceramic");
        return new Armor.Cover(List.of(), new GunPart("test:plate", "", any.slots(), Map.of(), Map.of(), 0, null, Set.of(), any.solid(), any.bounds(), Map.of(), "", 0, List.of(), null, null, null,
                null, new GunPart.Guard(level, Set.of(Zone.CHEST), 100), Set.of()), wear);
    }

    private static boolean stops(int level, String round) {
        Round r = Round.of("oa:round_" + round);
        return Armor.hit(plate(level, 0), Flight.pierce(r, r.speed() * r.velocity()), r.damage()).stopped();
    }

    @Test
    void levelsStopWhatThePlanSays() {
        String[][] stoppedFrom = {{}, {"9_jhp", "357_jhp", "12_bird"}, {"9_fmj", "9_hot", "357_fmj", "12_buck"}, {"556_fmj", "762_fmj", "9_ap", "12_slug"}, {"762x51_fmj", "762x51_match", "556_ap", "357_ap"},
                {"762_ap", "12_apslug"}, {"762x51_ap"}};
        for (int level = 1; level < stoppedFrom.length; level++) {
            for (String round : stoppedFrom[level]) {
                assertTrue(stops(level, round), round);
                assertFalse(stops(level - 1, round), round);
            }
        }
    }

    @Test
    void subsonicRoundsPierceOneLevelLess() {
        for (String caliber : List.of("556", "762", "762x51", "9")) {
            assertEquals(Round.of("oa:round_" + caliber + "_fmj").pierce() - 1, Round.of("oa:round_" + caliber + "_subsonic").pierce(), caliber);
        }
    }

    @Test
    void distanceMakesARoundWeaker() {
        Round r = Round.of("oa:round_762x51_ap");
        assertFalse(Armor.hit(plate(5, 0), Flight.pierce(r, r.speed() * r.velocity()), 10).stopped());
        assertTrue(Armor.hit(plate(5, 0), Flight.pierce(r, r.speed() * r.velocity() * .5), 10).stopped());
    }

    @Test
    void theUsualPierceIsCloseToTheRealOne() {
        Round.builtIn().values().forEach(r -> assertEquals(r.pierce(), Round.usualPierce(r.damage(), r.penetration()), 1.01, r.id()));
    }

    @Test
    void aStoppedRoundIsABluntHitAndAHoleWearsMore() {
        Armor.Outcome stopped = Armor.hit(plate(4, 0), 4, 10);
        Armor.Outcome through = Armor.hit(plate(4, 0), 5, 10);
        assertEquals(Armor.BLUNT, stopped.share());
        assertTrue(through.share() > .5 && through.share() < 1);
        assertTrue(through.wear() > stopped.wear());
        assertTrue(Armor.hit(plate(2, 0), 5, 10).share() > through.share());
    }

    @Test
    void wornPlatesLoseLevels() {
        assertEquals(4, plate(4, .5).level());
        assertEquals(3, plate(4, .51).level());
        assertEquals(2, plate(4, .8).level());
        assertEquals(0, plate(4, 1).level());
        assertEquals(0, plate(1, .8).level());
    }

    @Test
    void zones() {
        assertEquals(Zone.FACE, Armor.zone(true, .95, -1, 0));
        assertEquals(Zone.HEAD, Armor.zone(true, 1.09, -1, 0));
        assertEquals(Zone.HEAD, Armor.zone(true, .95, 1, 0));
        assertEquals(Zone.NECK, Armor.zone(false, .8, -1, 0));
        assertEquals(Zone.CHEST, Armor.zone(false, .7, -1, 0));
        assertEquals(Zone.BACK, Armor.zone(false, .7, 1, 0));
        assertEquals(Zone.SIDES, Armor.zone(false, .7, 0, 0));
        assertEquals(Zone.SIDES, Armor.zone(false, .7, -1, .9));
        assertEquals(Zone.GROIN, Armor.zone(false, .5, 1, 0));
        assertEquals(Zone.THIGHS, Armor.zone(false, .3, 0, 0));
        assertEquals(Zone.SHINS, Armor.zone(false, .1, 0, 0));
    }

    @Test
    void onlyTheCoveredPlaceIsProtected() {
        assertEquals("oa:plate_ceramic", Armor.cover(CARRIER, Zone.CHEST, path -> 0).part().id());
        assertEquals("oa:plate_ceramic", Armor.cover(CARRIER, Zone.BACK, path -> 0).part().id());
        assertNull(Armor.cover(CARRIER, Zone.GROIN, path -> 0));
        assertNull(Armor.cover(CARRIER, Zone.CHEST, path -> 1));
        assertNull(Armor.cover(new PartTree("oa:plate_carrier"), Zone.CHEST, path -> 0));
        PartTree noBack = GunBuild.unmount(CARRIER, List.of("back")).gun();
        assertNull(Armor.cover(noBack, Zone.BACK, path -> 0));
        assertEquals(List.of("front"), Armor.cover(noBack, Zone.CHEST, path -> 0).path());
    }

    @Test
    void theHelmetCoversTheHeadButNotTheFace() {
        PartTree helmet = GunParts.armor().get("ballistic_helmet");
        assertEquals(2, Armor.cover(helmet, Zone.HEAD, path -> 0).level());
        assertNull(Armor.cover(helmet, Zone.FACE, path -> 0));
    }

    @Test
    void everyPieceCoversOnlyPlacesOfItsSlot() {
        GunParts.armor().forEach((name, build) -> {
            GunPart.Slot slot = GunParts.known(build.part()).worn();
            for (GunParts.Placed placed : GunParts.place(build)) {
                GunPart.Guard guard = GunParts.known(placed.part()).guard();
                if (guard != null && !GunParts.known(placed.part()).id().equals("oa:shoulder_pads")) {
                    assertTrue(Armor.zones(slot).containsAll(guard.zones()), name + " " + placed.part() + " " + guard.zones());
                }
            }
        });
    }

    @Test
    void theHeaviestSetIsSlowButNotStuck() {
        double heavy = 0;
        for (String name : List.of("assault_vest", "heavy_helmet_shield", "combat_trousers_guards", "combat_boots")) {
            heavy += GunParts.place(GunParts.armor().get(name)).stream().mapToDouble(p -> GunParts.known(p.part()).stat("weight")).sum();
        }
        assertTrue(Handling.burden(heavy, true) > .15 && Handling.burden(heavy, true) <= .3, heavy + " kg");
        assertEquals(0, Handling.burden(heavy, false));
        assertEquals(80, Handling.fromPouch(100));
    }

    @Test
    void blastsAreHeldOffByLevel() {
        assertEquals(1, Armor.blast(0, 0));
        assertTrue(Armor.blast(5, 3) < Armor.blast(2, 2) && Armor.blast(2, 2) < 1);
    }

    @Test
    void everyZoneBelongsToAPartOfTheBody() {
        for (Armor.Zone zone : Armor.Zone.values()) {
            assertTrue(java.util.List.of("head", "chest", "stomach", "arms", "legs").contains(Armor.part(zone)), zone.name());
        }
        assertEquals("arms", Armor.part(Armor.zone(false, .65, 0, 0)));
        assertEquals("stomach", Armor.part(Armor.zone(false, .5, -1, 0)));
    }

    @Test
    void expeditionPackHoldsOver36SlotsAndEarProtectionTiersAreTagged() {
        GunPart pack = GunParts.all().get("oa:expedition_pack");
        assertEquals(GunPart.Slot.BACK, pack.worn());
        assertEquals(45, (int) pack.stat("pocket_anything"));
        assertTrue(pack.stat("pocket_anything") > GunParts.all().get("oa:field_rucksack").stat("pocket_anything"));
        assertTrue(pack.stat("weight") > GunParts.all().get("oa:field_rucksack").stat("weight"));
        assertTrue(GunParts.all().get("oa:ear_plugs").has("ears_1"));
        assertTrue(GunParts.all().get("oa:ear_protection").has("ears_2"));
        assertTrue(GunParts.all().get("oa:headset_top").has("ears_3"));
    }
}
