package com.itmecasey.oa.neoforge.dev;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.barelycore.api.event.BarelyCoreEvents;
import io.netty.buffer.Unpooled;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.NbtOps;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** Headless self test: runs on a real server at startup, prints SELFTEST lines and stops the server. Add a check per feature. */
public final class SelfTest {
    private static int failures;

    private SelfTest() {
    }

    public static void install() {
        BarelyCoreEvents.serverStarted(SelfTest::run);
    }

    private static void check(String name, boolean ok) {
        if (!ok) {
            failures++;
        }
        System.out.println("SELFTEST " + (ok ? "PASS " : "FAIL ") + name);
    }

    private static void run(MinecraftServer server) {
        failures = 0;
        try {
            check("server started with " + ModInfo.ID + " loaded", server.overworld() != null);
            for (var part : GunParts.all().keySet()) {
                var item = BuiltInRegistries.ITEM.getValue(Identifier.parse(part));
                check(part + " is an item", item != Items.AIR && !new ItemStack(item).getHoverName().getString().contains("item.oa."));
            }
            var ops = server.registryAccess().createSerializationContext(NbtOps.INSTANCE);
            for (var build : GunParts.builds().entrySet()) {
                ItemStack gun = GunItem.stack(build.getValue());
                check(build.getKey() + " keeps its parts", GunItem.tree(gun).equals(build.getValue()));
                check(build.getKey() + " is named as a gun", gun.getHoverName().getContents().toString().contains("gun.oa."));
                var saved = ItemStack.CODEC.encodeStart(ops, gun).getOrThrow();
                check(build.getKey() + " survives saving", ItemStack.matches(gun, ItemStack.CODEC.parse(ops, saved).getOrThrow()));
                var buffer = new RegistryFriendlyByteBuf(Unpooled.buffer(), server.registryAccess());
                ItemStack.STREAM_CODEC.encode(buffer, gun);
                check(build.getKey() + " survives the network", ItemStack.matches(gun, ItemStack.STREAM_CODEC.decode(buffer)));
            }
        } catch (Throwable t) {
            t.printStackTrace();
            check("self test threw " + t, false);
        }
        System.out.println("SELFTEST DONE failures=" + failures);
        server.halt(false);
    }
}
