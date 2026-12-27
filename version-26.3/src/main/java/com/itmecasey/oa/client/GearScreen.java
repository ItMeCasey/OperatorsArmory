package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.api.client.ItemMenus;
import com.itmecasey.oa.bench.GearActionPayload;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.ItemActionRules;
import com.itmecasey.oa.item.Carry;
import com.mojang.blaze3d.platform.InputConstants;
import java.util.Locale;
import net.minecraft.resources.Identifier;
import java.util.function.IntSupplier;
import net.minecraft.client.renderer.RenderPipelines;
import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.api.client.GearTabs;
import java.util.ArrayList;
import java.util.function.IntConsumer;
import java.util.function.IntSupplier;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.gui.components.AbstractWidget;
import com.itmecasey.barelycore.api.gui.Glyph;
import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.Panels;
import com.itmecasey.barelycore.api.client.screen.CoreContainerScreen;
import com.itmecasey.barelycore.api.client.widget.GlyphButton;
import com.itmecasey.barelycore.api.client.widget.ScrollBar;
import com.itmecasey.barelycore.api.client.widget.Scroller;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.bench.GearMenu;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Pouches;
import java.util.List;
import java.util.function.Predicate;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.joml.Quaternionf;

/** The player with what they wear and their weapons, what the rig, backpack and secure container hold, and beside it the container that is open or the inventory. */
public final class GearScreen extends CoreContainerScreen<GearMenu> {
    /** What the empty slots for clothing show, in the order of {@link com.itmecasey.oa.item.Wardrobe#SLOTS}. */
    private static final List<Glyph> CLOTHES = List.of(Glyph.HELMET, Glyph.EYE, Glyph.PERSON, Glyph.SHIRT, new Glyph(ModInfo.ID, "glove"), Glyph.SOUND_ON);
    /** The same for the rig, the backpack and the secure container. */
    private static final List<Glyph> CARRY = List.of(new Glyph(ModInfo.ID, "rig"), Glyph.BACKPACK, Glyph.LOCK);
    /** The item that stands over the pockets of a rig that are made for one kind of thing. */
    /** A gun seen from its side. */
    private static final Quaternionf SIDE = GunView.rotation(-90, 0);
    /** What the empty places are called, in the order of {@link com.itmecasey.oa.item.ArmorItem#SLOTS} and then {@link com.itmecasey.oa.item.Wardrobe#SLOTS}. */
    private static final List<String> PLACES = List.of("helmet", "vest", "trousers", "boots", "hat", "eyes", "face", "top", "hands", "ears");
    private static final List<String> BAGS = List.of("rig", "backpack", "secure");
    private static final int WIDTH = 536;
    private static final int HEIGHT = 268;
    /** The line of current stats, under the weapon cards. */
    private static final int STATS_Y = GearMenu.WEAPON_Y + GearMenu.WEAPON_H + 8;
    private static final int VIEW_X = GearMenu.LEFT + GearMenu.NEXT;
    private static final int VIEW_W = GearMenu.CLOTHES_X - 2 - VIEW_X;
    private static final int VIEW_H = 4 * GearMenu.NEXT + GearMenu.CELL;
    private static final int CARRY_W = 203;
    private static final int INVENTORY_W = GearMenu.COLUMNS * 18;
    private static final int LIT = 0x40FFFFFF;
    /** The player's hydration from 0 to 100, for Operator's Infirmary to give; below 0 while nothing does. */
    public static IntSupplier hydration = () -> -1;

    private final Inventory inventory;
    private Scroller scroller;
    private Scroller groups;
    /** The height of the slots of an opened container that are seen. */
    private int list = 11 * 18;
    private int content;
    private int asked;
    /** The tabs other mods add, and which is chosen: 0 is the player, the rest count into {@link #others}. */
    private List<GearTabs.Tab> others = List.of();
    private int tab;
    private LabeledTabBar tabBar;
    private final List<AbstractWidget> mine = new ArrayList<>();
    private final ItemOverlays overlays = new ItemOverlays();

