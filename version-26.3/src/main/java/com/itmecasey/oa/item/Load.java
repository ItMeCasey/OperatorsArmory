package com.itmecasey.oa.item;

import com.itmecasey.oa.gun.Weights;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/** The weight of what a player has with them that is not the mod's own: every item that has one in {@link Weights}. */
public final class Load {
    /** Ticks between two looks into every pocket. */
    private static final int EVERY = 10;

    private record Known(long at, double kilograms) {
    }

    private static final Map<UUID, Known> KNOWN = new HashMap<>();

    private Load() {
    }

    public static void clear() {
        KNOWN.clear();
    }

    public static void leave(Player player) {
        KNOWN.remove(player.getUUID());
    }

    /** In kilograms, up to half a second old. */
    public static double weight(Player player) {
        if (Weights.all().isEmpty()) {
            return 0;
        }
        long now = player.level().getGameTime();
        Known known = KNOWN.get(player.getUUID());
        if (known == null || now < known.at() || now - known.at() >= EVERY) {
            known = new Known(now, count(player));
            KNOWN.put(player.getUUID(), known);
        }
        return known.kilograms();
    }

    private static double count(Player player) {
        double all = 0;
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            all += of(player.getInventory().getItem(i));
        }
        for (int i = 0; i < ArmorItem.SLOTS.size(); i++) {
            all += inside(i, player.getItemBySlot(ArmorItem.SLOTS.get(i)));
        }
        List<ItemStack> carried = Carry.all(player);
        for (int i = 0; i < carried.size(); i++) {
            all += of(carried.get(i)) + inside(Pouches.CARRIED + i, carried.get(i));
        }
        return all;
    }

    private static double inside(int on, ItemStack worn) {
        return worn.isEmpty() ? 0 : Pouches.on(on, worn).stream().flatMap(pouch -> Pouches.contents(worn, pouch).stream()).mapToDouble(Load::of).sum();
    }

    /** All of the stack. */
    public static double of(ItemStack stack) {
        return stack.isEmpty() ? 0 : (double) Weights.of(Rounds.id(stack)) * stack.getCount();
    }
}
