package com.itmecasey.oa.fire;

import com.itmecasey.arceffects.api.ScreenEffects;
import com.itmecasey.barelycore.api.event.BarelyCorePermissions;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.Melee;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.script.ScriptEvents;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.WeakHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.CombatRules;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.boss.enderdragon.EnderDragonPart;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.SwingAnimation;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Everybody who has a melee weapon wound up, heavy hits, and hits with the butt of a gun. */
public final class Strikers {
    /** Ticks after a stun before the same one can be stunned again. */
    private static final int STEADY = 60;
    /** Slashes heard closer together than this are not from clicking. */
    private static final int BETWEEN = 3;
    /** What a heavy hit takes out of the arms, for every tick it is wound up. */
    private static final float TIRES = .014F;
    private static final float BUTT_TIRES = .12F;
    private static final double PRY_NOISE = 12;
    private static final double BREAK_NOISE = 32;

    private static final class Striker {
        boolean letGo;
        int slot;
        long raised;
    }

    private static final Map<UUID, Striker> ALL = new HashMap<>();
    private static final Map<UUID, Long> NEXT = new HashMap<>();
    private static final Map<UUID, Long> SLASHED = new HashMap<>();
    /** The game's own sounds of a quick hit that did something. */
    private static final Set<SoundEvent> QUICK = Set.of(SoundEvents.PLAYER_ATTACK_WEAK, SoundEvents.PLAYER_ATTACK_STRONG, SoundEvents.PLAYER_ATTACK_CRIT, SoundEvents.PLAYER_ATTACK_SWEEP);
    /** Until when each cannot be stunned again. */
    private static final Map<LivingEntity, Long> STUNNED = new WeakHashMap<>();

    private Strikers() {
    }

    public static void clear() {
        ALL.clear();
        NEXT.clear();
        SLASHED.clear();
        STUNNED.clear();
    }

    public static void leave(ServerPlayer player) {
        lower(player);
        NEXT.remove(player.getUUID());
        SLASHED.remove(player.getUUID());
    }

    public static boolean raised(ServerPlayer player) {
        return ALL.containsKey(player.getUUID());
    }

    public static void input(SwingPayload input, ServerPlayer player) {
        if (input.act() < 0 || input.act() >= SwingPayload.Act.values().length) {
            return;
        }
        Striker striker = ALL.get(player.getUUID());
        switch (SwingPayload.Act.values()[input.act()]) {
            case RAISE -> {
                if (striker == null && usable(player) && held(player) != null && player.level().getGameTime() >= NEXT.getOrDefault(player.getUUID(), 0L)) {
                    striker = new Striker();
                    striker.slot = player.getInventory().getSelectedSlot();
                    striker.raised = player.level().getGameTime();
                    ALL.put(player.getUUID(), striker);
                    player.getMainHandItem().set(ModContent.RAISED, true);
                }
            }
            case STRIKE -> {
                if (striker != null) {
                    striker.letGo = true;
                }
            }
            case LOWER -> lower(player);
            case SLASH -> {
                long now = player.level().getGameTime();
                Melee melee = held(player);
                if (striker == null && usable(player) && melee != null && melee.knife() && now >= SLASHED.getOrDefault(player.getUUID(), 0L)) {
                    SLASHED.put(player.getUUID(), now + BETWEEN);
                    // the player heard it already
                    player.level().playSound(player, player.getX(), player.getY(), player.getZ(), ModContent.sound("slash"), SoundSource.PLAYERS, .7F, .95F + player.getRandom().nextFloat() * .1F);
                }
            }
        }
    }

    /** What is heard in place of one of the game's own sounds: a quick hit with a knife cuts. Null for nothing at all. */
    public static @Nullable SoundEvent heard(Level level, Vec3 at, SoundEvent sound) {
        boolean push = sound == SoundEvents.PLAYER_ATTACK_KNOCKBACK;
        if (!push && !QUICK.contains(sound)) {
            return sound;
        }
        // the game plays them exactly where the one who hits stands
        for (Player player : level.players()) {
            if (player.position().equals(at)) {
                Melee melee = Melee.of(Rounds.id(player.getMainHandItem()));
                if (melee != null && melee.knife()) {
                    // this one comes on top of the others
                    return push ? null : ModContent.sound("cut");
                }
            }
        }
        return sound;
    }

    private static @Nullable Melee held(ServerPlayer player) {
        return Melee.of(Rounds.id(player.getMainHandItem()));
    }

    private static boolean usable(ServerPlayer player) {
        return player.isAlive() && !player.isSpectator() && !player.isSleeping();
    }

