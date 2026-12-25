package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.LockedSlots;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.world.inventory.Slot;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Shows on every screen which slots the server has locked. */
@Mixin(AbstractContainerScreen.class)
abstract class AbstractContainerScreenMixin {
    @Inject(method = "extractSlot", at = @At("HEAD"))
    private void oa$locked(GuiGraphicsExtractor graphics, Slot slot, int mouseX, int mouseY, CallbackInfo done) {
        LockedSlots.draw(graphics, slot);
    }
}
