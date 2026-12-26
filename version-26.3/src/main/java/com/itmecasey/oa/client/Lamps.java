package com.itmecasey.oa.client;

import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.api.client.WorldLights;
import com.itmecasey.oa.api.client.WorldLights.Light;
import com.itmecasey.oa.fire.ThrownGrenade;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.NightGear;
import com.itmecasey.oa.item.Rounds;
import it.unimi.dsi.fastutil.longs.Long2ByteOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;

/**
 * Flashlights, headlamps and flares that light the world. Rays go out of each and stop at walls; the cells they pass get a light level
 * that only the picture knows about, and the chunk pieces around a change are drawn again.
 */
public final class Lamps {
    private static final double NEAR = 64;
    /** How wide a flashlight's cone is: half its angle, as a slope. */
    private static final double SPREAD = .36;
    private static final double GOLDEN = Math.PI * (3 - Math.sqrt(5));
    private static final double MOVE_SQR = 0.3 * 0.3;
    private static final double TURN_DOT = 0.996;
    /** Replaced as a whole, so the threads that draw chunks can read it at any time. */
    private static volatile Long2ByteOpenHashMap lit = new Long2ByteOpenHashMap();
    private static ClientLevel where;
    private static List<Light> before = List.of();
    private static int ticks;

    private Lamps() {
    }

    /** The light level a lamp gives this place, 0 for none. */
    public static int at(BlockPos pos) {
        Long2ByteOpenHashMap now = lit;
        return now.isEmpty() ? 0 : now.get(pos.asLong());
    }

    static void tick(Minecraft minecraft) {
        ClientLevel level = minecraft.level;
        if (level != where || minecraft.player == null) {
            where = level;
            before = List.of();
            lit = new Long2ByteOpenHashMap();
            return;
        }
        // every other tick is smooth enough and half the work
        if (level == null || ++ticks % 2 != 0) {
            return;
        }
        List<Light> lights = find(level, minecraft.player.getEyePosition());
        // walls change too, so look again every second even if nothing moved
        if (same(lights, before) && ticks % 20 != 0) {
            return;
        }
        before = lights;
        Long2ByteOpenHashMap now = new Long2ByteOpenHashMap();
        for (int i = 0; i < lights.size(); i++) {
            cast(level, minecraft.player, lights.get(i), i < 3 ? 1 : .4, now);
        }
        Long2ByteOpenHashMap old = lit;
        lit = now;
        redraw(level, old, now);
    }

    private static boolean same(List<Light> a, List<Light> b) {
        if (a.size() != b.size()) {
            return false;
        }
        for (int i = 0; i < a.size(); i++) {
            Light x = a.get(i);
            Light y = b.get(i);
            if (x.infrared() != y.infrared() || Math.abs(x.range() - y.range()) > 0.01F || x.from().distanceToSqr(y.from()) > MOVE_SQR) {
                return false;
            }
            if ((x.way() == null) != (y.way() == null)) {
                return false;
            }
            if (x.way() != null) {
                double lx = x.way().lengthSqr();
                double ly = y.way().lengthSqr();
                if (lx == 0 || ly == 0 ? lx != ly : x.way().dot(y.way()) <= TURN_DOT * Math.sqrt(lx * ly)) {
                    return false;
                }
            }
        }
        return true;
    }

    private static List<Light> find(ClientLevel level, Vec3 eye) {
        boolean infrared = Night.sees();
        List<Light> lights = new ArrayList<>();
        for (Entity entity : level.entitiesForRendering()) {
            if (entity.distanceToSqr(eye) > NEAR * NEAR || entity.isSpectator()) {
                continue;
            }
            if (entity instanceof LivingEntity body && body.isAlive()) {
                held(body, lights);
                worn(body, lights);
            } else if (entity instanceof ThrownGrenade flare) {
                Grenade grenade = Grenade.of(Rounds.id(flare.getItem()));
                if (grenade != null && grenade.kind() == Grenade.Kind.FLARE && flare.tickCount >= grenade.fuse()) {
                    lights.add(new Light(flare.position().add(0, .3, 0), null, grenade.radius(), grenade.color() == 0xFFFFFF));
                }
            }
            for (var source : WorldLights.sources()) {
                Light light = source.apply(entity);
                if (light != null) {
                    lights.add(light);
                }
            }
        }
        lights.removeIf(light -> light.infrared() && !infrared);
        lights.sort(Comparator.comparingDouble(light -> light.from().distanceToSqr(eye)));
        if (!OaConfig.worldLights.get()) {
            return List.of();
        }
        return lights.size() > OaConfig.mostLights.get() ? new ArrayList<>(lights.subList(0, OaConfig.mostLights.get())) : lights;
    }

