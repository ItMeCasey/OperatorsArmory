package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class LimbJointsTest {
    private static void assertFinite(LimbJoints.Angles a) {
        assertTrue(Float.isFinite(a.rightElbowX()));
        assertTrue(Float.isFinite(a.rightElbowY()));
        assertTrue(Float.isFinite(a.rightElbowZ()));
        assertTrue(Float.isFinite(a.leftElbowX()));
        assertTrue(Float.isFinite(a.leftElbowY()));
        assertTrue(Float.isFinite(a.leftElbowZ()));
        assertTrue(Float.isFinite(a.rightKneeX()));
        assertTrue(Float.isFinite(a.leftKneeX()));
    }

    @Test
    void standingRestHasSubtleNaturalBend() {
        LimbJoints.Angles a = LimbJoints.sample(Stance.STAND.id(), 0.0F, 0.0F, "NONE", false);
        assertFinite(a);
        assertTrue(a.rightElbowX() < 0.0F && a.rightElbowX() > -0.3F);
        assertTrue(a.leftElbowX() < 0.0F && a.leftElbowX() > -0.3F);
        assertTrue(a.rightKneeX() > 0.0F && a.rightKneeX() < 0.15F);
        assertEquals(a.rightKneeX(), a.leftKneeX(), 1e-6F);
    }

    @Test
    void crouchBendsKneesAndElbowsMoreThanStand() {
        LimbJoints.Angles stand = LimbJoints.sample(Stance.STAND.id(), 0.0F, 0.0F, "NONE", false);
        LimbJoints.Angles crouch = LimbJoints.sample(Stance.CROUCH.id(), 0.0F, 0.0F, "NONE", false);
        LimbJoints.Angles sneak = LimbJoints.sample(Stance.STAND.id(), 0.0F, 0.0F, "NONE", true);
        assertFinite(crouch);
        assertTrue(crouch.rightKneeX() > stand.rightKneeX() + 0.4F);
        assertTrue(crouch.leftKneeX() > stand.leftKneeX() + 0.4F);
        assertTrue(crouch.rightElbowX() < stand.rightElbowX());
        assertEquals(crouch.rightKneeX(), sneak.rightKneeX(), 1e-6F);
    }

    @Test
    void proneBendsElbowsAndSoftensKnees() {
        LimbJoints.Angles prone = LimbJoints.sample(Stance.PRONE.id(), 0.0F, 0.0F, "NONE", false);
        assertFinite(prone);
        assertTrue(prone.rightElbowX() < -0.5F);
        assertTrue(prone.leftElbowX() < -0.5F);
        assertTrue(prone.rightKneeX() > 0.1F && prone.rightKneeX() < 0.4F);
    }

    @Test
    void walkingAlternatesKneeFlexion() {
        LimbJoints.Angles phaseA = LimbJoints.sample(Stance.STAND.id(), (float) (Math.PI / 2.0), 1.0F, "NONE", false);
        LimbJoints.Angles phaseB = LimbJoints.sample(Stance.STAND.id(), (float) (3.0 * Math.PI / 2.0), 1.0F, "NONE", false);
        assertFinite(phaseA);
        assertFinite(phaseB);
        assertTrue(phaseA.rightKneeX() > phaseA.leftKneeX() + 0.3F);
        assertTrue(phaseB.leftKneeX() > phaseB.rightKneeX() + 0.3F);
        assertTrue(phaseA.rightKneeX() >= 0.0F && phaseA.leftKneeX() >= 0.0F);
    }

    @Test
    void weaponHoldPosesBendSupportAndTriggerElbows() {
        for (String pose : new String[]{"PISTOL", "RIFLE", "BULLPUP", "SHOTGUN", "LMG", "MELEE", "GRENADE"}) {
            LimbJoints.Angles a = LimbJoints.sample(Stance.STAND.id(), 0.0F, 0.0F, pose, false);
            assertFinite(a);
            assertTrue(a.rightElbowX() < 0.0F, pose + " right elbow");
            assertTrue(a.leftElbowX() < 0.0F, pose + " left elbow");
        }
        LimbJoints.Angles rifle = LimbJoints.sample(Stance.STAND.id(), 0.0F, 0.0F, "RIFLE", false);
        assertTrue(rifle.leftElbowX() < rifle.rightElbowX(), "Support elbow bends more than trigger elbow on rifle");
    }

    @Test
    void nonFiniteInputsStaySafe() {
        assertFinite(LimbJoints.sample(-1, Float.NaN, Float.POSITIVE_INFINITY, null, false));
        assertFinite(LimbJoints.sample(99, Float.NEGATIVE_INFINITY, Float.NaN, "UNKNOWN", true));
    }
}
