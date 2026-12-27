package com.itmecasey.oa.gun;

import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/**
 * Guards MC 26.3 resource integrity so no neoforge:obj model or item icon sheet can ever ship
 * with missing texture slots, missing particle keys, or missing model JSONs.
 */
class ObjAssetIntegrityTest {
    private static Path oaAssets() {
        Path direct = Path.of("../version-26.3/src/main/resources/assets/oa");
        if (Files.isDirectory(direct)) {
            return direct;
        }
        return Path.of("version-26.3/src/main/resources/assets/oa");
    }

    @Test
    void everyObjModelHasCompleteTexturesAndParticle() throws IOException {
        Path root = oaAssets();
        Path modelsDir = root.resolve("models");
        if (!Files.isDirectory(modelsDir)) {
            return;
        }
        Map<Path, Map<String, String>> mtlCache = new HashMap<>();
        List<String> errors = new ArrayList<>();
        try (Stream<Path> stream = Files.walk(modelsDir)) {
            for (Path p : stream.filter(f -> f.toString().endsWith(".json")).toList()) {
                JsonObject d;
                try {
                    JsonElement parsed = JsonParser.parseString(Files.readString(p));
                    if (!parsed.isJsonObject()) {
                        continue;
                    }
                    d = parsed.getAsJsonObject();
                } catch (Exception e) {
                    errors.add("Unreadable JSON: " + root.relativize(p) + " (" + e.getMessage() + ")");
                    continue;
                }
                if (!d.has("loader") || !"neoforge:obj".equals(d.get("loader").getAsString())) {
                    continue;
                }
                String rel = root.relativize(p).toString();
                if (!d.has("textures") || !d.get("textures").isJsonObject()) {
                    errors.add(rel + ": missing textures object");
                    continue;
                }
                JsonObject tex = d.getAsJsonObject("textures");
                if (!tex.has("particle")) {
                    errors.add(rel + ": missing particle texture slot");
                }
                for (Map.Entry<String, JsonElement> entry : tex.entrySet()) {
                    String val = entry.getValue().getAsString();
                    if (val.startsWith("oa:")) {
                        Path png = root.resolve("textures").resolve(val.substring(3) + ".png");
                        if (!Files.exists(png)) {
                            errors.add(rel + ": missing texture PNG " + val);
                        }
                    }
                }
                String objRef = d.has("model") ? d.get("model").getAsString() : "";
                if (!objRef.startsWith("oa:")) {
                    continue;
                }
                Path objPath = root.resolve(objRef.substring(3));
                if (!Files.exists(objPath)) {
                    errors.add(rel + ": missing OBJ " + objRef);
                    continue;
                }
                Path mtlPath = null;
                if (d.has("mtl_override") && d.get("mtl_override").getAsString().startsWith("oa:")) {
                    mtlPath = root.resolve(d.get("mtl_override").getAsString().substring(3));
                }
                Set<String> usedMtls = new HashSet<>();
                for (String line : Files.readAllLines(objPath)) {
                    String s = line.trim();
                    if (mtlPath == null && s.startsWith("mtllib ")) {
                        mtlPath = objPath.getParent().resolve(s.substring(7).trim());
                    } else if (s.startsWith("usemtl ")) {
                        usedMtls.add(s.substring(7).trim());
                    }
                }
                if (mtlPath == null || !Files.exists(mtlPath)) {
                    errors.add(rel + ": missing MTL file");
                    continue;
                }
                Map<String, String> mtlMap = mtlCache.computeIfAbsent(mtlPath, ObjAssetIntegrityTest::parseMtl);
                for (String m : usedMtls) {
                    String mapKd = mtlMap.get(m);
                    if (mapKd != null && !mapKd.startsWith("#")) {
                        if (!tex.has(mapKd) || !mapKd.equals(tex.get(mapKd).getAsString())) {
                            errors.add(rel + ": unmapped MTL texture " + mapKd + " (from usemtl " + m + ")");
                        }
                    }
                }
            }
        }
        assertTrue(errors.isEmpty(), "OBJ model texture integrity errors:\n" + String.join("\n", errors));
    }

    @Test
    void everyItemSheetReferenceHasAModelJson() throws IOException {
        Path root = oaAssets();
        Path itemsDir = root.resolve("items");
        if (!Files.isDirectory(itemsDir)) {
            return;
        }
        List<String> errors = new ArrayList<>();
        try (Stream<Path> stream = Files.walk(itemsDir)) {
            for (Path p : stream.filter(f -> f.toString().endsWith(".json")).toList()) {
                JsonObject d = JsonParser.parseString(Files.readString(p)).getAsJsonObject();
                if (!d.has("model") || !d.get("model").isJsonObject()) {
                    continue;
                }
                JsonObject model = d.getAsJsonObject("model");
                if (!model.has("alone") || !model.get("alone").isJsonArray()) {
                    continue;
                }
                for (JsonElement el : model.getAsJsonArray("alone")) {
                    if (!el.isJsonObject() || !el.getAsJsonObject().has("sheet")) {
                        continue;
                    }
                    String sheet = el.getAsJsonObject().get("sheet").getAsString();
                    if (sheet.startsWith("oa:")) {
                        Path modelJson = root.resolve("models").resolve(sheet.substring(3) + ".json");
                        if (!Files.exists(modelJson)) {
                            errors.add(root.relativize(p) + ": missing sheet model " + sheet);
                        } else {
                            JsonObject sd = JsonParser.parseString(Files.readString(modelJson)).getAsJsonObject();
                            if (!sd.has("elements") || !sd.get("elements").isJsonArray()) {
                                errors.add(root.relativize(p) + ": sheet model " + sheet + " has no elements[] array");
                            } else if (el.getAsJsonObject().has("sprites") && el.getAsJsonObject().get("sprites").isJsonObject()) {
                                int count = sd.getAsJsonArray("elements").size();
                                for (Map.Entry<String, JsonElement> sp : el.getAsJsonObject().getAsJsonObject("sprites").entrySet()) {
                                    for (JsonElement idxEl : sp.getValue().getAsJsonArray()) {
                                        int idx = idxEl.getAsInt();
                                        if (idx < 0 || idx >= count) {
                                            errors.add(root.relativize(p) + ": sprite index " + idx + " out of bounds (len=" + count + ") in " + sheet);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        assertTrue(errors.isEmpty(), "Missing item sheet models:\n" + String.join("\n", errors));
    }

    private static Map<String, String> parseMtl(Path mtlPath) {
        Map<String, String> out = new HashMap<>();
        try {
            String cur = null;
            for (String line : Files.readAllLines(mtlPath)) {
                String s = line.trim();
                if (s.startsWith("newmtl ")) {
                    cur = s.substring(7).trim();
                } else if (cur != null && s.startsWith("map_Kd ")) {
                    out.put(cur, s.substring(7).trim());
                }
            }
        } catch (IOException ignored) {
        }
        return out;
    }
}
