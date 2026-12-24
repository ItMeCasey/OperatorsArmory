package com.itmecasey.oa.gun;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.jspecify.annotations.Nullable;

/** Taking parts off a gun and putting parts on it. The server and the workbench screen use the same rules. */
public final class GunBuild {
    /** 20 mm: a muzzle device needs this much barrel in front of the handguard. */
    private static final float MUZZLE_ROOM = 20 / 15F;

    private GunBuild() {
    }

    /**
     * A socket or a rail position on the gun, where it is, and what is on it. {@code path} is the sockets from the root to this one,
     * {@code roll} how far its parent is turned around the barrel axis.
     */
    public record Spot(List<String> path, String parent, int roll, GunPart.Socket socket, float x, float y, float z, @Nullable String part) {
        public String name() {
            return path.getLast();
        }

        public boolean onRail() {
            return socket.faces() != null;
        }

        /** The path with the rail in place of the position on it. */
        public List<String> rail() {
            List<String> rail = new ArrayList<>(path);
            rail.set(rail.size() - 1, GunPart.rail(name()));
            return List.copyOf(rail);
        }
    }

    /** The gun after a change, every part that came off it, and where each of those was. */
    public record Change(PartTree gun, List<String> removed, List<List<String>> from) {
    }

    /** Every socket and rail position on the gun, always in the same order. */
    public static List<Spot> spots(PartTree gun) {
        List<Spot> out = new ArrayList<>();
        for (GunParts.Placed root : GunParts.place(new PartTree(gun.part()))) {
            spots(gun, root, out);
        }
        return out;
    }

    private static void spots(PartTree tree, GunParts.Placed at, List<Spot> out) {
        GunPart part = GunParts.known(tree.part());
        for (String socket : part.sockets().keySet()) {
            spot(tree, part, at, socket, out);
        }
        part.rails().forEach((name, rail) -> {
            for (int i = 0; i < rail.count(); i++) {
                spot(tree, part, at, name + GunPart.POSITION + i, out);
            }
        });
    }

    private static void spot(PartTree tree, GunPart part, GunParts.Placed parent, String socket, List<Spot> out) {
        PartTree on = tree.parts().get(socket);
        GunParts.Placed at = GunParts.on(parent, socket, on == null ? "" : on.part());
        out.add(new Spot(at.path(), tree.part(), parent.roll(), part.socket(socket), at.x(), at.y(), at.z(), on == null ? null : on.part()));
        if (on != null && GunParts.fits(on.part(), tree.part(), socket, parent.roll())) {
            spots(on, at, out);
        }
    }

    private static @Nullable Spot spot(PartTree gun, List<String> path) {
        return spots(gun).stream().filter(s -> s.path().equals(path)).findFirst().orElse(null);
    }

    /** The part at the end of the path, or null. */
    public static @Nullable PartTree at(PartTree gun, List<String> path) {
        PartTree at = gun;
        for (String socket : path) {
            at = at.parts().get(socket);
            if (at == null) {
                return null;
            }
        }
        return at;
    }

    /**
     * Puts a part on a socket, in place of what is there. Whatever was mounted on the old part stays when it fits on the new one.
     * Returns null when the part does not fit, or would run into another part.
     */
    public static @Nullable Change mount(PartTree gun, List<String> path, String part) {
        Spot spot = spot(gun, path);
        return spot == null ? null : mount(gun, spot, part);
    }

    /** The same for a spot from {@link #spots} of this gun. */
    public static @Nullable Change mount(PartTree gun, Spot spot, String part) {
        List<String> path = spot.path();
        if (part.equals(spot.part()) || !GunParts.fits(part, spot.parent(), spot.name(), spot.roll())) {
            return null;
        }
        PartTree old = at(gun, path);
        List<String> removed = new ArrayList<>();
        List<List<String>> from = new ArrayList<>();
        Map<String, PartTree> kept = new LinkedHashMap<>();
        if (old != null) {
            int roll = spot.roll() + GunParts.spin(part, spot.socket());
            removed.add(old.part());
            from.add(path);
            old.parts().forEach((socket, child) -> {
                if (GunParts.fits(child.part(), part, socket, roll)) {
                    kept.put(socket, child);
                } else {
                    collect(child, append(path, socket), removed, from);
                }
            });
        }
        PartTree changed = with(gun, path, new PartTree(part, kept));
        // what no longer has room on the new part's rails comes off
        for (String socket : List.copyOf(kept.keySet())) {
            if (GunPart.position(socket) >= 0 && !clear(changed, append(path, socket))) {
                collect(kept.remove(socket), append(path, socket), removed, from);
                changed = with(gun, path, new PartTree(part, kept));
            }
        }
        return clear(changed, path) ? new Change(changed, List.copyOf(removed), List.copyOf(from)) : null;
    }

