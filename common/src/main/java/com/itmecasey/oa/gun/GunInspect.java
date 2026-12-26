package com.itmecasey.oa.gun;

/**
 * Pure-Java procedural pose curves for first-person weapon inspection (Tarkov-style)
 * and distinct additive jam-clearing flair for misfire, stovepipe, and double feed.
 * Zero-NaN and strictly neutral ({@link Pose#ZERO}) at endpoints {@code progress <= 0} and {@code >= 1}.
 */
public final class GunInspect {
    /** Total duration of a full weapon inspect sequence, in ticks (~3.2 seconds at 20 TPS). */
    public static final int INSPECT_TICKS = 64;

    /**
     * Additive first-person pose offset.
     * Translations are in blocks (X mirrored by hand), rotations are in degrees (Y and Z mirrored by hand).
     */
    public record Pose(float tx, float ty, float tz, float rx, float ry, float rz) {
        public static final Pose ZERO = new Pose(0.0F, 0.0F, 0.0F, 0.0F, 0.0F, 0.0F);
    }

    private record Keyframe(float at, Pose pose) {
    }

    private static final Keyframe[] INSPECT_KEYS = {
            new Keyframe(0.00F, Pose.ZERO),
            new Keyframe(0.16F, new Pose(-0.040F, 0.055F, 0.060F, 10.0F, 6.0F, 12.0F)),
            new Keyframe(0.42F, new Pose(-0.100F, 0.060F, 0.090F, 14.0F, 22.0F, 32.0F)),
            new Keyframe(0.72F, new Pose(0.040F, 0.070F, 0.080F, 18.0F, -28.0F, -42.0F)),
            new Keyframe(0.86F, new Pose(-0.020F, 0.030F, 0.030F, 6.0F, -6.0F, -8.0F)),
            new Keyframe(1.00F, Pose.ZERO)
    };

    private GunInspect() {
    }

    /**
     * Samples the weapon inspect curve at normalized {@code progress} in {@code [0, 1]}:
     * raise slightly -> cant left (left receiver) -> roll right (ejection port/chamber) -> slight tilt back -> idle.
     */
    public static Pose inspect(float progress) {
        if (!Float.isFinite(progress) || progress <= 0.0F || progress >= 1.0F) {
            return Pose.ZERO;
        }
        for (int i = 0; i < INSPECT_KEYS.length - 1; i++) {
            Keyframe a = INSPECT_KEYS[i];
            Keyframe b = INSPECT_KEYS[i + 1];
            if (progress <= b.at()) {
                float span = Math.max(1e-6F, b.at() - a.at());
                float t = smoothstep((progress - a.at()) / span);
                return lerp(a.pose(), b.pose(), t);
            }
        }
        return Pose.ZERO;
    }

    /**
     * Returns subtle distinct additive pose offsets while clearing a jammed gun:
     * <ul>
     *   <li>{@link GunState.Jam#MISFIRE}: sharp tap-rack jolt</li>
     *   <li>{@link GunState.Jam#STOVEPIPE}: canted look at ejection port + shake</li>
     *   <li>{@link GunState.Jam#DOUBLE_FEED}: deeper tilt toward magwell/port</li>
     * </ul>
     */
    public static Pose jamFlair(GunState.Jam jam, float progress) {
        if (jam == null || jam == GunState.Jam.NONE || !Float.isFinite(progress) || progress <= 0.0F || progress >= 1.0F) {
            return Pose.ZERO;
        }
        float env = smoothstep(progress / 0.15F) * smoothstep((1.0F - progress) / 0.18F);
        return switch (jam) {
            case MISFIRE -> {
                float tap = bump(progress, 0.22F, 0.11F);
                float jolt = bump(progress, 0.55F, 0.13F);
                yield new Pose(
                        0.015F * jolt * env,
                        (0.048F * tap - 0.028F * jolt) * env,
                        (-0.025F * tap + 0.055F * jolt) * env,
                        (8.0F * tap - 11.0F * jolt) * env,
                        -4.0F * jolt * env,
                        (-6.0F * tap + 8.0F * jolt) * env
                );
            }
            case STOVEPIPE -> {
                float look = bump(progress, 0.44F, 0.36F);
                float shake = (float) Math.sin(progress * Math.PI * 10.0) * env;
                yield new Pose(
                        (0.055F * look + 0.014F * shake) * env,
                        (0.032F * look + 0.008F * shake) * env,
                        0.035F * look * env,
                        (10.0F * look + 2.5F * shake) * env,
                        (-24.0F * look + 3.5F * shake) * env,
                        (-30.0F * look + 5.5F * shake) * env
                );
            }
            case DOUBLE_FEED -> {
                float tilt = bump(progress, 0.48F, 0.42F);
                float tug = bump(progress, 0.35F, 0.15F) + 0.8F * bump(progress, 0.72F, 0.15F);
                yield new Pose(
                        -0.075F * tilt * env,
                        (-0.058F * tilt - 0.020F * tug) * env,
                        (0.068F * tilt + 0.028F * tug) * env,
                        (22.0F * tilt + 5.0F * tug) * env,
                        18.0F * tilt * env,
                        (-18.0F * tilt - 6.0F * tug) * env
                );
            }
            default -> Pose.ZERO;
        };
    }

    private static Pose lerp(Pose a, Pose b, float t) {
        return new Pose(
                a.tx() + (b.tx() - a.tx()) * t,
                a.ty() + (b.ty() - a.ty()) * t,
                a.tz() + (b.tz() - a.tz()) * t,
                a.rx() + (b.rx() - a.rx()) * t,
                a.ry() + (b.ry() - a.ry()) * t,
                a.rz() + (b.rz() - a.rz()) * t
        );
    }

    private static float clamp01(float x) {
        return x < 0.0F ? 0.0F : Math.min(1.0F, x);
    }

    private static float smoothstep(float x) {
        float c = clamp01(x);
        return c * c * (3.0F - 2.0F * c);
    }

    private static float bump(float p, float at, float width) {
        return smoothstep(1.0F - Math.abs(p - at) / width);
    }
}
