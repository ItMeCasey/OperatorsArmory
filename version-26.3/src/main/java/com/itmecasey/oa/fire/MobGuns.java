package com.itmecasey.oa.fire;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.fire.Shooters.Doing;
import com.itmecasey.oa.gun.Effort;
import com.itmecasey.oa.gun.Feed;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.Handling;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.item.Magazines;
import com.itmecasey.oa.item.Rounds;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Collections;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.npc.InventoryCarrier;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Guns in the hands of mobs, for mods that make shooters. The mod's own AI decides when and where to shoot and calls {@link #pull}; the gun does the rest
 * as it does for a player: rate of fire, spread, heat, wear, jams, working the action and reloading.
 * A mob that is an {@link InventoryCarrier} reloads from its inventory and runs out. Any other mob never runs out, but still takes the time to reload.
 */
public final class MobGuns {
    /** Ticks without a pull after which a mob is forgotten. */
    private static final int IDLE = 100;
    /** Ticks before a mob tries again with a gun that did nothing. */
    private static final int AGAIN = 20;
    private static final Map<Mob, Holder> ALL = new WeakHashMap<>();
    /** What other mods do to a mob's aim, by their names for it. */
    private static final Map<Mob, Map<String, Aim>> AFFECTED = new WeakHashMap<>();
    /** Degrees a mob is off at the worst. */
    private static final double ASTRAY = 4;

    private record Aim(Effort effort, long until) {
    }

    private static final class Holder {
        @Nullable Vec3 at;
        boolean pulled;
        boolean aiming;
        double next;
        int burst;
        Doing doing = Doing.NOTHING;
        long until;
        long used;
        @Nullable PartTree gun;
    }

    private MobGuns() {
    }

    public static void clear() {
        ALL.clear();
        AFFECTED.clear();
    }

    /** For {@link com.itmecasey.oa.api.Armory#affectMob}; no ticks ends it. */
    public static void affect(Mob mob, String name, float sway, float shake, int ticks) {
        Effort effort = new Effort(1, 1, 1, sway, shake);
        if (ticks > 0) {
            AFFECTED.computeIfAbsent(mob, m -> new HashMap<>()).put(name, new Aim(effort, mob.level().getGameTime() + ticks));
        } else if (AFFECTED.containsKey(mob)) {
            AFFECTED.get(mob).remove(name);
        }
    }

    private static Vec3 astray(Mob mob, Vec3 way, long now) {
        Map<String, Aim> aims = AFFECTED.get(mob);
        if (aims == null) {
            return way;
        }
        aims.values().removeIf(aim -> aim.until() <= now);
        float far = aims.values().stream().map(Aim::effort).reduce(Effort.NONE, Effort::and).astray();
        if (far == 0) {
            return way;
        }
        double by = Math.tan(Math.toRadians(ASTRAY * far));
        var random = mob.getRandom();
        return way.add((random.nextDouble() * 2 - 1) * by, (random.nextDouble() * 2 - 1) * by, (random.nextDouble() * 2 - 1) * by).normalize();
    }

    /**
     * Holds the trigger for this tick, with the gun pointed at {@code at}. Call it every tick for automatic fire; any other gun fires once for each call,
     * as fast as it can. A miss on purpose is a point beside the target. An empty or jammed gun is reloaded or cleared instead. False when the mob has no gun.
     */
    public static boolean pull(Mob mob, Vec3 at, boolean aiming) {
        Holder holder = holder(mob);
        if (holder == null) {
            return false;
        }
        holder.at = at;
        holder.aiming = aiming;
        holder.pulled = true;
        return true;
    }

    /** Starts to clear a jam, feed the chamber or reload a gun that is not full. False when there is nothing to do or nothing to load. */
    public static boolean reload(Mob mob) {
        Holder holder = holder(mob);
        return holder != null && holder.doing == Doing.NOTHING && ready(mob, holder, mob.getMainHandItem());
    }

    /** What the mob does with its gun besides shooting. */
    public static Doing doing(Mob mob) {
        Holder holder = ALL.get(mob);
        return holder == null ? Doing.NOTHING : holder.doing;
    }

    /** Whether the held gun has no round left in it and the mob has none to load. */
    public static boolean out(Mob mob) {
        ItemStack gun = mob.getMainHandItem();
        if (!GunItem.isGun(gun)) {
            return true;
        }
        GunState state = GunItem.state(gun);
        return state.chamber().isEmpty() && state.rounds().isEmpty() && !supplied(mob, GunItem.tree(gun), state);
    }

    private static @Nullable Holder holder(Mob mob) {
        if (!(mob.level() instanceof ServerLevel level) || !mob.isAlive() || !GunItem.isGun(mob.getMainHandItem())) {
            return null;
        }
        Holder holder = ALL.computeIfAbsent(mob, m -> new Holder());
        holder.used = level.getGameTime();
        return holder;
    }

