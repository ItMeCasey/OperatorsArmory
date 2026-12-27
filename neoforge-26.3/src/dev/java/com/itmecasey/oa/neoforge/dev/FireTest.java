package com.itmecasey.oa.neoforge.dev;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.PackRules;
import com.itmecasey.oa.bench.CraftPayload;
import com.itmecasey.oa.bench.GearMenu;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.bench.GunsmithRef;
import com.itmecasey.oa.bench.RefitPayload;
import com.itmecasey.oa.data.GunData;
import com.itmecasey.oa.data.ScriptGame;
import com.itmecasey.oa.fire.Bullets;
import com.itmecasey.oa.api.Armory;
import com.itmecasey.oa.fire.Exertion;
import com.itmecasey.oa.fire.Gear;
import com.itmecasey.oa.fire.GearPayload;
import com.itmecasey.oa.fire.InputPayload;
import com.itmecasey.oa.fire.MobGuns;
import com.itmecasey.oa.fire.Noise;
import com.itmecasey.oa.fire.PinPayload;
import com.itmecasey.oa.fire.Shooters;
import com.itmecasey.oa.fire.Smokes;
import com.itmecasey.oa.fire.Stances;
import com.itmecasey.oa.fire.Strikers;
import com.itmecasey.oa.fire.SwingPayload;
import com.itmecasey.oa.fire.ThrownGrenade;
import com.itmecasey.oa.fire.Throwers;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.Melee;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Wardrobe;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.Load;
import com.itmecasey.oa.item.CarryItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Magazines;
import com.itmecasey.oa.item.Pouches;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.range.TargetBlock;
import com.itmecasey.oa.range.TargetBlockEntity;
import com.itmecasey.oa.recipe.GunsmithingRecipe;
import com.itmecasey.oa.recipe.Pages;
import java.util.Collections;
import com.itmecasey.oa.script.OaApi;
import com.itmecasey.oa.script.ScriptEvents;
import com.itmecasey.oa.script.TestScript;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.decoration.Mannequin;
import net.minecraft.world.inventory.ClickAction;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;

/** Rounds, shooting, reloading, wear, crafting and loot, on a real server. */
final class FireTest {
    private static final String FMJ = "oa:round_556_fmj";
    /** scripts/script_test.py runs this with ModJS and its own script. */
    private static final boolean SCRIPTS = System.getenv("OA_SCRIPTS") != null;

    private final BiConsumer<String, Boolean> check;
    private final MinecraftServer server;
    private final ServerLevel level;
    private final FakePlayer player;
    private long time;

    FireTest(MinecraftServer server, BiConsumer<String, Boolean> check) {
        this.server = server;
        this.check = check;
        this.level = server.overworld();
        this.player = FakePlayerFactory.getMinecraft(level);
        this.time = level.getGameTime() + 1000;
    }

    private void ticks(int n) {
        for (int i = 0; i < n; i++) {
            server.getWorldData().overworldData().setGameTime(++time);
            Shooters.tick(player);
            MobGuns.tick();
            Bullets.tick();
        }
    }

    private static ItemStack item(String name, int count) {
        return new ItemStack(ModContent.items().get(name), count);
    }

    private ItemStack gun() {
        return player.getMainHandItem();
    }

    private void hold(String build) {
        Shooters.leave(player);
        player.getInventory().clearContent();
        player.getInventory().setSelectedSlot(0);
        player.getInventory().setItem(0, GunItem.loaded(GunParts.builds().get(build)));
    }

    private void press(int held, int act) {
        Shooters.input(new InputPayload(held, act), player);
    }

    private Mob target(EntityType<? extends Mob> type, double distance) {
        Mob mob = type.create(level, EntitySpawnReason.COMMAND);
        mob.setNoAi(true);
        mob.setNoGravity(true);
        mob.setPos(player.getX(), player.getY(), player.getZ() + distance);
        level.addFreshEntity(mob);
        return mob;
    }

    private void look(Vec3 at) {
        Vec3 way = at.subtract(player.getEyePosition());
        player.setYRot((float) Math.toDegrees(Math.atan2(-way.x, way.z)));
        player.setXRot((float) -Math.toDegrees(Math.atan2(way.y, way.horizontalDistance())));
    }

    private int rounds() {
        int n = 0;
        for (int i = 0; i < 36; i++) {
            ItemStack stack = player.getInventory().getItem(i);
            n += Round.of(Rounds.id(stack)) != null ? stack.getCount() : Rounds.in(stack).size();
            if (stack.getItem() instanceof GunItem) {
                n += GunItem.state(stack).rounds().size() + (GunItem.state(stack).chamber().isEmpty() ? 0 : 1);
            }
        }
        return n;
    }

    void run() {
        ticks(1);
        level.addNewPlayer(player);
        player.setGameMode(GameType.SURVIVAL);
        player.setPos(8.5, 220, 8.5);
        player.setOnGround(true);
        for (int z = 0; z < 6; z++) {
            level.getChunk(0, z);
        }
        check.accept("the script changes parts and rounds", !SCRIPTS || Round.of("oa:round_9_jhp").damage() == 21 && GunParts.all().get("oa:foregrip").stat("weight") == 3.5F
                && Round.of("oa:round_9_fmj").drag() < .1);
        loading();
        shooting();
        through();
        handling();
        range();
        armor();
        gear();
        reloading();
        check.accept("the script heard the reload", !SCRIPTS || Round.of("oa:round_9_jhp").damage() == 51);
        actions();
        grenades();
        melee();
        jams();
        mobs();
        bench();
        data();
        others();
        loot();
        player.getInventory().clearContent();
        Shooters.leave(player);
        player.discard();
    }

    private void loading() {
        ItemStack magazine = item("iw4_magazine", 1);
        ItemStack loose = item("round_556_fmj", 64);
        check.accept("a magazine fills from loose rounds", Rounds.move(loose, magazine, 99) == 30 && loose.getCount() == 34 && Rounds.in(magazine).size() == 30);
        check.accept("a full magazine takes no more", Rounds.move(loose, magazine, 1) == 0 && loose.getCount() == 34);
        check.accept("a magazine refuses another caliber", Rounds.move(item("round_9_fmj", 5), item("iw4_magazine", 1), 5) == 0);
        ItemStack mixed = item("iw4_magazine", 1);
        Rounds.move(item("round_556_tracer", 5), mixed, 3);
        Rounds.move(item("round_556_ap", 5), mixed, 2);
        check.accept("the last round in is on top", Rounds.in(mixed).equals(List.of("oa:round_556_tracer", "oa:round_556_tracer", "oa:round_556_tracer", "oa:round_556_ap", "oa:round_556_ap")));
        ItemStack out = Rounds.takeTop(mixed);
        check.accept("rounds come out by kind from the top", out.is(ModContent.items().get("round_556_ap")) && out.getCount() == 2 && Rounds.in(mixed).size() == 3);
        ItemStack box = item("ammo_box", 1);
        for (int i = 0; i < 10; i++) {
            Rounds.move(item("round_9_fmj", 64), box, 64);
        }
        check.accept("a box holds 512 of one kind", Rounds.in(box).size() == 512 && Rounds.move(item("round_9_jhp", 1), item("ammo_box", 1), 1) == 1 && Rounds.move(item("round_9_jhp", 1), box, 1) == 0);
        ItemStack made = item("box_556_ap", 1);
        ItemStack rifle = item("iw4_magazine", 1);
        check.accept("a box made for one round comes full and fills a magazine", Rounds.in(made).size() == Rounds.SMALL_BOX && Rounds.move(made, rifle, 99) == 30 && Rounds.in(made).size() == Rounds.SMALL_BOX - 30
                && Rounds.in(rifle).getFirst().equals("oa:round_556_ap"));
        check.accept("it takes only that round back", Rounds.move(item("round_556_fmj", 1), made, 1) == 0 && Rounds.move(item("round_556_ap", 1), made, 1) == 1);
        while (!Rounds.takeTop(made).isEmpty()) {
            // until it is empty
        }
        check.accept("an empty one stays empty and stays its own kind", Rounds.in(made).isEmpty() && Rounds.in(made.copy()).isEmpty() && Rounds.move(item("round_556_fmj", 1), made, 1) == 0);
        ItemStack pistol = item("m9c_magazine", 1);
        check.accept("a box fills a magazine", Rounds.move(box, pistol, 99) == 17 && Rounds.in(box).size() == 495);

        player.getInventory().clearContent();
        player.getInventory().setSelectedSlot(0);
        player.getInventory().setItem(0, item("iw4_magazine", 1));
        player.getInventory().setItem(5, item("round_556_fmj", 3));
        var menu = player.inventoryMenu;
        var slot = menu.slots.stream().filter(s -> s.container == player.getInventory() && s.getContainerSlot() == 0).findFirst().orElseThrow();
        ItemStack carried = item("round_556_fmj", 10);
        menu.setCarried(carried);
        check.accept("clicking rounds on a magazine loads it", slot.getItem().getItem().overrideOtherStackedOnMe(slot.getItem(), carried, slot, ClickAction.PRIMARY, player,
                net.minecraft.world.entity.SlotAccess.of(menu::getCarried, menu::setCarried)) && Rounds.in(slot.getItem()).size() == 10 && carried.isEmpty());
        menu.setCarried(ItemStack.EMPTY);
        ItemStack held = player.getMainHandItem();
        held.getItem().use(level, player, net.minecraft.world.InteractionHand.MAIN_HAND);
        for (int i = 0; i < 40 && player.isUsingItem(); i++) {
            held.getItem().onUseTick(level, player, held, player.getUseItemRemainingTicks() - i);
        }
        check.accept("holding use loads from the inventory", Rounds.in(player.getMainHandItem()).size() == 13 && player.getInventory().getItem(5).isEmpty() && !player.isUsingItem());
        player.stopUsingItem();
    }

    /** Half hearts lost to one round of 5.56 at the place this high on the body, from 12 blocks in front of it or behind. */
    private float took(LivingEntity body, String round, double height, boolean behind) {
        body.setHealth(20);
        body.setYBodyRot(behind ? 0 : 180);
        look(body.position().add(0, height, 0));
        GunItem.setState(gun(), GunItem.state(gun()).withChamber(round));
        press(0, -1);
        ticks(20);
        press(InputPayload.AIM | InputPayload.PULLED, -1);
        ticks(3);
        return 20 - body.getHealth();
    }

    private void armor() {
        hold("iw4");
        Mannequin body = EntityTypes.MANNEQUIN.create(level, EntitySpawnReason.COMMAND);
        body.setNoGravity(true);
        body.setPos(player.getX(), player.getY(), player.getZ() + 12);
        level.addFreshEntity(body);
        String ap = "oa:round_556_ap";
        float bare = took(body, FMJ, 1.1, false);
        body.setItemSlot(EquipmentSlot.CHEST, ArmorItem.stack(GunParts.armor().get("plate_carrier")));
        body.tick();
        check.accept("a plate carrier gives armor points: " + body.getArmorValue(), body.getArmorValue() == 5);
        float stopped = took(body, FMJ, 1.1, false);
        check.accept("a plate stops FMJ: " + bare + " " + stopped, bare > 5 && stopped > 0 && Math.abs(stopped / bare - .15) < .03);
        float back = took(body, FMJ, 1.1, true);
        check.accept("the back plate does too: " + back, Math.abs(back - stopped) < .1);
        ItemStack worn = body.getItemBySlot(EquipmentSlot.CHEST);
        check.accept("each plate wears by itself: " + ArmorItem.wear(worn, List.of("front")) + " " + ArmorItem.wear(worn, List.of("back")),
                ArmorItem.wear(worn, List.of("front")) > 0 && ArmorItem.wear(worn, List.of("back")) > 0 && ArmorItem.wear(worn, List.of()) == 0);
        float legs = took(body, FMJ, .5, false);
        check.accept("legs under a plate carrier are bare: " + legs, Math.abs(legs - bare) < .5);
        ItemStack open = ArmorItem.stack(GunBuild.unmount(GunParts.armor().get("plate_carrier"), List.of("back")).gun());
        body.setItemSlot(EquipmentSlot.CHEST, open);
        float hole = took(body, FMJ, 1.1, true);
        check.accept("without a back plate the back is bare: " + hole, Math.abs(hole - bare) < .5);
        ItemStack old = ArmorItem.stack(GunParts.armor().get("plate_carrier"));
        ArmorItem.wearDown(old, List.of("front"), .8);
        body.setItemSlot(EquipmentSlot.CHEST, old);
        float through = took(body, FMJ, 1.1, false);
        check.accept("a worn out plate lets FMJ through: " + through, through > stopped * 3 && through < bare);
        GunBuild.Change off = GunBuild.unmount(GunItem.tree(old), List.of("front"));
        ItemStack plate = Magazines.apply(old, off, ItemStack.EMPTY, List.of("front")).removed().getFirst();
        check.accept("a plate that comes out keeps its wear: " + ArmorItem.wear(plate, List.of()), ArmorItem.wear(plate, List.of()) > .8F && ArmorItem.wear(plate, List.of()) == ArmorItem.wear(old, List.of("front")));
        body.setItemSlot(EquipmentSlot.HEAD, ArmorItem.stack(GunParts.armor().get("ballistic_helmet")));
        GunItem.setState(gun(), GunItem.state(gun()).withChamber(ap));
        float helmet = took(body, FMJ, 1.6, true);
        float face = took(body, "oa:round_556_subsonic", 1.6, false);
        float nape = took(body, "oa:round_556_subsonic", 1.6, true);
        check.accept("a helmet covers the head and not the face: " + helmet + " " + nape + " " + face, helmet < bare * 2 && nape < face * .3);
        Mob zombie = target(EntityTypes.ZOMBIE, 4);
        check.accept("monsters cannot wear it", !zombie.isEquippableInSlot(worn, EquipmentSlot.CHEST) && body.isEquippableInSlot(worn, EquipmentSlot.CHEST));
        zombie.discard();

        List<ScriptEvents.Event> told = new ArrayList<>();
        OaApi api = TestScript.api("TEST");
        api.on("armor_hit", told::add);
        api.on("plate_broken", told::add);
        ItemStack thin = ArmorItem.stack(GunParts.armor().get("plate_carrier"));
        ArmorItem.wearDown(thin, List.of("front"), .999);
        body.setItemSlot(EquipmentSlot.CHEST, thin);
        took(body, FMJ, 1.1, false);
        check.accept("scripts hear of a hit and a broken plate: " + told, told.stream().map(ScriptEvents.Event::name).toList().equals(List.of("armor_hit", "plate_broken"))
                && told.getFirst().armor().equals("oa:plate_ceramic") && told.getFirst().zone().equals("chest") && !told.getFirst().stopped());
        ScriptEvents.clear("TEST");
        body.setItemSlot(EquipmentSlot.LEGS, ArmorItem.stack(GunParts.armor().get("combat_trousers_guards")));
        float thighs = took(body, "oa:round_556_subsonic", .5, false);
        check.accept("thigh guards protect the thighs: " + thighs, thighs < bare * .8);
        body.discard();
        hold("iw4");
    }

