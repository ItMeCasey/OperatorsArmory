package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.Panels;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.ItemActionRules;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Load;
import com.itmecasey.oa.item.Rounds;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.math.Transformation;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.state.ItemDisplayEntityRenderState;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemContainerContents;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.jspecify.annotations.Nullable;

/**
 * Floating Tarkov-style item overlays for {@link GearScreen}:
 * context menu, inspect info card, rotatable 3D viewer, and delete confirmation modal.
 */
final class ItemOverlays {
    private static final int MARGIN = 4;
    private static final int ROW_H = 14;
    private static final int MENU_MIN_W = 88;
    private static final int MENU_PAD = 4;
    private static final int SEPARATOR_H = 5;
    private static final int INSPECT_W = 200;
    private static final int VIEWER_W = 360;
    private static final int VIEWER_H = 220;
    private static final int VIEWER_SIDE = 148;
    private static final int CONFIRM_W = 190;
    private static final int CONFIRM_H = 74;
    private static final int DANGER = 0xFFD0463C;
    private static final int HOVER = 0x30FFFFFF;

    record MenuEntry(Component label, boolean enabled, boolean separatorBefore, boolean danger, Runnable onClick) {
    }

    private record StatLine(String label, String value, boolean heading) {
    }

    private static final class ContextMenu {
        final int x;
        final int y;
        final int w;
        final int h;
        final List<MenuEntry> entries;

        ContextMenu(int x, int y, int w, int h, List<MenuEntry> entries) {
            this.x = x;
            this.y = y;
            this.w = w;
            this.h = h;
            this.entries = entries;
        }

        boolean inside(double mx, double my) {
            return mx >= x && mx < x + w && my >= y && my < y + h;
        }

        int entryY(int index) {
            int cur = y + MENU_PAD;
            for (int i = 0; i < index; i++) {
                if (entries.get(i).separatorBefore()) {
                    cur += SEPARATOR_H;
                }
                cur += ROW_H;
            }
            if (entries.get(index).separatorBefore()) {
                cur += SEPARATOR_H;
            }
            return cur;
        }

        @Nullable MenuEntry at(double mx, double my) {
            if (!inside(mx, my)) {
                return null;
            }
            for (int i = 0; i < entries.size(); i++) {
                int ey = entryY(i);
                if (my >= ey && my < ey + ROW_H) {
                    return entries.get(i);
                }
            }
            return null;
        }
    }

    private static final class InspectCard {
        final int x;
        final int y;
        final int w;
        final int h;
        final ItemStack stack;
        final List<StatLine> lines;

        InspectCard(int x, int y, int w, int h, ItemStack stack, List<StatLine> lines) {
            this.x = x;
            this.y = y;
            this.w = w;
            this.h = h;
            this.stack = stack;
            this.lines = lines;
        }

        boolean inside(double mx, double my) {
            return mx >= x && mx < x + w && my >= y && my < y + h;
        }

        boolean onClose(double mx, double my) {
            return mx >= x + w - 16 && mx < x + w - 2 && my >= y + 2 && my < y + 16;
        }
    }

    private static final class ViewerWindow {
        final int x;
        final int y;
        final int w = VIEWER_W;
        final int h = VIEWER_H;
        final int viewX;
        final int viewY;
        final int viewW;
        final int viewH;
        final int resetX;
        final int resetY;
        final int resetW = 42;
        final int resetH = 14;
        final ItemStack stack;
        final List<StatLine> lines;
        final @Nullable GunBox gunBox;
        final float defaultYaw;
        final float defaultPitch;
        float yaw;
        float pitch;
        float zoom = 1.0F;
        boolean dragging;
        double lastX;
        double lastY;
        double scroll;

