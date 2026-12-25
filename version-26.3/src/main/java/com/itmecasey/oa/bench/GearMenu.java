package com.itmecasey.oa.bench;

import com.itmecasey.barelycore.api.menu.BarelyCoreMenu;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.CarryItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Magazines;
import com.itmecasey.oa.item.Pouches;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.item.Wardrobe;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ArmorSlot;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** What the player wears: the armor, the plates in the vest, the pouches on it, and the rig, backpack and secure container with what is in them. */
public class GearMenu extends AbstractContainerMenu {
    public static BarelyCoreMenu<GearMenu, Boolean> TYPE;
    public static final int PLATES = 3;
    public static final int POUCHES = 6;
    public static final int ARMOR_X = 9;
    public static final int TOP = 21;
    public static final int CLOTHES_X = 84;
    public static final int PLATE_X = 110;
    public static final int POUCH_X = 136;
    public static final int SLOTS_Y = 32;
    /** Where what is carried is worn, under the picture of the player. */
    public static final int CARRY_X = 28;
    public static final int CARRY_Y = 95;
    public static final int BAG = 36;
    public static final int SAFE = 6;
    public static final int BAG_X = 252;
    public static final int SAFE_Y = 124;
    public static final int INVENTORY_X = 44;
    public static final int INVENTORY_Y = 116;
    private static final int ARMOR = 4;
    private static final int HELD = PLATES + POUCHES * Pouches.MOST;
    private static final int CARRIED = HELD + Wardrobe.SLOTS.size();
    private static final int IN_BAG = CARRIED + Carry.SLOTS.size();
    private static final int IN_SAFE = IN_BAG + BAG;
    private static final int OWN = ARMOR + IN_SAFE + SAFE;
    private static final Identifier[] EMPTY = {InventoryMenu.EMPTY_ARMOR_SLOT_HELMET, InventoryMenu.EMPTY_ARMOR_SLOT_CHESTPLATE, InventoryMenu.EMPTY_ARMOR_SLOT_LEGGINGS, InventoryMenu.EMPTY_ARMOR_SLOT_BOOTS};

    private final Inventory inventory;
    private final Player player;
    private final Container worn;

    /**
     * The plates, pouches and clothing as slots. Everything is read from what is worn each time and written back at once: a reload can take from a pouch
     * while this is open, and nothing may be there twice.
     */
    private final class Live extends SimpleContainer {
        private final ItemStack[] last = new ItemStack[OWN - ARMOR];
        /** What each slot of a bag was read from. It never changes, so as long as it is still there nothing has to be read again. */
        private final Object[] from = new Object[OWN - ARMOR];

        Live() {
            super(OWN - ARMOR);
            java.util.Arrays.fill(last, ItemStack.EMPTY);
        }

        @Override
        public ItemStack getItem(int slot) {
            if (slot >= IN_BAG) {
                Object held = Carry.get(player, slot < IN_SAFE ? Carry.BACK : Carry.SECURE).get(DataComponents.CONTAINER);
                if (held != null && held == from[slot]) {
                    return super.getItem(slot);
                }
                from[slot] = held;
            }
            ItemStack now = read(slot);
            if (!ItemStack.matches(now, last[slot])) {
                last[slot] = now.copy();
                getItems().set(slot, now);
            }
            return super.getItem(slot);
        }

        @Override
        public ItemStack removeItem(int slot, int count) {
            getItem(slot);
            return super.removeItem(slot, count);
        }

        @Override
        public void setChanged() {
            for (int i = 0; i < last.length; i++) {
                ItemStack now = getItems().get(i);
                if (!ItemStack.matches(now, last[i])) {
                    last[i] = now.copy();
                    write(i, now.copy());
                }
            }
            super.setChanged();
        }
    }

