package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.bench.GearMenu;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.level.block.entity.ContainerOpenersCounter;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** A chest that is open beside the gear is still open: it asks by the menu the player has, so it is shown its own. */
@Mixin(Player.class)
abstract class PlayerMixin {
    @Inject(method = "hasContainerOpen(Lnet/minecraft/world/level/block/entity/ContainerOpenersCounter;Lnet/minecraft/core/BlockPos;)Z", at = @At("HEAD"), cancellable = true)
    private void oa$beside(ContainerOpenersCounter counter, BlockPos pos, CallbackInfoReturnable<Boolean> result) {
        Player player = (Player) (Object) this;
        if (player.containerMenu instanceof GearMenu gear && gear.beside() != null) {
            AbstractContainerMenu shown = player.containerMenu;
            player.containerMenu = gear.beside();
            try {
                result.setReturnValue(counter.isOwnContainer(player));
            } finally {
                player.containerMenu = shown;
            }
        }
    }
}
