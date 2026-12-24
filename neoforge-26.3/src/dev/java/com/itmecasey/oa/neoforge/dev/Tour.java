package com.itmecasey.oa.neoforge.dev;

import com.itmecasey.barelycore.api.client.BarelyCoreClient;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import java.io.IOException;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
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
        if (!loading) {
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
        minecraft.options.guiScale().set(scale);
        minecraft.resizeGui();
    }

    private static void plan() {
        List<String> names = new ArrayList<>(GunParts.builds().keySet());
        then(1, () -> {
            command("time set noon");
            command("weather clear");
            command("recipe give @s *");
            command("tp @s 0.5 " + g + " 0.5 0 0");
            command("fill -12 " + (g - 1) + " -4 12 " + (g - 1) + " 14 minecraft:smooth_stone");
            command("fill -12 " + g + " 9 12 " + (g + 9) + " 9 minecraft:light_gray_concrete");
        });
        List<ItemStack> all = new ArrayList<>();
        GunParts.builds().values().forEach(build -> all.add(GunItem.stack(build)));
        ModContent.items().values().forEach(item -> all.add(new ItemStack(item)));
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
        then(10, () -> {
            System.out.println("OA-TOUR done");
            Minecraft.getInstance().stop();
        });
    }
}
