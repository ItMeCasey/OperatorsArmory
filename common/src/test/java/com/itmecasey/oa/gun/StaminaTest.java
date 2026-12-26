package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

class StaminaTest {
    @org.junit.jupiter.api.Test
    void shakeAndSwayPullAMobsAimAstray() {
        org.junit.jupiter.api.Assertions.assertEquals(0, Effort.NONE.astray());
        org.junit.jupiter.api.Assertions.assertEquals(.5F, new Effort(1, 1, 1, 2, 0).astray());
        org.junit.jupiter.api.Assertions.assertEquals(1, new Effort(1, 1, 1, 3, .5F).astray());
    }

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
    void medicineChangesHowSomebodyTires() {
        Effort pen = new Effort(1, .5F, 2, .4F, 0);
        Stamina plain = new Stamina();
        Stamina helped = new Stamina();
        for (int i = 0; i < 100; i++) {
            plain.tick(false, 1, 0);
            helped.tick(false, 1, 0, pen);
        }
        assertEquals((1 - plain.arms()) / 2, 1 - helped.arms(), 1e-4F);
        assertEquals(.6F, pen.and(new Effort(1, 1, 1, 1.5F, 0)).sway(), 1e-5F);
        assertEquals(.2F, Effort.shake(.5F, .4F, 0), 1e-5F);
        assertEquals(.3F, Effort.shake(0, 1, .3F), 1e-5F);
        assertThrows(IllegalArgumentException.class, () -> new Effort(Float.NaN, 1, 1, 1, 0));
    }

    @Test
    void wrongWeightsAreToldAndLeftOut() {
        var wrong = Weights.change(java.util.Map.of("a:b", JsonParser.parseString("{\"weight\": 0.3}").getAsJsonObject(), "a:c", JsonParser.parseString("{\"weight\": -2}").getAsJsonObject(),
                "a:d", JsonParser.parseString("{}").getAsJsonObject()));
        assertEquals(java.util.Set.of("a:c", "a:d"), wrong.keySet());
        assertEquals(.3F, Weights.of("a:b"));
        assertEquals(0, Weights.of("a:c"));
        Weights.change(java.util.Map.of());
    }

    @Test
    void tiredArmsHitWeakly() {
        Stamina stamina = new Stamina();
        assertEquals(1, stamina.strike(.3F));
        stamina.strike(.3F);
        stamina.strike(.4F);
        assertEquals(.5F, stamina.strike(.3F), 1e-4F);
    }

    @Test
    void encumbranceThresholdsSlowAndTireHeavyCarriers() {
        assertEquals(0, Handling.burden(25, false, 20, 35, 55));
        assertTrue(Handling.burden(21, true, 20, 35, 55) > 0.08);
        assertTrue(Handling.burden(35, true, 20, 35, 55) >= 0.31);
        assertTrue(Handling.burden(55, true, 20, 35, 55) >= 0.69);
        assertEquals(0.70, Handling.burden(90, true, 20, 35, 55), 1e-6);

        // Zero-weight GunPart items fall back to item_weight; positive-weight GunParts keep their own stat.
        Weights.change(java.util.Map.of(
                "oa:field_jacket", JsonParser.parseString("{\"weight\": 1.1}").getAsJsonObject(),
                "oa:iw4_lower", JsonParser.parseString("{\"weight\": 9.9}").getAsJsonObject()));
        assertEquals(1.1F, Weights.of("oa:field_jacket"), 1e-5F);
        assertEquals(0F, Weights.of("oa:iw4_lower"), 1e-5F);
        Weights.change(java.util.Map.of());
    }
}
