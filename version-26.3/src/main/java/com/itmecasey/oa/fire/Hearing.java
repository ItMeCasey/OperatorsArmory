package com.itmecasey.oa.fire;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.OaConfig;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** What loud things do to unprotected ears, and what is worn over them. */
public final class Hearing {
    /** How far a bang of strength 1 hurts, in blocks. */
    private static final double REACH = 8;

    private Hearing() {
    }

    /** 0 without protection, 1 earplugs, 2 a headset, 3 the good headset. */
    public static int tier(LivingEntity body) {
        return Gear.wears(body, "ears_3") ? 3 : Gear.wears(body, "ears_2") ? 2 : Gear.wears(body, "ears_1") ? 1 : 0;
    }

    /** The share of a bang that gets through to these ears. */
    static double through(LivingEntity body) {
        return switch (tier(body)) {
            case 1 -> OaConfig.earplugs.get();
            case 2 -> OaConfig.headset.get();
            case 3 -> OaConfig.topHeadset.get();
            default -> 1;
        };
    }

    /** A bang of this strength: 1 is an unsuppressed rifle. A roof overhead keeps it in. */
    static void bang(ServerLevel level, Vec3 at, double strength) {
        double reach = REACH * Math.max(.5, strength);
        for (ServerPlayer player : level.players()) {
            double far = Math.sqrt(player.distanceToSqr(at));
            if (far > reach) {
                continue;
            }
            boolean inside = !level.canSeeSky(BlockPos.containing(player.getEyePosition()));
            int ticks = (int) (40 * strength * (inside ? 1.4 : .6) * (1 - .6 * far / reach) * through(player) * OaConfig.hearingLoss.get());
            if (ticks > 6) {
                BarelyCorePayloads.sendToPlayer(player, new FlashPayload(0, ticks, (float) Math.min(.65, .25 + .12 * strength)));
            }
        }
    }
}
