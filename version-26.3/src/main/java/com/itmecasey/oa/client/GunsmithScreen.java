package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.MouseKey;
import com.itmecasey.barelycore.api.client.Panels;
import com.itmecasey.barelycore.api.client.TextField;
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
import com.itmecasey.oa.bench.RefitPayload;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Refit;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.recipe.Pages;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.function.ToDoubleFunction;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** The gun in 3D on the left with its places named, its numbers on the right and the parts for the chosen place under them. As large as the window allows. */
public final class GunsmithScreen extends CoreContainerScreen<GunsmithMenu> implements GunView.Host {
    /** The smallest and the largest the window gets. The menu lays its slots out for the smallest. */
    private static final int LEAST_W = 452;
    private static final int LEAST_H = 234;
    private static final int MOST_W = 720;
    private static final int MOST_H = 460;
    private static final int TOP = 20;
    /** The column of numbers and parts on the right. */
    private static final int SIDE = 220;
    private static final int PARTS_Y = 164;
    /** The inventory and the line under the view. */
    private static final int BELOW = 94;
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
    private static final int COST_ROW = 18;
    private static final int COST_Y = 38;
    private static final int NEEDS_Y = 38;
    private static final int LONGEST_NAME = 40;

    private enum Mode {
        BUILD(new TabBar.Tab(Glyph.ANVIL, Component.translatable("gui.oa.build"))), CRAFT(new TabBar.Tab(Glyph.CRAFT_ALL, Component.translatable("gui.oa.craft"))),
        SAVED(new TabBar.Tab(Glyph.SAVE, Component.translatable("gui.oa.saved")));

        private final TabBar.Tab tab;

        Mode(TabBar.Tab tab) {
            this.tab = tab;
        }
    }

    /** A part a saved build needs beside what stays on the gun. {@code have} counts those that would come off the gun too. */
    private record Need(ItemStack part, int count, int have) {
    }

    /** A part in the inventory, and where it can go now. {@code gun} is the gun with it on the first of those spots, or null when there is none. A cleaning kit goes on no spot. */
    private record Choice(ItemStack stack, int slot, List<GunBuild.Spot> spots, @Nullable PartTree gun) {
    }

    /** Everything the lists below are worked out from. They are only worked out again when one of these changes. */
    private record State(@Nullable PartTree gun, @Nullable List<String> selected, @Nullable String placing, List<String> inventory, boolean worn) {
    }

    private final Inventory inventory;
    private final int panelW;
    private final int panelH;
    private final int sideX;
    private final int viewW;
    private final int viewH;
    private final int columns;
    private AbstractWidget rename;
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
    private AbstractWidget saves;
    private AbstractWidget needs;
    private AbstractWidget refit;
    private AbstractWidget forget;
    private AbstractWidget save;
    private TextField name;
    private Mode mode = Mode.BUILD;
    private @Nullable String chosen;
    private List<Need> needed = List.of();
    private Pages.@Nullable Page recipe;
    private boolean cleaning;
    private @Nullable ItemStack hovered;

    public GunsmithScreen(GunsmithMenu menu, Inventory inventory, Component title) {
        this(menu, inventory, title, Math.clamp(Minecraft.getInstance().getWindow().getGuiScaledWidth() - 24, LEAST_W, MOST_W),
                Math.clamp(Minecraft.getInstance().getWindow().getGuiScaledHeight() - 24, LEAST_H, MOST_H));
    }

