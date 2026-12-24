package com.itmecasey.oa.item;

import com.itmecasey.oa.Ids;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.fire.Strikers;
import com.itmecasey.oa.gun.Melee;
import java.util.Set;
import java.util.function.Consumer;
import java.util.stream.Collectors;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.item.component.Weapon;
import org.jspecify.annotations.Nullable;

/** A melee weapon. Its quick hit is the game's own attack; the heavy one is in {@link Strikers}. */
public final class MeleeItem extends Item {
    private static final Identifier REACH = Ids.id("reach");
    private static final Set<Identifier> OURS = Set.of(BASE_ATTACK_DAMAGE_ID, BASE_ATTACK_SPEED_ID, REACH);

    public MeleeItem(Properties properties) {
        super(properties);
    }

    public static Properties properties(Properties properties, Melee melee) {
        Properties made = switch (melee.tool()) {
            case SWORD -> properties.sword(ToolMaterial.IRON, 0, 0);
            case AXE -> properties.axe(ToolMaterial.IRON, 0, 0);
            case SHOVEL -> properties.shovel(ToolMaterial.IRON, 0, 0);
            case NONE -> properties.enchantable(ToolMaterial.IRON.enchantmentValue()).repairable(ToolMaterial.IRON.repairItems()).component(DataComponents.WEAPON, new Weapon(1));
        };
        return made.durability(melee.durability()).attributes(attributes(melee));
    }

    private static ItemAttributeModifiers attributes(Melee melee) {
        // on top of what a player has with empty hands
        return ItemAttributeModifiers.builder()
                .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(BASE_ATTACK_DAMAGE_ID, melee.damage() - 1, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ATTACK_SPEED, new AttributeModifier(BASE_ATTACK_SPEED_ID, melee.speed() - 4, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .add(Attributes.ENTITY_INTERACTION_RANGE, new AttributeModifier(REACH, melee.reach() - 3, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                .build();
    }

    /** Takes over what a datapack or a script changed, and lowers a weapon that is still raised after a crash or a drop. */
    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, @Nullable EquipmentSlot slot) {
        if (stack.has(ModContent.RAISED) && !(owner instanceof ServerPlayer player && Strikers.raised(player))) {
            stack.remove(ModContent.RAISED);
        }
        Melee melee = Melee.of(Rounds.id(stack));
        ItemAttributeModifiers now = stack.get(DataComponents.ATTRIBUTE_MODIFIERS);
        // modifiers somebody else put on are left alone
        if (melee != null && now != null && (melee != Melee.builtIn().get(melee.id()) || stack.hasNonDefault(DataComponents.ATTRIBUTE_MODIFIERS))
                && now.modifiers().stream().map(entry -> entry.modifier().id()).collect(Collectors.toSet()).equals(OURS)) {
            ItemAttributeModifiers wanted = attributes(melee);
            if (!wanted.equals(now)) {
                stack.set(DataComponents.ATTRIBUTE_MODIFIERS, wanted);
            }
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        Melee melee = Melee.of(Rounds.id(stack));
        if (melee != null) {
            Melee.Heavy heavy = melee.heavy();
            RoundItem.line(lines, "heavy", RoundItem.number(heavy.damage()));
            if (heavy.behind() != 1) {
                RoundItem.line(lines, "behind", RoundItem.number(heavy.damage(true)));
            }
            if (heavy.pierce() > 0) {
                RoundItem.line(lines, "penetration", Math.round(heavy.pierce() * 100) + "%");
            }
            if (heavy.stun() > 0) {
                RoundItem.line(lines, "stun", RoundItem.number(heavy.stun() / 20.0) + " s");
            }
        }
    }
}
