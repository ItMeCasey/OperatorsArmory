package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.Lamps;
import net.minecraft.core.BlockPos;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.level.BlockAndLightGetter;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Where the game looks up how lit a place is to draw it: the mod's lamps count too. */
@Mixin(LightCoordsUtil.class)
abstract class LightCoordsMixin {
    @Inject(method = "getLightCoords(Lnet/minecraft/util/LightCoordsUtil$BrightnessGetter;Lnet/minecraft/world/level/BlockAndLightGetter;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/core/BlockPos;)I", at = @At("RETURN"), cancellable = true)
    private static void oa$lamps(LightCoordsUtil.BrightnessGetter getter, BlockAndLightGetter level, BlockState state, BlockPos pos, CallbackInfoReturnable<Integer> done) {
        int lamp = Lamps.at(pos);
        if (lamp > LightCoordsUtil.block(done.getReturnValueI())) {
            done.setReturnValue(LightCoordsUtil.withBlock(done.getReturnValueI(), lamp));
        }
    }
}
