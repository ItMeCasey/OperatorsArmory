package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.bench.GearMenu;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Cancellable;
import java.util.OptionalInt;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Where players have no inventory, a chest opens beside what they wear. */
@Mixin(ServerPlayer.class)
abstract class ServerPlayerMixin {
    @WrapOperation(method = "openMenu(Lnet/minecraft/world/MenuProvider;Ljava/util/function/Consumer;)Ljava/util/OptionalInt;",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/MenuProvider;createMenu(ILnet/minecraft/world/entity/player/Inventory;Lnet/minecraft/world/entity/player/Player;)Lnet/minecraft/world/inventory/AbstractContainerMenu;"))
    private AbstractContainerMenu oa$beside(MenuProvider provider, int id, Inventory inventory, Player player, Operation<AbstractContainerMenu> create, @Cancellable CallbackInfoReturnable<OptionalInt> opened) {
        AbstractContainerMenu menu = create.call(provider, id, inventory, player);
        if (menu != null && GearMenu.shows(player, menu)) {
            GearMenu.open((ServerPlayer) player, provider.getDisplayName(), menu);
            opened.setReturnValue(player.containerMenu instanceof GearMenu gear ? OptionalInt.of(gear.containerId) : OptionalInt.empty());
        }
        return menu;
    }
}
