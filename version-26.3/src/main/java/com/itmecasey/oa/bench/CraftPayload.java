package com.itmecasey.oa.bench;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes
import net.minecraft.resources.Identifier;

/** Make this recipe at the open bench, as many times as given while the ingredients last. */
// core-bypass: the payload type BarelyCorePayloads takes
public record CraftPayload(Identifier recipe, int times) implements CustomPacketPayload {
    public static final Type<CraftPayload> TYPE = new Type<>(Ids.id("craft"));
    public static final StreamCodec<RegistryFriendlyByteBuf, CraftPayload> CODEC = StreamCodec.composite(
            Identifier.STREAM_CODEC, CraftPayload::recipe, ByteBufCodecs.VAR_INT, CraftPayload::times, CraftPayload::new);

    @Override
    public Type<CraftPayload> type() {
        return TYPE;
    }
}
