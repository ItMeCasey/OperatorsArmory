package com.itmecasey.oa;

import com.itmecasey.barelycore.api.registration.BarelyCoreRegistrations;
import com.itmecasey.barelycore.api.registration.BarelyCoreRegistrations.Entry;
import com.itmecasey.barelycore.api.registration.BarelyCoreTabs;
import com.itmecasey.barelycore.api.menu.BarelyCoreMenu;
import com.itmecasey.barelycore.api.event.BarelyCoreEvents;
import com.itmecasey.barelycore.api.loot.BarelyCoreLoot;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.bench.FieldStripPayload;
import com.itmecasey.oa.bench.GearActionPayload;
import com.itmecasey.oa.bench.GearMenu;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.bench.GunsmithRef;
import com.itmecasey.oa.bench.RefitPayload;
import com.itmecasey.oa.bench.CraftPayload;
import com.itmecasey.oa.data.GunData;
import com.itmecasey.oa.data.ScriptGame;
import com.itmecasey.oa.script.KubeJsBridge;
import com.itmecasey.oa.script.ModJsBridge;
import com.itmecasey.oa.script.OaApi;
import com.itmecasey.barelycore.api.compat.BarelyCoreMods;
import com.itmecasey.oa.fire.ActionPayload;
import com.itmecasey.oa.fire.CasePayload;
import com.itmecasey.oa.fire.Bullets;
import com.itmecasey.oa.fire.Exertion;
import com.itmecasey.oa.fire.FlashPayload;
import com.itmecasey.oa.fire.Gear;
import com.itmecasey.oa.fire.GearPayload;
import com.itmecasey.oa.fire.InputPayload;
import com.itmecasey.oa.fire.LeanPayload;
import com.itmecasey.oa.fire.MobGuns;
import com.itmecasey.oa.fire.PinPayload;
import com.itmecasey.oa.fire.Shooters;
import com.itmecasey.oa.fire.ShotPayload;
import com.itmecasey.oa.fire.StaminaPayload;
import com.itmecasey.oa.fire.Strikers;
import com.itmecasey.oa.fire.SwingPayload;
import com.itmecasey.oa.fire.Throwers;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.Melee;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.recipe.LootEnabled;
import com.itmecasey.oa.recipe.Pages;
import com.mojang.serialization.MapCodec;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Prediction;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;

/** Everything the mod registers, through Barely Core. */
public final class OperatorsArmory {
    private OperatorsArmory() {
    }

