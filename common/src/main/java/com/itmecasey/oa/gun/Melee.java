package com.itmecasey.oa.gun;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import org.jspecify.annotations.Nullable;

/**
 * One melee weapon. {@code damage}, {@code speed} (hits per second) and {@code reach} are those of a quick hit, which is the game's own attack.
 * {@code durability} and {@code tool} are only read from the mod's own files. Everything about the hit that is wound up first is in {@code heavy}.
 */
public record Melee(String id, float damage, float speed, float reach, int durability, Tool tool, Heavy heavy) {
    public enum Tool {
        NONE, SWORD, AXE, SHOVEL
    }

    public enum Blow {
        STAB, OVERHEAD
    }

    /** What a heavy hit does to a door: nothing, opens it, or breaks it. */
    public enum Doors {
        NONE, PRY, BREAK
    }

    /**
     * {@code windup} and {@code stun} are ticks. {@code behind} is a factor on the damage from behind, {@code pierce} the share of armor that does
     * nothing and {@code knockback} how much further than usual it pushes.
     */
    public record Heavy(Blow blow, float damage, int windup, float reach, float behind, float pierce, float knockback, int stun, Doors doors) {
        public float damage(boolean fromBehind) {
            return fromBehind ? damage * behind : damage;
        }
    }

    /** A gun butt: how far it reaches, how far it pushes and for how many ticks it stuns. */
    public static final Heavy BUTT = new Heavy(Blow.STAB, 3, 0, 2.8F, 1, 0, .9F, 14, Doors.NONE);

    private static final Map<String, Melee> BUILT_IN = new LinkedHashMap<>();
    private static volatile Map<String, Melee> all;

    static {
        for (JsonElement id : GunParts.file("/data/oa/melees.json").getAsJsonArray("melee")) {
            BUILT_IN.put(id.getAsString(), read(id.getAsString(), GunParts.shipped("melee", id.getAsString())));
        }
        all = Collections.unmodifiableMap(BUILT_IN);
    }

    static void add(String id, JsonObject json) {
        if (BUILT_IN.putIfAbsent(id, read(id, json)) != null) {
            throw new IllegalStateException(id + " is there already");
        }
        all = java.util.Collections.unmodifiableMap(new java.util.LinkedHashMap<>(BUILT_IN));
    }

    public static Map<String, Melee> all() {
        return all;
    }

    public static Map<String, Melee> builtIn() {
        return Collections.unmodifiableMap(BUILT_IN);
    }

    public static @Nullable Melee of(String id) {
        return all.get(id);
    }

    /** As {@link GunParts#change}. */
    public static Map<String, String> change(Map<String, JsonObject> changed) {
        Map<String, Melee> melee = new LinkedHashMap<>(BUILT_IN);
        Map<String, String> wrong = new LinkedHashMap<>();
        changed.forEach((id, json) -> {
            try {
                melee.put(id, read(id, json));
            } catch (RuntimeException e) {
                wrong.put(id, String.valueOf(e.getMessage()));
            }
        });
        all = Collections.unmodifiableMap(melee);
        return wrong;
    }

    private static Melee read(String id, JsonObject json) {
        JsonObject heavy = json.has("heavy") ? json.getAsJsonObject("heavy") : new JsonObject();
        float damage = GunParts.number(json, "damage", 1, 0, 1000);
        float reach = GunParts.number(json, "reach", 3, .5F, 16);
        return new Melee(id, damage, GunParts.number(json, "speed", 1.6F, .1F, 20), reach, (int) GunParts.number(json, "durability", 250, 1, 1_000_000), one(Tool.class, json, "tool", Tool.NONE),
                new Heavy(one(Blow.class, heavy, "blow", Blow.OVERHEAD), GunParts.number(heavy, "damage", damage * 1.5F, 0, 1000), (int) GunParts.number(heavy, "windup", 10, 1, 200),
                        GunParts.number(heavy, "reach", reach, .5F, 16), GunParts.number(heavy, "behind", 1, 0, 100), GunParts.number(heavy, "pierce", 0, 0, 1), GunParts.number(heavy, "knockback", 0, 0, 20),
                        (int) GunParts.number(heavy, "stun", 0, 0, 1200), one(Doors.class, heavy, "doors", Doors.NONE)));
    }

    private static <E extends Enum<E>> E one(Class<E> kind, JsonObject json, String name, E without) {
        return json.has(name) ? Enum.valueOf(kind, json.get(name).getAsString().toUpperCase(Locale.ROOT)) : without;
    }

    /** One that stabs is a knife, and slashes with its quick hit. */
    public boolean knife() {
        return heavy.blow() == Blow.STAB;
    }

    /** Ticks from a heavy hit until the next one can be wound up. */
    public int recovery() {
        return Math.max(4, Math.round(20 / speed));
    }

    /** What the butt of a gun this heavy does, in kilograms. */
    public static float butt(double weight) {
        return (float) (BUTT.damage() + .4 * Math.clamp(weight, 0, 10));
    }

    /** Whether someone who looks along (lookX, lookZ) has the attacker, (toX, toZ) away, at their back. */
    public static boolean behind(double lookX, double lookZ, double toX, double toZ) {
        double length = Math.hypot(lookX, lookZ) * Math.hypot(toX, toZ);
        return length > 1e-6 && (lookX * toX + lookZ * toZ) / length < -.4;
    }
}
