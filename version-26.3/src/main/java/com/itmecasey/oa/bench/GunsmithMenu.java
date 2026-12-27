package com.itmecasey.oa.bench;

import com.itmecasey.barelycore.api.menu.BarelyCoreMenu;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Patterns;
import com.itmecasey.oa.gun.Refit;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Magazines;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.recipe.GunsmithingRecipe;
import com.itmecasey.oa.recipe.Pages;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Prediction;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** Working on a gun, at the bench or in the hand. Every change arrives as a button number and is checked against the gun as it is then. */
public class GunsmithMenu extends AbstractContainerMenu {
    public static BarelyCoreMenu<GunsmithMenu, GunsmithRef> TYPE;
    public static final int INVENTORY_X = 8;
    public static final int INVENTORY_Y = 150;
    public static final int GUN_X = 182;
    public static final int GUN_Y = 150;
    private static final int MOUNT = 1;
    private static final int UNMOUNT = 2;
    private static final int MOVE = 3;
    private static final int CLEAN = 4;
    private static final int COLOR = 5;
    /** How much of a gun's wear one cleaning kit takes off. */
    public static final float CLEANS = .5F;
    private static final int MOST_AT_ONCE = 64;
    private static final int MOST_PARTS = 100;
    /** A button number is what to do, the spot, and an inventory slot or a second spot. */
    private static final int BITS = 13;
    private static final int MASK = (1 << BITS) - 1;

    private final GunsmithRef ref;
    private final Inventory inventory;
    private final Container bench;

    public GunsmithMenu(int id, Inventory inventory, GunsmithRef ref) {
        super(TYPE.type(), id);
        this.ref = ref;
        this.inventory = inventory;
        this.bench = !inventory.player.level().isClientSide() && entity() != null ? entity().container() : new SimpleContainer(1);
        if (atBench()) {
            addSlot(new Slot(bench, 0, GUN_X, GUN_Y) {
                @Override
                public boolean mayPlace(ItemStack stack) {
                    return canHold(stack);
                }

                @Override
                public int getMaxStackSize() {
                    return 1;
                }
            });
        }
        for (int i = 0; i < 36; i++) {
            int slot = (i + 9) % 36;
            boolean locked = !atBench() && slot == ref.slot();
            boolean mainInventory = i < 27;
            addSlot(new Slot(inventory, slot, INVENTORY_X + i % 9 * 18, INVENTORY_Y + i / 9 * 18 + (mainInventory ? 0 : 4)) {
                @Override
                public boolean isActive() {
                    return !mainInventory || !Carry.locked(inventory.player);
                }

                @Override
                public boolean mayPickup(Player player) {
                    return !locked && (!mainInventory || !Carry.locked(player));
                }

                @Override
                public boolean mayPlace(ItemStack stack) {
                    return !locked && (!mainInventory || !Carry.locked(inventory.player));
                }
            });
        }
    }

    public static void openBench(ServerPlayer player, GunsmithWorkbenchBlockEntity bench) {
        open(player, Component.translatable("block.oa.gunsmith_workbench"), new GunsmithRef(Optional.of(bench.getBlockPos()), -1));
    }

    /** Opens the gun in the main hand, if there is one. */
    public static void openFieldStrip(ServerPlayer player) {
        if (player.isAlive() && !player.isSpectator() && player.containerMenu == player.inventoryMenu && player.getMainHandItem().getItem() instanceof GunItem) {
            open(player, Component.translatable("container.oa.field_strip"), new GunsmithRef(Optional.empty(), player.getInventory().getSelectedSlot()));
        }
    }

    private static void open(ServerPlayer player, Component title, GunsmithRef ref) {
        TYPE.open(player, title, ref, (id, inventory, who) -> new GunsmithMenu(id, inventory, ref));
    }

    public boolean atBench() {
        return ref.bench().isPresent();
    }

    private GunsmithWorkbenchBlockEntity entity() {
        BlockPos pos = ref.bench().orElse(null);
        return pos != null && inventory.player.level().getBlockEntity(pos) instanceof GunsmithWorkbenchBlockEntity found ? found : null;
    }

    public ItemStack gun() {
        ItemStack stack = atBench() ? bench.getItem(0) : inventory.getItem(ref.slot());
        return canHold(stack) ? stack : ItemStack.EMPTY;
    }

    /** Whether the part on this socket can be changed here. */
    public boolean canWork(GunBuild.Spot spot) {
        return atBench() || spot.socket().fieldStrip();
    }

    public static int mountButton(int spot, int inventorySlot) {
        return MOUNT << 2 * BITS | spot << BITS | inventorySlot;
    }

    public static int unmountButton(int spot) {
        return UNMOUNT << 2 * BITS | spot << BITS;
    }

    public static int moveButton(int from, int to) {
        return MOVE << 2 * BITS | from << BITS | to;
    }

