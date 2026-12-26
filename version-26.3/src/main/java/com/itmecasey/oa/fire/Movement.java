package com.itmecasey.oa.fire;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.Load;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** What moving sounds like beyond the game's own footsteps: the gear carried, what is brushed past and trodden on. Monsters hear it. */
public final class Movement {
    private static final double STRIDE = 1.8;
    private static final TagKey<Block> GLASS = TagKey.create(Registries.BLOCK, net.minecraft.resources.Identifier.fromNamespaceAndPath("c", "glass_blocks"));

    private static final class Walk {
        private Vec3 last;
        private double gone;
    }

    private static final Map<ServerPlayer, Walk> WALKS = new WeakHashMap<>();

    private Movement() {
    }

    public static void tick(MinecraftServer server) {
        for (ServerPlayer player : server.getPlayerList().getPlayers()) {
            Walk walk = WALKS.computeIfAbsent(player, p -> new Walk());
            Vec3 now = player.position();
            double went = walk.last == null ? 0 : Math.hypot(now.x - walk.last.x, now.z - walk.last.z);
            walk.last = now;
            // a jump this far in one tick is a teleport
            if (went > 4 || player.isSpectator() || player.isPassenger() || !player.onGround() && !player.isInWater()) {
                continue;
            }
            walk.gone += went;
            if (walk.gone >= STRIDE) {
                walk.gone = 0;
                step(player);
            }
        }
    }

    private static void step(ServerPlayer player) {
        ServerLevel level = player.level();
        com.itmecasey.oa.gun.Stance stance = Stances.stance(player);
        float walkSpeed = Stances.walkSpeed(player);
        float speed = player.isCrouching() ? .3F : player.isSprinting() ? 1.8F : stance.combinedNoise(walkSpeed);
        double kilograms = Exertion.kilograms(player);
        float loud = speed;
        if (kilograms > 8 && OaConfig.gearRattle.get()) {
            play(player, "step_rattle", (float) Math.min(1, .45 + kilograms / 60) * speed);
            loud *= (float) (1 + Math.min(1, kilograms / 40));
        }
        BlockPos feet = player.blockPosition();
        BlockState at = level.getBlockState(feet);
        BlockState chest = level.getBlockState(feet.above());
        BlockState under = level.getBlockState(player.getOnPos());
        if (OaConfig.brushSounds.get()) {
            if (player.isInWater()) {
                play(player, "wade", .9F * speed);
                loud *= 1.5F;
            } else if (at.is(BlockTags.LEAVES) || chest.is(BlockTags.LEAVES) || under.is(BlockTags.LEAVES)) {
                play(player, "brush_leaves", speed);
                loud *= 1.6F;
            } else if (at.canBeReplaced() && !at.isAir() && at.getFluidState().isEmpty()) {
                // Single grass-brush sample is repetitive if played at full volume on every stride.
                if (level.getRandom().nextFloat() < 0.45F) {
                    play(player, "brush_grass", 0.22F * speed, 0.78F + level.getRandom().nextFloat() * 0.47F);
                }
                loud *= 1.3F;
            }
            boolean litter = at.is(Blocks.LEAF_LITTER) || at.is(Blocks.DEAD_BUSH) || under.is(Blocks.PODZOL) || under.is(Blocks.COARSE_DIRT) || under.is(Blocks.ROOTED_DIRT);
            if (litter && level.getRandom().nextFloat() < .1F * speed) {
                play(player, "twig", speed);
                loud *= 2;
            }
            if (under.is(GLASS)) {
                play(player, "glass_clink", .9F * speed);
                loud *= 1.3F;
            }
            if (isMetal(under)) {
                play(player, "step_metal", 0.25F * speed, 0.82F + level.getRandom().nextFloat() * 0.36F);
                loud *= 1.4F;
            }
        }
        Noise.heard(level, player, loud * OaConfig.footstepNoise.get() * OaConfig.noise.get());
    }

    private static boolean isMetal(BlockState under) {
        SoundType type = under.getSoundType();
        return type == SoundType.METAL
                || type == SoundType.COPPER
                || type == SoundType.CHAIN
                || type == SoundType.ANVIL
                || type == SoundType.NETHERITE_BLOCK
                || type == SoundType.HEAVY_CORE;
    }

    private static void play(ServerPlayer player, String sound, float volume) {
        play(player, sound, volume, .9F + player.getRandom().nextFloat() * .2F);
    }

    private static void play(ServerPlayer player, String sound, float volume, float pitch) {
        player.level().playSound(null, player.getX(), player.getY(), player.getZ(), ModContent.sound(sound), SoundSource.PLAYERS, volume, pitch);
    }
}
