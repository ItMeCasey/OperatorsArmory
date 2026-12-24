package com.itmecasey.oa.client;

import com.itmecasey.oa.ModInfo;
import com.itmecasey.barelycore.api.gui.Glyph;
import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.Panels;
import com.itmecasey.barelycore.api.client.screen.CoreContainerScreen;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.bench.GearMenu;
import com.itmecasey.oa.item.Pouches;
import com.itmecasey.oa.item.Rounds;
import java.util.List;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;

/** The player with what they wear, the plates and pouches beside them. */
public final class GearScreen extends CoreContainerScreen<GearMenu> {
    /** What the empty slots for clothing show, in the order of {@link com.itmecasey.oa.item.Wardrobe#SLOTS}. */
    private static final List<Glyph> CLOTHES = List.of(Glyph.HELMET, Glyph.EYE, Glyph.PERSON, Glyph.SHIRT, new Glyph(ModInfo.ID, "glove"));
    private static final int WIDTH = 250;
    private static final int HEIGHT = 198;
    private static final int VIEW_X = 28;
    private static final int VIEW_W = 52;
    private static final int VIEW_H = 73;

    private final Inventory inventory;

    public GearScreen(GearMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title, WIDTH, HEIGHT);
        this.inventory = inventory;
    }

    @Override
    protected void initWidgets() {
    }

    @Override
    protected void drawBackground(Canvas canvas, int mouseX, int mouseY, float partialTick) {
        int x = panelLeft();
        int y = panelTop();
        canvas.fill(x, y, x + WIDTH, y + HEIGHT, canvas.color(Color.PANEL));
        canvas.outline(x, y, WIDTH, HEIGHT, canvas.color(Color.BORDER));
        canvas.fill(x, y, x + WIDTH, y + Panels.BAR, canvas.color(Color.ACCENT));
        for (Slot slot : menu.slots) {
            if (slot.isActive()) {
                Panels.slot(canvas, x + slot.x - 1, y + slot.y - 1);
                if (slot instanceof GearMenu.Own own && own.clothing() >= 0 && !slot.hasItem()) {
                    canvas.glyphIn(CLOTHES.get(own.clothing()), x + slot.x + 2, y + slot.y + 2, 12, 12, canvas.color(Color.TEXT_MUTED));
                }
            }
        }
        int left = x + VIEW_X;
        int top = y + GearMenu.TOP - 1;
        canvas.fill(left, top, left + VIEW_W, top + VIEW_H, canvas.color(Color.SLOT));
        InventoryScreen.extractEntityInInventoryFollowsMouse(canvas.raw(), left, top, left + VIEW_W, top + VIEW_H, 30, .0625F, mouseX, mouseY, inventory.player);
        List<Pouches.Pouch> pouches = menu.pouches();
        for (int i = 0; i < pouches.size(); i++) {
            canvas.fakeItem(Rounds.stack(pouches.get(i).part().id(), 1), x + GearMenu.POUCH_X + i * 18, y + GearMenu.SLOTS_Y);
        }
    }

    @Override
    protected void drawOver(Canvas canvas, int mouseX, int mouseY) {
        if (menu.hasPlates()) {
            canvas.text(Component.translatable("gui.oa.plates"), GearMenu.PLATE_X - 1, GearMenu.TOP - 1, canvas.color(Color.TEXT));
        }
        if (!menu.pouches().isEmpty()) {
            canvas.text(Component.translatable("gui.oa.pouches"), GearMenu.POUCH_X + 17, GearMenu.TOP - 1, canvas.color(Color.TEXT));
        }
    }
}
