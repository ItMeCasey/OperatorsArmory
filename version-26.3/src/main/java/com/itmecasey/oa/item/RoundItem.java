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
            line(lines, "damage", (round.pellets() > 1 ? round.pellets() + " \u00d7 " : "") + number(round.damage()));
            line(lines, "penetration", Math.round(round.penetration() * 100) + "%");
            change(lines, "velocity", round.velocity() - 1);
            change(lines, "accuracy", 1 - round.accuracy());
            change(lines, "recoil", round.recoil() - 1);
            change(lines, "noise", round.noise() - 1);
            change(lines, "heat", round.heat() - 1);
            change(lines, "wear", round.wear() - 1);
        }
    }

    /** What the round does to one of the gun's numbers, when it does anything. */
    private static void change(Consumer<Component> lines, String name, double by) {
        long percent = Math.round(by * 100);
        if (percent != 0) {
            line(lines, name, (percent > 0 ? "+" : "") + percent + "%");
        }
    }

    static String number(double value) {
        return value == Math.rint(value) ? String.valueOf((long) value) : String.format(Locale.ROOT, "%.1f", value);
    }

    static void line(Consumer<Component> lines, String name, String value) {
        lines.accept(Component.translatable("stat.oa." + name).append(" " + value).withStyle(ChatFormatting.GRAY));
    }
}
