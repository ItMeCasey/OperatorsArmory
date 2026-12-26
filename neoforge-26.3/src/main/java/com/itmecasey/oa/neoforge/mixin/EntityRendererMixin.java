package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.Lamps;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Bodies in a lamp's light are lit by it. */
@Mixin(EntityRenderer.class)
abstract class EntityRendererMixin {
    @Inject(method = "getBlockLightLevel", at = @At("RETURN"), cancellable = true)
    private void oa$lamps(Entity entity, BlockPos pos, CallbackInfoReturnable<Integer> done) {
        int lamp = Lamps.at(pos);
        if (lamp > done.getReturnValueI()) {
            done.setReturnValue(lamp);
        }
    }
}