    private static void lower(ServerPlayer player) {
        if (ALL.remove(player.getUUID()) == null) {
            return;
        }
        Inventory inventory = player.getInventory();
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            inventory.getItem(i).remove(ModContent.RAISED);
        }
        player.containerMenu.getCarried().remove(ModContent.RAISED);
    }

    public static void tick(MinecraftServer server) {
        if (!ALL.isEmpty()) {
            server.getPlayerList().getPlayers().forEach(Strikers::tick);
        }
    }

    public static void tick(ServerPlayer player) {
        Striker striker = ALL.get(player.getUUID());
        if (striker != null) {
            Melee melee = held(player);
            if (melee == null || !usable(player) || player.getInventory().getSelectedSlot() != striker.slot || !player.getMainHandItem().has(ModContent.RAISED)) {
                lower(player);
            } else if (striker.letGo && player.level().getGameTime() - striker.raised >= melee.heavy().windup()) {
                strike(player, melee);
            }
        }
    }

    private static void strike(ServerPlayer player, Melee melee) {
        lower(player);
        ItemStack weapon = player.getMainHandItem();
        Melee.Heavy heavy = melee.heavy();
        NEXT.put(player.getUUID(), player.level().getGameTime() + melee.recovery());
        player.swing(InteractionHand.MAIN_HAND, SwingAnimation.DEFAULT, false);
        // a quick hit right after it would be a free one
        player.resetAttackStrengthTicker();
        float strength = Exertion.strike(player, heavy.windup() * TIRES);
        sound(player, player.position(), heavy.windup() > 10 ? "swing_heavy" : "swing", .8F);
        BlockHitResult block = block(player, heavy.reach());
        Entity target = target(player, heavy.reach(), block);
        if (target != null) {
            if (land(player, target, heavy, heavy.damage(behind(player, target)) * strength, heavy.blow() == Melee.Blow.STAB ? "stab" : melee.tool() != Melee.Tool.NONE ? "chop" : "blunt", "", melee.id())) {
                weapon.hurtAndBreak(2, player, InteractionHand.MAIN_HAND);
            }
        } else if (block.getType() == HitResult.Type.BLOCK && breach(player, heavy.doors(), block.getBlockPos())) {
            weapon.hurtAndBreak(2, player, InteractionHand.MAIN_HAND);
        }
    }

    /** The gun in the player's hands is pushed into whatever is in front of them. */
    static void butt(ServerPlayer player, PartTree gun, GunStats stats) {
        player.swing(InteractionHand.MAIN_HAND, SwingAnimation.DEFAULT, false);
        float strength = Exertion.strike(player, BUTT_TIRES);
        Entity target = target(player, Melee.BUTT.reach(), block(player, Melee.BUTT.reach()));
        if (target != null) {
            land(player, target, Melee.BUTT, Melee.butt(stats.weight()) * strength, "butt", gun.part(), "");
        }
    }

    private static BlockHitResult block(ServerPlayer player, double reach) {
        Vec3 eye = player.getEyePosition();
        return player.level().clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(reach)), ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, player));
    }

    /** The nearest in reach that no block is in front of. */
    private static @Nullable Entity target(ServerPlayer player, double reach, BlockHitResult block) {
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getLookAngle().scale(reach);
        double most = block.getType() == HitResult.Type.MISS ? reach * reach : block.getLocation().distanceToSqr(eye);
        EntityHitResult hit = ProjectileUtil.getEntityHitResult(player, eye, eye.add(look), player.getBoundingBox().expandTowards(look).inflate(1), e -> e.isPickable() && e.isAlive() && !e.isSpectator()
                && !(e instanceof Player other && !player.canHarmPlayer(other)), most);
        return hit == null || !hit.getEntity().isAttackable() || hit.getEntity().skipAttackInteraction(player) ? null : hit.getEntity();
    }

    private static boolean behind(ServerPlayer player, Entity target) {
        Vec3 look = Vec3.directionFromRotation(0, target instanceof LivingEntity body ? body.getYHeadRot() : target.getYRot());
        return Melee.behind(look.x, look.z, player.getX() - target.getX(), player.getZ() - target.getZ());
    }

    private static boolean land(ServerPlayer player, Entity target, Melee.Heavy heavy, float damage, String sound, String gun, String weapon) {
        ServerLevel level = player.level();
        LivingEntity body = target instanceof LivingEntity living ? living : target instanceof EnderDragonPart part ? part.parentMob : null;
        DamageSource source = level.damageSources().playerAttack(player);
        // what is enchanted onto a gun is not for hitting with it
        ItemStack held = weapon.isEmpty() ? ItemStack.EMPTY : player.getMainHandItem();
        float dealt = EnchantmentHelper.modifyDamage(level, held, target, source, damage);
        if (body != null && heavy.pierce() > 0) {
            dealt = through(body, source, dealt, 1 - heavy.pierce());
        }
        ScreenEffects.Surface surface = Bullets.surface(body);
        boolean blocking = body != null && body.isBlocking();
        boolean alive = body != null && body.isAlive();
        float before = body == null ? 0 : body.getHealth() + body.getAbsorptionAmount();
        if (!target.hurtServer(level, source, dealt)) {
            if (blocking) {
                ScreenEffects.hitMarker(player, 0xFFFFFF, ScreenEffects.Surface.SHIELD);
            }
            return false;
        }
        boolean killed = alive && !body.isAlive();
        float push = EnchantmentHelper.modifyKnockback(level, held, target, source, heavy.knockback());
        if (body != null && push > 0) {
            body.knockback(push, Mth.sin(player.getYRot() * Mth.DEG_TO_RAD), -Mth.cos(player.getYRot() * Mth.DEG_TO_RAD), source, dealt, true);
            body.syncVelocity = true;
        }
        if (body != null && !killed && heavy.stun() > 0) {
            stun(body, heavy.stun());
        }
        if (!held.isEmpty()) {
            EnchantmentHelper.doPostAttackEffects(level, target, source);
        }
        player.setLastHurtMob(target);
        sound(player, target.position(), sound, 1);
        ScreenEffects.hitMarker(player, killed ? 0xD0463C : damage > heavy.damage() && !weapon.isEmpty() ? 0xFFC040 : 0xFFFFFF, surface);
        double took = body == null ? dealt : Math.max(0, before - Math.max(0, body.getHealth() + body.getAbsorptionAmount()));
        script(player, "strike", target, gun, weapon, took);
        if (killed) {
            script(player, "kill", target, gun, weapon, took);
        }
        return true;
    }

    /** The damage that does as much through all of the armor as this much would do through a part of it. Shields and wear work as usual then. */
    private static float through(LivingEntity body, DamageSource source, float damage, float share) {
        float armor = body.getArmorValue();
        float toughness = (float) body.getAttributeValue(Attributes.ARMOR_TOUGHNESS);
        float wanted = CombatRules.getDamageAfterAbsorb(body, damage, source, armor * share, toughness * share);
        float low = damage;
        // armor never takes more than four fifths
        float high = damage * 5;
        for (int i = 0; i < 16; i++) {
            float middle = (low + high) / 2;
            if (CombatRules.getDamageAfterAbsorb(body, middle, source, armor, toughness) < wanted) {
                low = middle;
            } else {
                high = middle;
            }
        }
        return armor <= 0 ? damage : high;
    }

    /** Not again until some time after the last one, so that nobody is held in place. */
    private static void stun(LivingEntity body, int ticks) {
        long now = body.level().getGameTime();
        if (now < STUNNED.getOrDefault(body, 0L) || body.is(ModContent.FLASH_IMMUNE)) {
            return;
        }
        STUNNED.put(body, now + ticks + STEADY);
        if (body instanceof Mob mob) {
            Smokes.daze(mob, ticks);
        }
        body.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, ticks, body instanceof Mob ? 5 : 2, false, false));
    }

    private static boolean breach(ServerPlayer player, Melee.Doors doors, BlockPos at) {
        ServerLevel level = player.level();
        BlockState state = level.getBlockState(at);
        if (doors == Melee.Doors.PRY && state.is(ModContent.PRIED_OPEN) && state.hasProperty(BlockStateProperties.OPEN) && !state.getValue(BlockStateProperties.OPEN) && BarelyCorePermissions.mayBreak(player, at)) {
            if (state.getBlock() instanceof DoorBlock door) {
                door.setOpen(player, level, state, at, true);
            } else {
                level.setBlock(at, state.setValue(BlockStateProperties.OPEN, true), 10);
                level.gameEvent(player, GameEvent.BLOCK_OPEN, at);
            }
            sound(player, Vec3.atCenterOf(at), "pry", 1);
            Noise.heard(level, Vec3.atCenterOf(at), PRY_NOISE * OaConfig.noise.get());
            return true;
        }
        if (doors == Melee.Doors.BREAK && state.is(ModContent.BREACHED) && BarelyCorePermissions.mayBreak(player, at)) {
            // only the lower half of a door drops it
            BlockPos lower = state.getBlock() instanceof DoorBlock && state.getValue(DoorBlock.HALF) == DoubleBlockHalf.UPPER ? at.below() : at;
            level.destroyBlock(lower, !player.hasInfiniteMaterials(), player);
            sound(player, Vec3.atCenterOf(at), "breach", 1);
            Noise.heard(level, Vec3.atCenterOf(at), BREAK_NOISE * OaConfig.noise.get());
            return true;
        }
        return false;
    }

    private static void sound(ServerPlayer player, Vec3 at, String name, float volume) {
        player.level().playSound(null, at.x, at.y, at.z, ModContent.sound(name), SoundSource.PLAYERS, volume, .95F + player.getRandom().nextFloat() * .1F);
    }

    private static void script(ServerPlayer player, String event, Entity target, String gun, String weapon, double damage) {
        if (ScriptEvents.heard(event)) {
            ScriptEvents.fire(new ScriptEvents.Event(event, player.getGameProfile().name(), player.level().dimension().identifier().toString(), target.getX(), target.getY(), target.getZ(), gun, weapon,
                    BuiltInRegistries.ENTITY_TYPE.getKey(target.getType()).toString(), damage, player.distanceTo(target), false));
        }
    }
}
