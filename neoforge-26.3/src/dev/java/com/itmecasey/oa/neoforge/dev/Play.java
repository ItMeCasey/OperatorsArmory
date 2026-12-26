package com.itmecasey.oa.neoforge.dev;

import com.itmecasey.barelycore.api.client.BarelyCoreClient;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlockEntity;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.item.Rounds;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;

/** Development-only: opens the shooting range scripts/play.py starts, and builds it the first time. */
public final class Play {
    /** scripts/night_showcase.py asks for the night range instead. */
    private static final boolean NIGHT = System.getenv("OA_PLAY").startsWith("night");
    private static final String WORLD = NIGHT ? "Night Range" : "Shooting Range";
    private static boolean opened;
    private static boolean built;
    private static int idle;
    private static int wait;

    private Play() {
    }

    public static void install() {
        BarelyCoreClient.tick(Play::tick);
    }

    private static void tick(Minecraft minecraft) {
        if (!opened) {
            if (minecraft.gui.overlay() != null || minecraft.level != null || !(minecraft.gui.screen() instanceof TitleScreen) || ++idle < 20) {
                return;
            }
            opened = true;
            // the way the pack plays: no inventory, and containers open beside the worn gear
            com.itmecasey.oa.OaConfig.lockInventory = () -> true;
            idle = 0;
            if (minecraft.getLevelSource().levelExists(WORLD)) {
                built = true;
                minecraft.createWorldOpenFlows().openWorld(WORLD, () -> minecraft.setScreenAndShow(new TitleScreen()));
                return;
            }
            LevelSettings settings = new LevelSettings(WORLD, GameType.SURVIVAL, new LevelSettings.DifficultySettings(Difficulty.EASY, false, false), true, WorldDataConfiguration.DEFAULT);
            minecraft.createWorldOpenFlows().createFreshLevel(WORLD, settings, new WorldOptions(0L, false, false),
                    registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(), new TitleScreen());
        } else if (!built && minecraft.level != null && minecraft.player != null && ++idle > 40) {
            built = true;
            MinecraftServer server = minecraft.getSingleplayerServer();
            server.execute(() -> {
                ServerPlayer player = server.getPlayerList().getPlayers().getFirst();
                if (NIGHT) {
                    NightRange.build(player);
                } else {
                    build(player);
                }
            });
            idle = 0;
        } else if (built && ++wait == 200) {
            // those that were there before spawning was turned off
            MinecraftServer server = minecraft.getSingleplayerServer();
            server.execute(() -> server.getPlayerList().getPlayers().forEach(player -> run(player, "kill @e[type=slime]")));
        } else if (built && System.getenv("OA_PLAY").equals("nightshot") && minecraft.player != null) {
            NightRange.shoot(minecraft);
        } else if (built && System.getenv("OA_PLAY").equals("shot") && minecraft.player != null && ++idle % 60 == 0) {
            if (idle > 180) {
                minecraft.stop();
                return;
            }
            net.minecraft.client.Screenshot.grab(minecraft.gameDirectory, "play_" + idle + ".png", minecraft.gameRenderer.mainRenderTarget(), 1, message -> {
            });
            minecraft.player.setYRot(idle == 60 ? 180 : 0);
        }
    }

