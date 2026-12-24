package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.MouseKey;
import com.itmecasey.barelycore.api.client.Panels;
import com.itmecasey.barelycore.api.client.screen.CoreContainerScreen;
import com.itmecasey.barelycore.api.client.widget.GlyphButton;
import com.itmecasey.barelycore.api.client.widget.ScrollArea;
import com.itmecasey.barelycore.api.client.widget.TabBar;
import com.itmecasey.barelycore.api.client.widget.TextButton;
import com.itmecasey.barelycore.api.gui.Glyph;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.bench.CraftPayload;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.recipe.Pages;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.function.ToDoubleFunction;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** The gun in 3D on the left, its numbers on the right, and the parts for the chosen socket below. */
public final class GunsmithScreen extends CoreContainerScreen<GunsmithMenu> implements GunView.Host {
    private static final int WIDTH = 452;
    private static final int HEIGHT = 234;
    private static final int VIEW_W = 280;
    private static final int VIEW_H = 124;
    private static final int TOP = 20;
    private static final int STATS_X = 296;
    private static final int STATS_W = 148;
    private static final int PARTS_X = 208;
    private static final int PARTS_W = 236;
    private static final int PARTS_Y = 164;
    private static final int PARTS_H = 62;
    private static final int ROW = 18;
    private static final int BETTER = 0xFF56B35A;
    private static final int WORSE = 0xFFD0463C;

    /** One of the numbers, how far its bar goes, and whether more is better. */
    private record Stat<T>(String name, ToDoubleFunction<T> value, double full, boolean more, String format, boolean unit) {
    }

    private static final List<Stat<GunStats>> STATS = List.of(
            new Stat<>("ergonomics", GunStats::ergonomics, 100, true, "%.0f", false),
            new Stat<>("vertical_recoil", GunStats::verticalRecoil, 150, false, "%.0f", false),
            new Stat<>("horizontal_recoil", GunStats::horizontalRecoil, 350, false, "%.0f", false),
            new Stat<>("velocity", GunStats::velocity, 1000, true, "%.0f", true),
            new Stat<>("accuracy", GunStats::accuracy, 5, false, "%.2f", true),
            new Stat<>("weight", GunStats::weight, 6, false, "%.2f", true),
            new Stat<>("noise", GunStats::noise, 100, false, "%.0f", true));
    private static final Stat<GunStats> CONDITION = new Stat<>("condition", stats -> 0, 100, true, "%.0f", true);
    private static final Map<GunPart.Slot, List<Stat<PartTree>>> ARMOR_STATS = new EnumMap<>(GunPart.Slot.class);
    private static final int STAT_ROW = 15;
    private static final int CELL = 20;
    private static final int COLUMNS = 13;
    private static final int COST_ROW = 18;
    private static final int COST_Y = 38;
    private static final List<TabBar.Tab> TABS = List.of(new TabBar.Tab(Glyph.ANVIL, Component.translatable("gui.oa.build")), new TabBar.Tab(Glyph.CRAFT_ALL, Component.translatable("gui.oa.craft")));

    /** A part in the inventory, and where it can go now. {@code gun} is the gun with it on the first of those spots, or null when there is none. A cleaning kit goes on no spot. */
    private record Choice(ItemStack stack, int slot, List<GunBuild.Spot> spots, @Nullable PartTree gun) {
    }

    /** Everything the lists below are worked out from. They are only worked out again when one of these changes. */
    private record State(@Nullable PartTree gun, @Nullable List<String> selected, @Nullable String placing, List<String> inventory, boolean worn) {
    }

    private final Inventory inventory;
    /** A socket, a rail position with a part on it, or a rail as a whole. */
    private @Nullable List<String> selected;
    /** The part being placed, and the spot just used, which is selected once the server has put the part there. */
    private @Nullable String placing;
    private @Nullable List<String> next;
    private @Nullable State state;
    private List<GunBuild.Spot> spots = List.of();
    private List<GunBuild.Spot> lit = List.of();
    private @Nullable PartTree preview;
    private List<Choice> choices = List.of();
    private GunView view;
    private Swatches swatches;
    private AbstractWidget remove;
    private AbstractWidget parts;
    private AbstractWidget recipes;
    private AbstractWidget make;
    private AbstractWidget makeAll;
    private boolean crafting;
    private Pages.@Nullable Page recipe;
    private boolean cleaning;
    private @Nullable ItemStack hovered;

