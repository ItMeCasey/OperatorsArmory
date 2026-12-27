package com.itmecasey.oa.bench;

import com.itmecasey.oa.Ids;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes

/** A right-click context menu action performed on a slot in the open {@link GearMenu}. */
// core-bypass: the payload type BarelyCorePayloads takes
public record GearActionPayload(int containerId, int slot, int action) implements CustomPacketPayload {
    public static final int DROP = 0;
    public static final int DELETE = 1;
    public static final int UNLOAD = 2;
    public static final int EQUIP = 3;
    public static final int UNEQUIP = 4;
    public static final int INSTALL = 5;
    public static final int USE = 6;
    public static final int STRIP = 7;

    public static final Type<GearActionPayload> TYPE = new Type<>(Ids.id("gear_action"));
    public static final StreamCodec<RegistryFriendlyByteBuf, GearActionPayload> CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, GearActionPayload::containerId,
            ByteBufCodecs.VAR_INT, GearActionPayload::slot,
            ByteBufCodecs.VAR_INT, GearActionPayload::action,
            GearActionPayload::new);

    @Override
    public Type<GearActionPayload> type() {
        return TYPE;
    }
}
