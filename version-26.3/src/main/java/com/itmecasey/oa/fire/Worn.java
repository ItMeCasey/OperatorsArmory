package com.itmecasey.oa.fire;

import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.item.ArmorItem;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** What the mod's armor on a body does to a bullet or a blast. */
public final class Worn {
    /** {@code cover} is null when nothing of the armor is over the place that was hit. */
    record Hit(LivingEntity body, EquipmentSlot slot, Armor.Zone zone, Armor.@Nullable Cover cover, Armor.Outcome outcome) {
        /** Wears the part that was hit. True when that was its end. */
        boolean wear() {
            if (cover == null || !OaConfig.wear.get() || body instanceof Player player && player.hasInfiniteMaterials()) {
                return false;
            }
            // changed where it is: putting it on again would sound like it
            ItemStack worn = body.getItemBySlot(slot);
            ArmorItem.wearDown(worn, cover.path(), (float) (outcome.wear() * OaConfig.armorWear.get()));
            return cover.wear() < 1 && ArmorItem.wear(worn, cover.path()) >= 1;
        }
    }

    private Worn() {
    }

    /** Null when normal armor, or none, decides about this place. */
    static @Nullable Hit hit(LivingEntity body, Armor.Zone zone, double pierce, double damage) {
        Armor.Cover best = null;
        EquipmentSlot on = EquipmentSlot.CHEST;
        for (EquipmentSlot slot : ArmorItem.SLOTS) {
            ItemStack stack = body.getItemBySlot(slot);
            if (ArmorItem.isWorn(stack)) {
                Armor.Cover cover = ArmorItem.cover(stack, zone);
                if (cover != null && (best == null || cover.level() > best.level())) {
                    best = cover;
                    on = slot;
                }
            }
        }
        if (best != null) {
            return new Hit(body, on, zone, best, Armor.hit(best, pierce, damage));
        }
        return ArmorItem.isWorn(body.getItemBySlot(ArmorItem.slot(zone.slot()))) ? new Hit(body, on, zone, null, new Armor.Outcome(1, false, 0)) : null;
    }

    /** The armor points that come from the mod's own armor. */
    static double points(LivingEntity body) {
        double points = 0;
        for (EquipmentSlot slot : ArmorItem.SLOTS) {
            ItemStack stack = body.getItemBySlot(slot);
            points += ArmorItem.isWorn(stack) ? ArmorItem.points(stack) : 0;
        }
        return points;
    }

    /** How much of a blast gets through to the body. */
    static double blast(LivingEntity body) {
        return Armor.blast(Math.max(level(body, Armor.Zone.CHEST), level(body, Armor.Zone.BACK)), level(body, Armor.Zone.HEAD));
    }

    private static int level(LivingEntity body, Armor.Zone zone) {
        ItemStack stack = body.getItemBySlot(ArmorItem.slot(zone.slot()));
        Armor.Cover cover = ArmorItem.isWorn(stack) ? ArmorItem.cover(stack, zone) : null;
        return cover == null ? 0 : cover.level();
    }
}
