package com.itmecasey.oa;

import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.GunStats;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.Rounds;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.util.Mth;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import org.jspecify.annotations.Nullable;

/** The part a gun is built on. With parts mounted on it, it is the gun. */
public final class GunItem extends Item {
    public GunItem(Properties properties) {
        super(properties);
    }

    /** Whether this is a gun rather than a bare receiver. */
    public static boolean isGun(ItemStack stack) {
        return stack.getItem() instanceof GunItem && stack.has(ModContent.PARTS);
    }

    public static PartTree tree(ItemStack stack) {
        return new PartTree(BuiltInRegistries.ITEM.getKey(stack.getItem()).toString(), stack.getOrDefault(ModContent.PARTS, Map.of()));
    }

    /** A gun with these parts, as an item. */
    public static ItemStack stack(PartTree tree) {
        ItemStack stack = Rounds.stack(tree.part(), 1);
        if (!tree.parts().isEmpty()) {
            stack.set(ModContent.PARTS, tree.parts());
        }
        return stack;
    }

    /** The same, with a full magazine and a round in the chamber. */
    public static ItemStack loaded(PartTree tree) {
        ItemStack stack = stack(tree);
        GunPart magazine = magazine(tree);
        if (magazine != null) {
            String round = Rounds.plain(magazine.caliber());
            setState(stack, GunState.EMPTY.withRounds(Collections.nCopies(magazine.capacity(), round)).withChamber(round));
        }
        return stack;
    }

    public static GunState state(ItemStack stack) {
        return stack.getOrDefault(ModContent.STATE, GunState.EMPTY);
    }

    public static void setState(ItemStack stack, GunState state) {
        stack.set(ModContent.STATE, state);
    }

    /** The mounted magazine, or null. */
    public static @Nullable GunPart magazine(PartTree tree) {
        for (PartTree child : tree.parts().values()) {
            GunPart part = GunParts.all().get(child.part());
            if (part != null && part.capacity() > 0) {
                return part;
            }
        }
        return null;
    }

    /** The fire mode it is set to, such as {@code semi}. */
    public static String mode(PartTree tree, GunState state) {
        List<String> modes = GunParts.all().get(tree.part()).modes();
        return modes.isEmpty() ? "semi" : modes.get(Math.floorMod(state.mode(), modes.size()));
    }

    @Override
    public Component getName(ItemStack stack) {
        PartTree tree = tree(stack);
        return tree.parts().isEmpty() ? super.getName(stack) : Component.translatable("gun.oa." + GunParts.all().get(tree.part()).gun());
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        if (!isGun(stack)) {
            return;
        }
        GunState state = state(stack);
        GunPart magazine = magazine(tree(stack));
        if (magazine != null) {
            MutableComponent rounds = Component.literal(state.rounds().size() + "/" + magazine.capacity());
            lines.accept(state.rounds().isEmpty() ? rounds.withStyle(ChatFormatting.GRAY) : rounds.append(" ").append(Rounds.name(state.rounds().getLast())).withStyle(ChatFormatting.GRAY));
        }
        lines.accept(Component.translatable("stat.oa.condition").append(" " + Math.round(state.condition() * 100) + "%").withStyle(ChatFormatting.GRAY));
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return state(stack).wear() >= .01F;
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return Math.clamp(Math.round(13 * state(stack).condition()), 0, 13);
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return Mth.hsvToRgb(state(stack).condition() / 3, 1, 1);
    }

    public static GunStats stats(ItemStack stack) {
        return GunStats.of(tree(stack));
    }
}
