package com.itmecasey.oa.item;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.Weights;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/** The weight of what a player has with them in inventory and pouches: guns (with attachments and ammo), armor, parts, magazines, ammo boxes, and item_weight entries. */
public final class Load {
    /** Ticks between two looks into every pocket. */
    private static final int EVERY = 10;
    private static final int INVENTORY_SLOTS = 36;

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

    /** In kilograms, up to half a second old. Excludes the equipped slots counted by Exertion/ArmorItem/Carry. */
    public static double weight(Player player) {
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
        int mainHand = player.getInventory().getSelectedSlot();
        int size = Math.min(INVENTORY_SLOTS, player.getInventory().getContainerSize());
        for (int i = 0; i < size; i++) {
            ItemStack stack = player.getInventory().getItem(i);
            if (stack.isEmpty()) {
                continue;
            }
            // Mainhand guns/armor are counted directly by Exertion.kilograms to avoid double-counting.
            if (i == mainHand && (GunItem.isGun(stack) || ArmorItem.isWorn(stack))) {
                continue;
            }
            all += of(stack);
        }
        for (int i = 0; i < ArmorItem.SLOTS.size(); i++) {
            all += inside(i, player.getItemBySlot(ArmorItem.SLOTS.get(i)));
        }
        List<ItemStack> carried = Carry.all(player);
        for (int i = 0; i < carried.size(); i++) {
            all += inside(Pouches.CARRIED + i, carried.get(i));
        }
        return all;
    }

    private static double inside(int on, ItemStack worn) {
        return worn.isEmpty() ? 0 : Pouches.on(on, worn).stream().flatMap(pouch -> Pouches.contents(worn, pouch).stream()).mapToDouble(Load::of).sum();
    }

    /** Weight of the rounds loaded inside a gun (magazine + chamber), scaled by weightScale. */
    public static double ammoWeight(ItemStack gun) {
        if (!GunItem.isGun(gun)) {
            return 0;
        }
        GunState state = GunItem.state(gun);
        double total = roundsSum(state.rounds());
        if (!state.chamber().isEmpty()) {
            total += Weights.of(state.chamber());
        }
        return total * OaConfig.weightScale.get();
    }

    private static double roundsSum(List<String> rounds) {
        double total = 0;
        for (String round : rounds) {
            total += Weights.of(round);
        }
        return total;
    }

    /** All of the stack, in kilograms, scaled by weightScale. */
    public static double of(ItemStack stack) {
        if (stack.isEmpty()) {
            return 0;
        }
        double scale = OaConfig.weightScale.get();
        double unit;
        if (GunItem.isGun(stack)) {
            GunState state = GunItem.state(stack);
            double ammo = roundsSum(state.rounds()) + (state.chamber().isEmpty() ? 0 : Weights.of(state.chamber()));
            unit = GunItem.stats(stack).weight() + ammo;
        } else if (ArmorItem.isWorn(stack)) {
            unit = ArmorItem.weight(GunItem.tree(stack));
        } else {
            String id = Rounds.id(stack);
            GunPart part = GunParts.all().get(id);
            unit = part != null && part.stat("weight") > 0 ? part.stat("weight") : Weights.of(id);
            List<String> rounds = stack.get(ModContent.ROUNDS);
            if (rounds != null && !rounds.isEmpty()) {
                unit += roundsSum(rounds);
            }
        }
        return unit * stack.getCount() * scale;
    }
}
