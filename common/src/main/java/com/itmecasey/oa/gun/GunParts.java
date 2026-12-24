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
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/** The parts and sample builds that ship with the mod, and how a tree of parts is laid out. The models, icons and this data come from one script. */
public final class GunParts {
    private static final Map<String, GunPart> PARTS = new LinkedHashMap<>();
    private static final Map<String, PartTree> BUILDS = new LinkedHashMap<>();

    static {
        for (JsonElement id : read("gun_parts").getAsJsonArray("parts")) {
            String part = id.getAsString();
            PARTS.put(part, part(part, read("gun_part/" + part.substring(part.indexOf(':') + 1))));
        }
        read("gun_builds").getAsJsonObject("builds").entrySet().forEach(e -> BUILDS.put(e.getKey(), tree(e.getValue().getAsJsonObject())));
    }

    private GunParts() {
    }

    /** A part and where its seam is on the gun. {@code parent} is null for the root. */
    public record Placed(String part, float x, float y, float z, String parent, String socket) {
    }

    public static Map<String, GunPart> all() {
        return Collections.unmodifiableMap(PARTS);
    }

    public static Map<String, PartTree> builds() {
        return Collections.unmodifiableMap(BUILDS);
    }

    public static boolean fits(String part, String parent, String socket) {
        GunPart child = PARTS.get(part);
        GunPart on = PARTS.get(parent);
        return child != null && on != null && on.sockets().containsKey(socket) && child.slots().contains(on.sockets().get(socket).accepts());
    }

    /** Every part of the gun, the root first. A part that does not fit where the tree has it is left out, with what is mounted on it. */
    public static List<Placed> place(PartTree tree) {
        List<Placed> out = new ArrayList<>();
        place(tree, new Placed(tree.part(), 0, 0, 0, null, null), out::add);
        return out;
    }

    private static void place(PartTree tree, Placed at, Consumer<Placed> out) {
        out.accept(at);
        tree.parts().forEach((socket, child) -> {
            if (fits(child.part(), tree.part(), socket)) {
                GunPart.Socket s = PARTS.get(tree.part()).sockets().get(socket);
                place(child, new Placed(child.part(), at.x() + s.x(), at.y() + s.y(), at.z() + s.z(), tree.part(), socket), out);
            }
        });
    }

    private static GunPart part(String id, JsonObject json) {
        List<String> slots = new ArrayList<>();
        json.getAsJsonArray("slots").forEach(s -> slots.add(s.getAsString()));
        Map<String, GunPart.Socket> sockets = new LinkedHashMap<>();
        json.getAsJsonObject("sockets").entrySet().forEach(e -> {
            JsonObject socket = e.getValue().getAsJsonObject();
            var at = socket.getAsJsonArray("at");
            sockets.put(e.getKey(), new GunPart.Socket(at.get(0).getAsFloat(), at.get(1).getAsFloat(), at.get(2).getAsFloat(), socket.get("accepts").getAsString()));
        });
        return new GunPart(id, json.has("gun") ? json.get("gun").getAsString() : "", List.copyOf(slots), Collections.unmodifiableMap(sockets));
    }

    private static PartTree tree(JsonObject json) {
        Map<String, PartTree> parts = new LinkedHashMap<>();
        if (json.has("parts")) {
            json.getAsJsonObject("parts").entrySet().forEach(e -> parts.put(e.getKey(), tree(e.getValue().getAsJsonObject())));
        }
        return new PartTree(json.get("part").getAsString(), parts);
    }

    private static JsonObject read(String name) {
        String path = "/data/oa/" + name + ".json";
        try (InputStream in = GunParts.class.getResourceAsStream(path)) {
            if (in == null) {
                throw new IllegalStateException("Missing " + path);
            }
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
