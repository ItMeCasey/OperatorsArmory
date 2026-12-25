package com.itmecasey.oa;

import com.itmecasey.barelycore.api.config.BarelyCoreConfigs;
import java.util.function.Supplier;

public final class OaConfig {
    public static Supplier<Double> damage = () -> 1.0;
    public static Supplier<Double> headshot = () -> 2.0;
    public static Supplier<Boolean> drop = () -> true;
    public static Supplier<Boolean> drag = () -> true;
    public static Supplier<Boolean> through = () -> true;
    public static Supplier<Boolean> shatter = () -> true;
    public static Supplier<Double> recoil = () -> 1.0;
    public static Supplier<Boolean> heat = () -> true;
    public static Supplier<Boolean> wear = () -> true;
    public static Supplier<Boolean> jams = () -> true;
    public static Supplier<Boolean> weight = () -> true;
    public static Supplier<Boolean> stamina = () -> true;
    public static Supplier<Boolean> showRounds = () -> false;
    public static Supplier<Double> noise = () -> 1.0;
    public static Supplier<Boolean> fragile = () -> true;
    public static Supplier<Boolean> smokeHides = () -> true;
    public static Supplier<Boolean> crafting = () -> true;
    public static Supplier<Boolean> loot = () -> true;
    public static Supplier<Boolean> bookOnFirstJoin = () -> true;
    public static Supplier<Boolean> blockPacks = () -> false;
    public static Supplier<Boolean> lockInventory = () -> false;
    public static Supplier<Boolean> hud = () -> true;
    public static Supplier<Boolean> toggleAim = () -> false;
    public static Supplier<Boolean> darkFlash = () -> false;

    private OaConfig() {
    }

    public static void register() {
        BarelyCoreConfigs.Builder b = BarelyCoreConfigs.builder(ModInfo.ID, BarelyCoreConfigs.Side.SYNCED, "oa-common.toml");
        damage = b.comment("How much damage bullets and grenades do, as a factor.").define("damage", 1.0, 0.0, 100.0);
        headshot = b.comment("How many times more a hit to the head does.").define("headshot", 2.0, 1.0, 100.0);
        drop = b.comment("Bullets fall as they fly.").define("bulletDrop", true);
        drag = b.comment("Bullets lose speed and damage as they fly.").define("bulletDrag", true);
        through = b.comment("Bullets go through wood, leaves, wool, glass and thin metal when they are strong enough.").define("bulletsGoThrough", true);
        shatter = b.comment("Bullets break glass and other fragile blocks.").define("bulletsBreakFragileBlocks", true);
        recoil = b.comment("How far shots move the view, as a factor.").define("recoil", 1.0, 0.0, 10.0);
        heat = b.comment("Guns get hot. A hot gun is less accurate and can jam.").define("heat", true);
        wear = b.comment("Guns wear out as they are fired, and armor as it is hit.").define("wear", true);
        jams = b.comment("Worn and hot guns can jam.").define("jams", true);
        weight = b.comment("Heavy guns slow whoever holds them.").define("weight", true);
        stamina = b.comment("Sprinting and jumping tire the legs, aiming and heavy hits the arms.").define("stamina", true);
        showRounds = b.comment("Always show the rounds left. Off: only for a moment after a look at the magazine or a reload.").define("alwaysShowRounds", false);
        noise = b.comment("How far monsters hear a shot or a grenade, as a factor. 0 turns it off.").define("noise", 1.0, 0.0, 10.0);
        fragile = b.comment("Frag grenades break glass, plants and other fragile blocks.").define("grenadesBreakFragileBlocks", true);
        smokeHides = b.comment("Monsters cannot see through smoke.").define("smokeHides", true);
        crafting = b.comment("Guns, parts and ammunition can be made at the Gunsmith Workbench.").define("crafting", true);
        loot = b.comment("Guns, parts and ammunition are found in chests.").define("chestLoot", true);
        bookOnFirstJoin = b.comment("Give every player the guide book once.").define("bookOnFirstJoin", true);
        blockPacks = b.comment("Leave out the players' own resource packs. The game's, the mods' and the server's own packs still load.").define("blockPlayerResourcePacks", false);
        lockInventory = b.comment("Players have no inventory besides the hotbar and what they wear: all room comes from rigs, backpacks and secure containers. The inventory key opens Worn Gear, and chests and other containers open beside it. What is already in the 27 slots can be taken out. Players in creative mode are not affected.").define("lockInventory", false);
        b.register();
    }

    public static void registerClient() {
        BarelyCoreConfigs.Builder b = BarelyCoreConfigs.builder(ModInfo.ID, BarelyCoreConfigs.Side.CLIENT, "oa-client.toml");
        hud = b.comment("Show the rounds left, the round loaded and the fire mode.").define("hud", true);
        toggleAim = b.comment("Aim with one click instead of holding the button.").define("toggleAim", false);
        darkFlash = b.comment("A flashbang turns the screen dark instead of white.").define("darkFlash", false);
        b.register();
    }
}