    public static int cleanButton(int inventorySlot) {
        return CLEAN << 2 * BITS | inventorySlot;
    }

    /** Guns, armor and armor plates. */
    private static boolean canHold(ItemStack stack) {
        return stack.getItem() instanceof GunItem || stack.getItem() instanceof ArmorItem || stack.getItem() instanceof ClothingItem;
    }

    /** Whether a color or camouflage can be put on it. */
    public static boolean canColor(ItemStack stack) {
        return ArmorItem.isWorn(stack) || stack.getItem() instanceof ClothingItem;
    }

    /** {@code pattern}: its number in {@link Patterns#NAMES}, or -1 for the colors it was made in. */
    public static int colorButton(int pattern) {
        return COLOR << 2 * BITS | pattern + 1;
    }

    /** The wear of what is on the bench, from 0 to 1. */
    public static float wear(ItemStack stack) {
        return stack.getItem() instanceof ArmorItem ? ArmorItem.worst(stack) : GunItem.state(stack).wear();
    }

    /** Whether this kit takes the wear off that gun or armor. */
    public static boolean isKit(ItemStack kit, ItemStack worn) {
        return kit.is(ModContent.items().get(worn.getItem() instanceof ArmorItem ? "armor_repair_kit" : "cleaning_kit"));
    }

    /** The same gun or armor after one kit. */
    public static ItemStack cleaned(ItemStack worn) {
        ItemStack changed = worn.copy();
        if (worn.getItem() instanceof ArmorItem) {
            ArmorItem.mend(changed, CLEANS);
        } else {
            GunItem.setState(changed, GunItem.state(worn).withWear(GunItem.state(worn).wear() - CLEANS));
        }
        return changed;
    }

    /** Makes something from the inventory at the bench this player has open. */
    public static void make(CraftPayload wanted, ServerPlayer player) {
        GunsmithingRecipe recipe = Pages.recipe(player.level().getServer(), wanted.recipe());
        if (recipe == null || !OaConfig.crafting.get() || !(player.containerMenu instanceof GunsmithMenu menu) || !menu.atBench() || !menu.stillValid(player) || player.isSpectator()) {
            return;
        }
        int made = 0;
        while (made < Math.min(wanted.times(), MOST_AT_ONCE) && recipe.pay(player.getInventory(), true)) {
            made++;
        }
        for (int i = 0; i < made; i++) {
            player.getInventory().placeItemBackInInventory(recipe.result().create(), Prediction.SERVER_ONLY);
        }
        if (made > 0) {
            menu.sound("bench_make");
            menu.broadcastChanges();
        }
    }

    /** Turns the gun on the bench into another build of the same gun, or starts it on an empty bench. What there is goes on; the rest stays missing. */
    public static void refit(RefitPayload wanted, ServerPlayer player) {
        if (!(player.containerMenu instanceof GunsmithMenu menu) || !menu.atBench() || !menu.stillValid(player) || player.isSpectator()) {
            return;
        }
        ItemStack gun = menu.gun();
        int[] taken = new int[36];
        boolean fresh = gun.isEmpty();
        if (fresh) {
            gun = menu.bench.getItem(0).isEmpty() ? menu.take(wanted.gun().part(), new ArrayList<>(), taken, player.hasInfiniteMaterials()) : ItemStack.EMPTY;
        }
        if (gun.isEmpty() || !canHold(gun) || !GunItem.tree(gun).part().equals(wanted.gun().part())) {
            return;
        }
        Refit refit = Refit.between(GunItem.tree(gun), wanted.gun());
        if (refit.on().size() > MOST_PARTS || !fresh && refit.on().isEmpty() && refit.off().isEmpty()) {
            return;
        }
        ItemStack changed = gun.copy();
        List<ItemStack> loose = new ArrayList<>();
        for (List<String> path : refit.off()) {
            Magazines.Changed next = Magazines.apply(changed, GunBuild.unmount(GunItem.tree(changed), path), ItemStack.EMPTY, path);
            changed = next.gun();
            loose.addAll(next.removed());
        }
        for (Refit.Step step : refit.on()) {
            // nothing goes on where the part it sits on is missing
            GunBuild.Change change = GunBuild.mount(GunItem.tree(changed), step.path(), step.part());
            ItemStack used = change == null ? ItemStack.EMPTY : menu.take(step.part(), loose, taken, player.hasInfiniteMaterials());
            if (used.isEmpty()) {
                continue;
            }
            Magazines.Changed next = Magazines.apply(changed, change, used, step.path());
            changed = next.gun();
            loose.addAll(next.removed());
        }
        for (int i = 0; i < taken.length; i++) {
            menu.inventory.getItem(i).shrink(taken[i]);
        }
        ArmorItem.fit(changed);
        menu.setGun(changed);
        loose.forEach(part -> menu.inventory.placeItemBackInInventory(part, Prediction.SERVER_ONLY));
        menu.sound("bench_mount");
        menu.broadcastChanges();
    }

