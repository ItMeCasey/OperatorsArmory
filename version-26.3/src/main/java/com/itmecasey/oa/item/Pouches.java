package com.itmecasey.oa.item;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.gun.Feed;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.Round;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.function.Predicate;
import java.util.stream.Stream;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemContainerContents;

/**
 * What is in the pouches on worn armor and in the pockets of rigs, backpacks and secure containers. Reloading looks in a rig and in pouches before it looks in
 * the inventory, so a place an item is taken from is one number: an inventory slot, or from {@link #FIRST} on a slot of a pouch.
 */
public final class Pouches {
    public static final int FIRST = 1000;
    /** The most slots one pouch can have. Pockets of a rig are counted in groups of at most this many, so they look like pouches to everything else. */
    public static final int MOST = 3;
    /** The number of the first place of {@link Carry}; the numbers before it are those of {@link ArmorItem#SLOTS}. */
    public static final int CARRIED = ArmorItem.SLOTS.size();
    /** The most slots a part can have for one kind of thing. */
    private static final int LIMIT = 108;

    /** What goes into a pocket. {@code tag}: what a part that is a pouch is marked with. {@code stat}: how many pockets of the kind a rig or bag has. */
    public enum Kind {
        MAGAZINES, ROUNDS, GRENADES, ANYTHING;

        final String tag = "holds_" + name().toLowerCase(Locale.ROOT);
        final String stat = "pocket_" + name().toLowerCase(Locale.ROOT);

        boolean takes(ItemStack stack) {
            GunPart part = GunParts.all().get(Rounds.id(stack));
            return switch (this) {
                case MAGAZINES -> part != null && part.capacity() > 0 && !Feed.loose(part);
                case ROUNDS -> Round.of(Rounds.id(stack)) != null;
                case GRENADES -> stack.getItem() instanceof GrenadeItem;
                case ANYTHING -> !holding(stack) && stack.getItem().canFitInsideContainerItems();
            };
        }
    }

    /** A pouch or a group of pockets, and where it is. {@code on}: a number in {@link ArmorItem#SLOTS}, or from {@link #CARRIED} on in {@link Carry#SLOTS}. {@code from}: its first slot in what the part holds. */
    public record Pouch(int on, List<String> path, GunPart part, Set<Kind> kinds, int from, int slots) {
    }

    /** One slot of a pouch. */
    public record Slot(Pouch pouch, int index) {
    }

    private Pouches() {
    }

    /** The pouches and pockets of something that is worn there. */
    public static List<Pouch> on(int on, ItemStack worn) {
        List<Pouch> out = new ArrayList<>();
        if (ArmorItem.isWorn(worn) || worn.getItem() instanceof CarryItem) {
            for (GunParts.Placed placed : GunParts.place(GunItem.tree(worn))) {
                GunPart part = GunParts.known(placed.part());
                int from = Math.min(MOST, (int) part.stat("pouch"));
                if (from > 0) {
                    Set<Kind> kinds = EnumSet.noneOf(Kind.class);
                    Stream.of(Kind.values()).filter(kind -> part.has(kind.tag)).forEach(kinds::add);
                    out.add(new Pouch(on, placed.path(), part, kinds, 0, from));
                }
                for (Kind kind : Kind.values()) {
                    int left = Math.min(LIMIT, (int) part.stat(kind.stat));
                    for (int groups = (left + MOST - 1) / MOST; groups > 0; groups--) { // four are two and two rather than three and one
                        int slots = (left + groups - 1) / groups;
                        out.add(new Pouch(on, placed.path(), part, EnumSet.of(kind), from, slots));
                        from += slots;
                        left -= slots;
                    }
                }
            }
        }
        return out;
    }

    /** What is worn at a place, as {@link Pouch#on} counts them. */
    public static ItemStack worn(Player player, int on) {
        return on < CARRIED ? player.getItemBySlot(ArmorItem.SLOTS.get(on)) : Carry.get(player, on - CARRIED);
    }

    /** What is quick to reach: a rig, and pouches and pockets on armor. Not a backpack or a secure container. */
    public static List<Pouch> all(Player player) {
        List<Pouch> out = new ArrayList<>(on(CARRIED + Carry.RIG, worn(player, CARRIED + Carry.RIG)));
        for (int i = 0; i < CARRIED; i++) {
            out.addAll(on(i, worn(player, i)));
        }
        return out;
    }

    private static List<Slot> slots(List<Pouch> pouches) {
        List<Slot> out = new ArrayList<>();
        for (Pouch pouch : pouches) {
            for (int i = 0; i < pouch.slots(); i++) {
                out.add(new Slot(pouch, i));
            }
        }
        return out;
    }

