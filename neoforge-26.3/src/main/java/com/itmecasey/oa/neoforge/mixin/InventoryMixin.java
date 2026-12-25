package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.item.Carry;
import net.minecraft.core.NonNullList;
import net.minecraft.util.Prediction;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** What is picked up goes past the slots the server has locked, and what the inventory has no room for goes into the backpack. */
@Mixin(Inventory.class)
abstract class InventoryMixin {
    @Shadow
    @Final
    public Player player;
    @Shadow
    @Final
    private NonNullList<ItemStack> items;

    @Inject(method = {"getFreeSlot", "getSlotWithRemainingSpace"}, at = @At("RETURN"), cancellable = true)
    private void oa$room(CallbackInfoReturnable<Integer> result) {
        // both look from the hotbar up, so a locked slot means the hotbar had nothing
        if (Carry.locked(player, result.getReturnValueI())) {
            result.setReturnValue(-1);
        }
    }

    /** Picking a block swaps it with what is in the hotbar, which would then be in the locked slot. */
    @Inject(method = "pickSlot", at = @At("HEAD"), cancellable = true)
    private void oa$pick(int slot, CallbackInfo done) {
        if (Carry.locked(player, slot) && items.subList(0, 9).stream().noneMatch(ItemStack::isEmpty)) {
            done.cancel();
        }
    }

    @Inject(method = "add(Lnet/minecraft/world/item/ItemStack;)Z", at = @At("RETURN"), cancellable = true)
    private void oa$stow(ItemStack stack, CallbackInfoReturnable<Boolean> result) {
        if (Carry.stow(player, stack)) {
            result.setReturnValue(true);
        }
    }

    @Inject(method = "placeItemBackInInventory(Lnet/minecraft/world/item/ItemStack;ZLnet/minecraft/util/Prediction;)V",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/player/Player;drop(Lnet/minecraft/world/item/ItemStack;ZLnet/minecraft/util/Prediction;)Lnet/minecraft/world/entity/item/ItemEntity;"), cancellable = true)
    private void oa$back(ItemStack stack, boolean send, Prediction prediction, CallbackInfo done) {
        Carry.stow(player, stack);
        if (stack.isEmpty()) {
            done.cancel();
        }
    }
}
