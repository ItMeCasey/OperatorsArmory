package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.MouseKey;
import com.itmecasey.barelycore.api.client.CoreWidget;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.gun.Patterns;
import java.util.List;
import java.util.function.IntConsumer;
import net.minecraft.network.chat.Component;
import org.jspecify.annotations.Nullable;

/** The colors and camouflage that what is on the bench can have, in a row. The first is the one it was made in. */
final class Swatches extends CoreWidget {
    static final int SIZE = 10;
    private static final int STEP = SIZE + 2;

    private final GunsmithMenu menu;
    private final IntConsumer chosen;

    /** {@code chosen}: gets a number in {@link Patterns#NAMES}, or -1. */
    Swatches(int x, int y, GunsmithMenu menu, IntConsumer chosen) {
        super(x, y, STEP * (Patterns.NAMES.size() + 1) - 2, SIZE, Component.empty());
        this.menu = menu;
        this.chosen = chosen;
    }

    private int at(double x, double y) {
        int i = (int) Math.floor((x - getX()) / STEP);
        return x < getX() || y < getY() || y >= getY() + SIZE || i > Patterns.NAMES.size() || (x - getX()) % STEP >= SIZE ? -2 : i - 1;
    }

    /** The name of the one under the pointer. */
    @Nullable Component name(double x, double y) {
        int i = at(x, y);
        return !visible || i < -1 ? null : Component.translatable("pattern.oa." + (i < 0 ? "none" : Patterns.NAMES.get(i)));
    }

    @Override
    protected void draw(Canvas canvas, int mouseX, int mouseY, float partialTick) {
        String now = menu.gun().get(ModContent.PATTERN);
        for (int i = -1; i < Patterns.NAMES.size(); i++) {
            int x = getX() + (i + 1) * STEP;
            int y = getY();
            boolean on = i < 0 ? now == null : Patterns.NAMES.get(i).equals(now);
            canvas.fill(x, y, x + SIZE, y + SIZE, canvas.color(on ? Color.ACCENT : Color.BORDER));
            if (i < 0) {
                canvas.fill(x + 1, y + 1, x + SIZE - 1, y + SIZE - 1, canvas.color(Color.PANEL));
                canvas.fill(x + 3, y + 4, x + SIZE - 3, y + SIZE - 4, canvas.color(Color.TEXT_MUTED));
                continue;
            }
            List<Integer> colors = Patterns.ALL.get(Patterns.NAMES.get(i));
            canvas.fill(x + 1, y + 1, x + SIZE - 1, y + SIZE - 1, 0xFF000000 | colors.get(0));
            canvas.fill(x + 1, y + 3, x + 5, y + 6, 0xFF000000 | colors.get(1));
            canvas.fill(x + 5, y + 6, x + SIZE - 1, y + SIZE - 1, 0xFF000000 | colors.get(2));
        }
    }

    @Override
    protected boolean click(double x, double y, MouseKey key) {
        int i = at(x, y);
        if (i < -1) {
            return false;
        }
        chosen.accept(i);
        return true;
    }
}