        ViewerWindow(int screenW, int screenH, ItemStack stack, List<StatLine> lines) {
            ItemActionRules.Bounds pos = ItemActionRules.clamp((screenW - VIEWER_W) / 2, (screenH - VIEWER_H) / 2, VIEWER_W, VIEWER_H, screenW, screenH, MARGIN);
            this.x = pos.x();
            this.y = pos.y();
            this.viewX = x + 6;
            this.viewY = y + 20;
            this.viewW = VIEWER_W - VIEWER_SIDE - 14;
            this.viewH = VIEWER_H - 26;
            this.resetX = viewX + viewW - resetW - 4;
            this.resetY = viewY + viewH - resetH - 4;
            this.stack = stack;
            this.lines = lines;
            boolean hasTree = GunItem.isGun(stack) || ArmorItem.isWorn(stack);
            if (hasTree) {
                PartTree tree = GunItem.tree(stack);
                this.gunBox = GunBox.of(tree);
                GunPart part = GunParts.known(tree.part());
                this.defaultYaw = part.isRoot() ? -70F : part.worn() == GunPart.Slot.BACK ? 150F : -30F;
                this.defaultPitch = 14F;
            } else {
                this.gunBox = null;
                this.defaultYaw = -35F;
                this.defaultPitch = 20F;
            }
            reset();
        }

        void reset() {
            yaw = defaultYaw;
            pitch = defaultPitch;
            zoom = 1.0F;
        }

        boolean inside(double mx, double my) {
            return mx >= x && mx < x + w && my >= y && my < y + h;
        }

        boolean inViewport(double mx, double my) {
            return mx >= viewX && mx < viewX + viewW && my >= viewY && my < viewY + viewH;
        }

        boolean inSidebar(double mx, double my) {
            return mx >= viewX + viewW + 4 && mx < x + w - 4 && my >= viewY && my < y + h - 4;
        }

        boolean onReset(double mx, double my) {
            return mx >= resetX && mx < resetX + resetW && my >= resetY && my < resetY + resetH;
        }

        boolean onClose(double mx, double my) {
            return mx >= x + w - 16 && mx < x + w - 2 && my >= y + 2 && my < y + 16;
        }
    }

    private static final class ConfirmModal {
        final int x;
        final int y;
        final int w = CONFIRM_W;
        final int h = CONFIRM_H;
        final int cancelX;
        final int cancelY;
        final int btnW = 68;
        final int btnH = 16;
        final int deleteX;
        final int deleteY;
        final Component title;
        final Component message;
        final Runnable onConfirm;

        ConfirmModal(int screenW, int screenH, Component title, Component message, Runnable onConfirm) {
            ItemActionRules.Bounds pos = ItemActionRules.clamp((screenW - CONFIRM_W) / 2, (screenH - CONFIRM_H) / 2, CONFIRM_W, CONFIRM_H, screenW, screenH, MARGIN);
            this.x = pos.x();
            this.y = pos.y();
            this.cancelX = x + 18;
            this.cancelY = y + CONFIRM_H - 24;
            this.deleteX = x + CONFIRM_W - 18 - btnW;
            this.deleteY = this.cancelY;
            this.title = title;
            this.message = message;
            this.onConfirm = onConfirm;
        }

        boolean onCancel(double mx, double my) {
            return mx >= cancelX && mx < cancelX + btnW && my >= cancelY && my < cancelY + btnH;
        }

        boolean onDelete(double mx, double my) {
            return mx >= deleteX && mx < deleteX + btnW && my >= deleteY && my < deleteY + btnH;
        }
    }

    private @Nullable ContextMenu menu;
    private @Nullable InspectCard inspect;
    private @Nullable ViewerWindow viewer;
    private @Nullable ConfirmModal confirm;

    boolean hasMenu() {
        return menu != null;
    }

    boolean hasAny() {
        return menu != null || inspect != null || viewer != null || confirm != null;
    }

    void closeAll() {
        menu = null;
        inspect = null;
        viewer = null;
        confirm = null;
    }

    void openMenu(int anchorX, int anchorY, int screenW, int screenH, List<MenuEntry> entries) {
        if (entries.isEmpty()) {
            menu = null;
            return;
        }
        var font = Minecraft.getInstance().font;
        int w = MENU_MIN_W;
        int h = MENU_PAD * 2;
        for (MenuEntry entry : entries) {
            w = Math.max(w, font.width(entry.label()) + 16);
            if (entry.separatorBefore()) {
                h += SEPARATOR_H;
            }
            h += ROW_H;
        }
        ItemActionRules.Bounds pos = ItemActionRules.clamp(anchorX, anchorY, w, h, screenW, screenH, MARGIN);
        menu = new ContextMenu(pos.x(), pos.y(), w, h, entries);
    }

