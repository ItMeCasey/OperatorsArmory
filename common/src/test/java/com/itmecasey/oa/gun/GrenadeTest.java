package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import java.util.Map;
import org.junit.jupiter.api.Test;

class GrenadeTest {
    @Test
    void theModsOwnAreThere() {
        assertEquals(12, Grenade.all().size());
        assertEquals(7, Grenade.all().values().stream().filter(g -> g.kind() == Grenade.Kind.SMOKE).map(Grenade::color).distinct().count());
    }

    @Test
    void aFragKillsUpCloseAndFadesOut() {
        Grenade frag = Grenade.of("oa:grenade_frag");
        assertTrue(frag.damageAt(1.5) >= 20);
        assertTrue(frag.damageAt(5) < 12 && frag.damageAt(5) > 2);
        assertEquals(0, frag.damageAt(frag.radius()));
    }

    @Test
    void everyFragIsDifferent() {
        Grenade frag = Grenade.of("oa:grenade_frag");
        Grenade mini = Grenade.of("oa:grenade_mini");
        Grenade heavy = Grenade.of("oa:grenade_heavy");
        assertTrue(mini.fuse() < frag.fuse() && frag.fuse() < heavy.fuse());
        assertTrue(mini.radius() < frag.radius() && frag.radius() < heavy.radius());
        assertTrue(mini.damageAt(1) < frag.damageAt(1) && frag.damageAt(1) < heavy.damageAt(1));
        assertTrue(mini.speed() > 1 && heavy.speed() < 1);
        assertEquals(java.util.List.of("oa:grenade_impact"), Grenade.all().values().stream().filter(Grenade::impact).map(Grenade::id).toList());
    }

    @Test
    void aFlashIsWorstForEyesOnIt() {
        Grenade flash = Grenade.of("oa:grenade_flash");
        assertTrue(flash.blinds(2, 1) > 60);
        assertTrue(flash.blinds(2, -1) < flash.blinds(2, 1) / 4);
        assertTrue(flash.blinds(10, 1) < flash.blinds(2, 1));
        assertEquals(0, flash.blinds(flash.radius() + 1, 1));
    }

    @Test
    void smokeGrowsStaysAndGoes() {
        Grenade smoke = Grenade.of("oa:grenade_smoke_white");
        assertTrue(smoke.cloud(0) > 0 && smoke.cloud(0) < smoke.radius() / 2);
        assertEquals(smoke.radius(), smoke.cloud(100), 1e-6);
        assertEquals(0, smoke.cloud(smoke.duration() + 100));
    }

    @Test
    void smokeOnlyHidesWhatIsBehindOrInIt() {
        assertEquals(8, Grenade.inside(-10, 0, 0, 10, 0, 0, 0, 0, 0, 4), 1e-6);
        assertEquals(4, Grenade.inside(0, 0, 0, 10, 0, 0, 0, 0, 0, 4), 1e-6);
        assertEquals(0, Grenade.inside(-10, 5, 0, 10, 5, 0, 0, 0, 0, 4));
        assertEquals(0, Grenade.inside(-10, 0, 0, -6, 0, 0, 0, 0, 0, 4));
        assertEquals(0, Grenade.inside(6, 0, 0, 10, 0, 0, 0, 0, 0, 4));
    }

    @Test
    void aWrongFileKeepsTheModsOwn() {
        try {
            Map<String, String> wrong = Grenade.change(Map.of("oa:grenade_frag", JsonParser.parseString("{\"kind\":\"frag\",\"fuse\":-5}").getAsJsonObject(),
                    "minecraft:egg", JsonParser.parseString("{\"kind\":\"smoke\",\"duration\":100}").getAsJsonObject()));
            assertEquals(java.util.Set.of("oa:grenade_frag"), wrong.keySet());
            assertEquals(70, Grenade.of("oa:grenade_frag").fuse());
            assertEquals(Grenade.Kind.SMOKE, Grenade.of("minecraft:egg").kind());
        } finally {
            Grenade.change(Map.of());
        }
    }
}
