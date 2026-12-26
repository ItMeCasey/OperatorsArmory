package com.itmecasey.oa.fire;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.OaConfig;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

/** The wind that pushes bullets: what another mod set for a level, else one that wanders and follows the weather. */
public final class Wind {
    /** Meters a second, and the compass bearing it blows from: 0 north, 90 east. */
    private record Set(double speed, double from) {
    }

    private static final Map<ServerLevel, Set> SET = new WeakHashMap<>();

    private Wind() {
    }

    public static void set(ServerLevel level, double speed, double from) {
        SET.put(level, new Set(speed, from));
    }

    public static void clear(ServerLevel level) {
        SET.remove(level);
    }

    /** Where the air goes now, in meters a second. Zero with wind turned off. */
    public static Vec3 at(ServerLevel level) {
        if (!OaConfig.wind.get()) {
            return Vec3.ZERO;
        }
        double t = level.getGameTime() / 20.0;
        Set set = SET.get(level);
        double speed;
        double from;
        if (set != null) {
            speed = set.speed();
            from = set.from();
        } else if (level.dimensionType().hasSkyLight()) {
            // slow swings: a new strength over minutes, a new quarter over many more
            double usual = level.isThundering() ? 10 : level.isRaining() ? 5 : 2;
            speed = usual * (1 + .6 * Math.sin(t / 97) * Math.sin(t / 241 + 1));
            from = 180 + 150 * Math.sin(t / 613) + 30 * Math.sin(t / 131);
        } else {
            return Vec3.ZERO;
        }
        double gust = 1 + .25 * Math.sin(t / 3.1) * Math.sin(t / 7.7);
        double blows = speed * gust * OaConfig.windStrength.get();
        // from the north means toward the south, which is +z
        return new Vec3(-Math.sin(Math.toRadians(from)) * blows, 0, Math.cos(Math.toRadians(from)) * blows);
    }

    public static void tick(MinecraftServer server) {
        for (ServerPlayer player : server.getPlayerList().getPlayers()) {
            if (player.tickCount % 10 == 0) {
                Vec3 wind = at(player.level());
                BarelyCorePayloads.sendToPlayer(player, new WindPayload((float) wind.x, (float) wind.z));
            }
        }
    }
}