    void openInspect(int anchorX, int anchorY, int screenW, int screenH, ItemStack stack, Player player) {
        menu = null;
        List<StatLine> lines = buildInfoLines(stack, player);
        int maxLines = Math.min(lines.size(), 18);
        int h = Math.min(screenH - MARGIN * 2, 26 + maxLines * 10 + 8);
        ItemActionRules.Bounds pos = ItemActionRules.clamp(anchorX + 6, anchorY + 6, INSPECT_W, h, screenW, screenH, MARGIN);
        inspect = new InspectCard(pos.x(), pos.y(), INSPECT_W, h, stack.copy(), lines);
    }

    void openViewer(int screenW, int screenH, ItemStack stack, Player player) {
        menu = null;
        inspect = null;
        List<StatLine> lines = buildInfoLines(stack, player);
        viewer = new ViewerWindow(screenW, screenH, stack.copy(), lines);
    }

    void openDeleteConfirm(int screenW, int screenH, ItemStack stack, Runnable onConfirm) {
        menu = null;
        confirm = new ConfirmModal(
                screenW,
                screenH,
                Component.translatable("gui.oa.menu.delete_title"),
                Component.translatable("gui.oa.menu.delete_confirm", stack.getHoverName()),
                onConfirm);
    }

    /** Handles Escape key: closes the topmost open overlay. Returns true if consumed. */
    boolean escape() {
        if (confirm != null) {
            confirm = null;
            return true;
        }
        if (menu != null) {
            menu = null;
            return true;
        }
        if (viewer != null) {
            viewer = null;
            return true;
        }
        if (inspect != null) {
            inspect = null;
            return true;
        }
        return false;
    }

    /** Handles mouse clicks for active overlays. Returns true if consumed. */
    boolean click(double mx, double my, int button) {
        if (confirm != null) {
            if (button == InputConstants.MOUSE_BUTTON_LEFT) {
                if (confirm.onCancel(mx, my)) {
                    confirm = null;
                } else if (confirm.onDelete(mx, my)) {
                    Runnable action = confirm.onConfirm;
                    confirm = null;
                    action.run();
                }
            }
            return true;
        }
        if (menu != null) {
            MenuEntry entry = menu.at(mx, my);
            if (entry != null && button == InputConstants.MOUSE_BUTTON_LEFT) {
                menu = null;
                if (entry.enabled()) {
                    entry.onClick().run();
                }
                return true;
            }
            if (!menu.inside(mx, my)) {
                menu = null;
                return button == InputConstants.MOUSE_BUTTON_LEFT;
            }
            return true;
        }
        if (viewer != null) {
            if (viewer.onClose(mx, my) && button == InputConstants.MOUSE_BUTTON_LEFT) {
                viewer = null;
                return true;
            }
            if (viewer.onReset(mx, my) && button == InputConstants.MOUSE_BUTTON_LEFT) {
                viewer.reset();
                return true;
            }
            if (viewer.inViewport(mx, my)) {
                viewer.dragging = true;
                viewer.lastX = mx;
                viewer.lastY = my;
                return true;
            }
            if (!viewer.inside(mx, my) && button == InputConstants.MOUSE_BUTTON_LEFT) {
                viewer = null;
            }
            return true;
        }
        if (inspect != null) {
            if (inspect.onClose(mx, my) && button == InputConstants.MOUSE_BUTTON_LEFT) {
                inspect = null;
                return true;
            }
            if (!inspect.inside(mx, my)) {
                inspect = null;
                return button == InputConstants.MOUSE_BUTTON_LEFT;
            }
            return true;
        }
        return false;
    }

    boolean drag(double mx, double my) {
        if (viewer != null && viewer.dragging) {
            viewer.yaw += (float) (mx - viewer.lastX);
            viewer.pitch = Math.clamp(viewer.pitch + (float) (my - viewer.lastY), -90F, 90F);
            viewer.lastX = mx;
            viewer.lastY = my;
            return true;
        }
        return confirm != null || menu != null;
    }

    boolean release() {
        if (viewer != null && viewer.dragging) {
            viewer.dragging = false;
            return true;
        }
        return false;
    }

