package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.Body;
import net.minecraft.client.Camera;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The view of a player who leans is moved to the side. */
@Mixin(Camera.class)
abstract class CameraMixin {
    @Shadow
    private Entity entity;
    @Shadow
    private Vec3 position;
    @Shadow
    private boolean detached;

    @Shadow
    protected abstract void setPosition(Vec3 position);

    @Inject(method = "alignWithEntity", at = @At("RETURN"))
    private void oa$lean(float partialTicks, CallbackInfo info) {
        if (!detached && entity instanceof LocalPlayer player) {
            Vec3 moved = Body.eyes(player, partialTicks);
            if (moved != Vec3.ZERO) {
                setPosition(position.add(moved));
            }
        }
    }
}
