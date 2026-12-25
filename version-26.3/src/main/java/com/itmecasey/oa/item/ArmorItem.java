package com.itmecasey.oa.item;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponentMap;
import net.minecraft.core.component.DataComponentPatch;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.minecraft.world.item.equipment.Equippable;
import org.jspecify.annotations.Nullable;

/** A piece of armor with what is mounted on it, or a loose part of one, such as a plate. */
public final class ArmorItem extends Item {
    /** From head to foot. */
    public static final List<EquipmentSlot> SLOTS = List.of(EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET);

    public ArmorItem(Properties properties) {
        super(properties);
    }

    public static boolean is(GunPart part) {
        return part.worn() != null && !part.worn().clothing() && !part.worn().carrying() || part.guard() != null;
    }

    public static Properties properties(Properties properties, GunPart part) {
        properties.stacksTo(1);
        if (part.worn() == null) {
            return properties;
        }
        // the asset has no layer for people, so the game draws nothing itself. Monsters never wear it
        return properties.attributes(attributes(new PartTree(part.id()))).component(DataComponents.EQUIPPABLE, Equippable.builder(slot(part.worn())).setDamageOnHurt(false).setEquipSound(sound(slot(part.worn())))
                .setAllowedEntities(EntityTypes.PLAYER, EntityTypes.MANNEQUIN, EntityTypes.ARMOR_STAND).setAsset(ResourceKey.create(EquipmentAssets.ROOT_ID, ModContent.id("worn"))).build());
    }

    /** Vests and helmets have buckles, trousers and boots are cloth. */
    private static Holder<SoundEvent> sound(EquipmentSlot slot) {
        return Holder.direct(ModContent.sound(slot == EquipmentSlot.LEGS || slot == EquipmentSlot.FEET ? "clothes_on" : "armor_on"));
    }

    public static EquipmentSlot slot(GunPart.Slot slot) {
        return EquipmentSlot.valueOf(slot.name());
    }

    /** Whether this is something to wear rather than a loose part. */
    public static boolean isWorn(ItemStack stack) {
        GunPart part = stack.getItem() instanceof ArmorItem ? part(stack) : null;
        return part != null && part.worn() != null;
    }

    private static @Nullable GunPart part(ItemStack stack) {
        return GunParts.all().get(Rounds.id(stack));
    }

    public static ItemStack stack(PartTree tree) {
        ItemStack stack = GunItem.stack(tree);
        fit(stack);
        return stack;
    }

    /** The armor points come from the parts, so they have to be set again when those change. */
    public static void fit(ItemStack stack) {
        if (isWorn(stack)) {
            ItemAttributeModifiers now = attributes(GunItem.tree(stack));
            if (!now.equals(stack.get(DataComponents.ATTRIBUTE_MODIFIERS))) {
                stack.set(DataComponents.ATTRIBUTE_MODIFIERS, now);
            }
        }
    }