    boolean scroll(double mx, double my, double amount) {
        if (confirm != null || menu != null) {
            return true;
        }
        if (viewer != null) {
            if (viewer.inViewport(mx, my)) {
                viewer.zoom = Math.clamp(viewer.zoom * (float) Math.pow(1.15, amount), 0.5F, 4.0F);
            } else if (viewer.inSidebar(mx, my)) {
                viewer.scroll = Math.max(0, viewer.scroll - amount * 14);
            }
            return true;
        }
        return inspect != null && inspect.inside(mx, my);
    }

    void draw(Canvas canvas, int mouseX, int mouseY) {
        if (inspect != null) {
            canvas.nextLayer();
            drawInspect(canvas, inspect, mouseX, mouseY);
        }
        if (viewer != null) {
            canvas.nextLayer();
            drawViewer(canvas, viewer, mouseX, mouseY);
        }
        if (menu != null) {
            canvas.nextLayer();
            drawMenu(canvas, menu, mouseX, mouseY);
        }
        if (confirm != null) {
            canvas.nextLayer();
            drawConfirm(canvas, confirm, mouseX, mouseY);
        }
    }

    private void drawMenu(Canvas canvas, ContextMenu m, int mouseX, int mouseY) {
        Panels.panel(canvas, m.x, m.y, m.w, m.h);
        int textColor = canvas.color(Color.TEXT);
        int muted = canvas.color(Color.TEXT_MUTED);
        int accent = canvas.color(Color.ACCENT);
        int curY = m.y + MENU_PAD;
        for (MenuEntry entry : m.entries) {
            if (entry.separatorBefore()) {
                canvas.fill(m.x + 5, curY + 2, m.x + m.w - 5, curY + 3, canvas.color(Color.SLOT));
                curY += SEPARATOR_H;
            }
            boolean hovered = entry.enabled() && mouseX >= m.x + 2 && mouseX < m.x + m.w - 2 && mouseY >= curY && mouseY < curY + ROW_H;
            if (hovered) {
                canvas.fill(m.x + 2, curY, m.x + m.w - 2, curY + ROW_H, HOVER);
                canvas.fill(m.x + 2, curY, m.x + 4, curY + ROW_H, entry.danger() ? DANGER : accent);
            }
            int col = !entry.enabled() ? muted : entry.danger() ? DANGER : textColor;
            canvas.text(entry.label(), m.x + 8, curY + 3, col);
            curY += ROW_H;
        }
    }

    private void drawInspect(Canvas canvas, InspectCard card, int mouseX, int mouseY) {
        Panels.panel(canvas, card.x, card.y, card.w, card.h);
        canvas.fill(card.x + 1, card.y + 1, card.x + card.w - 1, card.y + 20, canvas.color(Color.SLOT));
        canvas.raw().item(card.stack, card.x + 4, card.y + 2);
        String name = canvas.font().plainSubstrByWidth(card.stack.getHoverName().getString(), card.w - 42);
        canvas.text(Component.literal(name), card.x + 23, card.y + 6, canvas.color(Color.TEXT));
        drawCloseButton(canvas, card.x + card.w - 16, card.y + 3, card.onClose(mouseX, mouseY));
        drawStatLines(canvas, card.lines, card.x + 7, card.y + 24, card.w - 14, card.h - 28, 0);
    }

