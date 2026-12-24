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
import net.minecraft.core.component.DataComponentMap;
import net.minecraft.core.component.DataComponentPatch;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EquipmentSlotGroup;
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
    public ArmorItem(Properties properties) {
        super(properties);
    }

    public static boolean is(GunPart part) {
        return part.worn() != null || part.guard() != null;
    }

    public static Properties properties(Properties properties, GunPart part) {
        properties.stacksTo(1);
        if (part.worn() == null) {
            return properties;
        }
        // the asset has no layers, so the game draws nothing itself. Monsters never wear it
        return properties.attributes(attributes(new PartTree(part.id()))).component(DataComponents.EQUIPPABLE, Equippable.builder(slot(part.worn())).setDamageOnHurt(false)
                .setAllowedEntities(EntityTypes.PLAYER, EntityTypes.MANNEQUIN, EntityTypes.ARMOR_STAND).setAsset(ResourceKey.create(EquipmentAssets.ROOT_ID, ModContent.id("worn"))).build());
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

    private static double points(PartTree tree) {
        return GunParts.place(tree).stream().mapToDouble(p -> GunParts.known(p.part()).stat("armor")).sum();
    }

    public static double points(ItemStack stack) {
        return points(GunItem.tree(stack));
    }

    /** The part of it that protects this place best, or null. */
    public static Armor.@Nullable Cover cover(ItemStack stack, Armor.Zone zone) {
        return Armor.cover(GunItem.tree(stack), zone, path -> wear(stack, path));
    }

    /** The wear of the part at this place, from 0 to 1; an empty path is the item's own. */
    public static float wear(ItemStack stack, List<String> path) {
        if (path.isEmpty()) {
            return stack.getOrDefault(ModContent.WEAR, 0F);
        }
        Map<String, DataComponentPatch> marks = stack.getOrDefault(ModContent.MARKS, Map.of());
        DataComponentPatch mark = marks.get(String.join("/", path));
        Float wear = mark == null ? null : mark.get(DataComponentMap.EMPTY, ModContent.WEAR);
        return wear == null ? 0 : wear;
    }

    public static void wearDown(ItemStack stack, List<String> path, double by) {
        float wear = Math.clamp(wear(stack, path) + (float) by, 0, 1);
        if (path.isEmpty()) {
            stack.set(ModContent.WEAR, wear);
            return;
        }
        Map<String, DataComponentPatch> marks = new TreeMap<>(stack.getOrDefault(ModContent.MARKS, Map.of()));
        DataComponentPatch.Builder mark = DataComponentPatch.builder();
        DataComponentPatch before = marks.get(String.join("/", path));
        if (before != null) {
            DataComponentPatch.SplitResult split = before.split();
            mark.set(split.added());
            split.removed().forEach(mark::remove);
        }
        marks.put(String.join("/", path), mark.set(ModContent.WEAR, wear).build());
        stack.set(ModContent.MARKS, Map.copyOf(marks));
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

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        PartTree tree = GunItem.tree(stack);
        for (GunParts.Placed placed : GunParts.place(tree)) {
            GunPart part = GunParts.known(placed.part());
            if (part.guard() == null) {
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