    public static void tick() {
        // a copy: somebody who is hit may shoot back at once
        for (Mob mob : new ArrayList<>(ALL.keySet())) {
            Holder holder = ALL.get(mob);
            if (!mob.isAlive() || mob.isRemoved() || !GunItem.isGun(mob.getMainHandItem()) || holder.doing == Doing.NOTHING && mob.level().getGameTime() - holder.used > IDLE) {
                ALL.remove(mob);
            } else {
                tick(mob, holder, mob.level().getGameTime());
            }
        }
    }

    private static void tick(Mob mob, Holder holder, long now) {
        ItemStack gun = mob.getMainHandItem();
        PartTree tree = GunItem.tree(gun);
        boolean pull = holder.pulled;
        holder.pulled = false;
        if (holder.doing != Doing.NOTHING) {
            if (!tree.equals(holder.gun)) {
                holder.doing = Doing.NOTHING;
            } else if (now >= holder.until) {
                Doing done = holder.doing;
                holder.doing = Doing.NOTHING;
                finish(mob, holder, gun, tree, done);
            }
            return;
        }
        String mode = GunItem.mode(tree, GunItem.state(gun));
        if (Feed.manual(mode) && Feed.hungry(GunItem.state(gun), GunItem.magazine(tree))) {
            start(mob, holder, gun, tree, Doing.CYCLE, Math.max(1, Math.round(GunParts.known(tree.part()).stat("cycle"))));
            return;
        }
        boolean auto = mode.equals("auto");
        GunStats stats = GunStats.of(tree);
        double interval = 1200.0 / Math.max(1, GunParts.known(tree.part()).stat("rpm"));
        while ((pull || holder.burst > 0) && holder.next < now + 1) {
            GunState state = GunItem.state(gun);
            if (state.jam() != GunState.Jam.NONE || Feed.next(state, GunItem.magazine(tree)).isEmpty()) {
                holder.burst = 0;
                ready(mob, holder, gun);
                return;
            }
            holder.burst = holder.burst > 0 ? holder.burst - 1 : mode.equals("burst") ? Feed.BURST - 1 : 0;
            holder.next = Math.max(holder.next, now) + interval;
            Vec3 eye = mob.getEyePosition();
            Vec3 way = holder.at.subtract(eye);
            if (!Shooters.shoot(mob, gun, tree, stats, eye, astray(mob, way.lengthSqr() < 1e-6 ? Muzzle.look(mob) : way.normalize(), now), holder.aiming, false, false, now)) {
                holder.burst = 0;
                holder.next = now + AGAIN;
                return;
            }
            pull = auto;
        }
    }

    /** Does whatever gets the gun firing again. False when nothing does. */
    private static boolean ready(Mob mob, Holder holder, ItemStack gun) {
        PartTree tree = GunItem.tree(gun);
        GunState state = GunItem.state(gun);
        GunPart magazine = GunItem.magazine(tree);
        if (state.jam() != GunState.Jam.NONE) {
            boolean rack = Shooters.canRack(gun);
            // the magazine comes out, the action is worked and the same magazine goes back in
            start(mob, holder, gun, tree, rack ? Doing.RACK : Doing.MAGAZINE_OUT, rack ? Shooters.RACK_TIME : Shooters.MAGAZINE_OUT_TIME * 2 + Shooters.RACK_TIME);
        } else if (Feed.hungry(state, magazine)) {
            start(mob, holder, gun, tree, Doing.RACK, Shooters.RACK_TIME);
        } else if (!supplied(mob, tree, state)) {
            return false;
        } else if (Feed.loose(magazine)) {
            if (Feed.cylinder(magazine)) {
                Shooters.sound(mob, "cylinder_out", .7F, 1);
            }
            start(mob, holder, gun, tree, Doing.LOAD, reloadTime(tree, false));
        } else {
            start(mob, holder, gun, tree, Doing.RELOAD, reloadTime(tree, state.chamber().isEmpty()));
        }
        return true;
    }

    private static int reloadTime(PartTree tree, boolean empty) {
        return Handling.reloadTime(GunParts.known(tree.part()).stat("reload"), GunStats.of(tree), empty);
    }

    private static @Nullable SimpleContainer bag(Mob mob) {
        return mob instanceof InventoryCarrier carrier ? carrier.getInventory() : null;
    }

    /** Whether there is room in the gun and something to put there. */
    private static boolean supplied(Mob mob, PartTree tree, GunState state) {
        GunPart magazine = GunItem.magazine(tree);
        SimpleContainer bag = bag(mob);
        if (Feed.loose(magazine)) {
            return Feed.room(state, magazine) && (bag == null || loose(bag, magazine) >= 0);
        }
        return bag == null ? magazine != null && state.rounds().size() < magazine.capacity() : fullest(bag, tree, state) >= 0;
    }

    private static int loose(SimpleContainer bag, GunPart magazine) {
        return Rounds.source(bag, ItemStack.EMPTY, true, round -> Round.of(round) != null && Round.of(round).caliber().equals(magazine.caliber()));
    }

