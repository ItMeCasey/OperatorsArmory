package com.itmecasey.oa.neoforge.dev;

import com.itmecasey.barelycore.api.client.BarelyCoreClient;
import com.itmecasey.oa.client.Cases;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.bench.GearMenu;
import com.itmecasey.oa.fire.GearPayload;
import com.itmecasey.oa.item.Pouches;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.bench.FieldStripPayload;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlock;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlockEntity;
import com.itmecasey.oa.client.GunsmithScreen;
import com.itmecasey.oa.client.GuideScreen;
import com.itmecasey.oa.client.GunHands;
import com.itmecasey.oa.fire.InputPayload;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.CarryItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.Wardrobe;
import com.itmecasey.oa.item.Rounds;
import com.mojang.blaze3d.platform.InputConstants;
import com.itmecasey.oa.gun.PartTree;
import java.io.IOException;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.UnaryOperator;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.input.MouseButtonInfo;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.NbtOps;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.player.ChatVisiblity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.storage.LevelStorageSource;

/** Development-only. Shows every sample gun in slots, in the hand, in frames and up close, saves frames to run/screenshots and quits. */
public final class Tour {
    private static final String WORLD = "oa_shots";
    private static final boolean LASER = "laser".equals(System.getenv("OA_TOUR"));

    private record Step(int delay, Runnable action) {
    }

    private static final Deque<Step> STEPS = new ArrayDeque<>();
    private static boolean loading;
    private static boolean planned;
    private static int idle;
    private static int wait;
    private static int g;

    private Tour() {
    }

    public static void install() {
        BarelyCoreClient.tick(minecraft -> tick(minecraft));
    }

    private static void tick(Minecraft minecraft) {
        if (minecraft.mouseHandler.isMouseGrabbed()) {
            minecraft.mouseHandler.releaseMouse();
        }
        if (PackTour.WANTED) {
            PackTour.tick(minecraft);
        } else if (!loading) {
            createWorld(minecraft);
        } else if (!planned) {
            if (minecraft.level != null && minecraft.player != null && minecraft.gui.screen() == null && ++idle > 60) {
                planned = true;
                g = minecraft.level.getHeight(Heightmap.Types.MOTION_BLOCKING, 0, 0);
                plan();
                wait = 5;
            }
        } else if (wait > 0) {
            wait--;
        } else {
            Step step = STEPS.poll();
            if (step != null) {
                step.action().run();
                wait = STEPS.isEmpty() ? 0 : STEPS.peek().delay();
            }
        }
    }

