package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class FeedTest {
    private static final GunPart BOX = GunParts.all().get("oa:iw4_magazine");
    private static final GunPart TUBE = GunParts.all().get("oa:g12_tube_standard");
    private static final GunPart CYLINDER = GunParts.all().get("oa:r6_cylinder");

    private static PartTree build(String name) {
        return GunParts.builds().get(name);
    }

    @Test
    void aMagazineOnAChassisIsFound() {
        assertEquals("oa:ap30_magazine", Feed.magazine(build("ap30")).id());
        assertEquals(List.of("chassis", "mag"), GunBuild.magazine(build("ap30")).path());
        assertEquals(List.of("mag"), GunBuild.magazine(build("iw4")).path());
        assertNotNull(GunBuild.mount(build("ap30"), GunBuild.magazine(build("ap30")), "oa:ap30_magazine_short"));
    }

    @Test
    void aPumpLeavesTheChamberEmptyUntilItIsWorked() {
        GunState state = Feed.full(TUBE, "shell");
        assertEquals(5, state.rounds().size());
        GunState shot = Feed.shot(state, TUBE, "pump");
        assertEquals("", Feed.next(shot, TUBE));
        assertTrue(Feed.hungry(shot, TUBE));
        assertEquals("shell", Feed.next(shot.feed(), TUBE));
        assertEquals(4, shot.feed().rounds().size());
        assertEquals(1, shot.spent());
        assertEquals(0, Feed.shot(state, BOX, "semi").spent());
        assertFalse(Feed.hungry(Feed.shot(state, BOX, "semi"), BOX));
    }

    @Test
    void aTubeFillsTheChamberFirst() {
        GunState state = GunState.EMPTY;
        for (int i = 0; i < 6; i++) {
            assertTrue(Feed.room(state, TUBE), "shell " + i);
            state = Feed.insert(state, TUBE, "shell" + i);
        }
        assertFalse(Feed.room(state, TUBE));
        assertEquals("shell0", state.chamber());
        assertEquals(5, state.rounds().size());
        assertFalse(Feed.room(GunState.EMPTY, BOX));
    }

    @Test
    void aCylinderFiresWithoutAChamber() {
        GunState state = GunState.EMPTY;
        for (int i = 0; i < 6; i++) {
            state = Feed.insert(state, CYLINDER, "r" + i);
        }
        assertFalse(Feed.room(state, CYLINDER));
        assertEquals("", state.chamber());
        assertEquals("r5", Feed.next(state, CYLINDER));
        assertEquals("r4", Feed.next(Feed.turned(state), CYLINDER));
        assertEquals(6, Feed.turned(state).rounds().size());
        for (int i = 0; i < 6; i++) {
            state = Feed.shot(state, CYLINDER, "double");
        }
        assertEquals(6, state.spent());
        assertEquals("", Feed.next(state, CYLINDER));
        assertFalse(Feed.hungry(Feed.full(CYLINDER, "r").withJam(GunState.Jam.NONE), CYLINDER));
    }

    @Test
    void onlyAMagazineThatComesOutCanDoubleFeed() {
        assertEquals(GunState.Jam.DOUBLE_FEED, Feed.jam(BOX, .99F));
        assertEquals(GunState.Jam.STOVEPIPE, Feed.jam(TUBE, .99F));
        assertEquals(GunState.Jam.MISFIRE, Feed.jam(CYLINDER, .99F));
    }

    @Test
    void theMagnifierWorksOnlyBehindAPlainSight() {
        PartTree gun = build("iw4_irons");
        assertEquals(1, GunStats.zoom(gun));
        gun = GunBuild.unmount(gun, List.of("upper", "top@10")).gun();
        PartTree alone = GunBuild.mount(gun, List.of("upper", "top@7"), "oa:magnifier").gun();
        assertEquals(1, GunStats.zoom(alone));
        PartTree both = GunBuild.mount(alone, List.of("upper", "top@3"), "oa:micro_dot").gun();
        assertEquals("oa:micro_dot", GunStats.sight(both).part());
        assertEquals(3, GunStats.zoom(both));
        assertEquals(16, GunStats.zoom(build("ap30")));
    }

    @Test
    void pelletsScatterWithTheChokeAndTheBarrel() {
        Round shot = Round.of("oa:round_12_buck");
        assertEquals(9, shot.pellets());
        assertEquals(1, Round.of("oa:round_12_slug").pellets());
        double plain = Handling.scatter(GunStats.of(build("g12")), shot);
        assertTrue(plain > .5 && plain < 1.5, "" + plain);
        assertTrue(Handling.scatter(GunStats.of(build("g12_tactical")), shot) > plain);
        assertTrue(Handling.scatter(GunStats.of(build("g12_field")), shot) < plain);
        assertEquals(0, Handling.scatter(GunStats.of(build("g12")), Round.of("oa:round_12_slug")));
    }

    @Test
    void everyGunHasItsModesAndARoundThatFits() {
        GunParts.builds().forEach((name, gun) -> {
            GunPart root = GunParts.all().get(gun.part());
            GunPart magazine = Feed.magazine(gun);
            assertEquals(root.caliber(), magazine.caliber(), name);
            assertTrue(Round.all().values().stream().anyMatch(r -> r.caliber().equals(root.caliber())), name);
            assertTrue(List.of("auto", "burst", "semi", "pump", "bolt", "double").containsAll(root.modes()) && !root.modes().isEmpty(), name);
            assertEquals(root.modes().stream().anyMatch(Feed::manual), root.stat("cycle") > 0, name);
            assertTrue(GunStats.of(gun).velocity() > 0, name);
        });
    }
}
