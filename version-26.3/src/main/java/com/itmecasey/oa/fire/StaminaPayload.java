package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** To the player: what is left in legs and arms, and whether the legs need a rest before the next sprint. */
// core-bypass: the payload type BarelyCorePayloads takes
public record StaminaPayload(float legs, float arms, boolean winded) implements CustomPacketPayload {
    public static final Type<StaminaPayload> TYPE = new Type<>(Ids.id("stamina"));
    public static final StreamCodec<RegistryFriendlyByteBuf, StaminaPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.FLOAT, StaminaPayload::legs, ByteBufCodecs.FLOAT, StaminaPayload::arms, ByteBufCodecs.BOOL, StaminaPayload::winded, StaminaPayload::new);

    @Override
    public Type<StaminaPayload> type() {
        return TYPE;
    }
}
