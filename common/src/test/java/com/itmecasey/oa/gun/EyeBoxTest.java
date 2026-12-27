package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class EyeBoxTest {
    @Test
    void settlesToCenterWhenStill() {
        EyeBox box = new EyeBox();
        box.step(0.05, 0, 0, 0, 0, 0.8, 1.0, 4.0F);
        for (int i = 0; i < 120; i++) {
            box.step(0.02, 0, 0, 0, 0, 0.0, 1.0, 4.0F);
        }
        assertEquals(0.0, box.x(), 0.01);
        assertEquals(0.0, box.y(), 0.01);
        assertEquals(0.0, box.pinch(), 0.01);
    }

    @Test
    void rapidTurnDriftsOppositeAndPinches() {
        EyeBox box = new EyeBox();
        box.step(0.02, 0, 0, 0, 0, 0, 1.0, 6.0F);
        for (int i = 1; i <= 6; i++) {
            box.step(0.02, i * 3.0, 0, 0, 0, 0, 1.0, 6.0F);
        }
        assertTrue(box.x() < -0.02, "turning right should lag the eye-box shadow left");
        assertTrue(box.pinch() > 0.03, "rapid turning should pinch eye relief");
    }

    @Test
    void higherMagnificationIsTighterThanLowPower() {
        EyeBox low = new EyeBox();
        EyeBox high = new EyeBox();
        for (int i = 0; i < 8; i++) {
            low.step(0.02, i * 2.0, 0, 0.25, 0, 0.3, 1.0, 2.0F);
            high.step(0.02, i * 2.0, 0, 0.25, 0, 0.3, 1.0, 12.0F);
        }
        assertTrue(Math.abs(high.x()) > Math.abs(low.x()), "12x should drift more than 2x");
        assertTrue(high.pinch() > low.pinch(), "12x should pinch more than 2x");
    }

    @Test
    void clampsWithinApertureBounds() {
        EyeBox box = new EyeBox();
        box.step(0.02, 0, 0, 0, 0, 0, 1.0, 25.0F);
        for (int i = 1; i <= 20; i++) {
            box.step(0.02, i * 40.0, i * 25.0, 1.5, 1.5, 2.0, 4.0, 25.0F);
        }
        assertTrue(Math.abs(box.x()) <= EyeBox.MAX_OFFSET + 1e-9);
        assertTrue(Math.abs(box.y()) <= EyeBox.MAX_OFFSET + 1e-9);
        assertTrue(box.pinch() >= 0.0 && box.pinch() <= EyeBox.MAX_PINCH + 1e-9);
    }
}
