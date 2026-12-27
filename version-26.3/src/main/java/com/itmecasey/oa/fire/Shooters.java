package com.itmecasey.oa.fire;

import com.itmecasey.oa.compat.TheaterSkills;
import com.itmecasey.arceffects.api.Anchor;
import com.itmecasey.arceffects.api.ArcEffects;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.Feed;
import com.itmecasey.oa.gun.Flight;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.Handling;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Zero;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Magazines;
import com.itmecasey.oa.item.Pouches;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.recipe.Pages;
import com.itmecasey.oa.script.ScriptEvents;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Prediction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Everybody who holds a gun, and what they are doing with it. Clients only say what buttons are down; all of it happens here. */
public final class Shooters {
    public static final int RACK_TIME = 12;
    public static final int MAGAZINE_OUT_TIME = 14;
    /** How far away empty cases are seen, in blocks. */
    private static final double CASES = 32;
    private static final float HEAT = .017F;
    /** A pull of the trigger is forgotten after this many ticks. */
    private static final int PULL = 4;
    private static final Map<UUID, Shooter> ALL = new HashMap<>();

    /**
     * The timed things. RELOAD swaps magazines, RACK throws out what is in the chamber and feeds the next round, MAGAZINE_OUT takes the magazine off,
     * LOAD puts in one loose round after the other, CYCLE works a pump or a bolt after a shot, CHECK looks at how full the magazine is.
     */
    public enum Doing {
        NOTHING, RELOAD, RACK, MAGAZINE_OUT, LOAD, CYCLE, STRIKE, CHECK
    }

    /** A hit with the gun butt, and when in it the butt lands. */
    public static final int STRIKE_TIME = 14;
    private static final int STRIKE_LANDS = 4;
    public static final int CHECK_TIME = 26;
    /** How often somebody who comes near hears that a player leans. */
    private static final int LEAN_AGAIN = 40;
    private static final double LEAN_SEEN = 96;

    private static final class Shooter {
        boolean trigger;
        boolean aiming;
        /** How far the gun is raised to the eye, 0 to 1, as it is on their own screen. */
        float raised;
        int side;
        int sideSent;
        float lean;
        boolean rested;
        long pulled = Long.MIN_VALUE / 2;
        double next;
        /** Shots still to come from the last pull. */
        int burst;
        Doing doing = Doing.NOTHING;
        long until;
        int slot = -1;
        /** The butt has landed, or missed. */
        boolean struck;
        @Nullable PartTree gun;
    }

    private Shooters() {
    }

    public static void clear() {
        ALL.clear();
    }

    public static void leave(ServerPlayer player) {
        Shooter shooter = ALL.remove(player.getUUID());
        if (shooter != null) {
            if (shooter.sideSent != 0) {
                lean(player, 0);
            }
        }
    }

    /** How far to the right the eyes of somebody who leans are, in blocks. */
    public static double shift(ServerPlayer player) {
        Shooter shooter = ALL.get(player.getUUID());
        return shooter == null ? 0 : Stances.shift(player, shooter.lean);
    }

    /** Whether the gun lies on something. */
    public static boolean rested(ServerPlayer player) {
        Shooter shooter = ALL.get(player.getUUID());
        return shooter != null && shooter.rested;
    }

    private static void lean(ServerPlayer player, int side) {
        LeanPayload payload = new LeanPayload(player.getId(), side);
        for (ServerPlayer near : player.level().players()) {
            if (near != player && near.distanceToSqr(player) < LEAN_SEEN * LEAN_SEEN) {
                BarelyCorePayloads.sendToPlayer(near, payload);
            }
        }
    }

    private static void lean(ServerPlayer player, Shooter shooter, long now) {
        int side = player.isSprinting() ? 0 : shooter.side;
        shooter.lean = Stances.step(shooter.lean, side);
        if (side != shooter.sideSent || side != 0 && (now + player.getId()) % LEAN_AGAIN == 0) {
            shooter.sideSent = side;
            lean(player, side);
        }
        shooter.rested = Stances.rested(player, Stances.shift(player, shooter.lean));
    }

    public static boolean aiming(ServerPlayer player) {
        Shooter shooter = ALL.get(player.getUUID());
        return shooter != null && shooter.aiming;
    }

    public static Doing doing(ServerPlayer player) {
        Shooter shooter = ALL.get(player.getUUID());
        return shooter == null ? Doing.NOTHING : shooter.doing;
    }