    /** One of these: from what just came off, or from the inventory. {@code taken} counts what is used of each slot. */
    private ItemStack take(String part, List<ItemStack> loose, int[] taken, boolean free) {
        for (int i = 0; i < loose.size(); i++) {
            if (Rounds.id(loose.get(i)).equals(part)) {
                return loose.remove(i);
            }
        }
        for (int i = 0; i < taken.length; i++) {
            ItemStack stack = inventory.getItem(i);
            if (stack.getCount() > taken[i] && Rounds.id(stack).equals(part)) {
                taken[i]++;
                return stack.copyWithCount(1);
            }
        }
        return free && GunParts.all().containsKey(part) ? GunItem.stack(new PartTree(part)) : ItemStack.EMPTY;
    }

    private void sound(String name) {
        Player player = inventory.player;
        player.level().playSound(null, player, ModContent.sound(name), SoundSource.PLAYERS, .7F, 1);
    }

    private void setGun(ItemStack gun) {
        if (atBench()) {
            bench.setItem(0, gun);
        } else {
            inventory.setItem(ref.slot(), gun);
        }
    }

    private boolean clean(ItemStack gun, ItemStack kit) {
        if (!atBench() || !isKit(kit, gun) || wear(gun) <= 0) {
            return false;
        }
        kit.shrink(1);
        setGun(cleaned(gun));
        sound("clean");
        broadcastChanges();
        return true;
    }

    private boolean color(ItemStack worn, int pattern) {
        String name = pattern < 0 ? null : pattern < Patterns.NAMES.size() ? Patterns.NAMES.get(pattern) : "";
        if (!atBench() || !canColor(worn) || "".equals(name) || Objects.equals(name, worn.get(ModContent.PATTERN))) {
            return false;
        }
        ItemStack changed = worn.copy();
        changed.set(ModContent.PATTERN, name);
        setGun(changed);
        broadcastChanges();
        return true;
    }

    @Override
    public boolean clickMenuButton(Player player, int id) {
        ItemStack gun = gun();
        if (gun.isEmpty() || id < 0) {
            return false;
        }
        if (id >> 2 * BITS == CLEAN) {
            return (id & MASK) < 36 && clean(gun, inventory.getItem(id & MASK));
        }
        if (id >> 2 * BITS == COLOR) {
            return color(gun, (id & MASK) - 1);
        }
        PartTree tree = GunItem.tree(gun);
        List<GunBuild.Spot> spots = GunBuild.spots(tree);
        int index = id >> BITS & MASK;
        int action = id >> 2 * BITS;
        int other = id & MASK;
        if (index >= spots.size() || !canWork(spots.get(index))) {
            return false;
        }
        GunBuild.Change change;
        ItemStack used = ItemStack.EMPTY;
        if (action == MOUNT) {
            if (other >= 36 || !atBench() && other == ref.slot()) {
                return false;
            }
            used = inventory.getItem(other);
            change = used.isEmpty() ? null : GunBuild.mount(tree, spots.get(index), BuiltInRegistries.ITEM.getKey(used.getItem()).toString());
        } else if (action == UNMOUNT) {
            change = GunBuild.unmount(tree, spots.get(index).path());
        } else if (action == MOVE) {
            PartTree moved = other >= spots.size() || !canWork(spots.get(other)) ? null : GunBuild.move(tree, spots.get(index).path(), spots.get(other));
            if (moved == null) {
                return false;
            }
            setGun(Magazines.move(gun, moved, spots.get(index).path(), spots.get(other).path()));
            sound("bench_mount");
            broadcastChanges();
            return true;
        } else {
            return false;
        }
        if (change == null) {
            return false;
        }
        Magazines.Changed changed = Magazines.apply(gun, change, used, spots.get(index).path());
        used.shrink(1);
        ArmorItem.fit(changed.gun());
        setGun(changed.gun());
        changed.removed().forEach(part -> inventory.placeItemBackInInventory(part, Prediction.SERVER_ONLY));
        sound(action == UNMOUNT ? "bench_remove" : "bench_mount");
        broadcastChanges();
        return true;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!atBench() || !slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack before = stack.copy();
        if (!(index == 0 ? moveItemStackTo(stack, 1, slots.size(), true) : moveItemStackTo(stack, 0, 1, false))) {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) {
            slot.setByPlayer(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        return before;
    }

    @Override
    public boolean stillValid(Player player) {
        BlockPos pos = ref.bench().orElse(null);
        return pos == null ? !gun().isEmpty() : entity() != null && player.distanceToSqr(pos.getX() + .5, pos.getY() + .5, pos.getZ() + .5) <= 64;
    }
}
