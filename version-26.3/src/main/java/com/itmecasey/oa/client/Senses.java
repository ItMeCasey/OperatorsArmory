package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.OaConfig;
import com.itmecasey.oa.fire.Hearing;
import com.itmecasey.oa.gun.AimPunch;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;

/** What the player hears of steps and through headsets, their own heavy breathing, and bullets going past. */
public final class Senses {
    private static int pressed;
    private static float pressedBy;
    private static int breath;
    private static double crept;
    private static final AimPunch PUNCH = new AimPunch();
    private static int lastHurtTime;
    private static float lastHealth = -1F;
    private static long punchFrameAt;
    private static long punchSeq;
    private static final int MAX_RECENT_SOUNDS = 8;
    private static final long SOUND_TTL_MS = 4000L;
    private static final Deque<RecentSound> RECENT_SOUNDS = new ArrayDeque<>();

    private record RecentSound(String label, long atMs) {
    }

    private Senses() {
    }

    static void reset() {
        pressed = 0;
        pressedBy = 0;
        breath = 0;
        crept = 0;
        lastHurtTime = 0;
        lastHealth = -1F;
        punchFrameAt = 0;
        PUNCH.reset();
        synchronized (RECENT_SOUNDS) {
            RECENT_SOUNDS.clear();
        }
    }

