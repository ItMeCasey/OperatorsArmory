package com.itmecasey.oa.gun;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import org.jspecify.annotations.Nullable;

/**
 * One kind of cartridge. {@code damage} is in half hearts at {@code speed} meters a second, {@code penetration} the share of armor it ignores,
 * {@code pierce} the armor level that just stops it, {@code drag} the share of speed lost each meter. {@code velocity}, {@code recoil}, {@code accuracy}, {@code heat}, {@code wear} and
 * {@code noise} are factors on the gun's own numbers; a lower accuracy factor strays less. A round of several {@code pellets} does its damage
 * with each of them, and they fly apart by {@code spread} minutes of angle. {@code tracer} is a color, or -1.
 */
public record Round(String id, String caliber, float damage, float speed, float penetration, float pierce, float drag, float velocity, float recoil, float accuracy, float heat, float wear, float noise,
        int pellets, float spread, int tracer) {
    private static final Map<String, Round> BUILT_IN = new LinkedHashMap<>();
    private static volatile Map<String, Round> all;

    static {
        JsonObject index = GunParts.file("/data/oa/rounds.json");
        for (JsonElement id : index.getAsJsonArray("rounds")) {
            BUILT_IN.put(id.getAsString(), read(id.getAsString(), GunParts.shipped("round", id.getAsString())));
        }
        all = Collections.unmodifiableMap(BUILT_IN);
    }

    static void add(String id, JsonObject json) {
        if (BUILT_IN.putIfAbsent(id, read(id, json)) != null) {
            throw new IllegalStateException(id + " is there already");
        }
        all = Collections.unmodifiableMap(new LinkedHashMap<>(BUILT_IN));
    }

    public static Map<String, Round> all() {
        return all;
    }

    public static Map<String, Round> builtIn() {
        return Collections.unmodifiableMap(BUILT_IN);
    }

    public static @Nullable Round of(String id) {
        return all.get(id);
    }

    /** As {@link GunParts#change}. */
    public static Map<String, String> change(Map<String, JsonObject> changed) {
        Map<String, Round> rounds = new LinkedHashMap<>(BUILT_IN);
        Map<String, String> wrong = new LinkedHashMap<>();
        changed.forEach((id, json) -> {
            try {
                rounds.put(id, read(id, json));
            } catch (RuntimeException e) {
                wrong.put(id, String.valueOf(e.getMessage()));
            }
        });
        all = Collections.unmodifiableMap(rounds);
        return wrong;
    }

    private static Round read(String id, JsonObject json) {
        return new Round(id, json.get("caliber").getAsString(), number(json, "damage", 0, 1000), number(json, "speed", 1, 3000), number(json, "penetration", 0, 1), json.has("pierce") ? number(json, "pierce", 0, 100) : usualPierce(number(json, "damage", 0, 1000), number(json, "penetration", 0, 1)),
                number(json, "drag", 0, 1), factor(json, "velocity"), factor(json, "recoil"), factor(json, "accuracy"), factor(json, "heat"), factor(json, "wear"), factor(json, "noise"),
                json.has("pellets") ? (int) number(json, "pellets", 1, 64) : 1, json.has("spread") ? number(json, "spread", 0, 5400) : 0,
                json.has("tracer") ? Integer.parseInt(json.get("tracer").getAsString().replace("#", ""), 16) : -1);
    }

    /** For rounds made without {@code pierce}. The mod's own are within one level of this. */
    static float usualPierce(float damage, float penetration) {
        return Math.max(1, Math.round(.4F + 3.6F * penetration + .11F * Math.min(damage, 13)));
    }

    private static float factor(JsonObject json, String name) {
        return json.has(name) ? number(json, name, 0, 100) : 1;
    }

    private static float number(JsonObject json, String name, float least, float most) {
        float value = json.get(name).getAsFloat();
        if (!(value >= least && value <= most)) {
            throw new IllegalArgumentException(name + " must be from " + least + " to " + most + ", got " + value);
        }
        return value;
    }

    /** The caliber as part of a file name: 5.56x45 is 5_56x45. */
    public String caliberName() {
        return caliber.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]+", "_").replaceAll("^_|_$", "");
    }

    /** The name of the item that is a box of one of the mod's own rounds. */
    public static String box(String round) {
        String name = round.startsWith("oa:") ? round.substring(3) : round;
        return name.replaceFirst("round_", "box_");
    }
}
