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
import java.util.Map;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;

/** The player with what they wear, the plates and pouches beside them. */
public final class GearScreen extends CoreContainerScreen<GearMenu> {
    /** What the empty slots for clothing show, in the order of {@link com.itmecasey.oa.item.Wardrobe#SLOTS}. */
    private static final List<Glyph> CLOTHES = List.of(Glyph.HELMET, Glyph.EYE, Glyph.PERSON, Glyph.SHIRT, new Glyph(ModInfo.ID, "glove"));
    /** The same for the rig, the backpack and the secure container. */
    private static final List<Glyph> CARRY = List.of(new Glyph(ModInfo.ID, "rig"), Glyph.BACKPACK, Glyph.LOCK);
    /** The item that stands over the pockets of a rig that are made for one kind of thing. */
    private static final Map<Pouches.Kind, String> KINDS = Map.of(Pouches.Kind.MAGAZINES, "oa:magazine_pouch", Pouches.Kind.ROUNDS, "oa:shell_pouch", Pouches.Kind.GRENADES, "oa:grenade_pouch");
    private static final int WIDTH = 423;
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
                if (slot instanceof GearMenu.Own own && own.carrying() >= 0 && !slot.hasItem()) {
                    canvas.glyphIn(CARRY.get(own.carrying()), x + slot.x + 2, y + slot.y + 2, 12, 12, canvas.color(Color.TEXT_MUTED));
                }
            } else if (slot instanceof GearMenu.Own own && own.inBag()) {
                canvas.outline(x + slot.x, y + slot.y, 16, 16, canvas.color(Color.SLOT));
            }
        }
        int left = x + VIEW_X;
        int top = y + GearMenu.TOP - 1;
        canvas.fill(left, top, left + VIEW_W, top + VIEW_H, canvas.color(Color.SLOT));
        InventoryScreen.extractEntityInInventoryFollowsMouse(canvas.raw(), left, top, left + VIEW_W, top + VIEW_H, 30, .0625F, mouseX, mouseY, inventory.player);
        List<Pouches.Pouch> pouches = menu.pouches();
        for (int i = 0; i < pouches.size(); i++) {
            Pouches.Pouch pouch = pouches.get(i);
            Pouches.Kind kind = pouch.part().worn() == null ? null : pouch.kinds().iterator().next();
            int at = x + GearMenu.POUCH_X + i * 18;
            if (kind == Pouches.Kind.ANYTHING) {
                canvas.glyphIn(Glyph.CHEST, at + 2, y + GearMenu.SLOTS_Y + 2, 12, 12, canvas.color(Color.TEXT_MUTED));
            } else {
                canvas.fakeItem(Rounds.stack(kind == null ? pouch.part().id() : KINDS.get(kind), 1), at, y + GearMenu.SLOTS_Y);
            }
        }
    }

    @Override
    protected void drawOver(Canvas canvas, int mouseX, int mouseY) {
        if (menu.hasPlates()) {
            canvas.text(Component.translatable("gui.oa.plates"), GearMenu.PLATE_X - 1, GearMenu.TOP - 1, canvas.color(Color.TEXT));
        }
        if (!menu.pouches().isEmpty()) {
            canvas.text(Component.translatable(menu.pouches().getFirst().part().worn() == null ? "gui.oa.pouches" : "gui.oa.pockets"), GearMenu.POUCH_X + 17, GearMenu.TOP - 1, canvas.color(Color.TEXT));
        }
        canvas.text(Component.translatable("gui.oa.backpack"), GearMenu.BAG_X - 1, GearMenu.TOP - 1, canvas.color(Color.TEXT));
        canvas.text(Component.translatable("gui.oa.secure"), GearMenu.BAG_X - 1, GearMenu.SAFE_Y - 12, canvas.color(Color.TEXT));
    }
}
