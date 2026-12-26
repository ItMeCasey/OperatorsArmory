package com.itmecasey.oa.gun;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import org.jspecify.annotations.Nullable;

/** The parts and sample builds that ship with the mod, and how a tree of parts is laid out. The models, icons and this data come from one script. */
public final class GunParts {
    /** The parts in the mod's own files; the items are made from these. */
    private static final Map<String, GunPart> BUILT_IN = new LinkedHashMap<>();
    private static volatile Map<String, GunPart> PARTS;
    private static final GunPart.Socket NOWHERE = new GunPart.Socket(0, 0, 0, "", false, false, null, Set.of());
    private static final Map<String, PartTree> BUILDS = new LinkedHashMap<>();
    private static final Map<String, PartTree> ARMOR = new LinkedHashMap<>();
    /** A bolt-on rail takes what its own side of the gun allows. */
    private static final String SECTION = "rail";
    private static final Map<Integer, String> ON_SECTION = Map.of(90, "rail_side", 180, "rail_under", 270, "rail_side");
    /** How far parts may reach into each other before they count as clashing. */
    private static final float TOUCH;
    /** The most a magazine or a box can hold; longer lists cannot be saved or sent. */
    public static final int MOST_ROUNDS = 512;
    private static volatile Map<Turned, List<GunPart.Bounds>> solid = new ConcurrentHashMap<>();
    /** The last version of every part there ever was. In single player the server can change the parts while a frame is drawn. */
    private static final Map<String, GunPart> KNOWN = new ConcurrentHashMap<>();

    private record Turned(String part, int roll) {
    }

    static {
        JsonObject index = read("gun_parts");
        TOUCH = index.get("touch").getAsFloat();
        for (JsonElement id : index.getAsJsonArray("parts")) {
            String part = id.getAsString();
            BUILT_IN.put(part, part(part, read("gun_part/" + part.substring(part.indexOf(':') + 1))));
        }
        KNOWN.putAll(BUILT_IN);
        PARTS = Collections.unmodifiableMap(BUILT_IN);
        JsonObject builds = read("gun_builds");
        builds.getAsJsonObject("builds").entrySet().forEach(e -> BUILDS.put(e.getKey(), tree(e.getValue().getAsJsonObject())));
        builds.getAsJsonObject("armor").entrySet().forEach(e -> ARMOR.put(e.getKey(), tree(e.getValue().getAsJsonObject())));
    }

    private GunParts() {
    }

    /** A part, where its seam is on the gun, and how far it is turned around the barrel axis. {@code path} is empty and {@code parent} null for the root. */
    public record Placed(String part, float x, float y, float z, int roll, List<String> path, @Nullable String parent, @Nullable String accepts) {
        /** The space the whole part takes up on the gun. */
        public GunPart.Bounds bounds() {
            return known(part).bounds().turned(roll).moved(x, y, z);
        }
    }

    public static Map<String, GunPart> all() {
        return PARTS;
    }

    /** A part that was on a gun a moment ago, also when it was just taken out of the data. */
    public static GunPart known(String id) {
        return KNOWN.get(id);
    }

    public static Map<String, GunPart> builtIn() {
        return Collections.unmodifiableMap(BUILT_IN);
    }

    /** Puts these parts over the built-in ones: what a datapack, a script or the server changed. Returns what could not be read, by id. */
    public static Map<String, String> change(Map<String, JsonObject> changed) {
        Map<String, GunPart> parts = new LinkedHashMap<>(BUILT_IN);
        Map<String, String> wrong = new LinkedHashMap<>();
        changed.forEach((id, json) -> {
            try {
                parts.put(id, part(id, json));
            } catch (RuntimeException e) {
                wrong.put(id, String.valueOf(e.getMessage()));
            }
        });
        KNOWN.putAll(parts);
        PARTS = Collections.unmodifiableMap(parts);
        solid = new ConcurrentHashMap<>();
        return wrong;
    }

    static void add(String id, JsonObject json) {
        GunPart added = part(id, json);
        if (BUILT_IN.putIfAbsent(id, added) != null) {
            throw new IllegalStateException(id + " is there already");
        }
        KNOWN.put(id, added);
        PARTS = Collections.unmodifiableMap(new LinkedHashMap<>(BUILT_IN));
        solid = new ConcurrentHashMap<>();
    }

