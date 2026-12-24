package com.itmecasey.oa.recipe;

import com.itmecasey.oa.OaConfig;
import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;

/** Whether the config lets the mod's things turn up in chests. */
public final class LootEnabled implements LootItemCondition {
    public static final MapCodec<LootEnabled> CODEC = MapCodec.unit(new LootEnabled());

    private LootEnabled() {
    }

    @Override
    public MapCodec<LootEnabled> codec() {
        return CODEC;
    }

    @Override
    public boolean test(LootContext context) {
        return OaConfig.loot.get();
    }
}
