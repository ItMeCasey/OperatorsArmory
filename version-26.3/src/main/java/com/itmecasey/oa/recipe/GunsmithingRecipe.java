package com.itmecasey.oa.recipe;

import com.itmecasey.oa.ModContent;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.List;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemStackTemplate;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.PlacementInfo;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeBookCategories;
import net.minecraft.world.item.crafting.RecipeBookCategory;
import net.minecraft.world.item.crafting.RecipeInput;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.Level;

/** Something made at the Gunsmith Workbench from what is in the inventory. */
public record GunsmithingRecipe(List<Cost> ingredients, ItemStackTemplate result) implements Recipe<RecipeInput> {
    public record Cost(Ingredient item, int count) {
        static final Codec<Cost> CODEC = RecordCodecBuilder.create(i -> i.group(
                Ingredient.CODEC.fieldOf("item").forGetter(Cost::item), Codec.intRange(1, 999).optionalFieldOf("count", 1).forGetter(Cost::count)).apply(i, Cost::new));
        static final StreamCodec<RegistryFriendlyByteBuf, Cost> STREAM = StreamCodec.composite(
                Ingredient.CONTENTS_STREAM_CODEC, Cost::item, ByteBufCodecs.VAR_INT, Cost::count, Cost::new);
    }

    public static final MapCodec<GunsmithingRecipe> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Cost.CODEC.listOf(1, 9).fieldOf("ingredients").forGetter(GunsmithingRecipe::ingredients),
            ItemStackTemplate.CODEC.fieldOf("result").forGetter(GunsmithingRecipe::result)).apply(i, GunsmithingRecipe::new));
    public static final StreamCodec<RegistryFriendlyByteBuf, GunsmithingRecipe> STREAM = StreamCodec.composite(
            Cost.STREAM.apply(ByteBufCodecs.list()), GunsmithingRecipe::ingredients, ItemStackTemplate.STREAM_CODEC, GunsmithingRecipe::result, GunsmithingRecipe::new);

    /** Takes the ingredients out of the inventory, or with {@code take} false only says whether they are there. */
    public boolean pay(Inventory inventory, boolean take) {
        int[] used = new int[Inventory.INVENTORY_SIZE];
        for (Cost cost : ingredients) {
            int left = cost.count();
            for (int i = 0; i < used.length && left > 0; i++) {
                ItemStack stack = inventory.getItem(i);
                if (!stack.isEmpty() && cost.item().test(stack)) {
                    int n = Math.min(left, stack.getCount() - used[i]);
                    used[i] += n;
                    left -= n;
                }
            }
            if (left > 0) {
                return false;
            }
        }
        if (take) {
            for (int i = 0; i < used.length; i++) {
                inventory.getItem(i).shrink(used[i]);
            }
            inventory.setChanged();
        }
        return true;
    }

    /** It is made from the inventory, never from a grid. */
    @Override
    public boolean matches(RecipeInput input, Level level) {
        return false;
    }

    @Override
    public ItemStack assemble(RecipeInput input) {
        return result.create();
    }

    /** Keeps the recipe book from complaining about a recipe it cannot show. */
    @Override
    public boolean isSpecial() {
        return true;
    }

    @Override
    public boolean showNotification() {
        return false;
    }

    @Override
    public String group() {
        return "";
    }

    @Override
    public RecipeSerializer<GunsmithingRecipe> getSerializer() {
        return ModContent.GUNSMITHING_SERIALIZER;
    }

    @Override
    public RecipeType<GunsmithingRecipe> getType() {
        return ModContent.GUNSMITHING;
    }

    @Override
    public PlacementInfo placementInfo() {
        return PlacementInfo.NOT_PLACEABLE;
    }

    @Override
    public RecipeBookCategory recipeBookCategory() {
        return RecipeBookCategories.CRAFTING_MISC;
    }
}
