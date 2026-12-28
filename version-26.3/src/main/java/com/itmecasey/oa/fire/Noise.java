package com.itmecasey.oa.fire;

import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.Ids;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EntityType;
import java.util.Iterator;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Monsters that hear a shot and have nothing better to do walk toward it. */
public final class Noise {
    private static final TagKey<EntityType<?>> DEAF = TagKey.create(Registries.ENTITY_TYPE, Ids.id("deaf"));

    private record Heard(Vec3 at, long until) {
    }

    private static final Map<PathfinderMob, Heard> SEARCHING = new WeakHashMap<>();

    private Noise() {
    }

    static void clear() {
        SEARCHING.clear();
    }

    public static int searching() {
        return SEARCHING.size();
    }

    /** A shot: listeners for shots are told apart, so this only sends monsters looking. */
    static void shot(ServerLevel level, LivingEntity from, double radius) {
        walk(level, from, from.position(), radius);
    }

    /** A noise somebody makes themself: listeners get it with its maker, and it does not move the maker. */
    static void heard(ServerLevel level, LivingEntity from, double radius) {
        if (radius > 0) {
            com.itmecasey.oa.api.Armory.noise(level, from, from.position(), radius);
            walk(level, from, from.position(), radius);
        }
    }

    static void heard(ServerLevel level, Vec3 at, double radius) {
        if (radius > 0) {
            com.itmecasey.oa.api.Armory.noise(level, null, at, radius);
            walk(level, null, at, radius);
        }
    }

    private static void walk(ServerLevel level, @Nullable LivingEntity from, Vec3 at, double radius) {
        long until = level.getGameTime() + OaConfig.searchSeconds.get() * 20;
        for (Mob mob : level.getEntitiesOfClass(Mob.class, AABB.ofSize(at, radius * 2, Math.min(radius, 48) * 2, radius * 2))) {
            if (mob != from && mob instanceof Enemy && !mob.getType().builtInRegistryHolder().is(DEAF) && mob instanceof PathfinderMob walker && free(walker) && walker.distanceToSqr(at) <= radius * radius && (SEARCHING.containsKey(walker) || SEARCHING.size() < OaConfig.mostSearching.get())) {
                SEARCHING.put(walker, new Heard(at, until));
            }
        }
    }

    private static boolean free(PathfinderMob mob) {
        return mob.isAlive() && !mob.isNoAi() && mob.getTarget() == null && !mob.isPassenger();
    }

    static void tick() {
        for (Iterator<Map.Entry<PathfinderMob, Heard>> all = SEARCHING.entrySet().iterator(); all.hasNext();) {
            Map.Entry<PathfinderMob, Heard> entry = all.next();
            PathfinderMob mob = entry.getKey();
            Vec3 at = entry.getValue().at();
            if (!free(mob) || mob.isRemoved() || mob.level().getGameTime() > entry.getValue().until() || mob.distanceToSqr(at) < 9) {
                all.remove();
            } else if ((mob.tickCount + mob.getId()) % 20 == 0) {
                walk(mob, at);
            }
        }
    }

    private static void walk(PathfinderMob mob, Vec3 at) {
        Vec3 to = mob.distanceToSqr(at) < 256 ? at : DefaultRandomPos.getPosTowards(mob, 16, 7, at, Math.PI / 4);
        if (to == null) {
            return;
        }
        if (mob.getBrain().hasMemoryValue(MemoryModuleType.WALK_TARGET) || mob.getBrain().checkMemory(MemoryModuleType.WALK_TARGET, net.minecraft.world.entity.ai.memory.MemoryStatus.REGISTERED)) {
            mob.getBrain().setMemory(MemoryModuleType.WALK_TARGET, new WalkTarget(to, 1, 2));
        } else {
            mob.getNavigation().moveTo(to.x, to.y, to.z, OaConfig.searchSpeed.get());
        }
    }
}
