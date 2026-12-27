package com.itmecasey.oa.gun;

/**
 * Pure simulation of an optical scope eye box and exit-pupil shadow.
 * The reticle stays centered where the round lands; rapid turns, strafing, recoil,
 * and fatigue drift the ocular shadow off-axis and pinch the eye relief.
 */
public final class EyeBox {
    public static final double MAX_OFFSET = 0.28;
    public static final double MAX_PINCH = 0.42;

    private double x;
    private double y;
    private double vx;
    private double vy;
    private double pinch;
    private double lastYaw;
    private double lastPitch;
    private boolean primed;

    public void reset() {
        x = y = vx = vy = pinch = 0.0;
        primed = false;
    }

    public double x() {
        return x;
    }

    public double y() {
        return y;
    }

    public double pinch() {
        return pinch;
    }

    /** Advances the eye-box shadow from the shooter's turn rate, movement, recoil, and fatigue. */
    public void step(double dt, double yaw, double pitch, double moveX, double moveZ, double recoil, double shake, float magnification) {
        if (dt <= 0.0 || !Double.isFinite(dt)) {
            return;
        }
        dt = Math.min(dt, 0.1);
        if (!primed) {
            lastYaw = yaw;
            lastPitch = pitch;
            primed = true;
        }

        double dyaw = wrapDegrees(yaw - lastYaw);
        double dpitch = pitch - lastPitch;
        lastYaw = yaw;
        lastPitch = pitch;

        double yawRate = dyaw / dt;
        double pitchRate = dpitch / dt;

        // Higher magnification narrows the exit pupil and makes the eye box tighter/less forgiving.
        double tight = clamp(0.62 + (Math.max(1.0F, magnification) - 1.0) * 0.11, 0.62, 1.55);

        double targetX = clamp((-yawRate * 0.0014 - moveX * 0.22) * tight, -MAX_OFFSET, MAX_OFFSET);
        double targetY = clamp((-pitchRate * 0.0014 - moveZ * 0.10 - recoil * 0.09) * tight, -MAX_OFFSET, MAX_OFFSET);

        // Gently damped spring so the shadow trails real head/stock inertia cleanly.
        double stiffness = 92.0;
        double damping = 16.5;
        vx += (targetX - x) * stiffness * dt - vx * damping * dt;
        vy += (targetY - y) * stiffness * dt - vy * damping * dt;
        x = clamp(x + vx * dt, -MAX_OFFSET, MAX_OFFSET);
        y = clamp(y + vy * dt, -MAX_OFFSET, MAX_OFFSET);

        double speed = Math.hypot(moveX, moveZ);
        double turnMag = Math.hypot(yawRate, pitchRate);
        double targetPinch = clamp((recoil * 0.26 + speed * 0.18 + turnMag * 0.0011 + Math.max(0.0, shake - 1.0) * 0.06) * tight, 0.0, MAX_PINCH);
        double lerp = 1.0 - Math.exp(-12.0 * dt);
        pinch += (targetPinch - pinch) * lerp;
    }

    private static double wrapDegrees(double deg) {
        double wrapped = deg % 360.0;
        if (wrapped >= 180.0) {
            wrapped -= 360.0;
        } else if (wrapped < -180.0) {
            wrapped += 360.0;
        }
        return wrapped;
    }

    private static double clamp(double v, double min, double max) {
        return Math.max(min, Math.min(max, v));
    }
}
