package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class IdleAnimTest {
    private static void assertAllFinite(IdleAnim.Offsets o) {
        assertTrue(Float.isFinite(o.chestPitch()), "chestPitch not finite: " + o.chestPitch());
        assertTrue(Float.isFinite(o.armDrop()), "armDrop not finite: " + o.armDrop());
        assertTrue(Float.isFinite(o.headYaw()), "headYaw not finite: " + o.headYaw());
        assertTrue(Float.isFinite(o.fpBobX()), "fpBobX not finite: " + o.fpBobX());
        assertTrue(Float.isFinite(o.fpBobY()), "fpBobY not finite: " + o.fpBobY());
        assertTrue(Float.isFinite(o.fpRoll()), "fpRoll not finite: " + o.fpRoll());
    }

    @Test
    void standingIdleProducesSubtleSmoothMotion() {
        double maxChest = 0;
        double maxArm = 0;
        double maxHead = 0;
        double maxFpX = 0;
        double maxFpY = 0;
        double maxFpRoll = 0;

        IdleAnim.Offsets prev = IdleAnim.sample(0.0, 0.0F, Stance.STAND.id());
        assertAllFinite(prev);

        for (int i = 1; i <= 200; i++) {
            double t = i * 0.05;
            IdleAnim.Offsets cur = IdleAnim.sample(t, 0.0F, Stance.STAND.id());
            assertAllFinite(cur);
            maxChest = Math.max(maxChest, Math.abs(cur.chestPitch()));
            maxArm = Math.max(maxArm, Math.abs(cur.armDrop()));
            maxHead = Math.max(maxHead, Math.abs(cur.headYaw()));
            maxFpX = Math.max(maxFpX, Math.abs(cur.fpBobX()));
            maxFpY = Math.max(maxFpY, Math.abs(cur.fpBobY()));
            maxFpRoll = Math.max(maxFpRoll, Math.abs(cur.fpRoll()));

            // Ensure no sudden pops across 50ms steps
            assertTrue(Math.abs(cur.chestPitch() - prev.chestPitch()) < 0.01F);
            assertTrue(Math.abs(cur.armDrop() - prev.armDrop()) < 0.05F);
            assertTrue(Math.abs(cur.fpBobY() - prev.fpBobY()) < 0.005F);
            prev = cur;
        }

        // Non-zero, visibly alive yet subtle
        assertTrue(maxChest > 0.01 && maxChest <= 0.03);
        assertTrue(maxArm > 0.05 && maxArm <= 0.2);
        assertTrue(maxHead > 0.01 && maxHead <= 0.08);
        assertTrue(maxFpX > 0.001 && maxFpX <= 0.01);
        assertTrue(maxFpY > 0.002 && maxFpY <= 0.015);
        assertTrue(maxFpRoll > 0.1 && maxFpRoll <= 0.6);
    }

    @Test
    void movingFadesOutToExactZero() {
        IdleAnim.Offsets fullMove = IdleAnim.sample(1.23, 1.0F, Stance.STAND.id());
        assertEquals(IdleAnim.Offsets.ZERO, fullMove);

        IdleAnim.Offsets overMove = IdleAnim.sample(1.23, 2.5F, Stance.STAND.id());
        assertEquals(IdleAnim.Offsets.ZERO, overMove);

        IdleAnim.Offsets idle = IdleAnim.sample(0.85, 0.0F, Stance.STAND.id());
        IdleAnim.Offsets slow = IdleAnim.sample(0.85, 0.5F, Stance.STAND.id());
        assertTrue(Math.abs(slow.chestPitch()) < Math.abs(idle.chestPitch()));
        assertTrue(Math.abs(slow.fpBobY()) < Math.abs(idle.fpBobY()));
    }

    @Test
    void aimingSuppressesFirstPersonMicroSway() {
        IdleAnim.Offsets hip = IdleAnim.sample(0.85, 0.0F, Stance.STAND.id(), 0.0F);
        IdleAnim.Offsets half = IdleAnim.sample(0.85, 0.0F, Stance.STAND.id(), 0.5F);
        IdleAnim.Offsets ads = IdleAnim.sample(0.85, 0.0F, Stance.STAND.id(), 1.0F);

        assertAllFinite(ads);
        assertEquals(0.0F, ads.fpBobX(), 0.0F);
        assertEquals(0.0F, ads.fpBobY(), 0.0F);
        assertEquals(0.0F, ads.fpRoll(), 0.0F);
        assertTrue(Math.abs(half.fpBobY()) < Math.abs(hip.fpBobY()));
        // Third-person breathing remains intact while aiming
        assertEquals(hip.chestPitch(), ads.chestPitch(), 1e-6F);
    }

    @Test
    void crouchAndProneSoftenIdleProgressively() {
        double t = 0.85;
        IdleAnim.Offsets stand = IdleAnim.sample(t, 0.0F, Stance.STAND.id());
        IdleAnim.Offsets crouch = IdleAnim.sample(t, 0.0F, Stance.CROUCH.id());
        IdleAnim.Offsets prone = IdleAnim.sample(t, 0.0F, Stance.PRONE.id());

        assertTrue(Math.abs(prone.chestPitch()) < Math.abs(crouch.chestPitch()));
        assertTrue(Math.abs(crouch.chestPitch()) < Math.abs(stand.chestPitch()));
        assertTrue(Math.abs(prone.armDrop()) < Math.abs(crouch.armDrop()));
        assertTrue(Math.abs(crouch.armDrop()) < Math.abs(stand.armDrop()));
        assertTrue(Math.abs(prone.fpBobY()) < Math.abs(crouch.fpBobY()));
        assertTrue(Math.abs(crouch.fpBobY()) < Math.abs(stand.fpBobY()));
        assertTrue(Math.abs(prone.fpRoll()) < Math.abs(crouch.fpRoll()));
        assertTrue(Math.abs(crouch.fpRoll()) < Math.abs(stand.fpRoll()));
    }

    @Test
    void handlesNonFiniteAndExtremeInputsSafely() {
        assertAllFinite(IdleAnim.sample(Double.NaN, 0.0F, 0));
        assertAllFinite(IdleAnim.sample(Double.POSITIVE_INFINITY, 0.0F, 0));
        assertAllFinite(IdleAnim.sample(Double.NEGATIVE_INFINITY, 0.0F, 0));
        assertAllFinite(IdleAnim.sample(1.0, Float.NaN, 0));
        assertAllFinite(IdleAnim.sample(1.0, 0.0F, 0, Float.NaN));
        assertAllFinite(IdleAnim.sample(1_000_000.0, 0.0F, -3));
        assertAllFinite(IdleAnim.sample(-500.0, 0.0F, 99));
        assertEquals(IdleAnim.Offsets.ZERO, IdleAnim.sample(1.0, Float.NaN, 0));
        assertEquals(0.0F, IdleAnim.sample(0.85, 0.0F, 0, Float.NaN).fpBobY(), 0.0F);
    }
}