    /** Moves a part, with everything mounted on it, to an empty spot. Returns null when it does not fit there or has no room. */
    public static @Nullable PartTree move(PartTree gun, List<String> from, Spot to) {
        PartTree part = from.isEmpty() ? null : at(gun, from);
        if (part == null || to.part() != null || to.path().size() >= from.size() && to.path().subList(0, from.size()).equals(from)
                || !GunParts.fits(part.part(), to.parent(), to.name(), to.roll())) {
            return null;
        }
        PartTree changed = with(with(gun, from, null), to.path(), part);
        int placed = GunParts.place(gun).size();
        return GunParts.place(changed).size() == placed && clear(changed, to.path()) ? changed : null;
    }

    /** Takes a part off, with everything mounted on it. Returns null when nothing is there. */
    public static @Nullable Change unmount(PartTree gun, List<String> path) {
        PartTree old = path.isEmpty() ? null : at(gun, path);
        if (old == null) {
            return null;
        }
        List<String> removed = new ArrayList<>();
        List<List<String>> from = new ArrayList<>();
        collect(old, path, removed, from);
        return new Change(with(gun, path, null), List.copyOf(removed), List.copyOf(from));
    }

    /** The socket magazines go in, on the gun itself or on one of its parts. */
    public static @Nullable Spot magazine(PartTree gun) {
        for (Spot spot : spots(gun)) {
            if (!spot.onRail() && GunParts.all().values().stream().anyMatch(p -> p.capacity() > 0 && p.slots().contains(spot.socket().accepts()))) {
                return spot;
            }
        }
        return null;
    }

    /** The required sockets that are empty. A gun works only when there are none. */
    public static List<Spot> missing(PartTree gun) {
        return spots(gun).stream().filter(s -> s.socket().required() && s.part() == null).toList();
    }

    private static void collect(PartTree tree, List<String> path, List<String> out, List<List<String>> from) {
        out.add(tree.part());
        from.add(path);
        tree.parts().forEach((socket, child) -> collect(child, append(path, socket), out, from));
    }

    private static PartTree with(PartTree tree, List<String> path, @Nullable PartTree part) {
        Map<String, PartTree> parts = new LinkedHashMap<>(tree.parts());
        String socket = path.getFirst();
        PartTree next = path.size() == 1 ? part : with(parts.get(socket), path.subList(1, path.size()), part);
        if (next == null) {
            parts.remove(socket);
        } else {
            parts.put(socket, next);
        }
        return new PartTree(tree.part(), parts);
    }

    private static List<String> append(List<String> path, String socket) {
        List<String> out = new ArrayList<>(path);
        out.add(socket);
        return out;
    }

    /** What is mounted at the path runs into nothing else on the gun, and no muzzle device sits inside a handguard. */
    private static boolean clear(PartTree gun, List<String> path) {
        List<GunParts.Placed> moved = new ArrayList<>();
        List<GunParts.Placed> rest = new ArrayList<>();
        for (GunParts.Placed at : GunParts.place(gun)) {
            (at.path().size() >= path.size() && at.path().subList(0, path.size()).equals(path) ? moved : rest).add(at);
        }
        for (GunParts.Placed a : moved) {
            for (GunParts.Placed b : rest) {
                if (GunParts.clash(a, b)) {
                    return false;
                }
            }
        }
        return muzzleClears(gun);
    }

    private static boolean muzzleClears(PartTree tree) {
        PartTree barrel = tree.parts().get("barrel");
        PartTree handguard = tree.parts().get("handguard");
        if (barrel != null && handguard != null && barrel.parts().containsKey("muzzle") && !muzzleClears(length(handguard), length(barrel))) {
            return false;
        }
        return tree.parts().values().stream().allMatch(GunBuild::muzzleClears);
    }

    static boolean muzzleClears(float handguard, float barrel) {
        return handguard <= barrel - MUZZLE_ROOM;
    }

    private static float length(PartTree tree) {
        GunPart part = GunParts.known(tree.part());
        return part == null ? 0 : part.length();
    }
}
