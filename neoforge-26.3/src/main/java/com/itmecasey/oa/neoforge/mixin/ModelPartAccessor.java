package com.itmecasey.oa.neoforge.mixin;

import java.util.List;
import java.util.Map;
import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Exposes mutable cube and child collections on {@link ModelPart} for segmented limb joints. */
@Mixin(ModelPart.class)
public interface ModelPartAccessor {
    @Accessor("cubes")
    List<ModelPart.Cube> oa$cubes();

    @Mutable
    @Accessor("cubes")
    void oa$setCubes(List<ModelPart.Cube> cubes);

    @Accessor("children")
    Map<String, ModelPart> oa$children();

    @Mutable
    @Accessor("children")
    void oa$setChildren(Map<String, ModelPart> children);
}
