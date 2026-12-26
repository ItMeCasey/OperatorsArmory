package com.itmecasey.oa.api.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.gui.Glyph;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;

/**
 * The tabs other mods add to the Worn Gear screen, after the player's own. Client only: register once while the client starts. Names and arguments here stay as
 * they are. What a tab shows from the server, its mod sends itself.
 */
public final class GearTabs {
    /** The place under the tab bar, in screen pixels. */
    public record Area(int x, int y, int width, int height) {
    }

    /** What a tab shows. All positions are screen pixels. */
    public interface Content {
        /** Whether the tab is there at all right now. */
        default boolean visible() {
            return true;
        }

        /** The tab has just been switched to. */
        default void shown() {
        }

        void draw(Canvas canvas, Area area, int mouseX, int mouseY, float partialTick);

        /** A press inside the area; {@code button} is 0 for left, 1 for right. */
        default void click(Area area, double mouseX, double mouseY, int button) {
        }

        /** The wheel inside the area; up is positive. */
        default void scroll(Area area, double mouseX, double mouseY, double amount) {
        }
    }

    public record Tab(Identifier id, Component name, Glyph glyph, int order, Content content) {
    }

    private static final List<Tab> TABS = new ArrayList<>();

    private GearTabs() {
    }

    /** Lower {@code order} stands further left. A tab of the same id is replaced. */
    public static synchronized void register(Identifier id, Component name, Glyph glyph, int order, Content content) {
        TABS.removeIf(tab -> tab.id().equals(id));
        TABS.add(new Tab(id, name, glyph, order, content));
        TABS.sort(Comparator.comparingInt(Tab::order).thenComparing(tab -> tab.id().toString()));
    }

    /** The tabs to show now, in order. */
    public static synchronized List<Tab> shown() {
        return TABS.stream().filter(tab -> tab.content().visible()).toList();
    }
}
