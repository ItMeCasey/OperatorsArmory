package com.itmecasey.oa.client;

import com.itmecasey.barelycore.api.client.Canvas;
import com.itmecasey.barelycore.api.client.CoreWidget;
import com.itmecasey.barelycore.api.client.MouseKey;
import com.itmecasey.barelycore.api.client.widget.HoverInfo;
import com.itmecasey.barelycore.api.theme.Theme.Color;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.bench.GunsmithMenu;
import com.itmecasey.oa.gun.GunBuild;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.mojang.math.Transformation;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.state.ItemDisplayEntityRenderState;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.jspecify.annotations.Nullable;

/**
 * The gun in 3D, turned by dragging, with a marker for every mounted part, empty socket and rail that can be worked on. While a part is
 * being placed or moved, the positions it can go to are lit instead.
 */
public final class GunView extends CoreWidget implements HoverInfo {
    private static final int MARKER = 7;
    /** How far the named markers stay from the top and the bottom of the view. */
    private static final int ROW_IN = 16;
    private static final int WHITE = 0xFFF2F2F2;
    private static final int RED = 0xFFD0463C;
    private static final Quaternionf HALF_TURN = new Quaternionf().rotationY((float) Math.PI);

    /** What the view needs from the screen. */
    interface Host {
        @Nullable List<String> selected();

        /** Selects a socket, a mounted part or a rail; null for nothing. */
        void select(@Nullable List<String> path);

        /** The spots the part being placed or moved can go to. */
        List<GunBuild.Spot> lit();

        /** Whether only the lit spots are shown. */
        boolean placing();

        void put(GunBuild.Spot spot);

        /** The gun with the part on that lit spot. */
        @Nullable PartTree preview(GunBuild.Spot spot);
    }

    /** A marker, and the place on the gun it belongs to. A rail has one marker for all of it. */
    private static final class Marker {
        final GunBuild.Spot spot;
        final List<String> path;
        final float atX;
        final float atY;
        float x;
        float y;
        boolean above;

        Marker(GunBuild.Spot spot, List<String> path, float x, float y) {
            this.spot = spot;
            this.path = path;
            this.atX = this.x = x;
            this.atY = this.y = y;
        }
    }

    /** Where everything on the gun is, kept until the gun changes. */
    private record Layout(PartTree gun, GunBox box, List<GunBuild.Spot> spots, Map<List<String>, GunPart.Bounds> parts) {
        static Layout of(PartTree gun) {
            Map<List<String>, GunPart.Bounds> parts = new HashMap<>();
            GunParts.place(gun).forEach(p -> parts.put(p.path(), p.bounds()));
            return new Layout(gun, GunBox.of(gun), GunBuild.spots(gun), parts);
        }
    }

    private final GunsmithMenu menu;
    private final Host host;
    private @Nullable Layout layout;
    private float yaw = -70;
    private float pitch = 14;
    private @Nullable Float turnTo;
    private float zoom = 1;
    private double lastX;
    private double lastY;
    private boolean turning;
    private boolean dragged;

    GunView(int x, int y, int width, int height, GunsmithMenu menu, Host host) {
        super(x, y, width, height, Component.translatable("block.oa.gunsmith_workbench"));
        this.menu = menu;
        this.host = host;
    }

    private Layout layout() {
        PartTree gun = GunItem.tree(menu.gun());
        if (layout == null || !layout.gun().equals(gun)) {
            if (layout == null || !layout.gun().part().equals(gun.part())) {
                // a gun is seen from its side, armor from the front, a backpack from the side its pockets are on
                GunPart part = GunParts.known(gun.part());
                yaw = part.isRoot() ? -70 : part.worn() == GunPart.Slot.BACK ? 150 : -30;
                turnTo = null;
            }
            layout = Layout.of(gun);
        }
        return layout;
    }

    private Quaternionf rotation() {
        return rotation(yaw, pitch);
    }

    /** Turns the gun when the spot is on the side that faces away. */
    private void show(GunBuild.Spot spot) {
        if (!spot.onRail()) {
            return;
        }
        int faces = Math.floorMod(spot.roll() + spot.socket().faces().turn(), 360);
        float side = faces == GunPart.Face.LEFT.turn() ? -70 : faces == GunPart.Face.RIGHT.turn() ? 70 : 0;
        if (side != 0 && Math.sin(Math.toRadians(yaw)) * Math.signum(side) < .3) {
            turnTo = side + 360 * Math.round((yaw - side) / 360);
        }
    }

