package com.itmecasey.oa.script;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonNull;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;
import com.itmecasey.oa.gun.Effort;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.Melee;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.gun.Patterns;
import com.itmecasey.oa.gun.Weights;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/**
 * What scripts see as {@code OperatorsArmory}: events, the numbers of parts and rounds to read and change, and what a player holds. Recipes
 * and loot are datapack JSON, so scripts change those with their own events.
 */
public final class OaApi {
    /** The half that needs the game; the mod installs it when it starts. */
    public interface Game {
        /** Null when the player is not there or holds no gun. */
        Map<String, Object> heldGun(String player);

        /** The mod's armor a player wears, by slot. Null when the player is not there. */
        Map<String, Object> wornArmor(String player);

        /** The mod's clothing a player wears, by slot. Null when the player is not there. */
        Map<String, Object> wornClothing(String player);

        /** The rig, backpack and secure container a player wears, with what is in them. Null when the player is not there. */
        Map<String, Object> carried(String player);

        /** How a player stands and how tired they are. Null when the player is not there. */
        Map<String, Object> stance(String player);

        /** False when the player is not there. {@code ticks} 0 ends it. */
        boolean affect(String player, String name, Effort effort, int ticks);

        /** A part's or round's file as it is now, or null. {@code folder} is {@code gun_part}, {@code round}, {@code grenade}, {@code melee} or {@code item_weight}. */
        JsonObject file(String folder, String id);

        /** Null takes the owner's change back. */
        void change(String owner, String folder, String id, String json);

        void clear(String owner);
    }

    private static final String PART = "gun_part";
    private static final String ROUND = "round";
    private static final String GRENADE = "grenade";
    private static final String MELEE = "melee";
    private static final String WEIGHT = "item_weight";
    private static volatile Game game;

    /** Which scripts this object was handed to; what they registered and changed is dropped together on reload. */
    private final String owner;

    OaApi(String owner) {
        this.owner = owner;
    }

    public static void install(Game g) {
        game = g;
    }

    /** Drops the listeners and changes of one kind of script. */
    static void forget(String owner) {
        ScriptEvents.clear(owner);
        if (game != null) {
            game.clear(owner);
        }
    }

    public void on(String event, Consumer<ScriptEvents.Event> listener) {
        ScriptEvents.on(owner, event, listener);
    }

    /** Drops the listeners these scripts registered. */
    public void clearListeners() {
        ScriptEvents.clear(owner);
    }

    public List<String> events() {
        return ScriptEvents.NAMES.stream().sorted().toList();
    }

    public List<String> parts() {
        return List.copyOf(GunParts.all().keySet());
    }

    public List<String> rounds() {
        return List.copyOf(Round.all().keySet());
    }

    public List<String> grenades() {
        return List.copyOf(Grenade.all().keySet());
    }

    public List<String> melee() {
        return List.copyOf(Melee.all().keySet());
    }

    /** The names of the complete guns, such as {@code iw4}. */
    public List<String> guns() {
        return List.copyOf(GunParts.builds().keySet());
    }

    /** Everything in a part's file, or null for an unknown part. */
    public Map<String, Object> part(String id) {
        return read(PART, id);
    }

    public Map<String, Object> round(String id) {
        return read(ROUND, id);
    }

    public Map<String, Object> grenade(String id) {
        return read(GRENADE, id);
    }

    public Map<String, Object> melee(String id) {
        return read(MELEE, id);
    }

    /** Puts these fields over the part's own. Fields inside {@code stats} are put over one by one; a list replaces the list. */
    public void changePart(String id, Map<?, ?> fields) {
        change(PART, id, fields);
    }

    public void changeRound(String id, Map<?, ?> fields) {
        change(ROUND, id, fields);
    }

    public void changeGrenade(String id, Map<?, ?> fields) {
        change(GRENADE, id, fields);
    }

    public void changeMelee(String id, Map<?, ?> fields) {
        change(MELEE, id, fields);
    }

    /** Makes an item that exists a part, from everything a part's file has. */
    public void addPart(String item, Map<?, ?> file) {
        needed().change(owner, PART, item, json(file).toString());
    }

    /** Makes an item that exists a round. */
    public void addRound(String item, Map<?, ?> file) {
        needed().change(owner, ROUND, item, json(file).toString());
    }

    /** Makes an item that exists a grenade. */
    public void addGrenade(String item, Map<?, ?> file) {
        needed().change(owner, GRENADE, item, json(file).toString());
    }

