package com.itmecasey.oa.compat.rei;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.client.GuideScreen;
import com.itmecasey.oa.compat.Kind;
import com.itmecasey.oa.recipe.Pages;
import com.mojang.serialization.MapCodec;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import me.shedaniel.math.Point;
import me.shedaniel.math.Rectangle;
import me.shedaniel.rei.api.client.gui.Renderer;
import me.shedaniel.rei.api.client.gui.widgets.Widget;
import me.shedaniel.rei.api.client.gui.widgets.Widgets;
import me.shedaniel.rei.api.client.plugins.REIClientPlugin;
import me.shedaniel.rei.api.client.registry.category.CategoryRegistry;
import me.shedaniel.rei.api.client.registry.display.DisplayCategory;
import me.shedaniel.rei.api.client.registry.display.DisplayRegistry;
import me.shedaniel.rei.api.client.view.ViewSearchBuilder;
import me.shedaniel.rei.api.common.category.CategoryIdentifier;
import me.shedaniel.rei.api.common.display.DisplaySerializer;
import me.shedaniel.rei.api.common.display.basic.BasicDisplay;
import me.shedaniel.rei.api.common.entry.EntryIngredient;
import me.shedaniel.rei.api.common.entry.comparison.ItemComparatorRegistry;
import me.shedaniel.rei.api.common.util.EntryIngredients;
import me.shedaniel.rei.api.common.util.EntryStacks;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.Item;

/** REI: what the bench makes. Each loader has a small class with REI's annotation. */
public class ArmoryReiPlugin implements REIClientPlugin {
    private static CategoryIdentifier<PageDisplay> id(Kind kind) {
        return CategoryIdentifier.of(kind.id);
    }

    @Override
    public void registerCategories(CategoryRegistry registry) {
        for (Kind kind : Kind.values()) {
            registry.add(new Category(kind));
            registry.configure(id(kind), config -> config.addWorkstations(EntryStacks.of(kind.station())));
        }
    }

    @Override
    public void registerDisplays(DisplayRegistry registry) {
        ItemComparatorRegistry.getInstance().register((context, stack) -> Objects.hashCode(stack.get(ModContent.PARTS)), Kind.guns().toArray(Item[]::new));
        for (Kind kind : Kind.values()) {
            kind.pages().forEach(page -> registry.add(new PageDisplay(kind, page)));
        }
        GuideScreen.viewer = (stack, uses) -> {
            ViewSearchBuilder search = ViewSearchBuilder.builder();
            (uses ? search.addUsagesFor(EntryStacks.of(stack)) : search.addRecipesFor(EntryStacks.of(stack))).open();
        };
    }

    /** One recipe as REI sees it. */
    static final class PageDisplay extends BasicDisplay {
        /** These displays never travel, so the serializer only exists because REI asks every display for one. */
        private static final DisplaySerializer<PageDisplay> SERIALIZER = DisplaySerializer.of(
                MapCodec.unit(() -> {
                    throw new UnsupportedOperationException("client-side only");
                }),
                StreamCodec.of((buf, display) -> {
                    throw new UnsupportedOperationException("client-side only");
                }, buf -> {
                    throw new UnsupportedOperationException("client-side only");
                }),
                false);

        private final Kind kind;

        PageDisplay(Kind kind, Pages.Page page) {
            super(page.inputs().stream().map(EntryIngredients::ofItemStacks).toList(), List.of(EntryIngredients.of(page.output())), Optional.of(page.id()));
            this.kind = kind;
        }

        @Override
        public CategoryIdentifier<?> getCategoryIdentifier() {
            return id(kind);
        }

        @Override
        public DisplaySerializer<? extends PageDisplay> getSerializer() {
            return SERIALIZER;
        }
    }

    private record Category(Kind kind) implements DisplayCategory<PageDisplay> {
        @Override
        public CategoryIdentifier<? extends PageDisplay> getCategoryIdentifier() {
            return id(kind);
        }

        @Override
        public Component getTitle() {
            return kind.title();
        }

        @Override
        public Renderer getIcon() {
            return EntryStacks.of(kind.station());
        }

        @Override
        public int getDisplayHeight() {
            return kind.height() + 8;
        }

        @Override
        public int getDisplayWidth(PageDisplay display) {
            return kind.width() + 8;
        }

        @Override
        public List<Widget> setupDisplay(PageDisplay display, Rectangle bounds) {
            List<Widget> widgets = new ArrayList<>();
            widgets.add(Widgets.createRecipeBase(bounds));
            int x = bounds.x + 5;
            int y = bounds.y + 5;
            List<EntryIngredient> inputs = display.getInputEntries();
            for (int i = 0; i < inputs.size(); i++) {
                widgets.add(Widgets.createSlot(new Point(x + kind.inputX(i), y + kind.inputY(i))).entries(inputs.get(i)).markInput());
            }
            widgets.add(Widgets.createArrow(new Point(x + kind.arrowX(), y + kind.outputY())));
            widgets.add(Widgets.createSlot(new Point(x + kind.outputX(), y + kind.outputY())).entries(display.getOutputEntries().getFirst()).markOutput());
            return widgets;
        }
    }
}
