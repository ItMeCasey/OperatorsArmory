package com.itmecasey.oa.neoforge;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.item.Wardrobe;
import java.util.List;
import java.util.function.Supplier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.gamerules.GameRules;
import net.neoforged.bus.api.IEventBus; // core-bypass: Core has no data on players that others see
import net.neoforged.neoforge.attachment.AttachmentType; // core-bypass: Core has no data on players that others see
import net.neoforged.neoforge.common.NeoForge; // core-bypass: Core has no hook for what a player drops
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent; // core-bypass: Core has no hook for what a player drops
import net.neoforged.neoforge.registries.NeoForgeRegistries; // core-bypass: Core has no data on players that others see
import net.neoforged.neoforge.registries.RegisterEvent; // core-bypass: Core has no data on players that others see

/** Keeps the clothing on the body itself: it is saved with it, sent to everybody who sees it, and dropped like the rest of the inventory. */
final class WardrobeStore implements Wardrobe.Store {
    // core-bypass: Core has no data on players that others see
    private static final AttachmentType<List<ItemStack>> WORN = AttachmentType.builder((Supplier<List<ItemStack>>) List::of)
            .serialize(ItemStack.OPTIONAL_CODEC.listOf(0, 16).fieldOf("worn"), worn -> !worn.isEmpty()).copyOnDeath().sync(ItemStack.OPTIONAL_LIST_STREAM_CODEC).build();

    static void init(IEventBus bus) {
        Wardrobe.install(new WardrobeStore());
        // core-bypass: Core has no data on players that others see
        bus.addListener(RegisterEvent.class, event -> event.register(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, ModContent.id("wardrobe"), () -> WORN));
        // core-bypass: Core has no hook for what a player drops
        NeoForge.EVENT_BUS.addListener(LivingDropsEvent.class, event -> {
            if (event.getEntity() instanceof ServerPlayer player && !player.level().getGameRules().get(GameRules.KEEP_INVENTORY)) {
                Wardrobe.clear(player).forEach(stack -> event.getDrops().add(new ItemEntity(player.level(), player.getX(), player.getY(), player.getZ(), stack)));
            }
        });
    }

    @Override
    public List<ItemStack> get(LivingEntity body) {
        return body.getExistingData(WORN).orElse(List.of());
    }

    @Override
    public void set(LivingEntity body, List<ItemStack> worn) {
        body.setData(WORN, worn);
    }
}
