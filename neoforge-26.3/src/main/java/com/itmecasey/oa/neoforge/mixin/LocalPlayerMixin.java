package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.Body;
import net.minecraft.client.player.LocalPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Nobody sprints on legs that ran out. */
@Mixin(LocalPlayer.class)
abstract class LocalPlayerMixin {
    @Inject(method = "isSprintingPossible", at = @At("HEAD"), cancellable = true)
    private void oa$winded(boolean allowedInShallowWater, CallbackInfoReturnable<Boolean> result) {
        if (Body.winded() && !((LocalPlayer) (Object) this).isPassenger()) {
            result.setReturnValue(false);
        }
    }
}
