package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** To the shooter: the gun fired, and this is how far it moves the view, in degrees. */
// core-bypass: the payload type BarelyCorePayloads takes
public record ShotPayload(float up, float side) implements CustomPacketPayload {
    public static final Type<ShotPayload> TYPE = new Type<>(Ids.id("shot"));
    public static final StreamCodec<RegistryFriendlyByteBuf, ShotPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.FLOAT, ShotPayload::up, ByteBufCodecs.FLOAT, ShotPayload::side, ShotPayload::new);

    @Override
    public Type<ShotPayload> type() {
        return TYPE;
    }
}
