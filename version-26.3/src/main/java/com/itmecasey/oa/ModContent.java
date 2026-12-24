package com.itmecasey.oa;

import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.TreeMap;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;

/** Every item and component. Only touch once the game has opened its registries. */
public final class ModContent {
    private static final Codec<PartTree> TREE = Codec.recursive("oa gun part", self -> RecordCodecBuilder.create(i -> i.group(
            Codec.STRING.fieldOf("part").forGetter(PartTree::part),
            Codec.unboundedMap(Codec.STRING, self).optionalFieldOf("parts", Map.of()).forGetter(PartTree::parts)).apply(i, PartTree::new)));

    /** What is mounted on each socket of the item. */
    public static final Codec<Map<String, PartTree>> PARTS_CODEC = Codec.unboundedMap(Codec.STRING, TREE).xmap(TreeMap::new, m -> m);

    public static final DataComponentType<Map<String, PartTree>> PARTS = DataComponentType.<Map<String, PartTree>>builder()
            .persistent(PARTS_CODEC).networkSynchronized(ByteBufCodecs.fromCodec(PARTS_CODEC)).build();

    private static final Map<String, Item> ITEMS = new LinkedHashMap<>();

    static {
        GunParts.all().values().forEach(part -> {
            String name = part.id().substring(part.id().indexOf(':') + 1);
            Item.Properties properties = new Item.Properties().setId(ResourceKey.create(Registries.ITEM, id(name)));
            ITEMS.put(name, part.isRoot() ? new GunItem(properties.stacksTo(1)) : new Item(properties.stacksTo(16)));
        });
    }

    private ModContent() {
    }

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(ModInfo.ID, path);
    }

    public static Map<String, Item> items() {
        return ITEMS;
    }
}
