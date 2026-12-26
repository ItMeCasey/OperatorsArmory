package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class ExtraPosesTest {
    private static void assertAllFinite(ExtraPoses.Pose p) {
        assertTrue(Float.isFinite(p.rightArmX()), "rightArmX not finite");
        assertTrue(Float.isFinite(p.rightArmY()), "rightArmY not finite");
        assertTrue(Float.isFinite(p.rightArmZ()), "rightArmZ not finite");
        assertTrue(Float.isFinite(p.leftArmX()), "leftArmX not finite");
        assertTrue(Float.isFinite(p.leftArmY()), "leftArmY not finite");
        assertTrue(Float.isFinite(p.leftArmZ()), "leftArmZ not finite");
        assertTrue(Float.isFinite(p.rightLegX()), "rightLegX not finite");
        assertTrue(Float.isFinite(p.leftLegX()), "leftLegX not finite");
        assertTrue(Float.isFinite(p.rightElbowX()), "rightElbowX not finite");
        assertTrue(Float.isFinite(p.leftElbowX()), "leftElbowX not finite");
        assertTrue(Float.isFinite(p.rightKneeX()), "rightKneeX not finite");
        assertTrue(Float.isFinite(p.leftKneeX()), "leftKneeX not finite");
    }

    @Test
    void climbAlternatesArmsAndLegsWithContralateralDrive() {
        float halfPi = (float) (Math.PI * 0.5);
        ExtraPoses.Pose a = ExtraPoses.climb(halfPi, 1.0F);
        ExtraPoses.Pose b = ExtraPoses.climb(halfPi + (float) Math.PI, 1.0F);

        assertAllFinite(a);
        assertAllFinite(b);

        // Opposite half-cycles swap left and right arms/legs/knees
        assertEquals(a.rightArmX(), b.leftArmX(), 1e-5F);
        assertEquals(a.leftArmX(), b.rightArmX(), 1e-5F);
        assertEquals(a.rightLegX(), b.leftLegX(), 1e-5F);
        assertEquals(a.leftLegX(), b.rightLegX(), 1e-5F);
        assertEquals(a.rightKneeX(), b.leftKneeX(), 1e-5F);

        // At peak phase, right arm reaches higher (more negative) than left arm,
        // and contralateral left leg drives higher than right leg
        assertTrue(a.rightArmX() < a.leftArmX());
        assertTrue(a.leftLegX() < a.rightLegX());
        assertTrue(a.leftKneeX() > a.rightKneeX());
    }

    @Test
    void climbIsNeutralAtZeroSpeedAndScalesSmoothly() {
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.climb(1.23F, 0.0F));
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.climb(1.23F, -0.5F));

        ExtraPoses.Pose half = ExtraPoses.climb(1.0F, 0.5F);
        ExtraPoses.Pose full = ExtraPoses.climb(1.0F, 1.0F);
        assertAllFinite(half);
        assertAllFinite(full);
        assertTrue(Math.abs(half.rightArmX()) < Math.abs(full.rightArmX()));
        assertTrue(Math.abs(half.rightLegX()) < Math.abs(full.rightLegX()));
    }

    @Test
    void holdLightIsCleanAndSymmetricForLeftAndRight() {
        ExtraPoses.Pose right = ExtraPoses.holdLight(true);
        ExtraPoses.Pose left = ExtraPoses.holdLight(false);

        assertAllFinite(right);
        assertAllFinite(left);

        assertTrue(right.rightArmX() < -0.2F);
        assertTrue(right.rightElbowX() < -0.2F);
        assertEquals(0.0F, right.leftArmX(), 0.0F);
        assertEquals(0.0F, right.leftElbowX(), 0.0F);

        assertEquals(right.rightArmX(), left.leftArmX(), 1e-6F);
        assertEquals(right.rightArmY(), -left.leftArmY(), 1e-6F);
        assertEquals(right.rightArmZ(), -left.leftArmZ(), 1e-6F);
        assertEquals(right.rightElbowX(), left.leftElbowX(), 1e-6F);
        assertEquals(0.0F, left.rightArmX(), 0.0F);
        assertEquals(0.0F, left.rightElbowX(), 0.0F);
    }

    @Test
    void consumeIsNeutralAtZeroTicksAndDistinguishesDrinkFromEat() {
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.consume(0.0F, false));
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.consume(0.0F, true));
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.consume(-2.0F, false));

        ExtraPoses.Pose eat = ExtraPoses.consume(8.0F, false);
        ExtraPoses.Pose drink = ExtraPoses.consume(8.0F, true);
        assertAllFinite(eat);
        assertAllFinite(drink);

        assertNotEquals(eat.rightArmX(), drink.rightArmX());
        assertNotEquals(eat.rightElbowX(), drink.rightElbowX());
        // Drinking holds higher and steadier toward mouth/eyes than eating
        assertTrue(drink.rightArmX() < eat.rightArmX());

        // Mirror moves consume cleanly to the left arm
        ExtraPoses.Pose leftEat = eat.mirror();
        assertAllFinite(leftEat);
        assertEquals(eat.rightArmX(), leftEat.leftArmX(), 1e-6F);
        assertEquals(0.0F, leftEat.rightArmX(), 0.0F);
    }

    @Test
    void handlesNonFiniteInputsSafely() {
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.climb(1.0F, Float.NaN));
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.climb(1.0F, Float.POSITIVE_INFINITY));
        assertAllFinite(ExtraPoses.climb(Float.NaN, 1.0F));
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.consume(Float.NaN, false));
        assertEquals(ExtraPoses.Pose.ZERO, ExtraPoses.consume(Float.NEGATIVE_INFINITY, true));
    }
}
