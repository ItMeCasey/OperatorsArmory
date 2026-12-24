package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.MouseKey;
import com.itmecasey.barelycore.api.client.Panels;
import com.itmecasey.barelycore.api.client.screen.CoreContainerScreen;
import com.itmecasey.barelycore.api.client.widget.GlyphButton;
import com.itmecasey.barelycore.api.client.widget.ScrollArea;
import com.itmecasey.barelycore.api.gui.Glyph;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.PartTree;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Objects;
import java.util.Set;
import java.util.function.ToDoubleFunction;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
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
    private record Stat(String name, ToDoubleFunction<GunStats> value, double full, boolean more, String format, boolean unit) {
    }

    private static final List<Stat> STATS = List.of(
            new Stat("ergonomics", GunStats::ergonomics, 100, true, "%.0f", false),
            new Stat("vertical_recoil", GunStats::verticalRecoil, 150, false, "%.0f", false),
            new Stat("horizontal_recoil", GunStats::horizontalRecoil, 350, false, "%.0f", false),
            new Stat("velocity", GunStats::velocity, 1000, true, "%.0f", true),
            new Stat("accuracy", GunStats::accuracy, 5, false, "%.2f", true),
            new Stat("weight", GunStats::weight, 6, false, "%.2f", true),
            new Stat("noise", GunStats::noise, 100, false, "%.0f", true));

    /** A part in the inventory, and where it can go now. {@code gun} is the gun with it on the first of those spots, or null when there is none. */
    private record Choice(ItemStack stack, int slot, List<GunBuild.Spot> spots, @Nullable PartTree gun) {
    }

    /** Everything the lists below are worked out from. They are only worked out again when one of these changes. */
    private record State(@Nullable PartTree gun, @Nullable List<String> selected, @Nullable String placing, List<String> inventory) {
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
    private AbstractWidget remove;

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
        return new ItemStack(BuiltInRegistries.ITEM.getValue(Identifier.parse(part))).getHoverName();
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
        view = addRenderableWidget(new GunView(panelLeft() + 8, panelTop() + TOP, VIEW_W, VIEW_H, menu, this));
        remove = addRenderableWidget(GlyphButton.plain(panelLeft() + PARTS_X + PARTS_W - GlyphButton.SIZE, panelTop() + 149, GlyphButton.SIZE, Glyph.TRASH, () -> false, () -> {
            int index = selectedIndex();
            if (index >= 0) {
                sendButton(GunsmithMenu.unmountButton(index));
            }
        }, Component.translatable("gui.oa.remove")));
        addRenderableWidget(new ScrollArea(panelLeft() + PARTS_X, panelTop() + PARTS_Y, PARTS_W, PARTS_H, new Parts(), Component.empty()));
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
        State now = new State(tree, selected, placing, stacks);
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
        state = new State(tree, selected, placing, stacks);
    }

    @Override
    protected void updateWidgets() {
        update();
        GunBuild.Spot spot = spot();
        remove.visible = placing == null && spot != null && spot.part() != null;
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
        PartTree tree = tree();
        GunBuild.Spot spot = spot();
        Component heading = placing != null ? partName(placing) : selected != null ? socketName(selected) : null;
        if (heading != null) {
            canvas.text(heading, PARTS_X, 151, canvas.color(Color.TEXT));
        }
        if (tree == null) {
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
        GunStats now = GunStats.of(tree);
        GunStats then = preview == null ? now : GunStats.of(preview);
        for (int i = 0; i < STATS.size(); i++) {
            stat(canvas, STATS.get(i), now, then, TOP + i * 18);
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

    private static void stat(Canvas canvas, Stat stat, GunStats now, GunStats then, int y) {
        double before = stat.value().applyAsDouble(now);
        double after = stat.value().applyAsDouble(then);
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
}
