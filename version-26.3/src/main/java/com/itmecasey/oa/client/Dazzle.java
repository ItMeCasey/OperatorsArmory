package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.fire.FlashPayload;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;

/** What a flashbang does to the player's own eyes and ears. */
public final class Dazzle {
    private static final int WHITE = 0xFFFFFF;
    private static final int DARK = 0x101012;
    /** The share of the time in which nothing at all is seen or heard. */
    private static final float WHOLE = .4F;

    private static int blind;
    private static int blindFrom = 1;
    private static int deaf;
    private static int deafFrom = 1;
    private static float muffled;

    private Dazzle() {
    }

    static void reset() {
        blind = deaf = 0;
        muffle(0);
    }

    static void hit(FlashPayload flash) {
        if (flash.blind() > blind) {
            blind = blindFrom = flash.blind();
        }
        if (flash.deaf() > deaf) {
            deaf = deafFrom = flash.deaf();
            if (deaf > 20) {
                Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(ModContent.sound("ringing"), 1, Math.min(1, deaf / 80F)));
            }
        }
    }

    static void tick(Minecraft minecraft) {
        if (minecraft.isPaused()) {
            return;
        }
        blind = Math.max(0, blind - 1);
        deaf = Math.max(0, deaf - 1);
        muffle(left(deaf, deafFrom));
    }

    /** How strong it still is, from 1 to 0. */
    private static float left(float ticks, float from) {
        float rest = Mth.clamp(ticks / from / (1 - WHOLE), 0, 1);
        return rest * rest * (3 - 2 * rest) * Math.min(1, from / 30);
    }

    private static void muffle(float by) {
        if (by == muffled) {
            return;
        }
        muffled = by;
        for (SoundSource source : SoundSource.values()) {
            // the game fades music itself, and the ringing is a sound of the interface
            if (source != SoundSource.MASTER && source != SoundSource.MUSIC && source != SoundSource.UI) {
                Minecraft.getInstance().getSoundManager().updateCategoryVolume(source, 1 - .94F * by);
            }
        }
    }

    static void draw(Canvas canvas, float partialTick) {
        if (blind > 0) {
            int alpha = Math.round(255 * left(blind - partialTick, blindFrom));
            canvas.fill(0, 0, canvas.raw().guiWidth(), canvas.raw().guiHeight(), alpha << 24 | (OaConfig.darkFlash.get() ? DARK : WHITE));
        }
    }
}
