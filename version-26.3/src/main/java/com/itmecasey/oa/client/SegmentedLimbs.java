package com.itmecasey.oa.client;

import com.itmecasey.oa.OaConfig;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.core.Direction;
import org.joml.Vector3f;
import org.jspecify.annotations.Nullable;

/**
 * Shared constants, cube-splitting math, and optional external bend-offset hooks for segmented elbow and knee joints.
 */
public final class SegmentedLimbs {
    public static final String RIGHT_FOREARM = "oa_right_forearm";
    public static final String LEFT_FOREARM = "oa_left_forearm";
    public static final String RIGHT_SHIN = "oa_right_shin";
    public static final String LEFT_SHIN = "oa_left_shin";

    public static final String RIGHT_SLEEVE_LOWER = "oa_right_sleeve_lower";
    public static final String LEFT_SLEEVE_LOWER = "oa_left_sleeve_lower";
    public static final String RIGHT_PANTS_LOWER = "oa_right_pants_lower";
    public static final String LEFT_PANTS_LOWER = "oa_left_pants_lower";

    /** Elbow Y offset relative to {@code rightArm}/{@code leftArm} pivot (arm box is y -2..10, split at y=4 = world y=18). */
    public static final float ELBOW_PIVOT_Y = 4.0F;
    /** Knee Y offset relative to {@code rightLeg}/{@code leftLeg} pivot (leg box is y 0..12, split at y=6 = world y=6). */
    public static final float KNEE_PIVOT_Y = 6.0F;

    /** Optional additive bend hooks for other mods (e.g., limp knee bend or item-use elbow bend). */
    private static volatile float extraRightElbowX;
    private static volatile float extraLeftElbowX;
    private static volatile float extraRightKneeX;
    private static volatile float extraLeftKneeX;

    private SegmentedLimbs() {
    }

    public static boolean enabled() {
        return OaConfig.segmentedLimbs.get();
    }

    public static float extraRightElbowX() {
        return extraRightElbowX;
    }

    public static void setExtraRightElbowX(float radians) {
        extraRightElbowX = Float.isFinite(radians) ? radians : 0.0F;
    }

    public static float extraLeftElbowX() {
        return extraLeftElbowX;
    }

    public static void setExtraLeftElbowX(float radians) {
        extraLeftElbowX = Float.isFinite(radians) ? radians : 0.0F;
    }

    public static float extraRightKneeX() {
        return extraRightKneeX;
    }

    public static void setExtraRightKneeX(float radians) {
        extraRightKneeX = Float.isFinite(radians) ? radians : 0.0F;
    }

    public static float extraLeftKneeX() {
        return extraLeftKneeX;
    }

    public static void setExtraLeftKneeX(float radians) {
        extraLeftKneeX = Float.isFinite(radians) ? radians : 0.0F;
    }

    public static void clearExtraBends() {
        extraRightElbowX = 0.0F;
        extraLeftElbowX = 0.0F;
        extraRightKneeX = 0.0F;
        extraLeftKneeX = 0.0F;
    }

    public static @Nullable ModelPart child(ModelPart parent, String childName) {
        return parent.hasChild(childName) ? parent.getChild(childName) : null;
    }

    /** A pair of upper (kept on parent) and lower (placed on child joint pivoted at {@code splitY}) cube lists. */
    public record Split(List<ModelPart.Cube> upper, List<ModelPart.Cube> lower) {
    }

