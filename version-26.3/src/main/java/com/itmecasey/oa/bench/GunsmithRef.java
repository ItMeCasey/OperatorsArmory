package com.itmecasey.oa.bench;

import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

/** What is being worked on: the gun on a bench, or without one the gun in this inventory slot. */
public record GunsmithRef(Optional<BlockPos> bench, int slot) {
    public static final StreamCodec<RegistryFriendlyByteBuf, GunsmithRef> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.optional(BlockPos.STREAM_CODEC), GunsmithRef::bench, ByteBufCodecs.VAR_INT, GunsmithRef::slot, GunsmithRef::new);
}
