package com.itmecasey.oa;

import java.util.List;

/** Every sound the mod plays. Which files they are is in {@code sounds.json}. */
public final class SoundNames {
    public static final List<String> ALL = List.of("shot_iw4", "shot_zk47", "shot_m9c", "shot_suppressed", "dry", "rack", "magazine_out", "magazine_in", "load_round", "mode", "hit",
            "bench_mount", "bench_remove", "bench_make", "clean");

    private SoundNames() {
    }
}
