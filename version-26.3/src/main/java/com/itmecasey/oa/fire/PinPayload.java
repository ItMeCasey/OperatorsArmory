package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** What the player does with the grenade in the main hand. {@code act} is an {@link Act}. */
// core-bypass: the payload type BarelyCorePayloads takes
public record PinPayload(int act) implements CustomPacketPayload {
    public enum Act {
        PULL, PULL_UNDERHAND, THROW, PUT_BACK
    }

    public static final Type<PinPayload> TYPE = new Type<>(Ids.id("pin"));
    public static final StreamCodec<RegistryFriendlyByteBuf, PinPayload> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, PinPayload::act, PinPayload::new);

    @Override
    public Type<PinPayload> type() {
        return TYPE;
    }
}
