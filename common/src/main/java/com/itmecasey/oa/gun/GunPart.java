package com.itmecasey.oa.gun;

import java.util.List;
import java.util.Map;

/**
 * What a part is: the slots it fits, and where other parts mount on it. Positions are in units of 15 mm from the part's own seam:
 * -Z is the muzzle, +Y up, +X the right side. {@code gun} is set only on the part a gun is built on.
 */
public record GunPart(String id, String gun, List<String> slots, Map<String, Socket> sockets) {
    public record Socket(float x, float y, float z, String accepts) {
    }

    public boolean isRoot() {
        return !gun.isEmpty();
    }
}
