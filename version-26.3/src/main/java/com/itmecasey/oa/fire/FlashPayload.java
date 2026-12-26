package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** A flashbang went off near the player: for how many ticks they see and hear badly. */
// core-bypass: the payload type BarelyCorePayloads takes
public record FlashPayload(int blind, int deaf, float depth) implements CustomPacketPayload {
    public static final Type<FlashPayload> TYPE = new Type<>(Ids.id("flash"));
    public static final StreamCodec<RegistryFriendlyByteBuf, FlashPayload> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, FlashPayload::blind, ByteBufCodecs.VAR_INT, FlashPayload::deaf, ByteBufCodecs.FLOAT, FlashPayload::depth, FlashPayload::new);

    @Override
    public Type<FlashPayload> type() {
        return TYPE;
    }
}