    private static void held(LivingEntity body, List<Light> lights) {
        for (InteractionHand hand : InteractionHand.values()) {
            ItemStack gun = body.getItemInHand(hand);
            if (GunItem.isGun(gun) && GunItem.state(gun).lamp()) {
                PartTree tree = GunItem.tree(gun);
                if (has(tree, false)) {
                    lights.add(new Light(body.getEyePosition(), body.getViewVector(1), OaConfig.beamLength.get(), false));
                }
                if (has(tree, true)) {
                    lights.add(new Light(body.getEyePosition(), body.getViewVector(1), OaConfig.beamLength.get(), true));
                }
            }
        }
    }

    /** Whether there is a white light, or an infrared flood light, on the gun. */
    private static boolean has(PartTree tree, boolean infrared) {
        GunPart part = GunParts.known(tree.part());
        boolean here = part != null && (infrared ? part.beam() != null && (part.beam().color() & 0xFFFFFF) == NightGear.IR_FLOOD : part.has("light"));
        return here || tree.parts().values().stream().anyMatch(child -> has(child, infrared));
    }

    private static void worn(LivingEntity body, List<Light> lights) {
        for (EquipmentSlot slot : ArmorItem.SLOTS) {
            if (body.getItemBySlot(slot).getOrDefault(ModContent.HEADLAMP, false) && com.itmecasey.oa.fire.Gear.wears(body, "headlamp")) {
                lights.add(new Light(body.getEyePosition(), body.getViewVector(1), OaConfig.beamLength.get(), false));
                return;
            }
        }
    }

    private static void cast(ClientLevel level, Entity viewer, Light light, double share, Long2ByteOpenHashMap into) {
        boolean around = light.way() == null;
        int rays = (int) ((around ? 240 : 160) * share);
        Vec3 way = around ? null : light.way().normalize();
        Vec3 side = around ? null : (Math.abs(way.y) > .99 ? new Vec3(1, 0, 0) : new Vec3(0, 1, 0)).cross(way).normalize();
        Vec3 up = around ? null : way.cross(side);
        BlockPos.MutableBlockPos cell = new BlockPos.MutableBlockPos();
        for (int i = 0; i < rays; i++) {
            Vec3 ray;
            if (around) {
                double y = 1 - 2 * (i + .5) / rays;
                double flat = Math.sqrt(1 - y * y);
                ray = new Vec3(Math.cos(i * GOLDEN) * flat, y, Math.sin(i * GOLDEN) * flat);
            } else {
                double off = Math.sqrt((i + .5) / rays) * SPREAD;
                ray = way.add(side.scale(Math.cos(i * GOLDEN) * off)).add(up.scale(Math.sin(i * GOLDEN) * off)).normalize();
            }
            HitResult hit = level.clip(new ClipContext(light.from(), light.from().add(ray.scale(light.range())), ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, CollisionContext.empty()));
            // just short of the wall: the cell whose light the wall's face shows
            double far = hit.getType() == HitResult.Type.MISS ? light.range() : hit.getLocation().distanceTo(light.from()) - .05;
            for (double t = Math.min(.5, far); ; t = Math.min(far, t + .9)) {
                cell.set(Mth.floor(light.from().x + ray.x * t), Mth.floor(light.from().y + ray.y * t), Mth.floor(light.from().z + ray.z * t));
                byte bright = (byte) Mth.clamp((int) Math.round(15 - (around ? 13 : 8) * t / light.range()), 1, 15);
                long key = cell.asLong();
                if (bright > into.get(key)) {
                    into.put(key, bright);
                }
                if (t >= far) {
                    break;
                }
            }
        }
    }

    private static void redraw(ClientLevel level, Long2ByteOpenHashMap old, Long2ByteOpenHashMap now) {
        LongOpenHashSet sections = new LongOpenHashSet();
        changed(old, now, sections);
        changed(now, old, sections);
        for (long key : sections) {
            int x = SectionPos.x(key);
            int y = SectionPos.y(key);
            int z = SectionPos.z(key);
            level.setSectionRangeDirty(x, y, z, x, y, z);
        }
    }

    /** The sections with a face that shows a cell whose level differs. */
    private static void changed(Long2ByteOpenHashMap from, Long2ByteOpenHashMap to, LongOpenHashSet sections) {
        for (var entry : from.long2ByteEntrySet()) {
            long key = entry.getLongKey();
            byte a = entry.getByteValue();
            byte b = to.get(key);
            if (a != b && (a == 0 || b == 0 || Math.abs(a - b) >= 2)) {
                int x = BlockPos.getX(key);
                int y = BlockPos.getY(key);
                int z = BlockPos.getZ(key);
                for (int i = 0; i < 8; i++) {
                    sections.add(SectionPos.asLong(SectionPos.blockToSectionCoord(x + (i % 2 * 2 - 1)), SectionPos.blockToSectionCoord(y + (i / 2 % 2 * 2 - 1)),
                            SectionPos.blockToSectionCoord(z + (i / 4 * 2 - 1))));
                }
            }
        }
    }
}
