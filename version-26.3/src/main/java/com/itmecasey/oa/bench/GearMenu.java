package com.itmecasey.oa.bench;

import com.itmecasey.barelycore.api.menu.BarelyCoreMenu;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Magazines;
import com.itmecasey.oa.item.Pouches;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.item.Wardrobe;
import java.util.List;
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

/** What the player wears: the armor, the plates in the vest and the pouches on it. */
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
    public static final int INVENTORY_X = 44;
    public static final int INVENTORY_Y = 116;
    private static final int ARMOR = 4;
    private static final int HELD = PLATES + POUCHES * Pouches.MOST;
    private static final int OWN = ARMOR + HELD + Wardrobe.SLOTS.size();
    private static final Identifier[] EMPTY = {InventoryMenu.EMPTY_ARMOR_SLOT_HELMET, InventoryMenu.EMPTY_ARMOR_SLOT_CHESTPLATE, InventoryMenu.EMPTY_ARMOR_SLOT_LEGGINGS, InventoryMenu.EMPTY_ARMOR_SLOT_BOOTS};

    private final Inventory inventory;
    private final Player player;

    /**
     * The plates, pouches and clothing as slots. Everything is read from what is worn each time and written back at once: a reload can take from a pouch
     * while this is open, and nothing may be there twice.
     */
    private final class Live extends SimpleContainer {
        private final ItemStack[] last = new ItemStack[OWN - ARMOR];

        Live() {
            super(OWN - ARMOR);
            java.util.Arrays.fill(last, ItemStack.EMPTY);
        }

        @Override
        public ItemStack getItem(int slot) {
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
        Container worn = player.level().isClientSide() ? new SimpleContainer(OWN - ARMOR) : new Live();
        for (int i = 0; i < PLATES; i++) {
            addSlot(new Own(worn, i, PLATE_X, SLOTS_Y + i * 18));
        }
        for (int i = 0; i < POUCHES * Pouches.MOST; i++) {
            addSlot(new Own(worn, PLATES + i, POUCH_X + i / Pouches.MOST * 18, SLOTS_Y + 18 + i % Pouches.MOST * 18));
        }
        for (int i = 0; i < Wardrobe.SLOTS.size(); i++) {
            addSlot(new Own(worn, HELD + i, CLOTHES_X, TOP + i * 18));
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
            return getContainerSlot() < PLATES || getContainerSlot() >= HELD ? 1 : super.getMaxStackSize();
        }

        /** Its number in {@link Wardrobe#SLOTS}, or -1. */
        public int clothing() {
            return getContainerSlot() - HELD < 0 ? -1 : getContainerSlot() - HELD;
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
        return Pouches.all(player).stream().limit(POUCHES).toList();
    }

    public boolean hasPlates() {
        return !plates().isEmpty();
    }

    private boolean exists(int slot) {
        if (slot < PLATES) {
            return slot < plates().size();
        }
        if (slot >= HELD) {
            return true;
        }
        List<Pouches.Pouch> pouches = pouches();
        int at = (slot - PLATES) / Pouches.MOST;
        return at < pouches.size() && (slot - PLATES) % Pouches.MOST < pouches.get(at).slots();
    }

    private boolean takes(int slot, ItemStack stack) {
        if (stack.isEmpty() || !exists(slot)) {
            return false;
        }
        if (slot >= HELD) {
            return ClothingItem.slot(stack) == slot - HELD;
        }
        if (slot < PLATES) {
            GunBuild.Spot spot = plates().get(slot);
            PartTree tree = GunItem.tree(vest());
            GunBuild.Change off = GunBuild.unmount(tree, spot.path());
            return GunBuild.mount(off == null ? tree : off.gun(), spot.path(), Rounds.id(stack)) != null;
        }
        return Pouches.takes(pouches().get((slot - PLATES) / Pouches.MOST).part(), stack);
    }

    private ItemStack read(int slot) {
        if (!exists(slot)) {
            return ItemStack.EMPTY;
        }
        if (slot >= HELD) {
            return Wardrobe.get(player, slot - HELD).copy();
        }
        if (slot < PLATES) {
            GunBuild.Change off = GunBuild.unmount(GunItem.tree(vest()), plates().get(slot).path());
            return off == null ? ItemStack.EMPTY : Magazines.apply(vest(), off, ItemStack.EMPTY, List.of()).removed().getFirst();
        }
        Pouches.Pouch pouch = pouches().get((slot - PLATES) / Pouches.MOST);
        return Pouches.contents(player.getItemBySlot(pouch.on()), pouch).get((slot - PLATES) % Pouches.MOST);
    }

    private void write(int slot, ItemStack stack) {
        if (!exists(slot)) {
            return;
        }
        if (slot >= HELD) {
            Wardrobe.set(player, slot - HELD, stack);
            return;
        }
        if (slot >= PLATES) {
            Pouches.Pouch pouch = pouches().get((slot - PLATES) / Pouches.MOST);
            Pouches.set(player.getItemBySlot(pouch.on()), pouch, (slot - PLATES) % Pouches.MOST, stack);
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
