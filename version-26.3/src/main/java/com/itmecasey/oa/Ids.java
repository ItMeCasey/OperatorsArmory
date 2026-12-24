package com.itmecasey.oa;

import net.minecraft.resources.Identifier;

/** Names in the mod's namespace. Unlike {@link ModContent} this can be used before the registries are open. */
public final class Ids {
    private Ids() {
    }

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(ModInfo.ID, path);
    }
}
