package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

/** The test add-on's content, read the way the game reads it. */
class AddedTest {
    @Test
    void theTestAddonGoesIn() {
        Added.Ids ids = Added.add("oatest", AddedTest.class);
        assertEquals(3, ids.parts().size());
        assertEquals("9x19", Round.of("oatest:round_tern_9").caliber());
        assertEquals("oatest:box_tern_9", Round.box("oatest:round_tern_9"));
        assertTrue(GunParts.builds().containsKey("oatest_tern"));
        assertTrue(GunParts.fits("oatest:tern_magazine", "oatest:tern_receiver", "mag", 0));
    }
}
