package com.itmecasey.oa;

import net.minecraft.server.packs.repository.PackSource;

/** Which resource packs still load while a server blocks the players' own. */
public final class PackRules {
    private PackRules() {
    }

    /** Packs of the game, of the mods and of the server are kept. Everything a player adds goes, whichever folder or mod it comes from. */
    public static boolean allowed(String id, PackSource source, boolean required) {
        return required || source == PackSource.SERVER || source == PackSource.WORLD || id.startsWith("mod/")
                || id.equals("vanilla") || id.equals("mod_resources") || id.equals("programmer_art") || id.equals("high_contrast");
    }
}
