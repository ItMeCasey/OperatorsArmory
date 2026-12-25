package com.itmecasey.oa.neoforge.dev;

import java.awt.image.BufferedImage;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import javax.imageio.ImageIO;
import net.minecraft.SharedConstants;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.client.multiplayer.resolver.ServerAddress;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.PackType;

/** Development-only. Turns on a pink resource pack, joins the server at OA_TOUR_PORT, says which packs are loaded whenever that changes, leaves and quits. */
final class PackTour {
    static final boolean WANTED = "packs".equals(System.getenv("OA_TOUR"));
    private static final String PACK = "oa_pink";
    /** Ticks in the world: time for the script that runs this to change the server's setting. */
    private static final int STAY = 800;

    private static int stage;
    private static int idle;
    private static List<String> last = List.of();

    private PackTour() {
    }

    static void tick(Minecraft minecraft) {
        if (minecraft.gui.overlay() != null) {
            return;
        }
        idle++;
        say(minecraft);
        if (stage == 0 && minecraft.gui.screen() != null && idle > 20) {
            choose(minecraft);
            next();
        } else if (stage == 1 && idle % 20 == 0 && up()) {
            String address = "127.0.0.1:" + System.getenv("OA_TOUR_PORT");
            ConnectScreen.startConnecting(new TitleScreen(), minecraft, ServerAddress.parseString(address), new ServerData("test", address, ServerData.Type.OTHER), false, null);
            next();
        } else if (stage == 2 && minecraft.level != null && minecraft.player != null) {
            System.out.println("OA-TOUR joined");
            next();
        } else if (stage == 3 && idle > STAY) {
            minecraft.disconnectFromWorld(ClientLevel.DEFAULT_QUIT_MESSAGE);
            System.out.println("OA-TOUR left");
            next();
        } else if (stage == 4 && idle > 100) {
            next();
            System.out.println("OA-TOUR done");
            minecraft.stop();
        }
        if (stage == 3 && idle == 60) {
            minecraft.player.setXRot(40);
        }
        if (stage == 3 && idle > 0 && idle % 200 == 0) {
            String name = "oa_packs_" + idle + (last.contains("file/" + PACK) ? "_loaded" : "_blocked") + ".png";
            Screenshot.grab(minecraft.gameDirectory, name, minecraft.gameRenderer.mainRenderTarget(), 1, message -> {
            });
        }
    }

    /** True once the server takes connections; it starts at the same time as this client. */
    private static boolean up() {
        try (java.net.Socket socket = new java.net.Socket()) {
            socket.connect(new java.net.InetSocketAddress("127.0.0.1", Integer.parseInt(System.getenv("OA_TOUR_PORT"))), 200);
            return true;
        } catch (IOException e) {
            return false;
        }
    }

    private static void next() {
        stage++;
        idle = 0;
    }

    private static void say(Minecraft minecraft) {
        List<String> now = minecraft.getResourceManager().listPacks().map(PackResources::packId).toList();
        if (!now.equals(last)) {
            last = now;
            System.out.println("OA-TOUR stage " + stage + " pink " + (now.contains("file/" + PACK) ? "LOADED" : "not loaded") + ", still chosen " + minecraft.options.resourcePacks + ", all " + now);
        }
    }

    private static void choose(Minecraft minecraft) {
        minecraft.options.pauseOnLostFocus = false;
        Path folder = minecraft.getResourcePackDirectory().resolve(PACK);
        try {
            Path textures = Files.createDirectories(folder.resolve("assets/minecraft/textures/block"));
            int format = SharedConstants.getCurrentVersion().packVersion(PackType.CLIENT_RESOURCES).major();
            Files.writeString(folder.resolve("pack.mcmeta"), "{\"pack\":{\"description\":\"pink\",\"min_format\":" + format + ",\"max_format\":" + format + "}}");
            BufferedImage pink = new BufferedImage(16, 16, BufferedImage.TYPE_INT_RGB);
            for (int i = 0; i < 256; i++) {
                pink.setRGB(i % 16, i / 16, 0xFF40C0);
            }
            for (String block : new String[] {"stone", "dirt", "sand", "grass_block_side", "grass_block_top", "smooth_stone"}) {
                ImageIO.write(pink, "png", textures.resolve(block + ".png").toFile());
            }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        minecraft.getResourcePackRepository().reload();
        System.out.println("OA-TOUR pack chosen " + minecraft.getResourcePackRepository().addPack("file/" + PACK));
        minecraft.options.updateResourcePacks(minecraft.getResourcePackRepository());
    }
}
