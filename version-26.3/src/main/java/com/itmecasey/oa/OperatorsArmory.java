package com.itmecasey.oa;

import com.itmecasey.barelycore.api.registration.BarelyCoreRegistrations;
import com.itmecasey.barelycore.api.registration.BarelyCoreRegistrations.Entry;
import com.itmecasey.barelycore.api.registration.BarelyCoreTabs;
import com.itmecasey.barelycore.api.menu.BarelyCoreMenu;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.bench.FieldStripPayload;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.bench.GunsmithRef;
import com.itmecasey.oa.gun.GunParts;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;

/** Everything the mod registers, through Barely Core. */
public final class OperatorsArmory {
    private OperatorsArmory() {
    }

    public static void init() {
        BarelyCoreRegistrations.registerAll(Registries.BLOCK, List.of(new Entry<Block>(ModInfo.ID, "gunsmith_workbench", key -> ModContent.BENCH)));
        BarelyCoreRegistrations.registerAll(Registries.BLOCK_ENTITY_TYPE, List.of(new Entry<BlockEntityType<?>>(ModInfo.ID, "gunsmith_workbench", key -> ModContent.benchType())));

        List<Entry<Item>> items = new ArrayList<>();
        items.add(new Entry<>(ModInfo.ID, "gunsmith_workbench", key -> ModContent.items().get("gunsmith_workbench")));
        for (String id : GunParts.all().keySet()) {
            String name = id.substring(id.indexOf(':') + 1);
            items.add(new Entry<>(ModInfo.ID, name, key -> ModContent.items().get(name)));
        }
        BarelyCoreRegistrations.registerAll(Registries.ITEM, items);

        List<Entry<DataComponentType<?>>> components = new ArrayList<>();
        components.add(new Entry<>(ModInfo.ID, "parts", key -> ModContent.PARTS));
        BarelyCoreRegistrations.registerAll(Registries.DATA_COMPONENT_TYPE, components);

        GunsmithMenu.TYPE = BarelyCoreMenu.register(ModInfo.ID, "gunsmith", GunsmithRef.STREAM_CODEC, GunsmithMenu::new);
        BarelyCorePayloads.playToServer(FieldStripPayload.TYPE, FieldStripPayload.CODEC, (payload, player) -> GunsmithMenu.openFieldStrip(player));

        BarelyCoreTabs.register(ModInfo.ID, "main", Component.translatable("itemGroup.oa"), () -> ModContent.items().get("gunsmith_workbench"), output -> {
            output.accept(ModContent.BENCH);
            GunParts.builds().values().forEach(build -> output.accept(GunItem.stack(build)));
            ModContent.items().values().stream().filter(item -> item != ModContent.BENCH.asItem()).forEach(output::accept);
        });
    }
}
