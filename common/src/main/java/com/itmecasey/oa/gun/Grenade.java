package com.itmecasey.oa.gun;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import org.jspecify.annotations.Nullable;

/**
 * One kind of hand grenade. {@code fuse} is the ticks from the throw to when it goes off and {@code radius} how far it reaches in blocks.
 * {@code damage} is in half hearts right next to a frag. {@code duration} is the ticks a flash blinds at most, or the ticks smoke pours out.
 * {@code noise} is how far monsters hear it, {@code speed} a factor on how hard it is thrown and {@code color} the color of the smoke. One with
 * {@code impact} goes off at the first hard hit, or when its fuse is through.
 */
public record Grenade(String id, Kind kind, int fuse, float radius, float damage, int duration, float noise, float speed, boolean impact, int color) {
    public enum Kind {
        FRAG, FLASH, SMOKE
    }

    /** Smoke this deep between two eyes hides one from the other, in blocks. */
    public static final double HIDES = 1.5;
    /** Ticks until a smoke cloud has its whole size, and until it is gone at the end. */
    private static final float GROWS = 40;

    private static final Map<String, Grenade> BUILT_IN = new LinkedHashMap<>();
    private static volatile Map<String, Grenade> all;

    static {
        for (JsonElement id : GunParts.file("/data/oa/grenades.json").getAsJsonArray("grenades")) {
            BUILT_IN.put(id.getAsString(), read(id.getAsString(), GunParts.shipped("grenade", id.getAsString())));
        }
        all = Collections.unmodifiableMap(BUILT_IN);
    }

    public static Map<String, Grenade> all() {
        return all;
    }

    public static Map<String, Grenade> builtIn() {
        return Collections.unmodifiableMap(BUILT_IN);
    }

    public static @Nullable Grenade of(String id) {
        return all.get(id);
    }

    /** As {@link GunParts#change}. */
    public static Map<String, String> change(Map<String, JsonObject> changed) {
        Map<String, Grenade> grenades = new LinkedHashMap<>(BUILT_IN);
        Map<String, String> wrong = new LinkedHashMap<>();
        changed.forEach((id, json) -> {
            try {
                grenades.put(id, read(id, json));
            } catch (RuntimeException e) {
                wrong.put(id, String.valueOf(e.getMessage()));
            }
        });
        all = Collections.unmodifiableMap(grenades);
        return wrong;
    }

    private static Grenade read(String id, JsonObject json) {
        return new Grenade(id, Kind.valueOf(json.get("kind").getAsString().toUpperCase(Locale.ROOT)), (int) number(json, "fuse", 60, 1, 1200), number(json, "radius", 5, .5F, 32),
                number(json, "damage", 0, 0, 1000), (int) number(json, "duration", 0, 0, 12000), number(json, "noise", 0, 0, 512), number(json, "speed", 1, .1F, 4),
                json.has("impact") && json.get("impact").getAsBoolean(),
                json.has("color") ? Integer.parseInt(json.get("color").getAsString().replace("#", ""), 16) : 0xFFFFFF);
    }

    private static float number(JsonObject json, String name, float without, float least, float most) {
        float value = json.has(name) ? json.get(name).getAsFloat() : without;
        if (!(value >= least && value <= most)) {
            throw new IllegalArgumentException(name + " must be from " + least + " to " + most + ", got " + value);
        }
        return value;
    }

    /** What a frag does to someone this far away with nothing in between. */
    public double damageAt(double distance) {
        return distance >= radius ? 0 : damage * Math.pow(1 - distance / radius, 1.2);
    }

    /** For how many ticks a flash blinds. {@code facing} is 1 for eyes on it and -1 for a back turned to it. */
    public int blinds(double distance, double facing) {
        if (distance >= radius) {
            return 0;
        }
        double near = 1 - distance * distance / (radius * radius);
        double seen = Math.clamp((facing + .3) / .8, .15, 1);
        return (int) Math.round(duration * near * seen);
    }

    /** How large the cloud is this many ticks after the smoke started. */
    public double cloud(int ticks) {
        return ticks < 0 || ticks >= duration + GROWS ? 0 : radius * Math.min(1, Math.min(.25 + .75 * ticks / GROWS, (duration + GROWS - ticks) / GROWS));
    }

    /** How much of the way from a to b is inside a ball around c. */
    public static double inside(double ax, double ay, double az, double bx, double by, double bz, double cx, double cy, double cz, double radius) {
        double dx = bx - ax;
        double dy = by - ay;
        double dz = bz - az;
        double length = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (length < 1e-6) {
            return 0;
        }
        double middle = ((cx - ax) * dx + (cy - ay) * dy + (cz - az) * dz) / length;
        double x = ax + dx / length * middle - cx;
        double y = ay + dy / length * middle - cy;
        double z = az + dz / length * middle - cz;
        double half = radius * radius - x * x - y * y - z * z;
        if (half <= 0) {
            return 0;
        }
        half = Math.sqrt(half);
        return Math.max(0, Math.min(length, middle + half) - Math.max(0, middle - half));
    }
}
