package com.itmecasey.oa.api.client;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Lights that brighten the world on this client without placing anything. Anything holding one of the mod's gun lights or wearing its
 * headlamp is lit already. Another mod adds the lights of its own creatures here; it is asked for every entity near the player.
 */
public final class WorldLights {
    /**
     * A spot light out of {@code from} along {@code way}, or light all around when {@code way} is null. {@code range} is in blocks.
     * An infrared one only shows to a player with night vision.
     */
    public record Light(Vec3 from, @Nullable Vec3 way, float range, boolean infrared) {
    }

    private static final List<Function<Entity, @Nullable Light>> SOURCES = new ArrayList<>();

    private WorldLights() {
    }

    public static void register(Function<Entity, @Nullable Light> source) {
        SOURCES.add(source);
    }

    public static List<Function<Entity, @Nullable Light>> sources() {
        return SOURCES;
    }
}