    public GearMenu(int id, Inventory inventory, boolean server) {
        super(TYPE.type(), id);
        this.inventory = inventory;
        this.player = inventory.player;
        for (int i = 0; i < ARMOR; i++) {
            addSlot(new ArmorSlot(inventory, player, ArmorItem.SLOTS.get(i), 39 - i, ARMOR_X, TOP + i * 18, EMPTY[i]));
        }
        worn = player.level().isClientSide() ? new SimpleContainer(OWN - ARMOR) : new Live();
        for (int i = 0; i < PLATES; i++) {
            addSlot(new Own(worn, i, PLATE_X, SLOTS_Y + i * 18));
        }
        for (int i = 0; i < POUCHES * Pouches.MOST; i++) {
            addSlot(new Own(worn, PLATES + i, POUCH_X + i / Pouches.MOST * 18, SLOTS_Y + 18 + i % Pouches.MOST * 18));
        }
        for (int i = 0; i < Wardrobe.SLOTS.size(); i++) {
            addSlot(new Own(worn, HELD + i, CLOTHES_X, TOP + i * 18));
        }
        for (int i = 0; i < Carry.SLOTS.size(); i++) {
            addSlot(new Own(worn, CARRIED + i, CARRY_X + i * 18, CARRY_Y));
        }
        for (int i = 0; i < BAG; i++) {
            addSlot(new Own(worn, IN_BAG + i, BAG_X + i % 9 * 18, SLOTS_Y + i / 9 * 18));
        }
        for (int i = 0; i < SAFE; i++) {
            addSlot(new Own(worn, IN_SAFE + i, BAG_X + i * 18, SAFE_Y));
        }
        for (int i = 0; i < 36; i++) {
            addSlot(new Slot(inventory, (i + 9) % 36, INVENTORY_X + i % 9 * 18, INVENTORY_Y + i / 9 * 18 + (i < 27 ? 0 : 4)));
        }
    }

    public final class Own extends Slot {
        Own(Container container, int slot, int x, int y) {
            super(container, slot, x, y);
        }

        @Override
        public boolean isActive() {
            return exists(getContainerSlot());
        }

        @Override
        public boolean mayPlace(ItemStack stack) {
            return takes(getContainerSlot(), stack);
        }

        @Override
        public int getMaxStackSize() {
            return getContainerSlot() < PLATES || getContainerSlot() >= HELD && getContainerSlot() < IN_BAG ? 1 : super.getMaxStackSize();
        }

        /** Its number in {@link Wardrobe#SLOTS}, or -1. */
        public int clothing() {
            return getContainerSlot() < HELD || getContainerSlot() >= CARRIED ? -1 : getContainerSlot() - HELD;
        }

        /** Its number in {@link Carry#SLOTS}, or -1. */
        public int carrying() {
            return getContainerSlot() < CARRIED || getContainerSlot() >= IN_BAG ? -1 : getContainerSlot() - CARRIED;
        }

        /** Whether it is one of those in the backpack or the secure container. */
        public boolean inBag() {
            return getContainerSlot() >= IN_BAG;
        }
    }

    public static void open(ServerPlayer player) {
        if (player.isAlive() && !player.isSpectator() && player.containerMenu == player.inventoryMenu) {
            TYPE.open(player, Component.translatable("container.oa.gear"), true, (id, inventory, who) -> new GearMenu(id, inventory, true));
        }
    }

    private ItemStack vest() {
        return player.getItemBySlot(EquipmentSlot.CHEST);
    }

    /** The sockets of the vest that can be changed without a workbench. */
    private List<GunBuild.Spot> plates() {
        return ArmorItem.isWorn(vest()) ? GunBuild.spots(GunItem.tree(vest())).stream().filter(s -> s.socket().fieldStrip()).limit(PLATES).toList() : List.of();
    }

    public List<Pouches.Pouch> pouches() {
        List<Pouches.Pouch> out = new ArrayList<>(Pouches.on(Pouches.CARRIED + Carry.RIG, carried(Carry.RIG)));
        for (int i = 0; i < ARMOR; i++) {
            out.addAll(Pouches.on(i, player.getItemBySlot(ArmorItem.SLOTS.get(i))));
        }
        return out.stream().limit(POUCHES).toList();
    }

    /** A client only knows it from this menu. */
    private ItemStack carried(int place) {
        return player.level().isClientSide() ? worn.getItem(CARRIED + place) : Carry.get(player, place);
    }

