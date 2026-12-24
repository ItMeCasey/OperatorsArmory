package com.itmecasey.oa.fire;

import com.itmecasey.arceffects.api.Anchor;
import com.itmecasey.arceffects.api.ArcEffects;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.Flight;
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
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Prediction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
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
    private static final float HEAT = .017F;
    private static final double LAMP_RANGE = 48;
    /** A pull of the trigger is forgotten after this many ticks. */
    private static final int PULL = 4;
    private static final Map<UUID, Shooter> ALL = new HashMap<>();

    /** The timed things. RELOAD swaps magazines, RACK throws out what is in the chamber and feeds the next round, MAGAZINE_OUT takes the magazine off. */
    public enum Doing {
        NOTHING, RELOAD, RACK, MAGAZINE_OUT
    }

    private static final class Shooter {
        boolean trigger;
        boolean aiming;
        long pulled = Long.MIN_VALUE / 2;
        double next;
        Doing doing = Doing.NOTHING;
        long until;
        int slot = -1;
        @Nullable PartTree gun;
        @Nullable UUID laser;
        @Nullable UUID lamp;
        int lampParts;
    }

    private Shooters() {
    }

    public static void clear() {
        ALL.clear();
    }

    public static void leave(ServerPlayer player) {
        Shooter shooter = ALL.remove(player.getUUID());
        if (shooter != null) {
            lights(player, shooter, ItemStack.EMPTY);
        }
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
                if (shooter.doing == Doing.NOTHING && canRack(gun)) {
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
            case LAMP -> {
                PartTree tree = GunItem.tree(gun);
                if (GunStats.has(tree, "laser") || GunStats.has(tree, "light")) {
                    GunItem.setState(gun, GunItem.state(gun).withLamp(!GunItem.state(gun).lamp()));
                    sound(player, "mode", .4F, 1.4F);
                }
            }
        }
    }

    private static boolean usable(ServerPlayer player) {
        return player.isAlive() && !player.isSpectator() && !player.isSleeping();
    }

    /** Two rounds stuck in the gun stay there until the magazine is out. */
    private static boolean canRack(ItemStack gun) {
        return GunItem.state(gun).jam() != GunState.Jam.DOUBLE_FEED || GunItem.magazine(GunItem.tree(gun)) == null;
    }

    /** Does whatever gets the gun firing again: clears a jam, feeds the chamber, or puts in the fullest magazine. */
    private static void reload(ServerPlayer player, Shooter shooter, ItemStack gun) {
        if (shooter.doing != Doing.NOTHING) {
            return;
        }
        GunState state = GunItem.state(gun);
        PartTree tree = GunItem.tree(gun);
        GunPart magazine = GunItem.magazine(tree);
        if (state.jam() != GunState.Jam.NONE) {
            start(player, shooter, canRack(gun) ? Doing.RACK : Doing.MAGAZINE_OUT, canRack(gun) ? RACK_TIME : MAGAZINE_OUT_TIME);
        } else if (state.chamber().isEmpty() && !state.rounds().isEmpty()) {
            start(player, shooter, Doing.RACK, RACK_TIME);
        } else if ((magazine == null || state.rounds().size() < magazine.capacity()) && (fullest(player.getInventory(), tree, state) >= 0 || refills(player, magazine))) {
            start(player, shooter, Doing.RELOAD, Handling.reloadTime(GunParts.known(tree.part()).stat("reload"), GunStats.of(tree), state.chamber().isEmpty()));
        }
    }

    private static boolean refills(ServerPlayer player, @Nullable GunPart magazine) {
        return player.hasInfiniteMaterials() && magazine != null;
    }

    /** The slot of the magazine with the most rounds that fits, if it has more than the one in the gun. */
    private static int fullest(Inventory inventory, PartTree tree, GunState state) {
        GunBuild.Spot spot = Magazines.spot(tree);
        int best = -1;
        int most = GunItem.magazine(tree) == null ? 0 : state.rounds().size();
        if (spot != null) {
            for (int i = 0; i < Inventory.INVENTORY_SIZE; i++) {
                ItemStack stack = inventory.getItem(i);
                if (!stack.isEmpty() && Rounds.in(stack).size() > most && GunParts.fits(Rounds.id(stack), spot.parent(), spot.name(), spot.roll())) {
                    best = i;
                    most = Rounds.in(stack).size();
                }
            }
        }
        return best;
    }

    private static void start(ServerPlayer player, Shooter shooter, Doing doing, int ticks) {
        shooter.doing = doing;
        shooter.until = player.level().getGameTime() + ticks;
        shooter.slot = player.getInventory().getSelectedSlot();
        shooter.gun = GunItem.tree(player.getMainHandItem());
        BarelyCorePayloads.sendToPlayer(player, new ActionPayload(doing.ordinal(), ticks));
        sound(player, doing == Doing.RACK ? "rack" : "magazine_out", .7F, 1);
    }

    private static void stop(ServerPlayer player, Shooter shooter) {
        shooter.doing = Doing.NOTHING;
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
        slow(player, holding ? Handling.slowdown(stats, shooter.aiming, OaConfig.weight.get()) : 0);
        lights(player, shooter, gun);
        long now = player.level().getGameTime();
        if (!holding) {
            if (shooter.doing != Doing.NOTHING) {
                stop(player, shooter);
            }
            ALL.remove(player.getUUID());
            return;
        }
        if (shooter.doing != Doing.NOTHING) {
            if (shooter.slot != player.getInventory().getSelectedSlot() || !GunItem.tree(gun).equals(shooter.gun)) {
                stop(player, shooter);
            } else if (now >= shooter.until) {
                Doing done = shooter.doing;
                shooter.doing = Doing.NOTHING;
                finish(player, gun, done);
            }
            return;
        }
        PartTree tree = GunItem.tree(gun);
        boolean auto = GunItem.mode(tree, GunItem.state(gun)).equals("auto");
        double interval = 1200.0 / Math.max(1, GunParts.known(tree.part()).stat("rpm"));
        while ((auto && shooter.trigger || now - shooter.pulled < PULL) && shooter.next < now + 1) {
            shooter.pulled = Long.MIN_VALUE / 2;
            shooter.next = Math.max(shooter.next, now) + interval;
            if (!fire(player, gun, tree, stats, shooter.aiming, now)) {
                shooter.trigger = false;
                break;
            }
        }
    }

    private static void slow(ServerPlayer player, double share) {
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return;
        }
        AttributeModifier old = speed.getModifier(ModContent.id("gun_weight"));
        if (share == 0 ? old != null : old == null || Math.abs(old.amount() + share) > 1e-6) {
            speed.removeModifier(ModContent.id("gun_weight"));
            if (share > 0) {
                speed.addTransientModifier(new AttributeModifier(ModContent.id("gun_weight"), -share, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
            }
        }
    }

    /** One pull of the trigger. False when nothing came of it. */
    private static boolean fire(ServerPlayer player, ItemStack gun, PartTree tree, GunStats stats, boolean aiming, long now) {
        GunState state = GunItem.state(gun);
        Round round = Round.of(state.chamber());
        float condition = OaConfig.wear.get() ? state.condition() : 1;
        float reliability = GunParts.known(tree.part()).stat("reliability");
        if (state.jam() != GunState.Jam.NONE || round == null || condition <= 0 || stats.velocity() <= 0 || !GunBuild.missing(tree).isEmpty()) {
            sound(player, "dry", .5F, 1);
            return false;
        }
        ServerLevel level = player.level();
        RandomSource random = level.getRandom();
        float heat = OaConfig.heat.get() ? state.heatNow(now) : 0;
        GunState.Jam jam = OaConfig.jams.get() && random.nextFloat() < Handling.jamChance(condition, heat, reliability) ? Handling.jam(random.nextFloat()) : GunState.Jam.NONE;
        if (jam != GunState.Jam.NONE) {
            script(player, "jam", tree, round.id(), jam.name().toLowerCase(Locale.ROOT), 0);
        }
        if (jam == GunState.Jam.MISFIRE) {
            GunItem.setState(gun, state.withJam(jam));
            sound(player, "dry", .7F, .8F);
            return false;
        }
        double moving = player.getKnownMovement().horizontalDistance() / .28;
        Handling.Stance stance = new Handling.Stance(aiming, player.isCrouching(), !player.onGround() && !player.isPassenger() && !player.isInWater(), (float) moving);
        boolean laser = state.lamp() && GunStats.has(tree, "laser");
        double stray = Math.toRadians(Handling.spread(stats, stance, laser, heat, OaConfig.wear.get() ? state.wear() : 0)) / 2;
        Vec3 look = player.getLookAngle();
        Vec3 side = Math.abs(look.y) > .99 ? new Vec3(1, 0, 0) : look.cross(new Vec3(0, 1, 0)).normalize();
        Vec3 up = side.cross(look);
        double off = Math.tan(Math.min(1.2, Math.abs(random.nextGaussian()) * stray));
        double around = random.nextDouble() * Math.PI * 2;
        Vec3 way = look.add(side.scale(Math.cos(around) * off)).add(up.scale(Math.sin(around) * off)).normalize();
        Bullets.fire(level, player, tree.part(), round, player.getEyePosition(), way.scale(Flight.perTick(stats.velocity() * round.velocity())));

        GunState after = state;
        if (OaConfig.heat.get()) {
            after = after.withHeat(heat + HEAT * round.heat(), now);
        }
        if (OaConfig.wear.get() && !player.hasInfiniteMaterials()) {
            after = after.withWear(after.wear() + round.wear() / Math.max(1, GunParts.known(tree.part()).stat("durability")));
        }
        GunItem.setState(gun, jam == GunState.Jam.NONE ? after.feed() : after.withChamber("").withJam(jam));

        float up1 = (float) (Handling.climb(stats, stance) * (.85 + random.nextFloat() * .3) * OaConfig.recoil.get());
        float side1 = (float) (Handling.sway(stats, stance) * (random.nextFloat() * 2 - 1) * OaConfig.recoil.get());
        BarelyCorePayloads.sendToPlayer(player, new ShotPayload(up1, side1));
        effects(player, tree, stats, round, aiming);
        script(player, "shot", tree, round.id(), "", 0);
        return true;
    }

    /** What the shot looks and sounds like, and who hears it. */
    private static void effects(ServerPlayer player, PartTree tree, GunStats stats, Round round, boolean aiming) {
        ServerLevel level = player.level();
        boolean quiet = GunStats.has(tree, "suppressor");
        float loud = stats.noise() * round.noise();
        String name = quiet ? "shot_suppressed" : "shot_" + GunParts.known(tree.part()).gun();
        level.playSound(null, player, ModContent.sound(name), SoundSource.PLAYERS, quiet ? Math.max(.6F, loud / 24) : Math.max(1, loud / 16), .95F + level.getRandom().nextFloat() * .1F);
        Muzzle muzzle = Muzzle.of(tree, aiming);
        // thinner while aiming: automatic fire would fog up the sight
        Effects.play(level, quiet ? "suppressor_smoke" : "muzzle_smoke", muzzle.world(player), aiming ? Map.of("intensity", .3, "radius", .12, "count", 3, "life", 9) : Map.of());
        if (!quiet && level.getEntity(player.getId()) == player) {
            // a machine that acts as a player is not in the world, and has no hand to draw at
            ArcEffects.preset("bullet").from(muzzle.anchor(player, 0)).to(muzzle.anchor(player, .35)).color(0xFFB040).width(.55F).life(4).light(7).silent().play(level);
        }
        double radius = loud * OaConfig.noise.get();
        if (radius > 0) {
            Noise.heard(level, player, radius);
            level.gameEvent(player, GameEvent.PROJECTILE_SHOOT, player.position());
        }
    }

    private static void finish(ServerPlayer player, ItemStack gun, Doing done) {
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
        GunBuild.Spot spot = Magazines.spot(tree);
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
        int from = fullest(inventory, tree, state);
        GunState loaded;
        if (from >= 0) {
            ItemStack magazine = inventory.getItem(from).copyWithCount(1);
            GunBuild.Change change = mount(tree, spot, Rounds.id(magazine));
            if (change == null) {
                return;
            }
            inventory.getItem(from).shrink(1);
            gun = put(player, Magazines.apply(gun, change, magazine, spot.path()));
            loaded = GunItem.state(gun);
        } else {
            GunPart magazine = GunItem.magazine(tree);
            if (!refills(player, magazine)) {
                return;
            }
            String last = state.rounds().isEmpty() ? state.chamber() : state.rounds().getLast();
            loaded = state.withRounds(Collections.nCopies(magazine.capacity(), Round.of(last) == null ? Rounds.plain(magazine.caliber()) : last));
        }
        if (loaded.chamber().isEmpty()) {
            loaded = loaded.feed();
        }
        GunItem.setState(gun, loaded);
        sound(player, "magazine_in", .7F, 1);
        script(player, "reload", tree, loaded.chamber(), "", loaded.rounds().size());
    }

    /** Mounting the same kind of magazine again is a swap too, which the bench has no use for. */
    private static GunBuild.@Nullable Change mount(PartTree tree, GunBuild.Spot spot, String magazine) {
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

    /** The laser and the lamp are effects that last until they are stopped. */
    private static void lights(ServerPlayer player, Shooter shooter, ItemStack gun) {
        PartTree tree = GunItem.isGun(gun) && GunItem.state(gun).lamp() ? GunItem.tree(gun) : null;
        GunParts.Placed laser = tree == null ? null : GunStats.find(tree, "laser");
        GunParts.Placed lamp = tree == null ? null : GunStats.find(tree, "light");
        int now = laser == null && lamp == null ? 0 : Objects.hash(tree, player.level().dimension(), shooter.aiming);
        if (now == shooter.lampParts || player.level().getEntity(player.getId()) != player) {
            return;
        }
        shooter.lampParts = now;
        ServerLevel level = player.level();
        if (shooter.laser != null) {
            ArcEffects.stop(level, player.position(), shooter.laser);
            shooter.laser = null;
        }
        if (shooter.lamp != null) {
            ArcEffects.stop(level, player.position(), shooter.lamp);
            shooter.lamp = null;
        }
        if (laser != null) {
            shooter.laser = ArcEffects.beam("straight", "laser").from(Muzzle.at(tree, laser, shooter.aiming).anchor(player, 0)).to(Anchor.look(player, 48)).color(0xFF2A1A).width(.22F)
                    .intensity(.7F).life(0).silent().play(level);
        }
        if (lamp != null) {
            shooter.lamp = ArcEffects.beam("straight", "laser").from(Anchor.look(player, LAMP_RANGE)).to(Anchor.look(player, LAMP_RANGE)).color(0xFFF2D0).width(0).light(12).life(0).silent().play(level);
        }
    }

    private static void sound(ServerPlayer player, String name, float volume, float pitch) {
        player.level().playSound(null, player, ModContent.sound(name), SoundSource.PLAYERS, volume, pitch);
    }

    private static void script(ServerPlayer player, String event, PartTree gun, String round, String target, double value) {
        if (ScriptEvents.heard(event)) {
            ScriptEvents.fire(new ScriptEvents.Event(event, player.getGameProfile().name(), player.level().dimension().identifier().toString(), player.getX(), player.getY(), player.getZ(),
                    gun.part(), round, target, value, 0, false));
        }
    }

}
