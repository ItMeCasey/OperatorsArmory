package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** What the player's hands are doing. {@code act} is an {@link Act} to start, or -1. */
// core-bypass: the payload type BarelyCorePayloads takes
public record InputPayload(int held, int act) implements CustomPacketPayload {
    public static final int TRIGGER = 1;
    public static final int AIM = 2;
    /** The trigger was pulled since the last message, even if it is up again. */
    public static final int PULLED = 4;
    public static final int LEFT = 8;
    public static final int RIGHT = 16;

    public enum Act {
        RELOAD, RACK, MODE, LAMP, STRIKE, CHECK, ZERO_UP, ZERO_DOWN, WIND_LEFT, WIND_RIGHT
    }

    public static final Type<InputPayload> TYPE = new Type<>(Ids.id("input"));
    public static final StreamCodec<RegistryFriendlyByteBuf, InputPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, InputPayload::held, ByteBufCodecs.VAR_INT, InputPayload::act, InputPayload::new);

    public boolean has(int bit) {
        return (held & bit) != 0;
    }

    @Override
    public Type<InputPayload> type() {
        return TYPE;
    }
}
