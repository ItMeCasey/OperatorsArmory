package com.itmecasey.oa.compat.bei;

import com.itmecasey.bei.api.BeiPlugin;
import com.itmecasey.bei.api.CardPainter;
import com.itmecasey.bei.api.CustomRecipe;
import com.itmecasey.bei.api.IBeiPlugin;
import com.itmecasey.bei.api.ICategoryRegistration;
import com.itmecasey.bei.api.IRecipeRegistration;
import com.itmecasey.bei.api.RecipeCategory;
import com.itmecasey.oa.client.GuideScreen;
import com.itmecasey.oa.compat.Kind;
import com.itmecasey.oa.recipe.Pages;
import java.lang.reflect.Method;
import java.util.EnumMap;
import java.util.Map;
import java.util.logging.Logger;
import net.minecraft.client.Minecraft;
import net.minecraft.world.item.ItemStack;

/** Barely Enough Items finds this class by its annotation, so only BEI loads it. */
@BeiPlugin
public class ArmoryBeiPlugin implements IBeiPlugin {
    private final Map<Kind, RecipeCategory> categories = new EnumMap<>(Kind.class);

    @Override
    public void registerCategories(ICategoryRegistration registration) {
        for (Kind kind : Kind.values()) {
            RecipeCategory.Builder builder = RecipeCategory.builder(kind.id).title(kind.title()).station(kind.station()).size(kind.width(), kind.height());
            for (int i = 0; i < kind.inputs(); i++) {
                builder.input(kind.inputX(i), kind.inputY(i));
            }
            CardPainter arrow = (g, recipe, mouseX, mouseY) -> g.text(Minecraft.getInstance().font, "->", kind.arrowX() + 6, kind.outputY() + 5, 0xFF808080, false);
            RecipeCategory category = builder.output(kind.outputX(), kind.outputY()).painter(arrow).build();
            categories.put(kind, category);
            registration.register(category);
        }
        openFromTheGuide();
    }

    @Override
    public void registerRecipes(IRecipeRegistration registration) {
        categories.forEach((kind, category) -> {
            for (Pages.Page page : kind.pages()) {
                CustomRecipe.Builder builder = CustomRecipe.builder().id(page.id().toString());
                for (int i = 0; i < kind.inputs(); i++) {
                    if (i < page.inputs().size()) {
                        builder.input(page.inputs().get(i));
                    } else {
                        builder.emptyInput();
                    }
                }
                registration.add(category, builder.output(page.output()).data(page).build());
            }
        });
    }

    /** BEI's published API cannot open an item's recipes, so this asks BEI itself, by name. */
    private static void openFromTheGuide() {
        try {
            Method show = Class.forName("com.itmecasey.bei.client.ViewerFacade").getMethod("showRecipes", ItemStack.class, boolean.class);
            GuideScreen.viewer = (stack, uses) -> {
                try {
                    show.invoke(null, stack, uses);
                } catch (ReflectiveOperationException e) {
                    Logger.getLogger("oa").warning("Operator's Armory: BEI could not show recipes: " + e);
                }
            };
        } catch (ReflectiveOperationException | LinkageError e) {
            Logger.getLogger("oa").warning("Operator's Armory: this version of BEI cannot be opened from the guide: " + e);
        }
    }
}
