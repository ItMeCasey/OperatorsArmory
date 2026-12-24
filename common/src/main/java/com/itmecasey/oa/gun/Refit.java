package com.itmecasey.oa.gun;

import java.util.ArrayList;
import java.util.List;
import java.util.TreeSet;

/** The way from one build to another of the same gun: what comes off, and what goes on after that, in this order. */
public record Refit(List<List<String>> off, List<Step> on, List<String> spare) {
    /** A part and the socket it goes on. */
    public record Step(List<String> path, String part) {
    }

    /** {@code spare} is every part that comes off, with those mounted on it. */
    public static Refit between(PartTree now, PartTree wanted) {
        Refit out = new Refit(new ArrayList<>(), new ArrayList<>(), new ArrayList<>());
        out.compare(now, wanted, List.of());
        return out;
    }

    private void compare(PartTree now, PartTree wanted, List<String> path) {
        TreeSet<String> sockets = new TreeSet<>(now.parts().keySet());
        sockets.addAll(wanted.parts().keySet());
        for (String socket : sockets) {
            PartTree has = now.parts().get(socket);
            PartTree wants = wanted.parts().get(socket);
            List<String> at = new ArrayList<>(path);
            at.add(socket);
            if (has != null && wants != null && has.part().equals(wants.part())) {
                compare(has, wants, at);
                continue;
            }
            if (has != null) {
                off.add(at);
                parts(has, spare);
            }
            if (wants != null) {
                mount(wants, at);
            }
        }
    }

    private void mount(PartTree part, List<String> at) {
        on.add(new Step(at, part.part()));
        part.parts().forEach((socket, child) -> {
            List<String> next = new ArrayList<>(at);
            next.add(socket);
            mount(child, next);
        });
    }

    private static void parts(PartTree tree, List<String> out) {
        out.add(tree.part());
        tree.parts().values().forEach(child -> parts(child, out));
    }
}