    public GunsmithScreen(GunsmithMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title, WIDTH, HEIGHT);
        this.inventory = inventory;
    }

    /** A rail position is shown with its number, counted from the front. */
    static Component socketName(List<String> path) {
        int position = GunPart.position(path.getLast());
        MutableComponent name = Component.translatable("socket.oa." + GunPart.rail(path.getLast()));
        return position < 0 ? name : name.append(" " + (position + 1));
    }

    static Component partName(String part) {
        return Rounds.name(part);
    }

    public GunView view() {
        return view;
    }

    @Override
    public @Nullable List<String> selected() {
        return selected;
    }

    @Override
    public void select(@Nullable List<String> path) {
        selected = path;
        placing = null;
        next = null;
    }

    /** Starts placing a part from the inventory. */
    public void choose(String part) {
        placing = part;
    }

    @Override
    public List<GunBuild.Spot> lit() {
        return lit;
    }

    @Override
    public boolean placing() {
        return placing != null;
    }

    @Override
    public @Nullable PartTree preview(GunBuild.Spot spot) {
        PartTree tree = tree();
        if (tree == null) {
            return null;
        }
        if (placing == null) {
            return selected == null ? null : GunBuild.move(tree, selected, spot);
        }
        GunBuild.Change change = GunBuild.mount(tree, spot, placing);
        return change == null ? null : change.gun();
    }

    @Override
    public void put(GunBuild.Spot spot) {
        int to = spots.indexOf(spot);
        if (placing == null) {
            sendButton(GunsmithMenu.moveButton(selectedIndex(), to));
        } else {
            choices.stream().filter(c -> id(c.stack()).equals(placing)).findFirst().ifPresent(c -> sendButton(GunsmithMenu.mountButton(to, c.slot())));
        }
        placing = null;
        next = spot.path();
    }

    private static String id(ItemStack stack) {
        return stack.isEmpty() ? "" : BuiltInRegistries.ITEM.getKey(stack.getItem()).toString();
    }

    @Override
    protected void initWidgets() {
        // over the gun: it gets clicks first and is drawn last
        swatches = addWidget(new Swatches(panelLeft() + 12, panelTop() + TOP + VIEW_H - Swatches.SIZE - 4, menu, i -> sendButton(GunsmithMenu.colorButton(i))));
        view = addRenderableWidget(new GunView(panelLeft() + 8, panelTop() + TOP, VIEW_W, VIEW_H, menu, this));
        remove = addRenderableWidget(GlyphButton.plain(panelLeft() + PARTS_X + PARTS_W - GlyphButton.SIZE, panelTop() + 149, GlyphButton.SIZE, Glyph.TRASH, () -> false, () -> {
            int index = selectedIndex();
            if (index >= 0) {
                sendButton(GunsmithMenu.unmountButton(index));
            }
        }, Component.translatable("gui.oa.remove")));
        addRenderableOnly(swatches);
        parts = addRenderableWidget(new ScrollArea(panelLeft() + PARTS_X, panelTop() + PARTS_Y, PARTS_W, PARTS_H, new Parts(), Component.empty()));
        recipes = addRenderableWidget(new ScrollArea(panelLeft() + 8, panelTop() + TOP, VIEW_W, VIEW_H, new Recipes(), Component.empty()));
        make = addRenderableWidget(new TextButton(panelLeft() + STATS_X, panelTop() + 132, 72, Component.translatable("gui.oa.make"), () -> make(1)));
        makeAll = addRenderableWidget(new TextButton(panelLeft() + STATS_X + 76, panelTop() + 132, 72, Component.translatable("gui.oa.make_all"), () -> make(64)));
        if (menu.atBench() && !Pages.all().isEmpty()) {
            addRenderableWidget(new TabBar(panelLeft() + STATS_X, panelTop() + 3, TABS.size() * TabBar.TAB_WIDTH, TABS, () -> crafting ? 1 : 0, tab -> crafting = tab == 1));
        }
    }

    /** Shows the crafting tab, on this recipe if there is one. */
    public void craft(@Nullable Identifier id) {
        crafting = true;
        recipe = Pages.all().stream().filter(p -> p.id().equals(id)).findFirst().orElse(null);
    }

    private void make(int times) {
        if (recipe != null) {
            BarelyCorePayloads.sendToServer(new CraftPayload(recipe.id(), times));
        }
    }

    /** How many of an ingredient's items are in the inventory. */
    private int have(List<ItemStack> any) {
        int n = 0;
        for (int i = 0; i < 36; i++) {
            ItemStack stack = inventory.getItem(i);
            if (any.stream().anyMatch(a -> a.is(stack.getItem()))) {
                n += stack.getCount();
            }
        }
        return n;
    }

    private boolean canMake(Pages.Page page) {
        return page.inputs().stream().allMatch(any -> have(any) >= any.getFirst().getCount());
    }

    private @Nullable PartTree tree() {
        return menu.gun().isEmpty() ? null : GunItem.tree(menu.gun());
    }

    private int selectedIndex() {
        for (int i = 0; i < spots.size(); i++) {
            if (spots.get(i).path().equals(selected)) {
                return i;
            }
        }
        return -1;
    }

    /** The chosen socket or mounted part; null for a rail as a whole. */
    private GunBuild.@Nullable Spot spot() {
        int index = selectedIndex();
        return index < 0 ? null : spots.get(index);
    }

    /** The spots the chosen thing stands for: one socket, the free positions of a rail, or with nothing chosen all of the gun. */
    private boolean wanted(GunBuild.Spot spot) {
        return menu.canWork(spot) && (selected == null || spot.path().equals(selected) || spot.onRail() && spot.part() == null && spot.rail().equals(selected));
    }

    private void update() {
        PartTree tree = tree();
        List<String> stacks = new ArrayList<>();
        for (int i = 0; i < 36; i++) {
            stacks.add(id(inventory.getItem(i)));
        }
        boolean worn = tree != null && menu.atBench() && GunsmithMenu.wear(menu.gun()) > 0;
        State now = new State(tree, selected, placing, stacks, worn);
        if (now.equals(state)) {
            return;
        }
        spots = tree == null ? List.of() : GunBuild.spots(tree);
        if (next != null && state != null && !Objects.equals(tree, state.gun())) {
            selected = next;
            next = null;
        }
        GunBuild.Spot spot = spot();
        if (selected != null && (spot == null || spot.onRail() && spot.part() == null) && spots.stream().noneMatch(s -> s.onRail() && s.rail().equals(selected))) {
            selected = null;
        } else if (spot != null && spot.onRail() && spot.part() == null) {
            selected = null;
        }
        spot = spot();
        List<Choice> found = new ArrayList<>();
        for (int i = 0; i < 36 && worn && selected == null && placing == null; i++) {
            if (GunsmithMenu.isKit(inventory.getItem(i), menu.gun())) {
                found.add(new Choice(inventory.getItem(i), i, List.of(), tree));
                break;
            }
        }
        Set<String> seen = new HashSet<>();
        for (int i = 0; i < 36; i++) {
            String part = stacks.get(i);
            if (!GunParts.all().containsKey(part) || !seen.add(part) || !menu.atBench() && inventory.getItem(i) == menu.gun()) {
                continue;
            }
            List<GunBuild.Spot> at = new ArrayList<>();
            PartTree first = null;
            boolean fits = false;
            for (GunBuild.Spot s : spots) {
                if (wanted(s) && !part.equals(s.part()) && GunParts.fits(part, s.parent(), s.name(), s.roll())) {
                    fits = true;
                    GunBuild.Change change = GunBuild.mount(tree, s, part);
                    if (change != null) {
                        at.add(s);
                        first = first == null ? change.gun() : first;
                    }
                }
            }
            if (fits) {
                found.add(new Choice(inventory.getItem(i), i, at, first));
            }
        }
        choices = found;
        if (placing != null) {
            lit = found.stream().filter(c -> id(c.stack()).equals(placing)).findFirst().map(Choice::spots).orElse(List.of());
            placing = lit.isEmpty() ? null : placing;
        } else if (spot != null && spot.onRail()) {
            lit = spots.stream().filter(s -> s.onRail() && menu.canWork(s) && GunBuild.move(tree, selected, s) != null).toList();
        } else {
            lit = List.of();
        }
        state = new State(tree, selected, placing, stacks, worn);
    }

    @Override
    protected void updateWidgets() {
        update();
        GunBuild.Spot spot = spot();
        remove.visible = !crafting && placing == null && spot != null && spot.part() != null;
        view.visible = !crafting;
        swatches.visible = !crafting && menu.atBench() && GunsmithMenu.canColor(menu.gun());
        parts.visible = !crafting;
        recipes.visible = crafting;
        make.visible = crafting && recipe != null;
        makeAll.visible = make.visible;
        make.active = make.visible && canMake(recipe);
        makeAll.active = make.active;
        cleaning = false;
        hovered = null;
        preview = null;
    }

    @Override
    protected void drawBackground(Canvas canvas, int mouseX, int mouseY, float partialTick) {
        int x = panelLeft();
        int y = panelTop();
        // square corners in every look
        canvas.fill(x, y, x + WIDTH, y + HEIGHT, canvas.color(Color.PANEL));
        canvas.outline(x, y, WIDTH, HEIGHT, canvas.color(Color.BORDER));
        canvas.fill(x, y, x + WIDTH, y + Panels.BAR, canvas.color(Color.ACCENT));
        for (Slot slot : menu.slots) {
            Panels.slot(canvas, x + slot.x - 1, y + slot.y - 1);
        }
    }

    @Override
    protected void drawOver(Canvas canvas, int mouseX, int mouseY) {
        if (crafting) {
            costs(canvas);
            if (hovered != null) {
                canvas.tooltip(List.of(hovered.getHoverName()), mouseX, mouseY);
            }
            return;
        }
        PartTree tree = tree();
        GunBuild.Spot spot = spot();
        Component heading = placing != null ? partName(placing) : selected != null ? socketName(selected) : null;
        if (heading != null) {
            canvas.text(heading, PARTS_X, 151, canvas.color(Color.TEXT));
        }
        if (tree == null) {
            return;
        }
        Component color = swatches.name(mouseX + panelLeft(), mouseY + panelTop());
        if (color != null) {
            canvas.tooltip(List.of(color), mouseX, mouseY);
        }
        if (menu.gun().getItem() instanceof ClothingItem) {
            return;
        }
        if (remove.visible && remove.isMouseOver(mouseX, mouseY)) {
            preview = GunBuild.unmount(tree, spot.path()).gun();
        }
        GunBuild.Spot lit = view.over(mouseX, mouseY);
        if (lit != null) {
            preview = preview(lit);
        }
        if (preview == null) {
            preview = overSlot(mouseX - panelLeft(), mouseY - panelTop());
        }
        int rows;
        if (menu.gun().getItem() instanceof ArmorItem) {
            rows = stats(canvas, armorStats(tree), tree, preview == null ? tree : preview);
        } else {
            rows = stats(canvas, STATS, GunStats.of(tree), GunStats.of(preview == null ? tree : preview));
        }
        double condition = (1 - GunsmithMenu.wear(menu.gun())) * 100;
        number(canvas, CONDITION, condition, cleaning ? Math.min(100, condition + GunsmithMenu.CLEANS * 100) : condition, TOP + rows * STAT_ROW);
    }

    /** The level over every place this piece can cover, or for a loose plate every place it is made for. */
    private static List<Stat<PartTree>> armorStats(PartTree tree) {
        GunPart part = GunParts.known(tree.part());
        if (part.worn() == null) {
            return armorStats(part.guard() == null ? List.of() : List.copyOf(part.guard().zones()));
        }
        return ARMOR_STATS.computeIfAbsent(part.worn(), slot -> armorStats(Armor.zones(slot)));
    }

    private static List<Stat<PartTree>> armorStats(List<Armor.Zone> zones) {
        List<Stat<PartTree>> out = new ArrayList<>();
        out.add(new Stat<>("armor", ArmorItem::points, 12, true, "%.0f", false));
        for (Armor.Zone zone : zones) {
            out.add(new Stat<>("zone_" + zone.name().toLowerCase(Locale.ROOT), tree -> Armor.level(tree, zone), 5, true, "%.0f", false));
        }
        out.add(new Stat<>("weight", ArmorItem::weight, 25, false, "%.2f", true));
        return List.copyOf(out);
    }

    private static <T> int stats(Canvas canvas, List<Stat<T>> stats, T now, T then) {
        for (int i = 0; i < stats.size(); i++) {
            stat(canvas, stats.get(i), now, then, TOP + i * STAT_ROW);
        }
        return stats.size();
    }

    /** What the chosen recipe needs, and how much of it is there. */
    private void costs(Canvas canvas) {
        if (recipe == null) {
            return;
        }
        canvas.fakeItem(recipe.output(), STATS_X, TOP - 1);
        String count = recipe.output().getCount() > 1 ? recipe.output().getCount() + " \u00d7 " : "";
        int y = TOP - 1;
        List<FormattedCharSequence> name = canvas.font().split(Component.literal(count).append(recipe.output().getHoverName()), STATS_W - 20);
        for (int i = 0; i < Math.min(2, name.size()); i++) {
            canvas.raw().text(canvas.font(), name.get(i), STATS_X + 20, y + (name.size() == 1 ? 4 : 0) + i * 9, canvas.color(Color.TEXT), false);
        }
        for (int i = 0; i < recipe.inputs().size(); i++) {
            List<ItemStack> any = recipe.inputs().get(i);
            ItemStack stack = any.get((int) (System.currentTimeMillis() / 1000 % any.size()));
            int row = COST_Y + i * COST_ROW;
            int have = have(any);
            canvas.fakeItem(stack, STATS_X, row);
            Component amount = Component.literal(have + "/" + stack.getCount());
            canvas.text(amount, STATS_X + STATS_W - canvas.textWidth(amount), row + 4, have >= stack.getCount() ? canvas.color(Color.TEXT) : WORSE);
            String text = canvas.font().plainSubstrByWidth(stack.getHoverName().getString(), STATS_W - 24 - canvas.textWidth(amount));
            canvas.text(Component.literal(text), STATS_X + 20, row + 4, canvas.color(Color.TEXT_MUTED));
        }
    }

    /** The gun with the part in the inventory slot under the pointer, if it goes on what is chosen. */
    private @Nullable PartTree overSlot(int x, int y) {
        for (Slot slot : menu.slots) {
            if (slot.container != inventory || !slot.hasItem() || x < slot.x - 1 || x >= slot.x + 17 || y < slot.y - 1 || y >= slot.y + 17) {
                continue;
            }
            String part = id(slot.getItem());
            return choices.stream().filter(c -> id(c.stack()).equals(part)).findFirst().map(Choice::gun).orElse(null);
        }
        return null;
    }

    private static <T> void stat(Canvas canvas, Stat<T> stat, T now, T then, int y) {
        number(canvas, stat, stat.value().applyAsDouble(now), stat.value().applyAsDouble(then), y);
    }

    private static void number(Canvas canvas, Stat<?> stat, double before, double after, int y) {
        String number = String.format(Locale.ROOT, stat.format(), after);
        boolean changed = !number.equals(String.format(Locale.ROOT, stat.format(), before));
        // no barrel: nothing to show, and never an improvement
        boolean none = stat.unit() && after == 0;
        int color = !changed ? canvas.color(Color.TEXT) : !none && (before == 0 && stat.unit() || after > before == stat.more()) ? BETTER : WORSE;
        Component value = none ? Component.literal("-") : stat.unit() ? Component.translatable("gui.oa." + stat.name(), number) : Component.literal(number);
        canvas.text(Component.translatable("stat.oa." + stat.name()), STATS_X, y, canvas.color(Color.TEXT_MUTED));
        canvas.text(value, STATS_X + STATS_W - canvas.textWidth(value), y, color);
        if (changed && !none && !(stat.unit() && before == 0)) {
            // from the numbers as shown, so old + change = new
            double change = Double.parseDouble(number) - Double.parseDouble(String.format(Locale.ROOT, stat.format(), before));
            Component difference = Component.literal((change > 0 ? "+" : "") + String.format(Locale.ROOT, stat.format(), change));
            canvas.text(difference, STATS_X + STATS_W - canvas.textWidth(value) - 6 - canvas.textWidth(difference), y, color);
        }
        int from = bar(before, stat.full());
        int to = bar(after, stat.full());
        canvas.fill(STATS_X, y + 10, STATS_X + STATS_W, y + 13, canvas.color(Color.TRACK));
        canvas.fill(STATS_X, y + 10, STATS_X + Math.min(from, to), y + 13, canvas.color(Color.ACCENT));
        canvas.fill(STATS_X + Math.min(from, to), y + 10, STATS_X + Math.max(from, to), y + 13, color);
    }

    private static int bar(double value, double full) {
        return (int) Math.round(Math.clamp(value / full, 0, 1) * STATS_W);
    }

    /** The parts in the inventory that go on the chosen socket. */
    private final class Parts implements ScrollArea.Content {
        @Override
        public int height() {
            return choices.size() * ROW;
        }

        @Override
        public void draw(Canvas canvas, int x, int y, int width, int mouseX, int mouseY) {
            for (int i = 0; i < choices.size(); i++) {
                Choice choice = choices.get(i);
                int top = y + i * ROW;
                boolean chosen = id(choice.stack()).equals(placing);
                if (chosen) {
                    canvas.fill(x, top, x + width, top + ROW, canvas.color(Color.BUTTON));
                    canvas.fill(x - 1, top, x + 1, top + ROW, canvas.color(Color.ACCENT));
                }
                if (mouseX >= x && mouseX < x + width && mouseY >= top && mouseY < top + ROW && choice.gun() != null) {
                    preview = choice.gun();
                    cleaning = choice.spots().isEmpty();
                    canvas.fill(x, top, x + width, top + ROW, canvas.color(Color.HOVER));
                }
                canvas.fakeItem(choice.stack(), x + 1, top + 1);
                canvas.text(choice.stack().getHoverName(), x + 21, top + 5, canvas.color(choice.gun() == null ? Color.TEXT_MUTED : Color.TEXT));
            }
        }

        @Override
        public boolean click(double x, double y, MouseKey key) {
            int row = (int) Math.floor(y / ROW);
            if (key != MouseKey.LEFT || row < 0 || row >= choices.size() || choices.get(row).gun() == null) {
                return false;
            }
            Choice choice = choices.get(row);
            if (choice.spots().isEmpty()) {
                sendButton(GunsmithMenu.cleanButton(choice.slot()));
                return true;
            }
            String part = id(choice.stack());
            if (part.equals(placing)) {
                placing = null;
            } else if (choice.spots().size() == 1) {
                placing = part;
                put(choice.spots().getFirst());
            } else {
                placing = part;
            }
            return true;
        }
    }

    /** Everything the bench can make. What there is enough for is lit. */
    private final class Recipes implements ScrollArea.Content {
        @Override
        public int height() {
            return (Pages.all().size() + COLUMNS - 1) / COLUMNS * CELL;
        }

        @Override
        public void draw(Canvas canvas, int x, int y, int width, int mouseX, int mouseY) {
            List<Pages.Page> all = Pages.all();
            for (int i = 0; i < all.size(); i++) {
                int left = x + i % COLUMNS * CELL;
                int top = y + i / COLUMNS * CELL;
                boolean over = mouseX >= left && mouseX < left + CELL && mouseY >= top && mouseY < top + CELL;
                canvas.fill(left, top, left + CELL - 1, top + CELL - 1, canvas.color(over ? Color.HOVER : canMake(all.get(i)) ? Color.BUTTON : Color.TRACK));
                if (all.get(i) == recipe) {
                    canvas.outline(left, top, CELL - 1, CELL - 1, canvas.color(Color.ACCENT));
                }
                canvas.fakeItem(all.get(i).output(), left + 1, top + 1);
                if (over) {
                    hovered = all.get(i).output();
                }
            }
        }

        @Override
        public boolean click(double x, double y, MouseKey key) {
            int column = (int) Math.floor(x / CELL);
            int at = (int) Math.floor(y / CELL) * COLUMNS + column;
            if (key != MouseKey.LEFT || column < 0 || column >= COLUMNS || at < 0 || at >= Pages.all().size()) {
                return false;
            }
            recipe = Pages.all().get(at);
            return true;
        }
    }
}
