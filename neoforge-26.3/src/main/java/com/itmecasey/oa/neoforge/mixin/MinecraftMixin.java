package com.itmecasey.oa.neoforge.mixin;

import com.itmecasey.oa.client.Night;
import com.itmecasey.oa.client.PackBlock;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.repository.PackRepository;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Every reload of the resource packs goes through the server's pack rule. */
@Mixin(Minecraft.class)
abstract class MinecraftMixin {
    @Inject(method = "shouldEntityAppearGlowing", at = @At("HEAD"), cancellable = true)
    private void oa$night(Entity entity, CallbackInfoReturnable<Boolean> done) {
        if (Night.outlines(entity)) {
            done.setReturnValue(true);
        }
    }

    @Redirect(method = "reloadResourcePacks(ZLnet/minecraft/client/GameLoadCookie;)Ljava/util/concurrent/CompletableFuture;",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/server/packs/repository/PackRepository;openAllSelected()Ljava/util/List;"))
    private List<PackResources> oa$allowedPacks(PackRepository packs) {
        return PackBlock.open(packs);
    }
}
