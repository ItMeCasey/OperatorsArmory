package com.itmecasey.oa.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.screen.CoreContainerScreen;
import com.itmecasey.barelycore.api.client.widget.GlyphButton;
import com.itmecasey.barelycore.api.client.widget.TextButton;
import com.itmecasey.barelycore.api.gui.Glyph;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.item.Rounds;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.BiConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.TagKey;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.inventory.ContainerInput;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** The guide book: chapters down the left, pages with pictures, words and recipes on the right. What is in it comes from {@code guide.json}. */
public final class GuideScreen extends CoreContainerScreen<GuideMenu> {
    private static final int WIDTH = 336;
    private static final int HEIGHT = 228;
    private static final int SIDE = 98;
    private static final int BODY_X = SIDE + 10;
    private static final int BODY_WIDTH = WIDTH - BODY_X - 10;
    private static final int ACCENT = 0xFFC98A3A;
    private static final int PICTURE = 112;
    private static final int RECIPE_Y = 32;
    private static final int RECIPE_HEIGHT = 86;

    /** Opens an item's recipes, or with true what it is used in. Set by the recipe viewer that is installed. */
    public static @Nullable BiConsumer<ItemStack, Boolean> viewer;

    private record Cell(String item, int count) {
    }

    private record Recipe(String result, int count, List<Cell> cells) {
    }

    private record Page(String key, @Nullable String picture, List<Recipe> recipes) {
    }

    private record Chapter(String key, ItemStack icon, List<Page> pages) {
    }

    private List<Chapter> chapters;
    private int chapter;
    private int page;
    private GlyphButton previous;
    private GlyphButton next;

    public GuideScreen() {
        super(new GuideMenu(), Minecraft.getInstance().player.getInventory(), Component.translatable("gui.oa.guide"), WIDTH, HEIGHT);
    }

    static int slotX(int n) {
        return BODY_X + (BODY_WIDTH - 120) / 2 + (n == 9 ? 100 : n % 3 * 20);
    }

    static int slotY(int recipe, int n) {
        return RECIPE_Y + recipe * RECIPE_HEIGHT + 13 + (n == 9 ? 20 : n / 3 * 20);
    }

    /** Nothing here moves: a click on an item opens its recipes (left) or what it is used in (right), in the installed viewer. */
    @Override
    protected void slotClicked(Slot slot, int slotId, int buttonNum, ContainerInput input) {
        if (slot != null && slot.hasItem() && input == ContainerInput.PICKUP && viewer != null) {
            viewer.accept(slot.getItem().copyWithCount(1), buttonNum == 1);
        }
    }

    @Override
    protected void drawLabels(Canvas canvas, int mouseX, int mouseY) {
        canvas.text(title, 8, 6, canvas.color(Color.TEXT));
    }

