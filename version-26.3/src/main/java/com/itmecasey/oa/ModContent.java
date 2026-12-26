package com.itmecasey.oa;

import com.itmecasey.oa.gun.Added;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.barelycore.api.registration.BarelyCoreRegistrations;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlock;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlockEntity;
import com.itmecasey.oa.fire.ThrownGrenade;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.Melee;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.guide.GuideBookItem;
import com.itmecasey.oa.item.AmmoBoxItem;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.CarryItem;
import com.itmecasey.oa.item.ClothingItem;
import com.itmecasey.oa.item.GrenadeItem;
import com.itmecasey.oa.item.HolderItem;
import com.itmecasey.oa.item.MeleeItem;
import com.itmecasey.oa.item.RoundItem;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.item.TreeCodec;
import com.itmecasey.oa.range.TargetBlock;
import com.itmecasey.oa.range.TargetBlockEntity;
import com.itmecasey.oa.recipe.GunsmithingRecipe;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import net.minecraft.core.component.DataComponentPatch;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.TagKey;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.PushReaction;

/** Every block, item and component. Only touch once the game has opened its registries. */
public final class ModContent {
    /** What is mounted on each socket of the item. */
    public static final Codec<Map<String, PartTree>> PARTS_CODEC = Codec.unboundedMap(Codec.STRING, TreeCodec.CODEC).xmap(TreeMap::new, m -> m);

    public static final DataComponentType<Map<String, PartTree>> PARTS = DataComponentType.<Map<String, PartTree>>builder()
            .persistent(PARTS_CODEC).networkSynchronized(ByteBufCodecs.fromCodec(PARTS_CODEC)).build();

    private static final Codec<Map<String, DataComponentPatch>> MARKS_CODEC = Codec.unboundedMap(Codec.STRING, DataComponentPatch.CODEC);

    /** Names and other data mounted parts had as items, by where they are on the gun, so that they have them again when they come off. */
    public static final DataComponentType<Map<String, DataComponentPatch>> MARKS = DataComponentType.<Map<String, DataComponentPatch>>builder()
            .persistent(MARKS_CODEC).networkSynchronized(ByteBufCodecs.fromCodecWithRegistries(MARKS_CODEC)).ignoreSwapAnimation().build();

    /** The rounds in a magazine or a box, the one on top last. */
    public static final DataComponentType<List<String>> ROUNDS = DataComponentType.<List<String>>builder()
            .persistent(Rounds.CODEC).networkSynchronized(ByteBufCodecs.fromCodec(Rounds.CODEC)).ignoreSwapAnimation().build();

    private static final Codec<GunState.Jam> JAM = Codec.STRING.xmap(name -> {
        for (GunState.Jam jam : GunState.Jam.values()) {
            if (jam.name().equalsIgnoreCase(name)) {
                return jam;
            }
        }
        return GunState.Jam.NONE;
    }, jam -> jam.name().toLowerCase(Locale.ROOT));

    private static final Codec<GunState> STATE_CODEC = RecordCodecBuilder.create(i -> i.group(
            Rounds.CODEC.optionalFieldOf("rounds", List.of()).forGetter(GunState::rounds),
            Codec.STRING.optionalFieldOf("chamber", "").forGetter(GunState::chamber),
            JAM.optionalFieldOf("jam", GunState.Jam.NONE).forGetter(GunState::jam),
            Codec.floatRange(0, 1).optionalFieldOf("heat", 0F).forGetter(GunState::heat),
            Codec.LONG.optionalFieldOf("heat_at", 0L).forGetter(GunState::heatAt),
            Codec.floatRange(0, 1).optionalFieldOf("wear", 0F).forGetter(GunState::wear),
            Codec.INT.optionalFieldOf("mode", 0).forGetter(GunState::mode),
            Codec.BOOL.optionalFieldOf("lamp", false).forGetter(GunState::lamp),
            Codec.INT.optionalFieldOf("spent", 0).forGetter(GunState::spent)).apply(i, GunState::new));

