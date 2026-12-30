package com.itmecasey.oa.fire;

import com.itmecasey.arceffects.api.ArcEffects;
import com.itmecasey.arceffects.api.ScreenEffects;
import com.itmecasey.barelycore.api.event.BarelyCorePermissions;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.api.Armory;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.Flight;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.range.TargetBlock;
import com.itmecasey.oa.script.ScriptEvents;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.damagesource.CombatRules;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.util.ARGB;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.boss.enderdragon.EnderDragonPart;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StainedGlassBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Every bullet in the air. They are not entities: each tick a bullet covers its stretch of the flight and stops at the first thing in it that it cannot get through. */
public final class Bullets {
    private static final int LIFE = 200;
    /** Longest stretch tested in one go, so that no bullet looks into a chunk that is not loaded. */
    private static final double STEP = 12;
    /** Slower than this it drops out of the air, in blocks a tick. */
    private static final double SPENT = 1.5;
    private static final double WATER = 40;
    private static final List<Bullet> FLYING = new ArrayList<>();

    /** Bullets from one shot, so that several pellets on one target sound like one hit. */
    static final class Volley {
        private long marked = Long.MIN_VALUE;
        private long landed = Long.MIN_VALUE;

        private boolean mark(long now) {
            boolean first = marked != now;
            marked = now;
            return first;
        }

        private boolean land(long now) {
            boolean first = landed != now;
            landed = now;
            return first;
        }
    }

    private static final class Bullet {
        final ServerLevel level;
        final LivingEntity owner;
        final String gun;
        final Round round;
        final Volley volley;
        Vec3 at;
        Vec3 going;
        double flown;
        int age;
        /** Who it has already cracked past. */
        final java.util.Set<java.util.UUID> passed = new java.util.HashSet<>();
        /** Armor levels it lost to what it went through. */
        double lost;

        Bullet(ServerLevel level, LivingEntity owner, String gun, Round round, Vec3 at, Vec3 going, Volley volley) {
            this.volley = volley;
            this.level = level;
            this.owner = owner;
            this.gun = gun;
            this.round = round;
            this.at = at;
            this.going = going;
        }
    }

    private static final List<EquipmentSlot> ARMOR = List.of(EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET);

    private Bullets() {
    }

    public static void clear() {
        FLYING.clear();
        Noise.clear();
        Smokes.clear();
    }

    /** The first stretch is flown at once, so a shot at something near lands in the tick it was fired. */
    public static void fire(ServerLevel level, LivingEntity owner, String gun, Round round, Vec3 from, Vec3 going) {
        fire(level, owner, gun, round, from, going, new Volley());
    }

    static void fire(ServerLevel level, LivingEntity owner, String gun, Round round, Vec3 from, Vec3 going, Volley volley) {
        Bullet bullet = new Bullet(level, owner, gun, round, from, going, volley);
        if (fly(bullet)) {
            FLYING.add(bullet);
        }
    }

    public static void tick() {
        FLYING.removeIf(bullet -> !fly(bullet));
        Noise.tick();
        Smokes.tick();
    }

    /** Tells whoever it went close by, once each. */
    private static void passing(Bullet b, Vec3 start) {
        if (!OaConfig.suppression.get()) {
            return;
        }
        Vec3 way = b.at.subtract(start);
        double length = way.lengthSqr();
        for (ServerPlayer player : b.level.players()) {
            if (player == b.owner || player.isSpectator() || length < 1e-6 || b.passed.contains(player.getUUID())) {
                continue;
            }
            Vec3 eye = player.getEyePosition();
            double along = Math.clamp(eye.subtract(start).dot(way) / length, 0, 1);
            Vec3 passAt = start.add(way.scale(along));
            double near = eye.distanceTo(passAt);
            // still coming is not yet past
            if (near < 2.5 && along < 1) {
                b.passed.add(player.getUUID());
                com.itmecasey.barelycore.api.network.BarelyCorePayloads.sendToPlayer(player,
                        new NearMissPayload((float) (1 - near / 2.5), passAt.x, passAt.y, passAt.z));
            }
        }
    }