    private GunsmithScreen(GunsmithMenu menu, Inventory inventory, Component title, int width, int height) {
        super(menu, inventory, title, width, height);
        this.inventory = inventory;
        panelW = width;
        panelH = height;
        sideX = width - SIDE - 8;
        viewW = sideX - 16;
        viewH = height - TOP - BELOW;
        columns = viewW / CELL;
        // the menu's slots sit at the bottom, wherever that is in a window this high
        menu.slots.forEach(slot -> slot.y += height - LEAST_H);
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
        swatches = addWidget(new Swatches(panelLeft() + 12, panelTop() + TOP + viewH - Swatches.SIZE - 4, menu, i -> sendButton(GunsmithMenu.colorButton(i))));
        view = addRenderableWidget(new GunView(panelLeft() + 8, panelTop() + TOP, viewW, viewH, menu, this));
        remove = addRenderableWidget(GlyphButton.plain(panelLeft() + sideX + SIDE - GlyphButton.SIZE, panelTop() + 149, GlyphButton.SIZE, Glyph.MINUS, () -> false, () -> {
            int index = selectedIndex();
            if (index >= 0) {
                sendButton(GunsmithMenu.unmountButton(index));
            }
        }, Component.translatable("gui.oa.remove")));
        addRenderableOnly(swatches);
        parts = addRenderableWidget(new ScrollArea(panelLeft() + sideX, panelTop() + PARTS_Y, SIDE, panelH - PARTS_Y - 8, new Parts(), Component.empty()));
        recipes = addRenderableWidget(new ScrollArea(panelLeft() + 8, panelTop() + TOP, viewW, viewH, new Recipes(), Component.empty()));
        make = addRenderableWidget(new TextButton(panelLeft() + sideX, panelTop() + panelH - 44, 72, Component.translatable("gui.oa.make"), () -> make(1)));
        makeAll = addRenderableWidget(new TextButton(panelLeft() + sideX + 76, panelTop() + panelH - 44, 72, Component.translatable("gui.oa.make_all"), () -> make(64)));
        saves = addRenderableWidget(new ScrollArea(panelLeft() + 8, panelTop() + TOP, viewW, viewH, new Saved(), Component.empty()));
        needs = addRenderableWidget(new ScrollArea(panelLeft() + sideX, panelTop() + NEEDS_Y, SIDE, panelH - NEEDS_Y - 50, new Needs(), Component.empty()));
        refit = addRenderableWidget(new TextButton(panelLeft() + sideX, panelTop() + panelH - 44, 72, Component.translatable("gui.oa.refit"), () -> {
            Saves.Save build = chosen();
            if (build != null) {
                BarelyCorePayloads.sendToServer(new RefitPayload(build.gun()));
            }
        }));
        rename = addRenderableWidget(GlyphButton.plain(panelLeft() + sideX + SIDE - 2 * GlyphButton.SIZE - 4, panelTop() + panelH - 44, GlyphButton.SIZE, Glyph.EDIT, () -> false, () -> {
            String typed = name.getValue().strip();
            if (!typed.isEmpty() && Saves.rename(chosen, typed)) {
                chosen = typed;
                name.setValue("");
            }
        }, Component.translatable("gui.oa.rename")));
        forget = addRenderableWidget(GlyphButton.plain(panelLeft() + sideX + SIDE - GlyphButton.SIZE, panelTop() + panelH - 44, GlyphButton.SIZE, Glyph.TRASH, () -> false, () -> {
            Saves.remove(chosen);
            chosen = null;
        }, Component.translatable("gui.oa.delete")));
        String typed = name == null ? "" : name.getValue();
        name = addRenderableWidget(new TextField(panelLeft() + sideX, panelTop() + panelH - 24, SIDE - 78, Component.translatable("gui.oa.name"), text -> {
        }));
        name.setMaxLength(LONGEST_NAME);
        name.setValue(typed);
        save = addRenderableWidget(new TextButton(panelLeft() + sideX + SIDE - 72, panelTop() + panelH - 24, 72, Component.translatable("gui.oa.save"), this::save));
        if (menu.atBench()) {
            List<Mode> modes = Pages.all().isEmpty() ? List.of(Mode.BUILD, Mode.SAVED) : List.of(Mode.values());
            addRenderableWidget(new TabBar(panelLeft() + sideX, panelTop() + 3, modes.size() * TabBar.TAB_WIDTH, modes.stream().map(m -> m.tab).toList(), () -> modes.indexOf(mode), tab -> mode = modes.get(tab)));
        }
    }

    /** Saves the gun on the bench under the name in the box, or under its own. */
    private void save() {
        PartTree tree = tree();
        if (tree != null) {
            String typed = name.getValue().strip();
            chosen = typed.isEmpty() ? Saves.free(menu.gun().getHoverName().getString()) : typed;
            Saves.put(chosen, tree);
            name.setValue("");
        }
    }

    /** Shows the saved builds, with this one chosen. */
    public void saved(@Nullable String build) {
        mode = Mode.SAVED;
        chosen = build;
    }

    private Saves.@Nullable Save chosen() {
        return Saves.all().stream().filter(s -> s.name().equals(chosen)).findFirst().orElse(null);
    }

    private static boolean known(PartTree tree) {
        return GunParts.all().containsKey(tree.part()) && tree.parts().values().stream().allMatch(GunsmithScreen::known);
    }

