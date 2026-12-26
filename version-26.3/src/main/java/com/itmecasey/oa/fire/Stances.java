package com.itmecasey.oa.fire;

import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Stance;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Function;
import java.util.function.ToDoubleFunction;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Leaning, gun resting, and Tarkov-style stances / variable walk speed.
 * Server state is authoritative; client installs read hooks for smooth rendering and HUD queries.
 */
public final class Stances {
    /** How far the eyes go to the side, in blocks. */
    public static final double LEAN = .45;
    /** What stays free between the eyes and a wall. */
    private static final double ROOM = .2;
    /** The share of a lean done in a tick. */
    private static final float QUICK = .2F;
    private static final double AHEAD = .75;
    /** How far under the eyes something can be to rest a gun on. */
    private static final double UNDER = .68;
    /** How far away other players receive stance updates. */
    private static final double SEEN = 96;
    private static final Identifier SPEED_MOD = ModContent.id("stance_speed");

    private static final class State {
        Stance stance = Stance.STAND;
        float walkSpeed = Stance.DEFAULT_WALK_SPEED;
        Stance sentStance = Stance.STAND;
        float sentSpeed = Stance.DEFAULT_WALK_SPEED;
    }

    private static final Map<UUID, State> SERVER = new HashMap<>();

    /** Installed by the client half so {@link #stance(Player)} and {@link #walkSpeed(Player)} work on client entities. */
    public static Function<Player, Stance> CLIENT_STANCE = player -> Stance.STAND;
    public static ToDoubleFunction<Player> CLIENT_WALK_SPEED = player -> Stance.DEFAULT_WALK_SPEED;

    private Stances() {
    }

    public static void clear() {
        SERVER.clear();
    }

    public static void leave(ServerPlayer player) {
        SERVER.remove(player.getUUID());
    }

    public static void respawn(ServerPlayer player) {
        State state = SERVER.remove(player.getUUID());
        if (state != null) {
            applySpeed(player, Stance.STAND, Stance.DEFAULT_WALK_SPEED);
            player.refreshDimensions();
        }
        send(player, player, Stance.STAND, Stance.DEFAULT_WALK_SPEED);
    }

    public static void join(ServerPlayer player) {
        State mine = SERVER.get(player.getUUID());
        if (mine != null) {
            send(player, player, mine.stance, mine.walkSpeed);
        }
        for (ServerPlayer other : player.level().players()) {
            if (other != player) {
                State s = SERVER.get(other.getUUID());
                if (s != null && (s.stance != Stance.STAND || s.walkSpeed < 0.999F)) {
                    send(player, other, s.stance, s.walkSpeed);
                }
            }
        }
    }

    /** Current stance for any player on either side. */
    public static Stance stance(Player player) {
        if (player == null || player.level() == null) {
            return Stance.STAND;
        }
        if (player.level().isClientSide()) {
            return CLIENT_STANCE.apply(player);
        }
        UUID uuid = player.getUUID();
        if (uuid == null) {
            return Stance.STAND;
        }
        State state = SERVER.get(uuid);
        return state == null ? Stance.STAND : state.stance;
    }

    /** Current variable walk speed (0.25..1.0) for any player on either side. */
    public static float walkSpeed(Player player) {
        if (player == null || player.level() == null) {
            return Stance.DEFAULT_WALK_SPEED;
        }
        if (player.level().isClientSide()) {
            return Stance.clampWalkSpeed((float) CLIENT_WALK_SPEED.applyAsDouble(player));
        }
        UUID uuid = player.getUUID();
        if (uuid == null) {
            return Stance.DEFAULT_WALK_SPEED;
        }
        State state = SERVER.get(uuid);
        return state == null ? Stance.DEFAULT_WALK_SPEED : state.walkSpeed;
    }

    /** True when the player has enough overhead clearance to occupy {@code target}. */
    public static boolean canFit(Player player, Stance target) {
        Stance current = stance(player);
        if (target.height() <= current.height() + 1e-4F) {
            return true;
        }
        double half = player.getBbWidth() * 0.5;
        AABB box = new AABB(
                player.getX() - half + 0.01,
                player.getY(),
                player.getZ() - half + 0.01,
                player.getX() + half - 0.01,
                player.getY() + target.height() - 0.01,
                player.getZ() + half - 0.01);
        return player.level().noCollision(player, box);
    }

    /** Handles a C2S stance/walk-speed request from a player. */
    public static void input(StanceInputPayload payload, ServerPlayer player) {
        if (!player.isAlive() || player.isSpectator()) {
            return;
        }
        State state = SERVER.computeIfAbsent(player.getUUID(), id -> new State());
        float nextSpeed = Stance.clampWalkSpeed(payload.walkSpeed());
        Stance requested = Stance.fromId(payload.stance());
        // Check ceiling clearance before allowing standing or crouching up
        if (requested != state.stance) {
            if (canFit(player, requested)) {
                state.stance = requested;
                player.refreshDimensions();
            } else if (requested == Stance.STAND && state.stance == Stance.PRONE && canFit(player, Stance.CROUCH)) {
                state.stance = Stance.CROUCH;
                player.refreshDimensions();
            }
        }
        state.walkSpeed = nextSpeed;
        applySpeed(player, state.stance, state.walkSpeed);
        broadcast(player, state);
    }

