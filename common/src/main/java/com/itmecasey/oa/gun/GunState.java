package com.itmecasey.oa.gun;

import java.util.ArrayList;
import java.util.List;

/**
 * What changes while a gun is used. {@code rounds} are those in the mounted magazine, the next one to feed last; {@code chamber} is the round
 * in the chamber or empty. {@code heat} was 0 to 1 at game time {@code heatAt}; {@code wear} is 0 for a clean gun and 1 for one that no longer fires.
 * {@code spent} are the empty cases still in the gun: in a cylinder, or behind an action that has not been worked since the shot.
 */
public record GunState(List<String> rounds, String chamber, Jam jam, float heat, long heatAt, float wear, int mode, boolean lamp, int spent) {
    public static final GunState EMPTY = new GunState(List.of(), "", Jam.NONE, 0, 0, 0, 0, false, 0);
    /** Ticks from fully hot to cold. */
    public static final int COOLING = 700;

    /** MISFIRE: the chambered round did not go off. STOVEPIPE: a case is stuck in the port. DOUBLE_FEED: two rounds are stuck, and the magazine has to come out first. */
    public enum Jam {
        NONE, MISFIRE, STOVEPIPE, DOUBLE_FEED
    }

    public GunState {
        rounds = List.copyOf(rounds);
    }

    public float heatNow(long time) {
        return Math.clamp(heat - Math.max(0, time - heatAt) / (float) COOLING, 0, 1);
    }

    public float condition() {
        return 1 - wear;
    }

    public GunState withRounds(List<String> value) {
        return new GunState(value, chamber, jam, heat, heatAt, wear, mode, lamp, spent);
    }

    public GunState withChamber(String value) {
        return new GunState(rounds, value, jam, heat, heatAt, wear, mode, lamp, spent);
    }

    public GunState withJam(Jam value) {
        return new GunState(rounds, chamber, value, heat, heatAt, wear, mode, lamp, spent);
    }

    public GunState withHeat(float value, long time) {
        return new GunState(rounds, chamber, jam, Math.clamp(value, 0, 1), time, wear, mode, lamp, spent);
    }

    public GunState withWear(float value) {
        return new GunState(rounds, chamber, jam, heat, heatAt, Math.clamp(value, 0, 1), mode, lamp, spent);
    }

    public GunState withMode(int value) {
        return new GunState(rounds, chamber, jam, heat, heatAt, wear, value, lamp, spent);
    }

    public GunState withLamp(boolean value) {
        return new GunState(rounds, chamber, jam, heat, heatAt, wear, mode, value, spent);
    }

    public GunState withSpent(int value) {
        return new GunState(rounds, chamber, jam, heat, heatAt, wear, mode, lamp, Math.max(0, value));
    }

    /** The next round moves from the magazine to the chamber. What was in the chamber is gone. */
    public GunState feed() {
        return rounds.isEmpty() ? withChamber("") : withChamber(rounds.getLast()).withRounds(rounds.subList(0, rounds.size() - 1));
    }

    /** The magazine with a round on top. */
    public static List<String> load(List<String> rounds, String round) {
        List<String> out = new ArrayList<>(rounds);
        out.add(round);
        return List.copyOf(out);
    }
}
