package com.itmecasey.oa.client;

import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** The items on a recipe page, two recipes of nine and a result each, as slots, so recipe viewers treat them like any other item. Client only, never synced. */
final class GuideMenu extends AbstractContainerMenu {
    static final int EACH = 10;
    final SimpleContainer shown = new SimpleContainer(EACH * 2);

    GuideMenu() {
        super(null, -1);
        for (int i = 0; i < EACH * 2; i++) {
            int n = i % EACH;
            addSlot(new Slot(shown, i, GuideScreen.slotX(n) + 1, GuideScreen.slotY(i / EACH, n) + 1) {
                @Override
                public boolean isActive() {
                    return hasItem();
                }

                @Override
                public boolean mayPickup(Player player) {
                    return false;
                }

                @Override
                public boolean mayPlace(ItemStack stack) {
                    return false;
                }
            });
        }
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean stillValid(Player player) {
        return true;
    }
}
