package com.itmecasey.oa.compat.smwti;

import com.itmecasey.oa.compat.LookAt;
import com.itmecasey.smwti.api.CommonRegistration;
import com.itmecasey.smwti.api.ISmwtiPlugin;
import com.itmecasey.smwti.api.SmwtiPlugin;

/** Show Me What This Is finds this by its annotation, so nothing here loads without it. */
@SmwtiPlugin
public class ArmorySmwtiPlugin implements ISmwtiPlugin {
    @Override
    public void register(CommonRegistration registration) {
        registration.serverBlock((tooltip, level, pos, entity, detailed) -> {
            LookAt.Lines lines = LookAt.of(entity);
            if (lines != null) {
                tooltip.item(lines.gun(), lines.name());
                lines.more().forEach(tooltip::add);
            }
        });
    }
}