    /** Moves the bullet by one tick. False when it is done. */
    private static boolean fly(Bullet b) {
        if (++b.age > LIFE || b.flown > OaConfig.bulletRange.get() || b.owner instanceof ServerPlayer player && player.isRemoved() && player.hasDisconnected()) {
            return false;
        }
        Vec3 start = b.at;
        double left = b.going.length();
        boolean flying = true;
        while (left > 1e-6 && flying) {
            double speed = b.going.length();
            double step = Math.min(Math.min(STEP, left), speed);
            Vec3 to = b.at.add(b.going.scale(step / speed));
            if (!loaded(b.level, b.at, to) || to.y < b.level.getMinY() - 64) {
                flying = false;
                break;
            }
            BlockHitResult block = b.level.clip(new ClipContext(b.at, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, b.owner));
            Vec3 end = block.getType() == HitResult.Type.MISS ? to : block.getLocation();
            EntityHitResult entity = first(b, end);
            double went = b.at.distanceTo(entity != null ? entity.getLocation() : end);
            boolean wet = b.level.getFluidState(BlockPos.containing(end)).is(FluidTags.WATER);
            double drag = (OaConfig.drag.get() ? b.round.drag() * OaConfig.dragStrength.get() : 0) + (wet ? b.round.drag() * WATER * OaConfig.waterDrag.get() : 0);
            double now = Flight.slowed(speed, drag, went);
            // drag works against the air, and the air moves: what the bullet lags behind, it drifts
            Vec3 air = Wind.at(b.level).scale(1.0 / 20);
            double keeps = now / speed;
            b.going = b.going.scale(keeps).add(air.x * (1 - keeps), 0, air.z * (1 - keeps));
            now = b.going.length();
            b.flown += went;
            b.at = entity != null ? entity.getLocation() : end;
            left -= step;
            if (entity != null) {
                hit(b, entity.getEntity(), entity.getLocation(), now * 20);
                flying = false;
            } else if (block.getType() != HitResult.Type.MISS) {
                land(b, block, now * 20);
                double behind = through(b, block, now * 20);
                flying = behind >= 0;
                // the way through the block is part of this tick's stretch
                left += step - went - Math.max(0, behind);
            }
        }
        passing(b, start);
        if (b.round.tracer() >= 0 && start.distanceToSqr(b.at) > 4) {
            // the first stretch starts a little ahead, or it would be drawn across the shooter's own eye
            Vec3 from = b.age == 1 ? start.add(b.going.normalize().scale(1.8)).add(0, -.12, 0) : start;
            ArcEffects.beam("straight", "plasma").from(com.itmecasey.arceffects.api.Anchor.at(from)).at(b.at).color(b.round.tracer()).width(.3F).life(3).silent().play(b.level);
        }
        if (OaConfig.drop.get()) {
            b.going = b.going.add(0, -Flight.GRAVITY * OaConfig.dropStrength.get(), 0);
        }
        return flying && b.going.length() > SPENT;
    }

    private static boolean isGlass(BlockState state, ServerLevel level, BlockPos pos) {
        return state.is(BlockTags.IMPERMEABLE)
                || state.is(Blocks.GLASS)
                || state.is(Blocks.GLASS_PANE)
                || state.is(Blocks.TINTED_GLASS)
                || state.getBlock() instanceof StainedGlassBlock
                || state.getBlock() instanceof IronBarsBlock && state.getSoundType(level, pos, null) == SoundType.GLASS;
    }

