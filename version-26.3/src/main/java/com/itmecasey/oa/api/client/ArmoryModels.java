package com.itmecasey.oa.api.client;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.resources.Identifier;

/**
 * Parts another mod adds that go on guns or armor it did not make. An item definition of type {@code oa:assembled} lists the models of the parts it
 * can show; a part named here is shown on every one of them. Call it from the mod's client constructor.
 */
public final class ArmoryModels {
    /** A part's model and where its seam is in it, as in an item definition. */
    public record Part(Identifier model, float x, float y, float z) {
    }

    private static final Map<String, Part> PARTS = new ConcurrentHashMap<>();

    private ArmoryModels() {
    }

    public static void part(String id, Identifier model, float x, float y, float z) {
        PARTS.put(id, new Part(model, x, y, z));
    }

    public static Map<String, Part> parts() {
        return PARTS;
    }
}
