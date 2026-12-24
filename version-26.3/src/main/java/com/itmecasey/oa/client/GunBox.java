package com.itmecasey.oa.client;

import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;

/** The space a whole gun takes up, in model units from its root's seam. */
record GunBox(GunPart.Bounds bounds) {
    static GunBox of(PartTree gun) {
        return new GunBox(GunParts.place(gun).stream().map(GunParts.Placed::bounds).reduce((a, b) -> new GunPart.Bounds(Math.min(a.x0(), b.x0()), Math.min(a.y0(), b.y0()),
                Math.min(a.z0(), b.z0()), Math.max(a.x1(), b.x1()), Math.max(a.y1(), b.y1()), Math.max(a.z1(), b.z1()))).orElse(new GunPart.Bounds(-1, -1, -1, 1, 1, 1)));
    }

    float x1() {
        return bounds.x1();
    }

    float width() {
        return bounds.x1() - bounds.x0();
    }

    float bottom() {
        return bounds.y0();
    }

    float back() {
        return bounds.z1();
    }

    float height() {
        return bounds.y1() - bounds.y0();
    }

    float length() {
        return bounds.z1() - bounds.z0();
    }

    float middleY() {
        return (bounds.y0() + bounds.y1()) / 2;
    }

    float middleZ() {
        return (bounds.z0() + bounds.z1()) / 2;
    }
}
