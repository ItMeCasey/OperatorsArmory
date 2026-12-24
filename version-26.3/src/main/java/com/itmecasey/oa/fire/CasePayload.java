package com.itmecasey.oa.fire;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes
import net.minecraft.world.phys.Vec3;

/** Empty cases leave a gun after {@code delay} ticks. {@code first} and {@code third} are those of {@link Muzzle}; {@code down} is for cases that fall out. */
// core-bypass: the payload type BarelyCorePayloads takes
public record CasePayload(int shooter, String caliber, int count, int delay, boolean down, Vec3 first, Vec3 third) implements CustomPacketPayload {
    public static final Type<CasePayload> TYPE = new Type<>(Ids.id("case"));
    public static final StreamCodec<RegistryFriendlyByteBuf, CasePayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, CasePayload::shooter, ByteBufCodecs.STRING_UTF8, CasePayload::caliber, ByteBufCodecs.VAR_INT, CasePayload::count,
            ByteBufCodecs.VAR_INT, CasePayload::delay, ByteBufCodecs.BOOL, CasePayload::down, Vec3.STREAM_CODEC, CasePayload::first, Vec3.STREAM_CODEC, CasePayload::third, CasePayload::new);

    @Override
    public Type<CasePayload> type() {
        return TYPE;
    }
}
