package com.itmecasey.oa.neoforge;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.client.ArmorLayer;
import com.itmecasey.oa.client.AssembledModel;
import com.itmecasey.oa.client.Body;
import com.itmecasey.oa.client.Cases;
import com.itmecasey.oa.client.GrenadeHands;
import com.itmecasey.oa.client.GunHands;
import com.itmecasey.oa.client.MeleeHands;
import com.itmecasey.oa.item.GrenadeItem;
import com.itmecasey.oa.item.MeleeItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.Wardrobe;
import com.itmecasey.oa.client.OaClient;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.List;
import java.util.stream.Stream;
import net.minecraft.client.Minecraft;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.state.level.PlayerRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.PlayerModelType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus; // core-bypass: Core has no hook for item model types
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions; // core-bypass: Core has no hook for how an item is held
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent; // core-bypass: Core has no hook for how an item is held
import net.neoforged.neoforge.client.event.RegisterItemModelsEvent; // core-bypass: Core has no hook for item model types
import net.neoforged.neoforge.client.event.CalculatePlayerTurnEvent; // core-bypass: Core has no hook for it
import net.neoforged.neoforge.client.event.ComputeFovModifierEvent; // core-bypass: Core has no hook for it
import net.neoforged.neoforge.client.event.EntityRenderersEvent; // core-bypass: Core has no hook for what is drawn on players
import net.neoforged.neoforge.client.event.InputEvent; // core-bypass: Core has no hook for it
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent; // core-bypass: Core registers keys but not their category
import net.neoforged.neoforge.client.event.RenderArmEvent; // core-bypass: Core has no hook for the arm in front of the camera
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent; // core-bypass: Core has no hook for it
import net.neoforged.neoforge.client.event.RenderPlayerEvent; // core-bypass: Core has no hook for how players are drawn
import net.neoforged.neoforge.client.event.ScreenEvent; // core-bypass: Core has no hook for a screen that is about to open
import net.neoforged.neoforge.client.event.SubmitCustomGeometryEvent; // core-bypass: Core has no hook for drawing in the world
import net.neoforged.neoforge.client.event.ViewportEvent; // core-bypass: Core has no hook for it
import net.neoforged.neoforge.client.renderstate.AvatarRenderStateModifier; // core-bypass: Core has no hook for what a drawn player carries
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent; // core-bypass: Core has no hook for what a drawn player carries
import net.neoforged.neoforge.client.gui.VanillaGuiLayers; // core-bypass: Core has no hook for it
import net.neoforged.neoforge.common.NeoForge; // core-bypass: Core has no hooks for clicks, zoom or the crosshair
import org.jspecify.annotations.Nullable;

final class NeoForgeClient {
    private static final ContextKey<List<ItemStack>> CLOTHES = new ContextKey<>(Ids.id("clothes"));

    private NeoForgeClient() {
    }

