package com.itmecasey.oa.bench;

import com.itmecasey.oa.Ids;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.TreeCodec;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** Turn the gun on the open bench into this one, with the parts in the inventory. */
// core-bypass: the payload type BarelyCorePayloads takes
public record RefitPayload(PartTree gun) implements CustomPacketPayload {
    public static final Type<RefitPayload> TYPE = new Type<>(Ids.id("refit"));
    public static final StreamCodec<ByteBuf, RefitPayload> CODEC = ByteBufCodecs.fromCodec(TreeCodec.CODEC).map(RefitPayload::new, RefitPayload::gun);

    @Override
    public Type<RefitPayload> type() {
        return TYPE;
    }
}
