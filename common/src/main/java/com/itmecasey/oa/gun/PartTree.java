package com.itmecasey.oa.gun;

import java.util.Collections;
import java.util.Map;
import java.util.TreeMap;

/** A part and what is mounted on each of its sockets. Never changes; swapping a part makes a new tree. */
public record PartTree(String part, Map<String, PartTree> parts) {
    public PartTree {
        parts = Collections.unmodifiableMap(new TreeMap<>(parts));
    }

    public PartTree(String part) {
        this(part, Map.of());
    }
}
