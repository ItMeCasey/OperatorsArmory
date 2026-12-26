package com.itmecasey.oa.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;
import com.itmecasey.barelycore.api.compat.BarelyCoreMods;
import com.itmecasey.oa.gun.PartTree;
import com.itmecasey.oa.item.TreeCodec;
import com.mojang.serialization.Codec;
import com.mojang.serialization.JsonOps;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** The builds the player saved, in one file for all worlds and servers. */
public final class Saves {
    private static final Logger LOG = LoggerFactory.getLogger("oa");

    public record Save(String name, PartTree gun) {
    }

    private static final Codec<List<Save>> CODEC = RecordCodecBuilder.<Save>create(i -> i.group(
            Codec.STRING.fieldOf("name").forGetter(Save::name), TreeCodec.CODEC.fieldOf("gun").forGetter(Save::gun)).apply(i, Save::new)).listOf();

    private static List<Save> all;
    /** The file is there but cannot be read: it is kept beside the new one. */
    private static boolean broken;

    private Saves() {
    }

    private static Path file() {
        return BarelyCoreMods.gameDir().resolve("config").resolve("oa_builds.json");
    }

    public static List<Save> all() {
        if (all == null) {
            all = new ArrayList<>();
            try {
                if (Files.exists(file())) {
                    JsonElement json = JsonParser.parseString(Files.readString(file()));
                    all.addAll(CODEC.parse(JsonOps.INSTANCE, json).getOrThrow(JsonParseException::new));
                }
            } catch (IOException | JsonParseException e) {
                broken = true;
                LOG.warn("Could not read {}", file(), e);
            }
        }
        return all;
    }

    /** A save of the same name is replaced. */
    public static void put(String name, PartTree gun) {
        List<Save> saves = all();
        for (int i = 0; i < saves.size(); i++) {
            if (saves.get(i).name().equals(name)) {
                saves.set(i, new Save(name, gun));
                write();
                return;
            }
        }
        saves.add(new Save(name, gun));
        write();
    }

    /** False when there is no such save or the new name is taken. */
    public static boolean rename(String name, String to) {
        List<Save> saves = all();
        if (taken(to)) {
            return false;
        }
        for (int i = 0; i < saves.size(); i++) {
            if (saves.get(i).name().equals(name)) {
                saves.set(i, new Save(to, saves.get(i).gun()));
                write();
                return true;
            }
        }
        return false;
    }

    public static void remove(String name) {
        all().removeIf(save -> save.name().equals(name));
        write();
    }

    /** This name, or with a number behind it when it is taken. */
    public static String free(String name) {
        String out = name;
        for (int i = 2; taken(out); i++) {
            out = name + " " + i;
        }
        return out;
    }

    private static boolean taken(String name) {
        return all().stream().anyMatch(save -> save.name().equals(name));
    }

    private static void write() {
        try {
            Files.createDirectories(file().getParent());
            if (broken) {
                Files.move(file(), file().resolveSibling("oa_builds.broken.json"), StandardCopyOption.REPLACE_EXISTING);
                broken = false;
            }
            Path fresh = file().resolveSibling("oa_builds.json.tmp");
            Files.writeString(fresh, CODEC.encodeStart(JsonOps.INSTANCE, all).getOrThrow().toString());
            Files.move(fresh, file(), StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) {
            LOG.warn("Could not write {}", file(), e);
        }
    }
}