    static void nearMiss(float closeness) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (player == null) {
            return;
        }
        minecraft.level.playLocalSound(player.getX(), player.getEyeY(), player.getZ(), ModContent.sound("crack"), SoundSource.PLAYERS, .4F + .6F * closeness, .9F + player.getRandom().nextFloat() * .2F, false);
        float jerk = (float) (closeness * OaConfig.flinch.get());
        // a jerk of the head in no particular direction
        player.setXRot(player.getXRot() + (player.getRandom().nextFloat() - .5F) * 2 * jerk);
        player.setYRot(player.getYRot() + (player.getRandom().nextFloat() - .5F) * 2 * jerk);
        pressed = 30;
        pressedBy = Math.max(pressedBy, closeness);
    }

    static void tick(Minecraft minecraft) {
        LocalPlayer player = minecraft.player;
        if (player == null || minecraft.isPaused()) {
            return;
        }
        if (pressed > 0 && --pressed == 0) {
            pressedBy = 0;
        }
        float health = player.getHealth();
        if (OaConfig.aimPunch.get()) {
            if (player.hurtTime > lastHurtTime && lastHealth >= 0F) {
                float delta = lastHealth - health;
                float damage = delta > 0.05F ? delta : 1.5F;
                boolean heavy = damage >= 6.0F;
                long seed = player.tickCount * 0x9E3779B97F4A7C15L ^ (++punchSeq * 0xBF58476D1CE4E5B9L) ^ player.getId();
                PUNCH.impulse(damage, heavy, seed);
            }
        } else {
            PUNCH.reset();
        }
        lastHurtTime = player.hurtTime;
        lastHealth = health;
        if (Body.winded() && OaConfig.panting.get() && --breath <= 0) {
            breath = 24;
            minecraft.level.playLocalSound(player.getX(), player.getEyeY(), player.getZ(), ModContent.sound("pant"), SoundSource.PLAYERS, 1F, 1, false);
        }
        // the game is silent for a crouching step; one's own are always heard
        if (player.isCrouching() && player.onGround()) {
            crept += player.getKnownMovement().horizontalDistance();
            if (crept > 1.4) {
                crept = 0;
                var ground = minecraft.level.getBlockState(player.getOnPos()).getSoundType();
                minecraft.level.playLocalSound(player.getX(), player.getY(), player.getZ(), ground.getStepSound(), SoundSource.PLAYERS, (float) (.12 * OaConfig.ownSteps.get()), ground.getPitch(), false);
            }
        }
    }

    /** The factor on the volume of a sound that is about to play here. */
    public static float volume(SoundInstance sound) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (player == null || sound.isRelative()) {
            return 1;
        }
        String path = sound.getIdentifier().getPath();
        boolean step = path.endsWith(".step");
        float by = 1;
        if (step) {
            Player walker = null;
            for (Player other : minecraft.level.players()) {
                if (other.distanceToSqr(sound.getX(), sound.getY(), sound.getZ()) < 2.25) {
                    walker = other;
                    break;
                }
            }
            if (walker == player) {
                by = OaConfig.ownSteps.get().floatValue();
            } else {
                by = OaConfig.otherSteps.get().floatValue();
            }
            if (walker != null) {
                by *= walker.isSprinting() ? 1.5F : walker.isCrouching() ? .4F : 1;
            }
        }
        int tier = Hearing.tier(player);
        if (tier >= 2) {
            float boost = 1 + (tier == 2 ? .6F : 1.2F) * OaConfig.headsetBoost.get().floatValue();
            if (step || path.contains("door") || path.startsWith("entity.") && (path.endsWith(".ambient") || path.endsWith(".hurt")) || path.startsWith("magazine_") || path.startsWith("rack") || path.startsWith("brush_")
                    || path.equals("twig") || path.equals("step_rattle") || path.startsWith("weather.")) {
                by *= boost;
            }
        }
        if (OaConfig.soundDebug.get()) {
            long nowMs = System.currentTimeMillis();
            double dist = Math.sqrt(player.distanceToSqr(sound.getX(), sound.getY(), sound.getZ()));
            String id = sound.getIdentifier().toString();
            String label = String.format(Locale.ROOT, "%s  v=%.2f p=%.2f %.1fm", id, sound.getVolume() * by, sound.getPitch(), dist);
            synchronized (RECENT_SOUNDS) {
                while (RECENT_SOUNDS.size() >= MAX_RECENT_SOUNDS) {
                    RECENT_SOUNDS.removeFirst();
                }
                RECENT_SOUNDS.addLast(new RecentSound(label, nowMs));
            }
        }
        return by;
    }

    /** How much of the view is left while bullets crack past. */
    public static float view() {
        return 1 - (OaConfig.suppressionEdges.get() ? .08F * pressedBy * Math.min(1, pressed / 10F) : 0);
    }

    /** Advances and returns the current aim-punch camera angle offsets (degrees). */
    public static AimPunch.Offsets punchFrame() {
        if (!OaConfig.aimPunch.get()) {
            if (PUNCH.isActive()) {
                PUNCH.reset();
            }
            punchFrameAt = 0;
            return AimPunch.Offsets.ZERO;
        }
        long now = System.nanoTime();
        if (punchFrameAt != 0) {
            float dt = (now - punchFrameAt) / 1.0e9F;
            if (dt > 0.05F) {
                dt = 0.05F;
            }
            PUNCH.tick(dt);
        }
        punchFrameAt = now;
        return PUNCH.offsets();
    }

    /** Dark edges: out of breath, or under fire. Plus optional live sound ID debug overlay. */
    static void draw(Canvas canvas, float partialTick) {
        int width = canvas.raw().guiWidth();
        int height = canvas.raw().guiHeight();
        float dark = OaConfig.suppressionEdges.get() ? pressedBy * Math.min(1, pressed / 10F) : 0;
        if (Body.winded() && OaConfig.panting.get()) {
            dark = Math.max(dark, .6F);
        }
        if (dark > 0) {
            int deep = height / 4;
            // thin frames, darkest at the rim
            for (int i = 0; i < 12; i++) {
                int in = i * deep / 12;
                int next = (i + 1) * deep / 12;
                int shade = (int) (200 * dark * (1 - i / 12F) * (1 - i / 12F)) << 24;
                canvas.fill(in, in, width - in, next, shade);
                canvas.fill(in, height - next, width - in, height - in, shade);
                canvas.fill(in, next, next, height - next, shade);
                canvas.fill(width - next, next, width - in, height - next, shade);
            }
        }
        if (OaConfig.soundDebug.get()) {
            long nowMs = System.currentTimeMillis();
            java.util.List<String> lines = new java.util.ArrayList<>();
            synchronized (RECENT_SOUNDS) {
                RECENT_SOUNDS.removeIf(entry -> nowMs - entry.atMs() > SOUND_TTL_MS);
                for (RecentSound entry : RECENT_SOUNDS) {
                    lines.add(entry.label());
                }
            }
            if (!lines.isEmpty()) {
                int y = 6;
                for (int i = lines.size() - 1; i >= 0; i--) {
                    String text = lines.get(i);
                    int tw = canvas.font().width(text);
                    int x = width - tw - 8;
                    canvas.fill(x - 3, y - 1, width - 5, y + 9, 0x99101210);
                    canvas.text(Component.literal(text), x, y, i == lines.size() - 1 ? 0xFFF0A020 : 0xFFE0DCD4);
                    y += 11;
                }
            }
        }
    }
}