    private float scale(GunBox box) {
        float across = Math.max(box.length(), box.width());
        // hats and helmets are as deep as they are high, and the row of colors is under them
        float high = GunsmithMenu.canColor(menu.gun()) ? box.height() + box.length() * .4F : box.height();
        return zoom * 16 * Math.min((width - 36) / across, (height - Math.min(88, height / 2)) / high);
    }

    @Override
    protected void draw(Canvas canvas, int mouseX, int mouseY, float partialTick) {
        int x = getX();
        int y = getY();
        canvas.fill(x, y, x + width, y + height, canvas.color(Color.SLOT));
        ItemStack gun = menu.gun();
        if (gun.isEmpty()) {
            return;
        }
        if (turnTo != null) {
            yaw += (turnTo - yaw) * .2F;
            if (Math.abs(turnTo - yaw) < .5F) {
                yaw = turnTo;
                turnTo = null;
            }
        }
        // the middle and the zoom stay those of the real gun, so a preview never makes it jump
        GunBox box = layout().box();
        Marker target = turning ? null : target(mouseX, mouseY);
        PartTree shown = target == null ? null : host.preview(target.spot);
        canvas.enableScissor(x, y, x + width, y + height);
        model(canvas, shown == null ? gun : GunItem.stack(shown), box, scale(box), rotation(), x, y, width, height);
        canvas.nextLayer();
        List<Marker> markers = markers();
        Marker over = turning || target != null ? null : nearest(markers, mouseX, mouseY, 6);
        List<String> selected = host.selected();
        for (Marker marker : markers) {
            boolean active = marker == over || marker.path.equals(selected);
            if (active) {
                line(canvas, marker, canvas.color(Color.ACCENT));
            } else {
                dashedLine(canvas, marker, 0x66DCDCE0);
            }
        }
        for (Marker lit : lit()) {
            boolean on = target != null && target.path.equals(lit.path);
            int left = Math.round(lit.x) - 1;
            int top = Math.round(lit.y) - 4;
            canvas.fill(left - 1, top - 1, left + 4, top + 10, 0xFF000000);
            canvas.fill(left, top, left + 3, top + 9, on ? WHITE : canvas.color(Color.ACCENT));
        }
        for (Marker marker : markers) {
            marker(canvas, marker, marker == over);
        }
        for (Marker marker : markers) {
            boolean active = marker == over || marker.path.equals(selected);
            boolean empty = marker.spot.part() == null;
            if (!active && empty && markers.size() > 6) {
                continue;
            }
            Component name = GunsmithScreen.socketName(marker.path);
            int wide = canvas.font().width(name);
            int left = Math.clamp(Math.round(marker.x) - wide / 2, x + 2, Math.max(x + 2, x + width - wide - 2));
            int top = Math.round(marker.y) + (marker.above ? -13 : 6);
            if (active) {
                canvas.fill(left - 2, top - 1, left + wide + 2, top + 9, 0xB8101214);
            }
            canvas.raw().text(canvas.font(), name, left, top, active ? canvas.color(Color.ACCENT) : 0xD8E8E8EC, true);
        }
        canvas.disableScissor();
    }

    /** Lines the markers up above and below the gun, far enough apart for their names; a crowded row steps in and out. */
    private void rows(List<Marker> markers) {
        float middle = getY() + height / 2F;
        boolean colors = GunsmithMenu.canColor(menu.gun());
        for (boolean above : new boolean[] {true, false}) {
            List<Marker> row = new ArrayList<>(markers.stream().filter(m -> m.atY <= middle == above).toList());
            row.sort((a, b) -> Float.compare(a.atX, b.atX));
            var font = Minecraft.getInstance().font;
            float wanted = 0;
            for (Marker m : row) {
                wanted += font.width(GunsmithScreen.socketName(m.path)) + 6;
            }
            int steps = Math.clamp((int) Math.ceil(wanted / Math.max(1, width - 8)), 1, 3);
            float[] taken = new float[steps];
            java.util.Arrays.fill(taken, getX() + 4);
            float left = wanted;
            for (int i = 0; i < row.size(); i++) {
                Marker m = row.get(i);
                float wide = font.width(GunsmithScreen.socketName(m.path)) + 6;
                int step = i % steps;
                // no further right than leaves room for the names still to come
                float last = getX() + width - 4 - Math.max(wide, left / steps);
                float from = Math.max(taken[step], Math.min(m.atX - wide / 2, last));
                taken[step] = from + wide;
                left -= wide;
                m.x = from + wide / 2;
                m.y = above ? getY() + ROW_IN + step * 22 : getY() + height - (colors ? ROW_IN + 24 : ROW_IN) - step * 22;
                m.above = above;
            }
        }
    }

