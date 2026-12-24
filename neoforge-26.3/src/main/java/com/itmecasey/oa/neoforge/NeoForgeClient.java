package com.itmecasey.oa.neoforge;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.client.AssembledModel;
import com.itmecasey.oa.client.OaClient;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus; // core-bypass: Core has no hook for item model types
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions; // core-bypass: Core has no hook for how an item is held
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent; // core-bypass: Core has no hook for how an item is held
import net.neoforged.neoforge.client.event.RegisterItemModelsEvent; // core-bypass: Core has no hook for item model types
import org.jspecify.annotations.Nullable;

final class NeoForgeClient {
    private NeoForgeClient() {
    }

    static void init(IEventBus bus) {
        OaClient.init();
        // core-bypass: Core has no hook for item model types
        bus.addListener(RegisterItemModelsEvent.class, event -> event.register(ModContent.id("assembled"), AssembledModel.Unbaked.CODEC));
        // core-bypass: Core has no hook for how an item is held
        bus.addListener(RegisterClientExtensionsEvent.class, event -> event.registerItem(new GunHold(),
                ModContent.items().values().stream().filter(GunItem.class::isInstance).toArray(Item[]::new)));
    }

    /** A gun is held level in both hands; a bare receiver is carried like any item. */
    private static final class GunHold implements IClientItemExtensions {
        @Override
        public HumanoidModel.@Nullable ArmPose getArmPose(LivingEntity entity, InteractionHand hand, ItemStack stack) {
            return stack.has(ModContent.PARTS) ? HumanoidModel.ArmPose.CROSSBOW_HOLD : null;
        }
    }
}