    public static void init() {
        BarelyCoreRegistrations.registerAll(Registries.BLOCK, List.of(new Entry<Block>(ModInfo.ID, "gunsmith_workbench", key -> ModContent.BENCH),
                new Entry<Block>(ModInfo.ID, "paper_target", key -> ModContent.PAPER_TARGET), new Entry<Block>(ModInfo.ID, "steel_target", key -> ModContent.STEEL_TARGET)));
        BarelyCoreRegistrations.registerAll(Registries.BLOCK_ENTITY_TYPE, List.of(new Entry<BlockEntityType<?>>(ModInfo.ID, "gunsmith_workbench", key -> ModContent.benchType()),
                new Entry<BlockEntityType<?>>(ModInfo.ID, "target", key -> ModContent.targetType())));

        BarelyCoreRegistrations.registerAll(Registries.ENTITY_TYPE, List.of(new Entry<EntityType<?>>(ModInfo.ID, "grenade", key -> ModContent.grenadeType())));

        // the names come from the data files, because the items themselves can only be made once the registry is open
        List<Entry<Item>> items = new ArrayList<>();
        for (String name : itemNames()) {
            items.add(new Entry<>(ModInfo.ID, name, key -> ModContent.items().get(name)));
        }
        BarelyCoreRegistrations.registerAll(Registries.ITEM, items);

        List<Entry<DataComponentType<?>>> components = new ArrayList<>();
        components.add(new Entry<>(ModInfo.ID, "parts", key -> ModContent.PARTS));
        components.add(new Entry<>(ModInfo.ID, "marks", key -> ModContent.MARKS));
        components.add(new Entry<>(ModInfo.ID, "rounds", key -> ModContent.ROUNDS));
        components.add(new Entry<>(ModInfo.ID, "state", key -> ModContent.STATE));
        components.add(new Entry<>(ModInfo.ID, "wear", key -> ModContent.WEAR));
        components.add(new Entry<>(ModInfo.ID, "goggles", key -> ModContent.GOGGLES));
        components.add(new Entry<>(ModInfo.ID, "headlamp", key -> ModContent.HEADLAMP));
        components.add(new Entry<>(ModInfo.ID, "zero", key -> ModContent.ZERO));
        components.add(new Entry<>(ModInfo.ID, "windage", key -> ModContent.WINDAGE));
        components.add(new Entry<>(ModInfo.ID, "pattern", key -> ModContent.PATTERN));
        components.add(new Entry<>(ModInfo.ID, "pulled", key -> ModContent.PULLED));
        components.add(new Entry<>(ModInfo.ID, "raised", key -> ModContent.RAISED));
        BarelyCoreRegistrations.registerAll(Registries.DATA_COMPONENT_TYPE, components);
        BarelyCoreRegistrations.registerAll(Registries.RECIPE_SERIALIZER, List.of(new Entry<RecipeSerializer<?>>(ModInfo.ID, "gunsmithing", key -> ModContent.GUNSMITHING_SERIALIZER)));
        BarelyCoreRegistrations.registerAll(Registries.RECIPE_TYPE, List.of(new Entry<RecipeType<?>>(ModInfo.ID, "gunsmithing", key -> ModContent.GUNSMITHING)));
        BarelyCoreRegistrations.registerAll(Registries.LOOT_CONDITION_TYPE, List.of(new Entry<MapCodec<? extends LootItemCondition>>(ModInfo.ID, "loot_enabled", key -> LootEnabled.CODEC)));
        List<Entry<SoundEvent>> sounds = new ArrayList<>();
        for (String name : SoundNames.ALL) {
            sounds.add(new Entry<>(ModInfo.ID, name, key -> ModContent.sound(name)));
        }
        BarelyCoreRegistrations.registerAll(Registries.SOUND_EVENT, sounds);
        OaConfig.register();
        chests();

        GunsmithMenu.TYPE = BarelyCoreMenu.register(ModInfo.ID, "gunsmith", GunsmithRef.STREAM_CODEC, GunsmithMenu::new);
        BarelyCorePayloads.playToServer(FieldStripPayload.TYPE, FieldStripPayload.CODEC, (payload, player) -> GunsmithMenu.openFieldStrip(player));

        BarelyCorePayloads.playToServer(CraftPayload.TYPE, CraftPayload.CODEC, GunsmithMenu::make);
        BarelyCorePayloads.playToServer(RefitPayload.TYPE, RefitPayload.CODEC, GunsmithMenu::refit);
        BarelyCorePayloads.playToServer(InputPayload.TYPE, InputPayload.CODEC, Shooters::input);
        BarelyCorePayloads.playToServer(com.itmecasey.oa.fire.StanceInputPayload.TYPE, com.itmecasey.oa.fire.StanceInputPayload.CODEC, com.itmecasey.oa.fire.Stances::input);
        GearMenu.TYPE = BarelyCoreMenu.register(ModInfo.ID, "gear", ComponentSerialization.TRUSTED_OPTIONAL_STREAM_CODEC, GearMenu::new);
        BarelyCorePayloads.playToServer(GearActionPayload.TYPE, GearActionPayload.CODEC, GearMenu::action);
        BarelyCorePayloads.playToServer(GearPayload.TYPE, GearPayload.CODEC, Gear::input);
        BarelyCorePayloads.playToServer(PinPayload.TYPE, PinPayload.CODEC, Throwers::input);
        BarelyCorePayloads.playToServer(SwingPayload.TYPE, SwingPayload.CODEC, Strikers::input);
        BarelyCorePayloads.playToClient(FlashPayload.TYPE, FlashPayload.CODEC, (payload, player) -> ON_FLASH.accept(payload));
        BarelyCorePayloads.playToClient(LeanPayload.TYPE, LeanPayload.CODEC, (payload, player) -> ON_LEAN.accept(payload));
        BarelyCorePayloads.playToClient(com.itmecasey.oa.fire.StancePayload.TYPE, com.itmecasey.oa.fire.StancePayload.CODEC, (payload, player) -> ON_STANCE.accept(payload));
        BarelyCorePayloads.playToClient(com.itmecasey.oa.fire.NearMissPayload.TYPE, com.itmecasey.oa.fire.NearMissPayload.CODEC, (payload, player) -> ON_NEAR_MISS.accept(payload));
        BarelyCorePayloads.playToClient(StaminaPayload.TYPE, StaminaPayload.CODEC, (payload, player) -> ON_STAMINA.accept(payload));
        BarelyCorePayloads.playToClient(ShotPayload.TYPE, ShotPayload.CODEC, (payload, player) -> ON_SHOT.accept(payload));
        BarelyCorePayloads.playToClient(ActionPayload.TYPE, ActionPayload.CODEC, (payload, player) -> ON_ACTION.accept(payload));
        BarelyCorePayloads.playToClient(com.itmecasey.oa.fire.WindPayload.TYPE, com.itmecasey.oa.fire.WindPayload.CODEC, (payload, player) -> ON_WIND.accept(payload));
        BarelyCorePayloads.playToClient(CasePayload.TYPE, CasePayload.CODEC, (payload, player) -> ON_CASE.accept(payload));
        BarelyCorePayloads.playToClient(GunData.Sent.TYPE, GunData.Sent.CODEC, (payload, player) -> GunData.use(payload.parts(), payload.rounds(), payload.grenades(), payload.melee()));
        BarelyCorePayloads.playToClient(Pages.Sent.TYPE, Pages.Sent.CODEC, (payload, player) -> Pages.set(payload));
        BarelyCoreEvents.reloadListener(Ids.id("gun_data"), new GunData());
        BarelyCoreEvents.datapackSync(player -> {
            GunData.send(player);
            Pages.send(player);
        });
        BarelyCoreEvents.serverTick(server -> {
            Shooters.tick(server);
            MobGuns.tick();
            Exertion.tick(server);
            Throwers.tick(server);
            Gear.tick(server);
            Strikers.tick(server);
            Bullets.tick();
            com.itmecasey.oa.fire.Wind.tick(server);
            com.itmecasey.oa.fire.Stances.tick(server);
            com.itmecasey.oa.fire.Movement.tick(server);
            GunData.tick(server);
        });
        BarelyCoreEvents.serverStarted(ScriptGame::server);
        BarelyCoreEvents.serverStarted(server -> com.itmecasey.oa.compat.TheaterSkills.init());
        BarelyCoreEvents.serverStopping(server -> {
            Shooters.clear();
            MobGuns.clear();
            Exertion.clear();
            Throwers.clear();
            Strikers.clear();
            Bullets.clear();
            com.itmecasey.oa.fire.Stances.clear();
            ScriptGame.server(null);
        });
        BarelyCoreEvents.playerLeave(Shooters::leave);
        BarelyCoreEvents.playerLeave(Exertion::leave);
        BarelyCoreEvents.playerLeave(Gear::leave);
        BarelyCoreEvents.playerLeave(com.itmecasey.oa.fire.Stances::leave);
        BarelyCoreEvents.playerRespawn((player, alive) -> {
            Exertion.respawn(player);
            com.itmecasey.oa.fire.Stances.respawn(player);
        });
        BarelyCoreEvents.playerLeave(Throwers::leave);
        BarelyCoreEvents.playerLeave(Strikers::leave);
        BarelyCoreEvents.playerJoin(OperatorsArmory::firstBook);
        BarelyCoreEvents.playerJoin(com.itmecasey.oa.fire.Stances::join);

        scripts();

        BarelyCoreTabs.register(ModInfo.ID, "main", Component.translatable("itemGroup.oa"), () -> ModContent.items().get("gunsmith_workbench"), output -> {
            output.accept(ModContent.BENCH);
            output.accept(ModContent.items().get("guide_book"));
            GunParts.builds().values().forEach(build -> output.accept(GunItem.loaded(build)));
            GunParts.armor().values().stream().filter(build -> !build.parts().isEmpty()).forEach(build -> output.accept(ArmorItem.stack(build)));
            ModContent.items().forEach((name, item) -> {
                if (item == ModContent.BENCH.asItem() || name.equals("guide_book")) {
                    return;
                }
                output.accept(item);
                GunPart part = GunParts.all().get(name.indexOf(':') < 0 ? "oa:" + name : name);
                if (part != null && part.capacity() > 0) {
                    output.accept(Rounds.full(part.id(), Rounds.plain(part.caliber())));
                }
            });
        });
    }

