package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.gui.Glyph;
import com.itmecasey.oa.item.Carry;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;

/** What a slot the server has locked looks like. */
public final class LockedSlots {
    private static final int DARK = 0x90101216;
    private static final int LOCK = 0xA0C8CCD4;

    private LockedSlots() {
    }

    public static void draw(GuiGraphicsExtractor graphics, Slot slot) {
        if (slot.container instanceof Inventory inventory && Carry.locked(inventory.player, slot.getSlotIndex())) {
            Canvas canvas = Canvas.of(graphics);
            canvas.fill(slot.x, slot.y, slot.x + 16, slot.y + 16, DARK);
            if (!slot.hasItem()) {
                canvas.glyphIn(Glyph.LOCK, slot.x + 4, slot.y + 4, 8, 8, LOCK);
            }
        }
    }
}
