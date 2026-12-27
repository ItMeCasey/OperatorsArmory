package com.itmecasey.oa.item;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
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
public class ClothingItem extends Item {
    public ClothingItem(Properties properties) {
        super(properties.stacksTo(1));
    }

    public static boolean is(GunPart part) {
        return part.worn() != null && part.worn().clothing();
    }

    /** Its number in {@link Wardrobe#SLOTS}, or -1. Ear protection fits both helmet sockets and the dedicated headset slot. */
    public static int slot(ItemStack stack) {
        if (stack.isEmpty()) {
            return -1;
        }
        GunPart part = GunParts.all().get(Rounds.id(stack));
        if (part == null) {
            return -1;
        }
        if (stack.getItem() instanceof ClothingItem) {
            return Wardrobe.SLOTS.indexOf(part.worn());
        }
        if (part.slots().contains("ear_protection")) {
            return Wardrobe.SLOTS.indexOf(GunPart.Slot.EARS);
        }
        return -1;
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
            level.playSound(null, player, ModContent.sound("clothes_on"), SoundSource.PLAYERS, 0.35F, 1);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        ArmorItem.pattern(stack, lines);
    }
}
