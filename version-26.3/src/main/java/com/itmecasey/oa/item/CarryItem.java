package com.itmecasey.oa.item;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** A rig, a backpack or a secure container. What is in it stays in it when it is taken off. */
public final class CarryItem extends ClothingItem {
    public CarryItem(Properties properties) {
        super(properties);
    }

    public static boolean is(GunPart part) {
        return part.worn() != null && part.worn().carrying();
    }

    /** Its number in {@link Carry#SLOTS}, or -1. */
    public static int place(ItemStack stack) {
        GunPart part = stack.getItem() instanceof CarryItem ? GunParts.all().get(Rounds.id(stack)) : null;
        return part == null ? -1 : Carry.SLOTS.indexOf(part.worn());
    }

    /** Puts it on and gives back what was there. */
    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack held = player.getItemInHand(hand);
        int place = place(held);
        if (place < 0 || !Carry.free(player, place)) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide()) {
            ItemStack before = Carry.get(player, place).copy();
            Carry.set(player, place, held.copy());
            player.setItemInHand(hand, before);
            level.playSound(null, player, ModContent.sound("armor_on"), SoundSource.PLAYERS, 0.35F, 1);
        }
        return InteractionResult.SUCCESS;
    }
}
