package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class StaminaTest {
    private static int sprint(double kilograms) {
        Stamina stamina = new Stamina();
        int ticks = 0;
        while (!stamina.winded()) {
            stamina.tick(true, 0, kilograms);
            ticks++;
        }
        return ticks;
    }

    @Test
    void weightTiresTheLegs() {
        assertTrue(sprint(0) > 400 && sprint(8) < sprint(4) && sprint(4) < sprint(0));
    }

    @Test
    void windedLegsNeedARest() {
        Stamina stamina = new Stamina();
        for (int i = 0; i < 1000; i++) {
            stamina.tick(!stamina.winded(), 0, 0);
            if (stamina.winded()) {
                break;
            }
        }
        for (int i = 0; i < 25; i++) {
            stamina.tick(false, 0, 0);
        }
        assertTrue(stamina.winded() && stamina.legs() > 0);
        for (int i = 0; i < 200; i++) {
            stamina.tick(false, 0, 0);
        }
        assertFalse(stamina.winded());
        assertEquals(1, stamina.legs());
    }

    @Test
    void aimingTiresTheArmsUnlessSomethingHoldsTheGun() {
        Stamina held = new Stamina();
        Stamina rested = new Stamina();
        for (int i = 0; i < 300; i++) {
            held.tick(false, 1, 4);
            rested.tick(false, 0, 4);
        }
        assertTrue(held.arms() < .2F && Stamina.shake(held.arms()) > 0);
        assertEquals(1, rested.arms());
        assertEquals(0, Stamina.shake(1));
    }

    @Test
    void tiredArmsHitWeakly() {
        Stamina stamina = new Stamina();
        assertEquals(1, stamina.strike(.3F));
        stamina.strike(.3F);
        stamina.strike(.4F);
        assertEquals(.5F, stamina.strike(.3F), 1e-4F);
    }
}