    static void init(IEventBus bus) {
        OaClient.init();
        // core-bypass: Core has no hook for a screen that is about to open
        NeoForge.EVENT_BUS.addListener(ScreenEvent.Opening.class, event -> {
            if (event.getNewScreen() instanceof InventoryScreen && OaClient.gearForInventory()) {
                event.setCanceled(true);
            }
        });
        // core-bypass: Core registers keys but not their category
        bus.addListener(RegisterKeyMappingsEvent.class, event -> event.registerCategory(OaClient.KEYS));
        // core-bypass: Core has no hook for item model types
        bus.addListener(RegisterItemModelsEvent.class, event -> event.register(ModContent.id("assembled"), AssembledModel.Unbaked.CODEC));
        // core-bypass: Core has no hook for how an item is held
        bus.addListener(RegisterClientExtensionsEvent.class, event -> event.registerItem(new GunHold(),
                ModContent.items().values().stream().filter(GunItem.class::isInstance).toArray(Item[]::new)));
        // core-bypass: Core has no hook for how an item is held
        bus.addListener(RegisterClientExtensionsEvent.class, event -> event.registerItem(new GrenadeHold(),
                ModContent.items().values().stream().filter(GrenadeItem.class::isInstance).toArray(Item[]::new)));
        // core-bypass: Core has no hook for how an item is held
        bus.addListener(RegisterClientExtensionsEvent.class, event -> event.registerItem(new MeleeHold(),
                ModContent.items().values().stream().filter(MeleeItem.class::isInstance).toArray(Item[]::new)));
        bus.addListener(EntityRenderersEvent.AddLayers.class, event -> { // core-bypass: Core has no hook for what is drawn on players
            event.getSkins().forEach(skin -> {
                armor(event.getPlayerRenderer(skin), skin == PlayerModelType.SLIM);
                armor(event.getMannequinRenderer(skin), skin == PlayerModelType.SLIM);
            });
            armor(event.getRenderer(EntityTypes.ARMOR_STAND), false);
        });
        // core-bypass: Core has no hook for what a drawn player carries
        bus.addListener(RegisterRenderStateModifiersEvent.class, event -> event.registerAvatarEntityModifier(new AvatarRenderStateModifier() {
            @Override
            public <T extends Avatar & ClientAvatarEntity> void accept(T avatar, AvatarRenderState state) {
                state.setRenderData(CLOTHES, Stream.concat(Wardrobe.all(avatar).stream(), Carry.seen(avatar).stream()).toList());
            }
        }));
        // core-bypass: Core has no hook for the arm in front of the camera
        NeoForge.EVENT_BUS.addListener(RenderArmEvent.class, event -> {
            LocalPlayer player = Minecraft.getInstance().player;
            if (player != null) {
                boolean right = event.getArm() == HumanoidArm.RIGHT;
                ModelPart arm = event.getArmPart();
                arm.resetPose();
                arm.zRot = right ? .1F : -.1F;
                ArmorLayer.arm(event.getPoseStack(), event.getSubmitNodeCollector(), event.getLightCoords(), Wardrobe.all(player), arm, right, player.getSkin().model() == PlayerModelType.SLIM);
            }
        });
        hands();
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void armor(@Nullable Object renderer, boolean slim) {
        if (renderer instanceof LivingEntityRenderer living) {
            living.addLayer(new ArmorLayer(living, state -> ((HumanoidRenderState) state).getRenderDataOrDefault(CLOTHES, List.of()), slim));
        }
    }

    /** Aiming and firing hang on the mouse, the view and the crosshair, which Core has no hooks for. */
    private static void hands() {
        IEventBus game = NeoForge.EVENT_BUS; // core-bypass: Core has no hooks for clicks, zoom or the crosshair
        // core-bypass: Core has no hook for drawing in the world
        game.addListener(SubmitCustomGeometryEvent.class, event -> Cases.submit(event.getPoseStack(), event.getSubmitNodeCollector(), event.getLevelRenderState().cameraRenderState.pos));
        game.addListener(InputEvent.InteractionKeyMappingTriggered.class, event -> { // core-bypass: Core has no hook for clicks
            if (event.isAttack() && (GunHands.onAttack() || GrenadeHands.onAttack() || MeleeHands.onAttack()) || event.isUseItem() && (GunHands.onUse() || GrenadeHands.onUse() || MeleeHands.onUse())) {
                event.setSwingHand(false);
                event.setCanceled(true);
            }
        });
        game.addListener(InputEvent.MouseScrollingEvent.class, event -> { // core-bypass: Core has no hook for the wheel
            if (GunHands.onScroll(event.getScrollDeltaY())) {
                event.setCanceled(true);
            }
        });
        // core-bypass: Core has no hook for how fast the mouse turns the view
        game.addListener(CalculatePlayerTurnEvent.class, event -> {
            GunHands.frame();
            event.setMouseSensitivity(GunHands.sensitivity(event.getMouseSensitivity()));
        });
        // core-bypass: Core has no hook for tilting the view
        game.addListener(ViewportEvent.ComputeCameraAngles.class, event -> event.setRoll(event.getRoll() + Body.roll((float) event.getPartialTick())));
        // core-bypass: Core has no hook for how players are drawn
        game.addListener(RenderPlayerEvent.Pre.class, event -> Body.tip(event.getPoseStack(), ((AvatarRenderState) event.getRenderState()).id, event.getPartialTick()));
        // core-bypass: Core has no hooks for zoom
        game.addListener(ViewportEvent.ComputeFov.class, event -> event.setFOV(GunHands.fov(event.getFOV(), event.getPartialTick())));
        // core-bypass: Core has no hooks for zoom
        game.addListener(ComputeFovModifierEvent.class, event -> event.setNewFovModifier(Mth.lerp(event.getFovScale(), 1, GunHands.walkingFov(event.getFovModifier()))));
        game.addListener(RenderGuiLayerEvent.Pre.class, event -> { // core-bypass: Core has no hook for the crosshair
            if (event.getName().equals(VanillaGuiLayers.CROSSHAIR) && GunHands.aim(1) > .3F) {
                event.setCanceled(true);
            }
        });
    }

    /** A grenade with its pin out is held back, ready to throw. */
    private static final class GrenadeHold implements IClientItemExtensions {
        @Override
        public HumanoidModel.@Nullable ArmPose getArmPose(LivingEntity entity, InteractionHand hand, ItemStack stack) {
            return Boolean.FALSE.equals(stack.get(ModContent.PULLED)) ? HumanoidModel.ArmPose.THROW_TRIDENT : null;
        }

        @Override
        public boolean applyForgeHandTransform(PoseStack pose, PlayerRenderState player, HumanoidArm arm, ItemStack stack, float partialTick, float equip, float swing) {
            GrenadeHands.hold(pose, arm, stack, partialTick, equip);
            return true;
        }
    }

    /** A weapon wound up for a heavy hit is held back over the shoulder. */
    private static final class MeleeHold implements IClientItemExtensions {
        @Override
        public HumanoidModel.@Nullable ArmPose getArmPose(LivingEntity entity, InteractionHand hand, ItemStack stack) {
            return stack.has(ModContent.RAISED) ? HumanoidModel.ArmPose.THROW_TRIDENT : null;
        }

        @Override
        public boolean applyForgeHandTransform(PoseStack pose, PlayerRenderState player, HumanoidArm arm, ItemStack stack, float partialTick, float equip, float swing) {
            return MeleeHands.hold(pose, arm, stack, partialTick, equip);
        }
    }

    /** A gun is held level in both hands; a bare receiver is carried like any item. */
    private static final class GunHold implements IClientItemExtensions {
        @Override
        public HumanoidModel.@Nullable ArmPose getArmPose(LivingEntity entity, InteractionHand hand, ItemStack stack) {
            return stack.has(ModContent.PARTS) ? HumanoidModel.ArmPose.CROSSBOW_HOLD : null;
        }

        @Override
        public boolean applyForgeHandTransform(PoseStack pose, PlayerRenderState player, HumanoidArm arm, ItemStack stack, float partialTick, float equip, float swing) {
            if (!stack.has(ModContent.PARTS)) {
                return false;
            }
            GunHands.hold(pose, arm, stack, partialTick, equip);
            return true;
        }
    }
}
