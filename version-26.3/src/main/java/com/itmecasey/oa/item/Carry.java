package com.itmecasey.oa.item;

import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import java.util.List;
import net.minecraft.core.NonNullList;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Prediction;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * The rig, the backpack and the secure container on a body, with what is in them. Only the server knows the contents: a client is told which rig and which
 * backpack to draw, and the wearer's own screen gets the rest through its menu.
 */
public final class Carry {
    public static final List<GunPart.Slot> SLOTS = List.of(GunPart.Slot.RIG, GunPart.Slot.BACK, GunPart.Slot.SECURE);
    public static final int RIG = 0;
    public static final int BACK = 1;
    public static final int SECURE = 2;
    /** What does not go into a secure container, besides the mod's own guns, armor and bags. */
    public static final TagKey<Item> NOT_SECURE = TagKey.create(Registries.ITEM, Ids.id("not_in_secure_containers"));
    /** The slots of the inventory between the hotbar and the armor. */
    private static final int HOTBAR = 9;
    private static final int LAST = 36;

    /** Where a loader keeps it. {@code get} and {@code set} are the whole stacks, saved with the body; {@code seen} is what others know of them. */
    public interface Store {
        List<ItemStack> get(LivingEntity body);

        List<ItemStack> seen(LivingEntity body);

        void set(LivingEntity body, List<ItemStack> worn, List<ItemStack> seen);
    }

    private static Store store;

    private Carry() {
    }

    public static void install(Store s) {
        store = s;
    }

    private static List<ItemStack> full(List<ItemStack> worn) {
        NonNullList<ItemStack> out = NonNullList.withSize(SLOTS.size(), ItemStack.EMPTY);
        for (int i = 0; i < Math.min(out.size(), worn.size()); i++) {
            out.set(i, worn.get(i));
        }
        return out;
    }

    /** One stack for each place, with contents on the server and without them on a client. */
    public static List<ItemStack> all(LivingEntity body) {
        return full(body.level().isClientSide() ? store.seen(body) : store.get(body));
    }

    /** What others see of it: the rig and the backpack, empty. */
    public static List<ItemStack> seen(LivingEntity body) {
        return full(store.seen(body));
    }

    /** What is changed in it has to be put back with {@link #set}. */
    public static ItemStack get(LivingEntity body, int place) {
        return all(body).get(place);
    }

    public static void set(LivingEntity body, int place, ItemStack stack) {
        List<ItemStack> worn = all(body);
        worn.set(place, stack);
        boolean none = worn.stream().allMatch(ItemStack::isEmpty);
        store.set(body, none ? List.of() : List.copyOf(worn), none ? List.of() : List.of(look(worn.get(RIG)), look(worn.get(BACK))));
    }

    private static ItemStack look(ItemStack stack) {
        if (stack.isEmpty()) {
            return ItemStack.EMPTY;
        }
        ItemStack out = new ItemStack(stack.getItem());
        String pattern = stack.get(ModContent.PATTERN);
        if (pattern != null) {
            out.set(ModContent.PATTERN, pattern);
        }
        return out;
    }

    /** Whether something can be worn there now. A rig goes only over a vest without pockets of its own. */
    public static boolean free(LivingEntity body, int place) {
        return place != RIG || Pouches.on(ArmorItem.SLOTS.indexOf(EquipmentSlot.CHEST), body.getItemBySlot(EquipmentSlot.CHEST)).isEmpty();
    }

    /** In kilograms, of the three as they are. */
    public static double weight(LivingEntity body) {
        return all(body).stream().filter(s -> !s.isEmpty()).mapToDouble(s -> GunParts.known(Rounds.id(s)).stat("weight")).sum();
    }

    /** A rig comes off when a vest with pockets takes its room. */
    public static void tick(Player player) {
        ItemStack rig = get(player, RIG);
        if (!rig.isEmpty() && !free(player, RIG)) {
            set(player, RIG, ItemStack.EMPTY);
            if (!player.getInventory().add(rig) && !rig.isEmpty()) {
                player.drop(rig, false, Prediction.SERVER_ONLY);
            }
        }
    }

    /** Puts what fits into the backpack and leaves the rest in the stack. True when anything went in. */
    public static boolean stow(Player player, ItemStack stack) {
        if (stack.isEmpty() || player.level().isClientSide()) {
            return false;
        }
        ItemStack bag = get(player, BACK).copy();
        int before = stack.getCount();
        if (Pouches.insert(BAG, bag, stack)) {
            set(player, BACK, bag);
        }
        return stack.getCount() < before;
    }

    /** The number {@link Pouches} has for the backpack. */
    private static final int BAG = Pouches.CARRIED + BACK;

    /** Whether the server's option keeps things out of this slot of the player's inventory. */
    public static boolean locked(Player player, int slot) {
        return slot >= HOTBAR && slot < LAST && locked(player);
    }

    public static boolean locked(Player player) {
        return OaConfig.lockInventory.get() && !player.hasInfiniteMaterials() && !player.isSpectator();
    }
}
