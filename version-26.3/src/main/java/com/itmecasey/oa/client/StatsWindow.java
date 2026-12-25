package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.widget.PopupWindow;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.bench.GearMenu;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.item.ArmorItem;
import java.util.Locale;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/** What the player carries in kilograms, and the armor level of each place on the body. */
final class StatsWindow extends PopupWindow {
    private static final int WIDTH = 130;
    private static final int ROW = 11;
    private static final int TOP = 22;
    private static final int GAP = 5;

    private final GearMenu menu;
    private final Player player;

    StatsWindow(GearMenu menu, Player player) {
        super(WIDTH, TOP + (Armor.Zone.values().length + 2) * ROW + GAP + 5, Component.translatable("gui.oa.stats"));
        this.menu = menu;
        this.player = player;
    }

    static int level(Player player, Armor.Zone zone) {
        int level = 0;
        for (EquipmentSlot slot : ArmorItem.SLOTS) {
            ItemStack worn = player.getItemBySlot(slot);
            Armor.Cover cover = ArmorItem.isWorn(worn) ? ArmorItem.cover(worn, zone) : null;
            level = cover == null ? level : Math.max(level, cover.level());
        }
        return level;
    }

    private void row(Canvas canvas, int y, String key, String value, int color) {
        canvas.text(Component.translatable("stat.oa." + key), left() + 9, y, color);
        Component text = Component.literal(value);
        canvas.text(text, left() + WIDTH - 9 - canvas.textWidth(text), y, canvas.color(Color.TEXT));
    }

    @Override
    protected void drawContents(Canvas canvas, int mouseX, int mouseY) {
        int y = top() + TOP;
        row(canvas, y, "weight", Component.translatable("gui.oa.weight", String.format(Locale.ROOT, "%.1f", menu.weight())).getString(), canvas.color(Color.TEXT));
        y += ROW + GAP;
        row(canvas, y, "armor_level", "", canvas.color(Color.TEXT));
        for (Armor.Zone zone : Armor.Zone.values()) {
            y += ROW;
            int level = level(player, zone);
            row(canvas, y, "zone_" + zone.name().toLowerCase(Locale.ROOT), level == 0 ? "-" : String.valueOf(level), canvas.color(Color.TEXT_MUTED));
        }
    }
}
