package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.BarelyCoreClient;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.OperatorsArmory;
import com.itmecasey.oa.bench.FieldStripPayload;
import com.itmecasey.oa.bench.GearMenu;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.fire.GearPayload;
import com.itmecasey.oa.fire.InputPayload.Act;
import com.itmecasey.oa.guide.GuideBookItem;
import com.mojang.blaze3d.platform.InputConstants;
import java.util.function.Consumer;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;

/** The client half of {@link com.itmecasey.oa.OperatorsArmory}. */
public final class OaClient {
    // core-bypass: the category of the keys that BarelyCoreClient.keyMapping takes; each loader registers it
    public static final KeyMapping.Category KEYS = new KeyMapping.Category(Ids.id("main"));

    // core-bypass: the keys that BarelyCoreClient.keyMapping takes
    /** Tab, which is also the game's player list: the list stays away while the two share a key. */
    // core-bypass: the key that BarelyCoreClient.keyMapping takes
    public static final KeyMapping GEAR = new KeyMapping("key.oa.gear", InputConstants.KEY_TAB, KEYS);
    // core-bypass: the keys that BarelyCoreClient.keyMapping takes
    static final KeyMapping LEAN_LEFT = new KeyMapping("key.oa.lean_left", InputConstants.KEY_COMMA, KEYS);
    // core-bypass: the keys that BarelyCoreClient.keyMapping takes
    static final KeyMapping LEAN_RIGHT = new KeyMapping("key.oa.lean_right", InputConstants.KEY_PERIOD, KEYS);
    // core-bypass: the keys that BarelyCoreClient.keyMapping takes
    static final KeyMapping CROUCH = new KeyMapping("key.oa.crouch", InputConstants.KEY_C, KEYS);
    // core-bypass: the keys that BarelyCoreClient.keyMapping takes
    static final KeyMapping PRONE = new KeyMapping("key.oa.prone", InputConstants.KEY_Z, KEYS);
    // core-bypass: the keys that BarelyCoreClient.keyMapping takes
    static final KeyMapping WALK_SLOW = new KeyMapping("key.oa.walk_slow", InputConstants.KEY_X, KEYS);

    private OaClient() {
    }

    public static void init() {
        OaConfig.registerClient();
        BarelyCoreClient.configScreen(ModInfo.ID);
        BarelyCoreClient.screen(GunsmithMenu.TYPE, GunsmithScreen::new);
        BarelyCoreClient.screen(GearMenu.TYPE, GearScreen::new);
        BarelyCoreClient.blockEntityRenderer(ModContent::benchType, context -> new WorkbenchRenderer());
        BarelyCoreClient.blockEntityRenderer(ModContent::targetType, context -> new TargetRenderer(context.font()));
        BarelyCoreClient.entityRenderer(ModContent::grenadeType, ThrownGrenadeRenderer::new);
        key("reload", InputConstants.KEY_R, minecraft -> GunHands.act(minecraft.hasShiftDown() ? Act.RACK : Act.RELOAD));
        key("fire_mode", InputConstants.KEY_V, minecraft -> GunHands.act(Act.MODE));
        key("lamp", InputConstants.KEY_H, minecraft -> GunHands.act(Act.LAMP));
        key("strike", InputConstants.KEY_G, minecraft -> GunHands.act(Act.STRIKE));
        key("zero_up", InputConstants.KEY_UP, minecraft -> GunHands.act(Act.ZERO_UP));
        key("zero_down", InputConstants.KEY_DOWN, minecraft -> GunHands.act(Act.ZERO_DOWN));
        key("windage_left", InputConstants.KEY_LEFT, minecraft -> GunHands.act(Act.WIND_LEFT));
        key("windage_right", InputConstants.KEY_RIGHT, minecraft -> GunHands.act(Act.WIND_RIGHT));
        OperatorsArmory.ON_WIND = wind -> Night.wind(wind.x(), wind.z());
        key("field_strip", InputConstants.KEY_B, minecraft -> BarelyCorePayloads.sendToServer(FieldStripPayload.INSTANCE));
        key("check", InputConstants.KEY_Y, minecraft -> GunHands.check());
        key("inspect", InputConstants.KEY_L, minecraft -> GunHands.inspect());
        key("grenade", InputConstants.KEY_K, minecraft -> Quick.press(minecraft, Quick::isGrenade));
        key("melee", InputConstants.KEY_LALT, minecraft -> Quick.press(minecraft, Quick::isMelee));
        BarelyCoreClient.keyMapping(CROUCH, minecraft -> Body.toggleStance(com.itmecasey.oa.gun.Stance.CROUCH));
        BarelyCoreClient.keyMapping(PRONE, minecraft -> Body.toggleStance(com.itmecasey.oa.gun.Stance.PRONE));
        BarelyCoreClient.keyMapping(WALK_SLOW, minecraft -> Body.toggleSlowWalk());
        BarelyCoreClient.keyMapping(LEAN_LEFT, minecraft -> {
        });
        BarelyCoreClient.keyMapping(LEAN_RIGHT, minecraft -> {
        });
        BarelyCoreClient.keyMapping(GEAR, minecraft -> BarelyCorePayloads.sendToServer(new GearPayload(GearPayload.OPEN)));
        key("goggles", InputConstants.KEY_N, minecraft -> BarelyCorePayloads.sendToServer(new GearPayload(GearPayload.GOGGLES)));
        key("headlamp", InputConstants.KEY_J, minecraft -> BarelyCorePayloads.sendToServer(new GearPayload(GearPayload.HEADLAMP)));
        BarelyCoreClient.tick(GunHands::tick);
        BarelyCoreClient.tick(Body::tick);
        BarelyCoreClient.tick(Quick::tick);
        BarelyCoreClient.clientLeave(Body::reset);
        BarelyCoreClient.clientLeave(Quick::reset);
        BarelyCoreClient.hudLayer(Ids.id("stamina"), Body::draw);
        OperatorsArmory.ON_LEAN = Body::lean;
        OperatorsArmory.ON_STANCE = Body::stance;
        OperatorsArmory.ON_STAMINA = Body::stamina;
        OperatorsArmory.ON_NEAR_MISS = miss -> Senses.nearMiss(miss.closeness(), miss.x(), miss.y(), miss.z());
        BarelyCoreClient.tick(Senses::tick);
        BarelyCoreClient.clientLeave(Senses::reset);
        BarelyCoreClient.hudLayer(Ids.id("edges"), Senses::draw);
        BarelyCoreClient.tick(GrenadeHands::tick);
        BarelyCoreClient.tick(MeleeHands::tick);
        BarelyCoreClient.tick(Dazzle::tick);
        BarelyCoreClient.clientLeave(GunHands::reset);
        BarelyCoreClient.clientLeave(GrenadeHands::reset);
        BarelyCoreClient.clientLeave(MeleeHands::reset);
        BarelyCoreClient.clientLeave(Dazzle::reset);
        BarelyCoreClient.tick(PackBlock::tick);
        BarelyCoreClient.tick(Cases::tick);
        BarelyCoreClient.tick(Lamps::tick);
        BarelyCoreClient.clientLeave(Cases::clear);
        BarelyCoreClient.hudLayer(Ids.id("tubes"), Night::draw);
        BarelyCoreClient.hudLayer(Ids.id("gun"), GunHud::draw);
        BarelyCoreClient.hudLayer(Ids.id("flash"), Dazzle::draw);
        OperatorsArmory.ON_SHOT = GunHands::shot;
        OperatorsArmory.ON_FLASH = Dazzle::hit;
        OperatorsArmory.ON_ACTION = GunHands::action;
        OperatorsArmory.ON_CASE = Cases::add;
        GuideBookItem.opener = () -> Minecraft.getInstance().gui.setScreen(new GuideScreen());
    }

