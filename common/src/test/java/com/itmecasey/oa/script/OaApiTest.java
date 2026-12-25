package com.itmecasey.oa.script;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.itmecasey.oa.gun.GunParts;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class OaApiTest {
    private final Map<String, String> changed = new HashMap<>();
    private final List<String> cleared = new ArrayList<>();
    private final OaApi.Game game = new OaApi.Game() {
        @Override
        public boolean affect(String player, String name, com.itmecasey.oa.gun.Effort effort, int ticks) {
            return false;
        }

        @Override
        public Map<String, Object> heldGun(String player) {
            return null;
        }

        @Override
        public Map<String, Object> wornArmor(String player) {
            return Map.of();
        }

        @Override
        public Map<String, Object> wornClothing(String player) {
            return Map.of();
        }

        @Override
        public Map<String, Object> carried(String player) {
            return Map.of();
        }

        @Override
        public Map<String, Object> stance(String player) {
            return Map.of();
        }

        @Override
        public JsonObject file(String folder, String id) {
            return changed.containsKey(id) ? JsonParser.parseString(changed.get(id)).getAsJsonObject() : GunParts.shipped(folder, id);
        }

        @Override
        public void change(String owner, String folder, String id, String json) {
            changed.put(id, json);
        }

        @Override
        public void clear(String owner) {
            cleared.add(owner);
        }
    };

    @AfterEach
    void forget() {
        OaApi.install(null);
        ScriptEvents.clear("SERVER");
        ScriptEvents.clear("STARTUP");
    }

    private static ScriptEvents.Event event(String name) {
        return new ScriptEvents.Event(name, "Steve", "minecraft:overworld", 0, 0, 0, "oa:iw4_lower", "oa:round_556_fmj", "", 0, 0, false);
    }

    @Test
    void listenersHearTheirEventAndReloadDropsOnlyTheirOwn() {
        List<String> heard = new ArrayList<>();
        OaApi server = new OaApi("SERVER");
        OaApi startup = new OaApi("STARTUP");
        server.on("shot", e -> {
            throw new IllegalStateException("a broken script");
        });
        server.on("shot", e -> heard.add("server"));
        startup.on("shot", e -> heard.add("startup"));
        ScriptEvents.fire(event("shot"));
        assertEquals(List.of("server", "startup"), heard);
        assertFalse(ScriptEvents.heard("jam"));
        OaApi.forget("SERVER");
        ScriptEvents.fire(event("shot"));
        assertEquals(List.of("server", "startup", "startup"), heard);
        assertThrows(IllegalArgumentException.class, () -> server.on("fired", e -> { }));
    }

    @Test
    void changesGoOverTheFieldsThatAreThere() {
        OaApi.install(game);
        OaApi api = new OaApi("SERVER");
        api.changeRound("oa:round_556_ap", Map.of("damage", 12.0));
        assertEquals(12.0, api.round("oa:round_556_ap").get("damage"));
        assertEquals("5.56x45", api.round("oa:round_556_ap").get("caliber"));
        String part = api.parts().stream().filter(id -> api.part(id).get("stats") instanceof Map<?, ?> stats && stats.size() > 1).findFirst().orElseThrow();
        Map<?, ?> before = (Map<?, ?>) api.part(part).get("stats");
        api.changePart(part, Map.of("stats", Map.of("weight", 9.5)));
        Map<?, ?> after = (Map<?, ?>) api.part(part).get("stats");
        assertEquals(9.5, after.get("weight"));
        before.forEach((name, value) -> assertTrue(name.equals("weight") || value.equals(after.get(name)), String.valueOf(name)));
        assertThrows(IllegalArgumentException.class, () -> api.changePart("oa:cannon", Map.of()));
        assertNull(api.part("oa:cannon"));
        api.addRound("mypack:slug", Map.of("caliber", "9x19", "damage", 5.0));
        assertEquals("9x19", api.round("mypack:slug").get("caliber"));
        OaApi.forget("SERVER");
        assertEquals(List.of("SERVER"), cleared);
    }

    @Test
    void wholeNumbersStayWhole() {
        assertEquals("{\"capacity\":40,\"list\":[1,2.5,true,\"x\"]}", OaApi.json(new java.util.TreeMap<>(Map.of("capacity", 40.0, "list", List.of(1.0, 2.5, true, "x")))).toString());
    }

    @Test
    void statsForAWholeGunOrAMap() {
        OaApi api = new OaApi("SERVER");
        assertTrue(((Number) api.statsFor("iw4").get("velocity")).doubleValue() > 0);
        assertEquals(api.statsFor("zk47"), api.statsFor(OaApi.map(GunParts.builds().get("zk47"))));
        assertThrows(IllegalArgumentException.class, () -> api.statsFor("musket"));
        assertThrows(IllegalArgumentException.class, () -> api.statsFor(Map.of("part", "oa:musket")));
    }

    @Test
    void withoutTheGameReadsGiveNothingAndChangesSaySo() {
        OaApi api = new OaApi("SERVER");
        assertNull(api.heldGun("Steve"));
        assertThrows(IllegalStateException.class, () -> api.resetPart("oa:suppressor"));
    }

    @Test
    void theKubeHelperIsWrittenOnceAndKept(@TempDir Path dir) throws IOException {
        Path file = dir.resolve("kubejs/startup_scripts/oa.js");
        assertTrue(KubeJsBridge.writeHelper(dir));
        assertEquals(KubeJsBridge.SCRIPT, Files.readString(file));
        Files.writeString(file, "mine");
        assertTrue(KubeJsBridge.writeHelper(dir));
        assertEquals("mine", Files.readString(file));
    }

    @Test
    void withoutTheScriptModsNothingInstalls(@TempDir Path dir) {
        assertFalse(ModJsBridge.install());
        assertFalse(KubeJsBridge.install(dir));
    }
}
