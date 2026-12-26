package com.itmecasey.oa.neoforge;

import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.OperatorsArmory;
import com.itmecasey.oa.fire.Exertion;
import com.itmecasey.oa.fire.Smokes;
import com.itmecasey.oa.fire.Strikers;
import com.itmecasey.oa.item.HolderItem;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus; // core-bypass: the item model event is on the mod bus
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge; // core-bypass: Core has no hook for clicks on another mod's items
import net.neoforged.neoforge.event.ItemStackedOnOtherEvent; // core-bypass: Core has no hook for clicks on another mod's items
import net.neoforged.neoforge.event.PlayLevelSoundEvent; // core-bypass: Core has no hook for the game's own sounds
import net.neoforged.neoforge.event.entity.living.LivingEvent; // core-bypass: Core has no hook for what a monster can see

@Mod(ModInfo.ID)
public final class NeoForgeEntry {
    public NeoForgeEntry(IEventBus bus) {
        OperatorsArmory.init();
        WardrobeStore.init(bus);
        CarryStore.init(bus);
        // core-bypass: Core has no hook for clicks on another mod's items
        NeoForge.EVENT_BUS.addListener(ItemStackedOnOtherEvent.class, event -> {
            if (HolderItem.clicked(event.getStackedOnItem(), event.getCarriedItem(), event.getSlot(), event.getClickAction(), event.getPlayer(), event.getCarriedSlotAccess())) {
                event.cancelWithResult(true);
            }
        });
        // core-bypass: Core has no hook for what a monster can see
        NeoForge.EVENT_BUS.addListener(LivingEvent.LivingVisibilityEvent.class, event -> {
            if (Smokes.hidden(event.getEntity(), event.getLookingEntity())) {
                event.modifyVisibility(0);
            }
        });
        // core-bypass: Core has no hook for jumps
        NeoForge.EVENT_BUS.addListener(LivingEvent.LivingJumpEvent.class, event -> {
            if (event.getEntity() instanceof ServerPlayer player) {
                Exertion.jumped(player);
            }
        });
        // core-bypass: Core has no hook for entity hitbox/eye-height sizing
        NeoForge.EVENT_BUS.addListener(net.neoforged.neoforge.event.entity.EntityEvent.Size.class, event -> {
            if (event.getEntity() instanceof net.minecraft.world.entity.player.Player player) {
                if (player.tickCount == 0) {
                    return;
                }
                try {
                    player.getId();
                } catch (IllegalStateException e) {
                    return;
                }
                com.itmecasey.oa.gun.Stance stance = com.itmecasey.oa.fire.Stances.stance(player);
                if (stance != com.itmecasey.oa.gun.Stance.STAND) {
                    net.minecraft.world.entity.EntityDimensions old = event.getOldSize();
                    event.setNewSize(net.minecraft.world.entity.EntityDimensions.scalable(old.width(), stance.height()).withEyeHeight(stance.eyeHeight()));
                }
            }
        });
        // core-bypass: Core has no hook for the game's own sounds
        NeoForge.EVENT_BUS.addListener(PlayLevelSoundEvent.AtPosition.class, event -> {
            if (event.getLevel().isClientSide() || event.getSound() == null) {
                return;
            }
            SoundEvent before = event.getSound().value();
            SoundEvent after = Strikers.heard(event.getLevel(), event.getPosition(), before);
            if (after == null) {
                event.setCanceled(true);
            } else if (after != before) {
                event.setSound(BuiltInRegistries.SOUND_EVENT.wrapAsHolder(after));
            }
        });
        boolean client = FMLEnvironment.getDist() == Dist.CLIENT;
        if (client) {
            NeoForgeClient.init(bus);
        }
        if (System.getenv("MOD_SELFTEST") != null) {
            dev("SelfTest");
        }
        if (client && System.getenv("OA_TOUR") != null) {
            dev("Tour");
        }
        if (client && System.getenv("OA_PLAY") != null) {
            dev("Play");
        }
    }

    /** The self test and the client tour only exist in builds made with -PdevTools. */
    private static void dev(String name) {
        try {
            Class.forName("com.itmecasey.oa.neoforge.dev." + name).getMethod("install").invoke(null);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(name + " is not in this build (run with -PdevTools)", e);
        }
    }
}