    /** Takes the bullet through the block it hit. How far that was, or -1 when it stays in it. */
    private static double through(Bullet b, BlockHitResult hit, double metersPerSecond) {
        BlockPos pos = hit.getBlockPos();
        BlockState state = b.level.getBlockState(pos);
        boolean glass = isGlass(state, b.level, pos);
        boolean fragile = glass || state.is(ModContent.FRAGILE);
        Flight.Cover cover = !OaConfig.through.get() ? null : fragile ? Flight.Cover.BRITTLE : state.is(ModContent.SOFT_COVER) ? Flight.Cover.SOFT
                : state.is(ModContent.WOOD_COVER) ? Flight.Cover.WOOD : state.is(ModContent.METAL_COVER) ? Flight.Cover.METAL : null;
        if (cover == Flight.Cover.BRITTLE || !OaConfig.through.get() && fragile) {
            shatter(b, pos);
        }
        if (cover == null) {
            return -1;
        }
        // from behind the block back to where the bullet went in
        Vec3 way = b.going.normalize();
        BlockHitResult back = state.getCollisionShape(b.level, pos).clip(b.at.add(way.scale(3)), b.at, pos);
        double deep = back == null ? 0 : back.getLocation().distanceTo(b.at);
        if (glass) {
            // bullets pass cleanly through shattering glass with only a light velocity loss
            double pass = Math.max(0.05, deep);
            b.lost += cover.cost(pass) * 0.25;
            b.going = b.going.scale(0.95);
            b.at = b.at.add(way.scale(pass + 1e-3));
            b.flown += pass;
            return pass + 1e-3;
        }
        double cost = cover.cost(deep);
        double share = Flight.through(pierce(b, metersPerSecond), cost);
        if (share <= 0) {
            return -1;
        }
        b.lost += cost;
        b.going = b.going.scale(share);
        b.at = b.at.add(way.scale(deep + 1e-3));
        b.flown += deep;
        return deep + 1e-3;
    }

    private static void shatter(Bullet b, BlockPos pos) {
        if (OaConfig.shatter.get() && (b.owner instanceof Player player ? BarelyCorePermissions.mayBreak(player, pos) : b.level.getGameRules().get(GameRules.MOB_GRIEFING))) {
            b.level.destroyBlock(pos, false, b.owner);
        }
    }

    /** The armor level that just stops the bullet now. */
    private static double pierce(Bullet b, double metersPerSecond) {
        return Math.max(0, Flight.pierce(b.round, metersPerSecond) - b.lost);
    }

    private static boolean canHit(Bullet b, Entity e) {
        return e != b.owner && e.isPickable() && e.isAlive() && !e.isSpectator() && e.getRootVehicle() != b.owner.getRootVehicle() && !(e instanceof Player player && b.owner instanceof Player shooter && !shooter.canHarmPlayer(player));
    }

    /** Where the bullet passes the middle of the body decides, not where it touches the box around it. */
    static boolean isHead(LivingEntity body, Vec3 hit, Vec3 going) {
        return middle(body, hit, going).y >= body.getEyeHeight() - .14 * body.getBbHeight() && body.getEyeHeight() > body.getBbHeight() * .5;
    }

    /** The point of the bullet's way that is nearest to the middle of the body, from its feet. */
    private static Vec3 middle(LivingEntity body, Vec3 hit, Vec3 going) {
        double lean = lean(body);
        if (lean != 0) {
            // as if the body stood straight
            hit = hit.subtract(Stances.right((Player) body).scale(lean * (hit.y - body.getY() > body.getBbHeight() / 2 ? .8 : .25)));
        }
        double flat = going.x * going.x + going.z * going.z;
        double on = flat < 1e-9 ? 0 : Math.clamp(((body.getX() - hit.x) * going.x + (body.getZ() - hit.z) * going.z) / flat, 0, body.getBbWidth() / Math.sqrt(flat));
        return hit.add(going.scale(on)).subtract(body.position());
    }

    /** The place on the body the bullet hits, from its height and the side it comes from. */
    static Armor.Zone zone(LivingEntity body, Vec3 hit, Vec3 going) {
        Vec3 at = middle(body, hit, going);
        double turn = Math.toRadians(body.yBodyRot);
        double x = -Math.sin(turn);
        double z = Math.cos(turn);
        double flat = Math.max(1e-9, going.horizontalDistance());
        return Armor.zone(isHead(body, hit, going), at.y / body.getEyeHeight(), (going.x * x + going.z * z) / flat, (at.x * z - at.z * x) / (body.getBbWidth() / 2));
    }

