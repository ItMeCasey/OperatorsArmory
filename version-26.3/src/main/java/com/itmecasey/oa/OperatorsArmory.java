package com.itmecasey.oa;

import com.itmecasey.barelycore.api.registration.BarelyCoreRegistrations;
import com.itmecasey.barelycore.api.registration.BarelyCoreRegistrations.Entry;
import com.itmecasey.barelycore.api.registration.BarelyCoreTabs;
import com.itmecasey.oa.gun.GunParts;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;

/** Everything the mod registers, through Barely Core. */
public final class OperatorsArmory {
    private OperatorsArmory() {
    }

    public static void init() {
        List<Entry<Item>> items = new ArrayList<>();
        for (String id : GunParts.all().keySet()) {
            String name = id.substring(id.indexOf(':') + 1);
            items.add(new Entry<>(ModInfo.ID, name, key -> ModContent.items().get(name)));
        }
        BarelyCoreRegistrations.registerAll(Registries.ITEM, items);

        List<Entry<DataComponentType<?>>> components = new ArrayList<>();
        components.add(new Entry<>(ModInfo.ID, "parts", key -> ModContent.PARTS));
        BarelyCoreRegistrations.registerAll(Registries.DATA_COMPONENT_TYPE, components);

        BarelyCoreTabs.register(ModInfo.ID, "main", Component.translatable("itemGroup.oa"), () -> ModContent.items().get("iw4_magazine"), output -> {
            GunParts.builds().values().forEach(build -> output.accept(GunItem.stack(build)));
            ModContent.items().values().forEach(output::accept);
        });
    }
}