    /** What it takes to turn the gun on the bench into this one, or to build it on an empty bench, or null when another gun is on it. */
    private @Nullable List<Need> needs(PartTree wanted) {
        PartTree tree = tree();
        if (tree != null && !tree.part().equals(wanted.part()) || !known(wanted) || tree == null && !menu.atBench()) {
            return null;
        }
        Refit change = Refit.between(tree != null ? tree : new PartTree(wanted.part()), wanted);
        Map<String, Integer> count = new LinkedHashMap<>();
        if (tree == null) {
            count.put(wanted.part(), 1);
        }
        change.on().forEach(step -> count.merge(step.part(), 1, Integer::sum));
        List<Need> out = new ArrayList<>();
        count.forEach((part, n) -> {
            ItemStack stack = GunItem.stack(new PartTree(part));
            out.add(new Need(stack, n, have(List.of(stack)) + (int) change.spare().stream().filter(part::equals).count()));
        });
        return out;
    }

    private boolean ready(@Nullable List<Need> needs) {
        return needs != null && (inventory.player.hasInfiniteMaterials() || needs.stream().allMatch(n -> n.have() >= n.count()));
    }

    /** Whether loading it would change anything: what there is goes on, also when some is missing. An empty bench needs the part it starts from. */
    private boolean buildable(@Nullable List<Need> needs) {
        if (needs == null) {
            return false;
        }
        if (inventory.player.hasInfiniteMaterials()) {
            return true;
        }
        return tree() == null ? !needs.isEmpty() && needs.getFirst().have() > 0 : needs.isEmpty() || needs.stream().anyMatch(n -> n.have() > 0);
    }

    /** The letters typed into the name do not press the game's keys. */
    @Override
    public boolean keyPressed(KeyEvent event) {
        if (name.visible && name.canConsumeInput() && !event.isEscape()) {
            if (event.isConfirmation()) {
                save();
            } else {
                name.keyPressed(event);
            }
            return true;
        }
        return super.keyPressed(event);
    }

