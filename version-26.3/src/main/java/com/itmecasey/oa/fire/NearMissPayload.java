package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** A bullet went close by. It does not say from where. */
// core-bypass: the payload type BarelyCorePayloads takes
public record NearMissPayload(float closeness) implements CustomPacketPayload {
    public static final Type<NearMissPayload> TYPE = new Type<>(Ids.id("near_miss"));
    public static final StreamCodec<RegistryFriendlyByteBuf, NearMissPayload> CODEC = StreamCodec.composite(ByteBufCodecs.FLOAT, NearMissPayload::closeness, NearMissPayload::new);

    @Override
    public Type<NearMissPayload> type() {
        return TYPE;
    }
}
