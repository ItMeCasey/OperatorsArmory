package com.itmecasey.oa.fire;

import com.itmecasey.arceffects.api.ScreenEffects;
import com.itmecasey.barelycore.api.event.BarelyCorePermissions;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.script.ScriptEvents;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.ServerExplosion;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** What happens when a frag or a flashbang goes off. */
final class Blasts {
    /** The share of a frag's reach in which it breaks fragile blocks. */
    private static final double BREAKS = .6;

    private Blasts() {
    }

    static void go(ServerLevel level, ThrownGrenade thrown, Grenade grenade) {
        Vec3 at = thrown.position().add(0, .2, 0);
        boolean frag = grenade.kind() == Grenade.Kind.FRAG;
        level.playSound(null, at.x, at.y, at.z, ModContent.sound(frag ? "frag" : "flash"), SoundSource.PLAYERS, frag ? 5 : 4, (frag ? Math.clamp(1.4F - grenade.radius() * .05F, .7F, 1.3F) : .95F) + level.getRandom().nextFloat() * .1F);
        Effects.play(level, frag ? "frag_blast" : "flash_burst", at, Map.of("scale", grenade.radius() / (frag ? 8 : 16)));
        level.gameEvent(thrown.getOwner(), GameEvent.EXPLODE, at);
        if (frag) {
            hurt(level, thrown, grenade, at);
            shatter(level, thrown, grenade, at);
        } else {
            blind(level, thrown, grenade, at);
        }
        Noise.heard(level, at, grenade.noise() * OaConfig.noise.get());
        if (frag) {
            Hearing.bang(level, at, 3);
        }
        told(level, thrown, grenade);
    }

    static void told(ServerLevel level, ThrownGrenade thrown, Grenade grenade) {
        script(level, thrown, grenade, "explode", null, thrown.position(), 0, 0);
    }

    private static void script(ServerLevel level, ThrownGrenade thrown, Grenade grenade, String event, @Nullable LivingEntity target, Vec3 at, double damage, double distance) {
        if (ScriptEvents.heard(event)) {
            ScriptEvents.fire(new ScriptEvents.Event(event, thrown.getOwner() instanceof ServerPlayer player ? player.getGameProfile().name() : "", level.dimension().identifier().toString(), at.x, at.y, at.z, "",
                    grenade.id(), target == null ? "" : BuiltInRegistries.ENTITY_TYPE.getKey(target.getType()).toString(), damage, distance, false));
        }
    }

    /** Everybody in reach, but nobody the thrower may not hurt. */
    private static List<LivingEntity> near(ServerLevel level, ThrownGrenade thrown, Vec3 at, double radius) {
        return level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(at, radius * 2, radius * 2, radius * 2), body -> body.isAlive() && !body.isSpectator() && body.getBoundingBox().getCenter().distanceTo(at) < radius
                && !(body instanceof Player player && thrown.getOwner() instanceof Player owner && player != owner && !owner.canHarmPlayer(player)));
    }

    private static void hurt(ServerLevel level, ThrownGrenade thrown, Grenade grenade, Vec3 at) {
        DamageSource source = new DamageSource(level.registryAccess().lookupOrThrow(Registries.DAMAGE_TYPE).getOrThrow(ModContent.GRENADE), thrown, thrown.getOwner());
        for (LivingEntity body : near(level, thrown, at, grenade.radius())) {
            Vec3 middle = body.getBoundingBox().getCenter();
            double distance = middle.distanceTo(at);
            double damage = grenade.damageAt(distance) * ServerExplosion.getSeenPercent(at, body) * OaConfig.damage.get() * OaConfig.grenadeDamage.get() * Worn.blast(body);
            ScreenEffects.Surface surface = Bullets.surface(body);
            float before = body.getHealth() + body.getAbsorptionAmount();
            if (damage < .5 || !body.hurtServer(level, source, (float) damage)) {
                continue;
            }
            double push = .9 * (1 - distance / grenade.radius());
            Vec3 away = middle.subtract(at).normalize().scale(push);
            body.push(away.x, Math.max(.1, away.y * .5), away.z);
            body.syncVelocity = true;
            boolean killed = !body.isAlive();
            if (thrown.getOwner() instanceof ServerPlayer owner && owner != body) {
                ScreenEffects.hitMarker(owner, killed ? 0xD0463C : 0xFFFFFF, surface);
            }
            double took = Math.max(0, before - Math.max(0, body.getHealth() + body.getAbsorptionAmount()));
            script(level, thrown, grenade, "hit", body, body.position(), took, distance);
            if (killed) {
                script(level, thrown, grenade, "kill", body, body.position(), took, distance);
            }
        }
    }

    /** Glass, plants and the like, the nearest first so that it also gets through what it just broke. */
    private static void shatter(ServerLevel level, ThrownGrenade thrown, Grenade grenade, Vec3 at) {
        if (!OaConfig.fragile.get() || !(thrown.getOwner() instanceof ServerPlayer owner)) {
            return;
        }
        double reach = grenade.radius() * BREAKS;
        List<BlockPos> found = new ArrayList<>();
        for (BlockPos pos : BlockPos.betweenClosed(BlockPos.containing(at.subtract(reach, reach, reach)), BlockPos.containing(at.add(reach, reach, reach)))) {
            if (Vec3.atCenterOf(pos).distanceTo(at) <= reach && level.isLoaded(pos) && level.getBlockState(pos).is(ModContent.FRAGILE)) {
                found.add(pos.immutable());
            }
        }
        found.sort(Comparator.comparingDouble(pos -> Vec3.atCenterOf(pos).distanceToSqr(at)));
        for (BlockPos pos : found) {
            BlockHitResult hit = level.clip(new ClipContext(at, Vec3.atCenterOf(pos), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, thrown));
            if ((hit.getType() == HitResult.Type.MISS || hit.getBlockPos().equals(pos)) && level.getBlockState(pos).is(ModContent.FRAGILE) && BarelyCorePermissions.mayBreak(owner, pos)) {
                level.destroyBlock(pos, true, owner);
            }
        }
    }

    private static void blind(ServerLevel level, ThrownGrenade thrown, Grenade grenade, Vec3 at) {
        for (LivingEntity body : near(level, thrown, at, grenade.radius())) {
            Vec3 eye = body.getEyePosition();
            double distance = eye.distanceTo(at);
            boolean seen = level.clip(new ClipContext(at, eye, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, thrown)).getType() == HitResult.Type.MISS && !Smokes.between(level, at, eye);
            int blind = (int) (seen ? grenade.blinds(distance, body.getLookAngle().dot(at.subtract(eye).normalize())) * OaConfig.flashTime.get() : 0);
            if (body instanceof ServerPlayer player) {
                // a wall keeps the light out better than the noise
                int deaf = (int) (grenade.duration() * OaConfig.flashTime.get() * Math.max(0, 1 - distance / grenade.radius()) * (seen ? 1 : .4));
                blind = Gear.wears(player, "visor") ? (int) (blind * Gear.SHADED) : blind;
                deaf = (int) (deaf * Hearing.through(player));
                if (blind > 0 || deaf > 0) {
                    BarelyCorePayloads.sendToPlayer(player, new FlashPayload(blind, deaf, .75F));
                }
            } else if (body instanceof Mob mob && seen && !mob.is(ModContent.FLASH_IMMUNE)) {
                int ticks = Math.max(blind, (int) (grenade.duration() * OaConfig.flashTime.get() / 3));
                Smokes.daze(mob, ticks);
                mob.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, ticks, 5, false, false));
            }
        }
    }
}