    private static ItemAttributeModifiers attributes(PartTree tree) {
        GunPart root = GunParts.known(tree.part());
        EquipmentSlot slot = slot(root.worn());
        return ItemAttributeModifiers.builder().add(Attributes.ARMOR, new AttributeModifier(ModContent.id("armor." + slot.name().toLowerCase(Locale.ROOT)), points(tree),
                AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.bySlot(slot)).build();
    }

    public static double points(PartTree tree) {
        return GunParts.place(tree).stream().mapToDouble(p -> GunParts.known(p.part()).stat("armor")).sum();
    }

    public static double points(ItemStack stack) {
        return points(GunItem.tree(stack));
    }

    /** The part of it that protects this place best, or null. */
    public static Armor.@Nullable Cover cover(ItemStack stack, Armor.Zone zone) {
        return Armor.cover(GunItem.tree(stack), zone, path -> wear(stack, path));
    }

    /** What the part at this place carries of this kind, or null; an empty path is the item itself. */
    public static <T> @Nullable T mark(ItemStack stack, List<String> path, DataComponentType<T> type) {
        if (path.isEmpty()) {
            return stack.get(type);
        }
        DataComponentPatch mark = stack.getOrDefault(ModContent.MARKS, Map.<String, DataComponentPatch>of()).get(String.join("/", path));
        return mark == null ? null : mark.get(DataComponentMap.EMPTY, type);
    }

    /** Null takes it away. */
    public static <T> void mark(ItemStack stack, List<String> path, DataComponentType<T> type, @Nullable T value) {
        if (path.isEmpty()) {
            if (value == null) {
                stack.remove(type);
            } else {
                stack.set(type, value);
            }
            return;
        }
        String place = String.join("/", path);
        Map<String, DataComponentPatch> marks = new TreeMap<>(stack.getOrDefault(ModContent.MARKS, Map.of()));
        DataComponentPatch mark = marks.getOrDefault(place, DataComponentPatch.EMPTY).forget(t -> t == type);
        if (value != null) {
            DataComponentPatch.SplitResult rest = mark.split();
            DataComponentPatch.Builder more = DataComponentPatch.builder();
            more.set(rest.added());
            rest.removed().forEach(more::remove);
            mark = more.set(type, value).build();
        }
        if (mark.isEmpty()) {
            marks.remove(place);
        } else {
            marks.put(place, mark);
        }
        if (marks.isEmpty()) {
            stack.remove(ModContent.MARKS);
        } else {
            stack.set(ModContent.MARKS, Map.copyOf(marks));
        }
    }

    /** The wear of the part at this place, from 0 to 1; an empty path is the item's own. */
    public static float wear(ItemStack stack, List<String> path) {
        Float wear = mark(stack, path, ModContent.WEAR);
        return wear == null ? 0 : wear;
    }

    public static void wearDown(ItemStack stack, List<String> path, double by) {
        float wear = Math.clamp(wear(stack, path) + (float) by, 0, 1);
        mark(stack, path, ModContent.WEAR, wear == 0 ? null : wear);
    }

    /** The wear of the part that is worst off. */
    public static float worst(ItemStack stack) {
        float worst = 0;
        for (GunParts.Placed placed : GunParts.place(GunItem.tree(stack))) {
            worst = Math.max(worst, wear(stack, placed.path()));
        }
        return worst;
    }

    /** Takes this much of the wear off every part. */
    public static void mend(ItemStack stack, double by) {
        GunParts.place(GunItem.tree(stack)).forEach(placed -> wearDown(stack, placed.path(), -by));
    }

    /** In kilograms, with everything mounted on it. */
    public static double weight(PartTree tree) {
        return GunParts.place(tree).stream().mapToDouble(p -> GunParts.known(p.part()).stat("weight")).sum();
    }

    /** Of all the mod's armor on a body. */
    public static double weight(LivingEntity body) {
        double weight = 0;
        for (EquipmentSlot slot : SLOTS) {
            ItemStack worn = body.getItemBySlot(slot);
            weight += isWorn(worn) ? weight(GunItem.tree(worn)) : 0;
        }
        return weight;
    }

    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, @Nullable EquipmentSlot slot) {
        // a datapack or a script can change the parts
        if ((owner.tickCount & 31) == 0) {
            fit(stack);
        }
    }

    private static int percent(float wear) {
        return Math.round(100 * (1 - wear));
    }

    /** Names the color or camouflage, if it has one. */
    static void pattern(ItemStack stack, Consumer<Component> lines) {
        String pattern = stack.get(ModContent.PATTERN);
        if (pattern != null) {
            lines.accept(Component.translatable("pattern.oa." + pattern).withStyle(ChatFormatting.GRAY));
        }
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        PartTree tree = GunItem.tree(stack);
        pattern(stack, lines);
        for (GunParts.Placed placed : GunParts.place(tree)) {
            GunPart part = GunParts.known(placed.part());
            if (part.guard() == null) {
                if (!placed.path().isEmpty()) {
                    lines.accept(Rounds.name(part.id()).copy().withStyle(ChatFormatting.GRAY));
                }
                continue;
            }
            float wear = wear(stack, placed.path());
            if (placed.path().isEmpty()) {
                lines.accept(Component.translatable("stat.oa.armor_level").append(" " + Armor.level(part.guard(), wear)).withStyle(ChatFormatting.GRAY));
                lines.accept(Component.translatable("stat.oa.condition").append(" " + percent(wear) + "%").withStyle(ChatFormatting.GRAY));
            } else {
                lines.accept(Rounds.name(part.id()).copy().append(" " + percent(wear) + "%").withStyle(ChatFormatting.GRAY));
            }
        }
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return wear(stack, List.of()) >= .01F;
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return Math.clamp(Math.round(13 * (1 - wear(stack, List.of()))), 0, 13);
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return Mth.hsvToRgb((1 - wear(stack, List.of())) / 3, 1, 1);
    }
}
