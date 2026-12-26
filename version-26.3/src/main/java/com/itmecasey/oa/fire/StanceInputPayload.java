package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** From client to server: requested stance ID (0=STAND, 1=CROUCH, 2=PRONE) and variable walk speed (0.25-1.0). */
// core-bypass: the payload type BarelyCorePayloads takes
public record StanceInputPayload(int stance, float walkSpeed) implements CustomPacketPayload {
    public static final Type<StanceInputPayload> TYPE = new Type<>(Ids.id("stance_input"));
    public static final StreamCodec<RegistryFriendlyByteBuf, StanceInputPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, StanceInputPayload::stance,
            ByteBufCodecs.FLOAT, StanceInputPayload::walkSpeed,
            StanceInputPayload::new);

    @Override
    public Type<StanceInputPayload> type() {
        return TYPE;
    }
}
