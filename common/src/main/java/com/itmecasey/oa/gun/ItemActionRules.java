package com.itmecasey.oa.gun;

import java.util.ArrayList;
import java.util.List;

/** Pure rules for which right-click actions apply to an item slot and where floating menus fit on screen. */
public final class ItemActionRules {
    public enum BuiltIn {
        INSPECT,
        VIEW,
        USE,
        INSTALL,
        UNLOAD,
        STRIP,
        EQUIP,
        UNEQUIP,
        DROP,
        DELETE
    }

    /** A screen position clamped so a rectangle of size {@code width} x {@code height} stays inside the screen margin. */
    public record Bounds(int x, int y) {
    }

    /** What the context menu needs to decide which OA actions are valid. */
    public record ItemFacts(
            boolean isGun,
            boolean hasDetachableMag,
            int gunRounds,
            boolean hasChamber,
            boolean isAmmoHolder,
            int holderRounds,
            boolean isWearable,
            boolean isWorn,
            boolean canInstall,
            boolean canUse,
            boolean canStrip) {
        public ItemFacts(
                boolean isGun,
                boolean hasDetachableMag,
                int gunRounds,
                boolean hasChamber,
                boolean isAmmoHolder,
                int holderRounds,
                boolean isWearable,
                boolean isWorn) {
            this(isGun, hasDetachableMag, gunRounds, hasChamber, isAmmoHolder, holderRounds, isWearable, isWorn, false, false, false);
        }

        public ItemFacts(
                boolean isGun,
                boolean hasDetachableMag,
                int gunRounds,
                boolean hasChamber,
                boolean isAmmoHolder,
                int holderRounds,
                boolean isWearable,
                boolean isWorn,
                boolean canInstall,
                boolean canUse) {
            this(isGun, hasDetachableMag, gunRounds, hasChamber, isAmmoHolder, holderRounds, isWearable, isWorn, canInstall, canUse, false);
        }

        public boolean canUnload() {
            return isGun && (hasDetachableMag || gunRounds > 0 || hasChamber)
                    || isAmmoHolder && holderRounds > 0;
        }

        public boolean canEquip() {
            return !isWorn && isWearable;
        }

        public boolean canUnequip() {
            return isWorn && isWearable;
        }
    }

    private ItemActionRules() {
    }

    /** Built-in OA actions in menu order, before {@code DROP} and {@code DELETE}. */
    public static List<BuiltIn> topActions(ItemFacts facts) {
        List<BuiltIn> out = new ArrayList<>();
        out.add(BuiltIn.INSPECT);
        out.add(BuiltIn.VIEW);
        if (facts.canUse()) {
            out.add(BuiltIn.USE);
        }
        if (facts.canInstall()) {
            out.add(BuiltIn.INSTALL);
        }
        if (facts.canUnload()) {
            out.add(BuiltIn.UNLOAD);
        }
        if (facts.canStrip()) {
            out.add(BuiltIn.STRIP);
        }
        if (facts.canEquip()) {
            out.add(BuiltIn.EQUIP);
        } else if (facts.canUnequip()) {
            out.add(BuiltIn.UNEQUIP);
        }
        return List.copyOf(out);
    }

    /** Destructive / final actions shown at the bottom of the menu. */
    public static List<BuiltIn> bottomActions() {
        return List.of(BuiltIn.DROP, BuiltIn.DELETE);
    }

    /** All built-in actions in order, without external mod actions. */
    public static List<BuiltIn> allActions(ItemFacts facts) {
        List<BuiltIn> out = new ArrayList<>(topActions(facts));
        out.addAll(bottomActions());
        return List.copyOf(out);
    }

    /** Clamps a floating box inside {@code [margin, screenW - margin]} and {@code [margin, screenH - margin]}. */
    public static Bounds clamp(int x, int y, int width, int height, int screenW, int screenH, int margin) {
        int maxX = Math.max(margin, screenW - width - margin);
        int maxY = Math.max(margin, screenH - height - margin);
        return new Bounds(Math.clamp(x, margin, maxX), Math.clamp(y, margin, maxY));
    }
}