    /** The pocket a slot shows, or null when there is none now. */
    private Pouches.@Nullable Slot pocket(int slot) {
        if (slot < HELD) {
            List<Pouches.Pouch> pouches = pouches();
            int at = (slot - PLATES) / Pouches.MOST;
            int index = (slot - PLATES) % Pouches.MOST;
            return at < pouches.size() && index < pouches.get(at).slots() ? new Pouches.Slot(pouches.get(at), index) : null;
        }
        int place = slot < IN_SAFE ? Carry.BACK : Carry.SECURE;
        int index = slot - (slot < IN_SAFE ? IN_BAG : IN_SAFE);
        for (Pouches.Pouch pouch : Pouches.on(Pouches.CARRIED + place, carried(place))) {
            if (index < pouch.slots()) {
                return new Pouches.Slot(pouch, index);
            }
            index -= pouch.slots();
        }
        return null;
    }

    public boolean hasPlates() {
        return !plates().isEmpty();
    }

    private boolean exists(int slot) {
        if (slot < PLATES) {
            return slot < plates().size();
        }
        return slot >= HELD && slot < IN_BAG || pocket(slot) != null;
    }

    private boolean takes(int slot, ItemStack stack) {
        if (stack.isEmpty() || !exists(slot)) {
            return false;
        }
        if (slot >= CARRIED && slot < IN_BAG) {
            return CarryItem.place(stack) == slot - CARRIED && Carry.free(player, slot - CARRIED);
        }
        if (slot >= HELD && slot < CARRIED) {
            return ClothingItem.slot(stack) == slot - HELD;
        }
        if (slot < PLATES) {
            GunBuild.Spot spot = plates().get(slot);
            PartTree tree = GunItem.tree(vest());
            GunBuild.Change off = GunBuild.unmount(tree, spot.path());
            return GunBuild.mount(off == null ? tree : off.gun(), spot.path(), Rounds.id(stack)) != null;
        }
        return Pouches.takes(pocket(slot).pouch(), stack);
    }

    private ItemStack read(int slot) {
        if (!exists(slot)) {
            return ItemStack.EMPTY;
        }
        if (slot >= CARRIED && slot < IN_BAG) {
            return Carry.get(player, slot - CARRIED).copy();
        }
        if (slot >= HELD && slot < CARRIED) {
            return Wardrobe.get(player, slot - HELD).copy();
        }
        if (slot < PLATES) {
            GunBuild.Change off = GunBuild.unmount(GunItem.tree(vest()), plates().get(slot).path());
            return off == null ? ItemStack.EMPTY : Magazines.apply(vest(), off, ItemStack.EMPTY, List.of()).removed().getFirst();
        }
        Pouches.Slot pocket = pocket(slot);
        return Pouches.contents(Pouches.worn(player, pocket.pouch().on()), pocket.pouch()).get(pocket.index());
    }

    private void write(int slot, ItemStack stack) {
        if (!exists(slot)) {
            return;
        }
        if (slot >= CARRIED && slot < IN_BAG) {
            Carry.set(player, slot - CARRIED, stack);
            return;
        }
        if (slot >= HELD && slot < CARRIED) {
            Wardrobe.set(player, slot - HELD, stack);
            return;
        }
        if (slot >= PLATES) {
            Pouches.Slot pocket = pocket(slot);
            Pouches.set(player, pocket.pouch(), pocket.index(), stack);
            return;
        }
        List<String> path = plates().get(slot).path();
        ItemStack vest = vest();
        GunBuild.Change off = GunBuild.unmount(GunItem.tree(vest), path);
        if (off != null) {
            vest = Magazines.apply(vest, off, ItemStack.EMPTY, path).gun();
        }
        GunBuild.Change in = stack.isEmpty() ? null : GunBuild.mount(GunItem.tree(vest), path, Rounds.id(stack));
        if (in != null) {
            vest = Magazines.apply(vest, in, stack, path).gun();
        }
        ArmorItem.fit(vest);
        inventory.setItem(38, vest);
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack before = stack.copy();
        if (!(index < OWN ? moveItemStackTo(stack, OWN, slots.size(), false) : moveItemStackTo(stack, 0, OWN, false))) {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) {
            slot.setByPlayer(ItemStack.EMPTY, before);
        } else {
            slot.setChanged();
        }
        return before;
    }

    @Override
    public boolean stillValid(Player player) {
        return player.isAlive();
    }
}