    private void drawViewer(Canvas canvas, ViewerWindow v, int mouseX, int mouseY) {
        Panels.panel(canvas, v.x, v.y, v.w, v.h);
        canvas.fill(v.x + 1, v.y + 1, v.x + v.w - 1, v.y + 18, canvas.color(Color.SLOT));
        String title = v.stack.getHoverName().getString();
        canvas.text(Component.literal(canvas.font().plainSubstrByWidth(title, v.w - 28)), v.x + 7, v.y + 5, canvas.color(Color.TEXT));
        drawCloseButton(canvas, v.x + v.w - 16, v.y + 2, v.onClose(mouseX, mouseY));

        // 3D viewport
        canvas.fill(v.viewX, v.viewY, v.viewX + v.viewW, v.viewY + v.viewH, canvas.color(Color.SLOT));
        canvas.enableScissor(v.viewX, v.viewY, v.viewX + v.viewW, v.viewY + v.viewH);
        Quaternionf rot = GunView.rotation(v.yaw, v.pitch);
        if (v.gunBox != null) {
            float across = Math.max(v.gunBox.length(), v.gunBox.width());
            float high = Math.max(v.gunBox.height(), 0.25F);
            float scale = v.zoom * 16F * Math.min((v.viewW - 24F) / Math.max(across, 0.25F), (v.viewH - 24F) / high);
            GunView.model(canvas, v.stack, v.gunBox, scale, rot, v.viewX, v.viewY, v.viewW, v.viewH);
        } else {
            renderGeneric3dItem(canvas, v.stack, v.zoom * Math.min(v.viewW, v.viewH) * 0.58F, rot, v.viewX, v.viewY, v.viewW, v.viewH);
        }
        canvas.nextLayer();
        Component hint = Component.translatable("gui.oa.menu.viewer_hint");
        int maxHintW = Math.max(0, v.resetX - (v.viewX + 5) - 4);
        String hintText = canvas.font().plainSubstrByWidth(hint.getString(), maxHintW);
        canvas.text(Component.literal(hintText), v.viewX + 5, v.viewY + v.viewH - 12, canvas.color(Color.TEXT_MUTED));
        boolean overReset = v.onReset(mouseX, mouseY);
        canvas.fill(v.resetX, v.resetY, v.resetX + v.resetW, v.resetY + v.resetH, canvas.color(overReset ? Color.ACCENT : Color.BUTTON));
        Component resetLabel = Component.translatable("gui.oa.menu.reset");
        canvas.text(resetLabel, v.resetX + (v.resetW - canvas.textWidth(resetLabel)) / 2, v.resetY + 3, canvas.color(Color.TEXT));
        canvas.disableScissor();

        // Stats sidebar
        int sx = v.viewX + v.viewW + 6;
        int sw = VIEWER_SIDE - 4;
        int sy = v.viewY;
        int sh = v.viewH;
        canvas.fill(sx - 2, sy, sx + sw, sy + sh, canvas.color(Color.SLOT));
        int maxScroll = Math.max(0, v.lines.size() * 10 - sh + 8);
        if (v.scroll > maxScroll) {
            v.scroll = maxScroll;
        }
        drawStatLines(canvas, v.lines, sx + 3, sy + 4, sw - 6, sh - 8, (int) Math.round(v.scroll));
    }

    private void drawConfirm(Canvas canvas, ConfirmModal c, int mouseX, int mouseY) {
        Panels.panel(canvas, c.x, c.y, c.w, c.h);
        canvas.fill(c.x + 1, c.y + 1, c.x + c.w - 1, c.y + 17, canvas.color(Color.SLOT));
        canvas.text(c.title, c.x + 7, c.y + 5, canvas.color(Color.TEXT));
        var font = canvas.font();
        List<FormattedCharSequence> wrapped = font.split(c.message, c.w - 16);
        for (int i = 0; i < Math.min(2, wrapped.size()); i++) {
            canvas.raw().text(font, wrapped.get(i), c.x + 8, c.y + 23 + i * 10, canvas.color(Color.TEXT), false);
        }
        boolean overCancel = c.onCancel(mouseX, mouseY);
        canvas.fill(c.cancelX, c.cancelY, c.cancelX + c.btnW, c.cancelY + c.btnH, canvas.color(Color.BUTTON));
        if (overCancel) {
            canvas.outline(c.cancelX, c.cancelY, c.btnW, c.btnH, canvas.color(Color.ACCENT));
        }
        Component cancelText = Component.translatable("gui.oa.menu.cancel");
        canvas.text(cancelText, c.cancelX + (c.btnW - canvas.textWidth(cancelText)) / 2, c.cancelY + 4, canvas.color(Color.TEXT));

        boolean overDelete = c.onDelete(mouseX, mouseY);
        canvas.fill(c.deleteX, c.deleteY, c.deleteX + c.btnW, c.deleteY + c.btnH, DANGER);
        if (overDelete) {
            canvas.outline(c.deleteX, c.deleteY, c.btnW, c.btnH, 0xFFFFFFFF);
        }
        Component deleteText = Component.translatable("gui.oa.delete");
        canvas.text(deleteText, c.deleteX + (c.btnW - canvas.textWidth(deleteText)) / 2, c.deleteY + 4, 0xFFFFFFFF);
    }