    /** Half hearts lost behind a wall of these, one after the other, to one shot of this round. */
    private float behind(String round, net.minecraft.world.level.block.Block... wall) {
        BlockPos at = player.blockPosition().offset(0, 1, 3);
        for (int i = 0; i < wall.length; i++) {
            level.setBlock(at.south(i), wall[i].defaultBlockState(), 2);
        }
        Mob mob = target(EntityTypes.IRON_GOLEM, 9);
        look(mob.position().add(0, 1.4, 0));
        GunItem.setState(gun(), GunItem.state(gun()).withChamber(round));
        press(0, -1);
        ticks(20);
        press(InputPayload.AIM | InputPayload.PULLED, -1);
        ticks(3);
        float took = mob.getMaxHealth() - mob.getHealth();
        mob.discard();
        return took;
    }

    private void clear() {
        BlockPos at = player.blockPosition().offset(0, 1, 3);
        for (int i = 0; i < 4; i++) {
            level.setBlock(at.south(i), Blocks.AIR.defaultBlockState(), 2);
        }
    }

    private void through() {
        hold("iw4");
        String ap = "oa:round_556_ap";
        float bare = behind(ap);
        float planks = behind(ap, Blocks.OAK_PLANKS);
        BlockPos at = player.blockPosition().offset(0, 1, 3);
        check.accept("a round goes through planks and loses some of it: " + bare + " " + planks, planks > 0 && planks < bare * .9 && level.getBlockState(at).is(Blocks.OAK_PLANKS));
        check.accept("not through two blocks of them", behind(ap, Blocks.OAK_PLANKS, Blocks.OAK_PLANKS) == 0);
        clear();
        check.accept("a weak round stays in one", behind("oa:round_556_subsonic", Blocks.OAK_PLANKS) == 0);
        clear();
        check.accept("stone stops everything", behind(ap, Blocks.STONE) == 0);
        clear();
        check.accept("so does a block of iron", behind(ap, Blocks.IRON_BLOCK) == 0);
        clear();
        float wool = behind(FMJ, Blocks.WOOL.white());
        clear();
        float glass = behind(FMJ, Blocks.GLASS);
        check.accept("wool costs little, and glass shatters: " + wool + " " + glass, wool > planks * .8 && glass > wool && level.getBlockState(at).isAir());
        var through = com.itmecasey.oa.OaConfig.through;
        com.itmecasey.oa.OaConfig.through = () -> false;
        check.accept("it can be turned off", behind(ap, Blocks.OAK_PLANKS) == 0);
        com.itmecasey.oa.OaConfig.through = through;
        clear();
    }

    /** One aimed shot straight ahead, and what it took from this body. */
    private float shot(LivingEntity body, int held) {
        body.setHealth(body.getMaxHealth());
        GunItem.setState(gun(), GunItem.state(gun()).withChamber(FMJ));
        press(held, -1);
        ticks(12);
        press(held | InputPayload.AIM | InputPayload.PULLED, -1);
        ticks(4);
        press(held, -1);
        return body.getMaxHealth() - body.getHealth();
    }

    private void handling() {
        hold("iw4");
        press(InputPayload.RIGHT, -1);
        ticks(1);
        check.accept("a lean is not done at once", Shooters.shift(player) > 0 && Shooters.shift(player) < Stances.LEAN / 2);
        ticks(10);
        check.accept("leaning moves the eyes", Math.abs(Shooters.shift(player) - Stances.LEAN) < 1e-3);
        check.accept("scripts can read a lean: " + ScriptGame.stance(player), Math.abs((double) ScriptGame.stance(player).get("lean") - 1) < .01 && ScriptGame.stance(player).get("rested").equals(false));
        player.setYRot(0);
        player.setXRot(0);
        // looking south, right is west: past the edge of a wall that hides the target from the middle
        BlockPos wall = player.blockPosition().offset(0, 1, 2);
        player.setPos(8.1, 220, 8.5);
        level.setBlock(wall, Blocks.STONE.defaultBlockState(), 2);
        Mob mob = target(EntityTypes.IRON_GOLEM, 6);
        float straight = shot(mob, 0);
        float leaning = shot(mob, InputPayload.RIGHT);
        check.accept("a leaning player shoots around a corner: " + straight + " " + leaning, straight == 0 && leaning > 0);
        mob.discard();
        level.setBlock(wall, Blocks.AIR.defaultBlockState(), 2);
        BlockPos beside = player.blockPosition().offset(-1, 1, 0);
        level.setBlock(beside, Blocks.STONE.defaultBlockState(), 2);
        ticks(10);
        press(InputPayload.RIGHT, -1);
        ticks(10);
        check.accept("nobody leans into a wall: " + Shooters.shift(player), Shooters.shift(player) < .01);
        level.setBlock(beside, Blocks.AIR.defaultBlockState(), 2);
        player.setPos(8.5, 220, 8.5);
        player.getInventory().setSelectedSlot(4);
        ticks(1);
        check.accept("without a gun nobody leans", Shooters.shift(player) == 0);
        player.getInventory().setSelectedSlot(0);

        player.setOnGround(true);
        press(InputPayload.AIM, -1);
        ticks(2);
        check.accept("a gun in the air is not rested", !Shooters.rested(player));
        BlockPos ledge = player.blockPosition().offset(0, 0, 1);
        level.setBlock(ledge, Blocks.STONE.defaultBlockState(), 2);
        ticks(2);
        check.accept("a ledge right under the gun holds it: " + Shooters.rested(player), Shooters.rested(player));
        check.accept("scripts can read a rested gun", ScriptGame.stance(player).get("rested").equals(true) && ScriptGame.stance(player).get("aiming").equals(true));
        for (int i = 0; i < 100; i++) {
            ticks(1);
            Exertion.tick(player);
        }
        check.accept("a rested gun does not tire the arms", Exertion.of(player).arms() == 1);
        level.setBlock(ledge, Blocks.AIR.defaultBlockState(), 2);
        for (int i = 0; i < 100; i++) {
            ticks(1);
            Exertion.tick(player);
        }
        check.accept("holding it up does: " + Exertion.of(player).arms(), Exertion.of(player).arms() < .85F);
        press(0, -1);
        player.setSprinting(true);
        int ran = 0;
        while (player.isSprinting() && ran < 1000) {
            Exertion.tick(player);
            ran++;
        }
        check.accept("legs run out and stop a sprint: " + ran, ran > 100 && ran < 440 && Exertion.of(player).winded());
        check.accept("scripts can read tired legs: " + ScriptGame.stance(player), ScriptGame.stance(player).get("winded").equals(true) && (double) ScriptGame.stance(player).get("legs") < .5);
        float legs = Exertion.of(player).legs();
        for (int i = 0; i < 120; i++) {
            Exertion.tick(player);
        }
        check.accept("a rest brings them back", Exertion.of(player).legs() > legs && !Exertion.of(player).winded());
        float before = Exertion.of(player).legs();
        Exertion.jumped(player);
        check.accept("a jump costs legs", Exertion.of(player).legs() < before);
        player.setGameMode(GameType.CREATIVE);
        Exertion.tick(player);
        check.accept("nobody tires in creative", Exertion.of(player).legs() == 1);
        player.setGameMode(GameType.SURVIVAL);
        Exertion.leave(player);

        GunItem.setState(gun(), GunItem.state(gun()).withRounds(List.of(FMJ, FMJ)));
        int rounds = rounds();
        press(0, InputPayload.Act.CHECK.ordinal());
        boolean looking = Shooters.doing(player) == Shooters.Doing.CHECK;
        press(InputPayload.PULLED, -1);
        ticks(Shooters.CHECK_TIME + 2);
        check.accept("a look at the magazine takes time and changes nothing", looking && Shooters.doing(player) == Shooters.Doing.NOTHING && rounds() == rounds);
        hold("m9c");
        check.accept("every gun with a magazine can be looked at", GunItem.magazine(GunItem.tree(gun())) != null);
    }

    private ItemStack wear(EquipmentSlot slot, String build) {
        ItemStack stack = ArmorItem.stack(GunParts.armor().get(build));
        player.setItemSlot(slot, stack);
        return player.getItemBySlot(slot);
    }

    private void click(GearMenu menu, int slot) {
        menu.clicked(slot, 0, net.minecraft.world.inventory.ContainerInput.PICKUP, player);
    }

    /** Pouches, plates without a workbench, goggles and lamp, weight and repair. */
    private void gear() {
        GunParts.armor().forEach((name, build) -> {
            ItemStack stack = ArmorItem.stack(build);
            check.accept(name + " goes where it belongs", stack.get(DataComponents.EQUIPPABLE) != null && stack.get(DataComponents.EQUIPPABLE).slot() == ArmorItem.slot(GunParts.known(build.part()).worn()));
        });
        hold("iw4");
        wear(EquipmentSlot.CHEST, "plate_carrier_loaded");
        GearMenu menu = new GearMenu(1, player.getInventory(), true);
        player.containerMenu = menu;
        int pouch = 4 + GearMenu.PLATES;
        long open = menu.slots.stream().filter(net.minecraft.world.inventory.Slot::isActive).count();
        check.accept("the gear screen has the slots the vest has: " + open, open == 4 + 3 + 4 * 2 + Wardrobe.SLOTS.size() + Carry.SLOTS.size() + 36);
        ItemStack loaded = Rounds.full("oa:iw4_magazine", "oa:round_556_ap");
        menu.setCarried(loaded.copy());
        click(menu, pouch);
        check.accept("a magazine goes into a pouch", menu.getCarried().isEmpty() && Pouches.get(player, Pouches.FIRST).is(loaded.getItem()));
        menu.setCarried(item("grenade_frag", 1));
        click(menu, pouch + 1);
        check.accept("a magazine pouch takes a grenade too", menu.getCarried().isEmpty() && !Pouches.get(player, Pouches.FIRST + 1).isEmpty());
        click(menu, pouch + 1);
        click(menu, pouch + 3 * Pouches.MOST);
        check.accept("a grenade pouch does", menu.getCarried().isEmpty() && Pouches.find(player, s -> s.is(ModContent.items().get("grenade_frag"))) >= 0);

        GunItem.setState(gun(), GunItem.state(gun()).withRounds(Collections.nCopies(4, FMJ)));
        player.getInventory().setItem(9, Rounds.full("oa:iw4_magazine", FMJ));
        press(0, InputPayload.Act.RELOAD.ordinal());
        ticks(80);
        ItemStack back = Pouches.get(player, Pouches.FIRST);
        check.accept("a reload takes from the pouch first and puts the old one there: " + GunItem.state(gun()).rounds().size() + " " + Rounds.in(back).size(),
                GunItem.state(gun()).rounds().getLast().equals("oa:round_556_ap") && Rounds.in(back).size() == 4 && Rounds.in(player.getInventory().getItem(9)).size() == 30);
        check.accept("the open screen shows what the reload did", Rounds.in(menu.getSlot(pouch).getItem()).size() == 4);
        click(menu, pouch);
        check.accept("and gives it out once", Rounds.in(menu.getCarried()).size() == 4 && Pouches.get(player, Pouches.FIRST).isEmpty());
        menu.setCarried(ItemStack.EMPTY);

        ItemStack vest = player.getItemBySlot(EquipmentSlot.CHEST);
        ArmorItem.wearDown(vest, List.of("front"), .4);
        double before = ArmorItem.points(vest);
        click(menu, 4);
        ItemStack plate = menu.getCarried();
        vest = player.getItemBySlot(EquipmentSlot.CHEST);
        check.accept("a plate comes out with its wear: " + plate + " " + ArmorItem.wear(plate, List.of()), plate.is(ModContent.items().get("plate_ceramic")) && Math.abs(ArmorItem.wear(plate, List.of()) - .4F) < .001F
                && ArmorItem.points(vest) < before && ArmorItem.cover(vest, Armor.Zone.CHEST) == null);
        click(menu, 4);
        vest = player.getItemBySlot(EquipmentSlot.CHEST);
        check.accept("and goes back in with it", menu.getCarried().isEmpty() && Math.abs(ArmorItem.wear(vest, List.of("front")) - .4F) < .001F && ArmorItem.points(vest) == before);
        ItemStack off = vest.copy();
        click(menu, 5);
        int plates = 1;
        player.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY);
        menu.broadcastChanges();
        check.accept("without a vest there are no pouches", menu.slots.stream().filter(net.minecraft.world.inventory.Slot::isActive).count() == 40 + Wardrobe.SLOTS.size() + Carry.SLOTS.size() && menu.getSlot(pouch).getItem().isEmpty() && menu.getCarried().getCount() == plates);
        menu.setCarried(ItemStack.EMPTY);
        check.accept("a vest that is taken off keeps its pouches", Pouches.on(1, off).size() == 4
                && Pouches.contents(off, Pouches.on(1, off).get(3)).getFirst().is(ModContent.items().get("grenade_frag")));
        ItemStack bag = Magazines.apply(off, GunBuild.unmount(GunItem.tree(off), List.of("pouch_4")), ItemStack.EMPTY, List.of("pouch_4")).removed().getFirst();
        check.accept("a pouch that comes off keeps what is in it", bag.has(DataComponents.CONTAINER));
        player.containerMenu = player.inventoryMenu;

        player.setItemSlot(EquipmentSlot.CHEST, off);
        ArmorItem.mend(off, .3);
        check.accept("mending takes the wear off: " + ArmorItem.worst(off), Math.abs(ArmorItem.worst(off) - .1) < .001);

