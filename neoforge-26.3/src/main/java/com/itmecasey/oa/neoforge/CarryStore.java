package com.itmecasey.oa.neoforge;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.item.Carry;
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

/** Keeps what is carried on the body. The contents are saved and never sent to other players; a second list, with nothing in the bags, is. */
final class CarryStore implements Carry.Store {
    // core-bypass: Core has no data on players that others see
    private static final AttachmentType<List<ItemStack>> CARRIED = AttachmentType.builder((Supplier<List<ItemStack>>) List::of)
            .serialize(ItemStack.OPTIONAL_CODEC.listOf(0, 16).fieldOf("worn"), worn -> !worn.isEmpty()).copyOnDeath().build();
    // core-bypass: Core has no data on players that others see
    private static final AttachmentType<List<ItemStack>> SEEN = AttachmentType.builder((Supplier<List<ItemStack>>) List::of)
            .serialize(ItemStack.OPTIONAL_CODEC.listOf(0, 16).fieldOf("worn"), worn -> !worn.isEmpty()).copyOnDeath().sync(ItemStack.OPTIONAL_LIST_STREAM_CODEC).build();

    static void init(IEventBus bus) {
        Carry.install(new CarryStore());
        // core-bypass: Core has no data on players that others see
        bus.addListener(RegisterEvent.class, event -> event.register(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, helper -> {
            helper.register(ModContent.id("carried"), CARRIED);
            helper.register(ModContent.id("carried_seen"), SEEN);
        }));
        // core-bypass: Core has no hook for what a player drops
        NeoForge.EVENT_BUS.addListener(LivingDropsEvent.class, event -> {
            if (event.getEntity() instanceof ServerPlayer player && !player.level().getGameRules().get(GameRules.KEEP_INVENTORY)) {
                for (int place : new int[] {Carry.RIG, Carry.BACK}) { // the secure container stays with its owner
                    ItemStack worn = Carry.get(player, place);
                    if (!worn.isEmpty()) {
                        Carry.set(player, place, ItemStack.EMPTY);
                        event.getDrops().add(new ItemEntity(player.level(), player.getX(), player.getY(), player.getZ(), worn));
                    }
                }
            }
        });
    }

    @Override
    public List<ItemStack> get(LivingEntity body) {
        return body.getExistingData(CARRIED).orElse(List.of());
    }

    @Override
    public List<ItemStack> seen(LivingEntity body) {
        return body.getExistingData(SEEN).orElse(List.of());
    }

    @Override
    public void set(LivingEntity body, List<ItemStack> worn, List<ItemStack> seen) {
        body.setData(CARRIED, worn);
        if (!sameList(seen, seen(body))) {
            body.setData(SEEN, seen);
        }
    }

    private static boolean sameList(List<ItemStack> a, List<ItemStack> b) {
        if (a.size() != b.size()) {
            return false;
        }
        for (int i = 0; i < a.size(); i++) {
            if (!ItemStack.matches(a.get(i), b.get(i))) {
                return false;
            }
        }
        return true;
    }
}
