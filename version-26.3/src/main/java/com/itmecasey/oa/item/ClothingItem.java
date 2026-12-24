package com.itmecasey.oa.item;

import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/** Something to wear under armor, for looks. */
public final class ClothingItem extends Item {
    public ClothingItem(Properties properties) {
        super(properties.stacksTo(1));
    }

    public static boolean is(GunPart part) {
        return part.worn() != null && part.worn().clothing();
    }

    /** Its number in {@link Wardrobe#SLOTS}, or -1. */
    public static int slot(ItemStack stack) {
        GunPart part = stack.getItem() instanceof ClothingItem ? GunParts.all().get(Rounds.id(stack)) : null;
        return part == null ? -1 : Wardrobe.SLOTS.indexOf(part.worn());
    }

    /** Puts it on and gives back what was there. */
    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack held = player.getItemInHand(hand);
        int slot = slot(held);
        if (slot < 0) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide()) {
            ItemStack before = Wardrobe.get(player, slot).copy();
            Wardrobe.set(player, slot, held.copy());
            player.setItemInHand(hand, before);
            level.playSound(null, player, SoundEvents.ARMOR_EQUIP_LEATHER.value(), SoundSource.PLAYERS, 1, 1);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        ArmorItem.pattern(stack, lines);
    }
}