    private static void drawCloseButton(Canvas canvas, int x, int y, boolean hovered) {
        canvas.fill(x, y, x + 14, y + 14, hovered ? DANGER : canvas.color(Color.BUTTON));
        canvas.text(Component.literal("x"), x + 4, y + 3, hovered ? 0xFFFFFFFF : canvas.color(Color.TEXT));
    }

    private static void drawStatLines(Canvas canvas, List<StatLine> lines, int x, int y, int w, int h, int scroll) {
        int textColor = canvas.color(Color.TEXT);
        int muted = canvas.color(Color.TEXT_MUTED);
        int accent = canvas.color(Color.ACCENT);
        var font = canvas.font();
        canvas.enableScissor(x, y, x + w, y + h);
        int curY = y - scroll;
        for (StatLine line : lines) {
            if (curY + 10 >= y && curY <= y + h) {
                if (line.heading()) {
                    canvas.text(Component.literal(font.plainSubstrByWidth(line.label(), w)), x, curY, accent);
                } else if (line.value().isEmpty()) {
                    canvas.text(Component.literal(font.plainSubstrByWidth(line.label(), w)), x, curY, muted);
                } else {
                    int vw = font.width(line.value());
                    canvas.text(Component.literal(font.plainSubstrByWidth(line.label(), Math.max(20, w - vw - 4))), x, curY, muted);
                    canvas.text(Component.literal(line.value()), x + w - vw, curY, textColor);
                }
            }
            curY += 10;
        }
        canvas.disableScissor();
    }

    /** Renders any non-gun ItemStack as a rotatable 3D item/block in GUI space. */
    private static void renderGeneric3dItem(Canvas canvas, ItemStack stack, float scale, Quaternionf rotation, int x, int y, int width, int height) {
        ItemDisplayEntityRenderState state = new ItemDisplayEntityRenderState();
        state.entityType = EntityTypes.ITEM_DISPLAY;
        Minecraft minecraft = Minecraft.getInstance();
        minecraft.getItemModelResolver().updateForTopItem(state.item, stack, ItemDisplayContext.NONE, minecraft.level, null, 0);
        state.renderState = new Display.RenderState(
                Display.GenericInterpolator.constant(new Transformation(null, null, null, null)),
                Display.BillboardConstraints.FIXED, -1,
                Display.FloatInterpolator.constant(0),
                Display.FloatInterpolator.constant(0), -1);
        canvas.raw().entity(state, scale, new Vector3f(), rotation, null, x, y, x + width, y + height);
    }

