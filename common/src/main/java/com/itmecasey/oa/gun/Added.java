package com.itmecasey.oa.gun;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Content another mod adds. Its jar holds {@code data/<mod>/oa_content.json}, a list of ids under "parts", "rounds", "grenades" and "melee" and
 * build trees under "builds" and "armor", and one file for each id in {@code data/<mod>/gun_part}, {@code round}, {@code grenade} or {@code melee},
 * written like the mod's own. It goes in once, while the game starts, before anybody changes anything.
 */
public final class Added {
    /** The files of added content by folder and id, so that datapacks and scripts find them like the built-in ones. */
    static final Map<String, JsonObject> FILES = new ConcurrentHashMap<>();

    /** The ids that came in, to make items from. */
    public record Ids(List<String> parts, List<String> rounds, List<String> grenades, List<String> melee) {
    }

    private Added() {
    }

    /** Reads the content of {@code mod} from the jar {@code anchor} is in. */
    public static synchronized Ids add(String mod, Class<?> anchor) {
        if (mod.equals("oa")) {
            throw new IllegalArgumentException("oa is Operator's Armory's own");
        }
        JsonObject index = read(anchor, "/data/" + mod + "/oa_content.json");
        List<String> rounds = ids(mod, anchor, index, "rounds", "round");
        List<String> parts = ids(mod, anchor, index, "parts", "gun_part");
        List<String> grenades = ids(mod, anchor, index, "grenades", "grenade");
        List<String> melee = ids(mod, anchor, index, "melee", "melee");
        rounds.forEach(id -> Round.add(id, FILES.get("round/" + id)));
        parts.forEach(id -> GunParts.add(id, FILES.get("gun_part/" + id)));
        grenades.forEach(id -> Grenade.add(id, FILES.get("grenade/" + id)));
        melee.forEach(id -> Melee.add(id, FILES.get("melee/" + id)));
        if (index.has("builds")) {
            index.getAsJsonObject("builds").entrySet().forEach(e -> GunParts.addBuild(mod + "_" + e.getKey(), e.getValue().getAsJsonObject(), false));
        }
        if (index.has("armor")) {
            index.getAsJsonObject("armor").entrySet().forEach(e -> GunParts.addBuild(mod + "_" + e.getKey(), e.getValue().getAsJsonObject(), true));
        }
        return new Ids(parts, rounds, grenades, melee);
    }

    private static List<String> ids(String mod, Class<?> anchor, JsonObject index, String list, String folder) {
        List<String> ids = new ArrayList<>();
        for (JsonElement element : index.has(list) ? index.getAsJsonArray(list) : new JsonArray()) {
            String id = element.getAsString();
            if (!id.startsWith(mod + ":")) {
                throw new IllegalArgumentException(id + " is not " + mod + "'s to add");
            }
            FILES.put(folder + "/" + id, read(anchor, "/data/" + mod + "/" + folder + "/" + id.substring(mod.length() + 1) + ".json"));
            ids.add(id);
        }
        return ids;
    }

    private static JsonObject read(Class<?> anchor, String path) {
        try (InputStream in = anchor.getResourceAsStream(path)) {
            if (in == null) {
                throw new IllegalStateException("Missing " + path);
            }
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
