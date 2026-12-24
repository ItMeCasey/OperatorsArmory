package com.itmecasey.oa.item;

import com.itmecasey.oa.gun.Round;
import java.util.Locale;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;

public final class RoundItem extends Item {
    public RoundItem(Properties properties) {
        super(properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        Round round = Round.of(Rounds.id(stack));
        if (round != null) {
            line(lines, "damage", number(round.damage()));
            line(lines, "penetration", Math.round(round.penetration() * 100) + "%");
        }
    }

    static String number(double value) {
        return value == Math.rint(value) ? String.valueOf((long) value) : String.format(Locale.ROOT, "%.1f", value);
    }

    static void line(Consumer<Component> lines, String name, String value) {
        lines.accept(Component.translatable("stat.oa." + name).append(" " + value).withStyle(ChatFormatting.GRAY));
    }
}