    static void addBuild(String name, JsonObject json, boolean armor) {
        (armor ? ARMOR : BUILDS).put(name, tree(json));
    }

    /** The mod's own file for a part or a round, or null when it has none. */
    public static @Nullable JsonObject shipped(String folder, String id) {
        JsonObject added = Added.FILES.get(folder + "/" + id);
        if (added != null) {
            return added.deepCopy();
        }
        return file("/data/" + id.replaceFirst(":", "/" + folder + "/") + ".json");
    }

    public static Map<String, PartTree> builds() {
        return Collections.unmodifiableMap(BUILDS);
    }

    /** Complete pieces of armor. */
    public static Map<String, PartTree> armor() {
        return Collections.unmodifiableMap(ARMOR);
    }

    /** The vanilla chests that can hold something from this mod. */
    public static List<String> lootChests() {
        return strings(read("loot_chests"), "chests");
    }

    /** Whether the part goes on that socket or rail position of a parent turned by {@code roll}. On a rail all of its clamp has to be on the rail. */
    public static boolean fits(String part, String parent, String socket, int roll) {
        GunPart child = PARTS.get(part);
        GunPart on = PARTS.get(parent);
        GunPart.Socket at = child == null || on == null ? null : on.socket(socket);
        if (at == null) {
            return false;
        }
        String accepts = at.accepts().equals(SECTION) ? ON_SECTION.get(Math.floorMod(roll, 360)) : at.accepts();
        if (accepts == null || !child.slots().contains(accepts)) {
            return false;
        }
        if (at.faces() == null) {
            return true;
        }
        if (child.clamp() == null) {
            return false;
        }
        GunPart.Rail rail = on.rails().get(GunPart.rail(socket));
        float z = GunPart.position(socket) * rail.pitch();
        float room = rail.pitch() / 2 + .35F + 1E-4F;
        return z + child.clamp().from() >= -room && z + child.clamp().to() <= (rail.count() - 1) * rail.pitch() + room;
    }

    /** How far the part is turned on that socket, against its parent. */
    static int spin(String part, GunPart.Socket on) {
        GunPart child = known(part);
        return on.faces() == null || child.clamp() == null ? 0 : Math.floorMod(on.faces().turn() - child.clamp().faces().turn(), 360);
    }

    /** How far a part is turned around the barrel axis on that socket of a parent turned by {@code roll}. */
    public static int roll(String parent, int roll, String socket, String part) {
        GunPart.Socket on = known(parent).socket(socket);
        return on == null ? roll : (roll + spin(part, on)) % 360;
    }

    /** Every part of the gun, the root first. A part that does not fit where the tree has it is left out, with what is mounted on it. */
    public static List<Placed> place(PartTree tree) {
        List<Placed> out = new ArrayList<>();
        if (PARTS.containsKey(tree.part())) {
            place(tree, new Placed(tree.part(), 0, 0, 0, 0, List.of(), null, null), out);
        }
        return out;
    }

    private static void place(PartTree tree, Placed at, List<Placed> out) {
        out.add(at);
        tree.parts().forEach((socket, child) -> {
            if (fits(child.part(), tree.part(), socket, at.roll())) {
                place(child, on(at, socket, child.part()), out);
            }
        });
    }

    /** Where a part goes on a socket of a placed parent. */
    static Placed on(Placed parent, String socket, String part) {
        GunPart.Socket s = known(parent.part()).socket(socket);
        if (s == null) {
            // a reload took the socket away while a frame is drawn
            s = NOWHERE;
        }
        GunPart.Bounds point = new GunPart.Bounds(s.x(), s.y(), s.z(), s.x(), s.y(), s.z()).turned(parent.roll()).moved(parent.x(), parent.y(), parent.z());
        List<String> path = new ArrayList<>(parent.path());
        path.add(socket);
        return new Placed(part, point.x0(), point.y0(), point.z0(), PARTS.containsKey(part) ? (parent.roll() + spin(part, s)) % 360 : parent.roll(), List.copyOf(path),
                parent.part(), s.accepts());
    }

