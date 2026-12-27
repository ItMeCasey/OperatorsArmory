package com.itmecasey.oa.client;

import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Feed;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.gun.Patterns;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Supplier;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.builders.UVPair;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.block.dispatch.BlockModelRotation;
import net.minecraft.client.renderer.item.CuboidItemModelWrapper;
import net.minecraft.client.renderer.item.ItemModel;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.item.ModelRenderProperties;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ResolvedModel;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.client.resources.model.geometry.ItemQuads;
import net.minecraft.client.resources.model.sprite.Material;
import net.minecraft.client.resources.model.sprite.TextureSlots;
import net.minecraft.client.resources.model.cuboid.ItemTransform;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.ItemOwner;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;
import org.joml.Matrix4fc;
import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.jspecify.annotations.Nullable;

/**
 * A gun drawn from the parts mounted on it. In the world every part's model goes to its socket; in a slot every part's sprite goes to its
 * socket's pixel, on the sheet drawn for that GUI scale, so one sprite pixel is one screen pixel.
 */
public final class AssembledModel implements ItemModel {
    private static final int REMEMBERED = 512;
    /** How far the magazine moves as it comes out, in blocks at full size. */
    private static final float MAGAZINE_DROP = .5F;

    /** How the parts that move do it, by the tag of the part. What is mounted on one moves with it. */
    enum Motion {
        NONE, MAGAZINE, PUMP, BOLT, CYLINDER, COVER, MAGNIFIER;

        static Motion of(GunPart part) {
            if (part.capacity() > 0 && !Feed.loose(part)) {
                return MAGAZINE;
            }
            for (Motion motion : values()) {
                if (part.has(motion.name().toLowerCase(Locale.ROOT))) {
                    return motion;
                }
            }
            return NONE;
        }

        /** Moves something that turns around {@code at}, in blocks at full size. */
        Matrix4f move(float by, Vector3fc at) {
            Matrix4f out = new Matrix4f();
            switch (this) {
                case MAGAZINE -> out.translate(0, -by * MAGAZINE_DROP, 0);
                case PUMP -> out.translate(0, 0, by * .14F);
                // the handle goes up first, then back
                case BOLT -> out.translate(0, 0, Math.max(0, by - .4F) / .6F * .28F).translate(at).rotateZ((float) Math.toRadians(60 * Math.min(1, by / .4F))).translate(-at.x(), -at.y(), -at.z());
                case CYLINDER -> out.translate(-.15F * by, -.05F * by, 0);
                case COVER -> out.translate(at).rotateX((float) Math.toRadians(65 * by)).translate(-at.x(), -at.y(), -at.z());
                case MAGNIFIER -> out.translate(at).rotateZ((float) Math.toRadians(-85 * by)).translate(-at.x(), -at.y(), -at.z());
                default -> {
                }
            }
            return out;
        }
    }

    private record Mesh(ItemQuads quads, Supplier<Vector3fc[]> extents) {
        static Mesh of(List<BakedQuad> quads) {
            Vector3fc[] extents = CuboidItemModelWrapper.computeExtents(quads);
            return new Mesh(ItemQuads.split(quads), () -> extents);
        }

        /** The same with the texture of a pattern, which has everything in the same place. Quads using a different sprite (such as OBJ gear materials) keep their own texture and UVs. */
        Mesh in(TextureAtlasSprite to, @Nullable Identifier patternBase) {
            if (patternBase == null) {
                return this;
            }
            return new Mesh(ItemQuads.split(quads.all().stream().map(q -> painted(q, to, patternBase)).toList()), extents);
        }

        private static BakedQuad painted(BakedQuad q, TextureAtlasSprite to, Identifier patternBase) {
            BakedQuad.MaterialInfo m = q.materialInfo();
            TextureAtlasSprite from = m.sprite();
            if (!from.contents().name().equals(patternBase)) {
                return q;
            }
            return new BakedQuad(q.position0(), q.position1(), q.position2(), q.position3(), moved(q.packedUV0(), from, to), moved(q.packedUV1(), from, to), moved(q.packedUV2(), from, to), moved(q.packedUV3(), from, to), q.direction(),
                    new BakedQuad.MaterialInfo(to, m.layer(), m.itemRenderType(), m.itemGlintRenderType(), m.itemGlintSpecialRenderType(), m.tintIndex(), m.shadeDirectionOverride(), m.lightEmission(), m.ambientOcclusion()),
                    q.bakedNormals(), q.bakedColors());
        }

