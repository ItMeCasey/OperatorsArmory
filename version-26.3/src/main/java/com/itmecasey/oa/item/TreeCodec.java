package com.itmecasey.oa.item;

import com.itmecasey.oa.gun.PartTree;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Map;

/** A gun as data. Apart from ModContent, which must not be touched before the registries are open. */
public final class TreeCodec {
    public static final Codec<PartTree> CODEC = Codec.recursive("oa gun part", self -> RecordCodecBuilder.create(i -> i.group(
            Codec.STRING.fieldOf("part").forGetter(PartTree::part),
            Codec.unboundedMap(Codec.STRING, self).optionalFieldOf("parts", Map.of()).forGetter(PartTree::parts)).apply(i, PartTree::new)));

    private TreeCodec() {
    }
}