    /** Makes an item that exists a melee weapon that can be wound up. Its quick hit stays what the item says. */
    public void addMelee(String item, Map<?, ?> file) {
        needed().change(owner, MELEE, item, json(file).toString());
    }

    /** Takes a change back; a part these scripts added is a plain item again. */
    public void resetPart(String id) {
        needed().change(owner, PART, id, null);
    }

    public void resetRound(String id) {
        needed().change(owner, ROUND, id, null);
    }

    public void resetGrenade(String id) {
        needed().change(owner, GRENADE, id, null);
    }

    public void resetMelee(String id) {
        needed().change(owner, MELEE, id, null);
    }

    /** What one of an item that is not the mod's own weighs in kilograms, 0 without a weight. */
    public double weight(String item) {
        return Weights.of(item);
    }

    public void changeWeight(String item, double kilograms) {
        needed().change(owner, WEIGHT, item, json(Map.of("weight", kilograms)).toString());
    }

    public void resetWeight(String item) {
        needed().change(owner, WEIGHT, item, null);
    }

    /**
     * Changes how a player tires, for this many ticks. {@code legs} and {@code arms} multiply what effort costs, {@code back} how fast strength returns, {@code sway} how far
     * tired arms move the sights, and {@code shake}, from 0 to 1, moves the sights of rested arms too; what is left out does not change. The same name again
     * replaces what it did before. False when the player is not there.
     */
    public boolean affect(String player, String name, Map<?, ?> effect, double ticks) {
        effect.keySet().forEach(key -> {
            if (!List.of("legs", "arms", "back", "sway", "shake").contains(String.valueOf(key))) {
                throw new IllegalArgumentException("OperatorsArmory: unknown effect " + key + ", use legs, arms, back, sway or shake");
            }
        });
        return needed().affect(player, name, new Effort(number(effect, "legs", 1), number(effect, "arms", 1), number(effect, "back", 1), number(effect, "sway", 1), number(effect, "shake", 0)), (int) ticks);
    }

    /** Ends it early. */
    public boolean endEffect(String player, String name) {
        return needed().affect(player, name, Effort.NONE, 0);
    }

    private static float number(Map<?, ?> map, String key, float without) {
        return map.get(key) instanceof Number number ? number.floatValue() : without;
    }

    /** The names of the complete pieces of armor, such as {@code plate_carrier}. */
    public List<String> armor() {
        return List.copyOf(GunParts.armor().keySet());
    }

    /** What a gun does: the name of a complete gun, or a map with {@code part} and, by socket, {@code parts}. */
    public Map<String, Object> statsFor(Object gun) {
        PartTree tree = gun instanceof Map<?, ?> map ? tree(map) : GunParts.builds().get(String.valueOf(gun));
        if (tree == null) {
            throw new IllegalArgumentException("OperatorsArmory: unknown gun " + gun + ", use one of " + String.join(", ", GunParts.builds().keySet()));
        }
        return stats(GunStats.of(tree));
    }

    /** The gun a player holds: its parts, rounds, condition and numbers. Null when they hold none. */
    public Map<String, Object> heldGun(String player) {
        return game == null ? null : game.heldGun(player);
    }

    /**
     * The mod's armor a player wears, by {@code head}, {@code chest}, {@code legs} and {@code feet}: its {@code part}, {@code parts}, {@code condition},
     * {@code weight}, by place the {@code levels} it has now, and its {@code pattern} if it was colored. Null when the player is not there.
     */
    public Map<String, Object> wornArmor(String player) {
        return game == null ? null : game.wornArmor(player);
    }

    /**
     * The mod's clothing a player wears, by {@code hat}, {@code eyes}, {@code face}, {@code top} and {@code hands}: its {@code part}, and its
     * {@code pattern} if it was colored. Null when the player is not there.
     */
    public Map<String, Object> wornClothing(String player) {
        return game == null ? null : game.wornClothing(player);
    }

    /**
     * The rig, backpack and secure container a player wears, by {@code rig}, {@code back} and {@code secure}: its {@code part}, its {@code pattern} if it
     * was colored, and {@code items}, a list of what is in it, each with its {@code item} and {@code count}. Null when the player is not there.
     */
    public Map<String, Object> carried(String player) {
        return game == null ? null : game.carried(player);
    }

    /**
     * How a player stands: {@code lean} from -1 on the left to 1 on the right, {@code aiming}, {@code rested} when the gun lies on something, the strength left in
     * {@code legs} and {@code arms} from 0 to 1, and {@code winded} when the legs ran out. Null when the player is not there.
     */
    public Map<String, Object> stance(String player) {
        return game == null ? null : game.stance(player);
    }

