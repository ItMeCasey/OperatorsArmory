package com.itmecasey.oa.item;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Round;
import java.util.function.Consumer;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Prediction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.SlotAccess;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ClickAction;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/** Something rounds go into: click rounds onto it in the inventory, right click it to take them out, or hold it and use it to fill it from the inventory. */
public class HolderItem extends Item {
    private static final int TICKS_PER_ROUND = 4;

    public HolderItem(Properties properties) {
        super(properties);
    }

    private static boolean givesRounds(ItemStack stack) {
        return Round.of(Rounds.id(stack)) != null || stack.getItem() instanceof AmmoBoxItem;
    }

    /** A click on a magazine that is another mod's or a script's item, which has no methods of ours. */
    public static boolean clicked(ItemStack self, ItemStack other, Slot slot, ClickAction action, Player player, SlotAccess carried) {
        if (!(self.getItem() instanceof HolderItem) && Rounds.capacity(self) > 0) {
            return into(self, other, slot, action, player, carried);
        }
        return !(other.getItem() instanceof HolderItem) && Rounds.capacity(other) > 0 && onto(other, slot, action, player);
    }

    @Override
    public boolean overrideOtherStackedOnMe(ItemStack self, ItemStack other, Slot slot, ClickAction action, Player player, SlotAccess carried) {
        return into(self, other, slot, action, player, carried);
    }

    private static boolean into(ItemStack self, ItemStack other, Slot slot, ClickAction action, Player player, SlotAccess carried) {
        if (!slot.allowModification(player)) {
            return false;
        }
        if (other.isEmpty()) {
            ItemStack out = action == ClickAction.SECONDARY ? Rounds.takeTop(self) : ItemStack.EMPTY;
            if (out.isEmpty()) {
                return false;
            }
            carried.set(out);
        } else if (!givesRounds(other) || Rounds.move(other, self, action == ClickAction.PRIMARY ? Integer.MAX_VALUE : 1) == 0) {
            return false;
        }
        slot.setChanged();
        click(player);
        return true;
    }

    @Override
    public boolean overrideStackedOnOther(ItemStack self, Slot slot, ClickAction action, Player player) {
        return onto(self, slot, action, player);
    }

    private static boolean onto(ItemStack self, Slot slot, ClickAction action, Player player) {
        ItemStack other = slot.getItem();
        if (!slot.allowModification(player) || !givesRounds(other) || Rounds.move(other, self, action == ClickAction.PRIMARY ? Integer.MAX_VALUE : 1) == 0) {
            return false;
        }
        slot.setChanged();
        click(player);
        return true;
    }

    private static void click(Player player) {
        player.level().playSound(player, player, ModContent.sound("load_round"), SoundSource.PLAYERS, .5F, .95F + player.level().getRandom().nextFloat() * .1F);
    }

    /** The inventory slot the next round comes from: loose rounds first, then boxes. */
    private static int source(Player player, ItemStack holder) {
        if (holder.getCount() != 1 || Rounds.in(holder).size() >= Rounds.capacity(holder)) {
            return -1;
        }
        int box = -1;
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            ItemStack stack = player.getInventory().getItem(i);
            if (stack == holder || stack.isEmpty()) {
                continue;
            }
            if (Round.of(Rounds.id(stack)) != null && Rounds.takes(holder, Rounds.id(stack))) {
                return i;
            }
            if (box < 0 && stack.getItem() instanceof AmmoBoxItem && !(holder.getItem() instanceof AmmoBoxItem) && !Rounds.in(stack).isEmpty() && Rounds.takes(holder, Rounds.in(stack).getLast())) {
                box = i;
            }
        }
        return box;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (source(player, player.getItemInHand(hand)) < 0) {
            return InteractionResult.PASS;
        }
        player.startUsingItem(hand);
        return InteractionResult.CONSUME;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity user) {
        return 72000;
    }

    @Override
    public void onUseTick(Level level, LivingEntity user, ItemStack stack, int left) {
        if (level.isClientSide() || !(user instanceof Player player) || (getUseDuration(stack, user) - left) % TICKS_PER_ROUND != TICKS_PER_ROUND - 1) {
            return;
        }
        int from = source(player, stack);
        if (from < 0) {
            player.stopUsingItem();
            return;
        }
        Rounds.move(player.getInventory().getItem(from), stack, stack.getItem() instanceof AmmoBoxItem ? 16 : 1);
        player.getInventory().setChanged();
        level.playSound(null, player, ModContent.sound("load_round"), SoundSource.PLAYERS, .5F, .95F + level.getRandom().nextFloat() * .1F);
    }

    /** Rounds going in must not look like the item was swapped. */
    @Override
    public boolean canContinueUsing(ItemStack before, ItemStack now) {
        return before.getItem() == now.getItem();
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return !Rounds.in(stack).isEmpty();
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return Math.clamp(Math.round(13F * Rounds.in(stack).size() / Math.max(1, Rounds.capacity(stack))), 1, 13);
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return 0xD6AC54;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        Rounds.list(Rounds.in(stack), Rounds.capacity(stack), lines);
    }
}
