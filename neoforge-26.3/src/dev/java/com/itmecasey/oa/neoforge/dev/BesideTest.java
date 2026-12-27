package com.itmecasey.oa.neoforge.dev;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.bench.GearMenu;
import com.itmecasey.oa.item.Carry;
import java.util.function.BiConsumer;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.ContainerInput;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** A container beside the worn gear, for players without an inventory. */
final class BesideTest {
    private BesideTest() {
    }

    private static final class Chest extends SimpleContainer {
        boolean near = true;
        int open;

        Chest(int slots) {
            super(slots);
        }

        @Override
        public boolean stillValid(net.minecraft.world.entity.player.Player player) {
            return near;
        }

        @Override
        public void startOpen(net.minecraft.world.entity.ContainerUser user) {
            open++;
        }

        @Override
        public void stopOpen(net.minecraft.world.entity.ContainerUser user) {
            open--;
        }
    }

    private static Slot seen(GearMenu menu, int number) {
        return menu.slots.stream().filter(s -> s instanceof GearMenu.Seen seen && seen.isActive() && seen.number() == number).findFirst().orElse(null);
    }

    private static Slot hotbar(GearMenu menu, Inventory inventory, int number) {
        return menu.slots.stream().filter(s -> s.container == inventory && s.getContainerSlot() == number).findFirst().orElseThrow();
    }

    private static int carried(ServerPlayer player, Item item) {
        return player.getInventory().countItem(item) + com.itmecasey.oa.item.Pouches.on(com.itmecasey.oa.item.Pouches.CARRIED + Carry.BACK, Carry.get(player, Carry.BACK)).stream()
                .flatMap(p -> com.itmecasey.oa.item.Pouches.contents(Carry.get(player, Carry.BACK), p).stream()).filter(s -> s.is(item)).mapToInt(ItemStack::getCount).sum();
    }

