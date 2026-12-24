package com.itmecasey.oa.recipe;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeHolder;
import org.jspecify.annotations.Nullable;

/** What can be made at the bench, as clients know it: the bench screen and every recipe viewer read this list. The server works it out. */
public final class Pages {
    /** One recipe: the items each ingredient can be, with their counts, and the result. */
    public record Page(Identifier id, List<List<ItemStack>> inputs, ItemStack output) {
        static final StreamCodec<RegistryFriendlyByteBuf, Page> CODEC = StreamCodec.composite(Identifier.STREAM_CODEC.cast(), Page::id,
                ItemStack.STREAM_CODEC.apply(ByteBufCodecs.list()).apply(ByteBufCodecs.list()), Page::inputs, ItemStack.STREAM_CODEC, Page::output, Page::new);
    }

    // core-bypass: the payload type BarelyCorePayloads takes
    public record Sent(List<Page> pages) implements CustomPacketPayload {
        public static final Type<Sent> TYPE = new Type<>(Ids.id("pages"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Sent> CODEC = StreamCodec.composite(Page.CODEC.apply(ByteBufCodecs.list()), Sent::pages, Sent::new);

        @Override
        public Type<Sent> type() {
            return TYPE;
        }
    }

    private static List<Page> pages = List.of();

    private Pages() {
    }

    public static List<Page> all() {
        return pages;
    }

    public static void set(List<Page> sent) {
        pages = List.copyOf(sent);
    }

    /** The recipe with this id, or null when it is not one of the bench's. */
    public static @Nullable GunsmithingRecipe recipe(MinecraftServer server, Identifier id) {
        return server.getRecipeManager().byKey(ResourceKey.create(Registries.RECIPE, id)).map(RecipeHolder::value)
                .filter(GunsmithingRecipe.class::isInstance).map(GunsmithingRecipe.class::cast).orElse(null);
    }

    public static List<Page> collect(MinecraftServer server) {
        List<Page> out = new ArrayList<>();
        if (!OaConfig.crafting.get()) {
            return out;
        }
        List<String> order = new ArrayList<>(ModContent.items().keySet());
        for (RecipeHolder<?> holder : server.getRecipeManager().getRecipes()) {
            if (holder.value() instanceof GunsmithingRecipe recipe) {
                List<List<ItemStack>> inputs = recipe.ingredients().stream().map(cost -> items(cost)).toList();
                if (inputs.stream().noneMatch(List::isEmpty)) {
                    out.add(new Page(holder.id().identifier(), inputs, recipe.result().create()));
                }
            }
        }
        out.sort(Comparator.<Page>comparingInt(page -> {
            Identifier id = BuiltInRegistries.ITEM.getKey(page.output().getItem());
            int at = id.getNamespace().equals("oa") ? order.indexOf(id.getPath()) : -1;
            return at < 0 ? Integer.MAX_VALUE : at;
        }).thenComparing(page -> page.id().toString()));
        return out;
    }

    @SuppressWarnings("deprecation")
    private static List<ItemStack> items(GunsmithingRecipe.Cost cost) {
        return cost.item().items().map(item -> new ItemStack(item, cost.count())).toList();
    }

    public static void send(ServerPlayer player) {
        BarelyCorePayloads.sendToPlayer(player, new Sent(collect(player.level().getServer())));
    }
}
