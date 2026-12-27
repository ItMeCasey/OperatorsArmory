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
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** What can be made at the bench, as clients know it: the bench screen and every recipe viewer read this list. The server works it out. */
public final class Pages {
    /** One recipe: the items each ingredient can be, with their counts, and the result. */
    public record Page(Identifier id, List<List<ItemStack>> inputs, ItemStack output) {
        static final StreamCodec<RegistryFriendlyByteBuf, Page> CODEC = StreamCodec.composite(Identifier.STREAM_CODEC.cast(), Page::id,
                ItemStack.STREAM_CODEC.apply(ByteBufCodecs.list()).apply(ByteBufCodecs.list()), Page::inputs, ItemStack.STREAM_CODEC, Page::output, Page::new);
    }

    // core-bypass: the payload type BarelyCorePayloads takes
    public record Sent(List<Page> pages, List<Page> loot, boolean wear) implements CustomPacketPayload {
        public static final Type<Sent> TYPE = new Type<>(Ids.id("pages"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Sent> CODEC = StreamCodec.composite(Page.CODEC.apply(ByteBufCodecs.list()), Sent::pages,
                Page.CODEC.apply(ByteBufCodecs.list()), Sent::loot, ByteBufCodecs.BOOL.cast(), Sent::wear, Sent::new);

        @Override
        public Type<Sent> type() {
            return TYPE;
        }
    }

    /** Rolls of the chest table: enough to meet the rarest gun many times over. */
    private static final int ROLLS = 12000;
    private static volatile Sent now = new Sent(List.of(), List.of(), false);
    private static @Nullable Object rolledFrom;
    private static List<Page> rolled = List.of();
    private static @Nullable List<Boolean> switches;

    private Pages() {
    }

    public static List<Page> all() {
        return now.pages();
    }

    /** What chests can hold, one page for each item. */
    public static List<Page> loot() {
        return now.loot();
    }

    public static boolean wear() {
        return now.wear();
    }

    public static void set(Sent sent) {
        now = sent;
    }

    /** Sends everything again, as after a reload, when a setting that decides what there is to show was changed. */
    public static void watch(MinecraftServer server) {
        List<Boolean> set = List.of(OaConfig.crafting.get(), OaConfig.loot.get(), OaConfig.wear.get());
        if (switches != null && !switches.equals(set)) {
            switches = set;
            server.getPlayerList().reloadResources();
        }
        switches = set;
    }

    /** What the chest table gives, found by rolling it, so that it is right for datapacks that change it too. */
    public static List<Page> loot(MinecraftServer server) {
        if (!OaConfig.loot.get()) {
            return List.of();
        }
        if (rolledFrom != server.reloadableRegistries()) {
            ServerLevel level = server.overworld();
            LootParams params = new LootParams.Builder(level).withParameter(LootContextParams.ORIGIN, Vec3.ZERO).create(LootContextParamSets.CHEST);
            LootTable table = server.reloadableRegistries().getLootTable(ResourceKey.create(Registries.LOOT_TABLE, Ids.id("chests/armory")));
            List<ItemStack> found = new ArrayList<>();
            // one source for all rolls: seeds in a row start with nearly the same number
            RandomSource random = RandomSource.create(0);
            for (int i = 0; i < ROLLS; i++) {
                for (ItemStack stack : table.getRandomItems(params, random)) {
                    if (!stack.isEmpty() && found.stream().noneMatch(other -> ItemStack.isSameItemSameComponents(other, stack))) {
                        found.add(stack.copyWithCount(1));
                    }
                }
            }
            List<String> order = new ArrayList<>(ModContent.items().keySet());
            found.sort(Comparator.comparingInt(stack -> order.indexOf(BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath())));
            List<Page> out = new ArrayList<>();
            for (ItemStack stack : found) {
                out.add(new Page(Ids.id("loot/" + out.size()), List.of(List.of(new ItemStack(Items.CHEST))), stack));
            }
            rolled = List.copyOf(out);
            rolledFrom = server.reloadableRegistries();
        }
        return rolled;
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
                ItemStack output = recipe.result().create();
                if (output.isEmpty()) {
                    continue;
                }
                List<List<ItemStack>> inputs = recipe.ingredients().stream().map(Pages::items).toList();
                if (inputs.stream().noneMatch(List::isEmpty)) {
                    out.add(new Page(holder.id().identifier(), inputs, output));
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
        return cost.item().items().map(item -> new ItemStack(item, cost.count())).filter(stack -> !stack.isEmpty()).toList();
    }

    public static void send(ServerPlayer player) {
        BarelyCorePayloads.sendToPlayer(player, new Sent(collect(player.level().getServer()), loot(player.level().getServer()), OaConfig.wear.get()));
    }
}