        private static long moved(long uv, TextureAtlasSprite from, TextureAtlasSprite to) {
            float u = (UVPair.unpackU(uv) - from.getU0()) / (from.getU1() - from.getU0());
            float v = (UVPair.unpackV(uv) - from.getV0()) / (from.getV1() - from.getV0());
            return UVPair.pack(to.getU0() + u * (to.getU1() - to.getU0()), to.getV0() + v * (to.getV1() - to.getV0()));
        }
    }

    /** {@code bones}: for armor on limbs, what of it is on which. */
    private record Part(Mesh mesh, ModelRenderProperties look, List<Float> seam, Map<String, Mesh> bones) {
        /** What of the part is on this limb; empty asks for what is on none, null for all of it. */
        @Nullable Mesh on(@Nullable String bone) {
            return bone == null ? mesh : bones.isEmpty() ? bone.isEmpty() ? mesh : null : bones.get(bone);
        }
    }

    /** {@code colored}: the sprites in pieces that the game gives the colors of a pattern. */
    private record Icon(IconSheet sheet, ModelRenderProperties look, Map<String, List<Mesh>> sprites, Map<String, List<Mesh>> colored) {
    }

    private record Layer(Mesh mesh, Matrix4fc at, Motion motion, Vector3fc around) {
    }

    private record Mover(Motion motion, Vector3fc around) {
    }

    private record Layout(List<Layer> layers, List<LaserBeam.Lens> lenses) {
    }

    private record Key(int icon, Map<String, PartTree> parts, @Nullable String bone, boolean lowered, @Nullable String pattern, boolean sighting) {
    }

    private static @Nullable String bone;

    private final String root;
    private final Map<String, Part> parts;
    private final List<Icon> alone;
    private final List<Icon> icons;
    private final @Nullable Identifier patternBase;
    private final Map<String, TextureAtlasSprite> patterns;
    private final Map<Key, Layout> layouts = new ConcurrentHashMap<>();
    private volatile @Nullable Object laidOutWith;

    private AssembledModel(String root, Map<String, Part> parts, List<Icon> alone, List<Icon> icons, @Nullable Identifier patternBase, Map<String, TextureAtlasSprite> patterns) {
        this.patternBase = patternBase;
        this.patterns = patterns;
        this.root = root;
        this.parts = parts;
        this.alone = alone;
        this.icons = icons;
    }

    /** While {@code draw} runs, models are only what is on this limb. The game draws on one thread. */
    static void onlyOn(String limb, Runnable draw) {
        bone = limb;
        try {
            draw.run();
        } finally {
            bone = null;
        }
    }

