package com.itmecasey.oa.neoforge.dev;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.bench.GunsmithRef;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlock;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlockEntity;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.barelycore.api.event.BarelyCoreEvents;
import io.netty.buffer.Unpooled;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.NbtOps;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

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

    private static ItemStack item(String name, int count) {
        return new ItemStack(ModContent.items().get(name), count);
    }

    private static int spot(ItemStack gun, String... path) {
        return GunBuild.spots(GunItem.tree(gun)).stream().map(GunBuild.Spot::path).toList().indexOf(List.of(path));
    }

    /** Every loose part and every part on a gun, by name. */
    private static List<String> everything(FakePlayer player, ItemStack gun) {
        List<String> out = new ArrayList<>();
        if (!gun.isEmpty()) {
            GunParts.place(GunItem.tree(gun)).forEach(p -> out.add(p.part()));
        }
        for (int i = 0; i < 36; i++) {
            ItemStack stack = player.getInventory().getItem(i);
            if (stack == gun || stack.isEmpty()) {
                continue;
            }
            for (int n = 0; n < stack.getCount(); n++) {
                out.add(BuiltInRegistries.ITEM.getKey(stack.getItem()).toString());
            }
        }
        return out.stream().sorted().toList();
    }

    private static GunsmithWorkbenchBlockEntity place(MinecraftServer server, BlockPos pos, Direction facing) {
        var level = server.overworld();
        var state = ModContent.BENCH.defaultBlockState().setValue(GunsmithWorkbenchBlock.FACING, facing);
        level.setBlockAndUpdate(pos, state);
        ModContent.BENCH.setPlacedBy(level, pos, state, null, ItemStack.EMPTY);
        return (GunsmithWorkbenchBlockEntity) level.getBlockEntity(pos);
    }

    private static void bench(MinecraftServer server) {
        var level = server.overworld();
        BlockPos pos = new BlockPos(4, 200, 4);
        level.getChunk(pos);
        FakePlayer player = FakePlayerFactory.getMinecraft(level);
        player.setPos(4.5, 200, 2.5);
        List<ItemStack> dropped = new ArrayList<>();
        NeoForge.EVENT_BUS.addListener(EntityJoinLevelEvent.class, event -> {
            if (event.getEntity() instanceof net.minecraft.world.entity.item.ItemEntity entity) {
                dropped.add(entity.getItem().copy());
            }
        });
        ItemStack rifle = GunItem.stack(GunParts.builds().get("iw4"));

        for (Direction facing : Direction.Plane.HORIZONTAL) {
            for (boolean right : new boolean[] {false, true}) {
                GunsmithWorkbenchBlockEntity bench = place(server, pos, facing);
                BlockPos other = pos.relative(facing.getCounterClockWise());
                String name = "bench facing " + facing + " broken at the " + (right ? "right" : "left");
                check(name + " has two halves", level.getBlockState(other).is(ModContent.BENCH) && level.getBlockEntity(other) == null);
                bench.container().setItem(0, rifle.copy());
                dropped.clear();
                level.destroyBlock(right ? other : pos, true);
                check(name + " is gone", level.getBlockState(pos).isAir() && level.getBlockState(other).isAir());
                check(name + " drops itself once and its gun", dropped.size() == 2 && dropped.stream().filter(s -> s.is(ModContent.BENCH.asItem())).count() == 1
                        && dropped.stream().filter(s -> ItemStack.matches(s, rifle)).count() == 1);
            }
        }
        check("the bench has a recipe", server.getRecipeManager().getRecipes().stream().anyMatch(r -> r.id().identifier().equals(ModContent.id("gunsmith_workbench"))));

        GunsmithWorkbenchBlockEntity bench = place(server, pos, Direction.NORTH);
        player.getInventory().clearContent();
        GunsmithMenu menu = new GunsmithMenu(1, player.getInventory(), new GunsmithRef(Optional.of(pos), -1));
        player.getInventory().setItem(0, rifle.copy());
        player.getInventory().setItem(10, item("iw4_barrel_long", 2));
        player.getInventory().setItem(11, item("zk47_magazine", 1));
        player.getInventory().setItem(12, item("rear_sight", 1));
        player.getInventory().setItem(13, item("scope", 1));
        check("the bench stays open next to it", menu.stillValid(player));
        for (int i = 1; i < menu.slots.size(); i++) {
            if (menu.slots.get(i).getItem().getItem() instanceof GunItem) {
                menu.quickMoveStack(player, i);
            }
        }
        check("shift-click puts the gun on the bench", ItemStack.matches(bench.gun(), rifle) && player.getInventory().getItem(0).isEmpty());
        List<String> before = everything(player, bench.gun());
        check("a barrel goes on", menu.clickMenuButton(player, GunsmithMenu.mountButton(spot(bench.gun(), "upper", "barrel"), 10)));
        check("and is on the gun", GunBuild.at(GunItem.tree(bench.gun()), List.of("upper", "barrel")).part().equals("oa:iw4_barrel_long"));
        check("one was used", player.getInventory().getItem(10).getCount() == 1);
        check("no part was lost or made", everything(player, bench.gun()).equals(before));
        check("another gun's magazine is refused", !menu.clickMenuButton(player, GunsmithMenu.mountButton(spot(bench.gun(), "mag"), 11)));
        check("an empty slot is refused", !menu.clickMenuButton(player, GunsmithMenu.mountButton(spot(bench.gun(), "mag"), 30)));
        check("numbers out of range are refused", !menu.clickMenuButton(player, GunsmithMenu.mountButton(0x1FFF, 10)) && !menu.clickMenuButton(player, GunsmithMenu.mountButton(0, 255))
                && !menu.clickMenuButton(player, -1) && !menu.clickMenuButton(player, Integer.MAX_VALUE) && !menu.clickMenuButton(player, 0));
        menu.clickMenuButton(player, GunsmithMenu.mountButton(spot(bench.gun(), "upper", "top@4"), 13));
        check("a scope goes on the rail", GunBuild.at(GunItem.tree(bench.gun()), List.of("upper", "top@4")).part().equals("oa:scope"));
        check("a sight is refused where the scope is", !menu.clickMenuButton(player, GunsmithMenu.mountButton(spot(bench.gun(), "upper", "top@8"), 12)));
        check("the scope moves forward", menu.clickMenuButton(player, GunsmithMenu.moveButton(spot(bench.gun(), "upper", "top@4"), spot(bench.gun(), "upper", "top@3")))
                && GunBuild.at(GunItem.tree(bench.gun()), List.of("upper", "top@3")).part().equals("oa:scope"));
        check("a move to nowhere is refused", !menu.clickMenuButton(player, GunsmithMenu.moveButton(spot(bench.gun(), "upper", "top@3"), 8000))
                && !menu.clickMenuButton(player, GunsmithMenu.moveButton(spot(bench.gun(), "upper", "top@3"), spot(bench.gun(), "mag"))));
        check("then the sight fits behind it", menu.clickMenuButton(player, GunsmithMenu.mountButton(spot(bench.gun(), "upper", "top@10"), 12)));
        check("moving parts loses nothing", everything(player, bench.gun()).equals(before));
        check("the upper comes off", menu.clickMenuButton(player, GunsmithMenu.unmountButton(spot(bench.gun(), "upper"))));
        check("and everything on it is returned", everything(player, bench.gun()).equals(before));
        var saved = bench.saveWithFullMetadata(server.registryAccess());
        check("the bench keeps its gun when saved", BlockEntity.loadStatic(pos, bench.getBlockState(), saved, server.registryAccess()) instanceof GunsmithWorkbenchBlockEntity loaded
                && ItemStack.matches(loaded.gun(), bench.gun()));
        while (!GunItem.tree(bench.gun()).parts().isEmpty()) {
            menu.clickMenuButton(player, GunsmithMenu.unmountButton(spot(bench.gun(), GunItem.tree(bench.gun()).parts().keySet().iterator().next())));
        }
        check("a stripped gun is a plain receiver", ItemStack.matches(bench.gun(), item("iw4_lower", 1)));
        check("and all its parts are still there", everything(player, bench.gun()).equals(before));
        dropped.clear();
        for (int i = 0; i < 36; i++) {
            player.getInventory().setItem(i, new ItemStack(Items.DIRT, 64));
        }
        bench.container().setItem(0, rifle.copy());
        menu.clickMenuButton(player, GunsmithMenu.unmountButton(spot(bench.gun(), "mag")));
        check("with a full inventory the part is dropped", dropped.stream().anyMatch(s -> s.is(ModContent.items().get("iw4_magazine"))));
        player.setPos(40, 200, 4);
        check("the bench closes from far away", !menu.stillValid(player));
        player.setPos(4.5, 200, 2.5);
        level.destroyBlock(pos, false);
        check("the bench closes when it is broken", !menu.stillValid(player));

        player.getInventory().clearContent();
        player.getInventory().setSelectedSlot(2);
        player.getInventory().setItem(2, rifle.copy());
        player.getInventory().setItem(10, item("iw4_barrel_long", 1));
        GunsmithMenu strip = new GunsmithMenu(1, player.getInventory(), new GunsmithRef(Optional.empty(), 2));
        ItemStack held = player.getInventory().getItem(2);
        check("field strip does not touch the barrel", !strip.clickMenuButton(player, GunsmithMenu.mountButton(spot(held, "upper", "barrel"), 10))
                && !strip.clickMenuButton(player, GunsmithMenu.unmountButton(spot(held, "upper"))));
        List<String> all = everything(player, held);
        for (List<String> path : List.of(List.of("mag"), List.of("upper", "top@4"), List.of("upper", "barrel", "muzzle"))) {
            held = player.getInventory().getItem(2);
            check("field strip takes off " + path, strip.clickMenuButton(player, GunsmithMenu.unmountButton(spot(held, path.toArray(String[]::new)))));
        }
        held = player.getInventory().getItem(2);
        check("field strip moves the laser", strip.clickMenuButton(player, GunsmithMenu.moveButton(spot(held, "upper", "handguard", "top@2"), spot(held, "upper", "handguard", "top@5"))));
        held = player.getInventory().getItem(2);
        check("field strip loses nothing", everything(player, held).equals(all));
        check("the gun in the hand is locked", strip.slots.stream().filter(s -> s.getItem().getItem() instanceof GunItem).noneMatch(s -> s.mayPickup(player)));
        check("field strip stays open with the gun", strip.stillValid(player));
        player.getInventory().setItem(2, ItemStack.EMPTY);
        check("and closes without it", !strip.stillValid(player));
        player.getInventory().clearContent();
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
            bench(server);
            BesideTest.run(FakePlayerFactory.getMinecraft(server.overworld()), SelfTest::check);
            new FireTest(server, SelfTest::check).run();
        } catch (Throwable t) {
            t.printStackTrace();
            check("self test threw " + t, false);
        }
        System.out.println("SELFTEST DONE failures=" + failures);
        server.halt(false);
    }
}
