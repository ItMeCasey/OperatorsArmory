package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** A bullet went close by, including the exact world point where it passed closest to the player's head. */
// core-bypass: the payload type BarelyCorePayloads takes
public record NearMissPayload(float closeness, double x, double y, double z) implements CustomPacketPayload {
    public static final Type<NearMissPayload> TYPE = new Type<>(Ids.id("near_miss"));
    public static final StreamCodec<RegistryFriendlyByteBuf, NearMissPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.FLOAT, NearMissPayload::closeness,
            ByteBufCodecs.DOUBLE, NearMissPayload::x,
            ByteBufCodecs.DOUBLE, NearMissPayload::y,
            ByteBufCodecs.DOUBLE, NearMissPayload::z,
            NearMissPayload::new);

    @Override
    public Type<NearMissPayload> type() {
        return TYPE;
    }
}
