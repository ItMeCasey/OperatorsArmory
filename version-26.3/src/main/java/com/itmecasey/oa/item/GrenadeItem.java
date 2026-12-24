package com.itmecasey.oa.item;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.fire.Throwers;
import com.itmecasey.oa.gun.Grenade;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import org.jspecify.annotations.Nullable;

/** A hand grenade. Throwing it is in {@link Throwers}. */
public final class GrenadeItem extends Item {
    public GrenadeItem(Properties properties) {
        super(properties);
    }

    /** A pin that is still out after a crash or a drop goes back in. */
    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, @Nullable EquipmentSlot slot) {
        if (stack.has(ModContent.PULLED) && !(owner instanceof ServerPlayer player && Throwers.pulled(player))) {
            stack.remove(ModContent.PULLED);
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> lines, TooltipFlag flag) {
        Grenade grenade = Grenade.of(Rounds.id(stack));
        if (grenade != null) {
            if (grenade.damage() > 0) {
                RoundItem.line(lines, "damage", RoundItem.number(grenade.damage()));
            }
            RoundItem.line(lines, "radius", RoundItem.number(grenade.radius()));
            if (grenade.impact()) {
                lines.accept(Component.translatable("stat.oa.fuse").append(" ").append(Component.translatable("gui.oa.impact")).withStyle(ChatFormatting.GRAY));
            } else {
                RoundItem.line(lines, "fuse", RoundItem.number(grenade.fuse() / 20.0) + " s");
            }
            if (grenade.duration() > 0) {
                RoundItem.line(lines, "duration", RoundItem.number(grenade.duration() / 20.0) + " s");
            }
        }
    }
}