    static void run(ServerPlayer player, BiConsumer<String, Boolean> check) {
        var locked = OaConfig.lockInventory;
        Inventory inventory = player.getInventory();
        inventory.clearContent();
        player.setGameMode(net.minecraft.world.level.GameType.SURVIVAL);
        Chest chest = new Chest(54);
        chest.setItem(0, new ItemStack(Items.BREAD, 5));
        chest.setItem(1, com.itmecasey.oa.GunItem.loaded(com.itmecasey.oa.gun.GunParts.builds().get("iw4")));
        chest.setItem(53, new ItemStack(Items.DIAMOND, 3));
        check.accept("with an inventory a chest is a chest", !GearMenu.shows(player, ChestMenu.sixRows(1, inventory, new Chest(54))));
        GearMenu alone = new GearMenu(1, inventory, true);
        check.accept("and the gear screen shows the inventory", alone.showsInventory() && hotbar(alone, inventory, 20).isActive());
        OaConfig.lockInventory = () -> true;
        check.accept("without one the gear screen has no slots for it", !alone.showsInventory() && !hotbar(alone, inventory, 20).isActive() && hotbar(alone, inventory, 3).isActive());
        inventory.setItem(20, new ItemStack(Items.STONE));
        check.accept("but what is still in there can be reached", alone.showsInventory());
        inventory.clearContent();
        Carry.set(player, Carry.BACK, new ItemStack(ModContent.items().get("day_pack")));

        ChestMenu inside = ChestMenu.sixRows(1, inventory, chest);
        check.accept("a chest opens beside the gear", GearMenu.shows(player, inside));
        GearMenu menu = new GearMenu(2, inventory, Component.literal("Chest"), inside, () -> 0, () -> 0, () -> 0);
        player.containerMenu = menu;
        check.accept("all 54 slots of it are there without scrolling", menu.size() == 54 && seen(menu, 53) != null && seen(menu, 53).getItem().is(Items.DIAMOND) && !menu.showsInventory());
        menu.quickMoveStack(player, seen(menu, 1).index);
        check.accept("a gun goes into the hand", com.itmecasey.oa.GunItem.isGun(inventory.getItem(0)) && chest.getItem(1).isEmpty());
        menu.quickMoveStack(player, seen(menu, 0).index);
        check.accept("bread goes into the pockets or backpack", (carried(player, Items.BREAD) == 5 || inventory.countItem(Items.BREAD) == 5) && chest.getItem(0).isEmpty());
        menu.clicked(seen(menu, 53).index, 0, ContainerInput.PICKUP, player);
        check.accept("a click takes from the chest", menu.getCarried().getCount() == 3 && chest.getItem(53).isEmpty());
        menu.clicked(seen(menu, 7).index, 1, ContainerInput.PICKUP, player);
        check.accept("and puts into it", menu.getCarried().getCount() == 2 && chest.getItem(7).getCount() == 1);
        menu.setCarried(ItemStack.EMPTY);
        inventory.setItem(4, new ItemStack(Items.DIAMOND, 6));
        menu.quickMoveStack(player, hotbar(menu, inventory, 4).index);
        check.accept("what is stored goes onto its kind first", chest.getItem(7).getCount() == 7 && inventory.getItem(4).isEmpty());
        ChestMenu own = inside;
        var counter = new net.minecraft.world.level.block.entity.ContainerOpenersCounter() {
            @Override
            protected void onOpen(net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
            }

            @Override
            protected void onClose(net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
            }

            @Override
            protected void openerCountChanged(net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos, net.minecraft.world.level.block.state.BlockState state, int before, int now) {
            }

            @Override
            public boolean isOwnContainer(net.minecraft.world.entity.player.Player who) {
                return who.containerMenu == own;
            }
        };
        check.accept("the chest still counts as open", player.hasContainerOpen(counter, net.minecraft.core.BlockPos.ZERO) && player.containerMenu == menu);
        check.accept("a menu that is not the game's own stays by itself", !GearMenu.shows(player, new ChestMenu(net.minecraft.world.inventory.MenuType.GENERIC_9x1, 1, inventory, new Chest(9), 1) {
        }));

        chest.near = false;
        check.accept("it closes when the chest is far away", !menu.stillValid(player));
        menu.removed(player);
        check.accept("and the chest is closed with it: " + chest.open, chest.open == 0);

        // things only come out, and some are not found yet
        Chest crate = new Chest(9);
        crate.setItem(0, new ItemStack(Items.APPLE, 2));
        int[] known = {1};
        var only = new ChestMenu(net.minecraft.world.inventory.MenuType.GENERIC_9x1, 1, inventory, crate, 1);
        menu = new GearMenu(3, inventory, Component.literal("Crate"), only, () -> known[0], () -> 3, () -> 40);
        crate.setItem(1, new ItemStack(Items.EMERALD, 4));
        menu.broadcastChanges();
        check.accept("hidden things cannot be taken", menu.hidden(1) && !seen(menu, 1).mayPickup(player) && menu.quickMoveStack(player, seen(menu, 1).index).isEmpty() && menu.percent() == 40);
        known[0] = 2;
        menu.broadcastChanges();
        menu.quickMoveStack(player, seen(menu, 1).index);
        check.accept("until they are found", carried(player, Items.EMERALD) == 4);

        // a stash that is larger than the screen
        Chest stash = new Chest(54);
        SimpleContainer more = new SimpleContainer(54);
        more.setItem(53, new ItemStack(Items.NETHER_STAR));
        ChestMenu large = ChestMenu.sixRows(1, inventory, new net.minecraft.world.CompoundContainer(stash, more) {
        });
        for (int i = 54; i < 108; i++) {
            Slot slot = new Slot(more, i - 54, 0, 0);
            slot.index = large.slots.size();
            large.slots.add(slot);
        }
        menu = new GearMenu(4, inventory, Component.literal("Stash"), large, () -> 0, () -> 0, () -> 0);
        menu.show(11);
        check.accept("the end of a large one is not seen at first", menu.size() == 108 && seen(menu, 107) == null);
        check.accept("nobody scrolls past the end", !menu.clickMenuButton(player, 22) && !menu.clickMenuButton(player, -1));
        check.accept("scrolled down it is", menu.clickMenuButton(player, 11) && seen(menu, 107) != null && seen(menu, 107).getItem().is(Items.NETHER_STAR) && seen(menu, 0) == null);
        menu.quickMoveStack(player, seen(menu, 107).index);
        check.accept("and can be taken", more.getItem(53).isEmpty() && carried(player, Items.NETHER_STAR) == 1);

        OaConfig.lockInventory = locked;
        player.containerMenu = player.inventoryMenu;
        Carry.set(player, Carry.BACK, ItemStack.EMPTY);
        inventory.clearContent();
    }
}
