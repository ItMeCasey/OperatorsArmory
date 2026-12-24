package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import java.util.Map;
import org.junit.jupiter.api.Test;

class MeleeTest {
    @Test
    void theModsOwnAreThere() {
        assertEquals(9, Melee.all().size());
        for (Melee melee : Melee.all().values()) {
            assertTrue(melee.heavy().damage() > melee.damage(), melee.id());
            assertTrue(melee.heavy().windup() >= 5, melee.id());
        }
    }

    @Test
    void eachKnifeIsBestAtSomething() {
        Melee combat = Melee.of("oa:knife_combat");
        Melee karambit = Melee.of("oa:knife_karambit");
        Melee push = Melee.of("oa:knife_push");
        assertTrue(karambit.speed() > push.speed() && push.speed() > combat.speed());
        assertTrue(combat.reach() > karambit.reach() && combat.damage() > push.damage());
        assertTrue(push.heavy().pierce() > .5F && combat.heavy().pierce() < .5F);
        assertTrue(karambit.heavy().damage(true) > combat.heavy().damage(true));
        assertEquals(karambit.heavy().damage(), karambit.heavy().damage(false));
    }

    @Test
    void behindIsWhereTheyDoNotLook() {
        assertTrue(Melee.behind(0, 1, 0, -2));
        assertTrue(Melee.behind(0, 1, .8, -1.5));
        assertFalse(Melee.behind(0, 1, 0, 2));
        assertFalse(Melee.behind(0, 1, 2, 0));
        assertFalse(Melee.behind(0, 1, 0, 0));
    }

    @Test
    void aHeavyGunHitsHarderButNeverLikeAWeapon() {
        assertTrue(Melee.butt(1) < Melee.butt(7));
        assertTrue(Melee.butt(100) < Melee.of("oa:sledgehammer").damage());
    }

    @Test
    void aPackCanChangeOne() {
        assertTrue(Melee.change(Map.of("oa:baton", JsonParser.parseString("{\"damage\": 5, \"heavy\": {\"damage\": 8, \"doors\": \"pry\"}}").getAsJsonObject())).isEmpty());
        assertEquals(8, Melee.of("oa:baton").heavy().damage());
        assertEquals(Melee.Doors.PRY, Melee.of("oa:baton").heavy().doors());
        assertEquals(1, Melee.change(Map.of("oa:baton", JsonParser.parseString("{\"damage\": 5, \"heavy\": {\"pierce\": 2}}").getAsJsonObject())).size());
        assertTrue(Melee.change(Map.of()).isEmpty());
        assertEquals(4, Melee.of("oa:baton").damage());
    }
}
