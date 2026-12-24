package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.BarelyCoreClient;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.ModInfo;
import com.itmecasey.oa.bench.FieldStripPayload;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.resources.Identifier;

/** The client half of {@link com.itmecasey.oa.OperatorsArmory}. */
public final class OaClient {
    private OaClient() {
    }

    public static void init() {
        BarelyCoreClient.screen(GunsmithMenu.TYPE, GunsmithScreen::new);
        BarelyCoreClient.blockEntityRenderer(ModContent::benchType, context -> new WorkbenchRenderer());
        // core-bypass: the key that BarelyCoreClient.keyMapping takes
        BarelyCoreClient.keyMapping(new KeyMapping("key.oa.field_strip", InputConstants.KEY_V, KeyMapping.Category.register(Identifier.fromNamespaceAndPath(ModInfo.ID, "main"))),
                minecraft -> BarelyCorePayloads.sendToServer(FieldStripPayload.INSTANCE));
    }
}
