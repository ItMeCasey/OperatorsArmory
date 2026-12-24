package com.itmecasey.oa.compat.jade;

import com.itmecasey.oa.Ids;
import com.itmecasey.oa.bench.GunsmithWorkbenchBlock;
import com.itmecasey.oa.compat.LookAt;
import net.minecraft.resources.Identifier;
import snownee.jade.api.BlockAccessor;
import snownee.jade.api.IComponentProvider;
import snownee.jade.api.ITooltip;
import snownee.jade.api.IWailaClientRegistration;
import snownee.jade.api.IWailaPlugin;
import snownee.jade.api.WailaPlugin;
import snownee.jade.api.config.IPluginConfig;
import snownee.jade.api.ui.JadeUI;

/** Jade finds this by its annotation, so nothing here loads without it. Clients already know the gun on a bench. */
@WailaPlugin
public class ArmoryJadePlugin implements IWailaPlugin {
    private enum Bench implements IComponentProvider<BlockAccessor> {
        INSTANCE;

        @Override
        public void appendTooltip(ITooltip tooltip, BlockAccessor accessor, IPluginConfig config) {
            LookAt.Lines lines = LookAt.of(accessor.getBlockEntity());
            if (lines != null) {
                tooltip.add(JadeUI.smallItem(lines.gun()));
                tooltip.append(lines.name());
                lines.more().forEach(tooltip::add);
            }
        }

        @Override
        public Identifier getUid() {
            return Ids.id("gunsmith_workbench");
        }
    }

    @Override
    public void registerClient(IWailaClientRegistration registration) {
        registration.registerBlockComponent(Bench.INSTANCE, GunsmithWorkbenchBlock.class);
    }
}