    private static void run(ServerPlayer player, String command) {
        MinecraftServer server = player.level().getServer();
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), command);
    }

    private static void build(ServerPlayer player) {
        ServerLevel level = player.level();
        int g = level.getHeight(Heightmap.Types.MOTION_BLOCKING, 0, 0);
        for (String rule : new String[] {"spawn_mobs", "advance_time", "advance_weather"}) {
            run(player, "gamerule minecraft:" + rule + " false");
        }
        run(player, "time set noon");
        run(player, "weather clear");
        run(player, "kill @e[type=slime]");
        run(player, "fill -9 " + (g - 1) + " -7 9 " + (g - 1) + " 6 minecraft:smooth_stone");
        run(player, "fill -9 " + g + " 6 9 " + g + " 6 minecraft:spruce_slab[type=top]");
        run(player, "fill -9 " + g + " 110 9 " + (g + 8) + " 112 minecraft:packed_mud");
        for (int far : new int[] {15, 30, 60, 100}) {
            run(player, "fill -9 " + (g - 1) + " " + far + " 9 " + (g - 1) + " " + far + " minecraft:white_concrete");
            run(player, "setblock -9 " + g + " " + far + " minecraft:oak_sign[rotation=8]{front_text:{messages:[\"\",\"" + far + " m\",\"\",\"\"]}}");
            for (int i = 0; i < 3; i++) {
                run(player, "summon husk " + (i * 5 - 4.5) + " " + g + " " + (far + .5) + " {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f]"
                        + (i == 2 ? ",equipment:{chest:{id:\"minecraft:iron_chestplate\",count:1},legs:{id:\"minecraft:iron_leggings\",count:1}}" : "") + "}");
            }
        }
        BlockPos bench = new BlockPos(3, g, -4);
        level.setBlockAndUpdate(bench, ModContent.BENCH.defaultBlockState());
        ModContent.BENCH.setPlacedBy(level, bench, level.getBlockState(bench), player, ItemStack.EMPTY);
        ItemStack worn = GunItem.loaded(GunParts.builds().get("zk47"));
        GunItem.setState(worn, GunItem.state(worn).withWear(.5F));
        ((GunsmithWorkbenchBlockEntity) level.getBlockEntity(bench)).container().setItem(0, worn);

        List<ItemStack> guns = new ArrayList<>();
        List<ItemStack> parts = new ArrayList<>();
        List<ItemStack> magazines = new ArrayList<>();
        List<ItemStack> ammo = new ArrayList<>();
        GunParts.builds().values().forEach(build -> guns.add(GunItem.loaded(build)));
        GunParts.all().values().forEach(part -> {
            if (part.capacity() > 0) {
                for (int i = 0; i < 3; i++) {
                    magazines.add(Rounds.full(part.id(), Rounds.plain(part.caliber())));
                }
            } else {
                parts.add(Rounds.stack(part.id(), 1));
            }
        });
        com.itmecasey.oa.gun.Round.all().keySet().forEach(id -> {
            ammo.add(Rounds.stack(id, 64));
        });
        List<ItemStack> boxes = new ArrayList<>();
        com.itmecasey.oa.gun.Round.builtIn().keySet().forEach(id -> boxes.add(new ItemStack(ModContent.items().get(com.itmecasey.oa.gun.Round.box(id)))));
        boxes.add(new ItemStack(ModContent.items().get("ammo_box")));
        ammo.add(new ItemStack(ModContent.items().get("cleaning_kit"), 8));
        List<ItemStack> materials = new ArrayList<>();
        for (String item : new String[] {"iron_ingot", "copper_ingot", "gold_ingot", "gunpowder", "redstone", "glass_pane", "amethyst_shard", "glowstone_dust", "flint", "iron_nugget", "oak_planks", "white_wool",
                "dried_kelp", "black_dye", "cooked_beef", "husk_spawn_egg"}) {
            materials.add(Rounds.stack("minecraft:" + item, 64));
        }
        int front = chests(level, new BlockPos(-8, g, -5), guns);
        front = chests(level, new BlockPos(front, g, -5), ammo);
        chests(level, new BlockPos(front, g, -5), boxes);
        chests(level, new BlockPos(8, g, -5), materials);
        chests(level, new BlockPos(chests(level, new BlockPos(-8, g, -7), parts), g, -7), magazines);
        GunPart magazine = GunParts.all().get("oa:iw4_magazine");
        player.getInventory().setItem(0, GunItem.loaded(GunParts.builds().get("iw4")));
        player.getInventory().setItem(1, GunItem.loaded(GunParts.builds().get("m9c")));
        for (int i = 2; i < 5; i++) {
            player.getInventory().setItem(i, Rounds.full(magazine.id(), Rounds.plain(magazine.caliber())));
        }
        com.itmecasey.oa.item.Carry.set(player, com.itmecasey.oa.item.Carry.RIG, new ItemStack(ModContent.items().get("assault_rig")));
        com.itmecasey.oa.item.Carry.set(player, com.itmecasey.oa.item.Carry.BACK, new ItemStack(ModContent.items().get("assault_pack")));
        List<ItemStack> gear = new ArrayList<>();
        GunParts.armor().values().forEach(tree -> gear.add(com.itmecasey.oa.item.ArmorItem.stack(tree)));
        ModContent.items().values().stream().filter(item -> item instanceof com.itmecasey.oa.item.CarryItem || item instanceof com.itmecasey.oa.item.GrenadeItem
                || item instanceof com.itmecasey.oa.item.MeleeItem || item instanceof com.itmecasey.oa.item.ClothingItem).forEach(item -> gear.add(new ItemStack(item)));
        chests(level, new BlockPos(-8, g, -9), gear);
        run(player, "setworldspawn 0 " + g + " 2");
        run(player, "spawnpoint @a 0 " + g + " 2");
        run(player, "tp @a 0.5 " + g + " 2.5 0 0");
        System.out.println("OA-PLAY ready");
    }

    /** A row of chests with room for all of it. Returns the x of the next one. */
    private static int chests(ServerLevel level, BlockPos pos, List<ItemStack> items) {
        int x = pos.getX();
        for (int from = 0; from < items.size(); from += 27, x += 2) {
            chest(level, new BlockPos(x, pos.getY(), pos.getZ()), items.subList(from, items.size()));
        }
        return x;
    }

    private static void chest(ServerLevel level, BlockPos pos, List<ItemStack> items) {
        level.setBlockAndUpdate(pos, net.minecraft.world.level.block.Blocks.CHEST.defaultBlockState().setValue(net.minecraft.world.level.block.ChestBlock.FACING, Direction.SOUTH));
        if (level.getBlockEntity(pos) instanceof ChestBlockEntity chest) {
            for (int i = 0; i < Math.min(27, items.size()); i++) {
                chest.setItem(i, items.get(i));
            }
        }
    }
}
