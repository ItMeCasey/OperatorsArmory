package com.itmecasey.oa.data;

import java.util.List;
import com.itmecasey.oa.item.Wardrobe;
import com.itmecasey.oa.item.Rounds;
import com.itmecasey.oa.ModContent;
import com.google.gson.JsonObject;
import com.itmecasey.oa.GunItem;
import com.itmecasey.oa.gun.Armor;
import com.itmecasey.oa.gun.Effort;
import com.itmecasey.oa.gun.GunPart;
import com.itmecasey.oa.gun.GunState;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.fire.Exertion;
import com.itmecasey.oa.fire.Shooters;
import com.itmecasey.oa.fire.Stances;
import com.itmecasey.oa.fire.StaminaPayload;
import com.itmecasey.oa.script.OaApi;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import com.itmecasey.oa.item.ArmorItem;
import com.itmecasey.oa.item.Carry;
import com.itmecasey.oa.item.Pouches;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/** The game's side of the script API. */
public final class ScriptGame implements OaApi.Game {
    private static @Nullable MinecraftServer server;

    public static void server(@Nullable MinecraftServer running) {
        server = running;
    }

    @Override
    public @Nullable Map<String, Object> heldGun(String name) {
        ServerPlayer player = server == null ? null : server.getPlayerList().getPlayerByName(name);
        return player == null ? null : read(player.getMainHandItem(), player.level().getGameTime());
    }

    public static @Nullable Map<String, Object> read(ItemStack stack, long time) {
        if (!GunItem.isGun(stack)) {
            return null;
        }
        PartTree tree = GunItem.tree(stack);
        GunState state = GunItem.state(stack);
        GunPart magazine = GunItem.magazine(tree);
        Map<String, Object> out = new LinkedHashMap<>(OaApi.map(tree));
        out.put("gun", tree.part());
        out.put("rounds", state.rounds().size());
        out.put("capacity", magazine == null ? 0 : magazine.capacity());
        out.put("loaded", state.rounds());
        out.put("chamber", state.chamber());
        out.put("mode", GunItem.mode(tree, state));
        out.put("jam", state.jam().name().toLowerCase(Locale.ROOT));
        out.put("heat", state.heatNow(time));
        out.put("condition", state.condition());
        out.put("lamp", state.lamp());
        out.put("stats", OaApi.stats(GunItem.stats(stack)));
        return out;
    }

    @Override
    public @Nullable Map<String, Object> wornArmor(String name) {
        ServerPlayer player = server == null ? null : server.getPlayerList().getPlayerByName(name);
        return player == null ? null : worn(player);
    }

    private static void pattern(ItemStack stack, Map<String, Object> out) {
        String pattern = stack.get(ModContent.PATTERN);
        if (pattern != null) {
            out.put("pattern", pattern);
        }
    }

    @Override
    public @Nullable Map<String, Object> wornClothing(String name) {
        ServerPlayer player = server == null ? null : server.getPlayerList().getPlayerByName(name);
        return player == null ? null : clothes(player);
    }

    public static Map<String, Object> clothes(LivingEntity body) {
        Map<String, Object> out = new LinkedHashMap<>();
        List<ItemStack> worn = Wardrobe.all(body);
        for (int i = 0; i < worn.size(); i++) {
            if (!worn.get(i).isEmpty()) {
                Map<String, Object> piece = new LinkedHashMap<>();
                piece.put("part", Rounds.id(worn.get(i)));
                pattern(worn.get(i), piece);
                out.put(Wardrobe.SLOTS.get(i).name().toLowerCase(Locale.ROOT), piece);
            }
        }
        return out;
    }

    @Override
    public @Nullable Map<String, Object> carried(String name) {
        ServerPlayer player = server == null ? null : server.getPlayerList().getPlayerByName(name);
        return player == null ? null : carried(player);
    }

    public static Map<String, Object> carried(LivingEntity body) {
        Map<String, Object> out = new LinkedHashMap<>();
        List<ItemStack> worn = Carry.all(body);
        for (int i = 0; i < worn.size(); i++) {
            ItemStack stack = worn.get(i);
            if (!stack.isEmpty()) {
                Map<String, Object> piece = new LinkedHashMap<>();
                piece.put("part", Rounds.id(stack));
                pattern(stack, piece);
                piece.put("items", Pouches.on(Pouches.CARRIED + i, stack).stream().flatMap(pouch -> Pouches.contents(stack, pouch).stream()).filter(s -> !s.isEmpty())
                        .map(s -> Map.<String, Object>of("item", Rounds.id(s), "count", s.getCount())).toList());
                out.put(Carry.SLOTS.get(i).name().toLowerCase(Locale.ROOT), piece);
            }
        }
        return out;
    }

    @Override
    public @Nullable Map<String, Object> stance(String name) {
        ServerPlayer player = server == null ? null : server.getPlayerList().getPlayerByName(name);
        return player == null ? null : stance(player);
    }

    public static Map<String, Object> stance(ServerPlayer player) {
        StaminaPayload left = Exertion.now(player);
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("lean", Shooters.shift(player) / Stances.LEAN);
        out.put("aiming", Shooters.aiming(player));
        out.put("rested", Shooters.rested(player));
        out.put("legs", (double) left.legs());
        out.put("arms", (double) left.arms());
        out.put("winded", left.winded());
        return out;
    }

    public static Map<String, Object> worn(LivingEntity body) {
        Map<String, Object> out = new LinkedHashMap<>();
        for (EquipmentSlot slot : ArmorItem.SLOTS) {
            ItemStack stack = body.getItemBySlot(slot);
            if (ArmorItem.isWorn(stack)) {
                PartTree tree = GunItem.tree(stack);
                Map<String, Object> levels = new LinkedHashMap<>();
                for (Armor.Zone zone : Armor.Zone.values()) {
                    Armor.Cover cover = ArmorItem.cover(stack, zone);
                    if (cover != null) {
                        levels.put(zone.name().toLowerCase(Locale.ROOT), cover.level());
                    }
                }
                Map<String, Object> piece = new LinkedHashMap<>(OaApi.map(tree));
                piece.put("condition", 1 - ArmorItem.worst(stack));
                piece.put("weight", ArmorItem.weight(tree));
                piece.put("levels", levels);
                pattern(stack, piece);
                out.put(slot.getName(), piece);
            }
        }
        return out;
    }

    @Override
    public boolean affect(String name, String effect, Effort effort, int ticks) {
        ServerPlayer player = server == null ? null : server.getPlayerList().getPlayerByName(name);
        if (player != null) {
            Exertion.affect(player, effect, effort, ticks);
        }
        return player != null;
    }

    @Override
    public @Nullable JsonObject file(String folder, String id) {
        return GunData.file(folder, id);
    }

    @Override
    public void change(String owner, String folder, String id, @Nullable String json) {
        GunData.script(owner, folder, id, json);
    }

    @Override
    public void clear(String owner) {
        GunData.forget(owner);
    }
}
