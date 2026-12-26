package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class AimPunchTest {
    private static void assertInBounds(AimPunch punch) {
        assertTrue(Float.isFinite(punch.pitch()) && Math.abs(punch.pitch()) <= AimPunch.MAX_PITCH,
                "pitch out of bounds: " + punch.pitch());
        assertTrue(Float.isFinite(punch.yaw()) && Math.abs(punch.yaw()) <= AimPunch.MAX_YAW,
                "yaw out of bounds: " + punch.yaw());
        assertTrue(Float.isFinite(punch.roll()) && Math.abs(punch.roll()) <= AimPunch.MAX_ROLL,
                "roll out of bounds: " + punch.roll());
    }

    @Test
    void impulseCreatesImmediateNonZeroKick() {
        AimPunch punch = new AimPunch();
        assertFalse(punch.isActive());
        assertEquals(AimPunch.Offsets.ZERO, punch.offsets());

        punch.impulse(4.0F, false, 42L);
        assertTrue(punch.isActive());
        assertTrue(punch.pitch() > 0.0F, "expected upward pitch kick");
        assertTrue(Math.abs(punch.yaw()) > 0.0F, "expected sideways yaw kick");
        assertTrue(Math.abs(punch.roll()) > 0.0F, "expected roll tilt");
        assertInBounds(punch);
    }

    @Test
    void heavyAndLargerHitsPunchHarderThanLightGrazes() {
        long seed = 1337L;
        AimPunch graze = new AimPunch();
        graze.impulse(1.0F, false, seed);

        AimPunch normal = new AimPunch();
        normal.impulse(6.0F, false, seed);

        AimPunch heavy = new AimPunch();
        heavy.impulse(6.0F, true, seed);

        assertTrue(normal.pitch() > graze.pitch());
        assertTrue(heavy.pitch() > normal.pitch());
        assertTrue(Math.abs(normal.yaw()) > Math.abs(graze.yaw()));
        assertTrue(Math.abs(heavy.yaw()) > Math.abs(normal.yaw()));
        assertTrue(Math.abs(heavy.roll()) > Math.abs(normal.roll()));
    }

    @Test
    void clampsStrictlyEvenUnderExtremeOrRepeatedHits() {
        AimPunch punch = new AimPunch();
        for (int i = 0; i < 20; i++) {
            punch.impulse(500.0F, true, i * 97L + 1L);
            assertInBounds(punch);
            punch.tick(1.0F / 60.0F);
            assertInBounds(punch);
        }
    }

    @Test
    void seedProducesDeterministicSignVariation() {
        AimPunch a1 = new AimPunch();
        AimPunch a2 = new AimPunch();
        a1.impulse(5.0F, false, 999L);
        a2.impulse(5.0F, false, 999L);
        assertEquals(a1.offsets(), a2.offsets());

        boolean seenPosYaw = false;
        boolean seenNegYaw = false;
        boolean seenPosRoll = false;
        boolean seenNegRoll = false;
        for (long seed = 0L; seed < 32L; seed++) {
            AimPunch p = new AimPunch();
            p.impulse(5.0F, false, seed);
            if (p.yaw() > 0.0F) {
                seenPosYaw = true;
            } else if (p.yaw() < 0.0F) {
                seenNegYaw = true;
            }
            if (p.roll() > 0.0F) {
                seenPosRoll = true;
            } else if (p.roll() < 0.0F) {
                seenNegRoll = true;
            }
        }
        assertTrue(seenPosYaw && seenNegYaw, "yaw should snap both left and right across seeds");
        assertTrue(seenPosRoll && seenNegRoll, "roll should tilt both left and right across seeds");
    }

    @Test
    void recoversSmoothlyBackToZeroWithinTargetWindow() {
        AimPunch punch = new AimPunch();
        punch.impulse(8.0F, true, 777L);

        // Simulate 0.45s at 60 FPS (27 frames)
        float dt = 1.0F / 60.0F;
        for (int i = 0; i < 27; i++) {
            punch.tick(dt);
            assertInBounds(punch);
        }
        assertTrue(Math.abs(punch.pitch()) < 0.15F, "pitch should be nearly settled at 0.45s: " + punch.pitch());
        assertTrue(Math.abs(punch.yaw()) < 0.15F, "yaw should be nearly settled at 0.45s: " + punch.yaw());
        assertTrue(Math.abs(punch.roll()) < 0.15F, "roll should be nearly settled at 0.45s: " + punch.roll());

        // Settle completely shortly after
        for (int i = 0; i < 30; i++) {
            punch.tick(dt);
        }
        assertFalse(punch.isActive());
        assertEquals(AimPunch.Offsets.ZERO, punch.offsets());
    }

    @Test
    void ignoresInvalidInputsAndResetsCleanly() {
        AimPunch punch = new AimPunch();
        punch.impulse(0.0F, false, 1L);
        punch.impulse(-5.0F, true, 2L);
        punch.impulse(Float.NaN, true, 3L);
        punch.impulse(Float.POSITIVE_INFINITY, true, 4L);
        assertFalse(punch.isActive());

        punch.impulse(6.0F, false, 5L);
        punch.tick(Float.NaN);
        punch.tick(-1.0F);
        punch.tick(0.0F);
        assertInBounds(punch);
        assertTrue(punch.isActive());

        punch.reset();
        assertFalse(punch.isActive());
        assertEquals(AimPunch.Offsets.ZERO, punch.offsets());
    }
}
