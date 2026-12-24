package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class RefitTest {
    private static PartTree refit(PartTree now, PartTree wanted) {
        Refit refit = Refit.between(now, wanted);
        for (var path : refit.off()) {
            GunBuild.Change change = GunBuild.unmount(now, path);
            assertNotNull(change, () -> "off " + path);
            now = change.gun();
        }
        for (Refit.Step step : refit.on()) {
            GunBuild.Change change = GunBuild.mount(now, step.path(), step.part());
            assertNotNull(change, () -> "on " + step);
            now = change.gun();
        }
        return now;
    }

    @Test
    void everyBuildTurnsIntoEveryOtherOfTheSameGun() {
        int pairs = 0;
        for (PartTree from : GunParts.builds().values()) {
            assertEquals(from, refit(new PartTree(from.part()), from));
            for (PartTree to : GunParts.builds().values()) {
                if (from.part().equals(to.part())) {
                    assertEquals(to, refit(from, to));
                    pairs++;
                }
            }
        }
        assertTrue(pairs > GunParts.builds().size());
    }

    @Test
    void whatStaysIsNotTouched() {
        PartTree gun = GunParts.builds().get("iw4");
        Refit same = Refit.between(gun, gun);
        assertTrue(same.off().isEmpty() && same.on().isEmpty() && same.spare().isEmpty());
        Refit without = Refit.between(gun, GunBuild.unmount(gun, java.util.List.of("mag")).gun());
        assertEquals(1, without.off().size());
        assertTrue(without.on().isEmpty());
        assertEquals(1, without.spare().size());
    }
}