    /** Optional scripting: the OperatorsArmory global for ModJS, and a helper script for KubeJS. */
    private static void scripts() {
        OaApi.install(new ScriptGame());
        if (BarelyCoreMods.isLoaded("modjs")) {
            ModJsBridge.install();
        }
        if (BarelyCoreMods.isLoaded("kubejs")) {
            KubeJsBridge.install(BarelyCoreMods.gameDir());
        }
    }

    /** Set by the client half. */
    public static Consumer<ShotPayload> ON_SHOT = shot -> {
    };
    public static Consumer<LeanPayload> ON_LEAN = lean -> {
    };
    public static Consumer<com.itmecasey.oa.fire.StancePayload> ON_STANCE = stance -> {
    };
    public static Consumer<com.itmecasey.oa.fire.NearMissPayload> ON_NEAR_MISS = miss -> {
    };
    public static Consumer<StaminaPayload> ON_STAMINA = stamina -> {
    };
    public static Consumer<FlashPayload> ON_FLASH = flash -> {
    };
    public static Consumer<com.itmecasey.oa.fire.WindPayload> ON_WIND = wind -> {
    };
    public static Consumer<CasePayload> ON_CASE = cases -> {
    };
    public static Consumer<ActionPayload> ON_ACTION = action -> {
    };