    private static int fullest(SimpleContainer bag, PartTree tree, GunState state) {
        GunBuild.Spot spot = GunBuild.magazine(tree);
        int best = -1;
        int most = GunItem.magazine(tree) == null ? 0 : state.rounds().size();
        for (int i = 0; spot != null && i < bag.getContainerSize(); i++) {
            if (Shooters.fuller(bag.getItem(i), spot, most)) {
                best = i;
                most = Rounds.in(bag.getItem(i)).size();
            }
        }
        return best;
    }

    private static void start(Mob mob, Holder holder, ItemStack gun, PartTree tree, Doing doing, int ticks) {
        holder.doing = doing;
        holder.until = mob.level().getGameTime() + ticks;
        holder.gun = tree;
        if (doing == Doing.LOAD || doing == Doing.RACK || doing == Doing.CYCLE) {
            Shooters.empties(mob, gun, doing == Doing.LOAD ? 4 : ticks / 3);
        }
        if (doing != Doing.LOAD) {
            if (doing == Doing.RACK || doing == Doing.CYCLE) {
                Shooters.gunSound(mob, tree, "rack");
            } else {
                Shooters.magazineSound(mob, tree, "out");
            }
        }
    }

    private static void finish(Mob mob, Holder holder, ItemStack gun, PartTree tree, Doing done) {
        GunState state = GunItem.state(gun);
        GunPart magazine = GunItem.magazine(tree);
        switch (done) {
            case RACK, MAGAZINE_OUT -> {
                GunItem.setState(gun, state.withJam(GunState.Jam.NONE).feed());
                if (done == Doing.MAGAZINE_OUT) {
                    Shooters.magazineSound(mob, tree, "in");
                }
            }
            case CYCLE -> {
                if (Feed.hungry(state, magazine)) {
                    GunItem.setState(gun, state.feed());
                }
            }
            case LOAD -> load(mob, holder, gun, tree, state, magazine);
            case RELOAD -> swap(mob, gun, tree, state, magazine);
            default -> {
            }
        }
    }

    private static String same(GunState state, GunPart magazine) {
        String last = state.rounds().isEmpty() ? state.chamber() : state.rounds().getLast();
        return Round.of(last) == null ? Rounds.plain(magazine.caliber()) : last;
    }

    /** One loose round goes in, and the next one is started while there is room and another round. */
    private static void load(Mob mob, Holder holder, ItemStack gun, PartTree tree, GunState state, GunPart magazine) {
        GunState after = state;
        if (supplied(mob, tree, state)) {
            SimpleContainer bag = bag(mob);
            String round;
            if (bag == null) {
                round = same(state, magazine);
            } else {
                int from = loose(bag, magazine);
                ItemStack source = bag.getItem(from);
                round = Rounds.takeOne(source);
                bag.setItem(from, source);
            }
            after = Feed.insert(state, magazine, round);
            GunItem.setState(gun, after);
            Shooters.gunSound(mob, tree, "load_round");
            if (supplied(mob, tree, after)) {
                start(mob, holder, gun, tree, Doing.LOAD, reloadTime(tree, false));
                return;
            }
        }
        if (Feed.cylinder(magazine)) {
            Shooters.sound(mob, "cylinder_in", .7F, 1);
        }
        Shooters.script(mob, "reload", tree, Feed.next(after, magazine), "", after.rounds().size());
    }

    private static void swap(Mob mob, ItemStack gun, PartTree tree, GunState state, @Nullable GunPart magazine) {
        if (!supplied(mob, tree, state)) {
            return;
        }
        SimpleContainer bag = bag(mob);
        GunState loaded;
        if (bag == null) {
            loaded = state.withRounds(Collections.nCopies(magazine.capacity(), same(state, magazine)));
        } else {
            int from = fullest(bag, tree, state);
            GunBuild.Spot spot = GunBuild.magazine(tree);
            ItemStack source = bag.getItem(from);
            ItemStack fresh = source.copyWithCount(1);
            GunBuild.Change change = Shooters.mount(tree, spot, Rounds.id(fresh));
            if (change == null) {
                return;
            }
            source.shrink(1);
            bag.setItem(from, source);
            Magazines.Changed changed = Magazines.apply(gun, change, fresh, spot.path());
            gun = changed.gun();
            mob.setItemInHand(InteractionHand.MAIN_HAND, gun);
            for (ItemStack old : changed.removed()) {
                ItemStack rest = bag.addItem(old);
                if (!rest.isEmpty()) {
                    mob.spawnAtLocation((ServerLevel) mob.level(), rest);
                }
            }
            loaded = GunItem.state(gun);
        }
        boolean racked = loaded.chamber().isEmpty();
        GunItem.setState(gun, racked ? loaded.feed() : loaded);
        if (racked) {
            Shooters.empties(mob, gun, 0);
        }
        Shooters.magazineSound(mob, tree, "in");
        GunState after = GunItem.state(gun);
        Shooters.script(mob, "reload", tree, after.chamber(), "", after.rounds().size());
    }
}
