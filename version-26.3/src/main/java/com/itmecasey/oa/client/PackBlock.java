package com.itmecasey.oa.client;

import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.PackRules;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackRepository;

/** Leaves out the player's own resource packs in a world that blocks them. The player's choice of packs stays saved and loads again afterward. */
public final class PackBlock {
    private static boolean on;

    private PackBlock() {
    }

    static void tick(Minecraft minecraft) {
        boolean now = minecraft.level != null && OaConfig.blockPacks.get();
        if (now == on) {
            return;
        }
        on = now;
        if (!minecraft.getResourcePackRepository().getSelectedPacks().stream().allMatch(PackBlock::allowed)) {
            minecraft.reloadResourcePacks();
        }
    }

    /** The packs to load, in place of all the selected ones. */
    public static List<PackResources> open(PackRepository packs) {
        return on ? packs.getSelectedPacks().stream().filter(PackBlock::allowed).flatMap(Pack::open).toList() : packs.openAllSelected();
    }

    private static boolean allowed(Pack pack) {
        return PackRules.allowed(pack.getId(), pack.getPackSource(), pack.isRequired());
    }
}
