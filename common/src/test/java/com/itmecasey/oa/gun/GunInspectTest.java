package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class GunInspectTest {
    private static void assertAllFinite(GunInspect.Pose p) {
        assertTrue(Float.isFinite(p.tx()), "tx not finite: " + p.tx());
        assertTrue(Float.isFinite(p.ty()), "ty not finite: " + p.ty());
        assertTrue(Float.isFinite(p.tz()), "tz not finite: " + p.tz());
        assertTrue(Float.isFinite(p.rx()), "rx not finite: " + p.rx());
        assertTrue(Float.isFinite(p.ry()), "ry not finite: " + p.ry());
        assertTrue(Float.isFinite(p.rz()), "rz not finite: " + p.rz());
    }

    private static float distance(GunInspect.Pose a, GunInspect.Pose b) {
        float dtx = a.tx() - b.tx();
        float dty = a.ty() - b.ty();
        float dtz = a.tz() - b.tz();
        float drx = (a.rx() - b.rx()) * 0.01F;
        float dry = (a.ry() - b.ry()) * 0.01F;
        float drz = (a.rz() - b.rz()) * 0.01F;
        return (float) Math.sqrt(dtx * dtx + dty * dty + dtz * dtz + drx * drx + dry * dry + drz * drz);
    }

    @Test
    void endpointsAreStrictlyNeutral() {
        assertEquals(GunInspect.Pose.ZERO, GunInspect.inspect(0.0F));
        assertEquals(GunInspect.Pose.ZERO, GunInspect.inspect(1.0F));
        assertEquals(GunInspect.Pose.ZERO, GunInspect.inspect(-0.5F));
        assertEquals(GunInspect.Pose.ZERO, GunInspect.inspect(1.5F));
        assertEquals(GunInspect.Pose.ZERO, GunInspect.inspect(Float.NaN));

        for (GunState.Jam jam : GunState.Jam.values()) {
            assertEquals(GunInspect.Pose.ZERO, GunInspect.jamFlair(jam, 0.0F));
            assertEquals(GunInspect.Pose.ZERO, GunInspect.jamFlair(jam, 1.0F));
            assertEquals(GunInspect.Pose.ZERO, GunInspect.jamFlair(jam, -0.2F));
            assertEquals(GunInspect.Pose.ZERO, GunInspect.jamFlair(jam, 1.2F));
            assertEquals(GunInspect.Pose.ZERO, GunInspect.jamFlair(jam, Float.NaN));
        }
        assertEquals(GunInspect.Pose.ZERO, GunInspect.jamFlair(null, 0.5F));
        assertEquals(GunInspect.Pose.ZERO, GunInspect.jamFlair(GunState.Jam.NONE, 0.5F));
    }

    @Test
    void inspectCantLeftThenRollRightAndStaysBounded() {
        assertEquals(64, GunInspect.INSPECT_TICKS);

        float maxPosRz = 0.0F;
        float minNegRz = 0.0F;
        float maxTy = 0.0F;

        for (int i = 0; i <= 100; i++) {
            float p = i / 100.0F;
            GunInspect.Pose pose = GunInspect.inspect(p);
            assertAllFinite(pose);
            assertTrue(Math.abs(pose.tx()) <= 0.25F);
            assertTrue(Math.abs(pose.ty()) <= 0.25F);
            assertTrue(Math.abs(pose.tz()) <= 0.25F);
            assertTrue(Math.abs(pose.rx()) <= 60.0F);
            assertTrue(Math.abs(pose.ry()) <= 60.0F);
            assertTrue(Math.abs(pose.rz()) <= 60.0F);

            maxPosRz = Math.max(maxPosRz, pose.rz());
            minNegRz = Math.min(minNegRz, pose.rz());
            maxTy = Math.max(maxTy, pose.ty());
        }

        // Left receiver cant (positive roll) and right ejection port roll (negative roll)
        assertTrue(maxPosRz > 20.0F, "Expected noticeable left cant, got " + maxPosRz);
        assertTrue(minNegRz < -25.0F, "Expected noticeable right roll, got " + minNegRz);
        assertTrue(maxTy > 0.03F, "Expected slight raise during inspect, got " + maxTy);
    }

    @Test
    void jamFlairPosesAreDistinctAndBounded() {
        GunInspect.Pose misfire = GunInspect.jamFlair(GunState.Jam.MISFIRE, 0.52F);
        GunInspect.Pose stovepipe = GunInspect.jamFlair(GunState.Jam.STOVEPIPE, 0.44F);
        GunInspect.Pose doubleFeed = GunInspect.jamFlair(GunState.Jam.DOUBLE_FEED, 0.48F);

        assertAllFinite(misfire);
        assertAllFinite(stovepipe);
        assertAllFinite(doubleFeed);

        assertTrue(distance(misfire, GunInspect.Pose.ZERO) > 0.05F);
        assertTrue(distance(stovepipe, GunInspect.Pose.ZERO) > 0.10F);
        assertTrue(distance(doubleFeed, GunInspect.Pose.ZERO) > 0.10F);

        assertTrue(distance(misfire, stovepipe) > 0.10F);
        assertTrue(distance(misfire, doubleFeed) > 0.10F);
        assertTrue(distance(stovepipe, doubleFeed) > 0.10F);

        for (GunState.Jam jam : new GunState.Jam[]{GunState.Jam.MISFIRE, GunState.Jam.STOVEPIPE, GunState.Jam.DOUBLE_FEED}) {
            for (int i = 0; i <= 100; i++) {
                GunInspect.Pose pose = GunInspect.jamFlair(jam, i / 100.0F);
                assertAllFinite(pose);
                assertTrue(Math.abs(pose.tx()) <= 0.25F);
                assertTrue(Math.abs(pose.ty()) <= 0.25F);
                assertTrue(Math.abs(pose.tz()) <= 0.25F);
                assertTrue(Math.abs(pose.rx()) <= 60.0F);
                assertTrue(Math.abs(pose.ry()) <= 60.0F);
                assertTrue(Math.abs(pose.rz()) <= 60.0F);
            }
        }
    }
}
