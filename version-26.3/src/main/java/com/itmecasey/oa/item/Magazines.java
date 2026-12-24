package com.itmecasey.oa.item;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.PartTree;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import net.minecraft.core.component.DataComponentPatch;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** Changing a gun's parts so that the rounds go where the magazine goes. */
public final class Magazines {
    private Magazines() {
    }

    /** The changed gun, and the parts that came off it. */
    public record Changed(ItemStack gun, List<ItemStack> removed) {
    }

    private static boolean holds(String part) {
        GunPart found = GunParts.all().get(part);
        return found != null && found.capacity() > 0;
    }

    private static String place(List<String> path) {
        return String.join("/", path);
    }

    private static void mark(ItemStack gun, Map<String, DataComponentPatch> marks) {
        if (marks.isEmpty()) {
            gun.remove(ModContent.MARKS);
        } else {
            gun.set(ModContent.MARKS, Map.copyOf(marks));
        }
    }

    /** The gun with a part, and everything on it, in another place. */
    public static ItemStack move(ItemStack gun, PartTree moved, List<String> from, List<String> to) {
        ItemStack changed = gun.copy();
        changed.set(ModContent.PARTS, moved.parts());
        String old = place(from);
        Map<String, DataComponentPatch> marks = new TreeMap<>();
        Map<String, DataComponentPatch> before = gun.getOrDefault(ModContent.MARKS, Map.of());
        before.forEach((place, mark) ->
                marks.put(place.equals(old) || place.startsWith(old + "/") ? place(to) + place.substring(old.length()) : place, mark));
        mark(changed, marks);
        return changed;
    }

    /** {@code used} is the part that was mounted and {@code at} its place, or empty when something was only taken off. */
    public static Changed apply(ItemStack gun, GunBuild.Change change, ItemStack used, List<String> at) {
        ItemStack changed = gun.copy();
        if (change.gun().parts().isEmpty()) {
            changed.remove(ModContent.PARTS);
        } else {
            changed.set(ModContent.PARTS, change.gun().parts());
        }
        GunState state = GunItem.state(gun);
        List<ItemStack> removed = new ArrayList<>();
        Map<String, DataComponentPatch> marks = new TreeMap<>(gun.getOrDefault(ModContent.MARKS, Map.of()));
        for (int i = 0; i < change.removed().size(); i++) {
            String part = change.removed().get(i);
            ItemStack stack = GunItem.stack(new PartTree(part));
            DataComponentPatch mark = marks.remove(place(change.from().get(i)));
            if (mark != null) {
                stack.applyComponents(mark);
            }
            if (holds(part)) {
                Rounds.set(stack, state.rounds());
                state = state.withRounds(List.of());
            }
            removed.add(stack);
        }
        if (!used.isEmpty() && holds(Rounds.id(used))) {
            state = state.withRounds(Rounds.in(used));
        }
        DataComponentPatch mark = used.getComponentsPatch().forget(type -> type == ModContent.ROUNDS);
        if (!used.isEmpty() && !mark.isEmpty()) {
            marks.put(place(at), mark);
        }
        mark(changed, marks);
        if (!state.equals(GunItem.state(gun))) {
            GunItem.setState(changed, state);
        }
        return new Changed(changed, removed);
    }

    /** The socket magazines go in, on the gun itself. */
    public static GunBuild.@Nullable Spot spot(PartTree gun) {
        for (GunBuild.Spot spot : GunBuild.spots(gun)) {
            if (spot.path().size() == 1 && !spot.onRail() && GunParts.all().values().stream().anyMatch(p -> p.capacity() > 0 && p.slots().contains(spot.socket().accepts()))) {
                return spot;
            }
        }
        return null;
    }
}