    public static void input(InputPayload input, ServerPlayer player) {
        Shooter shooter = ALL.computeIfAbsent(player.getUUID(), id -> new Shooter());
        shooter.trigger = input.has(InputPayload.TRIGGER);
        shooter.aiming = input.has(InputPayload.AIM);
        shooter.side = (input.has(InputPayload.RIGHT) ? 1 : 0) - (input.has(InputPayload.LEFT) ? 1 : 0);
        if (input.has(InputPayload.PULLED)) {
            shooter.pulled = player.level().getGameTime();
        }
        ItemStack gun = player.getMainHandItem();
        if (input.act() < 0 || input.act() >= InputPayload.Act.values().length || !usable(player) || !GunItem.isGun(gun)) {
            return;
        }
        switch (InputPayload.Act.values()[input.act()]) {
            case RELOAD -> reload(player, shooter, gun);
            case RACK -> {
                if (shooter.doing == Doing.NOTHING && canRack(gun) && !Feed.cylinder(GunItem.magazine(GunItem.tree(gun)))) {
                    start(player, shooter, Doing.RACK, RACK_TIME);
                }
            }
            case MODE -> {
                PartTree tree = GunItem.tree(gun);
                int modes = GunParts.known(tree.part()).modes().size();
                if (modes > 1) {
                    GunItem.setState(gun, GunItem.state(gun).withMode((GunItem.state(gun).mode() + 1) % modes));
                    sound(player, "mode", .5F, 1);
                }
            }
            case STRIKE -> strike(player, shooter, gun);
            case ZERO_UP, ZERO_DOWN, WIND_LEFT, WIND_RIGHT -> sight(player, gun, InputPayload.Act.values()[input.act()]);
            case CHECK -> {
                if (shooter.doing == Doing.NOTHING && GunItem.magazine(GunItem.tree(gun)) != null) {
                    start(player, shooter, Doing.CHECK, CHECK_TIME);
                }
            }
            case LAMP -> {
                PartTree tree = GunItem.tree(gun);
                if (GunStats.has(tree, "laser") || GunStats.has(tree, "light")) {
                    GunItem.setState(gun, GunItem.state(gun).withLamp(!GunItem.state(gun).lamp()));
                    sound(player, "mode", .4F, 1.4F);
                }
            }
        }
    }

    /** Whoever needs it drops everything else for it. The rounds that are in stay in. */
    private static void strike(ServerPlayer player, Shooter shooter, ItemStack gun) {
        if (shooter.doing == Doing.STRIKE) {
            return;
        }
        if (shooter.doing != Doing.NOTHING) {
            boolean loading = shooter.doing == Doing.LOAD;
            stop(player, shooter);
            if (loading) {
                loaded(player, gun, GunItem.tree(gun));
            }
        }
        shooter.struck = false;
        start(player, shooter, Doing.STRIKE, STRIKE_TIME);
    }

    private static boolean usable(ServerPlayer player) {
        return player.isAlive() && !player.isSpectator() && !player.isSleeping();
    }

    /** Two rounds stuck in the gun stay there until the magazine is out. */
    static boolean canRack(ItemStack gun) {
        GunPart magazine = GunItem.magazine(GunItem.tree(gun));
        return GunItem.state(gun).jam() != GunState.Jam.DOUBLE_FEED || magazine == null || Feed.loose(magazine);
    }

    /** Does whatever gets the gun firing again: clears a jam, feeds the chamber, or puts in the fullest magazine. */
    private static void reload(ServerPlayer player, Shooter shooter, ItemStack gun) {
        if (shooter.doing != Doing.NOTHING) {
            return;
        }
        GunState state = GunItem.state(gun);
        PartTree tree = GunItem.tree(gun);
        GunPart magazine = GunItem.magazine(tree);
        int from = -1;
        if (state.jam() != GunState.Jam.NONE) {
            start(player, shooter, canRack(gun) ? Doing.RACK : Doing.MAGAZINE_OUT, canRack(gun) ? RACK_TIME : MAGAZINE_OUT_TIME);
        } else if (Feed.hungry(state, magazine)) {
            start(player, shooter, Doing.RACK, RACK_TIME);
        } else if (Feed.loose(magazine)) {
            if (Feed.room(state, magazine) && (refills(player, magazine) || source(player, magazine) >= 0)) {
                if (Feed.cylinder(magazine)) {
                    sound(player, "cylinder_out", .7F, 1);
                }
                start(player, shooter, Doing.LOAD, loadTime(player, tree));
            }
        } else if ((magazine == null || state.rounds().size() < magazine.capacity()) && ((from = fullest(player, tree, state)) >= 0 || refills(player, magazine))) {
            int ticks = Handling.reloadTime(GunParts.known(tree.part()).stat("reload"), GunStats.of(tree), state.chamber().isEmpty());
            start(player, shooter, Doing.RELOAD, skilled(player, from >= Pouches.FIRST ? Handling.fromPouch(ticks) : ticks));
        }
    }

