package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** To whoever holds the gun: a reload or something like it has started, or with no ticks, has been given up. */
// core-bypass: the payload type BarelyCorePayloads takes
public record ActionPayload(int kind, int ticks) implements CustomPacketPayload {
    public static final Type<ActionPayload> TYPE = new Type<>(Ids.id("action"));
    public static final StreamCodec<RegistryFriendlyByteBuf, ActionPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, ActionPayload::kind, ByteBufCodecs.VAR_INT, ActionPayload::ticks, ActionPayload::new);

    @Override
    public Type<ActionPayload> type() {
        return TYPE;
    }
}