    @Override
    public void update(ItemStackRenderState output, ItemStack item, ItemModelResolver resolver, ItemDisplayContext context, @Nullable ClientLevel level,
            @Nullable ItemOwner owner, int seed) {
        Map<String, PartTree> mounted = item.getOrDefault(ModContent.PARTS, Map.of());
        String worn = item.get(ModContent.PATTERN);
        String pattern = worn != null && patterns.containsKey(worn) ? worn : null;
        // a loose part has no colored sprites, a bare vest has them with the rest of its builds
        List<Icon> icons = mounted.isEmpty() && pattern == null ? alone : this.icons;
        int icon = context == ItemDisplayContext.GUI ? iconFor(icons, 16 * (int) Minecraft.getInstance().getWindow().getGuiScale()) : -1;
        Key key = new Key(icon, mounted, icon < 0 ? bone : null, icon < 0 && item.getOrDefault(ModContent.GOGGLES, false), pattern,
                // what stands in front of the sight one aims through is looked through, not at
                context.firstPerson() && GunHands.aim(1) > .5F);
        output.appendModelIdentityElement(this);
        output.appendModelIdentityElement(key);
        if (layouts.size() > REMEMBERED || laidOutWith != GunParts.all()) {
            // a datapack or script can move sockets
            laidOutWith = GunParts.all();
            layouts.clear();
        }
        Layout layout = layouts.computeIfAbsent(key, k -> icon < 0 ? model(k) : new Layout(icon(icons.get(icon), k), List.of()));
        List<Layer> layers = layout.layers();
        ModelRenderProperties look = icon < 0 ? parts.get(root).look() : icons.get(icon).look();
        ItemTransform transform = look.transforms().getTransform(context);
        output.ensureCapacity(layers.size());
        float partialTick = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(false);
        for (Layer layer : layers) {
            float moved = context.firstPerson() ? GunHands.moved(layer.motion(), item, partialTick) : 0;
            if (layer.motion() == Motion.MAGAZINE && moved > .98F) {
                continue;
            }
            ItemStackRenderState.LayerRenderState state = output.newLayer();
            state.setExtents(layer.mesh().extents());
            state.setItemTransform(transform);
            state.setLocalTransform(moved > 0 ? layer.motion().move(moved, layer.around()).mul(layer.at()) : layer.at());
            state.setUsesBlockLight(look.usesBlockLight());
            state.setParticleMaterial(look.particleMaterial());
            state.setQuads(layer.mesh().quads());
            if (icon >= 0 && pattern != null) {
                Patterns.ALL.get(pattern).forEach(color -> state.tintLayers().add(tint(color)));
            }
        }
        if (!layout.lenses().isEmpty() && (context.firstPerson() || context == ItemDisplayContext.THIRD_PERSON_LEFT_HAND || context == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND) && GunItem.state(item).lamp()) {
            ItemStackRenderState.LayerRenderState state = output.newLayer();
            state.setItemTransform(transform);
            state.setupSpecialModel(LaserBeam.INSTANCE, new LaserBeam.Lasers(layout.lenses(), context.firstPerson(), owner == null ? null : owner.asLivingEntity()));
        }
    }

    /** The colored sprites are drawn darker than white to keep their shading; icons.py has the same number. */
    private static int tint(int color) {
        int out = 0xFF;
        for (int shift = 16; shift >= 0; shift -= 8) {
            out = out << 8 | Math.min(255, Math.round((color >> shift & 255) * 1.43F));
        }
        return out;
    }

    /** The sheet made for this many pixels, or the next larger one. */
    private static int iconFor(List<Icon> icons, int px) {
        for (int i = 0; i < icons.size(); i++) {
            if (icons.get(i).sheet().px() >= px) {
                return i;
            }
        }
        return icons.size() - 1;
    }

    private Layout model(Key key) {
        List<Layer> out = new ArrayList<>();
        // an ammo box or a grenade is no gun part, and is just its own model
        boolean gun = GunParts.all().containsKey(root);
        List<GunParts.Placed> placed = gun ? GunParts.place(new PartTree(root, key.parts())) : List.of(new GunParts.Placed(root, 0, 0, 0, 0, List.of(), null, null));
        Map<List<String>, Mover> moving = new HashMap<>();
        for (GunParts.Placed p : placed) {
            Part part = parts.get(p.part());
            // the root comes first and every part after the one it is on
            Mover on = p.path().isEmpty() ? null : moving.get(p.path().subList(0, p.path().size() - 1));
            Motion motion = on != null ? on.motion() : GunParts.all().containsKey(p.part()) ? Motion.of(GunParts.known(p.part())) : Motion.NONE;
            Vector3fc around = on != null ? on.around() : new Vector3f((p.x() + 8) / 16, (p.y() + 8) / 16, (p.z() + 8) / 16);
            if (motion != Motion.NONE) {
                moving.put(p.path(), new Mover(motion, around));
            }
            boolean inTheWay = key.sighting() && gun && (GunParts.known(p.part()).has("clip") || GunParts.known(p.part()).has("night_sight"));
            Mesh mesh = part == null || inTheWay ? null : part.on(key.bone());
            if (mesh != null) {
                // goggles are stored swung up
                float swing = key.lowered() && gun && GunParts.known(p.part()).has("goggles") ? -90 : 0;
                out.add(new Layer(key.pattern() == null ? mesh : mesh.in(patterns.get(key.pattern()), patternBase), new Matrix4f().translation((p.x() + 8) / 16, (p.y() + 8) / 16, (p.z() + 8) / 16)
                        .rotateZ((float) Math.toRadians(p.roll())).rotateX((float) Math.toRadians(swing)).translate(-part.seam().get(0) / 16, -part.seam().get(1) / 16, -part.seam().get(2) / 16),
                        motion, around));
            }
        }
        return new Layout(List.copyOf(out), gun ? LaserBeam.lenses(placed) : List.of());
    }