    /** Ticks to put in one loose round. */
    private static int loadTime(ServerPlayer player, PartTree tree) {
        int ticks = Handling.reloadTime(GunParts.known(tree.part()).stat("reload"), GunStats.of(tree), false);
        return skilled(player, source(player, GunItem.magazine(tree)) >= Pouches.FIRST ? Handling.fromPouch(ticks) : ticks);
    }

    /** The client is told the ticks, so its gun moves for as long. */
    private static int skilled(ServerPlayer player, int ticks) {
        return TheaterSkills.reload(player.level().getServer(), player.getUUID(), ticks);
    }

    /** Where the next loose round comes from, as {@link Pouches} counts places, or -1. */
    private static int source(ServerPlayer player, GunPart magazine) {
        int pouch = Pouches.find(player, stack -> Round.of(Rounds.id(stack)) != null && Round.of(Rounds.id(stack)).caliber().equals(magazine.caliber()));
        return pouch >= 0 ? pouch : Rounds.source(player.getInventory(), ItemStack.EMPTY, true, round -> Round.of(round) != null && Round.of(round).caliber().equals(magazine.caliber()));
    }

    private static boolean refills(ServerPlayer player, @Nullable GunPart magazine) {
        return player.hasInfiniteMaterials() && magazine != null;
    }

    /** Where the magazine with the most rounds that fits is, if it has more than the one in the gun. Any in a pouch goes before those in the inventory. */
    private static int fullest(ServerPlayer player, PartTree tree, GunState state) {
        GunBuild.Spot spot = GunBuild.magazine(tree);
        int best = -1;
        int most = GunItem.magazine(tree) == null ? 0 : state.rounds().size();
        if (spot != null) {
            int pouched = Pouches.count(player);
            for (int k = 0; k < pouched + Inventory.INVENTORY_SIZE; k++) {
                if (k == pouched && best >= 0) {
                    break;
                }
                int i = k < pouched ? Pouches.FIRST + k : k - pouched;
                ItemStack stack = Pouches.get(player, i);
                if (fuller(stack, spot, most)) {
                    best = i;
                    most = Rounds.in(stack).size();
                }
            }
        }
        return best;
    }

    /** Whether it is a magazine for this place with more than {@code most} rounds in it. */
    static boolean fuller(ItemStack stack, GunBuild.Spot spot, int most) {
        return !stack.isEmpty() && Rounds.in(stack).size() > most && !Feed.loose(GunParts.all().get(Rounds.id(stack))) && GunParts.fits(Rounds.id(stack), spot.parent(), spot.name(), spot.roll());
    }

    private static void start(ServerPlayer player, Shooter shooter, Doing doing, int ticks) {
        shooter.doing = doing;
        shooter.until = player.level().getGameTime() + ticks;
        shooter.slot = player.getInventory().getSelectedSlot();
        shooter.gun = GunItem.tree(player.getMainHandItem());
        BarelyCorePayloads.sendToPlayer(player, new ActionPayload(doing.ordinal(), ticks));
        if (doing == Doing.LOAD || doing == Doing.RACK || doing == Doing.CYCLE) {
            // out while the action or the cylinder is open
            empties(player, player.getMainHandItem(), doing == Doing.LOAD ? 4 : ticks / 3);
        }
        if (doing == Doing.STRIKE) {
            sound(player, "swing_heavy", .5F, 1.15F);
        } else if (doing == Doing.CHECK) {
            sound(player, "mode", .5F, .8F);
        } else if (doing != Doing.LOAD) {
            if (doing == Doing.RACK || doing == Doing.CYCLE) {
                gunSound(player, shooter.gun, "rack");
            } else {
                magazineSound(player, shooter.gun, "out");
            }
        }
    }

    private static void stop(ServerPlayer player, Shooter shooter) {
        shooter.doing = Doing.NOTHING;
        shooter.burst = 0;
        BarelyCorePayloads.sendToPlayer(player, new ActionPayload(0, 0));
    }

    public static void tick(MinecraftServer server) {
        Pages.watch(server);
        for (ServerPlayer player : server.getPlayerList().getPlayers()) {
            tick(player);
        }
    }