    private static void hit(Bullet b, Entity target, Vec3 at, double metersPerSecond) {
        LivingEntity body = target instanceof LivingEntity living ? living : target instanceof EnderDragonPart part ? part.parentMob : null;
        boolean head = target instanceof LivingEntity living && isHead(living, at, b.going);
        double damage = Flight.damage(b.round, metersPerSecond) * OaConfig.damage.get() * (head ? OaConfig.headshot.get() : 1);
        DamageSource source = new DamageSource(b.level.registryAccess().lookupOrThrow(Registries.DAMAGE_TYPE).getOrThrow(ModContent.BULLET), b.owner);
        float dealt = (float) damage;
        Armor.Zone zone = body == null ? null : zone(body, at, b.going);
        Worn.Hit armor = body == null ? null : Worn.hit(body, zone, pierce(b, metersPerSecond), damage);
        double normal = body == null ? 0 : body.getArmorValue() - Worn.points(body);
        if (armor != null) {
            dealt *= (float) armor.outcome().share();
        } else if (normal > 0) {
            float open = 1 - b.round.penetration();
            dealt = CombatRules.getDamageAfterAbsorb(body, dealt, source, (float) normal * open, (float) body.getAttributeValue(Attributes.ARMOR_TOUGHNESS) * open);
        }
        boolean alive = body == null || body.isAlive();
        float before = body == null ? 0 : body.getHealth() + body.getAbsorptionAmount();
        boolean blocking = body != null && body.isBlocking();
        ScreenEffects.Surface surface = armor == null ? surface(body) : armor.cover() == null ? ScreenEffects.Surface.FLESH : ScreenEffects.Surface.METAL;
        // damage events can ask what is hitting; a hit can cause another, so what was there comes back
        Armory.Hit outer = Armory.dealing(body == null ? null : new Armory.Hit(body, b.owner, zone.name().toLowerCase(Locale.ROOT), armor == null || !armor.outcome().stopped(),
                armor == null || armor.cover() == null ? "" : armor.cover().part().id(), dealt, b.gun, b.round.id(), at));
        boolean hurt;
        try {
            hurt = target.hurtServer(b.level, source, dealt);
        } finally {
            Armory.dealing(outer);
        }
        if (!hurt) {
            if (blocking) {
                marker(b, 0xFFFFFF, ScreenEffects.Surface.SHIELD);
            }
            return;
        }
        if (armor != null) {
            boolean broken = armor.wear();
            if (armor.cover() != null) {
                armor(b, "armor_hit", target, armor, at, dealt, head);
                if (broken) {
                    armor(b, "plate_broken", target, armor, at, dealt, head);
                }
            }
        } else if (body != null) {
            for (EquipmentSlot slot : ARMOR) {
                ItemStack worn = body.getItemBySlot(slot);
                var equippable = worn.get(DataComponents.EQUIPPABLE);
                if (equippable != null && equippable.damageOnHurt() && worn.isDamageableItem()) {
                    int wear = (int) (damage / 4);
                    // a pellet is too small to wear armor every time
                    if (wear > 0 || b.round.pellets() == 1 || b.level.getRandom().nextFloat() < damage / 4) {
                        worn.hurtAndBreak(Math.max(1, wear), body, slot);
                    }
                }
            }
        }
        boolean killed = alive && body != null && !body.isAlive();
        boolean first = b.volley.mark(b.level.getGameTime());
        if (first) {
            b.level.playSound(null, at.x, at.y, at.z, ModContent.sound(armor == null || armor.cover() == null ? "hit" : armor.outcome().stopped() ? "armor_stop" : "armor_pierce"), SoundSource.PLAYERS, .8F, .95F + b.level.getRandom().nextFloat() * .1F);
        }
        if (first || killed) {
            marker(b, killed ? 0xD0463C : head ? 0xFFC040 : 0xFFFFFF, surface);
        }
        double took = body == null ? dealt : Math.max(0, before - Math.max(0, body.getHealth() + body.getAbsorptionAmount()));
        struck(b, "hit", target, body, zone, armor, at, took, head);
        if (body != null) {
            Armory.tell(new Armory.Hit(body, b.owner, zone.name().toLowerCase(Locale.ROOT), armor == null || !armor.outcome().stopped(), armor == null || armor.cover() == null ? "" : armor.cover().part().id(),
                    took, b.gun, b.round.id(), at));
        }
        if (killed) {
            struck(b, "kill", target, body, zone, armor, at, took, head);
        }
    }

