package com.itmecasey.oa.neoforge;

import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.OperatorsArmory;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus; // core-bypass: the item model event is on the mod bus
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;

@Mod(ModInfo.ID)
public final class NeoForgeEntry {
    public NeoForgeEntry(IEventBus bus) {
        OperatorsArmory.init();
        boolean client = FMLEnvironment.getDist() == Dist.CLIENT;
        if (client) {
            NeoForgeClient.init(bus);
        }
        if (System.getenv("MOD_SELFTEST") != null) {
            dev("SelfTest");
        }
        if (client && System.getenv("OA_TOUR") != null) {
            dev("Tour");
        }
    }

    /** The self test and the client tour only exist in builds made with -PdevTools. */
    private static void dev(String name) {
        try {
            Class.forName("com.itmecasey.oa.neoforge.dev." + name).getMethod("install").invoke(null);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(name + " is not in this build (run with -PdevTools)", e);
        }
    }
}