    public static void tick(ServerPlayer player) {
        ItemStack gun = usable(player) ? player.getMainHandItem() : ItemStack.EMPTY;
        boolean holding = GunItem.isGun(gun);
        Shooter shooter = holding ? ALL.computeIfAbsent(player.getUUID(), id -> new Shooter()) : ALL.get(player.getUUID());
        if (shooter == null) {
            return;
        }
        GunStats stats = holding ? GunItem.stats(gun) : null;
        slow(player, "gun_weight", holding ? (float) (Handling.slowdown(stats, shooter.aiming, OaConfig.weight.get()) * OaConfig.weightPenalty.get()) : 0);
        float raise = holding ? Handling.aimTime(stats) + Handling.drawn(ArmorItem.weight(player), OaConfig.weight.get()) : 4;
        shooter.raised = holding ? Math.clamp(shooter.raised + (shooter.aiming ? 1 : -1) / raise, 0, 1) : 0;
        long now = player.level().getGameTime();
        if (!holding) {
            if (shooter.doing != Doing.NOTHING) {
                stop(player, shooter);
            }
            if (shooter.sideSent != 0) {
                lean(player, 0);
            }
            ALL.remove(player.getUUID());
            return;
        }
        lean(player, shooter, now);
        if (shooter.doing != Doing.NOTHING) {
            if (shooter.slot != player.getInventory().getSelectedSlot() || !GunItem.tree(gun).equals(shooter.gun)) {
                stop(player, shooter);
                return;
            } else if (shooter.doing == Doing.LOAD && now - shooter.pulled < PULL && !Feed.next(GunItem.state(gun), GunItem.magazine(shooter.gun)).isEmpty()) {
                // whoever has to shoot does not wait for the last round
                stop(player, shooter);
                loaded(player, gun, shooter.gun);
            } else {
                if (shooter.doing == Doing.STRIKE && !shooter.struck && now >= shooter.until - STRIKE_TIME + STRIKE_LANDS) {
                    shooter.struck = true;
                    Strikers.butt(player, shooter.gun, stats);
                }
                if (now >= shooter.until) {
                    Doing done = shooter.doing;
                    shooter.doing = Doing.NOTHING;
                    finish(player, shooter, gun, done);
                }
                return;
            }
        }
        PartTree tree = GunItem.tree(gun);
        String mode = GunItem.mode(tree, GunItem.state(gun));
        if (Feed.manual(mode) && Feed.hungry(GunItem.state(gun), GunItem.magazine(tree))) {
            start(player, shooter, Doing.CYCLE, Math.max(1, Math.round(GunParts.known(tree.part()).stat("cycle"))));
            return;
        }
        boolean auto = mode.equals("auto");
        if (!mode.equals("burst")) {
            shooter.burst = 0;
        }
        double interval = 1200.0 / Math.max(1, GunParts.known(tree.part()).stat("rpm"));
        while ((auto && shooter.trigger || shooter.burst > 0 || now - shooter.pulled < PULL) && shooter.next < now + 1) {
            shooter.burst = shooter.burst > 0 ? shooter.burst - 1 : mode.equals("burst") ? Feed.BURST - 1 : 0;
            shooter.pulled = Long.MIN_VALUE / 2;
            shooter.next = Math.max(shooter.next, now) + interval;
            if (!fire(player, gun, tree, stats, shooter.aiming, now)) {
                shooter.trigger = false;
                shooter.burst = 0;
                break;
            }
            if (Feed.manual(mode)) {
                break;
            }
        }
    }

