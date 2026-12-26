package com.itmecasey.oa.compat;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** What Operator's Theater's skills give this mod, asked by name since it may not be there. */
public final class TheaterSkills {
    private static final Logger LOG = LoggerFactory.getLogger("oa");
    private static final String RELOAD = "armory.reload_time";
    /** Skills never make a reload shorter than a quarter of what it was. */
    private static final double MOST = .75;
    private static MethodHandle bonus;

    private TheaterSkills() {
    }

    /** Tells Theater what is carried out here, so that the skills with it are shown. */
    public static void init() {
        try {
            Class<?> theater = Class.forName("com.itmecasey.ot.api.Theater");
            MethodHandles.publicLookup().findStatic(theater, "provides", MethodType.methodType(void.class, String.class)).invoke(RELOAD);
            bonus = MethodHandles.publicLookup().findStatic(theater, "bonus", MethodType.methodType(double.class, MinecraftServer.class, UUID.class, String.class));
        } catch (ClassNotFoundException e) {
            // Theater is not installed
        } catch (Throwable e) {
            LOG.warn("This Operator's Theater has no skills to ask", e);
        }
    }

    /** The ticks of a reload after the player's skills. */
    public static int reload(MinecraftServer server, UUID player, int ticks) {
        if (bonus == null) {
            return ticks;
        }
        try {
            double share = Math.clamp((double) bonus.invokeExact(server, player, RELOAD), 0, MOST);
            return Math.max(1, (int) Math.round(ticks * (1 - share)));
        } catch (Throwable e) {
            LOG.warn("Could not ask Operator's Theater for a skill", e);
            bonus = null;
            return ticks;
        }
    }
}