    /** Shows the crafting tab, on this recipe if there is one. */
    public void craft(@Nullable Identifier id) {
        mode = Mode.CRAFT;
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
        // with a place chosen, also what goes there that is not in the inventory: it shows what it would do
        for (String part : tree == null || selected == null || placing != null ? Set.<String>of() : GunParts.all().keySet()) {
            if (seen.contains(part)) {
                continue;
            }
            for (GunBuild.Spot s : spots) {
                GunBuild.Change change = wanted(s) && !part.equals(s.part()) ? GunBuild.mount(tree, s, part) : null;
                if (change != null) {
                    found.add(new Choice(GunItem.stack(new PartTree(part)), -1, List.of(s), change.gun()));
                    break;
                }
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
        remove.visible = mode == Mode.BUILD && placing == null && spot != null && spot.part() != null;
        view.visible = mode == Mode.BUILD;
        swatches.visible = mode == Mode.BUILD && menu.atBench() && GunsmithMenu.canColor(menu.gun());
        parts.visible = mode == Mode.BUILD;
        recipes.visible = mode == Mode.CRAFT;
        make.visible = mode == Mode.CRAFT && recipe != null;
        makeAll.visible = make.visible;
        make.active = make.visible && canMake(recipe);
        makeAll.active = make.active;
        boolean saved = mode == Mode.SAVED;
        Saves.Save build = saved ? chosen() : null;
        List<Need> needs = build == null ? null : needs(build.gun());
        needed = needs == null ? List.of() : needs;
        saves.visible = saved;
        this.needs.visible = build != null;
        refit.visible = build != null;
        refit.active = build != null && buildable(needs) && !build.gun().equals(tree());
        rename.visible = build != null;
        forget.visible = build != null;
        name.visible = saved;
        save.visible = saved;
        save.active = tree() != null;
        cleaning = false;
        hovered = null;
        preview = null;
    }

    @Override
    protected void drawBackground(Canvas canvas, int mouseX, int mouseY, float partialTick) {
        int x = panelLeft();
        int y = panelTop();
        Panels.panel(canvas, x, y, panelW, panelH);
        for (Slot slot : menu.slots) {
            if (slot.isActive()) {
                Panels.slot(canvas, x + slot.x - 1, y + slot.y - 1);
            }
        }
    }

    @Override
    protected void drawOver(Canvas canvas, int mouseX, int mouseY) {
        if (mode != Mode.BUILD) {
            if (mode == Mode.CRAFT) {
                costs(canvas);
            } else if (chosen() != null) {
                Component heading = Component.literal(canvas.font().plainSubstrByWidth(chosen, SIDE));
                canvas.text(heading, sideX, TOP + 4, canvas.color(Color.TEXT));
            }
            if (hovered != null) {
                canvas.tooltip(List.of(hovered.getHoverName()), mouseX, mouseY);
            }
            return;
        }
        PartTree tree = tree();
        GunBuild.Spot spot = spot();
        Component heading = placing != null ? partName(placing) : selected != null ? socketName(selected) : null;
        if (heading != null) {
            canvas.text(heading, sideX, 151, canvas.color(Color.TEXT));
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

    private <T> int stats(Canvas canvas, List<Stat<T>> stats, T now, T then) {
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
        canvas.fakeItem(recipe.output(), sideX, TOP - 1);
        String count = recipe.output().getCount() > 1 ? recipe.output().getCount() + " \u00d7 " : "";
        int y = TOP - 1;
        List<FormattedCharSequence> name = canvas.font().split(Component.literal(count).append(recipe.output().getHoverName()), SIDE - 20);
        for (int i = 0; i < Math.min(2, name.size()); i++) {
            canvas.raw().text(canvas.font(), name.get(i), sideX + 20, y + (name.size() == 1 ? 4 : 0) + i * 9, canvas.color(Color.TEXT), false);
        }
        for (int i = 0; i < recipe.inputs().size(); i++) {
            List<ItemStack> any = recipe.inputs().get(i);
            ItemStack stack = any.get((int) (System.currentTimeMillis() / 1000 % any.size()));
            int row = COST_Y + i * COST_ROW;
            int have = have(any);
            canvas.fakeItem(stack, sideX, row);
            Component amount = Component.literal(have + "/" + stack.getCount());
            canvas.text(amount, sideX + SIDE - canvas.textWidth(amount), row + 4, have >= stack.getCount() ? canvas.color(Color.TEXT) : WORSE);
            String text = canvas.font().plainSubstrByWidth(stack.getHoverName().getString(), SIDE - 24 - canvas.textWidth(amount));
            canvas.text(Component.literal(text), sideX + 20, row + 4, canvas.color(Color.TEXT_MUTED));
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

    private <T> void stat(Canvas canvas, Stat<T> stat, T now, T then, int y) {
        number(canvas, stat, stat.value().applyAsDouble(now), stat.value().applyAsDouble(then), y);
    }

    private void number(Canvas canvas, Stat<?> stat, double before, double after, int y) {
        String number = String.format(Locale.ROOT, stat.format(), after);
        boolean changed = !number.equals(String.format(Locale.ROOT, stat.format(), before));
        // no barrel: nothing to show, and never an improvement
        boolean none = stat.unit() && after == 0;
        int color = !changed ? canvas.color(Color.TEXT) : !none && (before == 0 && stat.unit() || after > before == stat.more()) ? BETTER : WORSE;
        Component value = none ? Component.literal("-") : stat.unit() ? Component.translatable("gui.oa." + stat.name(), number) : Component.literal(number);
        canvas.text(Component.translatable("stat.oa." + stat.name()), sideX, y, canvas.color(Color.TEXT_MUTED));
        canvas.text(value, sideX + SIDE - canvas.textWidth(value), y, color);
        if (changed && !none && !(stat.unit() && before == 0)) {
            // from the numbers as shown, so old + change = new
            double change = Double.parseDouble(number) - Double.parseDouble(String.format(Locale.ROOT, stat.format(), before));
            Component difference = Component.literal((change > 0 ? "+" : "") + String.format(Locale.ROOT, stat.format(), change));
            canvas.text(difference, sideX + SIDE - canvas.textWidth(value) - 6 - canvas.textWidth(difference), y, color);
        }
        int from = bar(before, stat.full());
        int to = bar(after, stat.full());
        canvas.fill(sideX, y + 10, sideX + SIDE, y + 13, canvas.color(Color.TRACK));
        canvas.fill(sideX, y + 10, sideX + Math.min(from, to), y + 13, canvas.color(Color.ACCENT));
        canvas.fill(sideX + Math.min(from, to), y + 10, sideX + Math.max(from, to), y + 13, color);
    }

    private static int bar(double value, double full) {
        return (int) Math.round(Math.clamp(value / full, 0, 1) * SIDE);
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
                boolean owned = choice.slot() >= 0;
                if (!owned) {
                    canvas.nextLayer();
                    canvas.fill(x + 1, top + 1, x + 17, top + 17, 0xA0101010);
                }
                canvas.text(choice.stack().getHoverName(), x + 21, top + 5, canvas.color(!owned || choice.gun() == null ? Color.TEXT_MUTED : Color.TEXT));
            }
        }

        @Override
        public boolean click(double x, double y, MouseKey key) {
            int row = (int) Math.floor(y / ROW);
            if (key != MouseKey.LEFT || row < 0 || row >= choices.size() || choices.get(row).gun() == null || choices.get(row).slot() < 0) {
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

    /** The saved builds. Those that can be put together now are lit. */
    private final class Saved implements ScrollArea.Content {
        @Override
        public int height() {
            return Saves.all().size() * ROW;
        }

        @Override
        public void draw(Canvas canvas, int x, int y, int width, int mouseX, int mouseY) {
            List<Saves.Save> all = Saves.all();
            for (int i = 0; i < all.size(); i++) {
                Saves.Save build = all.get(i);
                int top = y + i * ROW;
                if (build.name().equals(chosen)) {
                    canvas.fill(x, top, x + width, top + ROW, canvas.color(Color.BUTTON));
                    canvas.fill(x - 1, top, x + 1, top + ROW, canvas.color(Color.ACCENT));
                }
                if (mouseX >= x && mouseX < x + width && mouseY >= top && mouseY < top + ROW) {
                    canvas.fill(x, top, x + width, top + ROW, canvas.color(Color.HOVER));
                }
                if (known(build.gun())) {
                    canvas.fakeItem(GunItem.stack(build.gun()), x + 1, top + 1);
                }
                String text = canvas.font().plainSubstrByWidth(build.name(), width - 24);
                canvas.text(Component.literal(text), x + 21, top + 5, canvas.color(ready(needs(build.gun())) ? Color.TEXT : Color.TEXT_MUTED));
            }
        }

        @Override
        public boolean click(double x, double y, MouseKey key) {
            int row = (int) Math.floor(y / ROW);
            if (key != MouseKey.LEFT || row < 0 || row >= Saves.all().size()) {
                return false;
            }
            chosen = Saves.all().get(row).name();
            return true;
        }
    }

    /** The parts the chosen build needs, and how many of them are there. */
    private final class Needs implements ScrollArea.Content {
        @Override
        public int height() {
            return needed.size() * COST_ROW;
        }

        @Override
        public void draw(Canvas canvas, int x, int y, int width, int mouseX, int mouseY) {
            for (int i = 0; i < needed.size(); i++) {
                Need need = needed.get(i);
                int row = y + i * COST_ROW;
                canvas.fakeItem(need.part(), x, row);
                Component amount = Component.literal(need.have() + "/" + need.count());
                canvas.text(amount, x + width - canvas.textWidth(amount) - 2, row + 4, need.have() >= need.count() ? canvas.color(Color.TEXT) : WORSE);
                String text = canvas.font().plainSubstrByWidth(need.part().getHoverName().getString(), width - 26 - canvas.textWidth(amount));
                canvas.text(Component.literal(text), x + 20, row + 4, canvas.color(Color.TEXT_MUTED));
            }
        }

        @Override
        public boolean click(double x, double y, MouseKey key) {
            return false;
        }
    }

    /** Everything the bench can make. What there is enough for is lit. */
    private final class Recipes implements ScrollArea.Content {
        @Override
        public int height() {
            return (Pages.all().size() + columns - 1) / columns * CELL;
        }

        @Override
        public void draw(Canvas canvas, int x, int y, int width, int mouseX, int mouseY) {
            List<Pages.Page> all = Pages.all();
            for (int i = 0; i < all.size(); i++) {
                int left = x + i % columns * CELL;
                int top = y + i / columns * CELL;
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
            int at = (int) Math.floor(y / CELL) * columns + column;
            if (key != MouseKey.LEFT || column < 0 || column >= columns || at < 0 || at >= Pages.all().size()) {
                return false;
            }
            recipe = Pages.all().get(at);
            return true;
        }
    }
}
