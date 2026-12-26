package com.itmecasey.oa.api.client;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;
import java.util.function.Consumer;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/**
 * Right-click context menu actions other mods add to items on the Worn Gear screen.
 * Client only: register once while the client starts. Names and arguments here stay as they are.
 *
 * <p>Example for registering an action such as {@code Insure}:
 * <pre>{@code
 * ItemMenus.register(Identifier.fromNamespaceAndPath("oe", "insure"), 100, ctx -> {
 *     if (canInsure(ctx.stack())) {
 *         return List.of(new ItemMenus.Action(
 *                 Identifier.fromNamespaceAndPath("oe", "insure"),
 *                 Component.translatable("gui.oe.insure"),
 *                 true,
 *                 c -> sendInsurePacket(c.containerId(), c.slotIndex())));
 *     }
 *     return List.of();
 * });
 * }</pre>
 */
public final class ItemMenus {
    /**
     * Context passed to each registered provider when the player right-clicks a non-empty slot.
     *
     * @param slot        the hovered menu slot
     * @param stack       the non-empty item stack in that slot
     * @param locked      whether the player's inventory is currently locked (Raid world)
     * @param worn        whether the slot is a worn equipment, clothing, or carry slot
     * @param containerId the active {@code GearMenu} container id for safe server-side validation
     */
    public record Context(Slot slot, ItemStack stack, boolean locked, boolean worn, int containerId) {
        /** Convenience accessor for the slot index inside the active {@code GearMenu}. */
        public int slotIndex() {
            return slot.index;
        }
    }

    /**
     * A single entry in the item context menu.
     *
     * @param id      unique identifier for this action
     * @param label   localized label shown in the menu
     * @param enabled whether the action is clickable (disabled entries appear dimmed)
     * @param onClick callback invoked when the player clicks the entry
     */
    public record Action(Identifier id, Component label, boolean enabled, Consumer<Context> onClick) {
        public Action(Identifier id, Component label, Consumer<Context> onClick) {
            this(id, label, true, onClick);
        }
    }

    /** Supplies zero or more context-menu actions for an item right-click. */
    @FunctionalInterface
    public interface Provider {
        List<Action> actions(Context context);
    }

    private record Entry(Identifier id, int order, Provider provider) {
    }

    private static final List<Entry> PROVIDERS = new ArrayList<>();

    private ItemMenus() {
    }

    /**
     * Registers a context-menu provider with default order {@code 100}.
     * A provider with the same {@code id} is replaced.
     */
    public static synchronized void register(Identifier id, Provider provider) {
        register(id, 100, provider);
    }

    /**
     * Registers a context-menu provider. Lower {@code order} appears higher in the menu.
     * A provider with the same {@code id} is replaced.
     */
    public static synchronized void register(Identifier id, int order, Provider provider) {
        Objects.requireNonNull(id, "id");
        Objects.requireNonNull(provider, "provider");
        PROVIDERS.removeIf(entry -> entry.id().equals(id));
        PROVIDERS.add(new Entry(id, order, provider));
        PROVIDERS.sort(Comparator.comparingInt(Entry::order).thenComparing(entry -> entry.id().toString()));
    }

    /** Removes a previously registered provider by id. */
    public static synchronized void unregister(Identifier id) {
        PROVIDERS.removeIf(entry -> entry.id().equals(id));
    }

    /** Collects all actions offered by registered providers for the given context, in order. */
    public static synchronized List<Action> actions(Context context) {
        List<Action> out = new ArrayList<>();
        for (Entry entry : PROVIDERS) {
            List<Action> provided = entry.provider().actions(context);
            if (provided != null) {
                for (Action action : provided) {
                    if (action != null) {
                        out.add(action);
                    }
                }
            }
        }
        return List.copyOf(out);
    }
}