    private static List<String> itemNames() {
        List<String> names = new ArrayList<>(List.of("gunsmith_workbench", "paper_target", "steel_target", "guide_book"));
        GunParts.builtIn().keySet().stream().filter(id -> id.startsWith("oa:")).forEach(id -> names.add(id.substring(id.indexOf(':') + 1)));
        Round.builtIn().keySet().stream().filter(id -> id.startsWith("oa:")).forEach(id -> names.add(id.substring(id.indexOf(':') + 1)));
        Round.builtIn().keySet().stream().filter(id -> id.startsWith("oa:")).forEach(id -> names.add(Round.box(id)));
        names.add("ammo_box");
        Grenade.builtIn().keySet().stream().filter(id -> id.startsWith("oa:")).forEach(id -> names.add(id.substring(id.indexOf(':') + 1)));
        Melee.builtIn().keySet().stream().filter(id -> id.startsWith("oa:")).forEach(id -> names.add(id.substring(id.indexOf(':') + 1)));
        names.add("flare_gun");
        names.add("rangefinder");
        names.add("cleaning_kit");
        names.add("armor_repair_kit");
        return names;
    }

    private static void chests() {
        for (String chest : GunParts.lootChests()) {
            BarelyCoreLoot.addTable(Identifier.withDefaultNamespace("chests/" + chest), Ids.id("extra/" + chest));
        }
    }

    private static boolean isRaidWorld(ServerPlayer player) {
        if (player.level().dimension().identifier().getNamespace().equals("ot")) {
            return true;
        }
        var server = player.level().getServer();
        if (server != null) {
            Path root = server.getWorldPath(LevelResource.ROOT);
            if (Files.exists(root.resolve("ot-raid-world"))) {
                return true;
            }
        }
        return false;
    }

    private static void firstBook(ServerPlayer player) {
        if (!OaConfig.bookOnFirstJoin.get() || isRaidWorld(player)) {
            return;
        }
        if (player.addTag("oa.guide_book")) {
            player.getInventory().placeItemBackInInventory(new ItemStack(ModContent.items().get("guide_book")), Prediction.SERVER_ONLY);
        }
    }
}