    private static List<Chapter> read() {
        try (InputStream in = GuideScreen.class.getResourceAsStream("/assets/oa/guide.json")) {
            List<Chapter> out = new ArrayList<>();
            for (JsonElement c : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("chapters")) {
                JsonObject chapter = c.getAsJsonObject();
                List<Page> pages = new ArrayList<>();
                for (JsonElement p : chapter.getAsJsonArray("pages")) {
                    JsonObject page = p.getAsJsonObject();
                    List<Recipe> recipes = new ArrayList<>();
                    if (page.has("recipes")) {
                        page.getAsJsonArray("recipes").forEach(r -> recipes.add(recipe(r.getAsJsonObject())));
                    }
                    pages.add(new Page(page.get("key").getAsString(), page.has("picture") ? page.get("picture").getAsString() : null, recipes));
                }
                out.add(new Chapter(chapter.get("key").getAsString(), Rounds.stack(chapter.get("icon").getAsString(), 1), pages));
            }
            return out;
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static Recipe recipe(JsonObject json) {
        List<Cell> cells = new ArrayList<>();
        json.getAsJsonArray("cells").forEach(c -> cells.add(new Cell(c.getAsJsonObject().get("item").getAsString(), c.getAsJsonObject().get("count").getAsInt())));
        return new Recipe(json.get("result").getAsString(), json.get("count").getAsInt(), cells);
    }

    /** An item, or one after the other of those in a tag. */
    private static ItemStack stack(Cell cell) {
        if (cell.item().isEmpty()) {
            return ItemStack.EMPTY;
        }
        if (!cell.item().startsWith("#")) {
            return Rounds.stack(cell.item(), cell.count());
        }
        var items = BuiltInRegistries.ITEM.get(TagKey.create(Registries.ITEM, Identifier.parse(cell.item().substring(1))));
        return items.isEmpty() || items.get().size() == 0 ? ItemStack.EMPTY : new ItemStack(items.get().get((int) (System.currentTimeMillis() / 1000 % items.get().size())), cell.count());
    }

    @Override
    protected void initWidgets() {
        if (chapters == null) {
            chapters = read();
        }
        int x = panelLeft();
        int y = panelTop();
        for (int n = 0; n < chapters.size(); n++) {
            int index = n;
            addRenderableWidget(new TextButton(x + 27, y + 30 + n * row(), SIDE - 32, Component.translatable("book.oa.chapter." + chapters.get(n).key()), () -> open(index)));
        }
        previous = addRenderableWidget(GlyphButton.plain(x + BODY_X, y + HEIGHT - 21, 16, Glyph.CHEVRON_LEFT, () -> false, () -> turn(-1), Component.translatable("gui.oa.previous")));
        next = addRenderableWidget(GlyphButton.plain(x + WIDTH - 26, y + HEIGHT - 21, 16, Glyph.CHEVRON_RIGHT, () -> false, () -> turn(1), Component.translatable("gui.oa.next")));
        updateWidgets();
    }

    /** From one chapter to the next in the list: closer together when there are many. */
    private int row() {
        return Math.min(22, (HEIGHT - 32) / chapters.size());
    }

    public int chapters() {
        return chapters.size();
    }

    public int pages() {
        return chapters.get(chapter).pages().size();
    }

    /** Opens a chapter at its first page. */
    public void open(int index) {
        chapter = Math.floorMod(index, chapters.size());
        page = 0;
    }

    /** Forward or back a page, running on into the neighboring chapter. */
    public void turn(int by) {
        page += by;
        if (page < 0 && chapter > 0) {
            chapter--;
            page = pages() - 1;
        } else if (page >= pages() && chapter < chapters.size() - 1) {
            chapter++;
            page = 0;
        }
        page = Math.clamp(page, 0, pages() - 1);
    }

    private Page shown() {
        return chapters.get(chapter).pages().get(page);
    }

    @Override
    protected void updateWidgets() {
        if (chapters == null || previous == null) {
            return;
        }
        for (int i = 0; i < GuideMenu.EACH * 2; i++) {
            Recipe recipe = i / GuideMenu.EACH < shown().recipes().size() ? shown().recipes().get(i / GuideMenu.EACH) : null;
            int n = i % GuideMenu.EACH;
            menu.shown.setItem(i, recipe == null ? ItemStack.EMPTY : n == 9 ? Rounds.stack(recipe.result(), recipe.count()) : n < recipe.cells().size() ? stack(recipe.cells().get(n)) : ItemStack.EMPTY);
        }
        previous.active = chapter > 0 || page > 0;
        next.active = chapter < chapters.size() - 1 || page < pages() - 1;
    }

    private List<FormattedCharSequence> words() {
        String text = Component.translatable("book.oa." + shown().key()).getString().replace("{headshot}", String.format(Locale.ROOT, OaConfig.headshot.get() % 1 == 0 ? "%.0f" : "%.1f", OaConfig.headshot.get()));
        return Minecraft.getInstance().font.split(Component.literal(text), BODY_WIDTH);
    }


    /** How many pixels of the open page's words run past the space for them; 0 when they fit. */
    public int over() {
        return shown().recipes().isEmpty() ? Math.max(0, 30 + (shown().picture() == null ? 0 : PICTURE + 7) + words().size() * 10 - (HEIGHT - 24)) : 0;
    }

    public String name() {
        return shown().key() + " " + (page + 1);
    }

    @Override
    protected void drawBackground(Canvas canvas, int mouseX, int mouseY, float partialTick) {
        super.drawBackground(canvas, mouseX, mouseY, partialTick);
        if (chapters == null) {
            return;
        }
        int x = panelLeft();
        int y = panelTop();
        int color = canvas.color(Color.TEXT);
        canvas.fill(x + SIDE, y + 22, x + SIDE + 1, y + HEIGHT - 8, 0x40808080);
        for (int n = 0; n < chapters.size(); n++) {
            canvas.fakeItem(chapters.get(n).icon(), x + 7, y + 28 + n * row());
            if (n == chapter) {
                canvas.fill(x + 3, y + 28 + n * row(), x + 5, y + 44 + n * row(), ACCENT);
            }
        }
        Page shown = shown();
        int left = x + BODY_X;
        int top = y + 33;
        canvas.text(Component.translatable("book.oa." + shown.key() + ".title"), left, y + 18, color);
        canvas.fill(left, y + 28, x + WIDTH - 10, y + 29, ACCENT);
        if (shown.picture() != null) {
            int at = left + (BODY_WIDTH - PICTURE) / 2;
            canvas.outline(at - 1, top - 1, PICTURE + 2, PICTURE + 2, ACCENT);
            canvas.image(ModInfo.ID, "textures/gui/guide/" + shown.picture() + ".png", at, top, PICTURE, PICTURE, 256, 0xFFFFFFFF);
            top += PICTURE + 5;
        }
        if (shown.recipes().isEmpty()) {
            for (FormattedCharSequence line : words()) {
                canvas.raw().text(canvas.font(), line, left, top, color, false);
                top += 10;
            }
        }
        for (int i = 0; i < shown.recipes().size(); i++) {
            recipe(canvas, shown.recipes().get(i), i);
        }
        Component count = Component.literal((page + 1) + " / " + pages());
        canvas.text(count, left + (BODY_WIDTH - canvas.textWidth(count)) / 2, y + HEIGHT - 17, color);
    }

    private void recipe(Canvas canvas, Recipe recipe, int at) {
        Component name = Rounds.stack(recipe.result(), 1).getHoverName();
        canvas.text(name, panelLeft() + BODY_X + (BODY_WIDTH - canvas.textWidth(name)) / 2, panelTop() + RECIPE_Y + at * RECIPE_HEIGHT + 2, canvas.color(Color.TEXT));
        for (int n = 0; n < GuideMenu.EACH; n++) {
            int left = panelLeft() + slotX(n);
            int top = panelTop() + slotY(at, n);
            canvas.fill(left, top, left + 18, top + 18, 0x30604820);
            canvas.outline(left, top, 18, 18, n == 9 ? ACCENT : 0x60808080);
        }
        canvas.text(Component.literal("->"), panelLeft() + slotX(0) + 71, panelTop() + slotY(at, 3) + 5, canvas.color(Color.TEXT));
    }
}
