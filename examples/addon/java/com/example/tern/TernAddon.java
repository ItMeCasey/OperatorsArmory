package com.example.tern;

import com.itmecasey.oa.api.Content;
import net.neoforged.fml.common.Mod; // core-bypass: the loader's own entry point

/** The whole of a test add-on: its content is in its resources, made by scripts/guns/addon.py from content.py. */
// core-bypass: the loader's own entry point
@Mod("oatest")
public final class TernAddon {
    public TernAddon() {
        Content.add("oatest", TernAddon.class);
    }
}
