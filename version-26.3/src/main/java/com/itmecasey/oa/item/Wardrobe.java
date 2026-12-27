package com.itmecasey.oa.item;

import com.itmecasey.oa.gun.GunPart;
import java.util.List;
import net.minecraft.core.NonNullList;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;

/** The clothing on a body. It is no equipment to the game: it has its own slots, protects from nothing and is only seen. */
public final class Wardrobe {
    public static final List<GunPart.Slot> SLOTS = List.of(GunPart.Slot.HAT, GunPart.Slot.EYES, GunPart.Slot.FACE, GunPart.Slot.TOP, GunPart.Slot.HANDS, GunPart.Slot.EARS);

    /** Where a loader keeps it: saved with the body and known to everybody who sees it. The list is empty or has one stack for each slot. */
    public interface Store {
        List<ItemStack> get(LivingEntity body);

        void set(LivingEntity body, List<ItemStack> worn);
    }

    private static Store store;

    private Wardrobe() {
    }

    public static void install(Store s) {
        store = s;
    }

    /** One stack for each slot. */
    public static List<ItemStack> all(LivingEntity body) {
        NonNullList<ItemStack> out = NonNullList.withSize(SLOTS.size(), ItemStack.EMPTY);
        List<ItemStack> worn = store.get(body);
        for (int i = 0; i < Math.min(out.size(), worn.size()); i++) {
            out.set(i, worn.get(i));
        }
        return out;
    }

    public static ItemStack get(LivingEntity body, int slot) {
        List<ItemStack> worn = store.get(body);
        return slot < worn.size() ? worn.get(slot) : ItemStack.EMPTY;
    }

    public static void set(LivingEntity body, int slot, ItemStack stack) {
        List<ItemStack> worn = all(body);
        worn.set(slot, stack);
        store.set(body, worn.stream().allMatch(ItemStack::isEmpty) ? List.of() : List.copyOf(worn));
    }

    /** Takes everything off. */
    public static List<ItemStack> clear(LivingEntity body) {
        List<ItemStack> worn = all(body).stream().filter(s -> !s.isEmpty()).toList();
        store.set(body, List.of());
        return worn;
    }
}
