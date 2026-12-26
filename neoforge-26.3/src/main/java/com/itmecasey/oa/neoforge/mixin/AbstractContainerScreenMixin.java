package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.LockedSlots;
import com.itmecasey.oa.item.HolderItem;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerInput;
import net.minecraft.world.inventory.Slot;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Shows on every screen which slots the server has locked, and lets rounds be dragged onto a magazine in one motion. */
@Mixin(AbstractContainerScreen.class)
abstract class AbstractContainerScreenMixin {
    @Shadow
    private boolean skipNextRelease;
    @Shadow
    @Final
    protected AbstractContainerMenu menu;

    @Shadow
    protected abstract Slot getHoveredSlot(double x, double y);

    @Shadow
    protected abstract void slotClicked(Slot slot, int slotId, int button, ContainerInput input);

    /** The press picked the rounds up, so the game would ignore letting go: over a magazine it loads them instead. */
    @Inject(method = "mouseReleased", at = @At("HEAD"), cancellable = true)
    private void oa$dragOnto(MouseButtonEvent event, CallbackInfoReturnable<Boolean> done) {
        Slot slot = getHoveredSlot(event.x(), event.y());
        if (skipNextRelease && slot != null && HolderItem.loads(menu.getCarried(), slot.getItem())) {
            skipNextRelease = false;
            slotClicked(slot, slot.index, event.button(), ContainerInput.PICKUP);
            done.setReturnValue(true);
        }
    }

    @Inject(method = "extractSlot", at = @At("HEAD"))
    private void oa$locked(GuiGraphicsExtractor graphics, Slot slot, int mouseX, int mouseY, CallbackInfo done) {
        LockedSlots.draw(graphics, slot);
    }
}
