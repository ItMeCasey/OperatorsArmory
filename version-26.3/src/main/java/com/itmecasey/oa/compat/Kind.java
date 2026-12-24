package com.itmecasey.oa.compat;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.recipe.Pages;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** What there is to look up, laid out the same way in every recipe viewer. */
public enum Kind {
    /** Making parts, rounds and tools. */
    GUNSMITHING("gunsmithing", 3, 2),
    /** Putting a gun together from its parts. */
    ASSEMBLY("assembly", 6, 3),
    /** A cleaning kit on a worn gun. */
    REPAIR("repair", 2, 1),
    /** What chests hold. */
    LOOT("loot", 1, 1);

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
        return switch (this) {
            case GUNSMITHING -> Pages.all();
            case ASSEMBLY -> assembly();
            case REPAIR -> Pages.wear() ? repair() : List.of();
            case LOOT -> Pages.loot();
        };
    }

    private static List<Pages.Page> repair() {
        List<Pages.Page> out = new ArrayList<>();
        GunParts.builds().forEach((name, build) -> {
            ItemStack clean = GunItem.loaded(build);
            ItemStack worn = clean.copy();
            GunItem.setState(worn, GunItem.state(worn).withWear(GunsmithMenu.CLEANS));
            out.add(new Pages.Page(Ids.id("repair/" + name), List.of(List.of(worn), List.of(new ItemStack(ModContent.items().get("cleaning_kit")))), clean));
        });
        GunParts.armor().forEach((name, build) -> {
            ItemStack clean = ArmorItem.stack(build);
            ItemStack worn = clean.copy();
            GunParts.place(build).stream().filter(p -> GunParts.known(p.part()).guard() != null).forEach(p -> ArmorItem.wearDown(worn, p.path(), GunsmithMenu.CLEANS));
            if (ArmorItem.worst(worn) > 0) {
                out.add(new Pages.Page(Ids.id("repair/" + name), List.of(List.of(worn), List.of(new ItemStack(ModContent.items().get("armor_repair_kit")))), clean));
            }
        });
        return out;
    }

    private static List<Pages.Page> assembly() {
        List<Pages.Page> out = new ArrayList<>();
        GunParts.builds().forEach((name, build) -> {
            List<List<ItemStack>> parts = new ArrayList<>();
            collect(build, parts);
            if (parts.size() <= ASSEMBLY.inputs()) {
                out.add(new Pages.Page(Ids.id("assembly/" + name), parts, GunItem.loaded(build)));
            }
        });
        GunParts.armor().forEach((name, build) -> {
            List<List<ItemStack>> parts = new ArrayList<>();
            collect(build, parts);
            if (parts.size() > 1 && parts.size() <= ASSEMBLY.inputs()) {
                out.add(new Pages.Page(Ids.id("assembly/" + name), parts, ArmorItem.stack(build)));
            }
        });
        return out;
    }

    private static void collect(PartTree tree, List<List<ItemStack>> out) {
        out.add(List.of(Rounds.stack(tree.part(), 1)));
        tree.parts().values().forEach(part -> collect(part, out));
    }

    public ItemStack station() {
        return this == LOOT ? new ItemStack(Items.CHEST) : new ItemStack(ModContent.BENCH);
    }

    /** The items a gun or a piece of armor is an item of: what is mounted tells one from another. */
    public static List<Item> guns() {
        return GunParts.builtIn().values().stream().filter(part -> part.isRoot() || part.worn() != null).map(part -> Rounds.stack(part.id(), 1).getItem()).toList();
    }
}
