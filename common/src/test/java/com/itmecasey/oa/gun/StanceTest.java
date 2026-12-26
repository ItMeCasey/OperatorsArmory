package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class StanceTest {
    @Test
    void stanceDimensionsAndMultipliersMatchSpec() {
        assertEquals(1.8F, Stance.STAND.height(), 1e-5F);
        assertEquals(1.62F, Stance.STAND.eyeHeight(), 1e-5F);
        assertEquals(1.0F, Stance.STAND.speedMultiplier(), 1e-5F);
        assertEquals(1.0F, Stance.STAND.recoilMultiplier(), 1e-5F);
        assertEquals(1.0F, Stance.STAND.swayMultiplier(), 1e-5F);
        assertEquals(1.0F, Stance.STAND.noiseMultiplier(), 1e-5F);

        assertEquals(1.35F, Stance.CROUCH.height(), 1e-5F);
        assertEquals(1.18F, Stance.CROUCH.eyeHeight(), 1e-5F);
        assertEquals(0.62F, Stance.CROUCH.speedMultiplier(), 1e-5F);
        assertEquals(0.78F, Stance.CROUCH.recoilMultiplier(), 1e-5F);
        assertEquals(0.75F, Stance.CROUCH.swayMultiplier(), 1e-5F);
        assertEquals(0.55F, Stance.CROUCH.noiseMultiplier(), 1e-5F);

        assertEquals(0.60F, Stance.PRONE.height(), 1e-5F);
        assertEquals(0.45F, Stance.PRONE.eyeHeight(), 1e-5F);
        assertEquals(0.30F, Stance.PRONE.speedMultiplier(), 1e-5F);
        assertEquals(0.52F, Stance.PRONE.recoilMultiplier(), 1e-5F);
        assertEquals(0.45F, Stance.PRONE.swayMultiplier(), 1e-5F);
        assertEquals(0.30F, Stance.PRONE.noiseMultiplier(), 1e-5F);
    }

    @Test
    void idRoundTripAndSafeFallback() {
        for (Stance stance : Stance.values()) {
            assertEquals(stance, Stance.fromId(stance.id()));
        }
        assertEquals(Stance.STAND, Stance.fromId(-1));
        assertEquals(Stance.STAND, Stance.fromId(99));
    }

    @Test
    void toggleSwitchesOrStandsUp() {
        assertEquals(Stance.CROUCH, Stance.STAND.toggle(Stance.CROUCH));
        assertEquals(Stance.STAND, Stance.CROUCH.toggle(Stance.CROUCH));
        assertEquals(Stance.PRONE, Stance.CROUCH.toggle(Stance.PRONE));
        assertEquals(Stance.PRONE, Stance.STAND.toggle(Stance.PRONE));
        assertEquals(Stance.STAND, Stance.PRONE.toggle(Stance.PRONE));
        assertEquals(Stance.CROUCH, Stance.PRONE.toggle(Stance.CROUCH));
    }

    @Test
    void walkSpeedClampAndStep() {
        assertEquals(Stance.MIN_WALK_SPEED, Stance.clampWalkSpeed(0.0F), 1e-5F);
        assertEquals(Stance.MIN_WALK_SPEED, Stance.clampWalkSpeed(-5.0F), 1e-5F);
        assertEquals(Stance.MAX_WALK_SPEED, Stance.clampWalkSpeed(2.5F), 1e-5F);
        assertEquals(Stance.DEFAULT_WALK_SPEED, Stance.clampWalkSpeed(Float.NaN), 1e-5F);
        assertEquals(Stance.DEFAULT_WALK_SPEED, Stance.clampWalkSpeed(Float.POSITIVE_INFINITY), 1e-5F);

        float lowered = Stance.stepWalkSpeed(1.0F, -1.0);
        assertEquals(1.0F - Stance.WALK_SPEED_STEP, lowered, 1e-5F);
        float raised = Stance.stepWalkSpeed(lowered, 1.0);
        assertEquals(1.0F, raised, 1e-5F);
        assertEquals(1.0F, Stance.stepWalkSpeed(1.0F, 1.0), 1e-5F);
        assertEquals(Stance.MIN_WALK_SPEED, Stance.stepWalkSpeed(Stance.MIN_WALK_SPEED, -1.0), 1e-5F);
        assertEquals(0.6F, Stance.stepWalkSpeed(0.6F, 0.0), 1e-5F);
    }

    @Test
    void toggleSlowWalkRemembersLastSpeed() {
        assertEquals(Stance.MIN_WALK_SPEED, Stance.toggleSlowWalk(0.75F, 1.0F), 1e-5F);
        assertEquals(0.75F, Stance.toggleSlowWalk(Stance.MIN_WALK_SPEED, 0.75F), 1e-5F);
        assertEquals(Stance.DEFAULT_WALK_SPEED, Stance.toggleSlowWalk(Stance.MIN_WALK_SPEED, Stance.MIN_WALK_SPEED), 1e-5F);
    }

    @Test
    void combinedMultipliersScaleWithBothStanceAndWalkSpeed() {
        assertTrue(Stance.PRONE.combinedSpeed(0.25F) < Stance.CROUCH.combinedSpeed(0.5F));
        assertTrue(Stance.CROUCH.combinedSpeed(0.5F) < Stance.STAND.combinedSpeed(1.0F));
        assertEquals(0.62F * 0.5F, Stance.CROUCH.combinedSpeed(0.5F), 1e-5F);
        assertEquals(0.55F * 0.5F, Stance.CROUCH.combinedNoise(0.5F), 1e-5F);
        assertEquals(0.30F * 0.25F, Stance.PRONE.combinedNoise(0.25F), 1e-5F);
    }
}