    /** From the gun's own axes to the screen's: x right, y down. */
    static Quaternionf rotation(float yaw, float pitch) {
        return new Quaternionf().rotationZ((float) Math.PI).rotateX((float) Math.toRadians(-pitch)).rotateY((float) (Math.toRadians(yaw) - Math.PI));
    }

    /** A whole gun in 3D with the middle of its box in the middle of this place on the screen. */
    static void model(Canvas canvas, ItemStack gun, GunBox box, float scale, Quaternionf rotation, int x, int y, int width, int height) {
        ItemDisplayEntityRenderState state = new ItemDisplayEntityRenderState();
        state.entityType = EntityTypes.ITEM_DISPLAY;
        Minecraft minecraft = Minecraft.getInstance();
        minecraft.getItemModelResolver().updateForTopItem(state.item, gun, ItemDisplayContext.NONE, minecraft.level, null, 0);
        // the item display turns its item half around, so the middle of the gun is given turned as well
        Vector3f middle = new Vector3f(0, -box.middleY() / 16, -box.middleZ() / 16).rotate(HALF_TURN);
        state.renderState = new Display.RenderState(Display.GenericInterpolator.constant(new Transformation(middle, null, null, null)), Display.BillboardConstraints.FIXED, -1,
                Display.FloatInterpolator.constant(0), Display.FloatInterpolator.constant(0), -1);
        canvas.raw().entity(state, scale, new Vector3f(), rotation, null, x, y, x + width, y + height);
    }

    private static void line(Canvas canvas, Marker marker, int color) {
        float dx = marker.x - marker.atX;
        float dy = marker.y - marker.atY;
        int steps = (int) Math.max(Math.abs(dx), Math.abs(dy));
        for (int i = 0; i <= steps; i++) {
            int px = Math.round(marker.atX + (steps == 0 ? 0 : dx * i / steps));
            int py = Math.round(marker.atY + (steps == 0 ? 0 : dy * i / steps));
            canvas.fill(px, py, px + 1, py + 1, color);
        }
    }

    private static void dashedLine(Canvas canvas, Marker marker, int color) {
        float dx = marker.x - marker.atX;
        float dy = marker.y - marker.atY;
        int steps = (int) Math.max(Math.abs(dx), Math.abs(dy));
        for (int i = 0; i <= steps; i++) {
            if ((i / 3) % 2 != 0) {
                continue;
            }
            int px = Math.round(marker.atX + (steps == 0 ? 0 : dx * i / steps));
            int py = Math.round(marker.atY + (steps == 0 ? 0 : dy * i / steps));
            canvas.fill(px, py, px + 1, py + 1, color);
        }
    }

    /** Full for a mounted part, hollow for an empty socket, red when the gun does not work without it. */
    private void marker(Canvas canvas, Marker marker, boolean hovered) {
        int left = Math.round(marker.x) - MARKER / 2;
        int top = Math.round(marker.y) - MARKER / 2;
        boolean on = marker.path.equals(host.selected());
        boolean mounted = marker.spot.part() != null;
        int color = on || hovered ? canvas.color(Color.ACCENT) : !mounted && marker.spot.socket().required() ? RED : WHITE;
        canvas.fill(left - 1, top - 1, left + MARKER + 1, top + MARKER + 1, 0xFF000000);
        canvas.fill(left, top, left + MARKER, top + MARKER, color);
        if (!mounted) {
            canvas.fill(left + 1, top + 1, left + MARKER - 1, top + MARKER - 1, 0xFF000000);
        }
        if (on) {
            canvas.outline(left - 2, top - 2, MARKER + 4, MARKER + 4, color);
        }
    }

