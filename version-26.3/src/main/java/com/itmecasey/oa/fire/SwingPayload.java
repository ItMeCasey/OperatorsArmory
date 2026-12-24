package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** What the player does with the melee weapon in the main hand. {@code act} is an {@link Act}. */
// core-bypass: the payload type BarelyCorePayloads takes
public record SwingPayload(int act) implements CustomPacketPayload {
    public enum Act {
        RAISE, STRIKE, LOWER,
        /** A quick hit with a knife, for the ones who hear it. */
        SLASH
    }

    public static final Type<SwingPayload> TYPE = new Type<>(Ids.id("swing"));
    public static final StreamCodec<RegistryFriendlyByteBuf, SwingPayload> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, SwingPayload::act, SwingPayload::new);

    @Override
    public Type<SwingPayload> type() {
        return TYPE;
    }
}
