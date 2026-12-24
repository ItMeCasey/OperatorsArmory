package com.itmecasey.oa.bench;

import com.itmecasey.oa.ModInfo;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes
import net.minecraft.resources.Identifier;

/** The player pressed the field strip key. */
// core-bypass: the payload type BarelyCorePayloads takes
public record FieldStripPayload() implements CustomPacketPayload {
    public static final FieldStripPayload INSTANCE = new FieldStripPayload();
    public static final Type<FieldStripPayload> TYPE = new Type<>(Identifier.fromNamespaceAndPath(ModInfo.ID, "field_strip"));
    public static final StreamCodec<RegistryFriendlyByteBuf, FieldStripPayload> CODEC = StreamCodec.unit(INSTANCE);

    @Override
    public Type<FieldStripPayload> type() {
        return TYPE;
    }
}