    private List<Marker> markers() {
        List<Marker> out = new ArrayList<>();
        if (menu.gun().isEmpty() || host.placing()) {
            return out;
        }
        List<GunBuild.Spot> spots = layout().spots();
        Set<List<String>> rails = new HashSet<>();
        for (GunBuild.Spot spot : spots) {
            if (!menu.canWork(spot)) {
                continue;
            }
            if (!spot.onRail() || spot.part() != null) {
                out.add(marker(spot, spot.path()));
            } else if (host.lit().isEmpty() && rails.add(spot.rail())) {
                List<GunBuild.Spot> free = spots.stream().filter(s -> s.onRail() && s.part() == null && s.rail().equals(spot.rail())).toList();
                out.add(marker(free.get(free.size() / 2), spot.rail()));
            }
        }
        rows(out);
        return out;
    }

    private List<Marker> lit() {
        return host.lit().stream().map(spot -> marker(spot, spot.path())).toList();
    }

    private Marker marker(GunBuild.Spot spot, List<String> path) {
        GunBox box = layout().box();
        Vector3f at = new Vector3f(spot.x(), spot.y(), spot.z());
        GunPart.Bounds b = layout().parts().get(spot.path());
        if (b != null) {
            at.set((b.x0() + b.x1()) / 2, (b.y0() + b.y1()) / 2, (b.z0() + b.z1()) / 2);
        }
        at.sub(0, box.middleY(), box.middleZ()).mul(scale(box) / 16).rotate(rotation().mul(HALF_TURN));
        return new Marker(spot, path, getX() + width / 2F + at.x, getY() + height / 2F + at.y);
    }

    private @Nullable Marker nearest(List<Marker> markers, double x, double y, double within) {
        Marker best = null;
        double nearest = within;
        for (Marker marker : isMouseOver(x, y) ? markers : List.<Marker>of()) {
            double distance = Math.max(Math.abs(marker.x + .5 - x), Math.abs(marker.y + .5 - y));
            if (distance < nearest) {
                nearest = distance;
                best = marker;
            }
        }
        return best;
    }

    /** The lit position under the pointer. A part's own marker wins where the two overlap. */
    private @Nullable Marker target(double x, double y) {
        return nearest(markers(), x, y, 4) != null ? null : nearest(lit(), x, y, 7);
    }

    /** Where a marker or a lit position is on the screen, for the client tour. */
    public int @Nullable [] markerAt(List<String> path) {
        return Stream.concat(markers().stream(), lit().stream()).filter(m -> m.path.equals(path)).map(m -> new int[] {Math.round(m.x), Math.round(m.y)}).findFirst().orElse(null);
    }

    /** The spot to preview: the lit position under the pointer. */
    public GunBuild.@Nullable Spot over(double x, double y) {
        Marker target = turning || menu.gun().isEmpty() ? null : target(x, y);
        return target == null ? null : target.spot;
    }

    @Override
    protected boolean click(double x, double y, MouseKey key) {
        if (key == MouseKey.LEFT && !menu.gun().isEmpty()) {
            Marker target = target(x, y);
            if (target != null) {
                host.put(target.spot);
                return true;
            }
            Marker marker = nearest(markers(), x, y, 6);
            if (marker != null) {
                host.select(marker.path);
                show(marker.spot);
                return true;
            }
        }
        turning = true;
        dragged = false;
        lastX = x;
        lastY = y;
        return true;
    }

    @Override
    protected void drag(double x, double y) {
        if (turning) {
            dragged = true;
            turnTo = null;
            yaw += (float) (x - lastX);
            pitch = Math.clamp(pitch + (float) (y - lastY), -90, 90);
            lastX = x;
            lastY = y;
        }
    }

    @Override
    protected void release() {
        if (turning && !dragged) {
            host.select(null);
        }
        turning = false;
    }

    @Override
    protected boolean scroll(double amount) {
        zoom = Math.clamp(zoom * (float) Math.pow(1.15, amount), .6F, 4);
        return true;
    }

    @Override
    public List<Component> tooltip(int mouseX, int mouseY) {
        Marker marker = turning || menu.gun().isEmpty() || target(mouseX, mouseY) != null ? null : nearest(markers(), mouseX, mouseY, 6);
        if (marker == null) {
            return List.of();
        }
        List<Component> lines = new ArrayList<>();
        lines.add(GunsmithScreen.socketName(marker.path));
        if (marker.spot.part() != null) {
            lines.add(GunsmithScreen.partName(marker.spot.part()));
        }
        return lines;
    }
}
