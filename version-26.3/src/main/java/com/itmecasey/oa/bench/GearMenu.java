package com.itmecasey.oa.bench;

import com.itmecasey.barelycore.api.menu.BarelyCoreMenu;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.fire.Exertion;
import com.itmecasey.oa.gun.Feed;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.ItemActionRules;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.QuickMoveRules;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.item.AmmoBoxItem;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.CarryItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.item.GrenadeItem;
import com.itmecasey.oa.item.Magazines;
import com.itmecasey.oa.item.MeleeItem;
import com.itmecasey.oa.item.Pouches;
import com.itmecasey.oa.item.RoundItem;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.item.Wardrobe;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Prediction;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.function.IntSupplier;
import java.util.function.Supplier;
import java.util.stream.IntStream;
import java.util.stream.Stream;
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
import net.minecraft.world.inventory.DataSlot;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.DispenserMenu;
import net.minecraft.world.inventory.HopperMenu;
import net.minecraft.world.inventory.ShulkerBoxMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/**
 * What the player wears: the armor, the plates in the vest, the pouches on it, and the rig, backpack and secure container with what is in them. Where the server has
 * taken the 27 slots of the inventory away, this is the inventory, and a container that is opened is shown beside it.
 */
public class GearMenu extends AbstractContainerMenu {
    public static BarelyCoreMenu<GearMenu, Optional<Component>> TYPE;
    public static final int PLATES = 3;
    public static final int POUCHES = 12;
    public static final int BAG = 108;
    public static final int SAFE = 18;
    public static final int TOP = 20;
    /** From the title of a group to what is in it. */
    public static final int TITLE = 12;
    public static final int LEFT = 8;
    /** The side of a place for clothing or armor, and the way to the next. */
    public static final int CELL = 26;
    public static final int NEXT = 28;
    public static final int CLOTHES_X = 122;
    public static final int WEAPON_Y = 162;
    public static final int WEAPON_W = 69;
    public static final int WEAPON_H = 50;
    /** The rig, the pockets, the backpack and the secure container under each other, each beside its slots. */
    public static final int CARRY_X = 154;
    public static final int CARRY_CELL = 36;
    public static final int POCKET_X = 195;
    public static final int POUCH_NEXT = 20;
    public static final int POUCH_Y = 40;
    public static final int PLATE_X = 339;
    /** Offset from the top of the Pockets group header to the top of its slot row (leaves space for keybind labels 3–9). */
    public static final int POCKET_ROW_OFFSET = TITLE + 6;
    public static final int POCKETS_Y = 99;
    public static final int POCKETS_H = POCKET_ROW_OFFSET + 18 + 5;
    public static final int BAG_Y = POCKETS_Y + POCKETS_H;
    public static final int SAFE_Y = BAG_Y + 89;
    public static final int INVENTORY_X = 363;
    public static final int COLUMNS = 9;
    /** The most slots of an opened container that can be seen at once; how many are depends on the height of the window. */
    public static final int SEEN = COLUMNS * 40;
    /** The columns of pouches that fit beside a rig before the next line of them starts, and the height of a line. */
    private static final int POUCH_COLUMNS = 7;
    private static final int POUCH_LINE = 62;
    private static final Set<Class<?>> STORAGE = Set.of(ChestMenu.class, ShulkerBoxMenu.class, HopperMenu.class, DispenserMenu.class);
    private static final int ARMOR = 4;
    private static final int HELD = PLATES + POUCHES * Pouches.MOST;
    private static final int CARRIED = HELD + Wardrobe.SLOTS.size();
    private static final int IN_BAG = CARRIED + Carry.SLOTS.size();
    private static final int IN_SAFE = IN_BAG + BAG;
    private static final int OWN = ARMOR + IN_SAFE + SAFE;
    private static final int FAR = OWN + 36;
    private static final Component TITLE_TEXT = Component.translatable("container.oa.gear");
    private static final Identifier[] EMPTY = {InventoryMenu.EMPTY_ARMOR_SLOT_HELMET, InventoryMenu.EMPTY_ARMOR_SLOT_CHESTPLATE, InventoryMenu.EMPTY_ARMOR_SLOT_LEGGINGS, InventoryMenu.EMPTY_ARMOR_SLOT_BOOTS};

    /** The frame of a place that is larger than a slot. The slot is in its middle. */
    public record Cell(int x, int y, int width, int height) {
        int slotX() {
            return x + (width - 16) / 2;
        }

        int slotY() {
            return y + (height - 16) / 2;
        }
    }

    /** The frame around the slot with this number, or null when it is only a slot. */
    public @Nullable Cell cell(int index) {
        int own = index - ARMOR;
        if (index < ARMOR) {
            return new Cell(LEFT, TOP + index * NEXT, CELL, CELL);
        }
        if (own >= HELD && own < CARRIED) {
            int cloth = own - HELD;
            return cloth == Wardrobe.SLOTS.indexOf(GunPart.Slot.EARS)
                ? new Cell(LEFT, TOP + 4 * NEXT, CELL, CELL)
                : new Cell(CLOTHES_X, TOP + cloth * NEXT, CELL, CELL);
        }
        if (own >= CARRIED && own < IN_BAG) {
            return new Cell(CARRY_X, tops[own - CARRIED] + TITLE, CARRY_CELL, CARRY_CELL);
        }
        int weapon = index - OWN - 27;
        return weapon == 0 || weapon == 1 ? new Cell(LEFT + weapon * (WEAPON_W + 2), WEAPON_Y, WEAPON_W, WEAPON_H) : null;
    }

    /** The number in the hotbar of the slot with this number, or -1. */
    public static int hotbar(int index) {
        return index < OWN + 27 || index >= FAR ? -1 : index - OWN - 27;
    }

