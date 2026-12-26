package com.itmecasey.oa.gun;

/** What a sight can be set to, and how high the barrel then has to point. */
public final class Zero {
    /** One click of windage, in radians. */
    public static final double CLICK = .0005;
    public static final int CLICKS = 40;
    private static final int[] CLOSE = {25, 50, 100, 200, 300};
    private static final int[] LOW = {50, 100, 200, 300, 400};
    private static final int[] FAR = {100, 200, 300, 400, 500, 600, 800, 1000};

    private Zero() {
    }

    /** The distances a sight of this magnification has. */
    public static int[] distances(float zoom) {
        return zoom <= 1 ? CLOSE : zoom <= 2 ? LOW : FAR;
    }

    /** What a sight nobody touched is set to. */
    public static int usual(float zoom) {
        return zoom <= 2 ? 50 : 100;
    }

    /** The next distance up or down from the one set, staying on the sight's own. */
    public static int step(float zoom, int set, int way) {
        int[] all = distances(zoom);
        int at = 0;
        for (int i = 0; i < all.length; i++) {
            if (Math.abs(all[i] - set) < Math.abs(all[at] - set)) {
                at = i;
            }
        }
        return all[Math.clamp(at + way, 0, all.length - 1)];
    }

    /**
     * The angle upward, in radians, that makes a bullet cross the line of sight {@code far} blocks away. {@code speed} is in blocks a tick and
     * {@code drag} the share lost each block. It flies as the game moves it: a stretch, then slower and lower.
     */
    public static double elevation(double speed, double drag, double far) {
        return elevation(speed, drag, far, Flight.GRAVITY);
    }

    public static double elevation(double speed, double drag, double far, double gravity) {
        double angle = 0;
        // twice is enough for the angle to settle
        for (int turn = 0; turn < 3; turn++) {
            double x = 0;
            double y = 0;
            double vx = speed * Math.cos(angle);
            double vy = speed * Math.sin(angle);
            for (int tick = 0; tick < 200 && vx > 1e-3; tick++) {
                if (x + vx >= far) {
                    y += vy * (far - x) / vx;
                    x = far;
                    break;
                }
                x += vx;
                y += vy;
                double slower = Math.exp(-drag * Math.hypot(vx, vy));
                vx *= slower;
                vy = vy * slower - gravity;
            }
            if (x < far) {
                break;
            }
            angle -= Math.atan(y / far);
        }
        return angle;
    }
}