    private List<Layer> icon(Icon icon, Key key) {
        List<Layer> out = new ArrayList<>();
        Icon shown = key.pattern() == null ? icon : new Icon(icon.sheet(), icon.look(), icon.colored(), Map.of());
        icon(shown, new PartTree(root, key.parts()), 0, icon.sheet().at().get(0), icon.sheet().at().get(1), out);
        return List.copyOf(out);
    }

    private void icon(Icon icon, PartTree tree, int roll, int x, int y, List<Layer> out) {
        icon(icon, tree, turned(tree.part(), roll), roll, x, y, out);
    }

    /** {@code sprite} is the part's own name, or for armor its place on the part it sits in: only what is seen of it there is on the sheet. */
    private void icon(Icon icon, PartTree tree, String sprite, int roll, int x, int y, List<Layer> out) {
        String name = turned(tree.part(), roll);
        float px = icon.sheet().px();
        for (Mesh mesh : icon.sprites().getOrDefault(sprite, List.of())) {
            out.add(new Layer(mesh, new Matrix4f().translation(x / px - .5F, .5F - y / px, 0), Motion.NONE, new Vector3f()));
        }
        tree.parts().forEach((socket, child) -> {
            List<Integer> step = icon.sheet().sockets().getOrDefault(name, Map.of()).get(socket);
            if (step != null && GunParts.fits(child.part(), tree.part(), socket, roll)) {
                List<Integer> nudge = icon.sheet().nudges().getOrDefault(name + "/" + socket + "/" + child.part(), List.of(0, 0));
                int turn = GunParts.roll(tree.part(), roll, socket, child.part());
                icon(icon, child, GunParts.known(root).worn() != null ? name + "/" + socket + "/" + child.part() : turned(child.part(), turn), turn, x + step.get(0) + nudge.get(0), y + step.get(1) + nudge.get(1), out);
            }
        });
    }

    /** A part's name on the icon sheets: every way it can be turned has its own sprite. */
    private static String turned(String part, int roll) {
        return roll == 0 ? part : part + "/" + roll;
    }

    /** One part's model, and where in it the part's seam is. */
    public record PartModel(Identifier model, List<Float> seam, Map<String, Identifier> bones) {
        static final Codec<PartModel> CODEC = RecordCodecBuilder.create(i -> i.group(
                Identifier.CODEC.fieldOf("model").forGetter(PartModel::model),
                Codec.FLOAT.listOf(3, 3).fieldOf("seam").forGetter(PartModel::seam),
                Codec.unboundedMap(Codec.STRING, Identifier.CODEC).optionalFieldOf("bones", Map.of()).forGetter(PartModel::bones)).apply(i, PartModel::new));
    }