    /** What changes while a gun is used. Firing must not look like the gun was swapped for another. */
    public static final DataComponentType<GunState> STATE = DataComponentType.<GunState>builder()
            .persistent(STATE_CODEC).networkSynchronized(ByteBufCodecs.fromCodec(STATE_CODEC)).ignoreSwapAnimation().build();

    /** How worn an armor part is, from 0 to 1. For a mounted part it is in {@link #MARKS}. */
    public static final DataComponentType<Float> WEAR = DataComponentType.<Float>builder()
            .persistent(Codec.floatRange(0, 1)).networkSynchronized(ByteBufCodecs.FLOAT).ignoreSwapAnimation().build();

    /** On a helmet whose goggles are down, and on one whose headlamp is on. */
    public static final DataComponentType<Boolean> GOGGLES = DataComponentType.<Boolean>builder()
            .persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL).ignoreSwapAnimation().build();
    public static final DataComponentType<Boolean> HEADLAMP = DataComponentType.<Boolean>builder()
            .persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL).ignoreSwapAnimation().build();

    /** What a gun's sight is set to, in blocks, and its windage in clicks, right of the middle positive. */
    public static final DataComponentType<Integer> ZERO = DataComponentType.<Integer>builder()
            .persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT).ignoreSwapAnimation().build();
    public static final DataComponentType<Integer> WINDAGE = DataComponentType.<Integer>builder()
            .persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT).ignoreSwapAnimation().build();

    /** The color or camouflage of armor and clothing, one of {@link com.itmecasey.oa.gun.Patterns}. */
    public static final DataComponentType<String> PATTERN = DataComponentType.<String>builder()
            .persistent(Codec.STRING).networkSynchronized(ByteBufCodecs.STRING_UTF8).build();

    /** On a grenade whose pin is out. True when it is thrown from below. */
    public static final DataComponentType<Boolean> PULLED = DataComponentType.<Boolean>builder()
            .persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL).ignoreSwapAnimation().build();

    /** On a melee weapon that is wound up for a heavy hit. */
    public static final DataComponentType<Boolean> RAISED = DataComponentType.<Boolean>builder()
            .persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL).ignoreSwapAnimation().build();

    public static final RecipeSerializer<GunsmithingRecipe> GUNSMITHING_SERIALIZER = new RecipeSerializer<>(GunsmithingRecipe.CODEC, GunsmithingRecipe.STREAM);
    public static final RecipeType<GunsmithingRecipe> GUNSMITHING = new RecipeType<>() {
        @Override
        public String toString() {
            return "oa:gunsmithing";
        }
    };
    public static final ResourceKey<DamageType> BULLET = ResourceKey.create(Registries.DAMAGE_TYPE, id("bullet"));
    public static final ResourceKey<DamageType> GRENADE = ResourceKey.create(Registries.DAMAGE_TYPE, id("grenade"));
    /** What a frag grenade breaks. */
    /** What bullets go through, if they are strong enough. */
    public static final TagKey<Block> SOFT_COVER = TagKey.create(Registries.BLOCK, id("soft_cover"));
    public static final TagKey<Block> WOOD_COVER = TagKey.create(Registries.BLOCK, id("wood_cover"));
    public static final TagKey<Block> METAL_COVER = TagKey.create(Registries.BLOCK, id("metal_cover"));
    public static final TagKey<Block> FRAGILE = TagKey.create(Registries.BLOCK, id("fragile"));
    /** What a heavy hit with a crowbar opens. */
    public static final TagKey<Block> PRIED_OPEN = TagKey.create(Registries.BLOCK, id("pried_open"));
    /** What a heavy hit with a sledgehammer breaks. */
    public static final TagKey<Block> BREACHED = TagKey.create(Registries.BLOCK, id("breached"));
    /** What cannot be dazed or stunned. */
    public static final TagKey<EntityType<?>> FLASH_IMMUNE = TagKey.create(Registries.ENTITY_TYPE, id("flash_immune"));

    private static final Map<String, SoundEvent> SOUNDS = new LinkedHashMap<>();

    public static final String WORKBENCH = "gunsmith_workbench";

    public static final GunsmithWorkbenchBlock BENCH = new GunsmithWorkbenchBlock(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id(WORKBENCH)))
            .strength(2.5F).sound(SoundType.WOOD).noOcclusion().pushReaction(PushReaction.IMMOVEABLE));

    public static final TargetBlock PAPER_TARGET = new TargetBlock(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id("paper_target")))
            .strength(1).sound(SoundType.WOOD).noOcclusion().pushReaction(PushReaction.IMMOVEABLE), false);
    public static final TargetBlock STEEL_TARGET = new TargetBlock(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id("steel_target")))
            .strength(2.5F, 6).requiresCorrectToolForDrops().sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.IMMOVEABLE), true);

    private static final Map<String, Item> ITEMS = new LinkedHashMap<>();
    private static BlockEntityType<GunsmithWorkbenchBlockEntity> benchType;
    private static BlockEntityType<TargetBlockEntity> targetType;
    private static EntityType<ThrownGrenade> grenadeType;

    static {
        ITEMS.put(WORKBENCH, new BlockItem(BENCH, new Item.Properties().setId(ResourceKey.create(Registries.ITEM, id(WORKBENCH))).useBlockDescriptionPrefix().stacksTo(1)));
        for (TargetBlock target : List.of(PAPER_TARGET, STEEL_TARGET)) {
            String name = target.steel() ? "steel_target" : "paper_target";
            ITEMS.put(name, new BlockItem(target, new Item.Properties().setId(ResourceKey.create(Registries.ITEM, id(name))).useBlockDescriptionPrefix().stacksTo(1)));
        }
        SoundNames.ALL.forEach(name -> SOUNDS.put(name, SoundEvent.createVariableRangeEvent(id(name))));
        ITEMS.put("guide_book", new GuideBookItem(properties("guide_book").stacksTo(1)));
        // another mod may have added its content by now; it registers its own
        GunParts.builtIn().values().stream().filter(part -> own(part.id())).forEach(part -> {
            String name = key(part.id());
            ITEMS.put(name, item(part, ResourceKey.create(Registries.ITEM, Identifier.parse(part.id()))));
        });
        for (String round : Round.builtIn().keySet().stream().filter(ModContent::own).toList()) {
            String name = round.substring(round.indexOf(':') + 1);
            ITEMS.put(name, new RoundItem(properties(name)));
        }
        for (String round : Round.builtIn().keySet().stream().filter(ModContent::own).toList()) {
            String name = Round.box(round);
            ITEMS.put(name, new AmmoBoxItem(properties(name).stacksTo(1).component(ROUNDS, Collections.nCopies(Rounds.SMALL_BOX, round)), round, Rounds.SMALL_BOX));
        }
        ITEMS.put("ammo_box", new AmmoBoxItem(properties("ammo_box").stacksTo(1), "", Rounds.BOX));
        for (String grenade : Grenade.builtIn().keySet().stream().filter(ModContent::own).toList()) {
            String name = grenade.substring(grenade.indexOf(':') + 1);
            ITEMS.put(name, new GrenadeItem(properties(name).stacksTo(1)));
        }
        for (Melee melee : Melee.builtIn().values().stream().filter(melee -> own(melee.id())).toList()) {
            String name = melee.id().substring(melee.id().indexOf(':') + 1);
            ITEMS.put(name, new MeleeItem(MeleeItem.properties(properties(name), melee)));
        }
        ITEMS.put("flare_gun", new com.itmecasey.oa.item.FlareGunItem(properties("flare_gun").stacksTo(1)));
        ITEMS.put("rangefinder", new com.itmecasey.oa.item.RangefinderItem(properties("rangefinder").stacksTo(1)));
        ITEMS.put("cleaning_kit", new Item(properties("cleaning_kit").stacksTo(1)));
        ITEMS.put("armor_repair_kit", new Item(properties("armor_repair_kit").stacksTo(1)));
    }

    private ModContent() {
    }

    private static boolean own(String id) {
        return id.startsWith(ModInfo.ID + ":");
    }

    /** How an item is found in {@link #items()}: by its name alone for the mod's own, by its whole id for one another mod added. */
    public static String key(String id) {
        return id.startsWith(ModInfo.ID + ":") ? id.substring(ModInfo.ID.length() + 1) : id;
    }

    private static Item item(GunPart part, ResourceKey<Item> key) {
        return part.isRoot() ? new GunItem(new Item.Properties().setId(key).stacksTo(1)) : ClothingItem.is(part) ? new ClothingItem(new Item.Properties().setId(key)) : CarryItem.is(part) ? new CarryItem(new Item.Properties().setId(key)) : ArmorItem.is(part) ? new ArmorItem(ArmorItem.properties(new Item.Properties().setId(key), part)) : part.capacity() > 0 ? new HolderItem(new Item.Properties().setId(key).stacksTo(1)) : new Item(new Item.Properties().setId(key).stacksTo(1));
    }

    /** Makes and registers the items of another mod's content, under its own namespace. */
    public static void added(String mod, Added.Ids ids) {
        ids.parts().forEach(id -> add(mod, id, key -> item(GunParts.all().get(id), key)));
        ids.rounds().forEach(id -> {
            add(mod, id, key -> new RoundItem(new Item.Properties().setId(key)));
            add(mod, Round.box(id), key -> new AmmoBoxItem(new Item.Properties().setId(key).stacksTo(1).component(ROUNDS, Collections.nCopies(Rounds.SMALL_BOX, id)), id, Rounds.SMALL_BOX));
        });
        ids.grenades().forEach(id -> add(mod, id, key -> new GrenadeItem(new Item.Properties().setId(key).stacksTo(1))));
        ids.melee().forEach(id -> add(mod, id, key -> new MeleeItem(MeleeItem.properties(new Item.Properties().setId(key), Melee.all().get(id)))));
    }

    private static void add(String mod, String id, java.util.function.Function<ResourceKey<Item>, Item> make) {
        String name = id.substring(id.indexOf(':') + 1);
        BarelyCoreRegistrations.register(mod, Registries.ITEM, name, at -> {
            Item made = make.apply(ResourceKey.create(Registries.ITEM, at));
            ITEMS.put(id, made);
            return made;
        });
    }

    private static Item.Properties properties(String name) {
        return new Item.Properties().setId(ResourceKey.create(Registries.ITEM, id(name)));
    }

    /** A sound another mod gives to something of its own; the mod's own stay. */
    public static void addSound(String name, SoundEvent sound) {
        SOUNDS.putIfAbsent(name, sound);
    }

    public static SoundEvent sound(String name) {
        return SOUNDS.get(name);
    }

    /** The sound of one gun or caliber. One a datapack or a script added has none of its own and gets the shared one. */
    public static SoundEvent sound(String name, String shared) {
        return SOUNDS.getOrDefault(name, SOUNDS.get(shared));
    }

    public static Identifier id(String path) {
        return Ids.id(path);
    }

    public static synchronized BlockEntityType<GunsmithWorkbenchBlockEntity> benchType() {
        if (benchType == null) {
            benchType = BarelyCoreRegistrations.blockEntityType(GunsmithWorkbenchBlockEntity::new, BENCH);
        }
        return benchType;
    }

    public static synchronized BlockEntityType<TargetBlockEntity> targetType() {
        if (targetType == null) {
            targetType = BarelyCoreRegistrations.blockEntityType(TargetBlockEntity::new, PAPER_TARGET, STEEL_TARGET);
        }
        return targetType;
    }

    public static synchronized EntityType<ThrownGrenade> grenadeType() {
        if (grenadeType == null) {
            grenadeType = EntityType.Builder.<ThrownGrenade>of(ThrownGrenade::new, MobCategory.MISC).noLootTable().fireImmune().sized(.25F, .25F).clientTrackingRange(8).updateInterval(5)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE, id("grenade")));
        }
        return grenadeType;
    }

    public static Map<String, Item> items() {
        return ITEMS;
    }
}
