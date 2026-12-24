package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** To everybody near: this player leans to the left (-1), to the right (1) or not (0). */
// core-bypass: the payload type BarelyCorePayloads takes
public record LeanPayload(int player, int side) implements CustomPacketPayload {
    public static final Type<LeanPayload> TYPE = new Type<>(Ids.id("lean"));
    public static final StreamCodec<RegistryFriendlyByteBuf, LeanPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, LeanPayload::player, ByteBufCodecs.VAR_INT, LeanPayload::side, LeanPayload::new);

    @Override
    public Type<LeanPayload> type() {
        return TYPE;
    }
}
