package com.itmecasey.oa.compat;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.recipe.Pages;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** The two things done at the bench, laid out the same way in every recipe viewer. */
public enum Kind {
    /** Making parts, rounds and tools. */
    GUNSMITHING("gunsmithing", 3, 2),
    /** Putting a gun together from its parts. */
    ASSEMBLY("assembly", 6, 3);

    public static final int SLOT = 18;
    private static final int ARROW = 24;

    public final Identifier id;
    public final int columns;
    public final int rows;

    Kind(String name, int columns, int rows) {
        this.id = Ids.id(name);
        this.columns = columns;
        this.rows = rows;
    }

    public Component title() {
        return Component.translatable("recipe.oa." + id.getPath());
    }

    public int width() {
        return outputX() + SLOT + 4;
    }

    public int height() {
        return rows * SLOT + 4;
    }

    public int inputs() {
        return columns * rows;
    }

    public int inputX(int slot) {
        return 2 + slot % columns * SLOT;
    }

    public int inputY(int slot) {
        return 2 + slot / columns * SLOT;
    }

    public int arrowX() {
        return columns * SLOT + 8;
    }

    public int outputX() {
        return arrowX() + ARROW + 6;
    }

    public int outputY() {
        return 2 + (rows - 1) * SLOT / 2;
    }

    public List<Pages.Page> pages() {
        if (this == GUNSMITHING) {
            return Pages.all();
        }
        List<Pages.Page> out = new ArrayList<>();
        GunParts.builds().forEach((name, build) -> {
            List<List<ItemStack>> parts = new ArrayList<>();
            collect(build, parts);
            if (parts.size() <= inputs()) {
                out.add(new Pages.Page(Ids.id("assembly/" + name), parts, GunItem.loaded(build)));
            }
        });
        return out;
    }

    private static void collect(PartTree tree, List<List<ItemStack>> out) {
        out.add(List.of(Rounds.stack(tree.part(), 1)));
        tree.parts().values().forEach(part -> collect(part, out));
    }

    public static ItemStack bench() {
        return new ItemStack(ModContent.BENCH);
    }

    /** The items a gun is an item of: what is mounted tells one from another. */
    public static List<Item> guns() {
        return GunParts.builtIn().values().stream().filter(part -> part.isRoot()).map(part -> Rounds.stack(part.id(), 1).getItem()).toList();
    }
}
