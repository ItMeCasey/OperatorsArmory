package com.itmecasey.oa.fire;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.Grenade;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Smoke that hangs in the air, and what cannot be seen because of it or because of a flashbang. */
public final class Smokes {
    private static final int PUFF = 8;
    private static final double SIGHT = 64;

    private record Cloud(ServerLevel level, Vec3 middle, double radius, long until) {
    }

    private static final Map<Integer, Cloud> CLOUDS = new HashMap<>();
    /** Monsters that were flashed, and until when. */
    private static final Map<Mob, Long> DAZED = new HashMap<>();

    private Smokes() {
    }

    static void clear() {
        CLOUDS.clear();
        DAZED.clear();
    }

    /** One tick of a smoke that is lying there. False when it is empty and the cloud is gone. */
    static boolean pour(ServerLevel level, ThrownGrenade can, Grenade grenade, int ticks) {
        double radius = grenade.cloud((int) (ticks / OaConfig.smokeTime.get()));
        if (radius <= 0) {
            CLOUDS.remove(can.getId());
            return false;
        }
        Vec3 middle = can.position().add(0, radius * .35, 0);
        CLOUDS.put(can.getId(), new Cloud(level, middle, radius, level.getGameTime() + 2));
        if (ticks < grenade.duration() * OaConfig.smokeTime.get()) {
            if (ticks % PUFF == 0) {
                Effects.play(level, "smoke_cloud", middle, Map.of("color", grenade.color(), "radius", (float) radius));
            }
            if (ticks % 36 == 0) {
                level.playSound(null, can.getX(), can.getY(), can.getZ(), ModContent.sound(ticks == 0 ? "smoke" : "smoke_hiss"), SoundSource.PLAYERS, 1, 1);
            }
        }
        if (ticks == 0) {
            Blasts.told(level, can, grenade);
            Noise.heard(level, can.position(), grenade.noise() * OaConfig.noise.get());
        }
        return true;
    }

    /** Whether there is enough smoke between the two. */
    public static boolean between(ServerLevel level, Vec3 from, Vec3 to) {
        for (Cloud cloud : CLOUDS.values()) {
            if (cloud.level == level && Grenade.inside(from.x, from.y, from.z, to.x, to.y, to.z, cloud.middle.x, cloud.middle.y, cloud.middle.z, cloud.radius) >= Grenade.HIDES) {
                return true;
            }
        }
        return false;
    }

    /** Whether the monster cannot see it, for smoke or for a flash in its eyes. */
    public static boolean hidden(LivingEntity seen, Entity looker) {
        if (CLOUDS.isEmpty() && DAZED.isEmpty() || !(looker instanceof Mob mob) || !(looker.level() instanceof ServerLevel level)) {
            return false;
        }
        return DAZED.containsKey(mob) || OaConfig.smokeHides.get() && between(level, mob.getEyePosition(), seen.getEyePosition());
    }

    static void daze(Mob mob, int ticks) {
        DAZED.merge(mob, mob.level().getGameTime() + ticks, Math::max);
        forget(mob);
    }

    public static boolean dazed(Mob mob) {
        return DAZED.containsKey(mob);
    }

    static void tick() {
        for (Iterator<Map.Entry<Mob, Long>> all = DAZED.entrySet().iterator(); all.hasNext();) {
            Map.Entry<Mob, Long> entry = all.next();
            Mob mob = entry.getKey();
            if (mob.isRemoved() || !mob.isAlive() || mob.level().getGameTime() > entry.getValue()) {
                all.remove();
            } else {
                forget(mob);
                mob.getNavigation().stop();
            }
        }
        if (CLOUDS.isEmpty()) {
            return;
        }
        CLOUDS.values().removeIf(cloud -> cloud.level.getGameTime() > cloud.until);
        for (Cloud cloud : CLOUDS.values()) {
            if (OaConfig.smokeHides.get() && cloud.level.getGameTime() % 10 == 0) {
                for (Mob mob : cloud.level.getEntitiesOfClass(Mob.class, AABB.ofSize(cloud.middle, SIGHT * 2, SIGHT, SIGHT * 2))) {
                    LivingEntity target = mob.getTarget();
                    // right next to it, it still finds its way
                    if (target != null && mob.distanceToSqr(target) > 9 && between(cloud.level, mob.getEyePosition(), target.getEyePosition())) {
                        forget(mob);
                    }
                }
            }
        }
    }

    private static void forget(Mob mob) {
        mob.setTarget(null);
        if (mob.getBrain().hasMemoryValue(MemoryModuleType.ATTACK_TARGET)) {
            mob.getBrain().eraseMemory(MemoryModuleType.ATTACK_TARGET);
        }
    }
}
