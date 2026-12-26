package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class ZeroTest {
    @Test
    void aFartherZeroPointsHigher() {
        double speed = Flight.perTick(880);
        assertTrue(Zero.elevation(speed, .0011, 300) > Zero.elevation(speed, .0011, 100));
        assertTrue(Zero.elevation(speed, .0011, 300) < .02);
    }

    @Test
    void theStepsStayOnTheSight() {
        assertEquals(200, Zero.step(1, 100, 1));
        assertEquals(25, Zero.step(1, 25, -1));
        assertEquals(1000, Zero.step(4, 1000, 1));
    }
}
