package com.itmecasey.oa;

import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import java.util.Map;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** The part a gun is built on. With parts mounted on it, it is the gun. */
public final class GunItem extends Item {
    public GunItem(Properties properties) {
        super(properties);
    }

    public static PartTree tree(ItemStack stack) {
        return new PartTree(BuiltInRegistries.ITEM.getKey(stack.getItem()).toString(), stack.getOrDefault(ModContent.PARTS, Map.of()));
    }

    /** A gun with these parts, as an item. */
    public static ItemStack stack(PartTree tree) {
        ItemStack stack = new ItemStack(ModContent.items().get(tree.part().substring(tree.part().indexOf(':') + 1)));
        if (!tree.parts().isEmpty()) {
            stack.set(ModContent.PARTS, tree.parts());
        }
        return stack;
    }

    @Override
    public Component getName(ItemStack stack) {
        PartTree tree = tree(stack);
        return tree.parts().isEmpty() ? super.getName(stack) : Component.translatable("gun.oa." + GunParts.all().get(tree.part()).gun());
    }
}
