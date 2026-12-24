package com.itmecasey.oa.compat.jei;

import com.itmecasey.barelycore.api.compat.BarelyCoreMods;
import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.client.GuideScreen;
import com.itmecasey.oa.compat.Kind;
import com.itmecasey.oa.recipe.Pages;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.constants.VanillaTypes;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.gui.widgets.IRecipeExtrasBuilder;
import mezz.jei.api.helpers.IGuiHelper;
import mezz.jei.api.ingredients.subtypes.ISubtypeInterpreter;
import mezz.jei.api.recipe.IFocusGroup;
import mezz.jei.api.recipe.RecipeIngredientRole;
import mezz.jei.api.recipe.category.IRecipeCategory;
import mezz.jei.api.recipe.types.IRecipeType;
import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeCategoryRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import mezz.jei.api.registration.ISubtypeRegistration;
import mezz.jei.api.runtime.IJeiRuntime;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** JEI finds this class by its annotation. BEI runs JEI plugins too and has its own plugin here, so with BEI only the subtypes are registered. */
@JeiPlugin
public class ArmoryJeiPlugin implements IModPlugin {
    private static final Map<Kind, IRecipeType<Pages.Page>> TYPES = new EnumMap<>(Kind.class);

    static {
        for (Kind kind : Kind.values()) {
            TYPES.put(kind, IRecipeType.create(kind.id, Pages.Page.class));
        }
    }

    private static boolean bei() {
        return BarelyCoreMods.isLoaded("bei");
    }

    @Override
    public Identifier getPluginUid() {
        return Ids.id("jei");
    }

    @Override
    public void registerItemSubtypes(ISubtypeRegistration registration) {
        ISubtypeInterpreter<ItemStack> mounted = (stack, context) -> stack.get(ModContent.PARTS);
        for (Item gun : Kind.guns()) {
            registration.registerSubtypeInterpreter(gun, mounted);
        }
    }

    @Override
    public void registerCategories(IRecipeCategoryRegistration registration) {
        if (!bei()) {
            for (Kind kind : Kind.values()) {
                registration.addRecipeCategories(new Category(registration.getJeiHelpers().getGuiHelper(), kind));
            }
        }
    }

    @Override
    public void registerRecipes(IRecipeRegistration registration) {
        if (!bei()) {
            TYPES.forEach((kind, type) -> registration.addRecipes(type, kind.pages()));
        }
    }

    @Override
    public void registerRecipeCatalysts(IRecipeCatalystRegistration registration) {
        if (!bei()) {
            TYPES.forEach((kind, type) -> registration.addCraftingStation(type, kind.station().getItem()));
        }
    }

    @Override
    public void onRuntimeAvailable(IJeiRuntime runtime) {
        if (!bei()) {
            GuideScreen.viewer = (stack, uses) -> runtime.getRecipesGui().show(List.of(runtime.getJeiHelpers().getFocusFactory()
                    .createFocus(uses ? RecipeIngredientRole.INPUT : RecipeIngredientRole.OUTPUT, VanillaTypes.ITEM_STACK, stack)));
        }
    }

    private static final class Category implements IRecipeCategory<Pages.Page> {
        private final Kind kind;
        private final IDrawable icon;

        Category(IGuiHelper gui, Kind kind) {
            this.kind = kind;
            this.icon = gui.createDrawableItemStack(kind.station());
        }

        @Override
        public IRecipeType<Pages.Page> getRecipeType() {
            return TYPES.get(kind);
        }

        @Override
        public Component getTitle() {
            return kind.title();
        }

        @Override
        public int getWidth() {
            return kind.width();
        }

        @Override
        public int getHeight() {
            return kind.height();
        }

        @Override
        public IDrawable getIcon() {
            return icon;
        }

        @Override
        public void setRecipe(IRecipeLayoutBuilder builder, Pages.Page page, IFocusGroup focuses) {
            for (int i = 0; i < page.inputs().size(); i++) {
                builder.addInputSlot(kind.inputX(i) + 1, kind.inputY(i) + 1).setStandardSlotBackground().addItemStacks(page.inputs().get(i));
            }
            builder.addOutputSlot(kind.outputX() + 1, kind.outputY() + 1).setStandardSlotBackground().add(page.output());
        }

        @Override
        public void createRecipeExtras(IRecipeExtrasBuilder builder, Pages.Page page, IFocusGroup focuses) {
            builder.addRecipeArrowWidget().setPosition(kind.arrowX(), kind.outputY());
        }

        @Override
        public Identifier getIdentifier(Pages.Page page) {
            return page.id();
        }
    }
}
