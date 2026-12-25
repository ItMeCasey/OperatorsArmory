package com.itmecasey.oa.data;

import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;
import com.itmecasey.barelycore.api.network.BarelyCorePayloads;
import com.itmecasey.oa.Ids;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.gun.GunParts;
import com.itmecasey.oa.gun.Melee;
import com.itmecasey.oa.gun.Round;
import com.itmecasey.oa.gun.Weights;
import java.io.IOException;
import java.io.Reader;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.TreeMap;
import java.util.logging.Logger;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload; // core-bypass: the payload type BarelyCorePayloads takes
import net.minecraft.resources.FileToIdConverter;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;
import org.jspecify.annotations.Nullable;

/**
 * The numbers of parts, rounds, grenades and melee weapons, from {@code data/<namespace>/gun_part}, {@code round}, {@code grenade} and {@code melee} in
 * every datapack, and what items of other mods weigh, from {@code item_weight}, with what scripts set on top. Clients get what differs from the mod's own files.
 */
public final class GunData extends SimplePreparableReloadListener<Map<String, Map<String, String>>> {
    private static final Logger LOG = Logger.getLogger("oa");
    private static final String PARTS = "gun_part";
    private static final String ROUNDS = "round";
    private static final String GRENADES = "grenade";
    private static final String MELEE = "melee";
    /** Only the server weighs, so clients are not sent these. */
    private static final String WEIGHTS = "item_weight";
    private static final String[] FOLDERS = {PARTS, ROUNDS, GRENADES, MELEE, WEIGHTS};
    private static final Map<String, Map<String, String>> FROM_PACKS = new HashMap<>();
    /** By script owner, then folder, then id. */
    private static final Map<String, Map<String, Map<String, String>>> FROM_SCRIPTS = new LinkedHashMap<>();
    private static boolean unsent;
    private static Map<String, Map<String, String>> now = Map.of(PARTS, Map.of(), ROUNDS, Map.of(), GRENADES, Map.of(), MELEE, Map.of());

    // core-bypass: the payload type BarelyCorePayloads takes
    public record Sent(Map<String, String> parts, Map<String, String> rounds, Map<String, String> grenades, Map<String, String> melee) implements CustomPacketPayload {
        public static final Type<Sent> TYPE = new Type<>(Ids.id("gun_data"));
        private static final StreamCodec<RegistryFriendlyByteBuf, Map<String, String>> FILES = ByteBufCodecs.map(HashMap::new, ByteBufCodecs.STRING_UTF8, ByteBufCodecs.STRING_UTF8);
        public static final StreamCodec<RegistryFriendlyByteBuf, Sent> CODEC = StreamCodec.composite(FILES, Sent::parts, FILES, Sent::rounds, FILES, Sent::grenades, FILES, Sent::melee, Sent::new);

        @Override
        public Type<Sent> type() {
            return TYPE;
        }
    }

    @Override
    protected Map<String, Map<String, String>> prepare(ResourceManager manager, ProfilerFiller profiler) {
        Map<String, Map<String, String>> out = new HashMap<>();
        for (String folder : FOLDERS) {
            Map<String, String> files = new TreeMap<>();
            FileToIdConverter names = FileToIdConverter.json(folder);
            names.listMatchingResources(manager).forEach((file, resource) -> {
                String id = names.fileToId(file).toString();
                try (Reader reader = resource.openAsReader()) {
                    JsonObject json = JsonParser.parseReader(reader).getAsJsonObject();
                    if (!json.equals(GunParts.shipped(folder, id))) {
                        files.put(id, json.toString());
                    }
                } catch (IOException | JsonParseException | IllegalStateException e) {
                    LOG.warning("Operator's Armory: could not read " + file + ": " + e.getMessage());
                }
            });
            out.put(folder, files);
        }
        return out;
    }

    @Override
    protected void apply(Map<String, Map<String, String>> files, ResourceManager manager, ProfilerFiller profiler) {
        FROM_PACKS.clear();
        FROM_PACKS.putAll(files);
        rebuild();
    }

    /** A script changed a part or a round; {@code json} null takes its change back. */
    public static synchronized void script(String owner, String folder, String id, @Nullable String json) {
        Map<String, String> files = FROM_SCRIPTS.computeIfAbsent(owner, o -> new HashMap<>()).computeIfAbsent(folder, f -> new LinkedHashMap<>());
        if (json == null) {
            files.remove(id);
        } else {
            files.put(id, json);
        }
        rebuild();
    }

    /** Takes back everything one kind of script changed. */
    public static synchronized void forget(String owner) {
        if (FROM_SCRIPTS.remove(owner) != null) {
            rebuild();
        }
    }

    /** The file as packs and scripts left it, or null. */
    public static @Nullable JsonObject file(String folder, String id) {
        String changed = now.getOrDefault(folder, Map.of()).get(id);
        return changed == null ? GunParts.shipped(folder, id) : JsonParser.parseString(changed).getAsJsonObject();
    }

    /** Sends what a script changed while the game runs. */
    public static void tick(MinecraftServer server) {
        if (unsent) {
            unsent = false;
            server.getPlayerList().getPlayers().forEach(GunData::send);
        }
    }

    private static synchronized void rebuild() {
        Map<String, Map<String, String>> all = new HashMap<>();
        for (String folder : FOLDERS) {
            Map<String, String> files = new LinkedHashMap<>(FROM_PACKS.getOrDefault(folder, Map.of()));
            FROM_SCRIPTS.values().forEach(owner -> files.putAll(owner.getOrDefault(folder, Map.of())));
            all.put(folder, files);
        }
        now = all;
        unsent = true;
        use(all.get(PARTS), all.get(ROUNDS), all.get(GRENADES), all.get(MELEE));
        Weights.change(read(all.get(WEIGHTS))).forEach((id, why) -> LOG.warning("Operator's Armory: the weight of " + id + " is wrong: " + why));
    }

    public static void use(Map<String, String> parts, Map<String, String> rounds, Map<String, String> grenades, Map<String, String> melee) {
        GunParts.change(read(parts)).forEach((id, why) -> LOG.warning("Operator's Armory: gun part " + id + " is wrong: " + why));
        Round.change(read(rounds)).forEach((id, why) -> LOG.warning("Operator's Armory: round " + id + " is wrong: " + why));
        Grenade.change(read(grenades)).forEach((id, why) -> LOG.warning("Operator's Armory: grenade " + id + " is wrong: " + why));
        Melee.change(read(melee)).forEach((id, why) -> LOG.warning("Operator's Armory: melee weapon " + id + " is wrong: " + why));
    }

    private static Map<String, JsonObject> read(Map<String, String> files) {
        Map<String, JsonObject> out = new LinkedHashMap<>();
        files.forEach((id, json) -> out.put(id, JsonParser.parseString(json).getAsJsonObject()));
        return out;
    }

    public static void send(ServerPlayer player) {
        BarelyCorePayloads.sendToPlayer(player, new Sent(now.get(PARTS), now.get(ROUNDS), now.get(GRENADES), now.get(MELEE)));
    }
}
