package com.itmecasey.oa.fire;

import com.itmecasey.arceffects.api.ArcScripts;
import java.util.Map;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

/** Plays the effects in data/oa/arceffects, which datapacks can change or switch off. */
final class Effects {
    private Effects() {
    }

    static void play(ServerLevel level, String name, Vec3 at) {
        play(level, name, at, Map.of());
    }

    static void play(ServerLevel level, String name, Vec3 at, Map<String, ?> changes) {
        String id = "oa:" + name;
        if (ArcScripts.hasEffect(id)) {
            ArcScripts.play(level, id, at, null, null, changes);
        }
    }
}
