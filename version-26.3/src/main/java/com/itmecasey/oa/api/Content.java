package com.itmecasey.oa.api;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Added;

/**
 * How another mod adds guns, parts, rounds, armor, grenades and melee weapons. Call {@link #add} once from the mod's constructor, with the mod
 * ordered after {@code oa} in its mods.toml. See docs/addons.md.
 */
public final class Content {
    private Content() {
    }

    /**
     * Reads {@code data/<mod>/oa_content.json} and its files from the jar {@code anchor} is in, and registers an item for everything in it under
     * the mod's own namespace. They are in the mod's creative tab, the workbench and the scripting reads like the built-in ones.
     */
    public static void add(String mod, Class<?> anchor) {
        ModContent.added(mod, Added.add(mod, anchor));
    }

    /**
     * The sound of something added: {@code shot_<gun>} for a new gun's shot and {@code suppressed_<caliber>} for a new caliber's suppressed one
     * (the caliber in lower case with _ for everything else). Without one it sounds like the IW-4. The add-on registers the sound event itself.
     */
    public static void sound(String name, net.minecraft.sounds.SoundEvent sound) {
        ModContent.addSound(name, sound);
    }
}