    public GearScreen(GearMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title, WIDTH, HEIGHT);
        this.inventory = inventory;
    }

    private int rows() {
        return (menu.size() + GearMenu.COLUMNS - 1) / GearMenu.COLUMNS;
    }

    /** As high as the gear and the opened container need, up to what the window has; beyond that they scroll. */
    private int needed() {
        int gear = GearMenu.TOP + menu.arrange(0, Integer.MAX_VALUE) + 4;
        int loot = GearMenu.TOP + GearMenu.TITLE + rows() * 18 + 6;
        int tabReserve = GearTabs.shown().isEmpty() ? 0 : LabeledTabBar.TAB_HEIGHT;
        return Math.min(Math.max(HEIGHT, minecraft.getWindow().getGuiScaledHeight() - 16 - tabReserve), Math.max(HEIGHT, Math.max(gear, loot)));
    }

    @Override
    protected void init() {
        imageHeight = needed();
        super.init();
    }

    private int bottom() {
        return imageHeight - 4;
    }

    @Override
    protected void initWidgets() {
        int rows = (bottom() - GearMenu.TOP - GearMenu.TITLE - 2) / 18;
        menu.show(rows);
        list = rows * 18;
        int at = scroller == null ? 0 : scroller.value();
        scroller = new Scroller(() -> rows() * 18, list, 18);
        scroller.to(at);
        groups = new Scroller(() -> content, bottom() - GearMenu.TOP, 18);
        mine.clear();
        mine.add(addRenderableWidget(new ScrollBar(panelLeft() + GearMenu.INVENTORY_X + INVENTORY_W, panelTop() + GearMenu.TOP + GearMenu.TITLE, list, scroller)));
        mine.add(addRenderableWidget(new ScrollBar(panelLeft() + GearMenu.CARRY_X + CARRY_W + 1, panelTop() + GearMenu.TOP, bottom() - GearMenu.TOP, groups)));
        content = menu.arrange(0, bottom());
        StatsWindow stats = addRenderableWidget(new StatsWindow(menu, inventory.player));
        mine.add(addRenderableWidget(GlyphButton.plain(panelLeft() + GearMenu.LEFT + 124, panelTop() + STATS_Y + 9, 16, Glyph.INFO, () -> false, stats::open, text("stats"))));
        others = GearTabs.shown();
        tab = Math.min(tab, others.size());
        tabBar = null;
        if (!others.isEmpty()) {
            List<LabeledTab> tabs = new ArrayList<>();
            tabs.add(new LabeledTab(Glyph.PERSON, text("player")));
            others.forEach(other -> tabs.add(new LabeledTab(other.glyph(), other.name())));
            int barX = panelLeft();
            int barW = WIDTH;
            int barY = Math.max(2, panelTop() - LabeledTabBar.TAB_HEIGHT);
            tabBar = addRenderableWidget(new LabeledTabBar(barX, barY, barW, tabs, () -> tab, chosen -> {
                if (chosen != tab && chosen > 0) {
                    others.get(chosen - 1).content().shown();
                }
                tab = chosen;
            }));
        }
    }

    @Override
    protected void updateWidgets() {
        if (needed() != imageHeight) { // a bag went on or came off, or the container's size arrived
            rebuildWidgets();
        } else if (!others.equals(GearTabs.shown())) {
            tab = 0;
            rebuildWidgets();
        }
        mine.forEach(widget -> widget.visible = tab == 0);
        if (tabBar != null) {
            tabBar.setX(panelLeft());
            tabBar.setY(Math.max(2, panelTop() - LabeledTabBar.TAB_HEIGHT));
        }
        content = menu.arrange(Math.round(groups.value() / 18F) * 18, bottom());
        int row = Math.round(scroller.value() / 18F);
        if (row != asked) {
            asked = row;
            sendButton(row);
        }
    }

    /** The wheel works over all of the opened container, not only over the bar. */
    @Override
    public boolean mouseScrolled(double x, double y, double scrollX, double scrollY) {
        if (overlays.scroll(x, y, scrollY)) {
            return true;
        }
        if (super.mouseScrolled(x, y, scrollX, scrollY)) {
            return true;
        }
        if (tab > 0) {
            if (inside(x, y)) {
                others.get(tab - 1).content().scroll(area(), x, y, scrollY);
            }
            return true;
        }
        if (scroller.overflow() > 0 && x >= panelLeft() + GearMenu.INVENTORY_X && x < panelLeft() + GearMenu.INVENTORY_X + INVENTORY_W) {
            scroller.wheel(scrollY);
            return true;
        }
        if (groups.overflow() > 0 && x >= panelLeft() + GearMenu.CARRY_X && x < panelLeft() + GearMenu.CARRY_X + CARRY_W) {
            groups.wheel(scrollY);
            return true;
        }
        return false;
    }

    private GearTabs.Area area() {
        return new GearTabs.Area(panelLeft() + 4, panelTop() + GearMenu.TOP, WIDTH - 8, imageHeight - GearMenu.TOP - 4);
    }

    private boolean inside(double x, double y) {
        GearTabs.Area area = area();
        return x >= area.x() && x < area.x() + area.width() && y >= area.y() && y < area.y() + area.height();
    }

    @Override
    public boolean keyPressed(net.minecraft.client.input.KeyEvent event) { // core-bypass: the screen's own key event
        if (event.isEscape() && overlays.escape()) {
            return true;
        }
        // the key that opened it closes it; a screen would otherwise use Tab to move between its buttons
        if (OaClient.GEAR.matches(event)) {
            onClose();
            return true;
        }
        return super.keyPressed(event);
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean twice) {
        if (overlays.click(event.x(), event.y(), event.button())) {
            return true;
        }
        if (tab > 0 && inside(event.x(), event.y())) {
            others.get(tab - 1).content().click(area(), event.x(), event.y(), event.button());
            return true;
        }
        if (tab == 0 && event.button() == InputConstants.MOUSE_BUTTON_RIGHT && Carry.locked(inventory.player) && !event.hasShiftDown()) {
            Slot slot = slotAt(event.x(), event.y());
            if (slot != null && slot.isActive() && slot.hasItem() && !(slot instanceof GearMenu.Seen seen && menu.hidden(seen.number()))) {
                openItemMenu(slot, (int) event.x(), (int) event.y());
                return true;
            }
        }
        return super.mouseClicked(event, twice);
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double dx, double dy) {
        if (overlays.drag(event.x(), event.y())) {
            return true;
        }
        return super.mouseDragged(event, dx, dy);
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        if (overlays.release()) {
            return true;
        }
        return super.mouseReleased(event);
    }

    private @org.jspecify.annotations.Nullable Slot slotAt(double mouseX, double mouseY) {
        for (Slot slot : menu.slots) {
            if (slot.isActive() && isHovering(slot.x, slot.y, 16, 16, mouseX, mouseY)) {
                return slot;
            }
        }
        return null;
    }

    private void openItemMenu(Slot slot, int mx, int my) {
        ItemStack stack = slot.getItem().copy();
        boolean locked = Carry.locked(inventory.player);
        boolean worn = menu.isWornSlot(slot.index);
        ItemActionRules.ItemFacts facts = menu.facts(stack, slot.index);
        List<ItemOverlays.MenuEntry> entries = new ArrayList<>();
        for (ItemActionRules.BuiltIn act : ItemActionRules.topActions(facts)) {
            switch (act) {
                case INSPECT -> entries.add(new ItemOverlays.MenuEntry(text("menu.inspect"), true, false, false,
                        () -> overlays.openInspect(mx, my, width, height, stack, inventory.player)));
                case VIEW -> entries.add(new ItemOverlays.MenuEntry(text("menu.view"), true, false, false,
                        () -> overlays.openViewer(width, height, stack, inventory.player)));
                case USE -> entries.add(new ItemOverlays.MenuEntry(text("menu.use"), true, false, false,
                        () -> BarelyCorePayloads.sendToServer(new GearActionPayload(menu.containerId, slot.index, GearActionPayload.USE))));
                case INSTALL -> entries.add(new ItemOverlays.MenuEntry(text("menu.install"), true, false, false,
                        () -> BarelyCorePayloads.sendToServer(new GearActionPayload(menu.containerId, slot.index, GearActionPayload.INSTALL))));
                case UNLOAD -> entries.add(new ItemOverlays.MenuEntry(text("menu.unload"), true, false, false,
                        () -> BarelyCorePayloads.sendToServer(new GearActionPayload(menu.containerId, slot.index, GearActionPayload.UNLOAD))));
                case STRIP -> entries.add(new ItemOverlays.MenuEntry(text("menu.strip"), true, false, false,
                        () -> BarelyCorePayloads.sendToServer(new GearActionPayload(menu.containerId, slot.index, GearActionPayload.STRIP))));
                case EQUIP -> entries.add(new ItemOverlays.MenuEntry(text("menu.equip"), true, false, false,
                        () -> BarelyCorePayloads.sendToServer(new GearActionPayload(menu.containerId, slot.index, GearActionPayload.EQUIP))));
                case UNEQUIP -> entries.add(new ItemOverlays.MenuEntry(text("menu.unequip"), true, false, false,
                        () -> BarelyCorePayloads.sendToServer(new GearActionPayload(menu.containerId, slot.index, GearActionPayload.UNEQUIP))));
                default -> {
                }
            }
        }
        ItemMenus.Context ctx = new ItemMenus.Context(slot, stack, locked, worn, menu.containerId);
        List<ItemMenus.Action> external = ItemMenus.actions(ctx);
        for (int i = 0; i < external.size(); i++) {
            ItemMenus.Action ext = external.get(i);
            entries.add(new ItemOverlays.MenuEntry(ext.label(), ext.enabled(), i == 0, false, () -> ext.onClick().accept(ctx)));
        }
        entries.add(new ItemOverlays.MenuEntry(text("menu.drop"), true, true, false,
                () -> BarelyCorePayloads.sendToServer(new GearActionPayload(menu.containerId, slot.index, GearActionPayload.DROP))));
        entries.add(new ItemOverlays.MenuEntry(text("delete"), true, false, true,
                () -> overlays.openDeleteConfirm(width, height, stack,
                        () -> BarelyCorePayloads.sendToServer(new GearActionPayload(menu.containerId, slot.index, GearActionPayload.DELETE)))));
        overlays.openMenu(mx, my, width, height, entries);
    }

    @Override
    protected void extractTooltip(GuiGraphicsExtractor graphics, int mouseX, int mouseY) {
        if (!overlays.hasAny()) {
            super.extractTooltip(graphics, mouseX, mouseY);
        }
    }

    private static Component text(String key) {
        return Component.translatable("gui.oa." + key);
    }

    @Override
    protected void drawBackground(Canvas canvas, int mouseX, int mouseY, float partialTick) {
        int x = panelLeft();
        int y = panelTop();
        Panels.panel(canvas, x, y, WIDTH, imageHeight);
        if (tabBar != null) {
            tabBar.draw(canvas, mouseX, mouseY);
        }
        if (tab > 0) {
            return;
        }
        Panels.field(canvas, x + VIEW_X, y + GearMenu.TOP, VIEW_W, VIEW_H);
        InventoryScreen.extractEntityInInventoryFollowsMouse(canvas.raw(), x + VIEW_X + 1, y + GearMenu.TOP + 1, x + VIEW_X + VIEW_W - 1, y + GearMenu.TOP + VIEW_H - 1, 58, .0625F, mouseX, mouseY, inventory.player);
        for (Slot slot : menu.slots) {
            GearMenu.Cell cell = menu.cell(slot.index);
            if (menu.away(slot.index)) {
                continue;
            }
            if (cell != null) {
                cell(canvas, slot, cell, x + cell.x(), y + cell.y());
            } else if (slot.isActive()) {
                Panels.slot(canvas, x + slot.x - 1, y + slot.y - 1);
            }
        }
        if (menu.name() == null && !menu.showsInventory()) {
            Panels.field(canvas, x + GearMenu.INVENTORY_X - 1, y + GearMenu.TOP + GearMenu.TITLE, INVENTORY_W, list);
        }
    }

    private void cell(Canvas canvas, Slot slot, GearMenu.Cell cell, int x, int y) {
        Panels.field(canvas, x, y, cell.width(), cell.height());
        if (slot.hasItem()) {
            if (GearMenu.hotbar(slot.index) >= 0 && GunItem.isGun(slot.getItem())) {
                GunBox box = GunBox.of(GunItem.tree(slot.getItem()));
                float scale = 16 * Math.min((cell.width() - 6) / box.length(), (cell.height() - 18) / box.height());
                GunView.model(canvas, slot.getItem(), box, scale, SIDE, x + 1, y + 6, cell.width() - 2, cell.height() - 12);
            }
        } else if (slot instanceof GearMenu.Own own) {
            Glyph glyph = own.clothing() >= 0 ? CLOTHES.get(own.clothing()) : CARRY.get(own.carrying());
            int size = cell.width() > GearMenu.CELL ? 16 : 12;
            canvas.glyphIn(glyph, x + (cell.width() - size) / 2, y + (cell.height() - size) / 2, size, size, canvas.color(Color.TEXT_MUTED));
        }
    }

    /** Things in the large places are drawn as large as the place. */
    @Override
    protected void extractSlot(GuiGraphicsExtractor graphics, Slot slot, int mouseX, int mouseY) {
        if (tab > 0) {
            return;
        }
        GearMenu.Cell cell = menu.cell(slot.index);
        if (cell == null) {
            super.extractSlot(graphics, slot, mouseX, mouseY);
            return;
        }
        boolean weapon = GearMenu.hotbar(slot.index) >= 0;
        if (!weapon || !GunItem.isGun(slot.getItem())) {
            float scale = !slot.hasItem() ? 1 : cell.width() == GearMenu.CELL ? 1.375F : 2;
            graphics.pose().pushMatrix();
            graphics.pose().translate(slot.x + 8, slot.y + 8);
            graphics.pose().scale(scale, scale);
            graphics.pose().translate(-slot.x - 8, -slot.y - 8);
            super.extractSlot(graphics, slot, mouseX, mouseY);
            graphics.pose().popMatrix();
        }
        if (isHovering(slot.x, slot.y, 16, 16, mouseX, mouseY)) {
            graphics.fill(cell.x() + 1, cell.y() + 1, cell.x() + cell.width() - 1, cell.y() + cell.height() - 1, LIT);
        }
    }

    /** The whole frame of a large place takes clicks, not only the slot in its middle. */
    @Override
    protected boolean isHovering(int left, int top, int w, int h, double mouseX, double mouseY) {
        if (tab > 0) {
            return false;
        }
        for (Slot slot : menu.slots) {
            GearMenu.Cell cell = slot.x == left && slot.y == top && w == 16 && h == 16 && slot.isActive() ? menu.cell(slot.index) : null;
            if (cell != null) {
                return super.isHovering(cell.x() + 1, cell.y() + 1, cell.width() - 2, cell.height() - 2, mouseX, mouseY);
            }
        }
        return super.isHovering(left, top, w, h, mouseX, mouseY);
    }

    /** The title of a group, with something at its right end. */
    private static void title(Canvas canvas, Component name, Component value, int x, int y, int width) {
        canvas.fill(x, y, x + width, y + GearMenu.TITLE - 2, canvas.color(Color.SLOT));
        canvas.fill(x, y, x + 2, y + GearMenu.TITLE - 2, canvas.color(Color.ACCENT));
        int valueW = canvas.textWidth(value);
        int maxNameW = Math.max(0, width - 8 - (valueW > 0 ? valueW + 4 : 0));
        String shown = canvas.font().plainSubstrByWidth(name.getString(), maxNameW);
        canvas.text(Component.literal(shown), x + 5, y + 1, canvas.color(Color.TEXT));
        if (valueW > 0) {
            canvas.text(value, x + width - 3 - valueW, y + 1, canvas.color(Color.TEXT_MUTED));
        }
    }

    /** How many of these slots have something in them, of those that are there. */
    private Component used(Predicate<GearMenu.Own> which) {
        List<GearMenu.Own> there = menu.slots.stream().filter(s -> s instanceof GearMenu.Own own && which.test(own) && own.there()).map(s -> (GearMenu.Own) s).toList();
        return there.isEmpty() ? Component.empty() : Component.literal(there.stream().filter(Slot::hasItem).count() + "/" + there.size());
    }

    /** How many of the 7 pocket (hotbar 3–9) slots hold an item. */
    private Component usedPockets() {
        List<Slot> pockets = menu.slots.stream().filter(s -> GearMenu.hotbar(s.index) >= 2).toList();
        return pockets.isEmpty() ? Component.empty() : Component.literal(pockets.stream().filter(Slot::hasItem).count() + "/" + pockets.size());
    }

    /** Half as large, from its top left corner and without a shadow, which light looks would smear. */
    private static void small(Canvas canvas, Component text, int x, int y, int color) {
        small(canvas, text, x, y, 0, color);
    }

    private static void small(Canvas canvas, Component text, int x, int y, int shift, int color) {
        canvas.raw().pose().pushMatrix();
        canvas.raw().pose().translate(x, y);
        canvas.raw().pose().scale(.5F, .5F);
        canvas.text(text, shift, 0, color);
        canvas.raw().pose().popMatrix();
    }

    /** The same from its top right corner. */
    private static void smallRight(Canvas canvas, Component text, int x, int y, int color) {
        small(canvas, text, x, y, -canvas.textWidth(text), color);
    }

    @Override
    protected void drawOver(Canvas canvas, int mouseX, int mouseY) {
        if (tab > 0) {
            // drawn here in the window's own pixels, as the content is told them
            canvas.raw().pose().pushMatrix();
            canvas.raw().pose().translate(-panelLeft(), -panelTop());
            others.get(tab - 1).content().draw(canvas, area(), mouseX, mouseY, 0);
            canvas.raw().pose().popMatrix();
            return;
        }
        int muted = canvas.color(Color.TEXT_MUTED);
        int color = canvas.color(Color.TEXT);
        int pocketsTop = menu.pocketsTop();
        if (pocketsTop >= GearMenu.TOP && pocketsTop + GearMenu.TITLE <= bottom()) {
            title(canvas, text("pockets"), usedPockets(), GearMenu.CARRY_X, pocketsTop, CARRY_W);
        }
        for (Slot slot : menu.slots) {
            if (menu.away(slot.index)) {
                continue;
            }
            GearMenu.Cell cell = menu.cell(slot.index);
            int key = GearMenu.hotbar(slot.index);
            if (key >= 0) {
                if (cell == null) {
                    if (slot.y - 6 >= GearMenu.TOP) {
                        Component label = Component.literal(String.valueOf(key + 1));
                        small(canvas, label, slot.x + 8, slot.y - 6, -canvas.textWidth(label) / 2, muted);
                    }
                } else {
                    weapon(canvas, slot, cell, key);
                }
            } else if (slot instanceof GearMenu.Own own && own.carrying() >= 0) {
                int place = own.carrying();
                // without a rig the pockets there are those of the armor
                ItemStack from = place > 0 || slot.hasItem() || menu.pouches().isEmpty() ? slot.getItem() : inventory.player.getItemBySlot(ArmorItem.SLOTS.get(menu.pouches().getFirst().on()));
                if (menu.top(place) < GearMenu.TOP || menu.top(place) + GearMenu.TITLE > bottom()) {
                    continue;
                }
                title(canvas, from.isEmpty() ? text(BAGS.get(place)) : from.getHoverName(), used(o -> o.group() == place), GearMenu.CARRY_X, menu.top(place), CARRY_W);
            } else if (cell != null && !slot.hasItem()) {
                small(canvas, text(PLACES.get(slot instanceof GearMenu.Own own ? 4 + own.clothing() : slot.index)), cell.x() + 2, cell.y() + 2, muted);
            }
        }
        stats(canvas);
        needs(canvas);
        if (menu.hasPlates()) {
            if (menu.top(0) >= GearMenu.TOP) {
                small(canvas, text("plates"), GearMenu.PLATE_X, menu.top(0) + GearMenu.POUCH_Y - GearMenu.TOP - 6, muted);
            }
        }
        if (menu.name() != null) {
            Component count = menu.size() > 0 ? Component.literal(menu.filled() + "/" + menu.size()) : Component.empty();
            title(canvas, menu.name(), count, GearMenu.INVENTORY_X - 1, GearMenu.TOP, INVENTORY_W);
        } else if (menu.showsInventory()) {
            title(canvas, text("inventory"), Component.empty(), GearMenu.INVENTORY_X - 1, GearMenu.TOP, INVENTORY_W);
        } else {
            title(canvas, text("loot"), Component.empty(), GearMenu.INVENTORY_X - 1, GearMenu.TOP, INVENTORY_W);
        }
        for (Slot slot : menu.slots) {
            if (slot instanceof GearMenu.Seen seen && seen.isActive() && menu.hidden(seen.number())) {
                boolean now = seen.number() == menu.next();
                canvas.fill(slot.x, slot.y, slot.x + 16, slot.y + 16, canvas.color(Color.BUTTON));
                canvas.glyphIn(now ? Glyph.SEARCH : Glyph.QUESTION, slot.x, slot.y, 16, 16, now ? color : muted);
                if (now) {
                    canvas.fill(slot.x, slot.y + 14, slot.x + 16 * menu.percent() / 100, slot.y + 16, canvas.color(Color.ACCENT));
                }
            }
        }
        if (overlays.hasAny()) {
            canvas.raw().pose().pushMatrix();
            canvas.raw().pose().translate(-panelLeft(), -panelTop());
            overlays.draw(canvas, mouseX + panelLeft(), mouseY + panelTop());
            canvas.raw().pose().popMatrix();
        }
    }

    /** Weight, and the armor level of head, chest and legs, each behind its glyph. */
    private void stats(Canvas canvas) {
        int x = GearMenu.LEFT;
        x = stat(canvas, Glyph.BALANCE, Component.translatable("gui.oa.weight", String.format(Locale.ROOT, "%.1f", menu.weight())), x, 58);
        Glyph[] glyphs = {Glyph.HELMET, Glyph.SHIRT, Glyph.LEGGINGS};
        Armor.Zone[] zones = {Armor.Zone.HEAD, Armor.Zone.CHEST, Armor.Zone.THIGHS};
        for (int i = 0; i < zones.length; i++) {
            int level = StatsWindow.level(inventory.player, zones[i]);
            x = stat(canvas, glyphs[i], Component.literal(level == 0 ? "-" : String.valueOf(level)), x, 28);
        }
    }

    /** Food and hydration, on the line under the armor. */
    private void needs(Canvas canvas) {
        int y = STATS_Y + 12;
        canvas.glyphIn(Glyph.ENERGY, GearMenu.LEFT, y, 8, 8, canvas.color(Color.TEXT_MUTED));
        canvas.text(Component.literal(inventory.player.getFoodData().getFoodLevel() + "/20"), GearMenu.LEFT + 11, y, canvas.color(Color.TEXT));
        int water = hydration.getAsInt();
        canvas.glyphIn(Glyph.FLUID, GearMenu.LEFT + 58, y, 8, 8, canvas.color(Color.TEXT_MUTED));
        canvas.text(Component.literal(water < 0 ? "-" : water + "%"), GearMenu.LEFT + 69, y, canvas.color(Color.TEXT));
    }

    private static int stat(Canvas canvas, Glyph glyph, Component value, int x, int width) {
        canvas.glyphIn(glyph, x, STATS_Y, 8, 8, canvas.color(Color.TEXT_MUTED));
        canvas.text(value, x + 11, STATS_Y, canvas.color(Color.TEXT));
        return x + width;
    }

    private static void weapon(Canvas canvas, Slot slot, GearMenu.Cell cell, int key) {
        int muted = canvas.color(Color.TEXT_MUTED);
        small(canvas, Component.literal(String.valueOf(key + 1)), cell.x() + 2, cell.y() + 2, muted);
        if (!slot.hasItem()) {
            return;
        }
        ItemStack stack = slot.getItem();
        String name = canvas.font().plainSubstrByWidth(stack.getHoverName().getString(), 2 * (cell.width() - 12));
        smallRight(canvas, Component.literal(name), cell.x() + cell.width() - 2, cell.y() + 2, canvas.color(Color.TEXT));
        GunPart magazine = GunItem.isGun(stack) ? GunItem.magazine(GunItem.tree(stack)) : null;
        if (magazine != null) {
            smallRight(canvas, Component.literal(GunItem.state(stack).rounds().size() + "/" + magazine.capacity()), cell.x() + cell.width() - 2, cell.y() + cell.height() - 6, muted);
        }
    }

    private record LabeledTab(Glyph glyph, Component label) {
    }

    /** Readable labeled tabs across the GearScreen header in Departures/Terminal charcoal + amber style. */
    // core-bypass: custom labeled icon tab bar styled for GearScreen header
    private static final class LabeledTabBar extends AbstractWidget {
        private static final int TAB_HEIGHT = 16;
        private static final int TAB_GAP = 2;
        private static final int GLYPH_SIZE = 8;
        private static final int ICON_GAP = 3;
        private static final int PAD_X = 5;
        private static final int MIN_TAB_W = 28;

        private static final int BG_ACTIVE = 0xFF202024;
        private static final int BG_INACTIVE = 0xFF141417;
        private static final int BG_HOVER = 0xFF1C1C20;
        private static final int BORDER_AMBER = 0xFFE5A13B;
        private static final int BORDER_INACTIVE = 0xFF3A3A40;
        private static final int BORDER_HOVER = 0xFF706554;
        private static final int TEXT_ACTIVE = 0xFFF5F0E6;
        private static final int TEXT_INACTIVE = 0xFF9A9AA2;
        private static final int TEXT_HOVER = 0xFFDAD4C8;

        private final List<LabeledTab> tabs;
        private final IntSupplier selected;
        private final IntConsumer onSelect;
        private final int[] tabOffsetX;
        private final int[] tabW;

        LabeledTabBar(int x, int y, int maxWidth, List<LabeledTab> tabs, IntSupplier selected, IntConsumer onSelect) {
            super(x, y, maxWidth, TAB_HEIGHT, Component.empty());
            this.tabs = tabs;
            this.selected = selected;
            this.onSelect = onSelect;
            this.tabOffsetX = new int[tabs.size()];
            this.tabW = new int[tabs.size()];
            layout(maxWidth);
        }

        private void layout(int maxWidth) {
            var font = net.minecraft.client.Minecraft.getInstance().font;
            int count = tabs.size();
            int totalGap = Math.max(0, count - 1) * TAB_GAP;
            int naturalTotal = totalGap;
            for (int i = 0; i < count; i++) {
                int w = PAD_X * 2 + GLYPH_SIZE + ICON_GAP + font.width(tabs.get(i).label());
                tabW[i] = Math.max(MIN_TAB_W, w);
                naturalTotal += tabW[i];
            }
            if (naturalTotal > maxWidth && count > 0) {
                int available = Math.max(count * MIN_TAB_W, maxWidth - totalGap);
                int sumNatural = naturalTotal - totalGap;
                int used = 0;
                for (int i = 0; i < count; i++) {
                    int scaled = Math.max(MIN_TAB_W, Math.round((float) tabW[i] * available / Math.max(1, sumNatural)));
                    tabW[i] = scaled;
                    used += scaled;
                }
                int over = used + totalGap - maxWidth;
                if (over > 0) {
                    int i = count - 1;
                    while (over > 0 && i >= 0) {
                        int shrink = Math.min(over, Math.max(0, tabW[i] - MIN_TAB_W));
                        tabW[i] -= shrink;
                        over -= shrink;
                        i--;
                    }
                }
            }
            int cursor = 0;
            for (int i = 0; i < count; i++) {
                tabOffsetX[i] = cursor;
                cursor += tabW[i] + TAB_GAP;
            }
        }

        private int tabAt(double mx, double my) {
            if (my < getY() || my >= getY() + TAB_HEIGHT) {
                return -1;
            }
            int baseX = getX();
            for (int i = 0; i < tabs.size(); i++) {
                int x = baseX + tabOffsetX[i];
                if (mx >= x && mx < x + tabW[i]) {
                    return i;
                }
            }
            return -1;
        }

        @Override
        protected void extractWidgetRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float partialTick) {
            // Rendered via draw(Canvas, int, int) in GearScreen.drawBackground to use the screen's themed Canvas.
        }

        void draw(Canvas canvas, int mouseX, int mouseY) {
            int current = selected.getAsInt();
            int hovered = tabAt(mouseX, mouseY);
            int baseX = getX();
            int y = getY();
            for (int i = 0; i < tabs.size(); i++) {
                LabeledTab tab = tabs.get(i);
                int x = baseX + tabOffsetX[i];
                int w = tabW[i];
                boolean isActive = i == current;
                boolean isHover = i == hovered && !isActive;

                int bg = isActive ? BG_ACTIVE : isHover ? BG_HOVER : BG_INACTIVE;
                int border = isActive ? BORDER_AMBER : isHover ? BORDER_HOVER : BORDER_INACTIVE;
                int textColor = isActive ? TEXT_ACTIVE : isHover ? TEXT_HOVER : TEXT_INACTIVE;
                int iconColor = isActive ? BORDER_AMBER : textColor;

                // Fill and border (sits flush above the window top edge; active tab connects seamlessly down into the panel)
                canvas.fill(x, y, x + w, y + TAB_HEIGHT, bg);
                canvas.fill(x, y, x + w, y + 1, border);
                canvas.fill(x, y, x + 1, y + TAB_HEIGHT, border);
                canvas.fill(x + w - 1, y, x + w, y + TAB_HEIGHT, border);
                if (isActive) {
                    canvas.fill(x + 1, y + TAB_HEIGHT - 1, x + w - 1, y + TAB_HEIGHT + 1, bg);
                } else {
                    canvas.fill(x, y + TAB_HEIGHT - 1, x + w, y + TAB_HEIGHT, border);
                }

                // Icon + short label clipped safely inside the tab
                int textMaxW = Math.max(0, w - PAD_X * 2 - GLYPH_SIZE - ICON_GAP);
                String raw = tab.label().getString();
                String shown = canvas.font().plainSubstrByWidth(raw, textMaxW);
                int contentW = GLYPH_SIZE + (shown.isEmpty() ? 0 : ICON_GAP + canvas.font().width(shown));
                int startX = x + Math.max(PAD_X, (w - contentW) / 2);
                int glyphY = y + (TAB_HEIGHT - GLYPH_SIZE) / 2;
                canvas.glyphIn(tab.glyph(), startX, glyphY, GLYPH_SIZE, GLYPH_SIZE, iconColor);
                if (!shown.isEmpty()) {
                    canvas.text(Component.literal(shown), startX + GLYPH_SIZE + ICON_GAP, y + (TAB_HEIGHT - 8) / 2, textColor);
                }
            }
        }

        @Override
        public void onClick(MouseButtonEvent event, boolean doubleClick) {
            int hit = tabAt(event.x(), event.y());
            if (hit >= 0) {
                onSelect.accept(hit);
            }
        }

        @Override
        protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
        }
    }
}
