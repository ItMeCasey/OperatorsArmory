package com.itmecasey.oa.neoforge.dev;

import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.minecraft.world.InteractionHand;
import java.util.Map;
import java.util.LinkedHashMap;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.fire.ThrownGrenade;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.item.Wardrobe;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.levelgen.Heightmap;

/** Development-only: a range at midnight with a dark room, where everything for seeing and fighting at night stands on show and is carried. */
final class NightRange {
    private static int ticks;
    private static int g;

    private NightRange() {
    }

    private static void run(ServerPlayer player, String command) {
        MinecraftServer server = player.level().getServer();
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), command);
    }

    private static ItemStack item(String name) {
        return new ItemStack(ModContent.items().get(name));
    }

    private static ItemStack item(String name, int count) {
        return new ItemStack(ModContent.items().get(name), count);
    }

    private static ItemStack gun(String sample, boolean lamp) {
        ItemStack gun = GunItem.loaded(GunParts.builds().get(sample));
        GunState s = GunItem.state(gun);
        GunItem.setState(gun, new GunState(s.rounds(), s.chamber(), s.jam(), s.heat(), s.heatAt(), s.wear(), s.mode(), lamp, s.spent()));
        return gun;
    }

    /** A worn piece with its goggles down or its headlamp on. */
    private static ItemStack worn(String sample) {
        ItemStack piece = ArmorItem.stack(GunParts.armor().get(sample));
        piece.set(sample.startsWith("lamp") ? ModContent.HEADLAMP : ModContent.GOGGLES, true);
        return piece;
    }

    static void build(ServerPlayer player) {
        ServerLevel level = player.level();
        g = level.getHeight(Heightmap.Types.MOTION_BLOCKING, 0, 0);
        for (String rule : new String[] {"spawn_mobs", "advance_time", "advance_weather"}) {
            run(player, "gamerule minecraft:" + rule + " false");
        }
        run(player, "time set midnight");
        run(player, "weather clear");
        run(player, "kill @e[type=slime]");
        run(player, "fill -20 " + (g - 1) + " -50 20 " + (g - 1) + " 20 minecraft:smooth_stone");
        run(player, "fill -20 " + (g - 1) + " 21 20 " + (g - 1) + " 95 minecraft:coarse_dirt");
        for (int far : new int[] {10, 25, 50, 90}) {
            sign(player, -7, far, far + " m", "", 8);
            for (int i = 0; i < 3; i++) {
                run(player, "summon husk " + (i * 3 - 2.5) + " " + g + " " + (far + .5) + " {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f]}");
            }
        }
        // cover to see light stop at
        run(player, "fill 5 " + g + " 16 7 " + (g + 2) + " 16 minecraft:spruce_planks");
        run(player, "fill -12 " + g + " 30 -9 " + (g + 1) + " 30 minecraft:bricks");
        // three lanes with walls between, to hold white light, infrared and the dark side by side
        for (int wall : new int[] {-12, -5, 5, 12}) {
            run(player, "fill " + wall + " " + g + " 8 " + wall + " " + (g + 3) + " 60 minecraft:black_concrete");
        }
        sign(player, -9, 8, "Lane 1", "white light", 8);
        sign(player, -1, 8, "Lane 2", "infrared", 8);
        sign(player, 8, 8, "Lane 3", "dark", 8);
        for (int far : new int[] {15, 35}) {
            for (int x : new int[] {-9, 8}) {
                run(player, "summon husk " + (x + .5) + " " + g + " " + (far + .5) + " {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f]}");
            }
        }
        // the dark room, its door toward the start
        run(player, "fill 9 " + (g - 1) + " 0 19 " + (g + 4) + " 10 minecraft:stone_bricks hollow");
        run(player, "fill 9 " + g + " 4 9 " + (g + 1) + " 5 minecraft:air");
        run(player, "fill 14 " + g + " 1 14 " + (g + 2) + " 6 minecraft:spruce_planks");
        run(player, "fill 16 " + g + " 8 17 " + g + " 9 minecraft:barrel");
        sign(player, 8, 3, "Dark room", "", 4);

        gallery(player);

        // husks that wear and hold things, so lamps, beams and strobes can be seen from outside; they stand and do nothing
        enemy(player, "minecraft:husk", -4.5, 18, worn("strobe_helmet"), gun("iw4_night", true));
        enemy(player, "minecraft:husk", 3.5, 22, worn("patch_helmet"), gun("iw4_night", true));
        enemy(player, "minecraft:husk", -2.5, 35, worn("lamp_helmet"), gun("iw4_white", true));
        Mob hidden = enemy(player, "minecraft:husk", 6.5, 28, worn("head_strap_thermal_goggle"), gun("iw4_white", false));
        Wardrobe.set(hidden, Wardrobe.SLOTS.indexOf(GunPart.Slot.TOP), item("thermal_poncho"));
        enemy(player, "minecraft:husk", 17.5, 3, worn("head_strap_nvg_monocular"), gun("iw4_night", true));
        ThrownGrenade flare = new ThrownGrenade(level, player, item("grenade_road_flare"));
        flare.setPos(8.5, g + .5, 40.5);
        level.addFreshEntity(flare);

        run(player, "setworldspawn 0 " + g + " 0");
        run(player, "spawnpoint @a 0 " + g + " 0");
        run(player, "tp @a 0.5 " + g + " -0.5 180 5");
        System.out.println("OA-PLAY ready");
    }

    private static Mob enemy(ServerPlayer player, String type, double x, int z, ItemStack head, ItemStack gun) {
        ServerLevel level = player.level();
        EntityType<?> kind = BuiltInRegistries.ENTITY_TYPE.getOptional(Identifier.parse(type)).orElse(EntityTypes.HUSK);
        Mob mob = (Mob) kind.create(level, EntitySpawnReason.COMMAND);
        mob.snapTo(x, g, z + .5, 180, 0);
        mob.setYHeadRot(180);
        mob.setNoAi(true);
        mob.setPersistenceRequired();
        mob.setItemSlot(EquipmentSlot.HEAD, head);
        mob.setItemSlot(EquipmentSlot.MAINHAND, gun);
        level.addFreshEntity(mob);
        return mob;
    }

    private static void sign(ServerPlayer player, int x, int z, String first, String second, int rotation) {
        run(player, "setblock " + x + " " + g + " " + z + " minecraft:oak_sign[rotation=" + rotation + "]{front_text:{has_glowing_text:1b,color:\"white\",messages:[\"\",\"" + first + "\",\"" + second + "\",\"\"]}}");
    }

    /** What a stand gives, by the entity that is clicked. */
    private static final Map<java.util.UUID, ItemStack> STANDS = new LinkedHashMap<>();

    private static PartTree tree(String part, Object... mounts) {
        Map<String, PartTree> on = new LinkedHashMap<>();
        for (int i = 0; i < mounts.length; i += 2) {
            on.put((String) mounts[i], mounts[i + 1] instanceof PartTree made ? made : new PartTree("oa:" + mounts[i + 1], Map.of()));
        }
        return new PartTree("oa:" + part, on);
    }

    private static ItemStack head(PartTree tree) {
        ItemStack piece = ArmorItem.stack(tree);
        piece.set(ModContent.GOGGLES, true);
        return piece;
    }

    /** A rifle with an optic on top and a device on the side of its quad rail. */
    private static ItemStack rifle(String optic, String device) {
        PartTree base = GunParts.builds().get("iw4_white");
        PartTree upper = base.parts().get("upper");
        Map<String, PartTree> rail = new LinkedHashMap<>();
        if (device != null) {
            rail.put("right@3", new PartTree("oa:" + device, Map.of()));
        }
        Map<String, PartTree> up = new LinkedHashMap<>(upper.parts());
        up.put("handguard", new PartTree(upper.parts().get("handguard").part(), rail));
        up.put("top@4", new PartTree("oa:" + optic, Map.of()));
        Map<String, PartTree> all = new LinkedHashMap<>(base.parts());
        all.put("upper", new PartTree(upper.part(), up));
        return loaded(new PartTree(base.part(), all));
    }

    private static ItemStack pistol(String device) {
        PartTree base = GunParts.builds().get("m9c");
        Map<String, PartTree> all = new LinkedHashMap<>(base.parts());
        all.put("under@1", new PartTree("oa:" + device, Map.of()));
        return loaded(new PartTree(base.part(), all));
    }

    private static ItemStack loaded(PartTree tree) {
        ItemStack gun = GunItem.loaded(tree);
        GunState s = GunItem.state(gun);
        GunItem.setState(gun, new GunState(s.rounds(), s.chamber(), s.jam(), s.heat(), s.heatAt(), s.wear(), s.mode(), true, s.spent()));
        return gun;
    }

    /** Everything that lights, marks or sees in the dark, each with its name. The order is the order of the hotbar and the inventory. */
    private static Map<String, ItemStack> everything() {
        Map<String, ItemStack> all = new LinkedHashMap<>();
        all.put("Rifle: white flashlight", rifle("holo_sight", "weapon_light"));
        all.put("Rifle: IR flashlight", rifle("holo_sight", "weapon_light_ir"));
        all.put("Rifle: IR laser", rifle("holo_sight", "laser_ir"));
        all.put("Rifle: thermal scope", rifle("thermal_scope", null));
        all.put("Rifle: thermal clip-on", rifle("thermal_clip", "laser_ir"));
        all.put("Rifle: night clip-on", rifle("night_clip", "laser_ir"));
        all.put("Flare gun", item("flare_gun"));
        all.put("Rangefinder", item("rangefinder"));
        all.put("Parachute flares", item("grenade_parachute_flare", 16));
        all.put("Road flares", item("grenade_road_flare", 16));
        all.put("IR flares", item("grenade_ir_flare", 16));
        for (String[] laser : new String[][] {{"", "red"}, {"_green", "green"}, {"_blue", "blue"}, {"_cyan", "cyan"}, {"_yellow", "yellow"}, {"_purple", "purple"}}) {
            all.put("Rifle: " + laser[1] + " laser", rifle("holo_sight", "laser" + laser[0]));
        }
        all.put("Pistol: flashlight", pistol("pistol_light"));
        all.put("Pistol: light and red laser", pistol("pistol_combo"));
        for (String[] laser : new String[][] {{"", "red"}, {"_green", "green"}, {"_blue", "blue"}, {"_cyan", "cyan"}, {"_yellow", "yellow"}, {"_purple", "purple"}, {"_ir", "IR"}}) {
            all.put("Pistol: " + laser[1] + " laser", pistol("pistol_laser" + laser[0]));
        }
        all.put("Goggles: one tube", head(tree("head_strap", "mount", "nvg_monocular")));
        all.put("Goggles: two tubes", head(tree("head_strap", "mount", "night_vision")));
        all.put("Goggles: four tubes", head(tree("head_strap", "mount", "nvg_quad")));
        all.put("Goggles: thermal", head(tree("head_strap", "mount", "thermal_goggle")));
        all.put("Goggles: fused", head(tree("head_strap", "mount", "fused_goggles")));
        all.put("Goggles: enhanced", head(tree("head_strap", "mount", "envg_goggles")));
        all.put("Helmet: headlamp", head(tree("ballistic_helmet", "lamp", "headlamp")));
        all.put("Helmet: IR strobe", head(tree("ballistic_helmet", "mount", "night_vision", "lamp", "ir_strobe")));
        all.put("Helmet: IR patch", head(tree("ballistic_helmet", "mount", "night_vision", "lamp", "ir_patch")));
        all.put("Helmet: ear protection", head(tree("ballistic_helmet", "mount", "night_vision", "ears", "ear_protection")));
        all.put("Helmet: visor", head(tree("ballistic_helmet", "visor", "visor")));
        all.put("Helmet: face shield", head(tree("heavy_helmet", "visor", "face_shield", "lamp", "headlamp")));
        all.put("Helmet: ballistic mask", head(tree("bastion_helmet", "visor", "ballistic_mask")));
        all.put("Gas mask", item("gas_mask"));
        all.put("Balaclava", item("balaclava"));
        all.put("Shemagh", item("shemagh"));
        all.put("Ballistic glasses", item("ballistic_glasses"));
        all.put("Ballistic goggles", item("ballistic_goggles"));
        all.put("Thermal poncho", item("thermal_poncho"));
        all.put("Bare head", ItemStack.EMPTY);
        return all;
    }

    /** An aisle north of the start with two shelves on each side: everything within reach, its name under it, a right click takes or puts on a copy. */
    private static void gallery(ServerPlayer player) {
        ServerLevel level = player.level();
        Map<String, ItemStack> all = everything();
        int along = (all.size() + 3) / 4;
        int end = -3 - along * 2;
        for (int side : new int[] {-4, 4}) {
            run(player, "fill " + side + " " + g + " " + end + " " + side + " " + (g + 3) + " -2 minecraft:gray_concrete");
        }
        int at = 0;
        for (Map.Entry<String, ItemStack> entry : all.entrySet()) {
            // down the left wall and then the right, the lower shelf before the upper
            int bay = at / 2;
            boolean left = bay < along;
            double x = left ? -2.6 : 3.6;
            double z = -3.5 - bay % along * 2;
            double y = g + (at % 2 == 0 ? .85 : 2.15);
            ItemStack stack = entry.getValue();
            if (!stack.isEmpty()) {
                // armor is modeled large
                String size = stack.getItem() instanceof ArmorItem ? "0.75f" : "1.2f";
                var display = EntityTypes.ITEM_DISPLAY.create(level, EntitySpawnReason.COMMAND);
                display.snapTo(x, y, z, 0, 0);
                display.getSlot(0).set(stack.copy());
                level.addFreshEntity(display);
                run(player, "data merge entity " + display.getStringUUID() + " {item_display:\"fixed\",brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0.7071f,0f,0.7071f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[" + size + "," + size + "," + size + "]}}");
            }
            run(player, "summon text_display " + x + " " + (y - .62) + " " + z + " {text:\"" + entry.getKey().replace(": ", ":\\n") + "\",billboard:\"vertical\",brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,0.7f,0.7f]}}");
            var click = EntityTypes.INTERACTION.create(level, EntitySpawnReason.COMMAND);
            click.snapTo(x, y - .65, z, 0, 0);
            level.addFreshEntity(click);
            run(player, "data merge entity " + click.getStringUUID() + " {width:1.0f,height:1.2f,response:1b}");
            STANDS.put(click.getUUID(), stack);
            System.out.println("OA-SHOW stand: " + entry.getKey());
            at++;
        }
        player.setItemSlot(EquipmentSlot.HEAD, worn("head_strap_nvg_quad"));
        Carry.set(player, Carry.RIG, item("assault_rig"));
        Carry.set(player, Carry.BACK, item("field_rucksack"));
        give(player, all);
        GunPart magazine = GunParts.all().get("oa:iw4_magazine");
        for (int i = 0; i < 6; i++) {
            Carry.stow(player, Rounds.full(magazine.id(), Rounds.plain(magazine.caliber())));
        }
        listen();
    }

    /** One of everything: the hotbar first, then the inventory, then the backpack. */
    private static void give(ServerPlayer player, Map<String, ItemStack> all) {
        int slot = 0;
        for (Map.Entry<String, ItemStack> entry : all.entrySet()) {
            ItemStack stack = entry.getValue().copy();
            if (stack.isEmpty()) {
                continue;
            }
            if (slot < 36) {
                player.getInventory().setItem(slot++, stack);
            } else if (!Carry.stow(player, stack)) {
                System.out.println("OA-SHOW not carried: " + entry.getKey());
            }
        }
    }

    private static boolean listening;

    private static void listen() {
        if (listening) {
            return;
        }
        listening = true;
        NeoForge.EVENT_BUS.addListener(PlayerInteractEvent.EntityInteract.class, event -> { // core-bypass: development only
            ItemStack stack = STANDS.get(event.getTarget().getUUID());
            if (stack != null && event.getHand() == InteractionHand.MAIN_HAND && event.getEntity() instanceof ServerPlayer player) {
                take(player, stack.copy());
            }
        });
    }

    private static void take(ServerPlayer player, ItemStack stack) {
        GunPart part = stack.isEmpty() ? null : GunParts.all().get(Rounds.id(stack));
        if (stack.isEmpty()) {
            player.setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY);
            for (int i = 0; i < Wardrobe.SLOTS.size(); i++) {
                Wardrobe.set(player, i, ItemStack.EMPTY);
            }
        } else if (stack.getItem() instanceof ArmorItem && GunParts.known(GunItem.tree(stack).part()).worn() == GunPart.Slot.HEAD) {
            player.setItemSlot(EquipmentSlot.HEAD, stack);
        } else if (stack.getItem() instanceof ClothingItem && part != null) {
            int place = Wardrobe.SLOTS.indexOf(part.worn());
            if (place >= 0) {
                Wardrobe.set(player, place, stack);
            }
        } else {
            player.getInventory().setItem(player.getInventory().getSelectedSlot(), stack);
        }
        System.out.println("OA-SHOW took " + (stack.isEmpty() ? "bare head" : Rounds.id(stack)));
    }

    /** With nightshot: a picture of each way of seeing, then quit. */
    static void shoot(Minecraft minecraft) {
        String[] views = {"stands_left", "stands_middle", "stands_right", "lanes", "quad", "off_white", "monocular", "thermal", "fused", "room", "rangefinder", "gasmask"};
        int step = ++ticks / 80;
        if (ticks % 80 == 1 && step < views.length) {
            MinecraftServer server = minecraft.getSingleplayerServer();
            server.execute(() -> pose(server.getPlayerList().getPlayers().getFirst(), views[step]));
            // the server's choice of slot does not reach the player's own game
            String view = views[step];
            minecraft.options.keyUse.setDown(false);
            minecraft.player.getInventory().setSelectedSlot(view.equals("rangefinder") ? 7 : view.startsWith("stands") ? 7 : view.equals("off_white") || view.equals("room") || view.equals("gasmask") || view.equals("lanes") ? 0 : 2);
        }
        if (views.length > step && views[step].equals("stands_middle") && ticks % 80 == 40) {
            // the right click itself, on the first stand ahead
            minecraft.level.getEntities((net.minecraft.world.entity.Entity) null, minecraft.player.getBoundingBox().inflate(6), e -> e instanceof net.minecraft.world.entity.Interaction).stream()
                    .min(java.util.Comparator.comparingDouble(e -> e.distanceToSqr(minecraft.player)))
                    .ifPresent(e -> minecraft.gameMode.interact(minecraft.player, e, new net.minecraft.world.phys.EntityHitResult(e), InteractionHand.MAIN_HAND));
        }
        if (views.length > step && views[step].equals("rangefinder") && ticks % 80 == 20) {
            minecraft.options.keyUse.setDown(true);
        }
        if (ticks % 80 == 75 && step < views.length) {
            Screenshot.grab(minecraft.gameDirectory, "night_" + views[step] + ".png", minecraft.gameRenderer.mainRenderTarget(), 1, message -> {
            });
        } else if (step >= views.length) {
            minecraft.stop();
        }
    }

    private static void pose(ServerPlayer player, String view) {
        ItemStack head = switch (view) {
            case "monocular" -> worn("head_strap_nvg_monocular");
            case "thermal" -> worn("head_strap_thermal_goggle");
            case "fused" -> worn("head_strap_fused_goggles");
            case "off_white", "room", "lanes", "stands_left", "stands_middle", "stands_right" -> ItemStack.EMPTY;
            case "rangefinder", "gasmask" -> ItemStack.EMPTY;
            default -> worn("head_strap_nvg_quad");
        };
        player.setItemSlot(EquipmentSlot.HEAD, head);
        if (view.equals("gasmask")) {
            Wardrobe.set(player, Wardrobe.SLOTS.indexOf(GunPart.Slot.FACE), item("gas_mask"));
        }
        run(player, "tp @a " + switch (view) {
            case "room" -> "10.5 " + g + " 4.5 -90 5";
            case "stands_left" -> "0.8 " + g + " -6.5 90 0";
            case "stands_middle" -> "-0.3 " + g + " -3.5 90 5";
            case "stands_right" -> "0.2 " + g + " -6.5 -90 0";
            case "lanes" -> "-8.5 " + g + " 6.5 0 4";
            default -> "0.5 " + g + " 6.5 0 4";
        });
    }
}