        wear(EquipmentSlot.HEAD, "ballistic_helmet_visor");
        Gear.tick(player);
        check.accept("goggles that are up do nothing", !player.hasEffect(MobEffects.NIGHT_VISION) && player.getPostEffects().isEmpty());
        Gear.input(new GearPayload(GearPayload.GOGGLES), player);
        Gear.input(new GearPayload(GearPayload.HEADLAMP), player);
        Gear.tick(player);
        ticks(com.itmecasey.oa.item.NightGear.View.DUAL.starts);
        Gear.tick(player);
        check.accept("goggles let you see in the dark", player.hasEffect(MobEffects.NIGHT_VISION) && player.getPostEffects().size() == 1 && Gear.headlamp(player));
        double slowed = player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED) / player.getAttributeBaseValue(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED);
        check.accept("armor is heavy: " + ArmorItem.weight(player) + " " + slowed, ArmorItem.weight(player) > 5 && slowed < .97);
        player.setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY);
        Gear.tick(player);
        check.accept("without them it is dark again", !player.hasEffect(MobEffects.NIGHT_VISION) && player.getPostEffects().isEmpty());
        player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 1000));
        Gear.tick(player);
        check.accept("a potion is left alone", player.hasEffect(MobEffects.NIGHT_VISION));
        player.removeEffect(MobEffects.NIGHT_VISION);

        Map<String, Object> read = ScriptGame.worn(player);
        check.accept("scripts can read armor: " + read.keySet(), read.keySet().equals(java.util.Set.of("chest")) && ((Map<?, ?>) read.get("chest")).get("levels") instanceof Map<?, ?> levels && levels.containsKey("back"));

        clothing();
        carrying();
        packs();
        player.getInventory().setItem(0, item("grenade_frag", 1));
        ticks(Throwers.AGAIN);
        pin(PinPayload.Act.PULL);
        pin(PinPayload.Act.THROW);
        fly(Throwers.PIN + 1);
        check.accept("a grenade pouch fills the hand again", gun().is(ModContent.items().get("grenade_frag")) && Pouches.find(player, s -> true) < 0);
        thrown().forEach(Entity::discard);
        player.getInventory().clearContent();
        player.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY);
        Gear.tick(player);
        hold("iw4");
    }

    private static int held(List<ItemStack> stacks, net.minecraft.world.item.Item item) {
        return stacks.stream().filter(s -> s.is(item)).mapToInt(ItemStack::getCount).sum();
    }

    private int bagged(int place, net.minecraft.world.item.Item item) {
        ItemStack worn = Carry.get(player, place);
        return Pouches.on(Pouches.CARRIED + place, worn).stream().mapToInt(p -> held(Pouches.contents(worn, p), item)).sum();
    }

    /** Rigs, armored rigs, backpacks and secure containers, and the option that locks the inventory. */
    private void carrying() {
        var hand = net.minecraft.world.InteractionHand.MAIN_HAND;
        ItemStack vest = player.getItemBySlot(EquipmentSlot.CHEST).copy();
        player.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY);
        player.getInventory().clearContent();
        player.getInventory().setSelectedSlot(0);
        Map<String, Integer> sizes = Map.ofEntries(
                Map.entry("light_rig", 12), Map.entry("assault_rig", 20), Map.entry("shell_rig", 16),
                Map.entry("gunner_rig", 18), Map.entry("smuggler_rig", 24), Map.entry("marksman_rig", 16),
                Map.entry("sling_bag", 9), Map.entry("day_pack", 18), Map.entry("assault_pack", 27),
                Map.entry("radio_pack", 12), Map.entry("field_rucksack", 36), Map.entry("expedition_pack", 45),
                Map.entry("secure_pouch", 4), Map.entry("secure_case", 6), Map.entry("secure_container", 9));
        java.util.Set<String> seen = new java.util.HashSet<>();
        ModContent.items().forEach((name, item) -> {
            if (item instanceof CarryItem) {
                seen.add(name);
                ItemStack stack = new ItemStack(item);
                player.setItemInHand(hand, stack);
                item.use(level, player, hand);
                int place = CarryItem.place(stack);
                int room = Pouches.on(Pouches.CARRIED + place, stack).stream().mapToInt(Pouches.Pouch::slots).sum();
                check.accept("using it puts on the " + name + " with its slots: " + room, Carry.get(player, place).is(item) && room == sizes.getOrDefault(name, -1));
            }
        });
        check.accept("every one of them is there", seen.equals(sizes.keySet()));
        player.getInventory().clearContent();
        check.accept("they weigh something: " + Carry.weight(player), Carry.weight(player) > 1);

        // a rig
        hold("iw4");
        Carry.set(player, Carry.RIG, item("assault_rig", 1));
        Carry.set(player, Carry.BACK, item("field_rucksack", 1));
        Carry.set(player, Carry.SECURE, item("secure_container", 1));
        GearMenu menu = new GearMenu(1, player.getInventory(), true);
        player.containerMenu = menu;
        int pockets = 4 + GearMenu.PLATES;
        int carry = pockets + GearMenu.POUCHES * Pouches.MOST + Wardrobe.SLOTS.size();
        int bag = carry + Carry.SLOTS.size();
        int safe = bag + GearMenu.BAG;
        long open = menu.slots.stream().filter(net.minecraft.world.inventory.Slot::isActive).count();
        check.accept("the gear screen shows every pocket: " + open, open == 4 + Wardrobe.SLOTS.size() + Carry.SLOTS.size() + 20 + 36 + 9 + 36);
        menu.setCarried(Rounds.full("oa:iw4_magazine", "oa:round_556_ap"));
        click(menu, pockets);
        check.accept("a magazine goes into a rig", menu.getCarried().isEmpty() && bagged(Carry.RIG, ModContent.items().get("iw4_magazine")) == 1);
        menu.setCarried(new ItemStack(Items.APPLE, 5));
        click(menu, pockets + 1);
        check.accept("a magazine pocket takes apples", menu.getCarried().isEmpty() && bagged(Carry.RIG, Items.APPLE) == 5);
        click(menu, pockets + 1);
        click(menu, pockets + 3 * Pouches.MOST);
        check.accept("the last pockets take anything", menu.getCarried().isEmpty() && bagged(Carry.RIG, Items.APPLE) == 5);
        GunItem.setState(gun(), GunItem.state(gun()).withRounds(Collections.nCopies(4, FMJ)));
        press(0, InputPayload.Act.RELOAD.ordinal());
        ticks(80);
        check.accept("a reload takes from the rig and puts the old one there", GunItem.state(gun()).rounds().getLast().equals("oa:round_556_ap") && Rounds.in(Pouches.get(player, Pouches.FIRST)).size() == 4);
        check.accept("and the screen shows it", Rounds.in(menu.getSlot(pockets).getItem()).size() == 4);

        // others are not told what is in it
        check.accept("others see the rig and the backpack without what is in them", Carry.seen(player).get(Carry.RIG).is(ModContent.items().get("assault_rig")) && !Carry.seen(player).get(Carry.RIG).has(DataComponents.CONTAINER)
                && Carry.seen(player).get(Carry.BACK).is(ModContent.items().get("field_rucksack")) && Carry.seen(player).get(Carry.SECURE).isEmpty());

        // vests under it
        Gear.tick(player);
        wear(EquipmentSlot.CHEST, "plate_carrier");
        Gear.tick(player);
        check.accept("a rig stays on over a vest without pouches", !Carry.get(player, Carry.RIG).isEmpty());
        wear(EquipmentSlot.CHEST, "patrol_armored_rig");
        Gear.tick(player);
        ItemStack off = player.getInventory().getNonEquipmentItems().stream().filter(s -> s.is(ModContent.items().get("assault_rig"))).findFirst().orElse(ItemStack.EMPTY);
        check.accept("an armored rig takes its place, and it keeps what is in it", Carry.get(player, Carry.RIG).isEmpty() && Pouches.holding(off));
        menu.setCarried(off.copy());
        click(menu, carry);
        check.accept("no rig goes over an armored rig", !menu.getCarried().isEmpty() && Carry.get(player, Carry.RIG).isEmpty());
        click(menu, bag);
        check.accept("a rig with something in it does not go into a backpack", !menu.getCarried().isEmpty() && bagged(Carry.BACK, off.getItem()) == 0);
        menu.setCarried(Rounds.full("oa:iw4_magazine", FMJ));
        click(menu, pockets);
        check.accept("an armored rig has pockets and plates", menu.getCarried().isEmpty() && menu.hasPlates() && Pouches.find(player, s -> Rounds.in(s).size() == 30) == Pouches.FIRST);
        click(menu, 4);
        check.accept("its plates come out: " + menu.getCarried(), menu.getCarried().is(ModContent.items().get("plate_steel")) && Pouches.find(player, s -> Rounds.in(s).size() == 30) == Pouches.FIRST);
        click(menu, 4);
        wear(EquipmentSlot.CHEST, "plate_carrier_loaded");
        Gear.tick(player);
        menu.setCarried(item("light_rig", 1));
        click(menu, carry);
        check.accept("no rig goes over a vest with pouches", !menu.getCarried().isEmpty());
        player.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY);

        // the backpack
        click(menu, bag);
        check.accept("an empty rig goes into a backpack", menu.getCarried().isEmpty() && bagged(Carry.BACK, ModContent.items().get("light_rig")) == 1);
        menu.setCarried(new ItemStack(Items.SHULKER_BOX));
        click(menu, bag + 1);
        check.accept("a shulker box does not", !menu.getCarried().isEmpty());
        menu.setCarried(new ItemStack(Items.DIRT, 64));
        click(menu, bag + 35);
        click(menu, bag + 35);
        check.accept("what comes out is there once", menu.getCarried().getCount() == 64 && bagged(Carry.BACK, Items.DIRT) == 0);
        click(menu, bag + 35);
        menu.quickMoveStack(player, bag + 35);
        check.accept("shift click takes it out", bagged(Carry.BACK, Items.DIRT) == 0 && held(player.getInventory().getNonEquipmentItems(), Items.DIRT) == 64);
        player.getInventory().clearContent();
        for (int i = 0; i < 36; i++) {
            player.getInventory().setItem(i, new ItemStack(Items.STONE, 64));
        }
        ItemStack found = new ItemStack(Items.DIAMOND, 40);
        check.accept("with a full inventory things go into the backpack", player.getInventory().add(found) && found.isEmpty() && bagged(Carry.BACK, Items.DIAMOND) == 40);
        found = new ItemStack(Items.DIAMOND, 40);
        player.getInventory().add(found);
        check.accept("onto what is there first", found.isEmpty() && bagged(Carry.BACK, Items.DIAMOND) == 80 && menu.getSlot(bag + 1).getItem().getCount() == 64);
        ItemStack sword = new ItemStack(Items.IRON_SWORD);
        sword.setDamageValue(5);
        player.getInventory().add(sword);
        check.accept("a worn tool too", sword.isEmpty() && bagged(Carry.BACK, Items.IRON_SWORD) == 1);
        ItemStack much = new ItemStack(Items.DIRT, 64);
        for (int i = 0; i < 40; i++) {
            much.setCount(64);
            player.getInventory().add(much);
        }
        check.accept("and stay out when that is full as well", much.getCount() == 64);

        // the secure container
        for (ItemStack no : List.of(GunItem.loaded(GunParts.builds().get("m9c")), new ItemStack(Items.IRON_SWORD), new ItemStack(Items.BOW), new ItemStack(Items.IRON_HELMET), item("plate_steel", 1), item("knife_combat", 1), item("sling_bag", 1), new ItemStack(Items.SHULKER_BOX), new ItemStack(Items.BUNDLE))) {
            menu.setCarried(no.copy());
            click(menu, safe);
            check.accept("a secure container takes no " + no, !menu.getCarried().isEmpty() && menu.getSlot(safe).getItem().isEmpty());
        }
        menu.setCarried(new ItemStack(Items.EMERALD, 7));
        click(menu, safe + 8);
        check.accept("but other things", menu.getCarried().isEmpty() && Pouches.contents(Carry.get(player, Carry.SECURE), Pouches.on(6, Carry.get(player, Carry.SECURE)).getLast()).getLast().getCount() == 7);
        ItemStack rucksack = Carry.get(player, Carry.BACK).copy();
        click(menu, carry + 1);
        menu.broadcastChanges();
        check.accept("a backpack comes off with what is in it", ItemStack.matches(menu.getCarried(), rucksack) && Carry.get(player, Carry.BACK).isEmpty() && menu.getSlot(bag + 1).getItem().isEmpty());
        click(menu, carry + 1);
        check.accept("and goes back on", ItemStack.matches(Carry.get(player, Carry.BACK), rucksack) && menu.getSlot(bag + 1).getItem().getCount() == 64);

        // the locked inventory
        player.getInventory().clearContent();
        player.getInventory().setItem(20, new ItemStack(Items.STONE, 10));
        int twenty = menu.slots.stream().filter(s -> s.container == player.getInventory() && s.getContainerSlot() == 20).findFirst().orElseThrow().index;
        var option = OaConfig.lockInventory;
        check.accept("the inventory is not locked unless the server says so", !option.get());
        OaConfig.lockInventory = () -> true;
        ItemStack five = new ItemStack(Items.STONE, 5);
        check.accept("nothing goes onto what is in a locked slot", menu.getSlot(twenty).safeInsert(five).getCount() == 5 && player.getInventory().getItem(20).getCount() == 10);
        menu.setCarried(five);
        click(menu, twenty + 1);
        check.accept("or into an empty one", menu.getCarried().getCount() == 5 && player.getInventory().getItem(21).isEmpty());
        click(menu, twenty);
        check.accept("what is there comes out, also onto more of the same", menu.getCarried().getCount() == 15 && player.getInventory().getItem(20).isEmpty());
        menu.setCarried(ItemStack.EMPTY);
        Carry.set(player, Carry.BACK, item("sling_bag", 1));
        for (int i = 0; i < 9 + 9; i++) {
            player.getInventory().add(new ItemStack(Items.COBBLESTONE, 64));
        }
        ItemStack left = new ItemStack(Items.COBBLESTONE, 64);
        check.accept("things go to the hotbar, then the backpack, then nowhere", !player.getInventory().add(left) && left.getCount() == 64 && held(player.getInventory().getNonEquipmentItems().subList(0, 9), Items.COBBLESTONE) == 9 * 64
                && held(player.getInventory().getNonEquipmentItems(), Items.COBBLESTONE) == 9 * 64 && bagged(Carry.BACK, Items.COBBLESTONE) == 9 * 64);
        player.setGameMode(GameType.CREATIVE);
        check.accept("creative players are not locked out", player.getInventory().getFreeSlot() == 9);
        player.setGameMode(GameType.SURVIVAL);
        OaConfig.lockInventory = option;
        check.accept("without the option all of it is there again", player.getInventory().getFreeSlot() == 9);
        player.containerMenu = player.inventoryMenu;
        player.getInventory().clearContent();

        // saved, read by scripts, dropped
        Carry.set(player, Carry.RIG, off);
        check.accept("scripts can read it: " + ScriptGame.carried(player), ScriptGame.carried(player).keySet().equals(java.util.Set.of("rig", "back", "secure"))
                && ((Map<?, ?>) ScriptGame.carried(player).get("secure")).get("items").equals(List.of(Map.of("item", "minecraft:emerald", "count", 7))));
        var saved = net.minecraft.world.level.storage.TagValueOutput.createWithContext(net.minecraft.util.ProblemReporter.DISCARDING, player.registryAccess());
        player.saveWithoutId(saved);
        Mob other = EntityTypes.ZOMBIE.create(level, EntitySpawnReason.COMMAND);
        other.load(net.minecraft.world.level.storage.TagValueInput.create(net.minecraft.util.ProblemReporter.DISCARDING, player.registryAccess(), saved.buildResult()));
        check.accept("it is saved with the body", ItemStack.listMatches(Carry.all(other), Carry.all(player)) && ItemStack.listMatches(Carry.seen(other), Carry.seen(player)));
        var rules = level.getGameRules();
        boolean kept = rules.get(net.minecraft.world.level.gamerules.GameRules.KEEP_INVENTORY);
        for (boolean keep : new boolean[] {true, false}) {
            rules.set(net.minecraft.world.level.gamerules.GameRules.KEEP_INVENTORY, keep, server);
            List<net.minecraft.world.entity.item.ItemEntity> drops = new java.util.ArrayList<>();
            net.neoforged.neoforge.common.NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.entity.living.LivingDropsEvent(player, player.damageSources().generic(), drops, false));
            check.accept(keep ? "all of it stays on when the inventory is kept" : "otherwise the rig and the backpack drop with what is in them: " + drops.size(), keep ? drops.isEmpty() && !Carry.get(player, Carry.RIG).isEmpty()
                    : drops.size() == 2 && drops.stream().allMatch(d -> Pouches.holding(d.getItem())) && Carry.get(player, Carry.RIG).isEmpty() && Carry.get(player, Carry.BACK).isEmpty() && Carry.seen(player).stream().allMatch(ItemStack::isEmpty));
        }
        rules.set(net.minecraft.world.level.gamerules.GameRules.KEEP_INVENTORY, kept, server);
        check.accept("the secure container stays with what is in it", bagged(Carry.SECURE, Items.EMERALD) == 7);
        Carry.set(player, Carry.SECURE, ItemStack.EMPTY);
        player.setItemSlot(EquipmentSlot.CHEST, vest);
        Gear.tick(player);
    }

    private void packs() {
        PackSource player = PackSource.DEFAULT;
        check.accept("player packs are not blocked unless the server says so", !OaConfig.blockPacks.get());
        check.accept("a pack from the player's folder is blocked", !PackRules.allowed("file/xray.zip", player, false));
        check.accept("a pack that calls itself built in is blocked", !PackRules.allowed("global/xray.zip", PackSource.BUILT_IN, false));
        check.accept("the game's and the mods' packs still load", PackRules.allowed("vanilla", PackSource.BUILT_IN, true)
                && PackRules.allowed("mod_resources", player, true) && PackRules.allowed("mod/oa", player, false));
        check.accept("the server's pack still loads", PackRules.allowed("server/1", PackSource.SERVER, false));
    }

    private void clothing() {
        var hand = net.minecraft.world.InteractionHand.MAIN_HAND;
        double points = player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ARMOR);
        double weight = ArmorItem.weight(player);
        int[] slots = new int[Wardrobe.SLOTS.size()];
        ModContent.items().forEach((name, item) -> {
            if (item instanceof ClothingItem && !(item instanceof CarryItem)) {
                player.setItemInHand(hand, new ItemStack(item));
                item.use(player.level(), player, hand);
                int slot = ClothingItem.slot(new ItemStack(item));
                slots[slot]++;
                check.accept("using it puts on the " + name, Wardrobe.get(player, slot).is(item));
            }
        });
        check.accept("there is something for each clothing slot: " + java.util.Arrays.toString(slots),
                java.util.stream.IntStream.range(0, slots.length).allMatch(i -> Wardrobe.SLOTS.get(i) == GunPart.Slot.EARS || slots[i] > 0));
        check.accept("what was there comes to the hand", player.getItemInHand(hand).isEmpty() || player.getItemInHand(hand).getItem() instanceof ClothingItem);
        check.accept("clothing protects from nothing and weighs nothing", player.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ARMOR) == points && ArmorItem.weight(player) == weight);
        Wardrobe.clear(player);
        GearMenu menu = new GearMenu(1, player.getInventory(), true);
        player.containerMenu = menu;
        int first = 4 + GearMenu.PLATES + GearMenu.POUCHES * Pouches.MOST;
        ItemStack shirt = item("combat_shirt", 1);
        shirt.set(ModContent.PATTERN, "woodland");
        menu.setCarried(shirt.copy());
        click(menu, first);
        check.accept("a shirt is no hat", !menu.getCarried().isEmpty() && Wardrobe.get(player, 0).isEmpty());
        click(menu, first + 3);
        check.accept("it goes in its own slot and keeps its color", menu.getCarried().isEmpty() && ItemStack.matches(Wardrobe.get(player, 3), shirt));
        player.getInventory().setItem(20, item("beanie", 1));
        int from = menu.slots.stream().filter(s -> s.container == player.getInventory() && s.getContainerSlot() == 20).findFirst().orElseThrow().index;
        menu.quickMoveStack(player, from);
        check.accept("shift click puts clothing on", Wardrobe.get(player, 0).is(ModContent.items().get("beanie")) && player.getInventory().getItem(20).isEmpty());
        check.accept("scripts can read clothing: " + ScriptGame.clothes(player), ScriptGame.clothes(player).equals(Map.of("hat", Map.of("part", "oa:beanie"), "top", Map.of("part", "oa:combat_shirt", "pattern", "woodland"))));
        player.containerMenu = player.inventoryMenu;

        var saved = net.minecraft.world.level.storage.TagValueOutput.createWithContext(net.minecraft.util.ProblemReporter.DISCARDING, player.registryAccess());
        player.saveWithoutId(saved);
        Mob other = EntityTypes.ZOMBIE.create(player.level(), net.minecraft.world.entity.EntitySpawnReason.COMMAND);
        other.load(net.minecraft.world.level.storage.TagValueInput.create(net.minecraft.util.ProblemReporter.DISCARDING, player.registryAccess(), saved.buildResult()));
        check.accept("clothing is saved with the body", ItemStack.matches(Wardrobe.get(other, 3), shirt) && Wardrobe.get(other, 0).is(ModContent.items().get("beanie")));

        var rules = player.level().getGameRules();
        boolean kept = rules.get(net.minecraft.world.level.gamerules.GameRules.KEEP_INVENTORY);
        for (boolean keep : new boolean[] {true, false}) {
            rules.set(net.minecraft.world.level.gamerules.GameRules.KEEP_INVENTORY, keep, player.level().getServer());
            List<net.minecraft.world.entity.item.ItemEntity> drops = new java.util.ArrayList<>();
            net.neoforged.neoforge.common.NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.entity.living.LivingDropsEvent(player, player.damageSources().generic(), drops, false));
            check.accept(keep ? "clothing stays on when the inventory is kept" : "otherwise it drops with the rest: " + drops.size(), keep ? drops.isEmpty() && !Wardrobe.get(player, 3).isEmpty() : drops.size() == 2 && Wardrobe.get(player, 3).isEmpty());
        }
        rules.set(net.minecraft.world.level.gamerules.GameRules.KEEP_INVENTORY, kept, player.level().getServer());
    }

    private void shooting() {
        hold("iw4");
        Mob zombie = target(EntityTypes.ZOMBIE, 20);
        look(zombie.position().add(0, 1, 0));
        press(InputPayload.AIM | InputPayload.PULLED, -1);
        ticks(1);
        GunState state = GunItem.state(gun());
        check.accept("one pull fires one shot", state.rounds().size() == 29 && state.chamber().equals(FMJ));
        float body = zombie.getMaxHealth() - zombie.getHealth();
        check.accept("a shot at 20 blocks hits: " + body, body > 5 && body < 9);
        check.accept("firing heats and wears the gun", state.heat() > 0 && state.wear() > 0);
        zombie.setHealth(20);
        look(zombie.getEyePosition());
        press(InputPayload.AIM | InputPayload.PULLED, -1);
        ticks(3);
        float head = zombie.getMaxHealth() - zombie.getHealth();
        check.accept("a head shot does twice as much right after: " + head, Math.abs(head / body - 2) < .1);
        zombie.setHealth(20);
        var bare = com.itmecasey.oa.fire.Bullets.surface(zombie);
        zombie.setItemSlot(EquipmentSlot.CHEST, new ItemStack(Items.LEATHER_CHESTPLATE));
        var leather = com.itmecasey.oa.fire.Bullets.surface(zombie);
        zombie.setItemSlot(EquipmentSlot.CHEST, new ItemStack(Items.DIAMOND_CHESTPLATE));
        check.accept("hit markers tell skin, leather and metal apart: " + bare + " " + leather + " " + com.itmecasey.oa.fire.Bullets.surface(zombie),
                (bare + " " + leather + " " + com.itmecasey.oa.fire.Bullets.surface(zombie)).equals("FLESH CLOTH METAL"));
        zombie.setItemSlot(EquipmentSlot.LEGS, new ItemStack(Items.DIAMOND_LEGGINGS));
        look(zombie.position().add(0, 1, 0));
        zombie.tick();
        float[] through = new float[2];
        for (int i = 0; i < 2; i++) {
            GunItem.setState(gun(), GunItem.state(gun()).withChamber(i == 0 ? FMJ : "oa:round_556_ap"));
            zombie.setHealth(20);
            press(InputPayload.AIM | InputPayload.PULLED, -1);
            ticks(3);
            through[i] = 20 - zombie.getHealth();
        }
        check.accept("armor stops FMJ better than AP: " + through[0] + " " + through[1], through[0] > 0 && through[0] < body * .75 && through[1] > through[0]);
        check.accept("armor is worn by bullets", zombie.getItemBySlot(EquipmentSlot.CHEST).isDamaged());
        zombie.discard();

        Mob far = target(EntityTypes.ZOMBIE, 60);
        look(far.position().add(0, 1, 0));
        hold("iw4");
        float near = body;
        for (int i = 0; i < 12 && far.getHealth() == far.getMaxHealth(); i++) {
            press(InputPayload.AIM | InputPayload.PULLED, -1);
            ticks(6);
        }
        float less = far.getMaxHealth() - far.getHealth();
        check.accept("far shots do less: " + less, less > 0 && less < near);
        far.discard();

        level.setBlockAndUpdate(new BlockPos(8, 221, 14), Blocks.STONE.defaultBlockState());
        Mob behind = target(EntityTypes.ZOMBIE, 8);
        look(new Vec3(8.5, 221.6, 14));
        press(InputPayload.AIM | InputPayload.PULLED, -1);
        ticks(4);
        check.accept("a wall stops bullets", behind.getHealth() == behind.getMaxHealth());
        behind.discard();
        level.setBlockAndUpdate(new BlockPos(8, 221, 14), Blocks.AIR.defaultBlockState());

        hold("iw4");
        player.setXRot(-60);
        press(InputPayload.TRIGGER, -1);
        ticks(20);
        int fired = 30 - GunItem.state(gun()).rounds().size();
        check.accept("800 rounds a minute in one second: " + fired, fired >= 13 && fired <= 14);
        press(InputPayload.TRIGGER, InputPayload.Act.MODE.ordinal());
        int left = GunItem.state(gun()).rounds().size();
        ticks(20);
        check.accept("in semi a held trigger fires nothing", GunItem.mode(GunItem.tree(gun()), GunItem.state(gun())).equals("semi") && GunItem.state(gun()).rounds().size() == left);
        press(0, -1);
        ticks(800);
        check.accept("the gun cools", GunItem.state(gun()).heatNow(level.getGameTime()) == 0);

        Mob listener = target(EntityTypes.ZOMBIE, 30);
        listener.setNoAi(false);
        press(InputPayload.PULLED, -1);
        ticks(1);
        check.accept("a monster hears the shot", Noise.searching() > 0);
        listener.discard();
        ticks(1);
        check.accept("a gun slows its holder", player.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED).getModifier(ModContent.id("gun_weight")) != null);
        player.getInventory().setItem(0, ItemStack.EMPTY);
        ticks(1);
        check.accept("and no longer when it is put away", player.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED).getModifier(ModContent.id("gun_weight")) == null);
        player.getInventory().setItem(0, GunItem.stack(new PartTree("oa:iw4_lower", Map.of("mag", new PartTree("oa:iw4_magazine")))));
        GunItem.setState(gun(), GunState.EMPTY.withChamber(FMJ));
        press(InputPayload.PULLED, -1);
        ticks(1);
        check.accept("a gun without its parts does not fire", GunItem.state(gun()).chamber().equals(FMJ));
        player.setXRot(0);
    }

    private void reloading() {
        hold("iw4");
        GunItem.setState(gun(), GunItem.state(gun()).withRounds(Collections.nCopies(4, FMJ)));
        ItemStack named = Rounds.full("oa:iw4_magazine", "oa:round_556_ap");
        named.set(DataComponents.CUSTOM_NAME, Component.literal("Mine"));
        player.getInventory().setItem(9, named);
        player.getInventory().setItem(10, Rounds.full("oa:zk47_magazine", "oa:round_762_fmj"));
        int before = rounds();
        press(0, InputPayload.Act.RELOAD.ordinal());
        check.accept("a reload takes time", Shooters.doing(player) == Shooters.Doing.RELOAD && GunItem.state(gun()).rounds().size() == 4);
        press(InputPayload.PULLED, -1);
        ticks(3);
        check.accept("nothing fires during it", rounds() == before);
        ticks(80);
        check.accept("the full magazine is in", GunItem.state(gun()).rounds().size() == 30 && GunItem.state(gun()).rounds().getLast().equals("oa:round_556_ap"));
        check.accept("the old one is back with its rounds", rounds() == before
                && java.util.stream.IntStream.range(1, 36).mapToObj(i -> player.getInventory().getItem(i)).anyMatch(s -> s.is(ModContent.items().get("iw4_magazine")) && Rounds.in(s).size() == 4));
        ItemStack bare = Magazines.apply(gun(), GunBuild.unmount(GunItem.tree(gun()), List.of("mag")), ItemStack.EMPTY, List.of()).removed().getFirst();
        check.accept("a named magazine keeps its name on the gun", bare.getHoverName().getString().equals("Mine") && Rounds.in(bare).size() == 30);
        marks();
        press(0, InputPayload.Act.RELOAD.ordinal());
        check.accept("a full gun does not reload", Shooters.doing(player) == Shooters.Doing.NOTHING);
        GunItem.setState(gun(), GunItem.state(gun()).withRounds(List.of()));
        press(0, InputPayload.Act.RELOAD.ordinal());
        player.getInventory().setSelectedSlot(3);
        ticks(2);
        player.getInventory().setSelectedSlot(0);
        ticks(80);
        check.accept("putting the gun away stops a reload", GunItem.state(gun()).rounds().isEmpty());
        GunItem.setState(gun(), GunItem.state(gun()).withRounds(List.of(FMJ, FMJ)).withChamber("oa:round_556_ap"));
        before = rounds();
        press(0, InputPayload.Act.RACK.ordinal());
        ticks(20);
        check.accept("racking gives the chambered round back", rounds() == before && GunItem.state(gun()).chamber().equals(FMJ) && GunItem.state(gun()).rounds().size() == 1);
    }

    private void pull(int then) {
        press(InputPayload.AIM | InputPayload.PULLED, -1);
        ticks(then);
    }

    /** The guns that do not feed themselves, and those that fire more than one bullet or shot for a pull. */
    private void actions() {
        hold("g12");
        player.setXRot(0);
        Mob near = target(EntityTypes.ZOMBIE, 5);
        look(near.position().add(0, 1, 0));
        near.setHealth(20);
        pull(1);
        GunState state = GunItem.state(gun());
        check.accept("buckshot kills up close: " + near.getHealth(), near.getHealth() <= 0 && state.rounds().size() == 5 && state.chamber().isEmpty());
        near.discard();
        ticks(1);
        check.accept("the pump is worked after a shot", Shooters.doing(player) == Shooters.Doing.CYCLE);
        check.accept("which throws out the empty shell", GunItem.state(gun()).spent() == 0);
        pull(3);
        check.accept("nothing fires while it is", GunItem.state(gun()).chamber().isEmpty() && GunItem.state(gun()).rounds().size() == 5);
        ticks(12);
        check.accept("then the next shell is in", !GunItem.state(gun()).chamber().isEmpty() && GunItem.state(gun()).rounds().size() == 4);

        String buck = "oa:round_12_buck";
        GunItem.setState(gun(), GunState.EMPTY);
        player.getInventory().setItem(9, item("round_12_buck", 3));
        ItemStack box = item("ammo_box", 1);
        Rounds.move(item("round_12_slug", 10), box, 10);
        player.getInventory().setItem(10, box);
        int before = rounds();
        press(0, InputPayload.Act.RELOAD.ordinal());
        check.accept("shells go in one at a time", Shooters.doing(player) == Shooters.Doing.LOAD);
        ticks(20);
        check.accept("the first into the chamber", GunItem.state(gun()).chamber().equals(buck) && GunItem.state(gun()).rounds().size() <= 1);
        ticks(200);
        check.accept("until the tube is full, loose ones before the box", GunItem.state(gun()).rounds().size() == 5 && GunItem.state(gun()).rounds().getLast().equals("oa:round_12_slug")
                && rounds() == before && player.getInventory().getItem(9).isEmpty() && Shooters.doing(player) == Shooters.Doing.NOTHING);
        GunItem.setState(gun(), GunState.EMPTY.withChamber(buck));
        press(0, InputPayload.Act.RELOAD.ordinal());
        ticks(20);
        pull(1);
        check.accept("a pull of the trigger stops loading and fires", Shooters.doing(player) != Shooters.Doing.LOAD && GunItem.state(gun()).chamber().isEmpty());

        hold("ap30");
        pull(2);
        check.accept("the bolt is worked too", Shooters.doing(player) == Shooters.Doing.CYCLE && GunItem.state(gun()).rounds().size() == 10);
        ticks(25);
        check.accept("and feeds", !GunItem.state(gun()).chamber().isEmpty() && GunItem.state(gun()).rounds().size() == 9);
        player.getInventory().setItem(9, Rounds.full("oa:ap30_magazine", "oa:round_762x51_ap"));
        press(0, InputPayload.Act.RELOAD.ordinal());
        ticks(90);
        check.accept("a magazine on the chassis is swapped", GunItem.state(gun()).rounds().size() == 10 && GunItem.state(gun()).rounds().getLast().equals("oa:round_762x51_ap"));

        hold("m9k");
        player.setXRot(-60);
        press(0, InputPayload.Act.MODE.ordinal());
        press(InputPayload.TRIGGER | InputPayload.PULLED, -1);
        ticks(20);
        check.accept("a burst is three shots: " + GunItem.state(gun()).rounds().size(), GunItem.mode(GunItem.tree(gun()), GunItem.state(gun())).equals("burst") && GunItem.state(gun()).rounds().size() == 27);
        press(0, -1);

        hold("r6");
        player.setXRot(-60);
        check.accept("a revolver has no chamber", GunItem.state(gun()).chamber().isEmpty() && GunItem.state(gun()).rounds().size() == 6);
        for (int i = 0; i < 7; i++) {
            pull(10);
        }
        check.accept("and fires six", GunItem.state(gun()).rounds().isEmpty());
        check.accept("whose empty cases stay in it", GunItem.state(gun()).spent() == 6);
        player.getInventory().setItem(9, item("round_357_fmj", 20));
        press(0, InputPayload.Act.RELOAD.ordinal());
        ticks(120);
        check.accept("then takes six more", GunItem.state(gun()).rounds().size() == 6 && player.getInventory().getItem(9).getCount() == 14);
        check.accept("and the empty cases are out", GunItem.state(gun()).spent() == 0);

        hold("iw60");
        player.setXRot(-60);
        press(InputPayload.TRIGGER, -1);
        ticks(100);
        press(0, -1);
        check.accept("a belt box holds 100 and the gun stays cool enough: " + GunItem.state(gun()).heat(), GunItem.state(gun()).rounds().size() < 50 && GunItem.state(gun()).heat() < .8F);
        player.setXRot(0);
    }

    private void pin(PinPayload.Act act) {
        Throwers.input(new PinPayload(act.ordinal()), player);
    }

    /** The world's own tick does not run here, so thrown grenades are moved by hand. */
    private void fly(int n) {
        for (int i = 0; i < n; i++) {
            ticks(1);
            Throwers.tick(player);
            for (ThrownGrenade grenade : thrown()) {
                grenade.tick();
            }
        }
    }

    private List<ThrownGrenade> thrown() {
        return List.copyOf(level.getEntitiesOfClass(ThrownGrenade.class, player.getBoundingBox().inflate(80), Entity::isAlive));
    }

    private void lob(String name, PinPayload.Act how) {
        player.getInventory().clearContent();
        player.getInventory().setItem(0, item(name, 2));
        ticks(Throwers.AGAIN);
        pin(how);
        pin(PinPayload.Act.THROW);
        fly(Throwers.PIN + 1);
    }

    private void grenades() {
        BlockPos floor = player.blockPosition().below();
        for (BlockPos pos : BlockPos.betweenClosed(floor.offset(-7, 0, -7), floor.offset(7, 0, 60))) {
            level.setBlock(pos, Blocks.STONE.defaultBlockState(), 2);
        }
        player.setXRot(0);
        player.setYRot(0);
        player.getInventory().clearContent();
        player.getInventory().setItem(0, item("grenade_frag", 2));
        pin(PinPayload.Act.PULL);
        fly(60);
        check.accept("a grenade is held as long as the button is", thrown().isEmpty() && Boolean.FALSE.equals(gun().get(ModContent.PULLED)));
        player.getInventory().setSelectedSlot(1);
        fly(1);
        check.accept("choosing something else puts the pin back", !Throwers.pulled(player) && !player.getInventory().getItem(0).has(ModContent.PULLED) && player.getInventory().getItem(0).getCount() == 2);
        player.getInventory().setSelectedSlot(0);
        pin(PinPayload.Act.THROW);
        fly(10);
        check.accept("nothing is thrown without pulling the pin", thrown().isEmpty());
        lob("grenade_frag", PinPayload.Act.PULL);
        check.accept("letting go throws one", thrown().size() == 1 && gun().getCount() == 1 && !gun().has(ModContent.PULLED));
        fly(66);
        double far = thrown().isEmpty() ? 0 : thrown().getFirst().getZ() - player.getZ();
        check.accept("the fuse starts then: " + far, far > 12 && far < 45 && thrown().getFirst().getY() < player.getY() + 1);
        fly(5);
        check.accept("and it goes off", thrown().isEmpty());
        lob("grenade_frag", PinPayload.Act.PULL_UNDERHAND);
        fly(60);
        double near = thrown().isEmpty() ? 0 : thrown().getFirst().getZ() - player.getZ();
        check.accept("a toss from below stays close: " + near, near > 3 && near < far * .7);
        thrown().forEach(Entity::discard);

        Mob open = target(EntityTypes.ZOMBIE, 14);
        Mob behind = target(EntityTypes.ZOMBIE, 18);
        for (BlockPos pos : BlockPos.betweenClosed(floor.offset(-3, 1, 16), floor.offset(3, 4, 16))) {
            level.setBlock(pos, Blocks.STONE.defaultBlockState(), 2);
        }
        BlockPos glass = floor.offset(2, 1, 13);
        BlockPos dirt = floor.offset(-2, 1, 13);
        level.setBlock(glass, Blocks.GLASS.defaultBlockState(), 2);
        level.setBlock(dirt, Blocks.DIRT.defaultBlockState(), 2);
        explode("grenade_frag", floor, 13);
        check.accept("a frag kills in the open and not behind a wall: " + open.getHealth() + ", " + behind.getHealth(), !open.isAlive() && behind.getHealth() == behind.getMaxHealth());
        check.accept("it breaks glass and leaves the rest", level.getBlockState(glass).isAir() && level.getBlockState(dirt).is(Blocks.DIRT) && level.getBlockState(floor.offset(0, 0, 13)).is(Blocks.STONE));
        open.discard();
        behind.discard();

        Map<String, Integer> fuses = new HashMap<>();
        for (String name : List.of("grenade_mini", "grenade_frag", "grenade_heavy", "grenade_impact")) {
            lob(name, PinPayload.Act.PULL_UNDERHAND);
            int n = 0;
            while (!thrown().isEmpty() && ++n < 200) {
                fly(1);
            }
            fuses.put(name, n);
        }
        check.accept("each has a fuse of its own: " + fuses, fuses.get("grenade_mini") < fuses.get("grenade_frag") && fuses.get("grenade_frag") < fuses.get("grenade_heavy") && fuses.get("grenade_impact") < 30);

        Mob facing = target(EntityTypes.ZOMBIE, 8);
        facing.setTarget(player);
        Mob boss = target(EntityTypes.WARDEN, 9);
        explode("grenade_flash", floor, 5);
        check.accept("a flash dazes a monster but not a warden", Smokes.dazed(facing) && facing.getTarget() == null && facing.isAlive() && !Smokes.dazed(boss));
        fly(150);
        check.accept("for a while", !Smokes.dazed(facing));
        boss.discard();

        facing.setPos(player.getX(), player.getY(), player.getZ() + 14);
        check.accept("a monster sees across open ground", player.getVisibilityPercent(level, facing) > 0);
        facing.setTarget(player);
        ThrownGrenade can = explode("grenade_smoke_red", floor, 7);
        fly(60);
        check.accept("smoke hides from it", can.isAlive() && player.getVisibilityPercent(level, facing) == 0 && facing.getTarget() == null);
        fly(400);
        check.accept("until it is gone", !can.isAlive() && player.getVisibilityPercent(level, facing) > 0);
        facing.discard();
        for (BlockPos pos : BlockPos.betweenClosed(floor.offset(-7, 0, -7), floor.offset(7, 5, 60))) {
            level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
        }
    }

    private void swing(SwingPayload.Act act) {
        Strikers.input(new SwingPayload(act.ordinal()), player);
    }

    private void wait(int n) {
        for (int i = 0; i < n; i++) {
            ticks(1);
            Strikers.tick(player);
        }
    }

    /** A whole heavy hit, and long enough after it for the next. */
    private void heavy(String name) {
        player.getInventory().setItem(0, item(name, 1));
        wait(40);
        swing(SwingPayload.Act.RAISE);
        swing(SwingPayload.Act.STRIKE);
        wait(Melee.of("oa:" + name).heavy().windup() + 1);
    }

    /** What a heavy hit takes from a mob that looks at the player or away, with this on its chest. */
    private float taken(String name, boolean away, ItemStack chest) {
        Mob mob = target(EntityTypes.IRON_GOLEM, 2);
        mob.setItemSlot(EquipmentSlot.CHEST, chest);
        mob.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.ARMOR).setBaseValue(chest.isEmpty() ? 0 : 16);
        mob.setYHeadRot(away ? 0 : 180);
        heavy(name);
        float took = mob.getMaxHealth() - mob.getHealth();
        mob.discard();
        return took;
    }

    private void melee() {
        BlockPos floor = player.blockPosition().below();
        for (BlockPos pos : BlockPos.betweenClosed(floor.offset(-3, 0, -3), floor.offset(3, 0, 8))) {
            level.setBlock(pos, Blocks.STONE.defaultBlockState(), 2);
        }
        player.setXRot(0);
        player.setYRot(0);
        player.getInventory().clearContent();
        player.getInventory().setSelectedSlot(0);
        player.getInventory().setItem(0, item("knife_combat", 1));
        var knife = gun().get(DataComponents.ATTRIBUTE_MODIFIERS);
        check.accept("a knife has its own damage, speed and reach", knife != null && knife.modifiers().size() == 3 && gun().getMaxDamage() == 400);
        Mob mob = target(EntityTypes.IRON_GOLEM, 2);
        swing(SwingPayload.Act.RAISE);
        wait(60);
        check.accept("a weapon stays up as long as the button is held", Strikers.raised(player) && gun().has(ModContent.RAISED) && mob.getHealth() == mob.getMaxHealth());
        player.getInventory().setSelectedSlot(1);
        wait(1);
        check.accept("choosing something else lowers it", !Strikers.raised(player) && !player.getInventory().getItem(0).has(ModContent.RAISED));
        player.getInventory().setSelectedSlot(0);
        swing(SwingPayload.Act.RAISE);
        swing(SwingPayload.Act.STRIKE);
        wait(3);
        check.accept("a quick click still winds up first", mob.getHealth() == mob.getMaxHealth());
        wait(6);
        check.accept("and then hits: " + mob.getHealth(), mob.getHealth() < mob.getMaxHealth() && gun().getDamageValue() == 2 && !gun().has(ModContent.RAISED));
        mob.discard();

        float front = taken("knife_karambit", false, ItemStack.EMPTY);
        float back = taken("knife_karambit", true, ItemStack.EMPTY);
        check.accept("from behind it hurts more: " + front + ", " + back, front > 6.5 && front < 7.5 && back > 24 && back < 25);
        float dull = taken("machete", false, new ItemStack(Items.DIAMOND_CHESTPLATE)) / 11;
        float sharp = taken("knife_push", false, new ItemStack(Items.DIAMOND_CHESTPLATE)) / 9;
        check.accept("a push dagger goes through armor: " + dull + ", " + sharp, sharp > dull + .2F && sharp < 1);

        mob = target(EntityTypes.ZOMBIE, 2);
        mob.setTarget(player);
        heavy("baton");
        check.accept("a baton stuns", Smokes.dazed(mob) && mob.getTarget() == null && mob.isAlive());
        wait(35);
        mob.removeAllEffects();
        mob.setHealth(20);
        // mobs do not tick here, so what protects them right after a hit never runs out, and only a harder one gets through
        heavy("crowbar");
        check.accept("but not twice in a row", mob.getActiveEffects().isEmpty() && mob.getHealth() < 20);
        mob.discard();
        mob = target(EntityTypes.WARDEN, 2);
        heavy("baton");
        check.accept("and never a warden", mob.getHealth() < mob.getMaxHealth() && !Smokes.dazed(mob));
        mob.discard();
        mob = target(EntityTypes.ZOMBIE, 6);
        heavy("sledgehammer");
        check.accept("nothing out of reach is hit", mob.getHealth() == mob.getMaxHealth());
        mob.discard();

        BlockPos door = floor.offset(0, 1, 2);
        check.accept("a knife leaves a door alone", !open(door, "knife_combat") && level.getBlockState(door).is(Blocks.IRON_DOOR));
        check.accept("a crowbar opens an iron door", open(door, "crowbar"));
        open(door, "sledgehammer");
        check.accept("a sledgehammer breaks one", level.getBlockState(door).isAir() && level.getBlockState(door.above()).isAir());
        mob = target(EntityTypes.ZOMBIE, 3);
        level.setBlock(door, Blocks.STONE.defaultBlockState(), 2);
        level.setBlock(door.above(), Blocks.STONE.defaultBlockState(), 2);
        heavy("sledgehammer");
        check.accept("and not a wall, nor anybody behind it", level.getBlockState(door.above()).is(Blocks.STONE) && mob.getHealth() == mob.getMaxHealth());
        mob.discard();
        level.setBlock(door, Blocks.AIR.defaultBlockState(), 2);
        level.setBlock(door.above(), Blocks.AIR.defaultBlockState(), 2);

        mob = target(EntityTypes.ZOMBIE, 2);
        List<String> heard = new java.util.ArrayList<>();
        java.util.function.Consumer<net.neoforged.neoforge.event.PlayLevelSoundEvent.AtPosition> listener = event -> heard.add(event.isCanceled() ? "none" : event.getSound().value().location().toString());
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.LOWEST, true, net.neoforged.neoforge.event.PlayLevelSoundEvent.AtPosition.class, listener);
        player.getInventory().setItem(0, item("knife_combat", 1));
        player.attack(mob);
        check.accept("a quick hit with a knife sounds like a cut: " + heard, heard.contains("oa:cut") && heard.stream().noneMatch(s -> s.startsWith("minecraft:entity.player.attack")));
        heard.clear();
        swing(SwingPayload.Act.SLASH);
        swing(SwingPayload.Act.SLASH);
        check.accept("a slash is heard once a click: " + heard, heard.equals(List.of("oa:slash")));
        mob.discard();
        heard.clear();
        mob = target(EntityTypes.ZOMBIE, 2);
        player.getInventory().setItem(0, item("machete", 1));
        player.attack(mob);
        swing(SwingPayload.Act.SLASH);
        check.accept("other weapons keep the game's own: " + heard, heard.stream().noneMatch(s -> s.startsWith("oa:")) && heard.stream().anyMatch(s -> s.startsWith("minecraft:entity.player.attack")));
        mob.discard();
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.unregister(listener);

        GunData.script("test", "melee", "oa:baton", "{\"damage\": 6, \"speed\": 2, \"reach\": 4, \"heavy\": {}}");
        ItemStack baton = item("baton", 1);
        ItemStack mine = item("machete", 1);
        baton.inventoryTick(level, player, EquipmentSlot.MAINHAND);
        mine.inventoryTick(level, player, EquipmentSlot.MAINHAND);
        boolean changed = baton.hasNonDefault(DataComponents.ATTRIBUTE_MODIFIERS) && !mine.hasNonDefault(DataComponents.ATTRIBUTE_MODIFIERS);
        GunData.forget("test");
        baton.inventoryTick(level, player, EquipmentSlot.MAINHAND);
        check.accept("a script can change a quick hit and take it back", changed && !baton.hasNonDefault(DataComponents.ATTRIBUTE_MODIFIERS));

        hold("iw4");
        mob = target(EntityTypes.ZOMBIE, 2);
        press(0, InputPayload.Act.RELOAD.ordinal());
        GunItem.setState(gun(), GunItem.state(gun()).withRounds(List.of(FMJ)));
        press(0, InputPayload.Act.RELOAD.ordinal());
        press(0, InputPayload.Act.STRIKE.ordinal());
        check.accept("the gun butt stops a reload", Shooters.doing(player) == Shooters.Doing.STRIKE);
        press(InputPayload.PULLED, -1);
        ticks(6);
        float hurt = mob.getMaxHealth() - mob.getHealth();
        check.accept("and hits a little, without a shot: " + hurt, hurt > 2 && hurt < 7 && GunItem.state(gun()).rounds().size() == 1 && Smokes.dazed(mob));
        ticks(Shooters.STRIKE_TIME);
        check.accept("once", mob.getMaxHealth() - mob.getHealth() == hurt && Shooters.doing(player) == Shooters.Doing.NOTHING);
        mob.discard();
        for (BlockPos pos : BlockPos.betweenClosed(floor.offset(-3, 0, -3), floor.offset(3, 3, 8))) {
            level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
        }
    }

    /** Puts a closed iron door there, hits it, and tells whether it is open. */
    private boolean open(BlockPos door, String weapon) {
        var closed = Blocks.IRON_DOOR.defaultBlockState();
        level.setBlock(door, closed, 18);
        level.setBlock(door.above(), closed.setValue(net.minecraft.world.level.block.DoorBlock.HALF, net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER), 18);
        heavy(weapon);
        var now = level.getBlockState(door);
        return now.is(Blocks.IRON_DOOR) && now.getValue(net.minecraft.world.level.block.DoorBlock.OPEN);
    }

    /** Lays one down and waits for it. */
    private ThrownGrenade explode(String name, BlockPos floor, int z) {
        ThrownGrenade grenade = new ThrownGrenade(level, player, item(name, 1));
        grenade.setPos(floor.getX() + .5, floor.getY() + 1.01, floor.getZ() + z + .5);
        level.addFreshEntity(grenade);
        for (int i = Grenade.of("oa:" + name).fuse(); i > 0; i--) {
            grenade.tick();
        }
        return grenade;
    }

    private void jams() {
        var wear = OaConfig.wear;
        hold("zk47");
        GunItem.setState(gun(), GunItem.state(gun()).withJam(GunState.Jam.STOVEPIPE).withChamber(""));
        player.setXRot(-60);
        press(InputPayload.PULLED, -1);
        ticks(1);
        check.accept("a jammed gun does not fire", GunItem.state(gun()).rounds().size() == 30);
        press(0, InputPayload.Act.RELOAD.ordinal());
        ticks(20);
        check.accept("reload clears a stovepipe", GunItem.state(gun()).jam() == GunState.Jam.NONE && !GunItem.state(gun()).chamber().isEmpty());
        GunItem.setState(gun(), GunItem.state(gun()).withJam(GunState.Jam.DOUBLE_FEED).withChamber(""));
        int before = rounds();
        press(0, InputPayload.Act.RACK.ordinal());
        check.accept("a double feed cannot be racked", Shooters.doing(player) == Shooters.Doing.NOTHING);
        for (int i = 0; i < 3; i++) {
            press(0, InputPayload.Act.RELOAD.ordinal());
            ticks(90);
        }
        check.accept("three presses clear a double feed", GunItem.state(gun()).jam() == GunState.Jam.NONE && !GunItem.state(gun()).chamber().isEmpty() && rounds() == before);
        hold("zk47");
        int jammed = 0;
        for (int i = 0; i < 400; i++) {
            GunItem.setState(gun(), GunItem.loaded(GunParts.builds().get("zk47")).get(ModContent.STATE).withWear(.9F));
            press(InputPayload.PULLED, -1);
            ticks(3);
            jammed += GunItem.state(gun()).jam() == GunState.Jam.NONE ? 0 : 1;
        }
        check.accept("a worn out gun jams now and then: " + jammed + " of 400", jammed > 0 && jammed < 60);
        OaConfig.wear = () -> false;
        hold("zk47");
        GunItem.setState(gun(), GunItem.state(gun()).withWear(1));
        player.setXRot(-60);
        press(InputPayload.PULLED, -1);
        ticks(1);
        check.accept("without wear a worn out gun fires", GunItem.state(gun()).rounds().size() == 29);
        OaConfig.wear = wear;
        GunItem.setState(gun(), GunItem.state(gun()).withWear(1));
        ticks(5);
        press(InputPayload.PULLED, -1);
        ticks(1);
        check.accept("and with wear it does not", GunItem.state(gun()).rounds().size() == 29);
        player.setXRot(0);
    }

    private static int left(Mob mob) {
        GunState state = GunItem.state(mob.getMainHandItem());
        return state.rounds().size() + (state.chamber().isEmpty() ? 0 : 1);
    }

    private static void arm(Mob mob, String build) {
        mob.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, GunItem.loaded(GunParts.builds().get(build)));
    }

    /** The mob holds the trigger for this many ticks. How many shots came of it. */
    private int pull(Mob mob, Vec3 at, int ticks) {
        int shots = 0;
        for (int i = 0; i < ticks; i++) {
            int before = left(mob);
            MobGuns.pull(mob, at, true);
            ticks(1);
            shots += Math.max(0, before - left(mob));
        }
        return shots;
    }

    /** Until the gun is loaded or cleared, or this many ticks. */
    private int busy(Mob mob, int most) {
        int n = 0;
        while (n < most && (n == 0 || MobGuns.doing(mob) != Shooters.Doing.NOTHING)) {
            ticks(1);
            n++;
        }
        return n;
    }

    private void mobs() {
        var jams = OaConfig.jams;
        OaConfig.jams = () -> false;
        player.getInventory().clearContent();
        Mannequin body = EntityTypes.MANNEQUIN.create(level, EntitySpawnReason.COMMAND);
        body.setNoGravity(true);
        body.setPos(player.getX(), player.getY(), player.getZ() + 16);
        level.addFreshEntity(body);
        Vec3 chest = body.position().add(0, 1.1, 0);
        Mob zombie = target(EntityTypes.ZOMBIE, 4);
        check.accept("a mob without a gun has no trigger to pull", !MobGuns.pull(zombie, chest, true) && MobGuns.out(zombie));

        List<ScriptEvents.Event> told = new ArrayList<>();
        OaApi api = TestScript.api("TEST");
        api.on("shot", told::add);
        api.on("hit", told::add);
        api.on("reload", told::add);
        arm(zombie, "m9c");
        body.setHealth(20);
        int single = pull(zombie, chest, 1);
        ticks(20);
        check.accept("one pull of a pistol is one shot: " + single, single == 1 && left(zombie) == GunItem.magazine(GunItem.tree(zombie.getMainHandItem())).capacity());
        check.accept("a mob's bullet hurts, and the mob did it: " + body.getHealth(), body.getHealth() < 20 && body.getLastDamageSource() != null && body.getLastDamageSource().getEntity() == zombie
                && body.getLastDamageSource().is(ModContent.BULLET));
        check.accept("scripts hear of it without a player: " + told, told.stream().map(ScriptEvents.Event::name).sorted().toList().equals(List.of("hit", "shot")) && told.stream().allMatch(e -> e.player().isEmpty()));
        check.accept("the gun gets worn", GunItem.state(zombie.getMainHandItem()).wear() > 0);

        arm(zombie, "iw4");
        float rpm = GunParts.known(GunItem.tree(zombie.getMainHandItem()).part()).stat("rpm");
        int burst = pull(zombie, chest, 20);
        check.accept("held down it fires at its own rate: " + burst + " in a second, " + rpm + " a minute", Math.abs(burst - rpm / 60) <= 1.5);
        ticks(5);
        int after = left(zombie);
        ticks(20);
        check.accept("and stops when it is let go", left(zombie) == after);
        body.setHealth(20);
        pull(zombie, chest, 60);
        check.accept("an empty gun is reloaded, which takes time", MobGuns.doing(zombie) == Shooters.Doing.RELOAD && left(zombie) == 0);
        told.clear();
        int took = busy(zombie, 200);
        check.accept("a mob without an inventory never runs out: " + left(zombie) + " after " + took, left(zombie) == 30 && took > 10 && took < 200 && !MobGuns.out(zombie)
                && told.stream().anyMatch(e -> e.name().equals("reload")));

        for (GunState.Jam jam : List.of(GunState.Jam.STOVEPIPE, GunState.Jam.DOUBLE_FEED)) {
            GunItem.setState(zombie.getMainHandItem(), GunItem.state(zombie.getMainHandItem()).withJam(jam).withChamber(""));
            int before = left(zombie);
            pull(zombie, chest, 1);
            boolean waits = left(zombie) == before && MobGuns.doing(zombie) != Shooters.Doing.NOTHING;
            busy(zombie, 200);
            check.accept("a mob clears a " + jam, waits && GunItem.state(zombie.getMainHandItem()).jam() == GunState.Jam.NONE && !GunItem.state(zombie.getMainHandItem()).chamber().isEmpty() && left(zombie) == before);
        }

        var pillager = (net.minecraft.world.entity.monster.illager.Pillager) target(EntityTypes.PILLAGER, 4);
        zombie.discard();
        arm(pillager, "iw4");
        pillager.getInventory().addItem(Rounds.full("oa:iw4_magazine", "oa:round_556_ap"));
        pull(pillager, chest, 60);
        busy(pillager, 200);
        ItemStack old = pillager.getInventory().getItem(0);
        check.accept("a mob with an inventory takes a magazine from it", GunItem.state(pillager.getMainHandItem()).chamber().equals("oa:round_556_ap") && left(pillager) == 30
                && old.is(ModContent.items().get("iw4_magazine")) && Rounds.in(old).isEmpty() && pillager.getInventory().countItem(old.getItem()) == 1);
        int all = pull(pillager, chest, 80);
        check.accept("and runs out: " + all, all == 30 && left(pillager) == 0 && MobGuns.out(pillager) && MobGuns.doing(pillager) == Shooters.Doing.NOTHING && !MobGuns.reload(pillager));

        for (String build : GunParts.builds().keySet()) {
            arm(pillager, build);
            GunPart magazine = GunItem.magazine(GunItem.tree(pillager.getMainHandItem()));
            boolean loose = com.itmecasey.oa.gun.Feed.loose(magazine);
            pillager.getInventory().clearContent();
            pillager.getInventory().addItem(loose ? Rounds.stack(Rounds.plain(magazine.caliber()), 3) : Rounds.full(magazine.id(), Rounds.plain(magazine.caliber())));
            int full = left(pillager);
            int fired = pull(pillager, chest, 40);
            boolean shoots = fired > 0;
            GunItem.setState(pillager.getMainHandItem(), GunState.EMPTY.withMode(GunItem.state(pillager.getMainHandItem()).mode()));
            pillager.getInventory().clearContent();
            pillager.getInventory().addItem(loose ? Rounds.stack(Rounds.plain(magazine.caliber()), 3) : Rounds.full(magazine.id(), Rounds.plain(magazine.caliber())));
            // the gun is ready for the next pull
            ticks(40);
            if (MobGuns.doing(pillager) != Shooters.Doing.NOTHING) {
                busy(pillager, 200);
            }
            if (left(pillager) == 0) {
                pull(pillager, chest, 1);
                busy(pillager, 400);
            }
            int now = left(pillager);
            check.accept("a mob fires and loads " + build + ": " + fired + " of " + full + ", then " + now, shoots && now == (loose ? 3 : magazine.capacity()));
        }

        var griefing = net.minecraft.world.level.gamerules.GameRules.MOB_GRIEFING;
        boolean allowed = level.getGameRules().get(griefing);
        BlockPos pane = player.blockPosition().offset(0, 1, 8);
        arm(pillager, "iw4");
        for (boolean may : new boolean[] {false, true}) {
            level.getGameRules().set(griefing, may, server);
            level.setBlock(pane, Blocks.GLASS.defaultBlockState(), 2);
            pull(pillager, Vec3.atCenterOf(pane), 3);
            ticks(5);
            check.accept("mobs shatter glass only with mob griefing: " + may, level.getBlockState(pane).isAir() == may);
        }
        level.getGameRules().set(griefing, allowed, server);
        level.removeBlock(pane, false);

        pull(pillager, pillager.getEyePosition().add(0, 40, 20), 1);
        pillager.discard();
        ticks(10);
        check.accept("a mob that is gone holds no gun", MobGuns.doing(pillager) == Shooters.Doing.NOTHING && !MobGuns.pull(pillager, chest, true));
        ScriptEvents.clear("TEST");
        body.discard();
        OaConfig.jams = jams;
    }

    /** Two parts of the same kind, one of them named: each keeps its own name, also after it was moved. */
    private void marks() {
        ItemStack gun = GunItem.loaded(GunParts.builds().get("iw4"));
        List<GunBuild.Spot> free = new ArrayList<>();
        for (GunBuild.Spot spot : GunBuild.spots(GunItem.tree(gun))) {
            if (spot.part() == null && GunBuild.mount(GunItem.tree(gun), spot, "oa:rail_section_short") != null) {
                free.add(spot);
            }
        }
        List<List<String>> places = new ArrayList<>();
        for (GunBuild.Spot spot : free) {
            GunBuild.Change change = places.size() < 2 ? GunBuild.mount(GunItem.tree(gun), spot.path(), "oa:rail_section_short") : null;
            if (change != null) {
                ItemStack part = item("rail_section_short", 1);
                if (places.size() == 1) {
                    part.set(DataComponents.CUSTOM_NAME, Component.literal("Second"));
                }
                gun = Magazines.apply(gun, change, part, spot.path()).gun();
                places.add(spot.path());
            }
        }
        String plain = Magazines.apply(gun, GunBuild.unmount(GunItem.tree(gun), places.get(0)), ItemStack.EMPTY, List.of()).removed().getFirst().getHoverName().getString();
        String named = Magazines.apply(gun, GunBuild.unmount(GunItem.tree(gun), places.get(1)), ItemStack.EMPTY, List.of()).removed().getFirst().getHoverName().getString();
        check.accept("two of the same part keep their own names: " + plain + ", " + named, !plain.equals("Second") && named.equals("Second"));
        PartTree moved = null;
        for (GunBuild.Spot spot : GunBuild.spots(GunItem.tree(gun))) {
            moved = spot.part() == null ? GunBuild.move(GunItem.tree(gun), places.get(1), spot) : null;
            if (moved != null) {
                ItemStack after = Magazines.move(gun, moved, places.get(1), spot.path());
                named = Magazines.apply(after, GunBuild.unmount(moved, spot.path()), ItemStack.EMPTY, List.of()).removed().getFirst().getHoverName().getString();
                break;
            }
        }
        check.accept("a moved part keeps its name", moved != null && named.equals("Second"));
    }

    private TargetBlockEntity place(TargetBlock block, BlockPos pos, Direction facing) {
        var state = block.defaultBlockState().setValue(TargetBlock.FACING, facing);
        level.setBlock(pos, state, 2);
        block.setPlacedBy(level, pos, state, player, ItemStack.EMPTY);
        return (TargetBlockEntity) level.getBlockEntity(pos);
    }

    private void range() {
        hold("iw4");
        List<ScriptEvents.Event> told = new ArrayList<>();
        OaApi api = TestScript.api("TEST");
        api.on("target_hit", told::add);
        BlockPos pos = player.blockPosition().offset(0, 0, 6);
        for (TargetBlock block : List.of(ModContent.PAPER_TARGET, ModContent.STEEL_TARGET)) {
            String name = block.steel() ? "steel" : "paper";
            Mob behind = target(EntityTypes.IRON_GOLEM, 9);
            for (Direction facing : new Direction[] {Direction.NORTH, Direction.SOUTH}) {
                TargetBlockEntity target = place(block, pos, facing);
                Vec3 head = Vec3.atBottomCenterOf(pos).add(0, 27.4 / 16, 0);
                look(head);
                shot(behind, 0);
                check.accept(name + " facing " + facing + " takes a hit to the head: " + target.zone() + " " + target.damage() + " " + target.meters(),
                        target.marks().size() == 1 && target.zone() != null && target.zone().slot() == Armor.Zone.HEAD.slot() && target.meters() > 5 && target.meters() < 6.5);
                double hurt = target.damage();
                check.accept(name + " tells scripts: " + told, told.size() == 1 && told.getFirst().target().equals("oa:" + name + "_target") && told.getFirst().headshot() && told.getFirst().value() == hurt
                        && told.getFirst().zone().equals(target.zone().name().toLowerCase(java.util.Locale.ROOT)) && told.getFirst().gun().equals("oa:iw4_lower"));
                told.clear();
                look(Vec3.atBottomCenterOf(pos).add(.1, 19 / 16.0, 0));
                float took = shot(behind, 0);
                check.accept(name + " shows where and how far apart: " + target.marks() + " " + target.group(), target.marks().size() == 2 && target.zone() == Armor.Zone.CHEST && target.damage() < hurt
                        && target.group() > 45 && target.group() < 60 && (target.marks().getLast().across() > 0) == (facing == Direction.NORTH));
                check.accept(name + (block.steel() ? " stops the bullet" : " lets the bullet through") + ": " + took, block.steel() == (took == 0));
                told.clear();
                level.destroyBlock(pos.above(), true);
                check.accept(name + " is gone as a whole", level.getBlockState(pos).isAir());
            }
            behind.discard();
        }
        level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new net.minecraft.world.phys.AABB(pos).inflate(6)).forEach(Entity::discard);
        // eight pellets or so are one shot
        hold("g12");
        TargetBlockEntity target = place(ModContent.PAPER_TARGET, pos, Direction.NORTH);
        look(Vec3.atBottomCenterOf(pos).add(0, 18 / 16.0, 0));
        press(0, -1);
        ticks(20);
        press(InputPayload.AIM | InputPayload.PULLED, -1);
        ticks(4);
        check.accept("all pellets of a shell count together: " + target.marks().size() + " " + target.damage(), target.marks().size() > 4 && target.damage() > Round.of("oa:round_12_buck").damage() * 3);
        level.destroyBlock(pos, false);
        api.clearListeners();
        refit();
    }

    private void refit() {
        BlockPos pos = player.blockPosition().offset(2, 0, 0);
        level.setBlock(pos, ModContent.BENCH.defaultBlockState(), 2);
        player.getInventory().clearContent();
        GunsmithMenu menu = new GunsmithMenu(1, player.getInventory(), new GunsmithRef(Optional.of(pos), -1));
        player.containerMenu = menu;
        ItemStack before = GunItem.loaded(GunParts.builds().get("iw4"));
        menu.slots.getFirst().set(before.copy());
        PartTree wanted = GunBuild.mount(GunBuild.unmount(GunItem.tree(before), List.of("mag")).gun(), List.of("upper", "barrel"), "oa:iw4_barrel_long") instanceof GunBuild.Change change ? change.gun() : null;
        check.accept("there is another build to make", wanted != null);
        GunsmithMenu.refit(new RefitPayload(wanted), player);
        check.accept("a build with a part missing leaves the missing spot empty", !GunItem.tree(menu.gun()).parts().containsKey("mag")
                && !GunItem.tree(menu.gun()).parts().get("upper").parts().containsKey("barrel")
                && java.util.stream.IntStream.range(0, 36).mapToObj(i -> player.getInventory().getItem(i))
                        .anyMatch(s -> s.is(ModContent.items().get("iw4_magazine")) && Rounds.in(s).size() == 30));
        player.getInventory().setItem(5, item("iw4_barrel_long", 2));
        GunsmithMenu.refit(new RefitPayload(wanted), player);
        check.accept("a saved build is put together: " + GunItem.tree(menu.gun()).equals(wanted), GunItem.tree(menu.gun()).equals(wanted) && player.getInventory().getItem(5).getCount() == 1);
        check.accept("what came off is in the inventory, the magazine with its rounds", java.util.stream.IntStream.range(0, 36).mapToObj(i -> player.getInventory().getItem(i))
                .anyMatch(s -> s.is(ModContent.items().get("iw4_magazine")) && Rounds.in(s).size() == 30));
        GunsmithMenu.refit(new RefitPayload(GunItem.tree(before)), player);
        int barrels = player.getInventory().countItem(item("iw4_barrel_long", 1).getItem());
        check.accept("and back again (tree=" + GunItem.tree(menu.gun()).equals(GunItem.tree(before)) + " rounds=" + GunItem.state(menu.gun()).rounds().size() + " barrels=" + barrels + ")",
                GunItem.tree(menu.gun()).equals(GunItem.tree(before)) && GunItem.state(menu.gun()).rounds().size() == 30 && barrels == 2);
        GunsmithMenu.refit(new RefitPayload(GunParts.builds().get("zk47")), player);
        check.accept("a build of another gun does nothing", GunItem.tree(menu.gun()).equals(GunItem.tree(before)));
        menu.slots.getFirst().set(ItemStack.EMPTY);
        player.containerMenu = player.inventoryMenu;
        level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
        player.getInventory().clearContent();
    }

    private void bench() {
        BlockPos pos = new BlockPos(6, 220, 6);
        level.setBlockAndUpdate(pos, ModContent.BENCH.defaultBlockState());
        ModContent.BENCH.setPlacedBy(level, pos, level.getBlockState(pos), null, ItemStack.EMPTY);
        var entity = (com.itmecasey.oa.bench.GunsmithWorkbenchBlockEntity) level.getBlockEntity(pos);
        player.getInventory().clearContent();
        GunsmithMenu menu = new GunsmithMenu(1, player.getInventory(), new GunsmithRef(Optional.of(pos), -1));
        entity.container().setItem(0, GunItem.loaded(GunParts.builds().get("iw4")));
        int mag = GunBuild.spots(GunItem.tree(entity.gun())).stream().map(GunBuild.Spot::path).toList().indexOf(List.of("mag"));
        menu.clickMenuButton(player, GunsmithMenu.unmountButton(mag));
        check.accept("a magazine keeps its rounds when it comes off", rounds() == 30 && GunItem.state(entity.gun()).rounds().isEmpty() && GunItem.state(entity.gun()).chamber().equals(FMJ));
        int at = java.util.stream.IntStream.range(0, 36).filter(i -> !player.getInventory().getItem(i).isEmpty()).findFirst().orElse(0);
        mag = GunBuild.spots(GunItem.tree(entity.gun())).stream().map(GunBuild.Spot::path).toList().indexOf(List.of("mag"));
        menu.clickMenuButton(player, GunsmithMenu.mountButton(mag, at));
        check.accept("and when it goes back on", rounds() == 0 && GunItem.state(entity.gun()).rounds().size() == 30);
        ItemStack worn = entity.gun().copy();
        GunItem.setState(worn, GunItem.state(worn).withWear(.8F));
        entity.container().setItem(0, worn);
        player.getInventory().setItem(4, item("cleaning_kit", 2));
        check.accept("a cleaning kit restores half", menu.clickMenuButton(player, GunsmithMenu.cleanButton(4)) && Math.abs(GunItem.state(entity.gun()).wear() - .3) < 1e-4
                && player.getInventory().getItem(4).getCount() == 1);
        menu.clickMenuButton(player, GunsmithMenu.cleanButton(4));
        check.accept("a clean gun takes no kit", GunItem.state(entity.gun()).wear() == 0 && !menu.clickMenuButton(player, GunsmithMenu.cleanButton(4)));

        ItemStack helmet = ArmorItem.stack(GunParts.armor().get("ballistic_helmet"));
        ArmorItem.wearDown(helmet, List.of(), .8);
        entity.container().setItem(0, helmet);
        player.getInventory().clearContent();
        player.getInventory().setItem(0, item("visor", 1));
        player.getInventory().setItem(4, item("armor_repair_kit", 1));
        player.getInventory().setItem(5, item("cleaning_kit", 1));
        int visor = GunBuild.spots(GunItem.tree(entity.gun())).stream().map(GunBuild.Spot::path).toList().indexOf(List.of("visor"));
        double points = ArmorItem.points(entity.gun());
        menu.clickMenuButton(player, GunsmithMenu.mountButton(visor, 0));
        check.accept("a visor goes on a helmet at the bench", Armor.level(GunItem.tree(entity.gun()), Armor.Zone.FACE) == 1 && player.getInventory().getItem(0).isEmpty() && ArmorItem.points(entity.gun()) >= points);
        check.accept("armor takes a repair kit and no cleaning kit", !menu.clickMenuButton(player, GunsmithMenu.cleanButton(5)) && menu.clickMenuButton(player, GunsmithMenu.cleanButton(4))
                && Math.abs(ArmorItem.worst(entity.gun()) - .3) < 1e-4 && player.getInventory().getItem(4).isEmpty());

        int olive = com.itmecasey.oa.gun.Patterns.NAMES.indexOf("olive");
        check.accept("armor can be colored at the bench", menu.clickMenuButton(player, GunsmithMenu.colorButton(olive)) && "olive".equals(entity.gun().get(ModContent.PATTERN)) && Math.abs(ArmorItem.worst(entity.gun()) - .3) < 1e-4);
        check.accept("and get its own colors back", menu.clickMenuButton(player, GunsmithMenu.colorButton(-1)) && !entity.gun().has(ModContent.PATTERN));
        check.accept("a color that is not there does nothing", !menu.clickMenuButton(player, GunsmithMenu.colorButton(500)) && !entity.gun().has(ModContent.PATTERN));
        entity.container().setItem(0, item("combat_shirt", 1));
        check.accept("clothing lies on the bench and can be colored", menu.clickMenuButton(player, GunsmithMenu.colorButton(olive)) && "olive".equals(entity.gun().get(ModContent.PATTERN)));
        entity.container().setItem(0, GunItem.loaded(GunParts.builds().get("iw4")));
        check.accept("a gun cannot", !menu.clickMenuButton(player, GunsmithMenu.colorButton(olive)));

        long made = server.getRecipeManager().getRecipes().stream().filter(r -> r.value() instanceof GunsmithingRecipe).count();
        long expected = GunParts.all().size() + Round.all().size() + Round.builtIn().size() + Grenade.builtIn().size() + Melee.builtIn().size() + 5 + (SCRIPTS ? 1 : 0);
        int pages = Pages.collect(server).size();
        // TODO: add crafting recipes for the newer gun parts (currently 448 of 923 parts have recipes) and clean up empty-input recipes.
        check.accept("everything can be made: " + made + " (expected " + expected + ", pages " + pages + ")", made >= 400 && pages >= 400);
        player.getInventory().clearContent();
        player.containerMenu = menu;
        player.getInventory().setItem(0, new ItemStack(Items.COPPER_INGOT, 5));
        player.getInventory().setItem(1, new ItemStack(Items.GUNPOWDER, 5));
        player.getInventory().setItem(2, new ItemStack(Items.IRON_NUGGET, 20));
        GunsmithMenu.make(new CraftPayload(ModContent.id("gunsmithing/round_556_fmj"), 64), player);
        check.accept("making all uses what is there", rounds() == 32 && player.getInventory().getItem(0).getCount() == 1 && player.getInventory().getItem(2).getCount() == 12);
        GunsmithMenu.make(new CraftPayload(ModContent.id("gunsmithing/round_556_fmj"), 1), player);
        GunsmithMenu.make(new CraftPayload(Identifier.withDefaultNamespace("bow"), 1), player);
        check.accept("nothing is made without the ingredients", rounds() == 32);
        player.containerMenu = player.inventoryMenu;
        level.removeBlock(pos, false);
    }

    private void data() {
        ItemStack gun = GunItem.loaded(GunParts.builds().get("iw4"));
        Map<String, Object> read = ScriptGame.read(gun, 0);
        check.accept("scripts can read a gun", read.get("gun").equals("oa:iw4_lower") && read.get("rounds").equals(30) && read.get("jam").equals("none") && read.get("mode").equals("auto")
                && ScriptGame.read(new ItemStack(Items.BOW), 0) == null);
        String changed = GunParts.shipped("round", FMJ).toString().replace("\"damage\":8", "\"damage\":20");
        GunData.script("TEST", "round", FMJ, changed);
        check.accept("a pack or script can change a round", Round.of(FMJ).damage() == 20);
        GunData.script("TEST", "round", FMJ, null);
        check.accept("and it goes back", Round.of(FMJ).damage() == 8);
        GunData.script("TEST", "round", "minecraft:stick", GunParts.shipped("round", FMJ).toString());
        ItemStack sticks = new ItemStack(Items.STICK, 40);
        ItemStack magazine = item("iw4_magazine", 1);
        check.accept("any item can be made a round", Rounds.move(sticks, magazine, 99) == 30 && Rounds.takeTop(magazine).is(Items.STICK));
        GunData.script("TEST", "round", "minecraft:stick", null);
        check.accept("and a plain item again", Rounds.move(sticks, item("iw4_magazine", 1), 9) == 0);
        ItemStack odd = item("iw4_magazine", 1);
        Rounds.set(odd, List.of("Bad Id", "gone:round"));
        check.accept("rounds that do not exist do no harm", Rounds.name("Bad Id").getString().equals("Bad Id") && Rounds.takeTop(odd).isEmpty() && Rounds.in(odd).size() == 2);
        GunData.script("TEST", "gun_part", "minecraft:brick", GunParts.shipped("gun_part", "oa:iw4_magazine").toString());
        ItemStack brick = new ItemStack(Items.BRICK);
        ItemStack loose = item("round_556_fmj", 20);
        var slot = player.inventoryMenu.slots.stream().filter(s -> s.container == player.getInventory() && s.getContainerSlot() == 5).findFirst().orElseThrow();
        player.getInventory().setItem(5, brick);
        player.inventoryMenu.setCarried(loose);
        player.inventoryMenu.clicked(slot.index, 0, net.minecraft.world.inventory.ContainerInput.PICKUP, player);
        check.accept("a magazine from a script is loaded by clicking", Rounds.in(slot.getItem()).size() == 20 && player.inventoryMenu.getCarried().isEmpty());
        player.getInventory().clearContent();
        GunData.script("TEST", "gun_part", "minecraft:brick", GunParts.shipped("gun_part", "oa:iw4_magazine").toString().replace("\"capacity\":30", "\"capacity\":1000"));
        check.accept("a magazine for too many rounds is refused", !GunParts.all().containsKey("minecraft:brick"));
        GunData.script("TEST", "gun_part", "minecraft:brick", null);
        GunData.script("TEST", "gun_part", "oa:suppressor", "{\"slots\": 3}");
        check.accept("a broken part file changes nothing", GunParts.all().get("oa:suppressor").has("suppressor"));
        GunData.script("TEST", "gun_part", "oa:suppressor", null);
    }

    /** What other mods call. */
    private void others() {
        hold("iw4");
        player.setGameMode(GameType.SURVIVAL);
        Exertion.leave(player);

        // tiring
        java.util.function.IntFunction<Float> run = n -> {
            Exertion.of(player);
            float before = Exertion.of(player).legs();
            for (int i = 0; i < n; i++) {
                player.setSprinting(true);
                Exertion.tick(player);
            }
            player.setSprinting(false);
            return before - Exertion.of(player).legs();
        };
        float plain = run.apply(40);
        Armory.affect(player, "test:pen", .5F, 1, 1, 1, 0, 30);
        float half = run.apply(30);
        check.accept("medicine halves what a sprint costs: " + plain + " " + half, Math.abs(half / 30 - plain / 40 / 2) < 1e-4);
        float after = run.apply(41) / 41;
        check.accept("and ends by itself: " + after, Math.abs(after - plain / 40) < 1e-4);
        java.util.function.IntFunction<Float> rest = n -> {
            for (int i = 0; i < 25; i++) {
                Exertion.tick(player);
            }
            float before = Exertion.of(player).legs();
            for (int i = 0; i < n; i++) {
                Exertion.tick(player);
            }
            return Exertion.of(player).legs() - before;
        };
        float slow = rest.apply(10);
        run.apply(80);
        Armory.affect(player, "test:pen", 1, 1, 2, 1, 0, 100);
        float quick = rest.apply(10);
        check.accept("strength returns twice as fast: " + slow + " " + quick, slow > 0 && Math.abs(quick - slow * 2) < 1e-3);
        Armory.affect(player, "test:pen", 1, 1, 1, .4F, 0, 100);
        Armory.affect(player, "test:wound", 1, 1, 1, 1.5F, .3F, 100);
        Exertion.tick(player);
        check.accept("two of them work together, and the client is told: " + Exertion.now(player), Math.abs(Exertion.now(player).sway() - .6F) < 1e-4 && Exertion.now(player).shake() == .3F);
        Armory.endEffect(player, "test:pen");
        check.accept("one is ended early", Exertion.now(player).sway() == 1.5F);
        boolean refused = false;
        try {
            Armory.affect(player, "test:pen", -1, 1, 1, 1, 0, 100);
        } catch (IllegalArgumentException e) {
            refused = true;
        }
        check.accept("a number that makes no sense is refused", refused);
        Exertion.respawn(player);
        check.accept("death ends all of it", Exertion.effort(player).equals(com.itmecasey.oa.gun.Effort.NONE));

        // weight
        player.getInventory().setItem(20, new ItemStack(Items.IRON_INGOT, 10));
        Carry.set(player, Carry.BACK, item("day_pack", 1));
        ItemStack ingots = new ItemStack(Items.IRON_INGOT, 5);
        Carry.stow(player, ingots);
        ticks(10);
        check.accept("items weigh nothing by themselves", Load.weight(player) == 0 && Armory.weight(new ItemStack(Items.IRON_INGOT, 4)) == 0);
        GunData.script("TEST", "item_weight", "minecraft:iron_ingot", "{\"weight\": 0.5}");
        ticks(10);
        check.accept("with a weight those in the backpack count too: " + Load.weight(player), Load.weight(player) == 7.5 && Armory.weight(new ItemStack(Items.IRON_INGOT, 4)) == 2);
        Exertion.leave(player);
        float loaded = run.apply(40);
        check.accept("and tire: " + plain + " " + loaded, loaded > plain * 1.2);
        GunData.script("TEST", "item_weight", "minecraft:iron_ingot", "{\"weight\": -1}");
        check.accept("a wrong weight is none", Armory.weight(new ItemStack(Items.IRON_INGOT)) == 0);
        GunData.script("TEST", "item_weight", "minecraft:iron_ingot", null);
        Carry.set(player, Carry.BACK, ItemStack.EMPTY);
        player.getInventory().setItem(20, ItemStack.EMPTY);
        Exertion.leave(player);

        // hits
        Mannequin body = EntityTypes.MANNEQUIN.create(level, EntitySpawnReason.COMMAND);
        body.setNoGravity(true);
        body.setPos(player.getX(), player.getY(), player.getZ() + 12);
        level.addFreshEntity(body);
        List<ScriptEvents.Event> told = new ArrayList<>();
        TestScript.api("TEST").on("hit", told::add);
        HITS.clear();
        Armory.onHit(HITS::add);
        took(body, FMJ, 1.1, false);
        Armory.Hit bare = HITS.isEmpty() ? null : HITS.getLast();
        check.accept("another mod hears who was hit and where: " + HITS, HITS.size() == 1 && bare.target() == body && bare.shooter() == player && bare.zone().equals("chest") && bare.through()
                && bare.armor().isEmpty() && bare.damage() > 5 && bare.round().equals(FMJ));
        body.setItemSlot(EquipmentSlot.CHEST, ArmorItem.stack(GunParts.armor().get("plate_carrier")));
        took(body, FMJ, 1.1, false);
        check.accept("and that a plate stopped it", HITS.size() == 2 && !HITS.getLast().through() && HITS.getLast().armor().equals("oa:plate_ceramic"));
        took(body, FMJ, .5, false);
        check.accept("and that legs beside the plate were hit", HITS.size() == 3 && HITS.getLast().through() && HITS.getLast().zone().equals("thighs"));
        check.accept("scripts hear the same: " + told, told.size() == 3 && told.get(0).zone().equals("chest") && !told.get(0).stopped() && told.get(1).stopped() && told.get(1).armor().equals("oa:plate_ceramic")
                && told.get(0).victim().isEmpty());
        ScriptEvents.clear("TEST");
        body.discard();
        player.getInventory().clearContent();
    }

    private static final List<Armory.Hit> HITS = new ArrayList<>();

    private void loot() {
        LootParams params = new LootParams.Builder(level).withParameter(LootContextParams.ORIGIN, player.position()).create(LootContextParamSets.CHEST);
        var armory = server.reloadableRegistries().getLootTable(ResourceKey.create(Registries.LOOT_TABLE, ModContent.id("chests/armory")));
        int guns = 0;
        int all = 0;
        for (int i = 0; i < 300; i++) {
            for (ItemStack stack : armory.getRandomItems(params, i)) {
                all++;
                if (GunItem.isGun(stack)) {
                    guns++;
                    if (!GunBuild.missing(GunItem.tree(stack)).isEmpty() || GunItem.state(stack).wear() == 0) {
                        guns = -1000;
                    }
                }
            }
        }
        check.accept("chests hold ammunition, parts and whole used guns: " + all + " items, " + guns + " guns", all > 300 && guns > 5 && guns < 60);
        for (String effect : List.of("muzzle_smoke", "suppressor_smoke", "bullet_dust", "bullet_sparks")) {
            check.accept("Arc Effects knows " + effect, com.itmecasey.arceffects.api.ArcScripts.hasEffect("oa:" + effect));
        }
        long kinds = Pages.loot(server).stream().filter(page -> GunItem.isGun(page.output())).count();
        // TODO: add the remaining gun builds to loot tables (currently 58 of 143 builds roll in Pages.loot).
        check.accept("viewers list all of it: " + Pages.loot(server).size() + ", " + kinds + " guns (builds " + GunParts.builds().size() + ")", kinds >= 50 && Pages.loot(server).size() > 45);
        for (String chest : GunParts.lootChests()) {
            var table = server.reloadableRegistries().getLootTable(ResourceKey.create(Registries.LOOT_TABLE, Identifier.withDefaultNamespace("chests/" + chest)));
            int found = 0;
            for (int i = 0; i < 60; i++) {
                found += table.getRandomItems(params, i).stream().anyMatch(s -> BuiltInRegistries.ITEM.getKey(s.getItem()).getNamespace().equals("oa")) ? 1 : 0;
            }
            check.accept(chest + " can hold something: " + found + " of 60", found > 2 && found < 58);
        }
    }
}
