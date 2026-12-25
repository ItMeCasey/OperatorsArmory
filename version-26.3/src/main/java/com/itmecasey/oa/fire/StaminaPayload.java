package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** To the player: what is left in legs and arms, whether the legs need a rest before the next sprint, and from {@link com.itmecasey.oa.gun.Effort} how the sights move. */
// core-bypass: the payload type BarelyCorePayloads takes
public record StaminaPayload(float legs, float arms, boolean winded, float sway, float shake) implements CustomPacketPayload {
    public static final Type<StaminaPayload> TYPE = new Type<>(Ids.id("stamina"));
    public static final StreamCodec<RegistryFriendlyByteBuf, StaminaPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.FLOAT, StaminaPayload::legs, ByteBufCodecs.FLOAT, StaminaPayload::arms, ByteBufCodecs.BOOL, StaminaPayload::winded,
            ByteBufCodecs.FLOAT, StaminaPayload::sway, ByteBufCodecs.FLOAT, StaminaPayload::shake, StaminaPayload::new);
    public static final StaminaPayload FULL = new StaminaPayload(1, 1, false, 1, 0);

    @Override
    public Type<StaminaPayload> type() {
        return TYPE;
    }
}
