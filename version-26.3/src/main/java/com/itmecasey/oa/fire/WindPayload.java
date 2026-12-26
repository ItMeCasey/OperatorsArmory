package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** The wind where the player is, in meters a second toward east and toward south. */
// core-bypass: the payload type BarelyCorePayloads takes
public record WindPayload(float x, float z) implements CustomPacketPayload {
    public static final Type<WindPayload> TYPE = new Type<>(Ids.id("wind"));
    public static final StreamCodec<RegistryFriendlyByteBuf, WindPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.FLOAT, WindPayload::x, ByteBufCodecs.FLOAT, WindPayload::z, WindPayload::new);

    @Override
    public Type<WindPayload> type() {
        return TYPE;
    }
}