    private static List<StatLine> buildInfoLines(ItemStack stack, Player player) {
        List<StatLine> out = new ArrayList<>();
        Identifier id = BuiltInRegistries.ITEM.getKey(stack.getItem());
        out.add(new StatLine(Component.translatable("gui.oa.menu.mod").getString(), id.getNamespace(), false));
        if (stack.getCount() > 1) {
            out.add(new StatLine(Component.translatable("gui.oa.menu.count").getString(), String.valueOf(stack.getCount()), false));
        }

        double weight = itemWeight(stack);
        if (weight > 0) {
            out.add(new StatLine(Component.translatable("stat.oa.weight").getString(), String.format(Locale.ROOT, "%.2f kg", weight), false));
        }

        if (GunItem.isGun(stack)) {
            PartTree tree = GunItem.tree(stack);
            GunState state = GunItem.state(stack);
            GunStats stats = GunItem.stats(stack);
            out.add(new StatLine(Component.translatable("stat.oa.condition").getString(), Math.round(state.condition() * 100) + "%", false));
            GunPart mag = GunItem.magazine(tree);
            if (mag != null) {
                out.add(new StatLine(Component.translatable("gui.oa.menu.rounds").getString(), state.rounds().size() + "/" + mag.capacity(), false));
            }
            if (!state.chamber().isEmpty()) {
                out.add(new StatLine(Component.translatable("gui.oa.menu.chamber").getString(), Rounds.name(state.chamber()).getString(), false));
            }
            out.add(new StatLine(Component.translatable("gui.oa.stats").getString(), "", true));
            out.add(new StatLine(Component.translatable("stat.oa.ergonomics").getString(), String.format(Locale.ROOT, "%.0f", stats.ergonomics()), false));
            out.add(new StatLine(Component.translatable("stat.oa.vertical_recoil").getString(), String.format(Locale.ROOT, "%.0f", stats.verticalRecoil()), false));
            out.add(new StatLine(Component.translatable("stat.oa.horizontal_recoil").getString(), String.format(Locale.ROOT, "%.0f", stats.horizontalRecoil()), false));
            out.add(new StatLine(Component.translatable("stat.oa.velocity").getString(), String.format(Locale.ROOT, "%.0f m/s", stats.velocity()), false));
            out.add(new StatLine(Component.translatable("stat.oa.accuracy").getString(), String.format(Locale.ROOT, "%.2f MOA", stats.accuracy()), false));
            out.add(new StatLine(Component.translatable("stat.oa.noise").getString(), String.format(Locale.ROOT, "%.0f", stats.noise()), false));
        } else if (ArmorItem.isWorn(stack)) {
            PartTree tree = GunItem.tree(stack);
            float wear = ArmorItem.wear(stack, List.of());
            out.add(new StatLine(Component.translatable("stat.oa.condition").getString(), Math.round((1 - wear) * 100) + "%", false));
            out.add(new StatLine(Component.translatable("stat.oa.armor").getString(), String.format(Locale.ROOT, "%.1f", ArmorItem.points(tree)), false));
            out.add(new StatLine(Component.translatable("stat.oa.armor_level").getString(), "", true));
            for (Armor.Zone zone : Armor.Zone.values()) {
                Armor.Cover cover = ArmorItem.cover(stack, zone);
                if (cover != null && cover.level() > 0) {
                    out.add(new StatLine(Component.translatable("stat.oa.zone_" + zone.name().toLowerCase(Locale.ROOT)).getString(), String.valueOf(cover.level()), false));
                }
            }
        } else {
            if (stack.isDamageableItem()) {
                int max = stack.getMaxDamage();
                int left = Math.max(0, max - stack.getDamageValue());
                out.add(new StatLine(Component.translatable("stat.oa.condition").getString(), left + "/" + max, false));
            }
            int cap = Rounds.capacity(stack);
            if (cap > 0) {
                List<String> rounds = Rounds.in(stack);
                out.add(new StatLine(Component.translatable("gui.oa.menu.rounds").getString(), rounds.size() + "/" + cap, false));
                for (Rounds.Run run : Rounds.runs(rounds).reversed()) {
                    out.add(new StatLine(run.count() + "x " + Rounds.name(run.round()).getString(), "", false));
                }
            }
            ItemContainerContents contents = stack.get(DataComponents.CONTAINER);
            if (contents != null) {
                net.minecraft.core.NonNullList<ItemStack> items = net.minecraft.core.NonNullList.withSize(contents.size(), ItemStack.EMPTY);
                contents.copyInto(items);
                long used = items.stream().filter(s -> !s.isEmpty()).count();
                out.add(new StatLine(Component.translatable("gui.oa.menu.contents").getString(), String.valueOf(used), false));
            }
        }

        List<Component> tooltip = stack.getTooltipLines(Item.TooltipContext.of(player.level()), player, TooltipFlag.NORMAL);
        if (tooltip.size() > 1) {
            out.add(new StatLine(Component.translatable("gui.oa.menu.details").getString(), "", true));
            for (int i = 1; i < tooltip.size(); i++) {
                String text = tooltip.get(i).getString();
                if (!text.isBlank()) {
                    out.add(new StatLine(text, "", false));
                }
            }
        }
        return out;
    }

    private static double itemWeight(ItemStack stack) {
        if (GunItem.isGun(stack)) {
            return GunItem.stats(stack).weight();
        }
        if (ArmorItem.isWorn(stack)) {
            return ArmorItem.weight(GunItem.tree(stack));
        }
        GunPart part = GunParts.all().get(Rounds.id(stack));
        if (part != null && part.stat("weight") > 0) {
            return part.stat("weight") * stack.getCount();
        }
        return Load.of(stack);
    }
}
