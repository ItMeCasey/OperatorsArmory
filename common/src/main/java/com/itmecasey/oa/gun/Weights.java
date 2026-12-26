package com.itmecasey.oa.gun;

import com.google.gson.JsonObject;
import java.util.LinkedHashMap;
import java.util.Map;

/** What one of an item weighs in kilograms, from {@code data/<namespace>/item_weight/<item>.json}: {@code {"weight": 0.3}}. */
public final class Weights {
    private static final float MOST = 1000;
    private static volatile Map<String, Float> all = Map.of();

    private Weights() {
    }

    public static Map<String, Float> all() {
        return all;
    }

    /** 0 for an item without a weight. Parts with their own positive weight stat keep that stat; others may use item_weight. */
    public static float of(String item) {
        GunPart part = GunParts.all().get(item);
        if (part != null && part.stat("weight") > 0) {
            return 0;
        }
        return all.getOrDefault(item, 0F);
    }

    /** Replaces every weight. What is wrong is left out and told, by item. */
    public static Map<String, String> change(Map<String, JsonObject> files) {
        Map<String, Float> next = new LinkedHashMap<>();
        Map<String, String> wrong = new LinkedHashMap<>();
        files.forEach((item, json) -> {
            try {
                if (!json.has("weight")) {
                    throw new IllegalArgumentException("weight is missing");
                }
                next.put(item, GunParts.number(json, "weight", 0, 0, MOST));
            } catch (RuntimeException e) {
                wrong.put(item, String.valueOf(e.getMessage()));
            }
        });
        all = Map.copyOf(next);
        return wrong;
    }
}
