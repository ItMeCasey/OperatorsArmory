package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class GunBuildTest {
    private static final PartTree RIFLE = GunParts.builds().get("iw4");

    private static List<String> parts(PartTree gun) {
        return new ArrayList<>(GunParts.place(gun).stream().map(GunParts.Placed::part).sorted().toList());
    }

    @Test
    void aSwapKeepsWhatFitsOnTheNewPart() {
        var change = GunBuild.mount(RIFLE, List.of("upper", "barrel"), "oa:iw4_barrel_long");
        assertNotNull(change);
        assertEquals(List.of("oa:iw4_barrel_short"), change.removed());
        assertEquals("oa:suppressor", GunBuild.at(change.gun(), List.of("upper", "barrel", "muzzle")).part());
    }

    @Test
    void takingAPartOffReturnsEverythingOnIt() {
        var change = GunBuild.unmount(RIFLE, List.of("upper"));
        assertNotNull(change);
        List<String> all = parts(change.gun());
        all.addAll(change.removed());
        assertEquals(parts(RIFLE), all.stream().sorted().toList());
        assertNull(GunBuild.at(change.gun(), List.of("upper")));
    }

    @Test
    void nothingIsLostOrMadeByAnyChange() {
        for (PartTree gun : GunParts.builds().values()) {
            for (GunBuild.Spot spot : GunBuild.spots(gun)) {
                for (String part : GunParts.all().keySet()) {
                    var change = GunBuild.mount(gun, spot.path(), part);
                    if (change == null) {
                        continue;
                    }
                    List<String> before = parts(gun);
                    before.add(part);
                    List<String> after = parts(change.gun());
                    after.addAll(change.removed());
                    assertEquals(before.stream().sorted().toList(), after.stream().sorted().toList(), part + " on " + spot.path());
                }
            }
        }
    }

    @Test
    void partsThatWouldClashAreRefused() {
        PartTree scoped = GunBuild.mount(RIFLE, List.of("upper", "top@4"), "oa:scope").gun();
        assertNull(GunBuild.mount(scoped, List.of("upper", "top@8"), "oa:rear_sight"));
        assertNull(GunBuild.mount(scoped, List.of("upper", "top@5"), "oa:micro_dot"));
    }

    @Test
    void aScopeAndARearSightShareARailWhenThereIsRoom() {
        PartTree scoped = GunBuild.mount(RIFLE, List.of("upper", "top@4"), "oa:scope").gun();
        PartTree forward = GunBuild.move(scoped, List.of("upper", "top@4"), spot(scoped, "upper", "top@3"));
        assertNotNull(forward);
        assertNotNull(GunBuild.mount(forward, List.of("upper", "top@10"), "oa:rear_sight"));
    }

    private static GunBuild.Spot spot(PartTree gun, String... path) {
        return GunBuild.spots(gun).stream().filter(s -> s.path().equals(List.of(path))).findFirst().orElseThrow();
    }

    @Test
    void movingAPartKeepsWhatIsOnIt() {
        PartTree gun = GunParts.builds().get("iw4_rails");
        PartTree moved = GunBuild.move(gun, List.of("upper", "handguard", "mount_bottom@1"), spot(gun, "upper", "handguard", "mount_bottom@3"));
        assertNotNull(moved);
        assertEquals(parts(gun), parts(moved));
        assertEquals("oa:foregrip", GunBuild.at(moved, List.of("upper", "handguard", "mount_bottom@3", "rail@2")).part());
        assertNull(GunBuild.move(gun, List.of("upper", "handguard", "mount_bottom@1"), spot(gun, "upper", "handguard", "mount_bottom@1", "rail@4")));
        assertNull(GunBuild.move(gun, List.of("upper", "top@4"), spot(gun, "upper", "handguard", "mount_left@1", "rail@4")));
    }

    @Test
    void railsTakeOnlyWhatBelongsOnThatSide() {
        PartTree quad = GunParts.builds().get("iw4_long");
        assertNull(GunBuild.mount(quad, List.of("upper", "handguard", "left@4"), "oa:foregrip"));
        assertNull(GunBuild.mount(quad, List.of("upper", "handguard", "bottom@6"), "oa:holo_sight"));
        assertNotNull(GunBuild.mount(quad, List.of("upper", "handguard", "left@4"), "oa:laser"));
        assertNotNull(GunBuild.mount(quad, List.of("upper", "handguard", "right@4"), "oa:weapon_light"));
        assertNull(GunBuild.mount(quad, List.of("upper", "handguard", "left"), "oa:laser"));
        for (String wrong : new String[] {"left@9", "left@-1", "left@04", "left@", "left@x", "left@99999999999"}) {
            assertNull(GunBuild.mount(quad, List.of("upper", "handguard", wrong), "oa:laser"), wrong);
        }
    }

    /** The scripts that make the models work out the same list from the same boxes. */
    @Test
    void everyRailPositionMatchesTheModels() throws Exception {
        try (var in = new java.io.InputStreamReader(getClass().getResourceAsStream("/rail_positions.json"))) {
            var expected = com.google.gson.JsonParser.parseReader(in).getAsJsonObject();
            assertTrue(expected.getAsJsonArray("iw4").size() > 20);
            GunParts.builds().forEach((name, gun) -> {
                List<String> found = new ArrayList<>();
                for (GunBuild.Spot spot : GunBuild.spots(gun)) {
                    for (String part : GunParts.all().keySet()) {
                        if (spot.onRail() && spot.part() == null && GunBuild.mount(gun, spot, part) != null) {
                            found.add(String.join("/", spot.path()) + " " + part.substring(3));
                        }
                    }
                }
                List<String> want = new ArrayList<>();
                expected.getAsJsonArray(name).forEach(e -> want.add(e.getAsString()));
                assertEquals(want, found.stream().sorted().toList(), name);
            });
        }
    }

    @Test
    void aClampMustBeOnTheRail() {
        PartTree quad = GunBuild.unmount(GunParts.builds().get("iw4_long"), List.of("upper", "top@4")).gun();
        assertNull(GunBuild.mount(quad, List.of("upper", "top@0"), "oa:scope"));
        assertNotNull(GunBuild.mount(quad, List.of("upper", "top@2"), "oa:scope"));
    }

    @Test
    void swappingTheHandguardReturnsWhatHasNoPlaceOnTheNewOne() {
        var change = GunBuild.mount(GunParts.builds().get("iw4_rails"), List.of("upper", "handguard"), "oa:iw4_handguard_quad");
        assertNotNull(change);
        assertTrue(change.removed().containsAll(List.of("oa:rail_section_short", "oa:foregrip", "oa:laser", "oa:weapon_light")));
    }

    @Test
    void everyMountedPartIsClearOfTheRest() {
        for (PartTree gun : GunParts.builds().values()) {
            var placed = GunParts.place(gun);
            for (var a : placed) {
                for (var b : placed) {
                    assertFalse(a != b && GunParts.clash(a, b), a.part() + " " + b.part());
                }
            }
        }
    }

    @Test
    void wrongPartsAndPathsAreRefused() {
        assertNull(GunBuild.mount(RIFLE, List.of("mag"), "oa:zk47_magazine"));
        assertNull(GunBuild.mount(RIFLE, List.of("mag"), "oa:iw4_magazine"));
        assertNull(GunBuild.mount(RIFLE, List.of("nowhere"), "oa:iw4_magazine"));
        assertNull(GunBuild.mount(RIFLE, List.of(), "oa:iw4_magazine"));
        assertNull(GunBuild.unmount(RIFLE, List.of("upper", "nowhere")));
        assertNull(GunBuild.unmount(RIFLE, List.of()));
    }

    @Test
    void aMuzzleDeviceNeedsRoomInFrontOfTheHandguard() {
        assertTrue(GunBuild.muzzleClears(10, 12));
        assertFalse(GunBuild.muzzleClears(11, 12));
    }

    @Test
    void aGunKnowsWhatItIsMissing() {
        GunParts.builds().forEach((name, gun) -> assertTrue(GunBuild.missing(gun).isEmpty(), name));
        assertEquals(3, GunBuild.missing(new PartTree("oa:iw4_lower")).size());
        PartTree noGas = GunBuild.unmount(RIFLE, List.of("upper", "barrel", "gas")).gun();
        assertEquals("gas", GunBuild.missing(noGas).getFirst().name());
    }

    @Test
    void everyGunCanBeBuiltFromItsRoot() {
        GunParts.builds().forEach((name, gun) -> {
            PartTree built = new PartTree(gun.part());
            for (GunBuild.Spot spot : GunBuild.spots(gun)) {
                if (spot.part() != null) {
                    var change = GunBuild.mount(built, spot.path(), spot.part());
                    assertNotNull(change, name + " " + spot.path());
                    built = change.gun();
                }
            }
            assertEquals(gun, built);
        });
    }

    @Test
    void statsFollowTheParts() {
        GunStats quiet = GunStats.of(RIFLE);
        GunStats bare = GunStats.of(GunBuild.unmount(RIFLE, List.of("upper", "barrel", "muzzle")).gun());
        assertTrue(quiet.noise() < bare.noise() / 1.5);
        assertTrue(quiet.verticalRecoil() < bare.verticalRecoil());
        assertTrue(quiet.weight() > bare.weight());
        assertEquals(0, GunStats.of(new PartTree("oa:iw4_lower")).velocity());
        GunStats zk = GunStats.of(GunParts.builds().get("zk47"));
        assertEquals(93.4, zk.verticalRecoil(), .1);
        assertEquals(42, zk.ergonomics(), .01);
        assertEquals(3.31, zk.weight(), .01);
    }

    @Test
    void severalLasersEachKeepTheirColor() {
        PartTree gun = GunParts.builds().get("iw4_long");
        gun = GunBuild.mount(gun, List.of("upper", "handguard", "left@3"), "oa:laser").gun();
        gun = GunBuild.mount(gun, List.of("upper", "handguard", "right@3"), "oa:laser_green").gun();
        List<Integer> colors = GunParts.place(gun).stream().map(p -> GunParts.known(p.part()).beam()).filter(java.util.Objects::nonNull).map(GunPart.Beam::color).sorted().toList();
        assertEquals(List.of(0x22FF3C, 0xFF2A1A), colors);
    }
}