    /** The names of the colors and camouflage that armor and clothing can have. */
    public List<String> patterns() {
        return Patterns.NAMES;
    }

    public static Map<String, Object> stats(GunStats stats) {
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("ergonomics", stats.ergonomics());
        out.put("verticalRecoil", stats.verticalRecoil());
        out.put("horizontalRecoil", stats.horizontalRecoil());
        out.put("velocity", stats.velocity());
        out.put("accuracy", stats.accuracy());
        out.put("weight", stats.weight());
        out.put("noise", stats.noise());
        out.put("pattern", stats.pattern());
        out.put("heating", stats.heating());
        return out;
    }

    /** The other way of {@link #tree}: a gun as nested maps. */
    public static Map<String, Object> map(PartTree tree) {
        Map<String, Object> parts = new LinkedHashMap<>();
        tree.parts().forEach((socket, part) -> parts.put(socket, map(part)));
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("part", tree.part());
        out.put("parts", parts);
        return out;
    }

    private static PartTree tree(Map<?, ?> map) {
        String part = String.valueOf(map.get("part"));
        GunPart known = GunParts.all().get(part);
        if (known == null) {
            throw new IllegalArgumentException("OperatorsArmory: unknown part " + part);
        }
        Map<String, PartTree> parts = new LinkedHashMap<>();
        if (map.get("parts") instanceof Map<?, ?> mounted) {
            mounted.forEach((socket, child) -> parts.put(String.valueOf(socket), child instanceof Map<?, ?> more ? tree(more) : tree(Map.of("part", child))));
        }
        return new PartTree(part, parts);
    }

    private static Game needed() {
        if (game == null) {
            throw new IllegalStateException("OperatorsArmory: the mod has not started yet");
        }
        return game;
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> read(String folder, String id) {
        JsonObject file = needed().file(folder, id);
        return file == null ? null : (Map<String, Object>) plain(file);
    }

    private void change(String folder, String id, Map<?, ?> fields) {
        JsonObject file = needed().file(folder, id);
        if (file == null) {
            throw new IllegalArgumentException("OperatorsArmory: unknown " + (folder.equals(PART) ? "part" : folder) + " " + id);
        }
        JsonObject changed = file.deepCopy();
        json(fields).getAsJsonObject().entrySet().forEach(field -> {
            if (field.getValue().isJsonObject() && changed.has(field.getKey()) && changed.get(field.getKey()).isJsonObject()) {
                field.getValue().getAsJsonObject().entrySet().forEach(inner -> changed.getAsJsonObject(field.getKey()).add(inner.getKey(), inner.getValue()));
            } else {
                changed.add(field.getKey(), field.getValue());
            }
        });
        needed().change(owner, folder, id, changed.toString());
    }

    static JsonElement json(Object value) {
        if (value == null) {
            return JsonNull.INSTANCE;
        }
        if (value instanceof Map<?, ?> map) {
            JsonObject out = new JsonObject();
            map.forEach((key, inner) -> out.add(String.valueOf(key), json(inner)));
            return out;
        }
        if (value instanceof Iterable<?> list) {
            JsonArray out = new JsonArray();
            list.forEach(inner -> out.add(json(inner)));
            return out;
        }
        if (value instanceof Number number) {
            // scripts have only doubles; a whole one is written without a fraction, because some fields are counts
            double d = number.doubleValue();
            return d == Math.rint(d) && Math.abs(d) < 1e15 ? new JsonPrimitive((long) d) : new JsonPrimitive(d);
        }
        return value instanceof Boolean flag ? new JsonPrimitive(flag) : new JsonPrimitive(value.toString());
    }

    private static Object plain(JsonElement json) {
        if (json.isJsonObject()) {
            Map<String, Object> out = new LinkedHashMap<>();
            json.getAsJsonObject().entrySet().forEach(e -> out.put(e.getKey(), plain(e.getValue())));
            return out;
        }
        if (json.isJsonArray()) {
            List<Object> out = new ArrayList<>();
            json.getAsJsonArray().forEach(e -> out.add(plain(e)));
            return out;
        }
        if (json.isJsonNull()) {
            return null;
        }
        JsonPrimitive value = json.getAsJsonPrimitive();
        return value.isNumber() ? (Object) value.getAsDouble() : value.isBoolean() ? (Object) value.getAsBoolean() : value.getAsString();
    }
}
