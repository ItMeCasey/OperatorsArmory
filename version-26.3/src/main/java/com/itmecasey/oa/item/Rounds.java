package com.itmecasey.oa.item;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.Round;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Predicate;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.ChatFormatting;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

/** Rounds in magazines and boxes. The last one in the list is on top. */
public final class Rounds {
    public static final int BOX = 512;
    /** What a box made for one kind of round holds. */
    public static final int SMALL_BOX = 128;

    /** Several of the same round in a row, which is how they are saved and sent. */
    public record Run(String round, int count) {
        static final Codec<Run> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("round").forGetter(Run::round), Codec.intRange(1, BOX).optionalFieldOf("count", 1).forGetter(Run::count)).apply(i, Run::new));
    }

    public static final Codec<List<String>> CODEC = Run.CODEC.listOf(0, BOX).xmap(Rounds::flat, Rounds::runs);

    private Rounds() {
    }

    private static List<String> flat(List<Run> runs) {
        List<String> out = new ArrayList<>();
        for (Run run : runs) {
            for (int i = 0; i < run.count() && out.size() < BOX; i++) {
                out.add(run.round());
            }
        }
        return List.copyOf(out);
    }

    public static List<Run> runs(List<String> rounds) {
        List<Run> out = new ArrayList<>();
        for (String round : rounds) {
            if (!out.isEmpty() && out.getLast().round().equals(round)) {
                out.set(out.size() - 1, new Run(round, out.getLast().count() + 1));
            } else {
                out.add(new Run(round, 1));
            }
        }
        return out;
    }

    public static String id(ItemStack stack) {
        return BuiltInRegistries.ITEM.getKey(stack.getItem()).toString();
    }

    /** Empty when no such item exists: ids in saved items can come from a mod that is gone. */
    public static ItemStack stack(String id, int count) {
        Identifier name = Identifier.tryParse(id);
        return name == null ? ItemStack.EMPTY : new ItemStack(BuiltInRegistries.ITEM.getValue(name), count);
    }

    public static List<String> in(ItemStack stack) {
        return stack.getOrDefault(ModContent.ROUNDS, List.of());
    }

    public static void set(ItemStack stack, List<String> rounds) {
        if (rounds.isEmpty()) {
            stack.remove(ModContent.ROUNDS);
        } else {
            stack.set(ModContent.ROUNDS, List.copyOf(rounds));
        }
    }

    /** How many rounds the item holds when full, or 0 when it holds none. */
    public static int capacity(ItemStack stack) {
        if (stack.getItem() instanceof AmmoBoxItem box) {
            return box.capacity;
        }
        GunPart part = stack.isEmpty() ? null : GunParts.all().get(id(stack));
        return part == null ? 0 : part.capacity();
    }

    /** A magazine takes any round of its caliber. A box takes one kind, whichever went in first. */
    public static boolean takes(ItemStack holder, String round) {
        Round kind = Round.of(round);
        if (kind == null || capacity(holder) == 0) {
            return false;
        }
        List<String> held = in(holder);
        return holder.getItem() instanceof AmmoBoxItem box ? (box.only.isEmpty() || box.only.equals(round)) && (held.isEmpty() || held.getLast().equals(round)) : GunParts.all().get(id(holder)).caliber().equals(kind.caliber());
    }

    /** Moves up to {@code most} rounds from a stack of rounds, a box or a magazine into a magazine or box. Returns how many went. */
    public static int move(ItemStack from, ItemStack to, int most) {
        if (to.getCount() != 1 || from == to) {
            return 0;
        }
        List<String> held = new ArrayList<>(in(to));
        List<String> source = new ArrayList<>(in(from));
        boolean loose = Round.of(id(from)) != null;
        int moved = 0;
        while (moved < most && held.size() < capacity(to) && (loose ? !from.isEmpty() : !source.isEmpty())) {
            String round = loose ? id(from) : source.getLast();
            if (!takes(to, round) || to.getItem() instanceof AmmoBoxItem && !held.isEmpty() && !held.getLast().equals(round)) {
                break;
            }
            held.add(round);
            if (loose) {
                from.shrink(1);
            } else {
                source.removeLast();
            }
            moved++;
        }
        if (moved > 0) {
            set(to, held);
            if (!loose) {
                set(from, source);
            }
        }
        return moved;
    }

    /** Takes up to a stack of the rounds on top, as long as they are the same kind. */
    public static ItemStack takeTop(ItemStack holder) {
        List<String> held = new ArrayList<>(in(holder));
        if (held.isEmpty() || holder.getCount() != 1) {
            return ItemStack.EMPTY;
        }
        ItemStack out = stack(held.getLast(), 1);
        if (out.isEmpty()) {
            return out;
        }
        String round = held.removeLast();
        while (!held.isEmpty() && held.getLast().equals(round) && out.getCount() < out.getMaxStackSize()) {
            held.removeLast();
            out.grow(1);
        }
        set(holder, held);
        return out;
    }

    /** The slot the next round that is wanted comes from: loose rounds first, then boxes. Or -1. {@code not} is passed over. */
    public static int source(Inventory inventory, ItemStack not, boolean boxes, Predicate<String> wanted) {
        int box = -1;
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            ItemStack stack = inventory.getItem(i);
            if (stack == not || stack.isEmpty()) {
                continue;
            }
            if (Round.of(id(stack)) != null && wanted.test(id(stack))) {
                return i;
            }
            if (box < 0 && boxes && stack.getItem() instanceof AmmoBoxItem && !in(stack).isEmpty() && wanted.test(in(stack).getLast())) {
                box = i;
            }
        }
        return box;
    }

    /** Takes one round from loose rounds or a box. */
    public static String takeOne(ItemStack from) {
        if (Round.of(id(from)) != null) {
            String round = id(from);
            from.shrink(1);
            return round;
        }
        List<String> held = new ArrayList<>(in(from));
        String round = held.removeLast();
        set(from, held);
        return round;
    }

    public static ItemStack full(String magazine, String round) {
        ItemStack out = stack(magazine, 1);
        set(out, java.util.Collections.nCopies(GunParts.all().get(magazine).capacity(), round));
        return out;
    }

    /** The first round made for a caliber, which is the plain one. */
    public static String plain(String caliber) {
        return Round.all().values().stream().filter(r -> r.caliber().equals(caliber)).map(Round::id).findFirst().orElse("");
    }

    public static Component name(String id) {
        ItemStack stack = stack(id, 1);
        return stack.isEmpty() ? Component.literal(id) : stack.getHoverName();
    }

    /** What is inside, the top first. */
    static void list(List<String> rounds, int capacity, Consumer<Component> lines) {
        lines.accept(Component.literal(rounds.size() + "/" + capacity).withStyle(ChatFormatting.GRAY));
        for (Run run : runs(rounds).reversed()) {
            lines.accept(Component.literal(run.count() + " \u00d7 ").append(name(run.round())).withStyle(ChatFormatting.DARK_GRAY));
        }
    }
}