    /** The sprites for one icon size: which faces of the sheet each part uses, and the pixel steps between parts. */
    public record IconSheet(int px, Identifier sheet, Map<String, List<Integer>> sprites, Map<String, List<Integer>> colored, List<Integer> at, Map<String, Map<String, List<Integer>>> sockets,
            Map<String, List<Integer>> nudges) {
        private static final Codec<List<Integer>> PIXEL = Codec.INT.listOf(2, 2);
        static final Codec<IconSheet> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.intRange(1, 1024).fieldOf("px").forGetter(IconSheet::px),
                Identifier.CODEC.fieldOf("sheet").forGetter(IconSheet::sheet),
                Codec.unboundedMap(Codec.STRING, Codec.INT.listOf()).fieldOf("sprites").forGetter(IconSheet::sprites),
                Codec.unboundedMap(Codec.STRING, Codec.INT.listOf()).optionalFieldOf("colored", Map.of()).forGetter(IconSheet::colored),
                PIXEL.fieldOf("at").forGetter(IconSheet::at),
                Codec.unboundedMap(Codec.STRING, Codec.unboundedMap(Codec.STRING, PIXEL)).optionalFieldOf("sockets", Map.of()).forGetter(IconSheet::sockets),
                Codec.unboundedMap(Codec.STRING, PIXEL).optionalFieldOf("nudges", Map.of()).forGetter(IconSheet::nudges)).apply(i, IconSheet::new));
    }

    public record Unbaked(String root, Map<String, PartModel> parts, List<IconSheet> alone, List<IconSheet> icons, Optional<Identifier> patterns) implements ItemModel.Unbaked {
        public static final MapCodec<Unbaked> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
                Codec.STRING.fieldOf("root").forGetter(Unbaked::root),
                Codec.unboundedMap(Codec.STRING, PartModel.CODEC).fieldOf("parts").forGetter(Unbaked::parts),
                IconSheet.CODEC.listOf(1, 32).fieldOf("alone").forGetter(Unbaked::alone),
                IconSheet.CODEC.listOf(1, 32).optionalFieldOf("icons").forGetter(u -> Optional.of(u.icons())),
                Identifier.CODEC.optionalFieldOf("patterns").forGetter(Unbaked::patterns)).apply(i, (root, parts, alone, icons, patterns) -> new Unbaked(root, parts, alone, icons.orElse(alone), patterns)));

        @Override
        public MapCodec<Unbaked> type() {
            return CODEC;
        }

        @Override
        public void resolveDependencies(Resolver resolver) {
            com.itmecasey.oa.api.client.ArmoryModels.parts().values().forEach(p -> resolver.markDependency(p.model()));
            parts.values().forEach(p -> {
                resolver.markDependency(p.model());
                p.bones().values().forEach(resolver::markDependency);
            });
            alone.forEach(s -> resolver.markDependency(s.sheet()));
            icons.forEach(s -> resolver.markDependency(s.sheet()));
        }

        @Override
        public ItemModel bake(ItemModel.BakingContext context, Matrix4fc transformation) {
            ModelBaker baker = context.blockModelBaker();
            Map<String, Part> models = new HashMap<>();
            Map<String, PartModel> all = new HashMap<>(parts);
            // what other mods add to guns and armor they did not make
            com.itmecasey.oa.api.client.ArmoryModels.parts().forEach((id, p) -> all.putIfAbsent(id, new PartModel(p.model(), List.of(p.x(), p.y(), p.z()), Map.of())));
            all.forEach((id, p) -> {
                Map<String, Mesh> bones = new HashMap<>();
                p.bones().forEach((name, model) -> bones.put(name, Mesh.of(quads(baker, model))));
                models.put(id, new Part(Mesh.of(quads(baker, p.model())), look(baker, p.model()), p.seam(), bones));
            });
            Map<String, TextureAtlasSprite> sprites = new HashMap<>();
            patterns.ifPresent(texture -> Patterns.NAMES.forEach(name -> sprites.put(name, baker.materials().get(new Material(texture.withSuffix("_" + name)), () -> "oa patterns").sprite())));
            return new AssembledModel(root, models, bake(baker, alone), bake(baker, icons), patterns.orElse(null), sprites);
        }

        private static List<Icon> bake(ModelBaker baker, List<IconSheet> from) {
            List<Icon> sheets = new ArrayList<>();
            for (IconSheet sheet : from) {
                List<BakedQuad> faces = quads(baker, sheet.sheet());
                sheets.add(new Icon(sheet, look(baker, sheet.sheet()), sprites(faces, sheet.sprites()), sprites(faces, sheet.colored())));
            }
            return sheets;
        }

        private static Map<String, List<Mesh>> sprites(List<BakedQuad> faces, Map<String, List<Integer>> from) {
            Map<String, List<Mesh>> sprites = new HashMap<>();
            from.forEach((id, used) -> sprites.put(id, used.stream().map(n -> Mesh.of(List.of(faces.get(n)))).toList()));
            return sprites;
        }

        private static List<BakedQuad> quads(ModelBaker baker, Identifier id) {
            ResolvedModel model = baker.getModel(id);
            return model.bakeTopGeometry(model.getTopTextureSlots(), baker, BlockModelRotation.IDENTITY).getAll();
        }

        private static ModelRenderProperties look(ModelBaker baker, Identifier id) {
            ResolvedModel model = baker.getModel(id);
            TextureSlots slots = model.getTopTextureSlots();
            return ModelRenderProperties.fromResolvedModel(baker, model, slots);
        }
    }
}
