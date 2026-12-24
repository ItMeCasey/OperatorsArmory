package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.LaserBeam;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.extract.LevelExtractor;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** A player out of sight is still drawn when the beam of their laser is in sight. */
@Mixin(LevelExtractor.class)
abstract class LevelExtractorMixin {
    @Inject(method = "isEntityVisible", at = @At("RETURN"), cancellable = true)
    private void oa$beamInSight(Entity entity, Frustum frustum, double camX, double camY, double camZ, float partialTicks, long chunkFadeDuration, CallbackInfoReturnable<Boolean> result) {
        if (!result.getReturnValueZ() && LaserBeam.inSight(entity, frustum, partialTicks)) {
            result.setReturnValue(true);
        }
    }
}