    /** {@code by} is what slows the player; every reason counts by itself. */
    static void slow(ServerPlayer player, String by, double share) {
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return;
        }
        AttributeModifier old = speed.getModifier(ModContent.id(by));
        if (share == 0 ? old != null : old == null || Math.abs(old.amount() + share) > 1e-6) {
            speed.removeModifier(ModContent.id(by));
            if (share > 0) {
                speed.addTransientModifier(new AttributeModifier(ModContent.id(by), -share, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
            }
        }
    }

    /** One pull of the trigger. False when nothing came of it. */
    private static boolean fire(ServerPlayer player, ItemStack gun, PartTree tree, GunStats stats, boolean aiming, long now) {
        if (!com.itmecasey.oa.api.Armory.canFire(player)) {
            return false;
        }
        Vec3 eye = player.getEyePosition().add(Stances.right(player).scale(shift(player)));
        return shoot(player, gun, tree, stats, eye, player.getLookAngle(), aiming, rested(player), player.hasInfiniteMaterials(), now);
    }

    /** One shot from {@code eye} along {@code look}, by a player or a mob. {@code spared} is for guns that do not wear. False when nothing came of it. */
    static boolean shoot(LivingEntity player, ItemStack gun, PartTree tree, GunStats stats, Vec3 eye, Vec3 look, boolean aiming, boolean rested, boolean spared, long now) {
        GunState state = GunItem.state(gun);
        GunPart magazine = GunItem.magazine(tree);
        Round round = Round.of(Feed.next(state, magazine));
        float condition = OaConfig.wear.get() ? state.condition() : 1;
        float reliability = GunParts.known(tree.part()).stat("reliability");
        if (state.jam() != GunState.Jam.NONE || round == null || condition <= 0 || stats.velocity() <= 0 || !GunBuild.missing(tree).isEmpty()) {
            sound(player, "dry", .5F, 1);
            return false;
        }
        ServerLevel level = (ServerLevel) player.level();
        RandomSource random = level.getRandom();
        float heat = OaConfig.heat.get() ? state.heatNow(now) : 0;
        GunState.Jam jam = OaConfig.jams.get() && random.nextFloat() < Handling.jamChance(condition, heat, reliability) * OaConfig.jamChance.get() ? Feed.jam(magazine, random.nextFloat()) : GunState.Jam.NONE;
        if (jam != GunState.Jam.NONE) {
            script(player, "jam", tree, round.id(), jam.name().toLowerCase(Locale.ROOT), 0);
        }
        if (jam == GunState.Jam.MISFIRE) {
            GunItem.setState(gun, Feed.cylinder(magazine) ? Feed.turned(state) : state.withJam(jam));
            sound(player, "dry", .7F, .8F);
            return false;
        }
        double moving = player.getKnownMovement().horizontalDistance() / .28;
        com.itmecasey.oa.gun.Stance oaStance = player instanceof ServerPlayer holder ? Stances.stance(holder) : com.itmecasey.oa.gun.Stance.STAND;
        boolean low = player.isCrouching() || oaStance != com.itmecasey.oa.gun.Stance.STAND;
        Handling.Stance stance = new Handling.Stance(aiming, low, !player.onGround() && !player.isPassenger() && !player.isInWater(), (float) moving, GunStats.has(tree, "bipod"), rested);
        boolean laser = state.lamp() && GunStats.has(tree, "laser");
        double stray = Math.toRadians(Handling.spread(stats, stance, laser, heat, OaConfig.wear.get() ? state.wear() : 0, round.accuracy()) * OaConfig.spread.get() * oaStance.swayMultiplier()) / 2;
        Vec3 side = Math.abs(look.y) > .99 ? new Vec3(1, 0, 0) : look.cross(new Vec3(0, 1, 0)).normalize();
        Vec3 up = side.cross(look);
        double speed = Flight.perTick(stats.velocity() * round.velocity() * OaConfig.bulletSpeed.get());
        Vec3 way = strayed(sighted(player, gun, tree, round, look, side, up, speed), side, up, stray, random);
        Bullets.Volley volley = new Bullets.Volley();
        double scatter = Math.toRadians(Handling.scatter(stats, round)) / 2;
        for (int i = 0; i < round.pellets(); i++) {
            Bullets.fire(level, player, tree.part(), round, eye, (scatter > 0 ? strayed(way, side, up, scatter, random) : way).scale(speed), volley);
        }

        GunState after = state;
        if (OaConfig.heat.get()) {
            after = after.withHeat((float) (heat + HEAT * round.heat() * stats.heating() * OaConfig.heatBuildup.get()), now);
        }
        if (OaConfig.wear.get() && !spared) {
            after = after.withWear((float) (after.wear() + round.wear() * OaConfig.weaponWear.get() / Math.max(1, GunParts.known(tree.part()).stat("durability"))));
        }
        boolean keeps = Feed.cylinder(magazine) || Feed.manual(GunItem.mode(tree, state)) || jam == GunState.Jam.STOVEPIPE;
        GunItem.setState(gun, jam == GunState.Jam.NONE ? Feed.shot(after, magazine, GunItem.mode(tree, state)) : after.withChamber("").withJam(jam).withSpent(keeps ? 1 : 0));
        if (!keeps) {
            eject(player, tree, round.caliber(), 1, 0);
        }

        float up1 = (float) (Handling.climb(stats, stance) * round.recoil() * (.85 + random.nextFloat() * .3) * OaConfig.recoil.get() * oaStance.recoilMultiplier());
        float side1 = (float) (Handling.sway(stats, stance) * round.recoil() * (random.nextFloat() * 2 - 1) * OaConfig.recoil.get() * oaStance.swayMultiplier());
        if (player instanceof ServerPlayer holder) {
            BarelyCorePayloads.sendToPlayer(holder, new ShotPayload(up1, side1));
        }
        effects(player, tree, stats, round, aiming);
        script(player, "shot", tree, round.id(), "", 0);
        return true;
    }

    /** The empty cases still in the gun come out. */
    static void empties(LivingEntity player, ItemStack gun, int wait) {
        GunState state = GunItem.state(gun);
        if (state.spent() > 0) {
            PartTree tree = GunItem.tree(gun);
            GunItem.setState(gun, state.withSpent(0));
            eject(player, tree, GunParts.known(tree.part()).caliber(), state.spent(), wait);
        }
    }

    /** Everybody near sees and hears cases drop. They are only a picture. */
    private static void eject(LivingEntity player, PartTree tree, String caliber, int count, int wait) {
        ServerLevel level = (ServerLevel) player.level();
        if (level.getEntity(player.getId()) != player) {
            return;
        }
        boolean cylinder = Feed.cylinder(GunItem.magazine(tree));
        Muzzle port = Muzzle.port(tree, cylinder, false, player); // the holder's game moves it to where the gun is
        CasePayload payload = new CasePayload(player.getId(), caliber, count, wait, cylinder, port.first(), port.third());
        for (ServerPlayer near : level.players()) {
            if (near.distanceToSqr(player) < CASES * CASES) {
                BarelyCorePayloads.sendToPlayer(near, payload);
            }
        }
    }

    /** Where the barrel points for a sight set as this one is: a little above the line of sight, and aside by its windage. */
    private static Vec3 sighted(LivingEntity player, ItemStack gun, PartTree tree, Round round, Vec3 look, Vec3 side, Vec3 up, double speed) {
        if (!(player instanceof ServerPlayer) || !OaConfig.zeroing.get()) {
            return look;
        }
        float zoom = GunStats.zoom(tree);
        double high = OaConfig.drop.get() ? Zero.elevation(speed, OaConfig.drag.get() ? round.drag() * OaConfig.dragStrength.get() : 0, gun.getOrDefault(ModContent.ZERO, Zero.usual(zoom)), Flight.GRAVITY * OaConfig.dropStrength.get()) : 0;
        double aside = gun.getOrDefault(ModContent.WINDAGE, 0) * Zero.CLICK;
        return look.add(up.scale(Math.tan(high))).add(side.scale(Math.tan(aside))).normalize();
    }

    /** Turns the sight and says what it is set to now. */
    private static void sight(ServerPlayer player, ItemStack gun, InputPayload.Act act) {
        if (!OaConfig.zeroing.get()) {
            return;
        }
        float zoom = GunStats.zoom(GunItem.tree(gun));
        int far = gun.getOrDefault(ModContent.ZERO, Zero.usual(zoom));
        int clicks = gun.getOrDefault(ModContent.WINDAGE, 0);
        switch (act) {
            case ZERO_UP -> far = Zero.step(zoom, far, 1);
            case ZERO_DOWN -> far = Zero.step(zoom, far, -1);
            // only a magnified sight has a windage knob
            case WIND_LEFT -> clicks = zoom > 1 ? Math.max(-Zero.CLICKS, clicks - 1) : 0;
            default -> clicks = zoom > 1 ? Math.min(Zero.CLICKS, clicks + 1) : 0;
        }
        gun.set(ModContent.ZERO, far);
        gun.set(ModContent.WINDAGE, clicks);
        String windage = zoom > 1 ? "  " + (clicks < 0 ? "L " : clicks > 0 ? "R " : "") + Math.abs(clicks) / 2.0 : "";
        player.sendOverlayMessage(net.minecraft.network.chat.Component.literal(far + " m" + windage));
        sound(player, "mode", .3F, 1.6F);
    }

    /** A direction turned by a random angle, most often a small one. */
    private static Vec3 strayed(Vec3 way, Vec3 side, Vec3 up, double angle, RandomSource random) {
        double off = Math.tan(Math.min(1.2, Math.abs(random.nextGaussian()) * angle));
        double around = random.nextDouble() * Math.PI * 2;
        return way.add(side.scale(Math.cos(around) * off)).add(up.scale(Math.sin(around) * off)).normalize();
    }

    /** Meters a second: a slower bullet makes no crack of its own. */
    private static final float SOUND = 340;

    /** What the shot looks and sounds like, and who hears it. */
    private static void effects(LivingEntity player, PartTree tree, GunStats stats, Round round, boolean aiming) {
        ServerLevel level = (ServerLevel) player.level();
        boolean quiet = GunStats.has(tree, "suppressor");
        boolean compact = quiet && GunStats.has(tree, "suppressor_compact");
        boolean brake = !quiet && GunStats.has(tree, "muzzle_brake");
        boolean soft = !quiet && GunStats.has(tree, "muzzle_soft");
        boolean subsonic = round.speed() * round.velocity() < SOUND;
        float loud = stats.noise() * round.noise();
        String gunId = GunParts.known(tree.part()).gun();
        SoundEvent shot = quiet ? ModContent.sound("suppressed_" + round.caliberName(), "shot_suppressed") : ModContent.sound("shot_" + gunId, "shot_iw4");
        float baseVol = quiet ? Math.max(.6F, loud / 24) : Math.max(1, loud / 16);
        float muzzleVol = compact ? baseVol * 1.15F : brake ? baseVol * 1.08F : soft ? baseVol * .92F : baseVol;
        if (quiet && subsonic) {
            muzzleVol *= .78F;
        }
        float pitch = .95F + level.getRandom().nextFloat() * .1F;
        if (compact) {
            pitch += .08F;
        } else if (brake) {
            pitch += .04F;
        } else if (soft) {
            pitch -= .03F;
        }
        if (quiet && subsonic) {
            pitch -= .07F;
        }
        if (quiet || !Gear.loudLayered(level, player, round.caliberName(), muzzleVol, pitch)) {
            Gear.loud(level, player, shot, muzzleVol, pitch);
        }
        if (quiet) {
            // subtle mechanical action layer behind the suppressed puff so each platform keeps its identity
            level.playSound(null, player, ModContent.sound("rack_" + gunId, "rack"), player.getSoundSource(), .22F, .98F + level.getRandom().nextFloat() * .06F);
        }
        Muzzle muzzle = Muzzle.of(tree, aiming, player);
        // smoke is left where the barrel is now, partway if the gun is on its way up or down
        Vec3 smoke = muzzle.world(player);
        if (player instanceof ServerPlayer holder && ALL.get(holder.getUUID()) instanceof Shooter shooter) {
            float t = shooter.raised * shooter.raised * (3 - 2 * shooter.raised);
            smoke = Muzzle.of(tree, false, player).world(player).lerp(Muzzle.of(tree, true, player).world(player), t);
        }
        // thinner while aiming: automatic fire would fog up the sight
        Effects.play(level, quiet ? "suppressor_smoke" : "muzzle_smoke", smoke, aiming ? Map.of("intensity", .3, "radius", .12, "count", 3, "life", 9) : Map.of());
        if (!quiet && level.getEntity(player.getId()) == player) {
            // a machine that acts as a player is not in the world, and has no hand to draw at
            Muzzle flash = Muzzle.of(tree, false, player); // the holder's game moves it to where the gun is
            ArcEffects.preset("bullet").from(flash.anchor(player, 0)).to(flash.anchor(player, .35)).color(0xFFB040).width(.55F).life(4).light(7).silent().play(level);
        }
        float volume = quiet ? Math.max(.6F, loud / 24) : Math.max(1, loud / 16);
        com.itmecasey.oa.api.Armory.shot(level, player, player.position(), round.caliber(), quiet, round.speed() * round.velocity() < SOUND, shot, shot.getRange(volume));
        Hearing.bang(level, player.position(), (quiet ? .12 : 1) * Math.min(1.5, loud / 72));
        double radius = loud * OaConfig.noise.get();
        if (radius > 0) {
            Noise.shot(level, player, radius);
            level.gameEvent(player, GameEvent.PROJECTILE_SHOOT, player.position());
        }
    }

    private static void finish(ServerPlayer player, Shooter shooter, ItemStack gun, Doing done) {
        if (done == Doing.STRIKE || done == Doing.CHECK) {
            return;
        }
        GunState state = GunItem.state(gun);
        PartTree tree = GunItem.tree(gun);
        Inventory inventory = player.getInventory();
        if (done == Doing.RACK) {
            if (!state.chamber().isEmpty() && state.jam() == GunState.Jam.NONE) {
                give(player, Rounds.stack(state.chamber(), 1));
            }
            GunItem.setState(gun, state.withJam(GunState.Jam.NONE).feed());
            return;
        }
        if (done == Doing.CYCLE) {
            if (Feed.hungry(state, GunItem.magazine(tree))) {
                GunItem.setState(gun, state.feed());
            }
            return;
        }
        if (done == Doing.LOAD) {
            load(player, shooter, gun, tree, state);
            return;
        }
        GunBuild.Spot spot = GunBuild.magazine(tree);
        if (spot == null) {
            return;
        }
        if (done == Doing.MAGAZINE_OUT) {
            GunBuild.Change change = GunBuild.unmount(tree, spot.path());
            if (change != null) {
                put(player, Magazines.apply(gun, change, ItemStack.EMPTY, List.of()));
            }
            return;
        }
        int from = fullest(player, tree, state);
        GunState loaded;
        if (from >= 0) {
            ItemStack source = Pouches.get(player, from);
            ItemStack magazine = source.copyWithCount(1);
            GunBuild.Change change = mount(tree, spot, Rounds.id(magazine));
            if (change == null) {
                return;
            }
            source.shrink(1);
            Pouches.set(player, from, source);
            Magazines.Changed changed = Magazines.apply(gun, change, magazine, spot.path());
            if (from >= Pouches.FIRST && source.isEmpty() && changed.removed().size() == 1) {
                // the old one goes where the new one was
                Pouches.set(player, from, changed.removed().getFirst());
                changed = new Magazines.Changed(changed.gun(), List.of());
            }
            gun = put(player, changed);
            loaded = GunItem.state(gun);
        } else {
            GunPart magazine = GunItem.magazine(tree);
            if (!refills(player, magazine)) {
                return;
            }
            String last = state.rounds().isEmpty() ? state.chamber() : state.rounds().getLast();
            loaded = state.withRounds(Collections.nCopies(magazine.capacity(), Round.of(last) == null ? Rounds.plain(magazine.caliber()) : last));
        }
        boolean racked = loaded.chamber().isEmpty();
        if (racked) {
            loaded = loaded.feed();
        }
        GunItem.setState(gun, loaded);
        if (racked) {
            empties(player, gun, 0);
        }
        magazineSound(player, tree, "in");
        script(player, "reload", tree, loaded.chamber(), "", loaded.rounds().size());
    }

    /** One loose round goes in, and the next one is started while there is room and another round. */
    private static void load(ServerPlayer player, Shooter shooter, ItemStack gun, PartTree tree, GunState state) {
        GunPart magazine = GunItem.magazine(tree);
        int from = Feed.room(state, magazine) ? source(player, magazine) : -1;
        boolean free = Feed.room(state, magazine) && refills(player, magazine);
        if (from < 0 && !free) {
            loaded(player, gun, tree);
            return;
        }
        String last = state.rounds().isEmpty() ? state.chamber() : state.rounds().getLast();
        ItemStack taken = free ? ItemStack.EMPTY : Pouches.get(player, from);
        String round = !free ? Rounds.takeOne(taken) : Round.of(last) == null ? Rounds.plain(magazine.caliber()) : last;
        if (!free) {
            Pouches.set(player, from, taken);
        }
        GunState after = Feed.insert(state, magazine, round);
        GunItem.setState(gun, after);
        gunSound(player, tree, "load_round");
        if (Feed.room(after, magazine) && (free || source(player, magazine) >= 0)) {
            start(player, shooter, Doing.LOAD, loadTime(player, tree));
        } else {
            loaded(player, gun, tree);
        }
    }

    /** The last loose round is in: a cylinder closes, and scripts hear about it once. */
    private static void loaded(ServerPlayer player, ItemStack gun, PartTree tree) {
        if (Feed.cylinder(GunItem.magazine(tree))) {
            sound(player, "cylinder_in", .7F, 1);
        }
        GunState state = GunItem.state(gun);
        script(player, "reload", tree, Feed.next(state, GunItem.magazine(tree)), "", state.rounds().size());
    }

    /** Mounting the same kind of magazine again is a swap too, which the bench has no use for. */
    static GunBuild.@Nullable Change mount(PartTree tree, GunBuild.Spot spot, String magazine) {
        if (!magazine.equals(spot.part())) {
            return GunBuild.mount(tree, spot, magazine);
        }
        return new GunBuild.Change(tree, List.of(magazine), List.of(spot.path()));
    }

    private static ItemStack put(ServerPlayer player, Magazines.Changed changed) {
        player.getInventory().setItem(player.getInventory().getSelectedSlot(), changed.gun());
        changed.removed().forEach(stack -> give(player, stack));
        return changed.gun();
    }

    private static void give(ServerPlayer player, ItemStack stack) {
        player.getInventory().placeItemBackInInventory(stack, Prediction.SERVER_ONLY);
    }

    /** A sound of handling this gun: its own where it has one. */
    static void gunSound(LivingEntity player, PartTree gun, String name) {
        player.level().playSound(null, player, ModContent.sound(name + "_" + GunParts.known(gun.part()).gun(), name), player.getSoundSource(), .7F, 1);
    }

    private static final List<String> MAG_MATERIALS = List.of("metal", "polymer", "bakelite", "wood", "drum", "box");

    /** Magazine insert/remove foley by magazine material tag, falling back to the gun's handling sound. */
    static void magazineSound(LivingEntity player, PartTree gun, String dir) {
        GunPart mag = GunItem.magazine(gun);
        if (mag != null) {
            for (String mat : MAG_MATERIALS) {
                if (mag.has("mag_" + mat)) {
                    SoundEvent event = ModContent.sound("mag_" + dir + "_" + mat);
                    if (event != null) {
                        player.level().playSound(null, player, event, player.getSoundSource(), .7F, .97F + player.getRandom().nextFloat() * .06F);
                        return;
                    }
                }
            }
        }
        gunSound(player, gun, "magazine_" + dir);
    }

    static void sound(LivingEntity player, String name, float volume, float pitch) {
        player.level().playSound(null, player, ModContent.sound(name), player.getSoundSource(), volume, pitch);
    }

    /** What scripts are told: the player's name, or nothing for a mob. */
    static String name(LivingEntity shooter) {
        return shooter instanceof ServerPlayer player ? player.getGameProfile().name() : "";
    }

    static void script(LivingEntity player, String event, PartTree gun, String round, String target, double value) {
        if (ScriptEvents.heard(event)) {
            ScriptEvents.fire(new ScriptEvents.Event(event, name(player), player.level().dimension().identifier().toString(), player.getX(), player.getY(), player.getZ(),
                    gun.part(), round, target, value, 0, false));
        }
    }

}
