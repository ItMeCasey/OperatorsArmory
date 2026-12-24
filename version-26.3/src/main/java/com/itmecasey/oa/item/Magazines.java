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

    /** {@code used} is the part that was mounted, or empty when something was only taken off or moved. */
    public static Changed apply(ItemStack gun, GunBuild.Change change, ItemStack used) {
        ItemStack changed = gun.copy();
        if (change.gun().parts().isEmpty()) {
            changed.remove(ModContent.PARTS);
        } else {
            changed.set(ModContent.PARTS, change.gun().parts());
        }
        GunState state = GunItem.state(gun);
        List<ItemStack> removed = new ArrayList<>();
        Map<String, List<DataComponentPatch>> marks = new TreeMap<>(gun.getOrDefault(ModContent.MARKS, Map.of()));
        for (String part : change.removed()) {
            ItemStack stack = GunItem.stack(new PartTree(part));
            List<DataComponentPatch> marked = new ArrayList<>(marks.getOrDefault(part, List.of()));
            if (!marked.isEmpty()) {
                stack.applyComponents(marked.removeFirst());
                marks.put(part, List.copyOf(marked));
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
            List<DataComponentPatch> marked = new ArrayList<>(marks.getOrDefault(Rounds.id(used), List.of()));
            marked.add(mark);
            marks.put(Rounds.id(used), List.copyOf(marked));
        }
        marks.values().removeIf(List::isEmpty);
        if (marks.isEmpty()) {
            changed.remove(ModContent.MARKS);
        } else {
            changed.set(ModContent.MARKS, Map.copyOf(marks));
        }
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