    private final Inventory inventory;
    private final Player player;
    /** Where the groups of the rig, the backpack and the secure container start. Only a client moves them. */
    private final int[] tops = {TOP, BAG_Y, SAFE_Y};
    /** Where the Pockets (hotbar 3–9) group starts, directly underneath the rig. Only a client moves it. */
    private int pocketsTop = POCKETS_Y;
    /** The slots that are scrolled out of the column of the groups. */
    private final BitSet away = new BitSet();
    private int shown = SEEN;
    /** Tenths of a kilogram. */
    private final DataSlot weight = DataSlot.standalone();
    /** What the opened container is called. */
    private final @Nullable Component name;
    /** Only on the server: the menu the container would have had, and its slots without those of the player. */
    private final @Nullable Beside other;
    private final List<Slot> found;
    private final DataSlot size = DataSlot.standalone();
    private final DataSlot filled = DataSlot.standalone();
    /** The first row that is seen. */
    private final DataSlot row = DataSlot.standalone();
    private final DataSlot known = DataSlot.standalone();
    private final DataSlot total = DataSlot.standalone();
    private final DataSlot percent = DataSlot.standalone();

    /**
     * A container beside the gear. Its own menu decides what may be taken and put in and when it closes. Of its slots the first {@code known} are found, those up to
     * {@code total} hold something that is still hidden, and {@code percent} says how far the search for the next one is.
     */
    private record Beside(AbstractContainerMenu menu, IntSupplier known, IntSupplier total, IntSupplier percent) {
    }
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
        this(id, inventory, null, null);
    }

    /** The client's side. */
    public GearMenu(int id, Inventory inventory, Optional<Component> name) {
        this(id, inventory, name.orElse(null), null);
    }

    /** The server's side with a container. */
    public GearMenu(int id, Inventory inventory, Component name, AbstractContainerMenu menu, IntSupplier known, IntSupplier total, IntSupplier percent) {
        this(id, inventory, name, new Beside(menu, known, total, percent));
    }

    private GearMenu(int id, Inventory inventory, @Nullable Component name, @Nullable Beside other) {
        super(TYPE.type(), id);
        this.name = name;
        this.other = other;
        this.found = other == null ? List.of() : other.menu().slots.stream().filter(s -> !(s.container instanceof Inventory)).toList();
        this.inventory = inventory;
        this.player = inventory.player;
        for (int i = 0; i < ARMOR; i++) {
            addSlot(new ArmorSlot(inventory, player, ArmorItem.SLOTS.get(i), 39 - i, cell(i).slotX(), cell(i).slotY(), EMPTY[i]) {
                @Override
                public boolean isHighlightable() {
                    return false;
                }
            });
        }
        worn = player.level().isClientSide() ? new SimpleContainer(OWN - ARMOR) : new Live();
        for (int i = 0; i < PLATES; i++) {
            addSlot(new Own(worn, i, PLATE_X, POUCH_Y + i * 18));
        }
        for (int i = 0; i < POUCHES * Pouches.MOST; i++) {
            addSlot(new Own(worn, PLATES + i, POCKET_X + i / Pouches.MOST * POUCH_NEXT, POUCH_Y + i % Pouches.MOST * 18));
        }
        for (int i = 0; i < Wardrobe.SLOTS.size(); i++) {
            Cell cell = cell(ARMOR + HELD + i);
            addSlot(new Own(worn, HELD + i, cell.slotX(), cell.slotY()));
        }
        for (int i = 0; i < Carry.SLOTS.size(); i++) {
            Cell cell = cell(ARMOR + CARRIED + i);
            addSlot(new Own(worn, CARRIED + i, cell.slotX(), cell.slotY()));
        }
        for (int i = 0; i < BAG; i++) {
            addSlot(new Own(worn, IN_BAG + i, POCKET_X + i % 9 * 18, BAG_Y + TITLE + 1 + i / 9 * 18));
        }
        for (int i = 0; i < SAFE; i++) {
            addSlot(new Own(worn, IN_SAFE + i, POCKET_X + i % 3 * 18, SAFE_Y + TITLE + 1 + i / 3 * 18));
        }
        for (int i = 0; i < 36; i++) {
            Cell cell = cell(OWN + i);
            int x = cell != null ? cell.slotX() : i < 27 ? INVENTORY_X + i % COLUMNS * 18 : POCKET_X + (i - 29) * 18;
            int y = cell != null ? cell.slotY() : i < 27 ? TOP + TITLE + 1 + i / COLUMNS * 18 : POCKETS_Y + POCKET_ROW_OFFSET;
            boolean held = i >= 27;
            int slotIndex = OWN + i;
            addSlot(new Slot(inventory, (i + 9) % 36, x, y) {
                @Override
                public boolean isActive() {
                    return held ? !away.get(slotIndex) : showsInventory();
                }

                @Override
                public boolean isHighlightable() {
                    return cell == null;
                }
            });
        }
        Container seen = new SimpleContainer(SEEN);
        for (int i = 0; i < SEEN; i++) {
            addSlot(new Seen(seen, i, INVENTORY_X + i % COLUMNS * 18, TOP + TITLE + 1 + i / COLUMNS * 18));
        }
        size.set(found.size());
        List.of(weight, size, filled, row, known, total, percent).forEach(this::addDataSlot);
    }

    @Override
    public void broadcastChanges() {
        if (player instanceof ServerPlayer server) {
            weight.set((int) Math.round(Exertion.kilograms(server) * 10));
        }
        if (other != null) {
            // a search goes on in here
            other.menu().broadcastChanges();
            known.set(other.known().getAsInt());
            total.set(other.total().getAsInt());
            percent.set(other.percent().getAsInt());
            int count = 0;
            for (int i = 0; i < found.size(); i++) {
                if (!hidden(i) && found.get(i).hasItem()) {
                    count++;
                }
            }
            filled.set(count);
        }
        super.broadcastChanges();
    }

    /** What the player carries, in kilograms. */
    public double weight() {
        return weight.get() / 10.0;
    }

    /** What the opened container is called, or null when there is none. */
    public @Nullable Component name() {
        return name;
    }

    /** All of its slots, also those that are not seen. */
    public int size() {
        return size.get();
    }

    /** How many visible (found) slots of the opened container currently hold an item. */
    public int filled() {
        return filled.get();
    }

    public int row() {
        return row.get();
    }

    /** The slot of the container with this number holds something nobody has found yet. */
    public boolean hidden(int slot) {
        return slot >= known.get() && slot < total.get();
    }

    /** The one that is being searched for, and how far that is. */
    public int next() {
        return known.get();
    }

    public int percent() {
        return percent.get();
    }

    /** The 27 slots are there when the server has not taken them away, and as long as something is still in them. */
    public boolean showsInventory() {
        return name == null && (!Carry.locked(player) || inventory.getNonEquipmentItems().subList(9, 36).stream().anyMatch(s -> !s.isEmpty()));
    }

    public int top(int group) {
        return tops[group];
    }

    public int pocketsTop() {
        return pocketsTop;
    }

    public int pouchX(int pouch) {
        return POCKET_X + pouch % POUCH_COLUMNS * POUCH_NEXT;
    }

    public int pouchY(int pouch) {
        return tops[0] + POUCH_Y - TOP + pouch / POUCH_COLUMNS * POUCH_LINE;
    }

    /** How many rows of an opened container the window has room for. */
    public void show(int rows) {
        shown = Math.min(SEEN, rows * COLUMNS);
    }

    public boolean away(int slot) {
        return away.get(slot);
    }

    /**
     * Puts the groups under each other, each as high as what is in it, moved up by {@code scroll}. Slots that are not wholly above {@code bottom} and below the title
     * of the screen are taken out of play. Returns the height of all of it. For the client, which alone draws them.
     */
    public int arrange(int scroll, int bottom) {
        int rigSlots = count(PLATES, POUCHES * Pouches.MOST);
        int bag = count(IN_BAG, BAG);
        int safe = count(IN_SAFE, SAFE);
        int across = safe > 6 ? 9 : 3;
        boolean plates = hasPlates();
        int rigCols = plates ? 8 : 9;
        int rigOffset = plates ? POUCH_Y - TOP : TITLE + 1;
        int rigRows = (rigSlots + rigCols - 1) / rigCols;
        int platesHeight = plates ? rigOffset + PLATES * 18 + 5 : 0;
        int rigHeight = Math.max(TITLE + CARRY_CELL + 4, Math.max(platesHeight, rigOffset + rigRows * 18 + 5));
        int bagHeight = Math.max(TITLE + CARRY_CELL + 4, TITLE + (bag + 8) / 9 * 18 + 5);
        int safeHeight = Math.max(TITLE + CARRY_CELL + 4, TITLE + (safe + across - 1) / across * 18 + 5);
        tops[0] = TOP - scroll;
        pocketsTop = tops[0] + rigHeight;
        tops[1] = pocketsTop + POCKETS_H;
        tops[2] = tops[1] + bagHeight;
        away.clear();
        for (int i = 0; i < PLATES; i++) {
            place(ARMOR + i, PLATE_X, tops[0] + POUCH_Y - TOP + i * 18, 16, bottom);
        }
        int pos = 0;
        for (int i = 0; i < POUCHES * Pouches.MOST; i++) {
            if (exists(PLATES + i)) {
                place(ARMOR + PLATES + i, POCKET_X + pos % rigCols * 18, tops[0] + rigOffset + pos / rigCols * 18, 16, bottom);
                pos++;
            } else {
                away.set(ARMOR + PLATES + i);
            }
        }
        for (int i = 0; i < Carry.SLOTS.size(); i++) {
            Cell cell = cell(ARMOR + CARRIED + i);
            place(ARMOR + CARRIED + i, cell.slotX(), cell.slotY(), 16, bottom);
            if (cell.y() < TOP || cell.y() + cell.height() > bottom) {
                away.set(ARMOR + CARRIED + i);
            }
        }
        for (int i = 29; i < 36; i++) {
            place(OWN + i, POCKET_X + (i - 29) * 18, pocketsTop + POCKET_ROW_OFFSET, 16, bottom);
        }
        for (int i = 0; i < BAG; i++) {
            place(ARMOR + IN_BAG + i, POCKET_X + i % 9 * 18, tops[1] + TITLE + 1 + i / 9 * 18, 16, bottom);
        }
        for (int i = 0; i < SAFE; i++) {
            place(ARMOR + IN_SAFE + i, POCKET_X + i % across * 18, tops[2] + TITLE + 1 + i / across * 18, 16, bottom);
        }
        return rigHeight + POCKETS_H + bagHeight + safeHeight;
    }

    private void place(int index, int x, int y, int height, int bottom) {
        Slot slot = slots.get(index);
        slot.x = x;
        slot.y = y;
        if (y < TOP || y + height > bottom) {
            away.set(index);
        }
    }

    private int count(int from, int most) {
        return (int) IntStream.range(from, from + most).filter(this::exists).count();
    }

    /** Scrolls the container to the row with this number. */
    @Override
    public boolean clickMenuButton(Player player, int id) {
        int rows = (found.size() + COLUMNS - 1) / COLUMNS;
        if (id < 0 || id >= Math.max(1, rows)) {
            return false;
        }
        row.set(id);
        return true;
    }

    /** A slot of the opened container, which one depends on where it is scrolled to. The container's own slot decides about everything. */
    public final class Seen extends Slot {
        Seen(Container container, int slot, int x, int y) {
            super(container, slot, x, y);
        }

        /** Its number in the container. */
        public int number() {
            return row.get() * COLUMNS + getContainerSlot();
        }

        private @Nullable Slot from() {
            return number() < found.size() ? found.get(number()) : null;
        }

        @Override
        public boolean isActive() {
            return getContainerSlot() < shown && number() < size.get();
        }

        @Override
        public ItemStack getItem() {
            Slot from = from();
            return from == null ? super.getItem() : from.getItem();
        }

        @Override
        public void set(ItemStack stack) {
            Slot from = from();
            if (from == null) {
                super.set(stack);
            } else {
                from.set(stack);
            }
        }

        @Override
        public void setByPlayer(ItemStack stack, ItemStack previous) {
            Slot from = from();
            if (from == null) {
                super.setByPlayer(stack, previous);
            } else {
                from.setByPlayer(stack, previous);
            }
        }

        @Override
        public void setChanged() {
            Slot from = from();
            if (from == null) {
                super.setChanged();
            } else {
                from.setChanged();
            }
        }

        @Override
        public ItemStack remove(int amount) {
            Slot from = from();
            return from == null ? super.remove(amount) : from.remove(amount);
        }

        @Override
        public void onTake(Player player, ItemStack stack) {
            Slot from = from();
            if (from == null) {
                super.onTake(player, stack);
            } else {
                from.onTake(player, stack);
            }
        }

        @Override
        public boolean mayPlace(ItemStack stack) {
            Slot from = from();
            return isActive() && !hidden(number()) && (from == null || from.mayPlace(stack));
        }

        @Override
        public boolean mayPickup(Player player) {
            Slot from = from();
            return isActive() && !hidden(number()) && (from == null || from.mayPickup(player));
        }

        @Override
        public int getMaxStackSize() {
            Slot from = from();
            return from == null ? super.getMaxStackSize() : from.getMaxStackSize();
        }

        @Override
        public int getMaxStackSize(ItemStack stack) {
            Slot from = from();
            return from == null ? super.getMaxStackSize(stack) : from.getMaxStackSize(stack);
        }
    }

    public final class Own extends Slot {
        Own(Container container, int slot, int x, int y) {
            super(container, slot, x, y);
        }

        @Override
        public boolean isActive() {
            return exists(getContainerSlot()) && !away.get(index);
        }

        /** Whether what is worn has this slot, also when it is scrolled out of sight. */
        public boolean there() {
            return exists(getContainerSlot());
        }

        @Override
        public boolean mayPlace(ItemStack stack) {
            return takes(getContainerSlot(), stack);
        }

        @Override
        public boolean isHighlightable() {
            return getContainerSlot() < HELD || getContainerSlot() >= IN_BAG;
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

        /** Whose pockets it belongs to: the rig and pouches, the backpack or the secure container, as {@link Carry#SLOTS} counts them. -1 for none. */
        public int group() {
            int slot = getContainerSlot();
            return slot >= IN_SAFE ? Carry.SECURE : slot >= IN_BAG ? Carry.BACK : slot >= PLATES && slot < HELD ? Carry.RIG : -1;
        }

        /** Whether it is one of those in the backpack or the secure container. */
        public boolean inBag() {
            return getContainerSlot() >= IN_BAG;
        }
    }

    /**
     * A side panel (such as a Safehouse Stash) shown in the scrollable right-hand column of {@code GearScreen}
     * ({@link #INVENTORY_X}, {@link #COLUMNS} columns wide) with full click, drag, and shift-click transfer
     * between its non-player slots and worn gear, rig, backpack, secure container, and hotbar.
     */
    public record SidePanel(Component name, AbstractContainerMenu menu, IntSupplier known, IntSupplier total, IntSupplier percent) {
        /** Convenience constructor for an already-searched container such as a Safehouse Stash. */
        public SidePanel(Component name, AbstractContainerMenu menu) {
            this(name, menu, () -> 0, () -> 0, () -> 0);
        }
    }

    /**
     * Optional provider consulted by {@link #open(ServerPlayer)} when the player opens their gear screen directly
     * (without clicking a world container). Return {@code null} to fall through to the next provider or the default empty column.
     */
    @FunctionalInterface
    public interface SidePanelProvider {
        @Nullable SidePanel supply(ServerPlayer player);
    }

    private record SidePanelEntry(Identifier id, int order, SidePanelProvider provider) {
    }

    private static final List<SidePanelEntry> SIDE_PANELS = new ArrayList<>();

    /** Registers a default right-hand side panel provider with order {@code 100}. Same {@code id} replaces the previous entry. */
    public static synchronized void registerSidePanel(Identifier id, SidePanelProvider provider) {
        registerSidePanel(id, 100, provider);
    }

    /** Registers a default right-hand side panel provider. Lower {@code order} is consulted first. */
    public static synchronized void registerSidePanel(Identifier id, int order, SidePanelProvider provider) {
        Objects.requireNonNull(id, "id");
        Objects.requireNonNull(provider, "provider");
        SIDE_PANELS.removeIf(entry -> entry.id().equals(id));
        SIDE_PANELS.add(new SidePanelEntry(id, order, provider));
        SIDE_PANELS.sort(Comparator.comparingInt(SidePanelEntry::order).thenComparing(entry -> entry.id().toString()));
    }

    /** Removes a previously registered side panel provider by id. */
    public static synchronized void unregisterSidePanel(Identifier id) {
        SIDE_PANELS.removeIf(entry -> entry.id().equals(id));
    }

    private static @Nullable SidePanel firstSidePanel(ServerPlayer player) {
        List<SidePanelEntry> snapshot;
        synchronized (GearMenu.class) {
            if (SIDE_PANELS.isEmpty()) {
                return null;
            }
            snapshot = List.copyOf(SIDE_PANELS);
        }
        for (SidePanelEntry entry : snapshot) {
            SidePanel panel = entry.provider().supply(player);
            if (panel != null) {
                return panel;
            }
        }
        return null;
    }

    public static void open(ServerPlayer player) {
        if (player.isAlive() && !player.isSpectator() && player.containerMenu == player.inventoryMenu) {
            SidePanel panel = firstSidePanel(player);
            if (panel != null) {
                open(player, panel.name(), panel.menu(), panel.known(), panel.total(), panel.percent());
                return;
            }
            TYPE.open(player, TITLE_TEXT, Optional.empty(), (id, inventory, who) -> new GearMenu(id, inventory, true));
        }
    }

    /** The menu of the container that is shown beside the gear, on the server; null when there is none. */
    public @Nullable AbstractContainerMenu beside() {
        return other == null ? null : other.menu();
    }

    /** Whether a container with this menu is shown beside the gear for this player. */
    public static boolean shows(Player player, AbstractContainerMenu menu) {
        // only the game's own: another mod's menu may rely on rules of its own that its slots do not know
        return Carry.locked(player) && STORAGE.contains(menu.getClass());
    }

    /** Opens a container, by the menu it would have had. */
    public static void open(ServerPlayer player, Component name, AbstractContainerMenu menu) {
        open(player, name, menu, () -> 0, () -> 0, () -> 0);
    }

    /**
     * The same for a container that has to be searched: of its slots the first {@code known} are found, those up to {@code total} hold something hidden, and
     * {@code percent} says how far the search for the next one is.
     */
    public static void open(ServerPlayer player, Component name, AbstractContainerMenu menu, IntSupplier known, IntSupplier total, IntSupplier percent) {
        TYPE.open(player, TITLE_TEXT, Optional.of(name), (id, inventory, who) -> new GearMenu(id, inventory, name, menu, known, total, percent));
    }

    private ItemStack vest() {
        return player.getItemBySlot(EquipmentSlot.CHEST);
    }

    /** The sockets of the vest that can be changed without a workbench. */
    /**
     * What a worn thing has, worked out once and kept while it is the same thing with the same parts: every slot asks, every tick. Parts are never changed where they
     * are, and a reload brings a new table of them, so comparing the two by identity is enough.
     */
    private static final class Known<T> {
        private Item item;
        private Object parts;
        private Object table;
        private T value;

        T of(ItemStack stack, Supplier<T> work) {
            Object now = stack.get(ModContent.PARTS);
            if (value == null || item != stack.getItem() || parts != now || table != GunParts.all()) {
                item = stack.getItem();
                parts = now;
                table = GunParts.all();
                value = work.get();
            }
            return value;
        }
    }

    private final Known<List<GunBuild.Spot>> plates = new Known<>();
    /** By the numbers of {@link Pouches.Pouch#on}. */
    private final List<Known<List<Pouches.Pouch>>> pockets = Stream.generate(() -> new Known<List<Pouches.Pouch>>()).limit(Pouches.CARRIED + Carry.SLOTS.size()).toList();

    private List<Pouches.Pouch> on(int on, ItemStack stack) {
        return pockets.get(on).of(stack, () -> Pouches.on(on, stack));
    }

    private List<GunBuild.Spot> plates() {
        ItemStack vest = vest();
        return plates.of(vest, () -> ArmorItem.isWorn(vest) ? GunBuild.spots(GunItem.tree(vest)).stream().filter(s -> s.socket().fieldStrip()).limit(PLATES).toList() : List.of());
    }

    public List<Pouches.Pouch> pouches() {
        List<Pouches.Pouch> out = new ArrayList<>(on(Pouches.CARRIED + Carry.RIG, carried(Carry.RIG)));
        for (int i = 0; i < ARMOR; i++) {
            out.addAll(on(i, player.getItemBySlot(ArmorItem.SLOTS.get(i))));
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
        for (Pouches.Pouch pouch : on(Pouches.CARRIED + place, carried(place))) {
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
        if (player.level().isClientSide() && name != null) {
            // only the server knows where it goes
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack before = stack.copy();
        if (index >= FAR) {
            if (!slot.mayPickup(player)) {
                return ItemStack.EMPTY;
            }
            intoGear(stack, null);
        } else {
            if (other != null && slot.mayPickup(player)) {
                putAway(stack);
            }
            if (stack.getCount() == before.getCount()) {
                if (index < OWN) {
                    QuickMoveRules.Target from = groupOf(index);
                    intoGear(stack, from);
                    if (!stack.isEmpty() && from != QuickMoveRules.Target.POCKETS && from != QuickMoveRules.Target.WEAPON_SLOTS) {
                        moveItemStackTo(stack, OWN, FAR, false);
                    }
                } else {
                    intoGear(stack, groupOf(index));
                }
            }
        }
        if (stack.getCount() == before.getCount()) {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) {
            slot.setByPlayer(ItemStack.EMPTY, before);
        } else {
            slot.setChanged();
        }
        return before;
    }

    private QuickMoveRules.@Nullable Target groupOf(int index) {
        if (index >= 0 && index < ARMOR || index >= ARMOR + HELD && index < ARMOR + IN_BAG) {
            return QuickMoveRules.Target.EQUIP;
        }
        if (index >= ARMOR + PLATES && index < ARMOR + HELD) {
            return QuickMoveRules.Target.RIG;
        }
        if (index >= ARMOR + IN_BAG && index < ARMOR + IN_SAFE) {
            return QuickMoveRules.Target.BACKPACK;
        }
        if (index >= ARMOR + IN_SAFE && index < OWN) {
            return QuickMoveRules.Target.SECURE;
        }
        if (index >= OWN && index < OWN + 27) {
            return QuickMoveRules.Target.INVENTORY;
        }
        if (index >= OWN + 27 && index < OWN + 29) {
            return QuickMoveRules.Target.WEAPON_SLOTS;
        }
        if (index >= OWN + 29 && index < FAR) {
            return QuickMoveRules.Target.POCKETS;
        }
        return null;
    }

    private QuickMoveRules.Kind classify(ItemStack stack) {
        boolean isGunOrMelee = GunItem.isGun(stack) || stack.getItem() instanceof MeleeItem;
        String id = Rounds.id(stack);
        boolean isCombatSupply = !isGunOrMelee && (Rounds.capacity(stack) > 0
                || stack.getItem() instanceof AmmoBoxItem
                || stack.getItem() instanceof RoundItem
                || Round.of(id) != null
                || stack.getItem() instanceof GrenadeItem
                || Grenade.of(id) != null);
        boolean isFoodOrConsumable = !isGunOrMelee && !isCombatSupply && !ArmorItem.isWorn(stack)
                && (stack.get(DataComponents.FOOD) != null || stack.get(DataComponents.CONSUMABLE) != null);
        Identifier key = BuiltInRegistries.ITEM.getKey(stack.getItem());
        return QuickMoveRules.classify(isGunOrMelee, isCombatSupply, isFoodOrConsumable, key.getNamespace(), key.getPath());
    }

    private boolean isWearable(ItemStack stack) {
        return ArmorItem.isWorn(stack) || ClothingItem.slot(stack) >= 0 || CarryItem.place(stack) >= 0;
    }

    /** Moves an item into player gear using {@link QuickMoveRules} priority, falling back cleanly when preferred slots are full. */
    private void intoGear(ItemStack stack, QuickMoveRules.@Nullable Target skip) {
        QuickMoveRules.Kind kind = classify(stack);
        boolean wearable = isWearable(stack);
        for (QuickMoveRules.Target target : QuickMoveRules.priority(kind, wearable)) {
            if (stack.isEmpty()) {
                return;
            }
            if (target == skip) {
                continue;
            }
            switch (target) {
                case EQUIP -> {
                    moveItemStackTo(stack, 0, ARMOR, false);
                    moveItemStackTo(stack, ARMOR + HELD, ARMOR + IN_BAG, false);
                }
                case WEAPON_SLOTS -> moveItemStackTo(stack, OWN + 27, OWN + 29, false);
                case RIG -> moveItemStackTo(stack, ARMOR + PLATES, ARMOR + HELD, false);
                case POCKETS -> moveItemStackTo(stack, OWN + 29, FAR, false);
                case BACKPACK -> moveItemStackTo(stack, ARMOR + IN_BAG, ARMOR + IN_SAFE, false);
                case SECURE -> moveItemStackTo(stack, ARMOR + IN_SAFE, OWN, false);
                case INVENTORY -> {
                    if (showsInventory()) {
                        moveItemStackTo(stack, OWN, OWN + 27, false);
                    }
                }
            }
        }
    }

    /** Into the opened container, also where it is not seen: first onto what is there already, then into empty slots. */
    private void putAway(ItemStack stack) {
        for (boolean empty : new boolean[] {false, true}) {
            for (int i = 0; i < found.size() && !stack.isEmpty(); i++) {
                if (found.get(i).hasItem() != empty && !hidden(i)) {
                    found.get(i).safeInsert(stack);
                }
            }
        }
    }

    @Override
    public void removed(Player player) {
        super.removed(player);
        if (other != null) {
            other.menu().removed(player);
        }
    }

    @Override
    public boolean stillValid(Player player) {
        return player.isAlive() && (other == null || other.menu().stillValid(player));
    }

    /** Whether {@code index} is an armor, clothing, or carry (rig/backpack/secure) worn slot. */
    public boolean isWornSlot(int index) {
        return index >= 0 && index < ARMOR || index >= ARMOR + HELD && index < ARMOR + IN_BAG;
    }

    /** Finds the path of a detachable magazine mounted on {@code tree}, or null. */
    public static @Nullable List<String> detachableMagazinePath(PartTree tree) {
        for (GunParts.Placed placed : GunParts.place(tree)) {
            if (!placed.path().isEmpty()) {
                GunPart part = GunParts.all().get(placed.part());
                if (part != null && part.capacity() > 0 && !Feed.loose(part) && !Feed.cylinder(part)) {
                    return placed.path();
                }
            }
        }
        return null;
    }

    /** Computes context-menu facts for {@code stack} sitting at {@code slotIndex}. */
    public ItemActionRules.ItemFacts facts(ItemStack stack, int slotIndex) {
        boolean isGun = GunItem.isGun(stack);
        boolean hasDetachableMag = false;
        int gunRounds = 0;
        boolean hasChamber = false;
        if (isGun) {
            PartTree tree = GunItem.tree(stack);
            GunState state = GunItem.state(stack);
            hasDetachableMag = detachableMagazinePath(tree) != null;
            gunRounds = state.rounds().size();
            hasChamber = !state.chamber().isEmpty();
        }
        int capacity = Rounds.capacity(stack);
        boolean isAmmoHolder = !isGun && capacity > 0;
        int holderRounds = isAmmoHolder ? Rounds.in(stack).size() : 0;
        boolean isWearable = ArmorItem.isWorn(stack) || ClothingItem.slot(stack) >= 0 || CarryItem.place(stack) >= 0;
        boolean canInstall = findInstallTarget(stack, slotIndex) != null;
        boolean canUse = isUsable(stack);
        boolean canStrip = hasRemovableParts(stack);
        return new ItemActionRules.ItemFacts(isGun, hasDetachableMag, gunRounds, hasChamber, isAmmoHolder, holderRounds, isWearable, isWornSlot(slotIndex), canInstall, canUse, canStrip);
    }

    /** Whether {@code stack} (a gun or worn armor/rig) has at least one mounted optional attachment, magazine, or plate that can be removed. */
    public static boolean hasRemovableParts(ItemStack stack) {
        if (!GunItem.isGun(stack) && !ArmorItem.isWorn(stack)) {
            return false;
        }
        PartTree tree = GunItem.tree(stack);
        for (GunBuild.Spot spot : GunBuild.spots(tree)) {
            if (spot.part() != null && GunBuild.unmount(tree, spot.path()) != null) {
                return true;
            }
        }
        return false;
    }

    private record InstallTarget(Slot slot, GunBuild.Spot spot, GunBuild.Change change) {
    }

    private @Nullable InstallTarget findInstallTarget(ItemStack partStack, int fromSlot) {
        if (partStack.isEmpty() || GunItem.isGun(partStack) || ArmorItem.isWorn(partStack)) {
            return null;
        }
        String partId = Rounds.id(partStack);
        if (partId.isEmpty() || !GunParts.all().containsKey(partId)) {
            return null;
        }
        for (int i = 0; i < slots.size(); i++) {
            if (i == fromSlot) {
                continue;
            }
            Slot candidate = slots.get(i);
            if (!candidate.isActive() || !candidate.hasItem() || candidate instanceof Seen || !candidate.mayPickup(inventory.player)) {
                continue;
            }
            ItemStack target = candidate.getItem();
            if (!GunItem.isGun(target) && !ArmorItem.isWorn(target)) {
                continue;
            }
            PartTree tree = GunItem.tree(target);
            for (GunBuild.Spot spot : GunBuild.spots(tree)) {
                if (spot.part() != null) {
                    continue;
                }
                GunBuild.Change change = GunBuild.mount(tree, spot, partId);
                if (change != null) {
                    return new InstallTarget(candidate, spot, change);
                }
            }
        }
        return null;
    }

    private boolean isUsable(ItemStack stack) {
        if (stack.isEmpty() || GunItem.isGun(stack) || ArmorItem.isWorn(stack)) {
            return false;
        }
        return stack.get(DataComponents.CONSUMABLE) != null
                || stack.get(DataComponents.FOOD) != null;
    }

    private boolean install(Slot from, ServerPlayer player) {
        ItemStack stack = from.getItem();
        InstallTarget found = findInstallTarget(stack, from.index);
        if (found == null) {
            return false;
        }
        ItemStack single = stack.copyWithCount(1);
        Magazines.Changed result = Magazines.apply(found.slot().getItem().copy(), found.change(), single, List.of());
        found.slot().setByPlayer(result.gun(), found.slot().getItem());
        found.slot().setChanged();
        ItemStack left = stack.copy();
        left.shrink(1);
        from.setByPlayer(left.isEmpty() ? ItemStack.EMPTY : left, stack);
        from.setChanged();
        for (ItemStack removed : result.removed()) {
            giveBack(removed, player);
        }
        playEquipSound(player, single);
        return true;
    }

    private boolean useItem(Slot from, ServerPlayer player) {
        ItemStack stack = from.getItem();
        if (!isUsable(stack)) {
            return false;
        }
        ItemStack single = stack.copyWithCount(1);
        ItemStack result = single.finishUsingItem(player.level(), player);
        ItemStack left = stack.copy();
        left.shrink(1);
        if (left.isEmpty()) {
            from.setByPlayer(result.isEmpty() ? ItemStack.EMPTY : result, stack);
        } else {
            from.setByPlayer(left, stack);
            if (!result.isEmpty()) {
                giveBack(result, player);
            }
        }
        from.setChanged();
        return true;
    }

    /** Server-validated handler for right-click context menu actions. */
    public static void action(GearActionPayload payload, ServerPlayer player) {
        if (!player.isAlive() || player.isSpectator() || !(player.containerMenu instanceof GearMenu menu) || menu.containerId != payload.containerId()) {
            return;
        }
        int index = payload.slot();
        if (index < 0 || index >= menu.slots.size()) {
            return;
        }
        Slot slot = menu.slots.get(index);
        if (!slot.isActive() || !slot.hasItem() || !slot.mayPickup(player)) {
            return;
        }
        switch (payload.action()) {
            case GearActionPayload.DROP -> {
                ItemStack stack = slot.getItem().copy();
                slot.setByPlayer(ItemStack.EMPTY, stack);
                slot.onTake(player, stack);
                slot.setChanged();
                player.drop(stack, false, Prediction.SERVER_ONLY);
                menu.broadcastChanges();
            }
            case GearActionPayload.DELETE -> {
                ItemStack stack = slot.getItem().copy();
                slot.setByPlayer(ItemStack.EMPTY, stack);
                slot.onTake(player, stack);
                slot.setChanged();
                menu.broadcastChanges();
            }
            case GearActionPayload.UNLOAD -> {
                if (menu.unload(slot, player)) {
                    menu.broadcastChanges();
                }
            }
            case GearActionPayload.EQUIP -> {
                if (menu.equip(slot, player)) {
                    menu.broadcastChanges();
                }
            }
            case GearActionPayload.UNEQUIP -> {
                if (menu.unequip(slot, player)) {
                    menu.broadcastChanges();
                }
            }
            case GearActionPayload.INSTALL -> {
                if (menu.install(slot, player)) {
                    menu.broadcastChanges();
                }
            }
            case GearActionPayload.USE -> {
                if (menu.useItem(slot, player)) {
                    menu.broadcastChanges();
                }
            }
            case GearActionPayload.STRIP -> {
                if (menu.strip(slot, player)) {
                    menu.broadcastChanges();
                }
            }
            default -> {
            }
        }
    }

    private boolean strip(Slot slot, ServerPlayer player) {
        ItemStack stack = slot.getItem();
        if (!GunItem.isGun(stack) && !ArmorItem.isWorn(stack)) {
            return false;
        }
        ItemStack working = stack.copy();
        List<ItemStack> ejected = new ArrayList<>();
        boolean changed = false;
        // Repeatedly unmount optional parts (deepest first) so child attachments on rails/handguards come off cleanly.
        for (int pass = 0; pass < 64; pass++) {
            PartTree tree = GunItem.tree(working);
            GunBuild.Change next = null;
            int bestDepth = -1;
            for (GunBuild.Spot spot : GunBuild.spots(tree)) {
                if (spot.part() == null) {
                    continue;
                }
                GunBuild.Change off = GunBuild.unmount(tree, spot.path());
                if (off != null && spot.path().size() > bestDepth) {
                    bestDepth = spot.path().size();
                    next = off;
                }
            }
            if (next == null) {
                break;
            }
            Magazines.Changed result = Magazines.apply(working, next, ItemStack.EMPTY, List.of());
            working = result.gun();
            ejected.addAll(result.removed());
            changed = true;
        }
        if (!changed) {
            return false;
        }
        slot.setByPlayer(working, stack);
        slot.setChanged();
        for (ItemStack out : ejected) {
            giveBack(out, player);
        }
        playEquipSound(player, working);
        return true;
    }

    private boolean unload(Slot slot, ServerPlayer player) {
        ItemStack stack = slot.getItem();
        if (GunItem.isGun(stack)) {
            PartTree tree = GunItem.tree(stack);
            GunState state = GunItem.state(stack);
            List<String> magPath = detachableMagazinePath(tree);
            boolean changed = false;
            ItemStack working = stack.copy();
            List<ItemStack> ejected = new ArrayList<>();
            if (magPath != null) {
                GunBuild.Change off = GunBuild.unmount(tree, magPath);
                if (off != null) {
                    Magazines.Changed result = Magazines.apply(working, off, ItemStack.EMPTY, List.of());
                    working = result.gun();
                    ejected.addAll(result.removed());
                    changed = true;
                }
            }
            GunState after = GunItem.state(working);
            if (!after.rounds().isEmpty()) {
                for (Rounds.Run run : Rounds.runs(after.rounds())) {
                    ItemStack rounds = Rounds.stack(run.round(), run.count());
                    if (!rounds.isEmpty()) {
                        ejected.add(rounds);
                    }
                }
                after = after.withRounds(List.of());
                changed = true;
            }
            if (!after.chamber().isEmpty()) {
                ItemStack chambered = Rounds.stack(after.chamber(), 1);
                if (!chambered.isEmpty()) {
                    ejected.add(chambered);
                }
                after = after.withChamber("");
                changed = true;
            }
            if (!changed) {
                return false;
            }
            GunItem.setState(working, after);
            slot.setByPlayer(working, stack);
            slot.setChanged();
            for (ItemStack out : ejected) {
                giveBack(out, player);
            }
            return true;
        }
        if (Rounds.capacity(stack) > 0 && !Rounds.in(stack).isEmpty()) {
            ItemStack working = stack.copy();
            List<ItemStack> ejected = new ArrayList<>();
            ItemStack taken;
            while (!(taken = Rounds.takeTop(working)).isEmpty()) {
                ejected.add(taken);
            }
            if (ejected.isEmpty()) {
                return false;
            }
            slot.setByPlayer(working, stack);
            slot.setChanged();
            for (ItemStack out : ejected) {
                giveBack(out, player);
            }
            return true;
        }
        return false;
    }

    private void giveBack(ItemStack stack, ServerPlayer player) {
        if (stack.isEmpty()) {
            return;
        }
        moveItemStackTo(stack, ARMOR + PLATES, ARMOR + HELD, false);
        if (!stack.isEmpty()) {
            moveItemStackTo(stack, ARMOR + IN_BAG, OWN, false);
        }
        if (!stack.isEmpty()) {
            moveItemStackTo(stack, OWN + 27, FAR, false);
        }
        if (!stack.isEmpty() && showsInventory()) {
            moveItemStackTo(stack, OWN, OWN + 27, false);
        }
        if (!stack.isEmpty()) {
            player.drop(stack, false, Prediction.SERVER_ONLY);
        }
    }

    private int equipTarget(ItemStack stack, ServerPlayer player) {
        if (ArmorItem.isWorn(stack)) {
            GunPart part = GunParts.all().get(Rounds.id(stack));
            if (part != null && part.worn() != null) {
                int armorIndex = ArmorItem.SLOTS.indexOf(ArmorItem.slot(part.worn()));
                if (armorIndex >= 0 && armorIndex < ARMOR) {
                    return armorIndex;
                }
            }
            return -1;
        }
        int clothing = ClothingItem.slot(stack);
        if (clothing >= 0) {
            return ARMOR + HELD + clothing;
        }
        int carry = CarryItem.place(stack);
        if (carry >= 0 && Carry.free(player, carry)) {
            return ARMOR + CARRIED + carry;
        }
        return -1;
    }

    private boolean equip(Slot from, ServerPlayer player) {
        if (isWornSlot(from.index)) {
            return false;
        }
        ItemStack stack = from.getItem();
        int targetIndex = equipTarget(stack, player);
        if (targetIndex < 0 || targetIndex >= slots.size()) {
            return false;
        }
        Slot target = slots.get(targetIndex);
        if (!target.mayPlace(stack)) {
            return false;
        }
        ItemStack incoming = stack.copy();
        if (!target.hasItem()) {
            target.setByPlayer(incoming, ItemStack.EMPTY);
            from.setByPlayer(ItemStack.EMPTY, stack);
            target.setChanged();
            from.setChanged();
            playEquipSound(player, incoming);
            return true;
        }
        ItemStack existing = target.getItem().copy();
        if (!target.mayPickup(player) || !from.mayPlace(existing)) {
            return false;
        }
        target.setByPlayer(incoming, existing);
        from.setByPlayer(existing, stack);
        target.setChanged();
        from.setChanged();
        playEquipSound(player, incoming);
        return true;
    }

    private boolean unequip(Slot from, ServerPlayer player) {
        if (!isWornSlot(from.index)) {
            return false;
        }
        ItemStack original = from.getItem().copy();
        ItemStack moving = original.copy();
        moveItemStackTo(moving, ARMOR + PLATES, ARMOR + HELD, false);
        if (!moving.isEmpty() && !(original.getItem() instanceof CarryItem)) {
            moveItemStackTo(moving, ARMOR + IN_BAG, OWN, false);
        }
        if (!moving.isEmpty()) {
            moveItemStackTo(moving, OWN + 27, FAR, false);
        }
        if (!moving.isEmpty() && showsInventory()) {
            moveItemStackTo(moving, OWN, OWN + 27, false);
        }
        if (moving.getCount() == original.getCount()) {
            return false;
        }
        from.setByPlayer(moving.isEmpty() ? ItemStack.EMPTY : moving, original);
        from.onTake(player, original);
        from.setChanged();
        return true;
    }

    private static void playEquipSound(ServerPlayer player, ItemStack stack) {
        String sound = stack.getItem() instanceof ClothingItem && !(stack.getItem() instanceof CarryItem) ? "clothes_on" : "armor_on";
        player.level().playSound(null, player, ModContent.sound(sound), SoundSource.PLAYERS, 0.35F, 1);
    }
}
