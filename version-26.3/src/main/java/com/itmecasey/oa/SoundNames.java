package com.itmecasey.oa;

import java.util.List;

/** Every sound the mod plays. Which files they are is in {@code sounds.json}. */
public final class SoundNames {
    public static final List<String> ALL = List.of("shot_iw4", "shot_zk47", "shot_m9c", "shot_g12", "shot_m9k", "shot_ap30", "shot_iw10", "shot_iw60", "shot_r6", "shot_lm95", "shot_dh2", "shot_lm92", "suppressed_5_8x42", "suppressed_5_8x21", "rack_lm95", "rack_dh2", "rack_lm92",
            "suppressed_5_56x45", "suppressed_7_62x39", "suppressed_9x19", "suppressed_7_62x51", "suppressed_357_magnum", "suppressed_12_gauge", "shot_suppressed",
            "dry", "rack", "rack_iw4", "rack_zk47", "rack_m9c", "rack_m9k", "rack_iw10", "rack_iw60", "rack_g12", "rack_ap30", "magazine_out", "magazine_in",
            "magazine_out_m9k", "magazine_out_ap30", "magazine_out_iw10", "magazine_out_iw60", "magazine_in_m9k", "magazine_in_ap30", "magazine_in_iw10",
            "magazine_in_iw60", "cylinder_out", "cylinder_in", "load_round_g12", "load_round_r6", "load_round", "case_rifle", "case_pistol", "case_shell", "mode", "hit",
            "bench_mount", "bench_remove", "bench_make", "clean", "pin", "throw", "bounce", "frag", "flash", "smoke", "smoke_hiss", "ringing",
            "swing", "swing_heavy", "slash", "cut", "stab", "chop", "blunt", "butt", "pry", "breach",
            "target_steel", "target_paper", "target_paint",
            "armor_stop", "armor_pierce", "armor_on", "clothes_on", "goggles");

    private SoundNames() {
    }
}
