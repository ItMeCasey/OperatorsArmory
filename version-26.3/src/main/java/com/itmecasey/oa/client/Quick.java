package com.itmecasey.oa.client;

import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.Melee;
import com.itmecasey.oa.item.Rounds;
import java.util.function.Predicate;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.player.Inventory;

/** One key takes a grenade or a melee weapon out of the hotbar, and puts it back. */
final class Quick {
    /** Ticks a throw is still seen before the other thing comes back. */
    private static final int SEEN = 6;

    /** The slot to go back to, or -1. */
    private static int back = -1;
    private static int taken = -1;
    private static int leaving;

    private Quick() {
    }

    static void reset() {
        back = taken = -1;
        leaving = 0;
    }

    static boolean isGrenade(String id) {
        return Grenade.of(id) != null;
    }

    static boolean isMelee(String id) {
        return Melee.of(id) != null;
    }

    static void press(Minecraft minecraft, Predicate<String> kind) {
        LocalPlayer player = minecraft.player;
        if (player == null || player.isSpectator()) {
            return;
        }
        Inventory inventory = player.getInventory();
        int now = inventory.getSelectedSlot();
        if (kind.test(Rounds.id(inventory.getItem(now)))) {
            if (back >= 0 && now == taken) {
                inventory.setSelectedSlot(back);
                reset();
            }
            return;
        }
        for (int i = 0; i < Inventory.getSelectionSize(); i++) {
            if (kind.test(Rounds.id(inventory.getItem(i)))) {
                // from a grenade to a knife still goes back to the gun
                back = back >= 0 && now == taken ? back : now;
                taken = i;
                leaving = 0;
                inventory.setSelectedSlot(i);
                return;
            }
        }
    }

    /** A grenade is on its way. */
    static void thrown() {
        leaving = back >= 0 ? SEEN : 0;
    }

    static void tick(Minecraft minecraft) {
        LocalPlayer player = minecraft.player;
        if (player == null || back < 0) {
            return;
        }
        if (player.getInventory().getSelectedSlot() != taken) {
            reset();
        } else if (leaving > 0 && --leaving == 0) {
            player.getInventory().setSelectedSlot(back);
            reset();
        }
    }
}
