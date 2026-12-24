package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.itmecasey.oa.gun.Handling.Stance;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class HandlingTest {
    private static final Stance HIP = new Stance(false, false, false, 0, false);
    private static final Stance AIMED = new Stance(true, false, false, 0, false);
    private final GunStats rifle = GunStats.of(GunParts.builds().get("iw4"));

    @Test
    void aimingAndCrouchingSteadyTheGunAndHeatAndWearDoNot() {
        double aimed = Handling.spread(rifle, AIMED, false, 0, 0, 1);
        assertTrue(aimed < .1);
        assertTrue(Handling.spread(rifle, HIP, false, 0, 0, 1) > aimed * 5);
        assertTrue(Handling.spread(rifle, HIP, true, 0, 0, 1) < Handling.spread(rifle, HIP, false, 0, 0, 1));
        assertTrue(Handling.spread(rifle, new Stance(false, true, false, 0, false), false, 0, 0, 1) < Handling.spread(rifle, HIP, false, 0, 0, 1));
        assertTrue(Handling.spread(rifle, AIMED, false, 1, 0, 1) > aimed);
        assertTrue(Handling.spread(rifle, AIMED, false, 0, 1, 1) > aimed);
        assertTrue(Handling.climb(rifle, AIMED) < Handling.climb(rifle, HIP));
    }

    @Test
    void aBulletHasToBeBetterThanWhatIsInItsWay() {
        double planks = Flight.Cover.WOOD.cost(1);
        assertEquals(0, Flight.through(2, planks));
        assertTrue(Flight.through(3, planks) > .5 && Flight.through(3, planks) < Flight.through(5, planks));
        assertEquals(1, Flight.through(1, Flight.Cover.WOOD.cost(0)));
        assertTrue(Flight.through(2, Flight.Cover.METAL.cost(3 / 16.0)) > 0);
        assertEquals(0, Flight.through(6, Flight.Cover.METAL.cost(1)));
    }

    @Test
    void aGunThatLiesOnSomethingIsSteadier() {
        Stance rested = new Stance(false, false, false, 0, false, true);
        assertTrue(Handling.spread(rifle, rested, false, 0, 0, 1) < Handling.spread(rifle, new Stance(false, true, false, 0, false), false, 0, 0, 1));
        assertTrue(Handling.climb(rifle, rested) < Handling.climb(rifle, HIP));
        assertEquals(Handling.climb(rifle, HIP), Handling.climb(rifle, new Stance(false, false, false, .5F, false, true)));
        assertTrue(Handling.climb(rifle, new Stance(false, false, false, 0, true, true)) < Handling.climb(rifle, rested));
    }

    @Test
    void onlyAWornOrHotGunJams() {
        assertEquals(0, Handling.jamChance(1, 0, 1));
        assertEquals(0, Handling.jamChance(.9F, .8F, 1));
        assertTrue(Handling.jamChance(.5F, 0, 1) > Handling.jamChance(.8F, 0, 1));
        assertTrue(Handling.jamChance(1, .95F, 1) > 0);
        assertTrue(Handling.jamChance(.5F, 0, 2) < Handling.jamChance(.5F, 0, 1));
        assertEquals(GunState.Jam.MISFIRE, Handling.jam(0));
        assertEquals(GunState.Jam.DOUBLE_FEED, Handling.jam(.99F));
    }

    @Test
    void aBipodHelpsOnlySomeoneLowAndStill() {
        Stance low = new Stance(true, true, false, 0, false);
        assertTrue(Handling.climb(rifle, new Stance(true, true, false, 0, true)) < Handling.climb(rifle, low) * .6);
        assertEquals(Handling.climb(rifle, low), Handling.climb(rifle, new Stance(true, true, false, .5F, true)));
        assertEquals(Handling.climb(rifle, AIMED), Handling.climb(rifle, new Stance(true, false, false, 0, true)));
    }

    @Test
    void feedingTakesTheTopRound() {
        GunState state = GunState.EMPTY.withRounds(List.of("a", "b"));
        assertEquals("b", state.feed().chamber());
        assertEquals(List.of("a"), state.feed().rounds());
        assertEquals("", state.feed().feed().feed().chamber());
        assertEquals(.5F, GunState.EMPTY.withHeat(1, 100).heatNow(100 + GunState.COOLING / 2), 1e-4);
        assertEquals(1, GunState.EMPTY.withWear(4).wear());
    }

    @Test
    void bulletsLoseSpeedAndHarm() {
        Round round = Round.of("oa:round_556_fmj");
        assertNotNull(round);
        assertEquals(round.damage(), Flight.damage(round, round.speed()), 1e-4);
        assertTrue(Flight.damage(round, Flight.slowed(round.speed(), round.drag(), 200)) < round.damage());
        assertEquals(20, Flight.perTick(400), 1e-6);
    }

    @Test
    void everyGunHasASightAMuzzleAndAMagazine() {
        GunParts.builds().forEach((name, gun) -> {
            assertNotNull(GunStats.sight(gun), name);
            assertTrue(GunStats.muzzle(gun)[2] < 0, name);
            assertNotNull(GunBuild.magazine(gun), name);
            assertNotNull(Feed.magazine(gun), name);
        });
        assertEquals("oa:holo_sight", GunStats.sight(GunParts.builds().get("iw4")).part());
    }

    @Test
    void wrongFilesAreReportedAndTheRestStays() {
        JsonObject part = GunParts.shipped("gun_part", "oa:suppressor").deepCopy();
        part.addProperty("slots", 3);
        assertEquals(java.util.Set.of("oa:suppressor"), GunParts.change(Map.of("oa:suppressor", part)).keySet());
        assertEquals(GunParts.builtIn(), GunParts.all());
        JsonObject round = GunParts.shipped("round", "oa:round_556_fmj").deepCopy();
        round.addProperty("penetration", 4);
        assertFalse(Round.change(Map.of("oa:round_556_fmj", round)).isEmpty());
        assertEquals(Round.builtIn(), Round.all());
    }

    @Test
    void everyCaliberHasRoundsToChooseFrom() {
        Map<String, List<Round>> kinds = Round.builtIn().values().stream().collect(java.util.stream.Collectors.groupingBy(Round::caliber));
        for (GunPart gun : GunParts.builtIn().values()) {
            if (gun.isRoot()) {
                List<Round> rounds = kinds.get(gun.caliber());
                assertTrue(rounds.size() >= 5, gun.caliber());
                assertTrue(rounds.stream().map(r -> r.damage() + " " + r.penetration() + " " + r.velocity() + " " + r.noise() + " " + r.tracer() + " " + r.accuracy()).distinct().count() == rounds.size(), gun.caliber());
            }
        }
        Round plain = Round.of("oa:round_556_fmj");
        assertTrue(plain.caliberName().equals("5_56x45"));
        Round piercing = Round.of("oa:round_556_ap");
        Round hollow = Round.of("oa:round_556_jhp");
        assertTrue(piercing.penetration() > plain.penetration() && piercing.damage() < plain.damage());
        assertTrue(hollow.penetration() < plain.penetration() && hollow.damage() > plain.damage());
        assertTrue(Handling.spread(rifle, AIMED, false, 0, 0, Round.of("oa:round_556_match").accuracy()) < Handling.spread(rifle, AIMED, false, 0, 0, plain.accuracy()));
    }
}