    private static void marker(Bullet b, int color, ScreenEffects.Surface surface) {
        if (b.owner instanceof ServerPlayer player) {
            ScreenEffects.hitMarker(player, color, surface);
        }
    }

    /** What the hit marker sounds like. Armor points do not say: zombies have some without wearing any. */
    public static ScreenEffects.Surface surface(@Nullable LivingEntity body) {
        ScreenEffects.Surface surface = ScreenEffects.Surface.FLESH;
        for (EquipmentSlot slot : ARMOR) {
            ItemStack worn = body == null ? ItemStack.EMPTY : body.getItemBySlot(slot);
            var equippable = worn.get(DataComponents.EQUIPPABLE);
            if (equippable != null && worn.has(DataComponents.MAX_DAMAGE)) {
                if (!equippable.equipSound().equals(SoundEvents.ARMOR_EQUIP_LEATHER)) {
                    return ScreenEffects.Surface.METAL;
                }
                surface = ScreenEffects.Surface.CLOTH;
            }
        }
        return surface;
    }

    private static void script(Bullet b, String event, Entity target, Vec3 at, double damage, boolean head) {
        if (ScriptEvents.heard(event)) {
            ScriptEvents.fire(new ScriptEvents.Event(event, Shooters.name(b.owner), b.level.dimension().identifier().toString(), at.x, at.y, at.z, b.gun, b.round.id(),
                    BuiltInRegistries.ENTITY_TYPE.getKey(target.getType()).toString(), damage, b.flown, head));
        }
    }

    private static void armor(Bullet b, String event, Entity target, Worn.Hit hit, Vec3 at, double damage, boolean head) {
        if (ScriptEvents.heard(event)) {
            ScriptEvents.fire(new ScriptEvents.Event(event, Shooters.name(b.owner), b.level.dimension().identifier().toString(), at.x, at.y, at.z, b.gun, b.round.id(),
                    BuiltInRegistries.ENTITY_TYPE.getKey(target.getType()).toString(), damage, b.flown, head, hit.cover().part().id(), hit.zone().name().toLowerCase(Locale.ROOT), hit.cover().level(), hit.outcome().stopped()));
        }
    }

    private static void struck(Bullet b, String event, Entity target, @Nullable LivingEntity body, Armor.@Nullable Zone zone, Worn.@Nullable Hit hit, Vec3 at, double damage, boolean head) {
        if (ScriptEvents.heard(event)) {
            Armor.Cover cover = hit == null ? null : hit.cover();
            ScriptEvents.fire(new ScriptEvents.Event(event, name(b.owner), b.level.dimension().identifier().toString(), at.x, at.y, at.z, b.gun, b.round.id(),
                    BuiltInRegistries.ENTITY_TYPE.getKey(target.getType()).toString(), damage, b.flown, head, cover == null ? "" : cover.part().id(), zone == null ? "" : zone.name().toLowerCase(Locale.ROOT),
                    cover == null ? 0 : cover.level(), hit != null && hit.outcome().stopped(), name(body)));
        }
    }

    /** Empty for everybody who is not a player. */
    private static String name(@Nullable LivingEntity body) {
        return body instanceof Player player ? player.getGameProfile().name() : "";
    }

    /** A stretch is shorter than a chunk, so these four are all it can touch. */
    private static boolean loaded(ServerLevel level, Vec3 from, Vec3 to) {
        int x0 = Mth.floor(from.x) >> 4;
        int z0 = Mth.floor(from.z) >> 4;
        int x1 = Mth.floor(to.x) >> 4;
        int z1 = Mth.floor(to.z) >> 4;
        return ready(level, x0, z0) && ready(level, x1, z1) && ready(level, x0, z1) && ready(level, x1, z0);
    }

    /** hasChunk is also true for a chunk that is still being made, and reading that one waits for it. */
    private static boolean ready(ServerLevel level, int x, int z) {
        return level.getChunkSource().getChunkNow(x, z) != null;
    }

