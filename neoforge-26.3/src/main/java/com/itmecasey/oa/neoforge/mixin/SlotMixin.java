package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.item.Carry;
import net.minecraft.world.Container;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Nothing is put into the slots the server has locked, and nothing onto what is still in them. */
@Mixin(Slot.class)
abstract class SlotMixin {
    @Shadow
    @Final
    public Container container;

    @Shadow
    public abstract ItemStack getItem();

    @Shadow
    public abstract int getSlotIndex();

    private boolean oa$locked() {
        return container instanceof Inventory inventory && Carry.locked(inventory.player, getSlotIndex());
    }

    @Inject(method = "mayPlace", at = @At("HEAD"), cancellable = true)
    private void oa$place(ItemStack stack, CallbackInfoReturnable<Boolean> result) {
        if (oa$locked()) {
            result.setReturnValue(false);
        }
    }

    @Inject(method = "getMaxStackSize(Lnet/minecraft/world/item/ItemStack;)I", at = @At("HEAD"), cancellable = true)
    private void oa$full(ItemStack stack, CallbackInfoReturnable<Integer> result) {
        if (!getItem().isEmpty() && oa$locked()) {
            result.setReturnValue(getItem().getCount());
        }
    }
}