    /** Whether the item goes into this pouch. */
    public static boolean takes(Pouch pouch, ItemStack stack) {
        // every pocket takes anything; its kinds only say how many there are of it
        return Kind.ANYTHING.takes(stack) && (pouch.on() != CARRIED + Carry.SECURE || secure(stack));
    }

    private static boolean secure(ItemStack stack) {
        return !(stack.getItem() instanceof GunItem || stack.getItem() instanceof MeleeItem || stack.getItem() instanceof ArmorItem || stack.getItem() instanceof CarryItem || stack.is(Carry.NOT_SECURE));
    }

    /** Whether it is a bag, or armor with pouches, that has something in it. */
    public static boolean holding(ItemStack stack) {
        return on(0, stack).stream().anyMatch(pouch -> contents(stack, pouch).stream().anyMatch(s -> !s.isEmpty()));
    }

    /** Puts what fits into the pockets of {@code worn} and leaves the rest in the stack: first onto what is there already, then into empty ones. */
    static boolean insert(int on, ItemStack worn, ItemStack stack) {
        boolean any = false;
        for (boolean empty : new boolean[] {false, true}) {
            for (Slot slot : slots(on(on, worn))) {
                if (stack.isEmpty() || !takes(slot.pouch(), stack)) {
                    continue;
                }
                ItemStack there = contents(worn, slot.pouch()).get(slot.index());
                if (there.isEmpty() != empty || !empty && !ItemStack.isSameItemSameComponents(there, stack)) {
                    continue;
                }
                int count = Math.min(stack.getCount(), stack.getMaxStackSize() - there.getCount());
                if (count > 0) {
                    set(worn, slot.pouch(), slot.index(), stack.copyWithCount(there.getCount() + count));
                    stack.shrink(count);
                    any = true;
                }
            }
        }
        return any;
    }

    private static NonNullList<ItemStack> held(ItemStack worn, Pouch pouch) {
        ItemContainerContents held = ArmorItem.mark(worn, pouch.path(), DataComponents.CONTAINER);
        // a datapack can make a part smaller; what no longer has a pocket stays in it
        NonNullList<ItemStack> out = NonNullList.withSize(Math.max(pouch.from() + pouch.slots(), held == null ? 0 : held.size()), ItemStack.EMPTY);
        if (held != null) {
            held.copyInto(out);
        }
        return out;
    }

    /** Copies of what is in the slots of a pouch. */
    public static List<ItemStack> contents(ItemStack worn, Pouch pouch) {
        return held(worn, pouch).subList(pouch.from(), pouch.from() + pouch.slots());
    }

    public static void set(ItemStack worn, Pouch pouch, int index, ItemStack stack) {
        NonNullList<ItemStack> items = held(worn, pouch);
        items.set(pouch.from() + index, stack);
        ArmorItem.mark(worn, pouch.path(), DataComponents.CONTAINER, items.stream().allMatch(ItemStack::isEmpty) ? null : ItemContainerContents.fromItems(items));
    }

    /** The same on a player, where what is carried also has to be stored. */
    public static void set(Player player, Pouch pouch, int index, ItemStack stack) {
        if (pouch.on() < CARRIED) {
            set(worn(player, pouch.on()), pouch, index, stack);
        } else {
            ItemStack changed = worn(player, pouch.on()).copy();
            set(changed, pouch, index, stack);
            Carry.set(player, pouch.on() - CARRIED, changed);
        }
    }

    /** The first place in a pouch with something that is wanted, or -1. */
    public static int find(Player player, Predicate<ItemStack> wanted) {
        List<Slot> slots = slots(all(player));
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
        return slots(all(player)).size();
    }

    private static ItemStack get(Player player, Slot slot) {
        return contents(worn(player, slot.pouch().on()), slot.pouch()).get(slot.index());
    }

    /** A pouch gives a copy, so what is changed has to be put back with {@link #set}. */
    public static ItemStack get(Player player, int at) {
        if (at < FIRST) {
            return player.getInventory().getItem(at);
        }
        List<Slot> slots = slots(all(player));
        return at - FIRST < slots.size() ? get(player, slots.get(at - FIRST)) : ItemStack.EMPTY;
    }

    public static void set(Player player, int at, ItemStack stack) {
        if (at < FIRST) {
            player.getInventory().setItem(at, stack);
            return;
        }
        List<Slot> slots = slots(all(player));
        if (at - FIRST < slots.size()) {
            Slot slot = slots.get(at - FIRST);
            set(player, slot.pouch(), slot.index(), stack);
        }
    }
}