    /** The first thing in the way, in the bullet's own dimension: its shooter may have left it. */
    private static @Nullable EntityHitResult first(Bullet b, Vec3 end) {
        EntityHitResult found = null;
        double nearest = Double.MAX_VALUE;
        for (Entity entity : b.level.getEntities(b.owner, new AABB(b.at, end).inflate(1), e -> canHit(b, e))) {
            AABB box = entity.getBoundingBox().inflate(entity.getPickRadius());
            double lean = lean(entity);
            Vec3 at;
            if (lean == 0) {
                at = inside(box, b.at, end);
            } else {
                // legs stay, and the rest goes to the side
                Vec3 side = Stances.right((Player) entity).scale(lean);
                double half = box.minY + box.getYsize() / 2;
                Vec3 low = inside(new AABB(box.minX, box.minY, box.minZ, box.maxX, half, box.maxZ).move(side.scale(.25)), b.at, end);
                Vec3 high = inside(new AABB(box.minX, half, box.minZ, box.maxX, box.maxY, box.maxZ).move(side.scale(.8)), b.at, end);
                at = low == null || high != null && high.distanceToSqr(b.at) < low.distanceToSqr(b.at) ? high : low;
            }
            if (at != null && at.distanceToSqr(b.at) < nearest) {
                nearest = at.distanceToSqr(b.at);
                found = new EntityHitResult(entity, at);
            }
        }
        return found;
    }

    private static @Nullable Vec3 inside(AABB box, Vec3 from, Vec3 to) {
        return box.contains(from) ? from : box.clip(from, to).orElse(null);
    }

    /** How far to the right the head of somebody who leans is. */
    private static double lean(Entity entity) {
        return entity instanceof ServerPlayer player ? Shooters.shift(player) : 0;
    }

    private static void land(Bullet b, BlockHitResult hit, double metersPerSecond) {
        BlockState state = b.level.getBlockState(hit.getBlockPos());
        Vec3 at = hit.getLocation();
        if (state.getBlock() instanceof TargetBlock target) {
            TargetBlock.Hit marked = target.hit(b.level, hit.getBlockPos(), state, at, Flight.damage(b.round, metersPerSecond) * OaConfig.damage.get(), OaConfig.headshot.get(), b.flown);
            if (marked != null && ScriptEvents.heard("target_hit")) {
                ScriptEvents.fire(new ScriptEvents.Event("target_hit", Shooters.name(b.owner), b.level.dimension().identifier().toString(), at.x, at.y, at.z, b.gun, b.round.id(),
                        BuiltInRegistries.BLOCK.getKey(target).toString(), marked.damage(), b.flown, marked.head(), "", marked.zone() == null ? "" : marked.zone().name().toLowerCase(Locale.ROOT), 0, false));
            }
        }
        Vec3 out = Vec3.atLowerCornerOf(hit.getDirection().getUnitVec3i());
        if (isGlass(state, b.level, hit.getBlockPos())) {
            b.level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), true, false, at.x + out.x * .15, at.y + out.y * .15, at.z + out.z * .15, 10, .06, .06, .06, .12);
            if (b.volley.land(b.level.getGameTime())) {
                b.level.gameEvent(b.owner, GameEvent.PROJECTILE_LAND, at);
            }
            return;
        }
        b.level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), true, false, at.x + out.x * .15, at.y + out.y * .15, at.z + out.z * .15, 7, .03, .03, .03, .06);
        int color = state.getMapColor(b.level, hit.getBlockPos()).col;
        Effects.play(b.level, "bullet_dust", at.add(out.scale(.2)), color == 0 ? Map.of() : Map.of("color", ARGB.srgbLerp(.45F, color, 0xFFFFFF) & 0xFFFFFF));
        if (state.requiresCorrectToolForDrops()) {
            // stone and metal
            Effects.play(b.level, "bullet_sparks", at.add(out.scale(.08)));
        }
        if (b.volley.land(b.level.getGameTime())) {
            SoundType sound = state.getSoundType(b.level, hit.getBlockPos(), b.owner);
            b.level.playSound(null, at.x, at.y, at.z, sound.getHitSound(), SoundSource.BLOCKS, 1, sound.getPitch() * 1.3F);
            b.level.gameEvent(b.owner, GameEvent.PROJECTILE_LAND, at);
        }
    }
}