    /** Directly updates a player's stance on the server. */
    public static void setStance(ServerPlayer player, Stance target) {
        State state = SERVER.computeIfAbsent(player.getUUID(), id -> new State());
        if (target != state.stance && canFit(player, target)) {
            state.stance = target;
            player.refreshDimensions();
            applySpeed(player, state.stance, state.walkSpeed);
            broadcast(player, state);
        }
    }

    /** Directly updates a player's walk speed on the server. */
    public static void setWalkSpeed(ServerPlayer player, float speed) {
        State state = SERVER.computeIfAbsent(player.getUUID(), id -> new State());
        state.walkSpeed = Stance.clampWalkSpeed(speed);
        applySpeed(player, state.stance, state.walkSpeed);
        broadcast(player, state);
    }

    public static void tick(MinecraftServer server) {
        for (ServerPlayer player : server.getPlayerList().getPlayers()) {
            State state = SERVER.get(player.getUUID());
            if (state == null) {
                continue;
            }
            // Sprinting automatically stands you up (like Tarkov), if there is overhead room
            if (player.isSprinting() && state.stance != Stance.STAND) {
                if (canFit(player, Stance.STAND)) {
                    state.stance = Stance.STAND;
                    player.refreshDimensions();
                    broadcast(player, state);
                } else {
                    player.setSprinting(false);
                }
            }
            applySpeed(player, state.stance, state.walkSpeed);
            if (state.stance != state.sentStance || Math.abs(state.walkSpeed - state.sentSpeed) > 1e-4F) {
                broadcast(player, state);
            }
        }
    }

    private static void applySpeed(ServerPlayer player, Stance stance, float walkSpeed) {
        AttributeInstance attr = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (attr == null) {
            return;
        }
        double mult = stance.combinedSpeed(walkSpeed) - 1.0;
        AttributeModifier old = attr.getModifier(SPEED_MOD);
        if (Math.abs(mult) < 1e-5) {
            if (old != null) {
                attr.removeModifier(SPEED_MOD);
            }
            return;
        }
        if (old == null || Math.abs(old.amount() - mult) > 1e-5) {
            attr.removeModifier(SPEED_MOD);
            attr.addTransientModifier(new AttributeModifier(SPEED_MOD, mult, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
    }

    private static void broadcast(ServerPlayer player, State state) {
        state.sentStance = state.stance;
        state.sentSpeed = state.walkSpeed;
        StancePayload payload = new StancePayload(player.getId(), state.stance.id(), state.walkSpeed);
        BarelyCorePayloads.sendToPlayer(player, payload);
        for (ServerPlayer near : player.level().players()) {
            if (near != player && near.distanceToSqr(player) < SEEN * SEEN) {
                BarelyCorePayloads.sendToPlayer(near, payload);
            }
        }
    }

    private static void send(ServerPlayer to, ServerPlayer about, Stance stance, float walkSpeed) {
        BarelyCorePayloads.sendToPlayer(to, new StancePayload(about.getId(), stance.id(), walkSpeed));
    }

    /** The next step of a lean, from -1 on the left to 1 on the right. */
    public static float step(float lean, int wanted) {
        return lean < wanted ? Math.min(wanted, lean + QUICK) : Math.max(wanted, lean - QUICK);
    }

    /** To the right of where the player looks, level. */
    public static Vec3 right(Player player) {
        double yaw = Math.toRadians(player.getYRot());
        return new Vec3(-Math.cos(yaw), 0, -Math.sin(yaw));
    }

    /** How far the eyes are to the right for this much of a lean: never into a wall. */
    public static double shift(Player player, float lean) {
        if (lean == 0) {
            return 0;
        }
        Vec3 eye = player.getEyePosition();
        Vec3 way = right(player).scale(Math.signum(lean));
        BlockHitResult hit = player.level().clip(new ClipContext(eye, eye.add(way.scale(LEAN + ROOM)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        double free = hit.getType() == HitResult.Type.MISS ? LEAN : Math.max(0, hit.getLocation().distanceTo(eye) - ROOM);
        return Math.signum(lean) * Math.min(free, LEAN * Math.abs(lean));
    }

    /** Whether there is something right under the front of the gun to rest it on. */
    public static boolean rested(Player player, double shift) {
        if (!player.onGround() || player.isSprinting() || Math.abs(player.getXRot()) > 50) {
            return false;
        }
        double yaw = Math.toRadians(player.getYRot());
        Vec3 from = player.getEyePosition().add(right(player).scale(shift)).add(-Math.sin(yaw) * AHEAD, -.04, Math.cos(yaw) * AHEAD);
        BlockHitResult hit = player.level().clip(new ClipContext(from, from.add(0, -UNDER, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        return hit.getType() == HitResult.Type.BLOCK && !hit.isInside();
    }
}
