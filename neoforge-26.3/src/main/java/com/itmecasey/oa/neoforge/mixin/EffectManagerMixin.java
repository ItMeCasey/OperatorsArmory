package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.arceffects.api.Anchor;
import com.itmecasey.oa.client.GunHands;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * Arc Effects fixes a hand anchor's place when an effect starts. The muzzle flash of the gun in one's own hand is sent for the hip and moved here, every frame,
 * to where the barrel is drawn: partway to the eye, and kicked.
 */
@Mixin(targets = "com.itmecasey.arceffects.client.EffectManager", remap = false)
public class EffectManagerMixin {
    @ModifyVariable(method = "hand", at = @At("HEAD"), argsOnly = true, require = 0)
    private static Anchor oa$followTheBarrel(Anchor anchor, Entity entity, Anchor same, float partialTick) {
        Minecraft minecraft = Minecraft.getInstance();
        if (!anchor.mainHand() || entity != minecraft.player || entity != minecraft.getCameraEntity() || !minecraft.options.getCameraType().isFirstPerson()) {
            return anchor;
        }
        Vec3 shift = GunHands.muzzleShift(partialTick);
        return new Anchor(anchor.kind(), anchor.entity(), anchor.mainHand(), anchor.offset().add(shift), anchor.other());
    }
}
