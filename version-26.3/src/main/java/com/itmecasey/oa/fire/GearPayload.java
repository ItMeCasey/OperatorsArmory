package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** The player pressed one of the keys for what they wear. */
// core-bypass: the payload type BarelyCorePayloads takes
public record GearPayload(int act) implements CustomPacketPayload {
    public static final int OPEN = 0;
    public static final int GOGGLES = 1;
    public static final int HEADLAMP = 2;
    public static final Type<GearPayload> TYPE = new Type<>(Ids.id("gear"));
    public static final StreamCodec<RegistryFriendlyByteBuf, GearPayload> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, GearPayload::act, GearPayload::new);

    @Override
    public Type<GearPayload> type() {
        return TYPE;
    }
}
