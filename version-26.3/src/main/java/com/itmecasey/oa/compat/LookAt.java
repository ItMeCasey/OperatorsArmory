package com.itmecasey.oa.compat;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlockEntity;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.gun.GunState;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntity;

/** What Jade and Show Me What This Is say about a workbench: the gun on it, its rounds and its condition. */
public final class LookAt {
    public record Lines(ItemStack gun, Component name, List<Component> more) {
    }

    private LookAt() {
    }

    /** Null when there is no gun or armor to talk about. */
    public static Lines of(BlockEntity entity) {
        if (entity instanceof GunsmithWorkbenchBlockEntity armor && armor.gun().getItem() instanceof ArmorItem) {
            return new Lines(armor.gun(), armor.gun().getHoverName(), List.of(Component.translatable("stat.oa.condition").append(" " + Math.round((1 - ArmorItem.worst(armor.gun())) * 100) + "%")));
        }
        if (!(entity instanceof GunsmithWorkbenchBlockEntity bench) || !GunItem.isGun(bench.gun())) {
            return null;
        }
        ItemStack gun = bench.gun();
        GunState state = GunItem.state(gun);
        GunPart magazine = GunItem.magazine(GunItem.tree(gun));
        Component condition = Component.translatable("stat.oa.condition").append(" " + Math.round(state.condition() * 100) + "%");
        return new Lines(gun, gun.getHoverName(), magazine == null ? List.of(condition) : List.of(Component.literal(state.rounds().size() + "/" + magazine.capacity()), condition));
    }
}