    /** Whether two placed parts run into each other. A part never clashes with the one it is mounted on, or with one made to go around it. */
    static boolean clash(Placed a, Placed b) {
        if (mountedOn(a, b) || mountedOn(b, a) || inside(a, b) || inside(b, a) || !a.bounds().overlaps(b.bounds(), TOUCH)) {
            return false;
        }
        List<GunPart.Bounds> others = solid(b);
        for (GunPart.Bounds box : solid(a)) {
            GunPart.Bounds moved = box.moved(a.x() - b.x(), a.y() - b.y(), a.z() - b.z());
            for (GunPart.Bounds other : others) {
                if (moved.overlaps(other, TOUCH)) {
                    return true;
                }
            }
        }
        return false;
    }

    private static boolean mountedOn(Placed child, Placed parent) {
        return child.path().size() == parent.path().size() + 1 && child.path().subList(0, parent.path().size()).equals(parent.path());
    }

    private static boolean inside(Placed inner, Placed outer) {
        return inner.accepts() != null && known(outer.part()).encloses().contains(inner.accepts());
    }

    private static List<GunPart.Bounds> solid(Placed at) {
        return solid.computeIfAbsent(new Turned(at.part(), at.roll()), k -> known(k.part()).solid().stream().map(b -> b.turned(k.roll())).toList());
    }

    private static GunPart part(String id, JsonObject json) {
        List<String> slots = strings(json, "slots");
        Map<String, GunPart.Socket> sockets = new LinkedHashMap<>();
        json.getAsJsonObject("sockets").entrySet().forEach(e -> sockets.put(e.getKey(), socket(e.getValue().getAsJsonObject())));
        Map<String, GunPart.Rail> rails = new LinkedHashMap<>();
        if (json.has("rails")) {
            json.getAsJsonObject("rails").entrySet().forEach(e -> {
                JsonObject rail = e.getValue().getAsJsonObject();
                rails.put(e.getKey(), new GunPart.Rail(socket(rail), rail.get("count").getAsInt(), rail.get("pitch").getAsFloat()));
            });
        }
        GunPart.Clamp clamp = null;
        if (json.has("clamp")) {
            JsonObject c = json.getAsJsonObject("clamp");
            clamp = new GunPart.Clamp(face(c), c.get("from").getAsFloat(), c.get("to").getAsFloat());
        }
        List<GunPart.Bounds> solid = new ArrayList<>();
        json.getAsJsonArray("solid").forEach(e -> {
            var b = e.getAsJsonArray();
            solid.add(new GunPart.Bounds(b.get(0).getAsFloat(), b.get(1).getAsFloat(), b.get(2).getAsFloat(), b.get(3).getAsFloat(), b.get(4).getAsFloat(), b.get(5).getAsFloat()));
        });
        GunPart.Bounds bounds = solid.stream().reduce((a, b) -> new GunPart.Bounds(Math.min(a.x0(), b.x0()), Math.min(a.y0(), b.y0()), Math.min(a.z0(), b.z0()),
                Math.max(a.x1(), b.x1()), Math.max(a.y1(), b.y1()), Math.max(a.z1(), b.z1()))).orElseThrow();
        Map<String, Float> stats = new LinkedHashMap<>();
        json.getAsJsonObject("stats").entrySet().forEach(e -> stats.put(e.getKey(), e.getValue().getAsFloat()));
        return new GunPart(id, json.has("gun") ? json.get("gun").getAsString() : "", List.copyOf(slots), Collections.unmodifiableMap(sockets),
                Collections.unmodifiableMap(rails), json.has("length") ? json.get("length").getAsFloat() : 0, clamp, Set.copyOf(strings(json, "encloses")), List.copyOf(solid), bounds,
                Collections.unmodifiableMap(stats), json.has("caliber") ? json.get("caliber").getAsString() : "", json.has("capacity") ? capacity(json.get("capacity").getAsInt()) : 0,
                List.copyOf(strings(json, "modes")), json.has("sight") ? sight(json.getAsJsonObject("sight")) : null, json.has("view") ? view(json.getAsJsonObject("view")) : null,
                json.has("beam") ? beam(json.getAsJsonObject("beam")) : null,
                json.has("worn") ? GunPart.Slot.valueOf(json.get("worn").getAsString().toUpperCase(Locale.ROOT)) : null, json.has("guard") ? guard(json.getAsJsonObject("guard")) : null,
                Set.copyOf(strings(json, "tags")));
    }

    private static GunPart.Guard guard(JsonObject json) {
        int level = json.get("level").getAsInt();
        float durability = json.get("durability").getAsFloat();
        if (level < 0 || level > 100 || !(durability > 0)) {
            throw new IllegalArgumentException("guard needs a level from 0 to 100 and a durability above 0");
        }
        return new GunPart.Guard(level, zones(json, "zones"), durability);
    }

