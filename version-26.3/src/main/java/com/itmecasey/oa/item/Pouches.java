package com.itmecasey.oa.item;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.gun.Feed;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.Round;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemContainerContents;

/**
 * What is in the pouches on worn armor. Reloading looks there before it looks in the inventory, so a place an item is taken from is one number:
 * an inventory slot, or from {@link #FIRST} on a slot of a pouch.
 */
public final class Pouches {
    public static final int FIRST = 1000;
    /** The most slots one pouch can have. */
    public static final int MOST = 3;

    /** A pouch and where it is mounted. */
    public record Pouch(EquipmentSlot on, List<String> path, GunPart part, int slots) {
    }

    /** One slot of a pouch. */
    public record Slot(Pouch pouch, int index) {
    }

    private Pouches() {
    }

    public static List<Pouch> on(EquipmentSlot slot, ItemStack worn) {
        List<Pouch> out = new ArrayList<>();
        if (ArmorItem.isWorn(worn)) {
            for (GunParts.Placed placed : GunParts.place(GunItem.tree(worn))) {
                GunPart part = GunParts.known(placed.part());
                int slots = Math.min(MOST, (int) part.stat("pouch"));
                if (slots > 0) {
                    out.add(new Pouch(slot, placed.path(), part, slots));
                }
            }
        }
        return out;
    }

    public static List<Pouch> all(Player player) {
        List<Pouch> out = new ArrayList<>();
        for (EquipmentSlot slot : ArmorItem.SLOTS) {
            out.addAll(on(slot, player.getItemBySlot(slot)));
        }
        return out;
    }

    private static List<Slot> slots(Player player) {
        List<Slot> out = new ArrayList<>();
        for (Pouch pouch : all(player)) {
            for (int i = 0; i < pouch.slots(); i++) {
                out.add(new Slot(pouch, i));
            }
        }
        return out;
    }

    /** Whether this kind of pouch is made for the item. */
    public static boolean takes(GunPart pouch, ItemStack stack) {
        String id = Rounds.id(stack);
        GunPart part = GunParts.all().get(id);
        return pouch.has("holds_magazines") && part != null && part.capacity() > 0 && !Feed.loose(part)
                || pouch.has("holds_rounds") && Round.of(id) != null
                || pouch.has("holds_grenades") && stack.getItem() instanceof GrenadeItem;
    }

    public static NonNullList<ItemStack> contents(ItemStack worn, Pouch pouch) {
        NonNullList<ItemStack> out = NonNullList.withSize(pouch.slots(), ItemStack.EMPTY);
        ItemContainerContents held = ArmorItem.mark(worn, pouch.path(), DataComponents.CONTAINER);
        if (held != null) {
            held.copyInto(out);
        }
        return out;
    }

    public static void set(ItemStack worn, Pouch pouch, int index, ItemStack stack) {
        NonNullList<ItemStack> items = contents(worn, pouch);
        items.set(index, stack);
        ArmorItem.mark(worn, pouch.path(), DataComponents.CONTAINER, items.stream().allMatch(ItemStack::isEmpty) ? null : ItemContainerContents.fromItems(items));
    }

    /** The first place in a pouch with something that is wanted, or -1. */
    public static int find(Player player, Predicate<ItemStack> wanted) {
        List<Slot> slots = slots(player);
        for (int i = 0; i < slots.size(); i++) {
            ItemStack stack = get(player, slots.get(i));
            if (!stack.isEmpty() && wanted.test(stack)) {
                return FIRST + i;
            }
        }
        return -1;
    }

    /** Every place in a pouch, for {@link #get} and {@link #set}. */
    public static int count(Player player) {
        return slots(player).size();
    }

    private static ItemStack get(Player player, Slot slot) {
        return contents(player.getItemBySlot(slot.pouch().on()), slot.pouch()).get(slot.index());
    }

    /** A pouch gives a copy, so what is changed has to be put back with {@link #set}. */
    public static ItemStack get(Player player, int at) {
        if (at < FIRST) {
            return player.getInventory().getItem(at);
        }
        List<Slot> slots = slots(player);
        return at - FIRST < slots.size() ? get(player, slots.get(at - FIRST)) : ItemStack.EMPTY;
    }

    public static void set(Player player, int at, ItemStack stack) {
        if (at < FIRST) {
            player.getInventory().setItem(at, stack);
            return;
        }
        List<Slot> slots = slots(player);
        if (at - FIRST < slots.size()) {
            Slot slot = slots.get(at - FIRST);
            set(player.getItemBySlot(slot.pouch().on()), slot.pouch(), slot.index(), stack);
        }
    }
}