    /**
     * Splits a limb's cubes at {@code splitY} (in parent model pixels), interpolating side-face skin UVs accurately
     * and rebasing the lower half to {@code y = 0} at the joint pivot.
     */
    public static Split splitCubes(List<ModelPart.Cube> originals, float splitY) {
        List<ModelPart.Cube> upper = new ArrayList<>(originals.size());
        List<ModelPart.Cube> lower = new ArrayList<>(originals.size());
        for (ModelPart.Cube cube : originals) {
            if (cube.maxY <= splitY) {
                upper.add(cube);
            } else if (cube.minY >= splitY) {
                lower.add(cubeWithPolygons(cube, shiftPolygons(cube.polygons, -splitY), cube.minY - splitY, cube.maxY - splitY));
            } else {
                List<ModelPart.Polygon> upPolys = new ArrayList<>(6);
                List<ModelPart.Polygon> loPolys = new ArrayList<>(6);
                float capU = 0.0F;
                float capV = 0.0F;
                boolean haveCapUv = false;
                for (ModelPart.Polygon poly : cube.polygons) {
                    float ny = poly.normal().y();
                    if (ny < -0.5F) {
                        upPolys.add(poly);
                    } else if (ny > 0.5F) {
                        loPolys.add(shiftPolygon(poly, -splitY));
                    } else {
                        ModelPart.Vertex[] vs = poly.vertices();
                        float pyMin = Float.POSITIVE_INFINITY;
                        float pyMax = Float.NEGATIVE_INFINITY;
                        float vMin = 0.0F;
                        float vMax = 0.0F;
                        for (ModelPart.Vertex v : vs) {
                            if (v.y() < pyMin) {
                                pyMin = v.y();
                                vMin = v.v();
                            }
                            if (v.y() > pyMax) {
                                pyMax = v.y();
                                vMax = v.v();
                            }
                        }
                        float span = pyMax - pyMin;
                        float t = span > 1e-4F ? Math.max(0.0F, Math.min(1.0F, (splitY - pyMin) / span)) : 0.5F;
                        float vSplit = vMin + t * (vMax - vMin);
                        if (!haveCapUv && vs.length > 0) {
                            capU = vs[0].u();
                            capV = vSplit;
                            haveCapUv = true;
                        }
                        ModelPart.Vertex[] upVs = new ModelPart.Vertex[vs.length];
                        ModelPart.Vertex[] loVs = new ModelPart.Vertex[vs.length];
                        for (int i = 0; i < vs.length; i++) {
                            ModelPart.Vertex v = vs[i];
                            if (v.y() > splitY) {
                                upVs[i] = new ModelPart.Vertex(v.x(), splitY, v.z(), v.u(), vSplit);
                                loVs[i] = new ModelPart.Vertex(v.x(), v.y() - splitY, v.z(), v.u(), v.v());
                            } else {
                                upVs[i] = v;
                                loVs[i] = new ModelPart.Vertex(v.x(), 0.0F, v.z(), v.u(), vSplit);
                            }
                        }
                        upPolys.add(new ModelPart.Polygon(upVs, poly.normal()));
                        loPolys.add(new ModelPart.Polygon(loVs, poly.normal()));
                    }
                }
                if (haveCapUv) {
                    // Inner joint caps so bending exposes skin/cloth rather than seeing through the limb
                    upPolys.add(new ModelPart.Polygon(new ModelPart.Vertex[]{
                            new ModelPart.Vertex(cube.maxX, splitY, cube.maxZ, capU, capV),
                            new ModelPart.Vertex(cube.minX, splitY, cube.maxZ, capU, capV),
                            new ModelPart.Vertex(cube.minX, splitY, cube.minZ, capU, capV),
                            new ModelPart.Vertex(cube.maxX, splitY, cube.minZ, capU, capV)
                    }, new Vector3f(0.0F, 1.0F, 0.0F)));
                    loPolys.add(new ModelPart.Polygon(new ModelPart.Vertex[]{
                            new ModelPart.Vertex(cube.maxX, 0.0F, cube.minZ, capU, capV),
                            new ModelPart.Vertex(cube.minX, 0.0F, cube.minZ, capU, capV),
                            new ModelPart.Vertex(cube.minX, 0.0F, cube.maxZ, capU, capV),
                            new ModelPart.Vertex(cube.maxX, 0.0F, cube.maxZ, capU, capV)
                    }, new Vector3f(0.0F, -1.0F, 0.0F)));
                }
                upper.add(cubeWithPolygons(cube, upPolys.toArray(ModelPart.Polygon[]::new), cube.minY, splitY));
                lower.add(cubeWithPolygons(cube, loPolys.toArray(ModelPart.Polygon[]::new), 0.0F, cube.maxY - splitY));
            }
        }
        return new Split(List.copyOf(upper), List.copyOf(lower));
    }

    private static ModelPart.Polygon[] shiftPolygons(ModelPart.Polygon[] polygons, float dy) {
        ModelPart.Polygon[] out = new ModelPart.Polygon[polygons.length];
        for (int i = 0; i < polygons.length; i++) {
            out[i] = shiftPolygon(polygons[i], dy);
        }
        return out;
    }

    private static ModelPart.Polygon shiftPolygon(ModelPart.Polygon poly, float dy) {
        ModelPart.Vertex[] src = poly.vertices();
        ModelPart.Vertex[] dst = new ModelPart.Vertex[src.length];
        for (int i = 0; i < src.length; i++) {
            ModelPart.Vertex v = src[i];
            dst[i] = new ModelPart.Vertex(v.x(), v.y() + dy, v.z(), v.u(), v.v());
        }
        return new ModelPart.Polygon(dst, poly.normal());
    }

    private static ModelPart.Cube cubeWithPolygons(ModelPart.Cube src, ModelPart.Polygon[] polygons, float minY, float maxY) {
        ModelPart.Cube copy = new ModelPart.Cube(0, 0, src.minX, minY, src.minZ,
                Math.max(0.0F, src.maxX - src.minX), Math.max(0.0F, maxY - minY), Math.max(0.0F, src.maxZ - src.minZ),
                0.0F, 0.0F, 0.0F, false, 64.0F, 64.0F, java.util.EnumSet.noneOf(Direction.class));
        System.arraycopy(polygons, 0, copy.polygons, 0, Math.min(polygons.length, copy.polygons.length));
        if (polygons.length > copy.polygons.length) {
            try {
                java.lang.reflect.Field f = ModelPart.Cube.class.getDeclaredField("polygons");
                f.setAccessible(true);
                f.set(copy, polygons);
            } catch (ReflectiveOperationException ignored) {
            }
        }
        return copy;
    }

    public static ModelPart createJoint(List<ModelPart.Cube> cubes, Map<String, ModelPart> children, float pivotY) {
        ModelPart part = new ModelPart(cubes, children);
        net.minecraft.client.model.geom.PartPose pose = net.minecraft.client.model.geom.PartPose.offset(0.0F, pivotY, 0.0F);
        part.setInitialPose(pose);
        part.loadPose(pose);
        return part;
    }
}