    private static Set<Armor.Zone> zones(JsonObject json, String name) {
        Set<Armor.Zone> zones = EnumSet.noneOf(Armor.Zone.class);
        strings(json, name).forEach(zone -> zones.add(Armor.Zone.valueOf(zone.toUpperCase(Locale.ROOT))));
        return Collections.unmodifiableSet(zones);
    }

    private static int capacity(int rounds) {
        if (rounds < 0 || rounds > MOST_ROUNDS) {
            throw new IllegalArgumentException("capacity must be from 0 to " + MOST_ROUNDS + ", got " + rounds);
        }
        return rounds;
    }

    private static boolean flag(JsonObject json, String name) {
        return json.has(name) && json.get(name).getAsBoolean();
    }

    static List<String> strings(JsonObject json, String name) {
        List<String> out = new ArrayList<>();
        if (json.has(name)) {
            json.getAsJsonArray(name).forEach(e -> out.add(e.getAsString()));
        }
        return out;
    }

    private static GunPart.Sight sight(JsonObject json) {
        var at = json.getAsJsonArray("at");
        return new GunPart.Sight(at.get(0).getAsFloat(), at.get(1).getAsFloat(), at.get(2).getAsFloat(), json.has("zoom") ? json.get("zoom").getAsFloat() : 1);
    }

    private static GunPart.Beam beam(JsonObject json) {
        var at = json.getAsJsonArray("at");
        String color = json.get("color").getAsString();
        if (!color.matches("#[0-9a-fA-F]{6}")) {
            throw new IllegalArgumentException("color must look like #ff2a1a, got " + color);
        }
        return new GunPart.Beam(at.get(0).getAsFloat(), at.get(1).getAsFloat(), at.get(2).getAsFloat(), Integer.parseInt(color.substring(1), 16));
    }

    private static GunPart.View view(JsonObject json) {
        return new GunPart.View(held(json), json.has("third") ? held(json.getAsJsonObject("third")) : new GunPart.Held(.565F, 1.015F, -.436F, .42F));
    }

    private static GunPart.Held held(JsonObject json) {
        var at = json.getAsJsonArray("at");
        return new GunPart.Held(at.get(0).getAsFloat(), at.get(1).getAsFloat(), at.get(2).getAsFloat(), json.get("scale").getAsFloat());
    }

    private static GunPart.Socket socket(JsonObject json) {
        var at = json.getAsJsonArray("at");
        return new GunPart.Socket(at.get(0).getAsFloat(), at.get(1).getAsFloat(), at.get(2).getAsFloat(), json.get("accepts").getAsString(), flag(json, "required"),
                flag(json, "field_strip"), json.has("faces") ? face(json) : null, zones(json, "covers"));
    }

    private static GunPart.Face face(JsonObject json) {
        return GunPart.Face.valueOf(json.get("faces").getAsString().toUpperCase(Locale.ROOT));
    }

    private static PartTree tree(JsonObject json) {
        Map<String, PartTree> parts = new LinkedHashMap<>();
        if (json.has("parts")) {
            json.getAsJsonObject("parts").entrySet().forEach(e -> parts.put(e.getKey(), tree(e.getValue().getAsJsonObject())));
        }
        return new PartTree(json.get("part").getAsString(), parts);
    }

    private static JsonObject read(String name) {
        int slash = name.lastIndexOf('/');
        JsonObject json = slash < 0 ? file("/data/oa/" + name + ".json") : shipped(name.substring(0, slash), "oa:" + name.substring(slash + 1));
        if (json == null) {
            throw new IllegalStateException("Missing data/oa/" + name + ".json");
        }
        return json;
    }

    static @Nullable JsonObject file(String path) {
        try (InputStream in = GunParts.class.getResourceAsStream(path)) {
            return in == null ? null : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    /** A number that may be left out, but not be outside its limits. */
    static float number(JsonObject json, String name, float without, float least, float most) {
        float value = json.has(name) ? json.get(name).getAsFloat() : without;
        if (!(value >= least && value <= most)) {
            throw new IllegalArgumentException(name + " must be from " + least + " to " + most + ", got " + value);
        }
        return value;
    }
}