    private static void key(String name, int code, Consumer<Minecraft> press) {
        // core-bypass: the key that BarelyCoreClient.keyMapping takes
        BarelyCoreClient.keyMapping(new KeyMapping("key.oa." + name, code, KEYS), press);
    }

    /** Operator's Theater's own answer, asked by name since it may not be there. */
    private static final java.lang.invoke.MethodHandle RAID = raidHandle();

    private static java.lang.invoke.MethodHandle raidHandle() {
        try {
            return java.lang.invoke.MethodHandles.publicLookup().findStatic(Class.forName("com.itmecasey.ot.RaidWorld"), "current",
                    java.lang.invoke.MethodType.methodType(boolean.class));
        } catch (ReflectiveOperationException e) {
            return null;
        }
    }

    private static boolean raidWorld() {
        try {
            return RAID != null && (boolean) RAID.invokeExact();
        } catch (Throwable e) {
            return false;
        }
    }

    /** Operator's Theater's RaidInteract.actions field, inspected by reflection so we yield scroll when 2+ options are open. */
    private static final java.lang.reflect.Field RAID_INTERACT_ACTIONS = raidInteractActionsField();

    private static java.lang.reflect.Field raidInteractActionsField() {
        try {
            var field = Class.forName("com.itmecasey.ot.client.RaidInteract").getDeclaredField("actions");
            field.setAccessible(true);
            return field;
        } catch (ReflectiveOperationException e) {
            return null;
        }
    }

    static boolean raidInteractMenuOpen() {
        if (RAID_INTERACT_ACTIONS == null) {
            return false;
        }
        try {
            var list = RAID_INTERACT_ACTIONS.get(null);
            return list instanceof java.util.List<?> actions && actions.size() >= 2;
        } catch (Throwable e) {
            return false;
        }
    }

    /** True when the player is in a Raid world or Carry-locked mode (creative excluded). */
    public static boolean raidMode() {
        var player = net.minecraft.client.Minecraft.getInstance().player;
        return player != null && !player.hasInfiniteMaterials() && (raidWorld() || com.itmecasey.oa.item.Carry.locked(player));
    }

    /** Opens Worn Gear in place of the inventory, in a Raid world or where players have none. */
    public static boolean gearForInventory() {
        var player = net.minecraft.client.Minecraft.getInstance().player;
        // creative keeps its own inventory
        if (player == null || player.hasInfiniteMaterials() || !com.itmecasey.oa.item.Carry.locked(player) && !raidWorld()) {
            return false;
        }
        BarelyCorePayloads.sendToServer(new GearPayload(GearPayload.OPEN));
        return true;
    }
}
