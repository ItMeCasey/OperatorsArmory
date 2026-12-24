package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Map;
import org.junit.jupiter.api.Test;

class GunPartsTest {
    private static int count(PartTree tree) {
        return 1 + tree.parts().values().stream().mapToInt(GunPartsTest::count).sum();
    }

    @Test
    void everySampleBuildFitsTogether() {
        assertFalse(GunParts.builds().isEmpty());
        GunParts.builds().forEach((name, tree) -> {
            assertTrue(GunParts.all().get(tree.part()).isRoot(), name);
            assertEquals(count(tree), GunParts.place(tree).size(), name);
        });
    }

    @Test
    void everySocketHasAPartThatFits() {
        GunParts.all().values().forEach(p -> p.sockets().forEach((name, s) ->
                assertTrue(GunParts.all().values().stream().anyMatch(c -> c.slots().contains(s.accepts())), p.id() + "." + name)));
        GunParts.all().values().forEach(p -> p.rails().forEach((name, rail) ->
                assertTrue(GunParts.all().keySet().stream().anyMatch(c -> GunParts.fits(c, p.id(), name + "@" + rail.count() / 2, 180)), p.id() + "." + name)));
    }

    @Test
    void theMuzzleSitsAtTheEndOfTheBarrel() {
        var brake = GunParts.place(GunParts.builds().get("iw4_long")).stream().filter(p -> p.part().equals("oa:iw4_brake")).findFirst().orElseThrow();
        assertEquals(-6 - 14.5 * 25.4 / 15 * .8 + .9, brake.z(), .01);
        assertEquals(0, brake.y(), .001);
    }

    @Test
    void wrongAndUnknownPartsAreLeftOut() {
        PartTree tree = new PartTree("oa:m9c_frame", Map.of("mag", new PartTree("oa:iw4_magazine"), "slide", new PartTree("other:thing"), "nowhere", new PartTree("oa:m9c_slide")));
        assertEquals(1, GunParts.place(tree).size());
    }

    @Test
    void treesWithTheSamePartsAreEqual() {
        PartTree a = new PartTree("x", Map.of("a", new PartTree("y"), "b", new PartTree("z")));
        PartTree b = new PartTree("x", Map.of("b", new PartTree("z"), "a", new PartTree("y")));
        assertEquals(a, b);
        assertEquals(a.hashCode(), b.hashCode());
    }
}