    private static void createWorld(Minecraft minecraft) {
        if (minecraft.gui.overlay() != null || minecraft.level != null || minecraft.gui.screen() == null || ++idle < 20) {
            return;
        }
        minecraft.options.pauseOnLostFocus = false;
        minecraft.options.chatVisibility().set(ChatVisiblity.HIDDEN);
        LevelStorageSource source = minecraft.getLevelSource();
        if (source.levelExists(WORLD)) {
            try (LevelStorageSource.LevelStorageAccess access = source.createAccess(WORLD)) {
                access.deleteLevel();
            } catch (IOException e) {
                System.out.println("OA-TOUR could not delete the old world: " + e);
            }
        }
        LevelSettings settings = new LevelSettings(WORLD, GameType.SURVIVAL,
                new LevelSettings.DifficultySettings(Difficulty.PEACEFUL, false, false), true, WorldDataConfiguration.DEFAULT);
        loading = true;
        idle = 0;
        minecraft.createWorldOpenFlows().createFreshLevel(WORLD, settings, new WorldOptions(0L, false, false),
                registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),
                new TitleScreen());
    }

    private static void then(int delay, Runnable action) {
        STEPS.add(new Step(delay, action));
    }

    private static void shot(int delay, String name) {
        then(delay, () -> {
            Minecraft minecraft = Minecraft.getInstance();
            Screenshot.grab(minecraft.gameDirectory, "oa_" + name + ".png", minecraft.gameRenderer.mainRenderTarget(), 1, message -> {
            });
            System.out.println("OA-TOUR shot " + name + " gui scale " + minecraft.getWindow().getGuiScale() + " window " + minecraft.getWindow().getWidth() + "x"
                    + minecraft.getWindow().getHeight());
        });
    }

    private static void onServer(Consumer<ServerPlayer> action) {
        MinecraftServer server = Minecraft.getInstance().getSingleplayerServer();
        server.execute(() -> action.accept(server.getPlayerList().getPlayers().get(0)));
    }

    private static void command(String text) {
        onServer(player -> {
            MinecraftServer server = player.level().getServer();
            server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput().withEntity(player), text);
        });
    }

    /** The gun as text for a summon command. */
    private static String snbt(PartTree tree) {
        MinecraftServer server = Minecraft.getInstance().getSingleplayerServer();
        return ItemStack.CODEC.encodeStart(server.registryAccess().createSerializationContext(NbtOps.INSTANCE), GunItem.stack(tree)).getOrThrow().toString();
    }

    private static void hold(ItemStack stack) {
        onServer(player -> {
            player.getInventory().clearContent();
            player.getInventory().setItem(player.getInventory().getSelectedSlot(), stack);
        });
    }

    private static void scale(int scale) {
        Minecraft minecraft = Minecraft.getInstance();
        // Casey: every client test is 1920x1080 at GUI scale 2, whatever a plan asks for
        minecraft.options.guiScale().set(2);
        minecraft.resizeGui();
    }

    private static void plan() {
        List<String> names = new ArrayList<>(GunParts.builds().keySet());
        then(1, () -> {
            command("time set noon");
            command("weather clear");
            command("effect give @s minecraft:resistance infinite 255 true");
            command("recipe give @s *");
            command("tp @s 0.5 " + g + " 0.5 0 0");
            command("fill -12 " + (g - 1) + " -4 12 " + (g - 1) + " 14 minecraft:smooth_stone");
            command("fill -12 " + g + " 9 12 " + (g + 9) + " 9 minecraft:light_gray_concrete");
        });
        String only = System.getenv("OA_TOUR");
        if (only.equals("fire") || LASER || only.equals("1")) {
            firePlan();
        }
        if (only.equals("cases") || only.equals("1")) {
            casesPlan();
        }
        if (only.equals("book") || only.equals("1")) {
            bookPlan();
        }
        if (only.equals("rounds")) {
            roundsPlan();
        }
        if (only.equals("newguns") || only.equals("asian")) {
            newGunsPlan();
        }
        if (only.equals("placed")) {
            placedPlan();
        }
        if (only.equals("melee")) {
            meleePlan();
        }
        if (only.equals("handling")) {
            handlingPlan();
        }
        if (only.equals("armor")) {
            armorPlan();
        }
        if (only.equals("carry")) {
            carryPlan();
        }
        if (only.equals("gear")) {
            gearPlan();
        }
        if (only.equals("final")) {
            gearPlan();
            then(5, () -> {
                Minecraft.getInstance().player.closeContainer();
                com.itmecasey.oa.OaConfig.lockInventory = () -> false;
            });
            unseenPlan();
            roundsPlan();
        }
        if (only.equals("retake")) {
            unseenPlan();
        }
        if (only.equals("theme")) {
            themePlan();
        }
        if (only.equals("clothes")) {
            clothesPlan();
        }
        if (only.equals("faction_clothes")) {
            factionClothesPlan();
        }
        if (only.equals("grenades")) {
            grenadesPlan();
        }
        if (only.equals("viewers")) {
            viewerPlan();
        }
        if (only.equals("bench") || only.equals("1")) {
            benchPlan();
        }
        if (!only.equals("1")) {
            finish();
            return;
        }
        List<ItemStack> all = new ArrayList<>();
        GunParts.builds().values().forEach(build -> all.add(GunItem.stack(build)));
        ModContent.items().values().stream().filter(item -> item != ModContent.BENCH.asItem()).forEach(item -> all.add(new ItemStack(item)));
        then(200, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
        for (int page = 0; page * 36 < all.size(); page++) {
            List<ItemStack> shown = all.subList(page * 36, Math.min(all.size(), page * 36 + 36));
            then(5, () -> onServer(player -> {
                player.getInventory().clearContent();
                for (int i = 0; i < shown.size(); i++) {
                    player.getInventory().setItem((i + 9) % 36, shown.get(i));
                }
            }));
            for (int s : new int[] {2, 3, 4, 5, 6, 8}) {
                then(5, () -> scale(s));
                shot(25, "slots_" + s + "_" + page);
            }
        }
        then(5, () -> {
            Minecraft.getInstance().setScreenAndShow(null);
            scale(4);
        });
        for (String name : names) {
            then(5, () -> hold(GunItem.stack(GunParts.builds().get(name))));
            shot(30, "first_" + name);
        }
        for (String name : new String[] {"iw4", "zk47", "m9c"}) {
            then(5, () -> {
                hold(GunItem.stack(GunParts.builds().get(name)));
                Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT);
                command("tp @s 0.5 " + g + " 0.5 -40 0");
            });
            shot(30, "third_" + name);
        }
        then(5, () -> {
            Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            hold(ItemStack.EMPTY);
            command("tp @s 0.5 " + g + " 0.5 0 5");
            String[] shown = {"iw4", "iw4_long", "zk47", "m9c"};
            for (int i = 0; i < shown.length; i++) {
                command("summon mannequin " + (3.1 - i * 1.7) + " " + g + " 4 {Rotation:[" + (i % 2 == 0 ? 60 : 110) + "f,0f],immovable:1b,equipment:{mainhand:"
                        + snbt(GunParts.builds().get(shown[i])) + "}}");
            }
        });
        shot(40, "hold");
        then(5, () -> {
            command("kill @e[type=mannequin]");
            hold(ItemStack.EMPTY);
            command("tp @s 0.5 " + g + " 0.5 0 0");
            for (int i = 0; i < names.size(); i++) {
                PartTree build = GunParts.builds().get(names.get(i));
                command("summon item_frame " + (-i + 3) + " " + (g + 1) + " 8 {Facing:2b,Invisible:0b,Item:" + snbt(build) + "}");
                command("summon item " + (-i * .9 + 3.2) + " " + g + " 4.5 {PickupDelay:32767,Age:-32768,Item:" + snbt(build) + "}");
            }
        });
        shot(60, "frames_ground");
        then(5, () -> {
            command("kill @e[type=item]");
            command("kill @e[type=item_frame]");
        });
        for (String name : names) {
            // big and turned a little, to look for gaps and flickering faces
            then(5, () -> {
                command("kill @e[type=item_display]");
                command("summon item_display 0.5 " + (g + 1.7) + " 3.4 {item_display:\"fixed\",item:" + snbt(GunParts.builds().get(name))
                        + ",transformation:{left_rotation:[0f,0.2f,0f,0.98f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[2.4f,2.4f,2.4f]},brightness:{sky:15,block:15}}");
            });
            shot(25, "close_" + name);
        }
        finish();
    }

    private static void finish() {
        then(10, () -> {
            System.out.println("OA-TOUR done");
            Minecraft.getInstance().stop();
        });
    }

    private static void use(boolean down) {
        Minecraft.getInstance().options.keyUse.setDown(down);
    }

    private static void attack(boolean down) {
        Minecraft.getInstance().options.keyAttack.setDown(down);
    }

    /** What a click of the attack button tells the hands. */
    private static void slash() {
        com.itmecasey.oa.client.MeleeHands.onAttack();
    }

    private static void act(InputPayload.Act act) {
        BarelyCorePayloads.sendToServer(new InputPayload(0, act.ordinal()));
    }

    /** Empty cases in the air and on the ground, from guns of every kind. */
    private static void casesPlan() {
        for (String gun : new String[] {"iw4", "g12", "ap30", "m9k", "iw10", "iw60", "r6"}) {
            then(5, () -> {
                hold(loaded(gun));
                onServer(player -> player.getInventory().setItem(9, new ItemStack(ModContent.items().get("round_357_fmj"), 20)));
                command("tp @s 0.5 " + g + " 0.5 0 12");
            });
            shot(gun.equals("iw4") ? 160 : 30, "cases_" + gun + "_hip");
            then(2, () -> attack(true));
            for (int i = 1; i <= 4; i++) {
                shot(gun.equals("g12") && i == 1 ? 6 : 2, "cases_" + gun + "_" + i);
            }
            then(20, () -> attack(false));
            if (gun.equals("r6")) {
                for (int i = 0; i < 5; i++) {
                    then(12, () -> attack(true));
                    then(2, () -> attack(false));
                }
                then(12, () -> act(InputPayload.Act.RELOAD));
                for (int i = 1; i <= 4; i++) {
                    shot(3, "cases_r6_open_" + i);
                }
            }
            then(20, () -> {
                System.out.println("OA-TOUR cases " + gun + ": " + Cases.count());
                command("tp @s 0.5 " + g + " 0.5 90 42");
            });
            shot(12, "cases_" + gun + "_ground");
            then(60, () -> { });
        }
    }

    private static ItemStack loaded(String build) {
        return GunItem.loaded(GunParts.builds().get(build));
    }

    private static void state(UnaryOperator<GunState> change) {
        onServer(player -> GunItem.setState(player.getMainHandItem(), change.apply(GunItem.state(player.getMainHandItem()))));
    }

    private static void shots(int g) {
        for (String gun : new String[] {"iw4", "iw4_irons", "iw4_long", "zk47", "zk47_modern", "m9c", "m9c_full"}) {
            if (!GunParts.builds().containsKey(gun)) {
                continue;
            }
            then(5, () -> {
                hold(loaded(gun));
                command("kill @e[type=slime]");
                command("tp @s 0.5 " + g + " 0.5 0 2");
            });
            shot(30, "fire_" + gun + "_hip");
            then(2, () -> use(true));
            shot(25, "fire_" + gun + "_aim");
            then(2, () -> attack(true));
            shot(3, "fire_" + gun + "_shot");
            then(8, () -> attack(false));
            shot(1, "fire_" + gun + "_kick");
            then(2, () -> use(false));
            then(12, () -> attack(true));
            shot(3, "fire_" + gun + "_flash");
            then(1, () -> attack(false));
            shot(1, "fire_" + gun + "_smoke_1");
            shot(3, "fire_" + gun + "_smoke_2");
            then(12, () -> act(InputPayload.Act.RELOAD));
        }
        then(5, () -> {
            hold(loaded("zk47"));
            onServer(player -> player.getInventory().setItem(9, Rounds.full("oa:zk47_magazine", "oa:round_762_fmj")));
        });
        then(25, () -> state(s -> s.withRounds(s.rounds().subList(0, 6))));
        then(5, () -> act(InputPayload.Act.RELOAD));
        for (int i = 1; i <= 6; i++) {
            shot(8, "fire_reload_" + i);
        }
        then(40, () -> state(s -> s.withJam(GunState.Jam.STOVEPIPE).withWear(.55F).withHeat(.9F, Minecraft.getInstance().level.getGameTime())));
        shot(5, "fire_jam");
        String scoped = GunParts.builds().containsKey("iw4_long") ? "iw4_long" : "iw4";
        then(5, () -> hold(loaded(scoped)));
        then(20, () -> use(true));
        shot(25, "fire_scope");
        then(2, () -> {
            for (int i = 0; i < 3; i++) {
                GunHands.onScroll(-1);
            }
        });
        shot(5, "fire_scope_low");
        then(2, () -> use(false));
        // a tracer, crossing the view
        then(5, () -> {
            command("kill @e[type=slime]");
            hold(ItemStack.EMPTY);
            onServer(player -> com.itmecasey.oa.fire.Bullets.fire((net.minecraft.server.level.ServerLevel) player.level(), player, "", com.itmecasey.oa.gun.Round.of("oa:round_556_tracer"),
                    new net.minecraft.world.phys.Vec3(-9, g + 2, 9), new net.minecraft.world.phys.Vec3(4, 0, 0)));
        });
        for (int i = 0; i < 3; i++) {
            shot(1, "fire_tracer_side_" + i);
        }
        // what a bullet does to stone, dirt and planks
        then(5, () -> {
            command("tp @s 0.5 " + g + " 0.5 0 0");
            command("fill -1 " + g + " 4 -1 " + (g + 2) + " 4 minecraft:stone");
            command("fill 0 " + g + " 4 0 " + (g + 2) + " 4 minecraft:dirt");
            command("fill 1 " + g + " 4 1 " + (g + 2) + " 4 minecraft:oak_planks");
        });
        then(20, () -> onServer(player -> {
            for (int x = -1; x <= 1; x++) {
                com.itmecasey.oa.fire.Bullets.fire((net.minecraft.server.level.ServerLevel) player.level(), player, "", com.itmecasey.oa.gun.Round.of("oa:round_556_fmj"),
                        new net.minecraft.world.phys.Vec3(x + .5, g + 1.6, 1.5), new net.minecraft.world.phys.Vec3(0, 0, 4));
            }
        }));
        for (int i = 0; i < 4; i++) {
            shot(2, "fire_impact_" + i);
        }
        then(1, () -> command("fill -1 " + g + " 4 1 " + (g + 2) + " 4 minecraft:air"));
        then(5, () -> {
            ItemStack gun = loaded("zk47");
            hold(gun);
            state(s -> s.withRounds(java.util.Collections.nCopies(30, "oa:round_556_tracer")).withChamber("oa:round_556_tracer"));
            Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_BACK);
        });
        then(20, () -> attack(true));
        for (int i = 0; i < 4; i++) {
            shot(2, "fire_tracer_" + i);
        }
        then(1, () -> onServer(player -> System.out.println("OA-TOUR tracer " + GunItem.state(player.getMainHandItem()) + " " + com.itmecasey.oa.fire.Shooters.doing(player))));
        then(5, () -> attack(false));
    }

    /** Looks from here instead of from the player. */
    private static void camera(double x, double y, double z, float turn) {
        Minecraft minecraft = Minecraft.getInstance();
        var stand = new net.minecraft.world.entity.decoration.ArmorStand(minecraft.level, x, y, z);
        stand.setInvisible(true);
        stand.snapTo(x, y - 1.4, z, turn, 0);
        stand.yHeadRot = stand.yHeadRotO = stand.yBodyRot = stand.yBodyRotO = turn;
        minecraft.setCameraEntity(stand);
        minecraft.options.setCameraType(CameraType.THIRD_PERSON_BACK);
    }

    private static void cameraOff() {
        Minecraft minecraft = Minecraft.getInstance();
        minecraft.setCameraEntity(minecraft.player);
        minecraft.options.setCameraType(CameraType.FIRST_PERSON);
    }

    /** A laser of these colors on the left, right, bottom and top of one gun. */
    private static PartTree lasers(String... colors) {
        PartTree gun = GunBuild.unmount(GunParts.builds().get("iw4_long"), List.of("upper", "handguard", "bottom@3")).gun();
        String[] at = {"left@3", "right@3", "bottom@3", "top@3"};
        for (int i = 0; i < colors.length; i++) {
            gun = GunBuild.mount(gun, List.of("upper", "handguard", at[i]), "oa:" + colors[i]).gun();
        }
        return gun;
    }

    /** The same gun with a laser where it had a light. */
    private static PartTree swapped(PartTree tree) {
        java.util.Map<String, PartTree> parts = new java.util.HashMap<>();
        tree.parts().forEach((socket, child) -> parts.put(socket, child.part().endsWith("_light") ? new PartTree("oa:laser_blue") : swapped(child)));
        return new PartTree(tree.part(), parts);
    }

    /** Every gun held, aimed, fired and reloaded, and the scope, laser, lamp and warnings. */
    private static void firePlan() {
        then(100, () -> {
            scale(3);
            command("difficulty easy");
            command("fill -12 " + (g - 1) + " -4 12 " + (g - 1) + " 60 minecraft:grass_block");
            command("fill -12 " + g + " 9 12 " + (g + 9) + " 9 minecraft:air");
            command("fill -8 " + g + " 40 8 " + (g + 5) + " 40 minecraft:spruce_planks");
            command("fill 3 " + g + " 9 4 " + g + " 9 minecraft:hay_block");
            command("fill -4 " + g + " 14 -3 " + (g + 1) + " 14 minecraft:hay_block");
            for (int[] at : new int[][] {{0, 12}, {2, 20}, {-2, 30}, {0, 38}}) {
                command("summon husk " + (at[0] + .5) + " " + g + " " + (at[1] + .5) + " {NoAI:1b,Rotation:[180f,0f],PersistenceRequired:1b,Health:20f}");
            }
        });
        if (!LASER) {
            shots(g);
        }
        then(5, () -> {
            Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            command("time set midnight");
            command("tp @s 0.5 " + g + " 24 0 8");
            hold(loaded("iw4"));
        });
        then(20, () -> act(InputPayload.Act.LAMP));
        shot(30, "fire_laser");
        then(2, () -> use(true));
        shot(25, "fire_laser_aim");
        then(2, () -> {
            use(false);
            command("tp @s 0.5 " + g + " 34 0 5");
        });
        shot(20, "fire_laser_wall");
        then(2, () -> command("tp @s 0.5 " + g + " 24 0 8"));
        // from the side: a camera that looks along the beam makes it seem bent
        then(2, () -> {
            command("time set noon");
            command("tp @s 0.5 " + g + " 24 0 0");
        });
        then(15, () -> camera(1.5, g + 1.4, 25.2, -90));
        shot(15, "fire_laser_side");
        then(2, () -> command("tp @s 0.5 " + g + " 24 0 25"));
        shot(15, "fire_laser_side_down");
        then(2, () -> command("tp @s 0.5 " + g + " 24 0 -25"));
        shot(15, "fire_laser_side_up");
        then(2, () -> {
            command("tp @s 0.5 " + g + " 24 0 0");
            Minecraft.getInstance().options.keyShift.setDown(true);
        });
        shot(15, "fire_laser_side_crouch");
        then(2, () -> {
            Minecraft.getInstance().options.keyShift.setDown(false);
            Minecraft.getInstance().setCameraEntity(Minecraft.getInstance().player);
            Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            command("time set midnight");
        });
        shot(15, "fire_laser_third");
        // every color at once, then the other guns and mounts
        then(2, () -> {
            command("time set noon");
            command("tp @s 0.5 " + g + " 24 0 0");
            hold(GunItem.loaded(lasers("laser", "laser_green", "laser_blue", "laser_yellow")));
        });
        then(20, () -> act(InputPayload.Act.LAMP));
        shot(30, "fire_lasers_third");
        then(2, () -> {
            Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            command("time set midnight");
            command("tp @s 0.5 " + g + " 30 0 2");
        });
        shot(20, "fire_lasers");
        then(2, () -> hold(GunItem.loaded(lasers("laser_purple", "laser_cyan"))));
        then(20, () -> act(InputPayload.Act.LAMP));
        shot(20, "fire_lasers_more");
        then(2, () -> camera(1.5, g + 1.4, 31.2, -90));
        shot(15, "fire_lasers_more_side");
        then(2, () -> {
            hold(GunItem.loaded(lasers("laser", "laser_green", "laser_blue", "laser_yellow")));
        });
        then(20, () -> act(InputPayload.Act.LAMP));
        shot(20, "fire_lasers_side");
        then(2, Tour::cameraOff);
        for (String gun : new String[] {"iw4_rails", "zk47_modern"}) {
            then(2, () -> {
                command("time set noon");
                command("tp @s 0.5 " + g + " 24 0 0");
                hold(GunItem.loaded(swapped(GunParts.builds().get(gun))));
                Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            });
            then(20, () -> act(InputPayload.Act.LAMP));
            shot(20, "fire_lasers_" + gun);
            then(2, () -> camera(1.5, g + 1.4, 25.2, -90));
            shot(15, "fire_lasers_" + gun + "_side");
            then(2, Tour::cameraOff);
        }
        // the holder is out of the picture, the beam is in it
        then(2, () -> {
            hold(loaded("iw4"));
            camera(1, g + 1.4, 36, -90);
        });
        then(20, () -> act(InputPayload.Act.LAMP));
        shot(20, "fire_lasers_away");
        then(2, Tour::cameraOff);
        // up against a wall, and behind a pane
        for (String block : new String[] {"stone", "glass"}) {
            then(2, () -> {
                command("fill -2 " + g + " 25 3 " + (g + 3) + " 25 minecraft:" + block);
                command("tp @s 0.5 " + g + " 24.2 0 0");
            });
            shot(20, "fire_lasers_close_" + block);
        }
        then(2, () -> {
            command("fill -2 " + g + " 25 3 " + (g + 3) + " 25 minecraft:air");
            command("tp @s 0.5 " + g + " 24 0 0");
            hold(GunItem.loaded(lasers("laser", "laser_green", "laser_blue")));
        });
        then(20, () -> act(InputPayload.Act.LAMP));
        then(2, () -> use(true));
        shot(25, "fire_lasers_scope");
        // a lit gun in the other hand stays where it is
        then(2, () -> onServer(player -> {
            ItemStack other = GunItem.loaded(lasers("laser_purple"));
            GunItem.setState(other, GunItem.state(other).withLamp(true));
            player.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, other);
        }));
        shot(25, "fire_lasers_scope_both");
        then(2, () -> use(false));
        shot(25, "fire_lasers_both");
        if (LASER) {
            return;
        }
        then(5, () -> {
            Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            hold(loaded(GunParts.builds().containsKey("m9c_full") ? "m9c_full" : "m9c"));
        });
        then(20, () -> act(InputPayload.Act.LAMP));
        shot(30, "fire_lamp");
        then(5, () -> {
            command("time set noon");
            command("kill @e[type=husk]");
            command("kill @e[type=item]");
            onServer(player -> {
                player.getInventory().clearContent();
                ItemStack mixed = new ItemStack(ModContent.items().get("iw4_magazine"));
                Rounds.set(mixed, java.util.stream.Stream.concat(java.util.Collections.nCopies(5, "oa:round_556_tracer").stream(), java.util.Collections.nCopies(18, "oa:round_556_fmj").stream()).toList());
                player.getInventory().setItem(9, mixed);
                player.getInventory().setItem(10, loaded("iw4"));
                player.getInventory().setItem(11, new ItemStack(ModContent.items().get("round_556_ap"), 64));
                player.getInventory().setItem(12, Rounds.full("oa:m9c_magazine", "oa:round_9_jhp"));
            });
        });
        then(10, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
        for (int i = 0; i < 3; i++) {
            int slot = i;
            then(5, () -> {
                InventoryScreen open = (InventoryScreen) Minecraft.getInstance().gui.screen();
                hover((open.width - 176) / 2 + 16 + slot * 18, (open.height - 166) / 2 + 92);
            });
            shot(10, "fire_tooltip_" + i);
        }
        then(5, () -> Minecraft.getInstance().setScreenAndShow(null));
        // the bench: the craft tab, and a worn gun with a kit
        BlockPos pos = new BlockPos(1, g, 5);
        then(5, () -> onServer(player -> {
            var state = ModContent.BENCH.defaultBlockState();
            player.level().setBlockAndUpdate(pos, state);
            ModContent.BENCH.setPlacedBy(player.level(), pos, state, player, ItemStack.EMPTY);
            GunsmithWorkbenchBlockEntity bench = (GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos);
            ItemStack worn = loaded("zk47");
            GunItem.setState(worn, GunItem.state(worn).withWear(.4F));
            bench.container().setItem(0, worn);
            player.getInventory().clearContent();
            player.getInventory().setItem(9, new ItemStack(ModContent.items().get("cleaning_kit"), 3));
            player.getInventory().setItem(10, new ItemStack(net.minecraft.world.item.Items.COPPER_INGOT, 12));
            player.getInventory().setItem(11, new ItemStack(net.minecraft.world.item.Items.GUNPOWDER, 9));
            player.getInventory().setItem(12, new ItemStack(net.minecraft.world.item.Items.IRON_INGOT, 5));
            player.teleportTo(1, g, 3);
            GunsmithMenu.openBench(player, bench);
        }));
        then(20, () -> hover(screen().panelLeft() + 240, screen().panelTop() + 174));
        shot(10, "craft_clean");
        then(5, () -> screen().craft(ModContent.id("gunsmithing/round_556_ap")));
        then(5, () -> hover(0, 0));
        shot(10, "craft_tab");
        then(5, () -> screen().craft(ModContent.id("gunsmithing/holo_sight")));
        shot(10, "craft_sight");
        then(5, () -> {
            Minecraft.getInstance().player.closeContainer();
            command("setblock 1 " + g + " 5 minecraft:air");
            command("kill @e[type=item]");
            command("difficulty peaceful");
        });
    }

    /** Grenades in slots, in the hand with the pin in and out, in the air, and what each does. */
    /** Somebody in armor in front of the player, turned by {@code turn} from facing them. */
    private static void model(double x, double z, float turn, boolean crouch, ItemStack hand, ItemStack... armor) {
        onServer(player -> {
            var body = net.minecraft.world.entity.EntityTypes.MANNEQUIN.create(player.level(), net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            body.snapTo(x, g, z, 180 + turn, 0);
            body.setYBodyRot(180 + turn);
            body.setYHeadRot(180 + turn);
            body.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, hand);
            for (ItemStack piece : armor) {
                body.setItemSlot(piece.get(net.minecraft.core.component.DataComponents.EQUIPPABLE).slot(), piece);
            }
            if (crouch) {
                body.setPose(net.minecraft.world.entity.Pose.CROUCHING);
            }
            player.level().addFreshEntity(body);
        });
    }

    private static ItemStack wearing(String name) {
        return ArmorItem.stack(GunParts.armor().get(name));
    }

    private static void armorPlan() {
        List<ItemStack> all = new ArrayList<>();
        GunParts.armor().values().forEach(build -> all.add(ArmorItem.stack(build)));
        ModContent.items().values().stream().filter(ArmorItem.class::isInstance).filter(item -> GunParts.known(Rounds.id(new ItemStack(item))).worn() == null).forEach(item -> all.add(new ItemStack(item)));
        all.add(new ItemStack(ModContent.items().get("armor_repair_kit")));
        String[] full = {"ballistic_helmet_visor", "assault_vest", "combat_trousers_guards", "combat_boots"};
        then(200, () -> onServer(player -> {
            player.getInventory().clearContent();
            for (int i = 0; i < Math.min(all.size(), 36); i++) {
                player.getInventory().setItem((9 + i) % 36, all.get(i));
            }
            dress(player, full);
        }));
        then(10, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
        for (int s : new int[] {4, 8}) {
            then(5, () -> scale(s));
            shot(25, "armor_slots_" + s);
        }
        then(1, () -> {
            InventoryScreen open = (InventoryScreen) Minecraft.getInstance().gui.screen();
            hover((open.width - 176) / 2 + 16 + 18 * 3, (open.height - 166) / 2 + 92);
        });
        shot(10, "armor_tip");
        then(5, () -> {
            Minecraft.getInstance().setScreenAndShow(null);
            scale(4);
            onServer(player -> {
                Pouches.Pouch first = Pouches.all(player).getFirst();
                Pouches.set(player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST), first, 0, Rounds.full("oa:iw4_magazine", "oa:round_556_ap"));
                GearMenu.open(player);
            });
        });
        shot(30, "armor_gear");
        then(1, () -> scale(8));
        shot(15, "armor_gear_8");
        then(5, () -> {
            Minecraft.getInstance().player.closeContainer();
            scale(4);
            onServer(player -> player.getInventory().clearContent());
            ItemStack rifle = GunItem.stack(GunParts.builds().get("iw4"));
            String[][] sets = {{"ballistic_helmet", "soft_vest", "combat_trousers", "combat_boots"}, {"bump_helmet_night", "plate_carrier_loaded", "combat_trousers", "combat_boots"}, full,
                    {"heavy_helmet_shield", "assault_vest", "combat_trousers_guards", "combat_boots"}};
            for (int i = 0; i < sets.length; i++) {
                for (int back = 0; back < 2; back++) {
                    model(4 - i * 1.4 - back * 6.5, 3.6, 25 + back * 150, false, back == 0 && i % 2 == 1 ? rifle : ItemStack.EMPTY, java.util.Arrays.stream(sets[i]).map(Tour::wearing).toArray(ItemStack[]::new));
                }
            }
            ItemStack down = wearing("bump_helmet_night");
            down.set(ModContent.GOGGLES, true);
            model(-10, 3.6, 25, false, ItemStack.EMPTY, down, wearing("soft_vest"));
            model(-11.2, 3.6, 90, false, ItemStack.EMPTY, down, wearing("soft_vest"));
            model(-12.5, 3.6, 40, true, rifle, wearing(full[0]), wearing(full[1]), wearing(full[2]), wearing(full[3]));
        });
        String[][] looks = {{"sets", "1.9", "-0.2"}, {"sets_back", "-4.6", "-0.2"}, {"set_1", "3.3", "1.5"}, {"set_2", "0.5", "1.5"}, {"goggles", "-11.2", "1.2"}};
        for (String[] look : looks) {
            then(15, () -> command("tp @s " + look[1] + " " + (g - .2) + " " + look[2] + " 0 3"));
            shot(20, "armor_" + look[0]);
        }
        // walking, so that the legs swing
        then(5, () -> {
            command("tp @s 0.5 " + g + " -6 180 0");
            onServer(player -> {
                dress(player, full);
                player.getInventory().setItem(player.getInventory().getSelectedSlot(), GunItem.stack(GunParts.builds().get("iw4")));
            });
            Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT);
        });
        shot(20, "armor_player");
        then(1, () -> Minecraft.getInstance().options.keyUp.setDown(true));
        for (int i = 0; i < 3; i++) {
            shot(7, "armor_walk_" + i);
        }
        then(1, () -> Minecraft.getInstance().options.keyUp.setDown(false));
        then(5, () -> {
            Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            command("time set midnight");
            command("tp @s 0.5 " + g + " -2 0 5");
        });
        shot(40, "armor_night_before");
        then(1, () -> BarelyCorePayloads.sendToServer(new GearPayload(GearPayload.HEADLAMP)));
        shot(30, "armor_night_lamp");
        then(1, () -> {
            BarelyCorePayloads.sendToServer(new GearPayload(GearPayload.HEADLAMP));
            BarelyCorePayloads.sendToServer(new GearPayload(GearPayload.GOGGLES));
        });
        shot(30, "armor_night_goggles");
        BlockPos pos = new BlockPos(20, g, 5);
        then(5, () -> {
            command("time set noon");
            onServer(player -> {
                player.getInventory().clearContent();
                for (int x = 0; x < 4; x += 3) {
                    var state = ModContent.BENCH.defaultBlockState();
                    player.level().setBlockAndUpdate(pos.east(x), state);
                    ModContent.BENCH.setPlacedBy(player.level(), pos.east(x), state, player, ItemStack.EMPTY);
                    ((GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos.east(x))).container().setItem(0, wearing(x == 0 ? "assault_vest" : "ballistic_helmet_visor"));
                }
                String[] parts = {"plate_steel", "plate_poly", "neck_guard", "magazine_pouch", "grenade_pouch", "armor_repair_kit"};
                for (int i = 0; i < parts.length; i++) {
                    player.getInventory().setItem(i, new ItemStack(ModContent.items().get(parts[i])));
                }
                player.getInventory().setSelectedSlot(8);
            });
            command("tp @s 21.5 " + (g + 1) + " 2.6 0 38");
        });
        shot(40, "armor_bench");
        for (int x = 0; x < 4; x += 3) {
            int at = x;
            then(5, () -> onServer(player -> GunsmithMenu.openBench(player, (GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos.east(at)))));
            shot(30, "armor_bench_screen_" + at);
        }
    }

    private static ItemStack cloth(String name, String pattern) {
        ItemStack stack = GunParts.armor().containsKey(name) ? wearing(name) : new ItemStack(ModContent.items().get(name));
        if (!pattern.isEmpty()) {
            stack.set(ModContent.PATTERN, pattern);
        }
        return stack;
    }

    /** Puts on armor and clothing in one pattern, "" for its own colors. */
    private static void outfit(net.minecraft.world.entity.LivingEntity body, String pattern, String... names) {
        for (String name : names) {
            ItemStack stack = cloth(name, pattern);
            int slot = ClothingItem.slot(stack);
            if (stack.getItem() instanceof CarryItem) {
                Carry.set(body, CarryItem.place(stack), stack);
            } else if (slot < 0) {
                body.setItemSlot(stack.get(net.minecraft.core.component.DataComponents.EQUIPPABLE).slot(), stack);
            } else {
                Wardrobe.set(body, slot, stack);
            }
        }
    }

    private static void dressed(double x, double z, float turn, boolean slim, String pattern, String... names) {
        onServer(player -> {
            var body = net.minecraft.world.entity.EntityTypes.MANNEQUIN.create(player.level(), net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            body.snapTo(x, g, z, 180 + turn, 0);
            body.setYBodyRot(180 + turn);
            body.setYHeadRot(180 + turn);
            outfit(body, pattern, names);
            if (slim) {
                body.addTag("slim");
            }
            player.level().addFreshEntity(body);
        });
        if (slim) {
            command("execute as @e[tag=slim] run data merge entity @s {profile:{model:\"slim\"}}");
        }
    }

    private static void carryPlan() {
        List<String> all = new ArrayList<>(ModContent.items().entrySet().stream().filter(e -> e.getValue() instanceof CarryItem).map(java.util.Map.Entry::getKey).toList());
        all.addAll(List.of("patrol_armored_rig", "breacher_armored_rig"));
        List<String> patterns = new ArrayList<>(com.itmecasey.oa.gun.Patterns.NAMES);
        then(200, () -> onServer(player -> {
            player.getInventory().clearContent();
            for (int i = 0; i < 36; i++) {
                player.getInventory().setItem((9 + i) % 36, cloth(all.get(i % all.size()), i < all.size() ? "" : patterns.get(i % patterns.size())));
            }
        }));
        then(10, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
        for (int s : new int[] {4, 8}) {
            then(5, () -> scale(s));
            shot(25, "carry_slots_" + s);
        }
        then(5, () -> {
            Minecraft.getInstance().setScreenAndShow(null);
            scale(4);
            onServer(GearMenu::open);
        });
        shot(30, "carry_gear_empty");
        then(5, () -> onServer(player -> {
            outfit(player, "", "field_cap", "combat_shirt", "combat_trousers", "combat_boots", "assault_rig", "assault_pack", "secure_container");
            player.getInventory().clearContent();
            player.getInventory().setItem(9, loaded("zk47"));
            player.getInventory().setItem(10, loaded("m9c"));
            for (ItemStack stack : List.of(com.itmecasey.oa.item.Rounds.full("oa:iw4_magazine", "oa:round_556_fmj"), com.itmecasey.oa.item.Rounds.full("oa:iw4_magazine", "oa:round_556_ap"), cloth("grenade_frag", ""), cloth("grenade_smoke_white", ""),
                    new ItemStack(net.minecraft.world.item.Items.BREAD, 12), cloth("box_556_fmj", ""), new ItemStack(net.minecraft.world.item.Items.DIAMOND, 5), cloth("night_vision", ""), new ItemStack(net.minecraft.world.item.Items.GOLDEN_APPLE, 3))) {
                player.getInventory().add(stack);
            }
            for (int i = 0; i < 9; i++) {
                int at = i;
                var from = player.containerMenu.slots.stream().filter(s -> s.container == player.getInventory() && s.getContainerSlot() == at).findFirst().orElseThrow();
                player.containerMenu.quickMoveStack(player, from.index);
            }
            for (int i = 0; i < 2; i++) {
                player.getInventory().setItem(i, player.getInventory().getItem(9 + i));
                player.getInventory().setItem(9 + i, ItemStack.EMPTY);
            }
        }));
        shot(30, "carry_gear_rig");
        then(5, () -> onServer(player -> player.setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, wearing("breacher_armored_rig"))));
        shot(30, "carry_gear_armored");
        then(5, () -> scale(2));
        shot(20, "carry_gear_small");
        then(5, () -> {
            scale(4);
            onServer(player -> {
                player.getInventory().setItem(12, new ItemStack(net.minecraft.world.item.Items.STONE, 20));
                com.itmecasey.oa.OaConfig.lockInventory = () -> true;
            });
        });
        shot(20, "carry_gear_left");
        then(5, () -> {
            onServer(player -> player.getInventory().setItem(12, ItemStack.EMPTY));
        });
        shot(20, "carry_gear_locked");
        then(5, () -> Minecraft.getInstance().player.closeContainer());
        // the inventory key, as the game handles it
        then(10, () -> Minecraft.getInstance().gui.setScreen(new InventoryScreen(Minecraft.getInstance().player)));
        then(20, () -> gearOpen(null));
        then(5, () -> Minecraft.getInstance().player.closeContainer());
        // the way a body opens in Operator's Theater
        then(5, () -> onServer(player -> {
            net.minecraft.world.SimpleContainer box = new net.minecraft.world.SimpleContainer(54);
            List<String> loot = List.of("iw4_magazine", "box_556_ap", "grenade_frag", "holo_sight", "plate_steel", "field_cap", "scope", "assault_rig", "night_vision", "suppressor");
            for (int i = 0; i < 54; i += 3) {
                box.setItem(i, cloth(loot.get(i / 3 % loot.size()), ""));
            }
            player.openMenu(new net.minecraft.world.SimpleMenuProvider((id, inventory, who) -> net.minecraft.world.inventory.ChestMenu.sixRows(id, inventory, box), net.minecraft.network.chat.Component.literal("Viktor")));
        }));
        then(20, () -> gearOpen("Viktor"));
        shot(10, "carry_gear_chest");
        then(5, () -> onServer(player -> {
            net.minecraft.world.SimpleContainer box = new net.minecraft.world.SimpleContainer(9);
            box.setItem(0, cloth("round_556_fmj", ""));
            box.setItem(1, cloth("knife_combat", ""));
            GearMenu.open(player, net.minecraft.network.chat.Component.literal("Toolbox"), new net.minecraft.world.inventory.ChestMenu(net.minecraft.world.inventory.MenuType.GENERIC_9x1, 1, player.getInventory(), box, 1), () -> 2, () -> 5, () -> 60);
        }));
        then(20, () -> gearOpen("Toolbox"));
        shot(10, "carry_gear_search");
        then(5, () -> Minecraft.getInstance().gui.screen().children().stream().filter(com.itmecasey.barelycore.api.client.widget.PopupWindow.class::isInstance)
                .forEach(w -> ((com.itmecasey.barelycore.api.client.widget.PopupWindow) w).open()));
        shot(20, "carry_gear_stats");
        then(5, () -> Minecraft.getInstance().player.closeContainer());
        // more than fits, turned down with the wheel
        then(5, () -> onServer(player -> {
            net.minecraft.world.SimpleContainer box = new net.minecraft.world.SimpleContainer(216);
            for (int i = 0; i < 216; i++) {
                box.setItem(i, new ItemStack(net.minecraft.world.item.Items.ARROW, i % 64 + 1));
            }
            GearMenu.open(player, net.minecraft.network.chat.Component.literal("Storage"), new net.minecraft.world.inventory.AbstractContainerMenu(null, 1) {
                {
                    for (int i = 0; i < 216; i++) {
                        addSlot(new net.minecraft.world.inventory.Slot(box, i, 0, 0));
                    }
                }

                @Override
                public ItemStack quickMoveStack(net.minecraft.world.entity.player.Player who, int index) {
                    return ItemStack.EMPTY;
                }

                @Override
                public boolean stillValid(net.minecraft.world.entity.player.Player who) {
                    return true;
                }
            });
        }));
        then(20, () -> gearOpen("Storage"));
        shot(10, "carry_gear_large");
        then(5, () -> {
            var screen = Minecraft.getInstance().gui.screen();
            screen.mouseScrolled((screen.width - 464) / 2 + GearMenu.INVENTORY_X + 20, 100, 0, -50);
        });
        then(20, () -> {
            var menu = (GearMenu) Minecraft.getInstance().player.containerMenu;
            if (menu.row() != 17) {
                throw new IllegalStateException("scrolled to row " + menu.row());
            }
            System.out.println("OA-TOUR gear scrolled to row " + menu.row());
        });
        shot(5, "carry_gear_scrolled");
        then(5, () -> Minecraft.getInstance().player.closeContainer());
        String[] base = {"combat_shirt", "combat_trousers", "combat_boots"};
        then(5, () -> {
            Minecraft.getInstance().setScreenAndShow(null);
            com.itmecasey.oa.OaConfig.lockInventory = () -> false;
            String[][] sets = {{"light_rig", "sling_bag"}, {"assault_rig", "assault_pack"}, {"shell_rig", "day_pack"}, {"plate_carrier", "assault_rig", "field_rucksack"}, {"soft_vest", "shell_rig", "sling_bag"},
                    {"patrol_armored_rig", "assault_pack"}, {"breacher_armored_rig", "field_rucksack"}, {"field_jacket", "light_rig"}, {"day_pack"}, {"plate_carrier", "light_rig"}};
            for (int i = 0; i < sets.length; i++) {
                String[] set = java.util.stream.Stream.concat(java.util.Arrays.stream(base), java.util.Arrays.stream(sets[i])).toArray(String[]::new);
                for (int side = 0; side < 3; side++) {
                    dressed(4 - i * 1.7 - side * 19, 3.6, new float[] {25, 155, 90}[side], i % 3 == 0, "", set);
                }
            }
            for (int i = 0; i < patterns.size(); i++) {
                dressed(-54 - i * 1.7, 3.6, i % 2 == 0 ? 25 : 155, false, patterns.get(i), "combat_shirt", "combat_trousers", "combat_boots", i % 3 == 0 ? "assault_rig" : "breacher_armored_rig", i % 3 == 0 ? "assault_pack" : i % 3 == 1 ? "field_rucksack" : "day_pack");
            }
        });
        for (int side = 0; side < 3; side++) {
            for (int part = 0; part < 3; part++) {
                double x = 2.3 - part * 5.4 - side * 19;
                then(15, () -> command("tp @s " + x + " " + (g - .2) + " 0.2 0 3"));
                shot(20, "carry_" + new String[] {"front", "back", "side"}[side] + "_" + part);
            }
        }
        for (int part = 0; part < 2; part++) {
            double x = -57 - part * 8;
            then(15, () -> command("tp @s " + x + " " + (g - .2) + " -1 0 3"));
            shot(20, "carry_patterns_" + part);
        }
        BlockPos pos = new BlockPos(20, g, 5);
        then(5, () -> {
            onServer(player -> {
                var state = ModContent.BENCH.defaultBlockState();
                player.level().setBlockAndUpdate(pos, state);
                ModContent.BENCH.setPlacedBy(player.level(), pos, state, player, ItemStack.EMPTY);
                ((GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos)).container().setItem(0, cloth("assault_pack", "woodland")); player.getInventory().setItem(player.getInventory().getSelectedSlot(), cloth("day_pack", ""));
            });
            command("tp @s 20.5 " + (g + 1) + " 2.2 0 38");
        });
        shot(40, "carry_bench");
        then(5, () -> onServer(player -> GunsmithMenu.openBench(player, (GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos))));
        shot(30, "carry_bench_screen");
    }

    /** The gear screen has to be open, beside a container with this name or alone. */
    private static void gearOpen(String key) {
        if (!(Minecraft.getInstance().player.containerMenu instanceof GearMenu menu) || !(Minecraft.getInstance().gui.screen() instanceof com.itmecasey.oa.client.GearScreen)) {
            throw new IllegalStateException("the gear screen did not open, but " + Minecraft.getInstance().gui.screen());
        }
        String name = menu.name() == null ? null : menu.name().getString();
        if (!java.util.Objects.equals(name, key)) {
            throw new IllegalStateException("beside the gear is " + name);
        }
        System.out.println("OA-TOUR gear beside " + name);
    }

    /** A click inside the gear screen, given to the screen itself. */
    private static void gearCorner(int x, int y) {
        var screen = (com.itmecasey.oa.client.GearScreen) Minecraft.getInstance().gui.screen();
        var event = new net.minecraft.client.input.MouseButtonEvent(screen.panelLeft() + x, screen.panelTop() + y, new net.minecraft.client.input.MouseButtonInfo(com.mojang.blaze3d.platform.InputConstants.MOUSE_BUTTON_LEFT, 0));
        screen.mouseClicked(event, false);
        screen.mouseReleased(event);
    }

    private static void gearTaken(String item) {
        ItemStack carried = Minecraft.getInstance().player.containerMenu.getCarried();
        String now = carried.isEmpty() ? "" : com.itmecasey.oa.item.Rounds.id(carried);
        System.out.println("OA-TOUR carried " + now);
        if (!now.equals(item.isEmpty() ? "" : "oa:" + item)) {
            throw new IllegalStateException("a click on a large place gave " + now + " and not " + item);
        }
    }

    private static String left() {
        return "left " + GunItem.state(Minecraft.getInstance().player.getMainHandItem()).rounds().size();
    }

    /** What was never seen in a client: burst fire, a magnifier flipped, a bipod at rest and a mob shooting. */
    private static void unseenPlan() {
        if (!"retake".equals(System.getenv("OA_TOUR"))) {
        then(40, () -> {
            hold(loaded("m9k"));
            command("fill -12 " + g + " 9 12 " + (g + 9) + " 9 minecraft:air");
            command("fill -8 " + g + " 24 8 " + (g + 5) + " 24 minecraft:spruce_planks");
            command("tp @s 0.5 " + g + " 0.5 0 2");
        });
        // one short press in each fire mode: the burst takes three rounds
        for (int mode = 0; mode < 3; mode++) {
            int number = mode;
            then(20, () -> System.out.println("OA-TOUR mode " + number + " before " + left()));
            then(2, () -> attack(true));
            shot(2, "unseen_fire_" + mode);
            then(1, () -> attack(false));
            then(20, () -> System.out.println("OA-TOUR mode " + number + " after " + left()));
            then(2, () -> act(InputPayload.Act.MODE));
        }
        }
        PartTree iw4 = GunParts.builds().get("iw4");
        then(100, () -> {
            java.util.Map<String, PartTree> upper = new java.util.HashMap<>(iw4.parts().get("upper").parts());
            upper.keySet().removeIf(mount -> mount.startsWith("top") || mount.equals("handle"));
            upper.put("top@4", new PartTree("oa:holo_sight", java.util.Map.of()));
            upper.put("top@6", new PartTree("oa:magnifier", java.util.Map.of()));
            java.util.Map<String, PartTree> parts = new java.util.HashMap<>(iw4.parts());
            parts.put("upper", new PartTree(iw4.parts().get("upper").part(), upper));
            hold(GunItem.loaded(new PartTree(iw4.part(), parts)));
        });
        then(20, () -> use(true));
        shot(30, "unseen_magnifier_in");
        then(2, () -> com.itmecasey.oa.client.GunHands.onScroll(-1));
        shot(20, "unseen_magnifier_aside");
        then(2, () -> com.itmecasey.oa.client.GunHands.onScroll(1));
        shot(20, "unseen_magnifier_back");
        then(2, () -> use(false));
        if (!"retake".equals(System.getenv("OA_TOUR"))) {
        then(10, () -> {
            hold(loaded("iw4_marksman"));
            command("fill 0 " + g + " 2 0 " + g + " 2 minecraft:stone");
            command("tp @s 0.5 " + g + " 1.3 0 0");
            Minecraft.getInstance().options.keyShift.setDown(true);
        });
        then(30, () -> onServer(player -> System.out.println("OA-TOUR bipod rested " + com.itmecasey.oa.fire.Shooters.rested(player))));
        shot(5, "unseen_bipod_first");
        then(2, () -> Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT));
        shot(20, "unseen_bipod_third");
        then(2, () -> {
            Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            Minecraft.getInstance().options.keyShift.setDown(false);
            command("fill 0 " + g + " 2 0 " + g + " 2 minecraft:air");
        });
        }
        then(10, () -> {
            hold(ItemStack.EMPTY);
            command("tp @s 6.5 " + g + " 6.5 90 5");
            command("difficulty easy");
            command("summon zombie 1.5 " + g + " 6.5 {NoAI:1b,PersistenceRequired:1b,Rotation:[-90f,0f],equipment:{mainhand:" + snbt(iw4) + "}}");
        });
        then(20, () -> onServer(player -> player.level().getEntitiesOfClass(net.minecraft.world.entity.monster.zombie.Zombie.class, player.getBoundingBox().inflate(12))
                .forEach(zombie -> GunItem.setState(zombie.getMainHandItem(), GunItem.state(loaded("iw4"))))));
        for (int i = 0; i < 30; i++) {
            then(1, () -> onServer(player -> player.level().getEntitiesOfClass(net.minecraft.world.entity.monster.zombie.Zombie.class, player.getBoundingBox().inflate(12))
                    .forEach(zombie -> com.itmecasey.oa.fire.MobGuns.pull(zombie, new net.minecraft.world.phys.Vec3(9, g + 1.5, 3), true))));
            if (i % 5 == 2) {
                shot(0, "unseen_mob_" + i / 5);
            }
        }
        then(10, () -> onServer(player -> player.level().getEntitiesOfClass(net.minecraft.world.entity.monster.zombie.Zombie.class, player.getBoundingBox().inflate(12)).forEach(zombie -> {
            System.out.println("OA-TOUR mob rounds left " + GunItem.state(zombie.getMainHandItem()).rounds().size());
            zombie.discard();
        })));
    }

    /** Only the worn gear screen, for a quick look: with a little gear, and beside a container without an inventory. */
    private static void gearPlan() {
        then(20, () -> onServer(player -> {
            outfit(player, "", "field_cap", "combat_shirt", "combat_trousers", "combat_boots", "light_rig", "sling_bag");
            player.getInventory().clearContent();
            player.getInventory().add(loaded("iw4_long"));
            player.getInventory().add(loaded("m9c"));
            com.itmecasey.oa.OaConfig.lockInventory = () -> true;
            GearMenu.open(player);
        }));
        then(1, () -> scale(2));
        then(25, () -> Minecraft.getInstance().gui.toastManager().clear()); // recipe popups
        shot(5, "gear_small");
        then(5, () -> Minecraft.getInstance().player.closeContainer());
        then(5, () -> onServer(player -> {
            outfit(player, "", "field_cap", "combat_shirt", "combat_trousers", "combat_boots", "assault_rig", "assault_pack", "secure_container");
            net.minecraft.world.SimpleContainer box = new net.minecraft.world.SimpleContainer(27);
            List<String> loot = List.of("iw4_magazine", "box_556_ap", "grenade_frag", "holo_sight", "plate_steel", "scope");
            for (int i = 0; i < loot.size(); i++) {
                box.setItem(i * 4, cloth(loot.get(i), ""));
            }
            GearMenu.open(player, net.minecraft.network.chat.Component.literal("Crate"), net.minecraft.world.inventory.ChestMenu.threeRows(1, player.getInventory(), box));
        }));
        then(25, () -> Minecraft.getInstance().gui.toastManager().clear());
        shot(5, "gear_loot");
    }

    /** This mod's screens in the Departures theme that it brings along. */
    private static void themePlan() {
        BlockPos pos = new BlockPos(20, g, 5);
        then(200, () -> {
            com.itmecasey.barelycore.api.client.Themes.select("departures");
            if (!com.itmecasey.barelycore.api.client.Themes.current().id().equals("departures")) {
                throw new IllegalStateException("the Departures theme is not there");
            }
            scale(4);
            onServer(player -> {
                outfit(player, "", "field_cap", "combat_shirt", "combat_trousers", "combat_boots", "assault_rig", "assault_pack", "secure_container");
                player.getInventory().clearContent();
                player.getInventory().add(loaded("iw4_long"));
                player.getInventory().add(loaded("m9c"));
                for (String id : List.of("iw4_magazine", "holo_sight", "scope", "grenade_frag", "box_556_fmj")) {
                    player.getInventory().add(cloth(id, ""));
                }
                GearMenu.open(player);
            });
        });
        shot(30, "theme_gear");
        // the corner of a large place, far from the slot in its middle
        then(5, () -> gearCorner(GearMenu.POCKET_X - 7, ((GearMenu) Minecraft.getInstance().player.containerMenu).top(1) + GearMenu.TITLE + 3));
        then(10, () -> gearTaken("assault_pack"));
        then(5, () -> gearCorner(GearMenu.POCKET_X - 7, ((GearMenu) Minecraft.getInstance().player.containerMenu).top(1) + GearMenu.TITLE + 3));
        then(10, () -> gearTaken(""));
        then(5, () -> gearCorner(GearMenu.LEFT + 3, GearMenu.WEAPON_Y + 3));
        then(10, () -> gearTaken("iw4_lower"));
        then(5, () -> gearCorner(GearMenu.LEFT + 3, GearMenu.WEAPON_Y + 3));
        then(10, () -> gearTaken(""));
        then(5, () -> {
            onServer(player -> {
                var state = ModContent.BENCH.defaultBlockState();
                player.level().setBlockAndUpdate(pos, state);
                ModContent.BENCH.setPlacedBy(player.level(), pos, state, player, ItemStack.EMPTY);
                ((GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos)).container().setItem(0, GunItem.stack(GunParts.builds().get("iw4")));
            });
            command("tp @s 20.5 " + (g + 1) + " 2.2 0 38");
        });
        then(30, () -> onServer(player -> GunsmithMenu.openBench(player, (GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos))));
        shot(40, "theme_bench");
        then(5, () -> com.itmecasey.barelycore.api.client.Themes.select("light"));
        shot(20, "theme_bench_light");
        then(5, () -> onServer(player -> {
            player.closeContainer();
            GearMenu.open(player);
        }));
        shot(30, "theme_gear_light");
    }

    private static void factionClothesPlan() {
        String[][][] factions = {
            {
                {"longstone"},
                {"longstone_shirt_field_tan", "longstone_pants_field_tan"},
                {"longstone_shirt_tac_sand", "longstone_pants_tac_sand"},
                {"longstone_shirt_op_multicam", "longstone_pants_op_multicam"},
                {"longstone_shirt_elite_command", "longstone_pants_elite_command"}
            },
            {
                {"rubezh"},
                {"rubezh_shirt_field_olive", "rubezh_pants_field_olive"},
                {"rubezh_shirt_tac_forest", "rubezh_pants_tac_forest"},
                {"rubezh_shirt_op_woodland", "rubezh_pants_op_woodland"},
                {"rubezh_shirt_elite_spetsnaz", "rubezh_pants_elite_spetsnaz"}
            },
            {
                {"kuroshio"},
                {"kuroshio_shirt_field_navy", "kuroshio_pants_field_navy"},
                {"kuroshio_shirt_tac_steel", "kuroshio_pants_tac_steel"},
                {"kuroshio_shirt_op_digital", "kuroshio_pants_op_digital"},
                {"kuroshio_shirt_elite_abyss", "kuroshio_pants_elite_abyss"}
            }
        };
        then(20, () -> {
            if (!Minecraft.getInstance().gui.hud.isHidden()) {
                Minecraft.getInstance().gui.hud.toggle();
            }
            Minecraft.getInstance().gui.toastManager().clear();
            command("fill -12 " + g + " 6 12 " + (g + 8) + " 6 minecraft:light_gray_concrete");
            command("tp @s 0.5 " + g + " 0.85 0 12");
        });
        for (String[][] faction : factions) {
            String key = faction[0][0];
            then(10, () -> {
                command("kill @e[type=mannequin]");
            });
            then(5, () -> {
                double[] xs = {2.3, 1.1, -0.1, -1.3};
                for (int i = 0; i < 4; i++) {
                    dressed(xs[i], 3.6, 18, false, "", faction[i + 1][0], faction[i + 1][1]);
                }
                command("tp @s 0.5 " + g + " 0.85 0 12");
            });
            shot(30, "clothes_" + key);
        }
        then(10, () -> {
            command("kill @e[type=mannequin]");
            if (Minecraft.getInstance().gui.hud.isHidden()) {
                Minecraft.getInstance().gui.hud.toggle();
            }
        });
    }

    private static void clothesPlan() {
        List<String> patterns = new ArrayList<>(com.itmecasey.oa.gun.Patterns.NAMES);
        List<String> clothes = ModContent.items().entrySet().stream().filter(e -> e.getValue() instanceof ClothingItem && !(e.getValue() instanceof CarryItem)).map(java.util.Map.Entry::getKey).toList();
        String[] summer = {"field_cap", "ballistic_glasses", "combat_shirt", "tactical_gloves", "combat_trousers", "combat_boots"};
        String[] scout = {"boonie_hat", "shemagh", "field_jacket", "tactical_gloves", "combat_trousers", "combat_boots"};
        String[] masked = {"beanie", "balaclava", "ballistic_goggles", "combat_shirt", "tactical_gloves", "combat_trousers", "combat_boots"};
        String[] full = {"ballistic_helmet", "ballistic_goggles", "balaclava", "field_jacket", "tactical_gloves", "assault_vest", "combat_trousers_guards", "combat_boots"};
        String[] light = {"bump_helmet_night", "shemagh", "ballistic_glasses", "combat_shirt", "tactical_gloves", "plate_carrier_loaded", "combat_trousers", "combat_boots"};
        then(200, () -> onServer(player -> {
            player.getInventory().clearContent();
            for (int i = 0; i < 36; i++) {
                ItemStack stack = i < clothes.size() ? cloth(clothes.get(i), "") : i < 20 ? cloth(clothes.get(i % clothes.size()), patterns.get(i % patterns.size()))
                        : cloth(new String[] {"assault_vest", "ballistic_helmet_visor", "combat_trousers_guards", "combat_boots", "plate_carrier_loaded", "field_jacket", "field_cap", "soft_vest"}[(i - 20) % 8], patterns.get(6 + (i - 20) / 8 * 2));
                player.getInventory().setItem((9 + i) % 36, stack);
            }
            outfit(player, "woodland", light);
        }));
        then(10, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
        for (int s : new int[] {4, 8}) {
            then(5, () -> scale(s));
            shot(25, "clothes_slots_" + s);
        }
        then(5, () -> {
            Minecraft.getInstance().setScreenAndShow(null);
            scale(4);
            onServer(GearMenu::open);
        });
        shot(30, "clothes_gear");
        then(5, () -> onServer(player -> {
            Wardrobe.clear(player);
            player.setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, ItemStack.EMPTY);
        }));
        shot(10, "clothes_gear_empty");
        then(5, () -> {
            Minecraft.getInstance().player.closeContainer();
            onServer(player -> {
                player.getInventory().clearContent();
                outfit(player, "", "combat_shirt", "tactical_gloves");
            });
            String[][] sets = {summer, scout, masked, full, light};
            for (int i = 0; i < sets.length; i++) {
                for (int back = 0; back < 2; back++) {
                    dressed(4 - i * 1.4 - back * 7.5, 3.6, 25 + back * 150, i == 0 || i == 3, "", sets[i]);
                }
            }
            for (int i = 0; i < patterns.size(); i++) {
                dressed(-14 - i * 1.4, 3.6, 25, false, patterns.get(i), i % 3 == 0 ? full : i % 3 == 1 ? scout : light);
            }
        });
        String[][] looks = {{"sets", "1.2", "-0.4"}, {"sets_back", "-6.3", "-0.4"}, {"near_1", "3.3", "1.4"}, {"near_2", "0.5", "1.4"}, {"near_3", "-1.6", "1.4"}, {"patterns_1", "-16.8", "0"}, {"patterns_2", "-23.8", "0"}, {"camo", "-23.1", "1.4"}};
        for (String[] look : looks) {
            then(15, () -> command("tp @s " + look[1] + " " + (g - .2) + " " + look[2] + " 0 3"));
            shot(20, "clothes_" + look[0]);
        }
        then(5, () -> command("tp @s 0.5 " + g + " -6 180 0"));
        shot(25, "clothes_arm");
        BlockPos pos = new BlockPos(20, g, 5);
        then(5, () -> {
            onServer(player -> {
                String[] on = {"assault_vest", "field_jacket", "field_cap"};
                for (int i = 0; i < on.length; i++) {
                    var state = ModContent.BENCH.defaultBlockState();
                    BlockPos at = pos.east(i * 3);
                    player.level().setBlockAndUpdate(at, state);
                    ModContent.BENCH.setPlacedBy(player.level(), at, state, player, ItemStack.EMPTY);
                    ((GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(at)).container().setItem(0, cloth(on[i], i == 0 ? "woodland" : ""));
                }
            });
            command("tp @s 23 " + (g + 1) + " 2.2 0 38");
        });
        shot(40, "clothes_bench");
        for (int i = 0; i < 3; i++) {
            BlockPos at = pos.east(i * 3);
            then(5, () -> onServer(player -> GunsmithMenu.openBench(player, (GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(at))));
            shot(30, "clothes_bench_screen_" + i);
        }
    }

    private static void dress(ServerPlayer player, String... builds) {
        for (String build : builds) {
            ItemStack piece = wearing(build);
            player.setItemSlot(piece.get(net.minecraft.core.component.DataComponents.EQUIPPABLE).slot(), piece);
        }
    }

    private static void grenadesPlan() {
        List<String> names = com.itmecasey.oa.gun.Grenade.builtIn().keySet().stream().map(id -> id.substring(3)).toList();
        then(200, () -> {
            scale(4);
            command("fill -12 " + (g - 1) + " -4 12 " + (g - 1) + " 40 minecraft:smooth_stone");
            command("fill -12 " + g + " 9 12 " + (g + 9) + " 9 minecraft:air");
            onServer(player -> {
                player.getInventory().clearContent();
                for (int i = 0; i < names.size(); i++) {
                    player.getInventory().setItem(9 + i, new ItemStack(ModContent.items().get(names.get(i)), 4));
                }
            });
        });
        then(10, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
        shot(10, "grenade_slots");
        then(1, () -> {
            InventoryScreen open = (InventoryScreen) Minecraft.getInstance().gui.screen();
            hover((open.width - 176) / 2 + 16, (open.height - 166) / 2 + 92);
        });
        shot(10, "grenade_tip");
        then(5, () -> Minecraft.getInstance().setScreenAndShow(null));
        for (String name : new String[] {"grenade_frag", "grenade_mini", "grenade_heavy", "grenade_impact", "grenade_flash", "grenade_smoke_red", "ammo_box", "cleaning_kit", "guide_book"}) {
            then(5, () -> hold(new ItemStack(ModContent.items().get(name))));
            shot(25, "grenade_held_" + name);
        }
        then(5, () -> hold(new ItemStack(ModContent.items().get("grenade_frag"), 8)));
        then(20, () -> attack(true));
        shot(15, "grenade_over");
        then(1, () -> Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT));
        shot(10, "grenade_over_third");
        then(1, () -> Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON));
        then(5, () -> attack(false));
        shot(2, "grenade_thrown");
        shot(4, "grenade_flying");
        shot(24, "grenade_landed");
        // the fuse is 70 ticks from the throw
        shot(37, "grenade_blast_1");
        shot(3, "grenade_blast_2");
        shot(4, "grenade_blast_3");
        shot(12, "grenade_blast_4");
        then(30, () -> use(true));
        shot(15, "grenade_under");
        then(1, () -> use(false));
        shot(25, "grenade_tossed");
        then(1, () -> onServer(player -> player.level().getEntitiesOfClass(com.itmecasey.oa.fire.ThrownGrenade.class, player.getBoundingBox().inflate(40))
                .forEach(grenade -> player.connection.teleport(grenade.getX(), g, grenade.getZ() - 1.4, 0, 45))));
        shot(5, "grenade_lying");
        then(1, () -> command("tp @s 0.5 " + g + " 0.5 0 0"));
        then(80, () -> hold(new ItemStack(ModContent.items().get("grenade_flash"), 4)));
        then(20, () -> attack(true));
        then(10, () -> attack(false));
        shot(33, "grenade_flash_1");
        shot(20, "grenade_flash_2");
        shot(40, "grenade_flash_3");
        for (String color : new String[] {"white", "red", "blue"}) {
            then(90, () -> hold(new ItemStack(ModContent.items().get("grenade_smoke_" + color), 4)));
            then(20, () -> use(true));
            then(10, () -> use(false));
            shot(50, "grenade_smoke_" + color + "_1");
            shot(60, "grenade_smoke_" + color + "_2");
            if (color.equals("white")) {
                then(1, () -> command("tp @s 0.5 " + g + " -12 0 0"));
                shot(30, "grenade_smoke_white_far");
                then(1, () -> command("tp @s 0.5 " + g + " 0.5 0 0"));
            }
            then(5, () -> command("kill @e[type=oa:grenade]"));
        }
        then(20, () -> hold(ItemStack.EMPTY));
    }

    /** Melee weapons in slots, in the hand from both views, wound up and hitting, and the gun butt. */
    private static void lean(String side, boolean down) {
        net.minecraft.client.KeyMapping.get("key.oa.lean_" + side).setDown(down);
    }

    private static void target(com.itmecasey.oa.range.TargetBlock block, BlockPos pos) {
        onServer(player -> {
            player.level().setBlockAndUpdate(pos, block.defaultBlockState());
            block.setPlacedBy(player.level(), pos, block.defaultBlockState(), player, ItemStack.EMPTY);
        });
    }

    /** Leaning, tired legs and arms, the targets and the saved builds. */
    private static void handlingPlan() {
        then(200, () -> {
            scale(4);
            command("fill -6 " + (g - 1) + " -4 6 " + (g - 1) + " 12 minecraft:smooth_stone");
            command("effect clear @s");
            command("tp @s 0.5 " + g + " 0.5 0 0");
            hold(GunItem.loaded(GunParts.builds().get("iw4")));
            target(ModContent.PAPER_TARGET, new BlockPos(0, g, 6));
            target(ModContent.STEEL_TARGET, new BlockPos(2, g, 6));
        });
        shot(30, "handling_plain");
        for (String side : new String[] {"left", "right"}) {
            then(5, () -> lean(side, true));
            shot(15, "handling_lean_" + side);
            then(1, () -> Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT));
            shot(8, "handling_lean_third_" + side);
            then(1, () -> {
                Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
                lean(side, false);
            });
        }
        then(15, () -> use(true));
        for (int i = 0; i < 4; i++) {
            double yaw = i * .9 - 1.2;
            then(12, () -> command("tp @s 0.5 " + g + " 0.5 " + yaw + " 3"));
            then(6, () -> Minecraft.getInstance().options.keyAttack.setDown(true));
            then(2, () -> Minecraft.getInstance().options.keyAttack.setDown(false));
        }
        then(20, () -> command("tp @s 0.5 " + g + " 0.5 -17 3"));
        then(6, () -> Minecraft.getInstance().options.keyAttack.setDown(true));
        then(8, () -> Minecraft.getInstance().options.keyAttack.setDown(false));
        then(10, () -> use(false));
        shot(15, "handling_targets");
        then(5, () -> command("tp @s 1.5 " + g + " 3.8 20 5"));
        shot(15, "handling_targets_near");
        then(5, () -> command("tp @s 1.5 " + g + " 8.4 170 15"));
        shot(15, "handling_targets_back");
        then(5, () -> command("tp @s 0.5 " + g + " -3.5 0 0"));
        then(5, () -> {
            command("setblock 0 " + g + " -3 minecraft:air");
            command("setblock 0 " + g + " -2 minecraft:smooth_stone");
        });
        then(5, () -> command("tp @s 0.5 " + g + " -2.6 0 0"));
        shot(15, "handling_rested");
        then(1, () -> onServer(player -> {
            var stamina = com.itmecasey.oa.fire.Exertion.of(player);
            for (int i = 0; i < 9; i++) {
                stamina.jump(5);
            }
            stamina.strike(.8F);
        }));
        shot(8, "handling_tired");
        then(5, () -> {
            onServer(player -> {
                player.getInventory().setItem(3, new ItemStack(ModContent.items().get("paper_target")));
                player.getInventory().setItem(4, new ItemStack(ModContent.items().get("steel_target")));
            });
        });
        shot(20, "handling_items");
        BlockPos pos = new BlockPos(4, g, 2);
        then(5, () -> onServer(player -> {
            player.level().setBlockAndUpdate(pos, ModContent.BENCH.defaultBlockState());
            ModContent.BENCH.setPlacedBy(player.level(), pos, ModContent.BENCH.defaultBlockState(), player, ItemStack.EMPTY);
            GunsmithWorkbenchBlockEntity bench = (GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos);
            bench.container().setItem(0, GunItem.stack(GunParts.builds().get("iw4")));
            player.getInventory().setItem(12, new ItemStack(ModContent.items().get("iw4_barrel_long")));
            player.teleportTo(4, g, 0);
            GunsmithMenu.openBench(player, bench);
        }));
        then(15, () -> {
            GunParts.builds().forEach((name, build) -> {
                if (name.startsWith("iw4") || name.equals("zk47")) {
                    com.itmecasey.oa.client.Saves.put(name, build);
                }
            });
            screen().saved("iw4_long");
        });
        shot(15, "handling_saved");
    }

    private static void meleePlan() {
        List<String> names = com.itmecasey.oa.gun.Melee.builtIn().keySet().stream().map(id -> id.substring(3)).toList();
        then(200, () -> {
            scale(4);
            command("fill -6 " + (g - 1) + " -4 6 " + (g - 1) + " 12 minecraft:smooth_stone");
            onServer(player -> {
                player.getInventory().clearContent();
                for (int i = 0; i < names.size(); i++) {
                    player.getInventory().setItem(9 + i, new ItemStack(ModContent.items().get(names.get(i))));
                }
            });
        });
        then(10, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
        shot(10, "melee_slots");
        then(1, () -> {
            InventoryScreen open = (InventoryScreen) Minecraft.getInstance().gui.screen();
            hover((open.width - 176) / 2 + 16, (open.height - 166) / 2 + 92);
        });
        shot(10, "melee_tip");
        then(5, () -> Minecraft.getInstance().setScreenAndShow(null));
        for (String name : names) {
            then(2, () -> hold(new ItemStack(ModContent.items().get(name))));
            shot(18, "melee_held_" + name);
            then(1, () -> Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT));
            shot(5, "melee_third_" + name);
            then(1, () -> Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON));
        }
        for (String name : new String[] {"knife_combat", "sledgehammer"}) {
            then(5, () -> hold(new ItemStack(ModContent.items().get(name))));
            then(25, () -> use(true));
            shot(25, "melee_up_" + name);
            then(1, () -> Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT));
            shot(5, "melee_up_third_" + name);
            then(1, () -> Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON));
            then(5, () -> use(false));
            shot(2, "melee_hit_1_" + name);
            shot(2, "melee_hit_2_" + name);
            shot(3, "melee_hit_3_" + name);
        }
        for (String name : new String[] {"knife_combat", "knife_karambit", "knife_push"}) {
            then(25, () -> hold(new ItemStack(ModContent.items().get(name))));
            then(25, () -> slash());
            for (int i = 1; i <= 4; i++) {
                shot(1, "melee_slash_" + i + "_" + name);
            }
            // before the first one is over, so that this one goes back
            then(1, () -> slash());
            for (int i = 1; i <= 4; i++) {
                shot(1, "melee_slash_back_" + i + "_" + name);
            }
        }
        then(30, () -> hold(GunItem.loaded(GunParts.builds().get("iw4"))));
        then(25, () -> act(InputPayload.Act.STRIKE));
        shot(5, "melee_butt_1");
        shot(3, "melee_butt_2");
        then(30, () -> hold(ItemStack.EMPTY));
    }

    /** Every round and box in a slot, its tooltip, in hand from both views and on the ground. */
    private static void roundsPlan() {
        List<ItemStack> rounds = new ArrayList<>();
        com.itmecasey.oa.gun.Round.builtIn().keySet().forEach(id -> rounds.add(Rounds.stack(id, 64)));
        List<ItemStack> boxes = com.itmecasey.oa.gun.Round.builtIn().keySet().stream().map(id -> new ItemStack(ModContent.items().get(com.itmecasey.oa.gun.Round.box(id)))).toList();
        List<ItemStack> all = new ArrayList<>(rounds);
        all.addAll(boxes);
        then(200, () -> scale(4));
        for (int page = 0; page * 36 < all.size(); page++) {
            List<ItemStack> shown = all.subList(page * 36, Math.min(all.size(), page * 36 + 36));
            then(5, () -> onServer(player -> {
                player.getInventory().clearContent();
                for (int i = 0; i < shown.size(); i++) {
                    player.getInventory().setItem(i, shown.get(i).copy());
                }
            }));
            then(5, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
            shot(10, "rounds_page_" + page);
        }
        String[] tips = {"round_556_ap", "round_556_match", "round_9_hot", "box_762_jhp"};
        then(5, () -> onServer(player -> {
            player.getInventory().clearContent();
            for (int i = 0; i < tips.length; i++) {
                player.getInventory().setItem(9 + i, new ItemStack(ModContent.items().get(tips[i])));
            }
        }));
        for (int i = 0; i < tips.length; i++) {
            int slot = i;
            then(5, () -> {
                InventoryScreen open = (InventoryScreen) Minecraft.getInstance().gui.screen();
                hover((open.width - 176) / 2 + 16 + slot * 18, (open.height - 166) / 2 + 92);
            });
            shot(10, "rounds_tip_" + tips[i]);
        }
        then(5, () -> Minecraft.getInstance().setScreenAndShow(null));
        for (String name : new String[] {"round_556_fmj", "box_9_jhp"}) {
            then(5, () -> {
                Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
                hold(new ItemStack(ModContent.items().get(name)));
            });
            shot(30, "rounds_first_" + name);
            then(5, () -> Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT));
            shot(20, "rounds_third_" + name);
        }
        then(5, () -> {
            Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            command("tp @s 1 " + g + " 2 0 40");
            onServer(player -> {
                player.getInventory().clearContent();
                for (int i = 0; i < 6; i++) {
                    var dropped = new net.minecraft.world.entity.item.ItemEntity(player.level(), i % 3 - .2, g + .2, 3.6 + i / 3, (i < 3 ? rounds : boxes).get(i * 3).copyWithCount(1), 0, 0, 0);
                    dropped.setNeverPickUp();
                    player.level().addFreshEntity(dropped);
                }
            });
        });
        shot(30, "rounds_ground");
    }

    /** The guns with a pump, a bolt, a burst, a box or a cylinder: at rest, aimed, cycling and reloading. */
    private static void newGunsPlan() {
        then(100, () -> {
            scale(2);
            command("fill -12 " + g + " 9 12 " + (g + 9) + " 9 minecraft:air");
            command("fill -8 " + g + " 24 8 " + (g + 5) + " 24 minecraft:spruce_planks");
        });
        // the gun, how long it takes to be ready again, and what it is reloaded with
        String[][] guns = {{"g12", "round_12_buck", ""}, {"g12_tactical", "round_12_slug", ""}, {"m9k", "round_9_fmj", "m9k_magazine"}, {"ap30", "round_762x51_fmj", "ap30_magazine"},
            {"iw10", "round_762x51_fmj", "iw10_magazine"}, {"iw60", "round_556_fmj", "iw60_box"}, {"r6", "round_357_fmj", ""}};
        boolean asian = "asian".equals(System.getenv("OA_TOUR"));
        if (asian) {
            guns = new String[][] {{"lm95", "round_58_fmj", "lm95_magazine"}, {"dh2", "round_556_fmj", "iw4_magazine"}, {"lm92", "round_58x21_fmj", "lm92_magazine"},
                    {"lm95_modern", "round_58_fmj", "lm95_magazine"}, {"dh2_modern", "round_556_fmj", "iw4_magazine"}};
        }
        for (String[] gun : guns) {
            String name = "new_" + gun[0];
            then(5, () -> {
                hold(loaded(gun[0]));
                command("tp @s 0.5 " + g + " 0.5 0 2");
            });
            shot(30, name + "_hip");
            then(2, () -> use(true));
            shot(25, name + "_aim");
            then(2, () -> use(false));
            then(15, () -> attack(true));
            shot(2, name + "_shot");
            then(1, () -> attack(false));
            for (int i = 1; i <= 5; i++) {
                shot(3, name + "_cycle_" + i);
            }
            then(20, () -> {
                state(s -> s.withRounds(s.rounds().subList(0, Math.min(1, s.rounds().size()))));
                onServer(player -> {
                    player.getInventory().setItem(9, gun[2].isEmpty() ? new ItemStack(ModContent.items().get(gun[1]), 32) : Rounds.full("oa:" + gun[2], "oa:" + gun[1]));
                });
            });
            then(5, () -> act(InputPayload.Act.RELOAD));
            for (int i = 1; i <= 6; i++) {
                shot(8, name + "_reload_" + i);
            }
            then(120, () -> onServer(player -> System.out.println("OA-TOUR reloaded " + gun[0] + " " + GunItem.state(player.getMainHandItem()).rounds().size())));
        }
        then(5, () -> {
            hold(loaded("g12"));
            command("tp @s 0.5 " + g + " 18 0 0");
        });
        then(30, () -> attack(true));
        then(3, () -> attack(false));
        shot(6, "new_pellets");
        then(5, () -> Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT));
        for (String gun : asian ? new String[] {"lm95", "dh2", "lm92", "lm95_support"} : new String[] {"g12", "ap30", "iw60", "r6"}) {
            then(5, () -> hold(loaded(gun)));
            shot(25, "new_" + gun + "_third");
        }
    }

    /** Boxes of rounds in the hand, dropped and in frames, then items lying the way placed.json says. */
    private static void placedPlan() {
        String[] boxes = {"box_556_fmj", "box_762_ap", "box_9_jhp", "box_762x51_match", "box_357_hot", "box_12_buck"};
        then(100, () -> scale(3));
        for (String name : boxes) {
            then(5, () -> hold(new ItemStack(ModContent.items().get(name))));
            shot(25, "placed_first_" + name);
        }
        then(5, () -> Minecraft.getInstance().options.setCameraType(CameraType.THIRD_PERSON_FRONT));
        shot(25, "placed_third");
        then(5, () -> {
            Minecraft.getInstance().options.setCameraType(CameraType.FIRST_PERSON);
            hold(ItemStack.EMPTY);
            command("tp @s 0.5 " + g + " 1.5 0 25");
            for (int i = 0; i < boxes.length; i++) {
                command("summon item " + (2.2 - i * .7) + " " + g + " 4.5 {PickupDelay:32767,Age:-32768,Item:{id:\"oa:" + boxes[i] + "\",count:1}}");
                command("summon item_frame " + (3 - i) + " " + (g + 1) + " 8 {Facing:2b,Item:{id:\"oa:" + boxes[i] + "\",count:1}}");
            }
        });
        shot(50, "placed_dropped");
        String[][] rows = {{"iw4_barrel_long", "zk47_magazine", "holo_sight", "suppressor", "bipod", "round_12_buck", "round_556_fmj", "grenade_frag", "knife_combat"},
            {"box_556_fmj", "box_762_ap", "box_9_jhp", "box_762x51_match", "box_357_hot", "box_12_buck", "ammo_box", "guide_book", "crowbar"},
            {"ballistic_helmet", "plate_carrier", "plate_steel", "combat_boots", "field_jacket", "field_cap"}};
        then(5, () -> {
            command("kill @e[type=item]");
            command("kill @e[type=item_frame]");
            command("fill -3 " + g + " 2 4 " + g + " 5 minecraft:oak_planks");
            com.google.gson.JsonObject items;
            try (var in = new java.io.InputStreamReader(GunParts.class.getResourceAsStream("/data/oa/placed.json"), java.nio.charset.StandardCharsets.UTF_8)) {
                items = com.google.gson.JsonParser.parseReader(in).getAsJsonObject().getAsJsonObject("items");
            } catch (IOException e) {
                throw new java.io.UncheckedIOException(e);
            }
            for (int row = 0; row < rows.length; row++) {
                for (int i = 0; i < rows[row].length; i++) {
                    var how = items.getAsJsonObject("oa:" + rows[row][i]);
                    var turn = how.getAsJsonArray("rotation");
                    var move = how.getAsJsonArray("offset");
                    float k = how.get("scale").getAsFloat();
                    // an item display turns its item around once more by itself
                    var q = new org.joml.Quaternionf().rotateXYZ((float) Math.toRadians(turn.get(0).getAsFloat()), (float) Math.toRadians(turn.get(1).getAsFloat()),
                            (float) Math.toRadians(turn.get(2).getAsFloat())).rotateY((float) Math.PI);
                    double x = .5 + (i - (rows[row].length - 1) / 2.0) * (row == 2 ? 1.05 : .7);
                    command(String.format(java.util.Locale.ROOT, "summon item_display %.3f %d %.3f {item:{id:\"oa:%s\",count:1},transformation:{left_rotation:[%.5ff,%.5ff,%.5ff,%.5ff],right_rotation:[0f,0f,0f,1f],"
                            + "translation:[%.4ff,%.4ff,%.4ff],scale:[%.4ff,%.4ff,%.4ff]}}", x, g + 1, 5.2 - row * 1.0, rows[row][i], q.x, q.y, q.z, q.w,
                            move.get(0).getAsFloat(), move.get(1).getAsFloat(), move.get(2).getAsFloat(), k, k, k));
                }
            }
            command("tp @s 0.5 " + (g + 1) + " 7 180 32");
        });
        shot(40, "placed_table");
        for (double x : new double[] {-1.5, .5, 2.5}) {
            then(5, () -> command("tp @s " + x + " " + (g + 1) + " 6.2 180 42"));
            shot(15, "placed_table_" + (int) Math.round(x + 1.5));
        }
        // along the surface, where a thing that floats or sinks shows
        then(5, () -> {
            command("tp @s 0.5 " + g + " 7 180 8");
        });
        shot(15, "placed_table_low");
    }

    /** With recipe viewers and look-at mods installed: their pages for this mod, and what they say about a bench with a gun on it. */
    private static void viewerPlan() {
        BlockPos pos = new BlockPos(1, g, 4);
        then(200, () -> {
            scale(4);
            onServer(player -> {
                var state = ModContent.BENCH.defaultBlockState();
                player.level().setBlockAndUpdate(pos, state);
                ModContent.BENCH.setPlacedBy(player.level(), pos, state, player, ItemStack.EMPTY);
                ((GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos)).container().setItem(0, loaded("zk47"));
            });
            command("tp @s 1 " + g + " 2 0 35");
        });
        shot(60, "look_at");
        then(1, () -> onServer(player -> {
            ItemStack vest = wearing("assault_vest");
            ArmorItem.wearDown(vest, List.of("front"), .4);
            ((GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos)).container().setItem(0, vest);
        }));
        shot(40, "look_at_armor");
        ItemStack[] asked = {new ItemStack(ModContent.items().get("round_556_ap")), new ItemStack(ModContent.items().get("zk47_receiver")), loaded("iw4"), new ItemStack(ModContent.BENCH), new ItemStack(ModContent.items().get("cleaning_kit")), new ItemStack(net.minecraft.world.item.Items.CHEST), new ItemStack(ModContent.items().get("armor_repair_kit")), wearing("assault_vest")};
        String[] names = {"round", "receiver", "gun", "bench_uses", "kit_uses", "chest_uses", "repair_uses", "vest"};
        for (int i = 0; i < asked.length; i++) {
            int n = i;
            then(10, () -> Minecraft.getInstance().setScreenAndShow(new InventoryScreen(Minecraft.getInstance().player)));
            then(20, () -> {
                System.out.println("OA-TOUR viewer " + (GuideScreen.viewer != null) + " pages " + com.itmecasey.oa.recipe.Pages.all().size());
                GuideScreen.viewer.accept(asked[n], n >= 3 && n < 7);
            });
            shot(30, "viewer_" + names[i]);
            then(5, () -> Minecraft.getInstance().setScreenAndShow(null));
        }
    }

    private static GuideScreen book() {
        return (GuideScreen) Minecraft.getInstance().gui.screen();
    }

    /** Opens every page of the guide and says where words run out of room. */
    private static void bookPlan() {
        then(20, () -> {
            scale(3);
            Minecraft.getInstance().setScreenAndShow(new GuideScreen());
        });
        then(10, () -> {
            for (int c = 0; c < book().chapters(); c++) {
                book().open(c);
                for (int p = 0; p < book().pages(); p++) {
                    System.out.println("OA-TOUR book " + book().name() + " over=" + book().over());
                    if (p < book().pages() - 1) {
                        book().turn(1);
                    }
                }
            }
        });
        for (int[] at : new int[][] {{0, 0}, {1, 0}, {2, 3}, {3, 0}, {3, 2}, {4, 0}, {5, 2}, {6, 0}, {7, 0}, {8, 0}, {8, 1}, {10, 0}, {10, 12}}) {
            then(3, () -> {
                book().open(at[0]);
                book().turn(at[1]);
            });
            shot(5, "book_" + at[0] + "_" + at[1]);
        }
        then(5, () -> Minecraft.getInstance().setScreenAndShow(null));
    }

    private static GunsmithScreen screen() {
        return (GunsmithScreen) Minecraft.getInstance().gui.screen();
    }

    /** Clicks and moves inside the game only; the desktop's cursor is never touched. */
    private static void click(double x, double y) {
        MouseButtonEvent event = new MouseButtonEvent(x, y, new MouseButtonInfo(InputConstants.MOUSE_BUTTON_LEFT, 0));
        screen().mouseClicked(event, false);
        screen().mouseReleased(event);
    }

    private static void hover(double x, double y) {
        Minecraft minecraft = Minecraft.getInstance();
        double scale = minecraft.getWindow().getGuiScale();
        for (int i = 0; i < 2; i++) { // the first move after a grab is ignored
            minecraft.mouseHandler.onMove(minecraft.getWindow().handle(), x * scale, y * scale, 0, 0);
        }
    }

    private static void marker(String... path) {
        int[] at = screen().view().markerAt(List.of(path));
        System.out.println("OA-TOUR marker " + String.join(".", path) + " " + (at == null ? "MISSING" : at[0] + "," + at[1]));
        if (at != null) {
            click(at[0] + .5, at[1] + .5);
        }
    }

    private static void row(int row) {
        click(screen().panelLeft() + 240, screen().panelTop() + 174 + row * 18);
    }

    private static void place(String... path) {
        int[] at = screen().view().markerAt(List.of(path));
        System.out.println("OA-TOUR place " + String.join(".", path) + " " + (at == null ? "MISSING" : at[0] + "," + at[1]));
        if (at != null) {
            hover(at[0] + .5, at[1] + .5);
        }
    }

    private static void benchPlan() {
        BlockPos pos = new BlockPos(1, g, 5);
        then(200, () -> command("fill 0 " + g + " 3 1 " + g + " 3 minecraft:smooth_stone"));
        for (Direction facing : new Direction[] {Direction.NORTH, Direction.SOUTH}) {
            then(5, () -> onServer(player -> {
                var state = ModContent.BENCH.defaultBlockState().setValue(GunsmithWorkbenchBlock.FACING, facing);
                player.level().setBlockAndUpdate(pos, state);
                ModContent.BENCH.setPlacedBy(player.level(), pos, state, player, ItemStack.EMPTY);
            }));
            String gun = facing == Direction.NORTH ? "iw4" : "zk47";
            then(5, () -> {
                onServer(player -> ((GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos)).container().setItem(0, GunItem.stack(GunParts.builds().get(gun))));
                command(facing == Direction.NORTH ? "tp @s 1 " + (g + 1) + " 3.2 0 35" : "tp @s 2 " + g + " 7.6 180 32");
                hold(ItemStack.EMPTY);
            });
            shot(40, "bench_" + facing);
            then(5, () -> command(facing == Direction.NORTH ? "tp @s 3.6 " + g + " 3 45 25" : "tp @s 1.4 " + (g + 1) + " 3.4 0 25"));
            shot(20, "bench_" + facing + (facing == Direction.NORTH ? "_side" : "_back"));
            if (facing == Direction.NORTH) {
                then(5, () -> command("tp @s 0.9 " + (g + 1) + " 3.9 0 50"));
                shot(20, "bench_above");
            }
            then(5, () -> command("setblock 1 " + g + " 5 minecraft:air"));
        }
        then(5, () -> onServer(player -> {
            var state = ModContent.BENCH.defaultBlockState();
            player.level().setBlockAndUpdate(pos, state);
            ModContent.BENCH.setPlacedBy(player.level(), pos, state, player, ItemStack.EMPTY);
            GunsmithWorkbenchBlockEntity bench = (GunsmithWorkbenchBlockEntity) player.level().getBlockEntity(pos);
            bench.container().setItem(0, GunItem.stack(GunParts.builds().get("iw4")));
            player.getInventory().clearContent();
            String[] parts = {"gunsmith_workbench", "iw4_barrel_long", "scope", "micro_dot", "rear_sight", "iw4_handguard_quad", "rail_section_short", "foregrip", "zk47_magazine", "iw4_stock_fixed", "weapon_light", "rail_section_long"};
            for (int i = 0; i < parts.length; i++) {
                player.getInventory().setItem(i, new ItemStack(ModContent.items().get(parts[i])));
            }
            player.getInventory().setItem(20, new ItemStack(ModContent.items().get("laser")));
            player.teleportTo(1, g, 3);
            GunsmithMenu.openBench(player, bench);
        }));
        for (int s : new int[] {8, 4}) {
            then(10, () -> scale(s));
            shot(20, "gunsmith_" + s);
        }
        then(5, () -> scale(8));
        then(5, () -> hover(screen().panelLeft() + 34, screen().panelTop() + 216));
        shot(10, "gunsmith_slot");
        then(5, () -> marker("upper", "barrel"));
        then(5, () -> hover(screen().panelLeft() + 240, screen().panelTop() + 174));
        shot(10, "gunsmith_preview");
        then(5, () -> click(screen().panelLeft() + 240, screen().panelTop() + 174));
        shot(15, "gunsmith_swapped");
        // the sight: its other positions light up, then it moves
        then(5, () -> marker("upper", "top@4"));
        shot(10, "rails_move");
        then(5, () -> marker("upper", "top@8"));
        shot(15, "rails_moved");
        // a rail section on the right side, then a light on it
        then(5, () -> screen().select(null));
        then(5, () -> marker("upper", "handguard", "mount_right"));
        then(30, () -> row(0));
        shot(10, "rails_place");
        then(5, () -> place("upper", "handguard", "mount_right@2"));
        shot(10, "rails_preview");
        then(5, () -> marker("upper", "handguard", "mount_right@2"));
        then(15, () -> screen().select(null));
        then(5, () -> marker("upper", "handguard", "mount_right@2", "rail"));
        then(10, () -> row(0));
        then(10, () -> marker("upper", "handguard", "mount_right@2", "rail@2"));
        then(15, () -> screen().select(null));
        then(5, () -> hover(0, 0));
        shot(10, "rails_light");
        // nothing chosen: every place on the gun for a light
        then(5, () -> screen().select(null));
        then(10, () -> screen().choose("oa:laser"));
        shot(10, "rails_everywhere");
        then(5, () -> screen().select(null));
        then(5, () -> marker("upper"));
        then(5, () -> hover(screen().panelLeft() + 438, screen().panelTop() + 155));
        shot(10, "gunsmith_remove");
        then(5, () -> click(screen().panelLeft() + 438, screen().panelTop() + 155));
        then(5, () -> hover(0, 0));
        shot(15, "gunsmith_stripped");
        then(5, () -> {
            Minecraft.getInstance().player.closeContainer();
            hold(GunItem.stack(GunParts.builds().get("zk47")));
        });
        then(15, () -> BarelyCorePayloads.sendToServer(FieldStripPayload.INSTANCE));
        then(15, () -> marker("mag"));
        shot(10, "field_strip");
        then(5, () -> {
            Minecraft.getInstance().player.closeContainer();
            command("setblock 1 " + g + " 5 minecraft:air");
            command("fill 0 " + g + " 3 1 " + g + " 3 minecraft:air");
            command("kill @e[type=item]");
            hold(ItemStack.EMPTY);
            command("tp @s 0.5 " + g + " 0.5 0 0");
        });
    }
}
