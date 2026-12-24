package com.itmecasey.oa.gun;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/** The colors and camouflage armor and clothing can have. */
public final class Patterns {
    /** Name to three colors as 0xRRGGBB, the second the darkest. A plain color is three times the same. */
    public static final Map<String, List<Integer>> ALL = read();
    public static final List<String> NAMES = List.copyOf(ALL.keySet());

    private Patterns() {
    }

    private static Map<String, List<Integer>> read() {
        Map<String, List<Integer>> out = new LinkedHashMap<>();
        try (Reader in = new InputStreamReader(Objects.requireNonNull(Patterns.class.getResourceAsStream("/data/oa/patterns.json")), StandardCharsets.UTF_8)) {
            for (JsonElement e : JsonParser.parseReader(in).getAsJsonObject().getAsJsonArray("patterns")) {
                JsonObject pattern = e.getAsJsonObject();
                out.put(pattern.get("name").getAsString(), pattern.getAsJsonArray("colors").asList().stream().map(JsonElement::getAsInt).toList());
            }
        } catch (java.io.IOException e) {
            throw new java.io.UncheckedIOException(e);
        }
        return Collections.unmodifiableMap(out);
    }
}
