package com.itmecasey.oa.gun;

import java.util.List;
import java.util.Map;
import java.util.Set;
import org.jspecify.annotations.Nullable;

/**
 * What a part is: the slots it fits, and where other parts mount on it. Positions are in units of 15 mm from the part's own seam:
 * -Z is the muzzle, +Y up, +X the right side. {@code gun} is set only on the part a gun is built on, {@code length} only on barrels and
 * handguards, {@code clamp} only on parts that go on rails. {@code encloses} are the slots whose parts may sit inside this one.
 * {@code worn} is set only on the part a piece of armor is built on, {@code guard} on parts that stop bullets.
 * {@code caliber} is what a gun fires and what a magazine takes; {@code capacity} is set only on magazines.
 */
public record GunPart(String id, String gun, List<String> slots, Map<String, Socket> sockets, Map<String, Rail> rails, float length, @Nullable Clamp clamp,
        Set<String> encloses, List<Bounds> solid, Bounds bounds, Map<String, Float> stats, String caliber, int capacity, List<String> modes, @Nullable Sight sight,
        @Nullable View view, @Nullable Beam beam, @Nullable Slot worn, @Nullable Guard guard, Set<String> tags) {
    /** What separates a rail's name from the position on it, as in {@code top@3}. */
    public static final char POSITION = '@';

    /** Which way a rail or a clamp faces, as the turn around the barrel axis from facing up. */
    public enum Face {
        UP, LEFT, DOWN, RIGHT;

        public int turn() {
            return ordinal() * 90;
        }
    }

    /** {@code covers}: the only places on the body a part there protects, or empty when that is up to the part. {@code required}: the gun does not work without it. {@code fieldStrip}: it comes off without a workbench. {@code faces} is null off a rail. */
    public record Socket(float x, float y, float z, String accepts, boolean required, boolean fieldStrip, @Nullable Face faces, Set<Armor.Zone> covers) {
    }

    /** Positions in a row, numbered from the front. {@code first} is number 0. */
    public record Rail(Socket first, int count, float pitch) {
    }

    /** The side of the part that grips the rail, and how far the grip reaches in front of the seam and behind it. */
    public record Clamp(Face faces, float from, float to) {
    }

    /** Where the eye goes to look through the part, and how many times larger things look through it. */
    public record Sight(float x, float y, float z, float zoom) {
    }

    /** The light of a laser: where it comes out of the part, and its color as 0xRRGGBB. */
    public record Beam(float x, float y, float z, int color) {
    }

    /** Where a piece of armor is worn, after those the places for clothing under it, and last the places for what things are carried in. */
    public enum Slot {
        HEAD, CHEST, LEGS, FEET, HAT, EYES, FACE, TOP, HANDS, EARS, RIG, BACK, SECURE;

        public boolean clothing() {
            return ordinal() > FEET.ordinal() && !carrying();
        }

        public boolean carrying() {
            return ordinal() > EARS.ordinal();
        }
    }

    /** The armor level of a part, which places on the body it covers, and how much damage it takes before nothing of the level is left. */
    public record Guard(int level, Set<Armor.Zone> zones, float durability) {
    }

    /** How the holder sees the gun, and how others see it in the holder's hand. */
    public record View(Held first, Held third) {
    }

    /** Where a gun's seam is from the hand, in units, and how large it is drawn. */
    public record Held(float x, float y, float z, float scale) {
    }

    /** The space something takes up, from the part's seam. */
    public record Bounds(float x0, float y0, float z0, float x1, float y1, float z1) {
        /** The same space with the part turned around the barrel axis by a multiple of 90 degrees. */
        public Bounds turned(int roll) {
            return switch (Math.floorMod(roll, 360)) {
                case 90 -> new Bounds(-y1, x0, z0, -y0, x1, z1);
                case 180 -> new Bounds(-x1, -y1, z0, -x0, -y0, z1);
                case 270 -> new Bounds(y0, -x1, z0, y1, -x0, z1);
                default -> this;
            };
        }

        public Bounds moved(float x, float y, float z) {
            return new Bounds(x0 + x, y0 + y, z0 + z, x1 + x, y1 + y, z1 + z);
        }

        /** Whether the two share more than {@code touch} in every direction. */
        public boolean overlaps(Bounds o, float touch) {
            return Math.min(x1, o.x1) - Math.max(x0, o.x0) > touch && Math.min(y1, o.y1) - Math.max(y0, o.y0) > touch && Math.min(z1, o.z1) - Math.max(z0, o.z0) > touch;
        }
    }

    /** The socket with this name, or the rail position such as {@code top@3}. */
    public @Nullable Socket socket(String name) {
        Socket plain = sockets.get(name);
        Rail rail = plain != null ? null : rails.get(rail(name));
        int at = position(name);
        if (rail == null || at < 0 || at >= rail.count()) {
            return plain;
        }
        Socket f = rail.first();
        return new Socket(f.x(), f.y(), f.z() + at * rail.pitch(), f.accepts(), f.required(), f.fieldStrip(), f.faces(), f.covers());
    }

    /** The rail's name in a position's name; a plain socket's name is returned as it is. */
    public static String rail(String socket) {
        int at = socket.indexOf(POSITION);
        return at < 0 ? socket : socket.substring(0, at);
    }

    /** The number of a rail position, or -1. Only the plain way to write a number counts, so a position has one name. */
    public static int position(String socket) {
        String number = socket.substring(socket.indexOf(POSITION) + 1);
        return socket.indexOf(POSITION) >= 0 && number.matches("0|[1-9][0-9]{0,3}") ? Integer.parseInt(number) : -1;
    }

    public float stat(String name) {
        return stats.getOrDefault(name, 0F);
    }

    public boolean has(String tag) {
        return tags.contains(tag);
    }

    public boolean isRoot() {
        return !gun.isEmpty();
    }
}
