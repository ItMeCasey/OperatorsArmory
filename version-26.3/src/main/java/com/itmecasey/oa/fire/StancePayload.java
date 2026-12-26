package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** From server to clients: this player's authoritative stance ID and variable walk speed. */
// core-bypass: the payload type BarelyCorePayloads takes
public record StancePayload(int player, int stance, float walkSpeed) implements CustomPacketPayload {
    public static final Type<StancePayload> TYPE = new Type<>(Ids.id("stance"));
    public static final StreamCodec<RegistryFriendlyByteBuf, StancePayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, StancePayload::player,
            ByteBufCodecs.VAR_INT, StancePayload::stance,
            ByteBufCodecs.FLOAT, StancePayload::walkSpeed,
            StancePayload::new);

    @Override
    public Type<StancePayload> type() {
        return TYPE;
    }
}
