package com.itmecasey.oa.range;

import com.itmecasey.barelycore.api.look.SyncedBlockEntity;
import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Armor;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import org.jspecify.annotations.Nullable;

/** The holes in a target, and what the last shot did. */
public class TargetBlockEntity extends SyncedBlockEntity {
    /** The oldest hole goes when there are more. */
    public static final int MOST = 60;
    private static final int FINE = 1000;

    /** A hole, in sixteenths of a block: from the middle to the right as the model lies, and up from the ground. */
    public record Mark(float across, float up) {
        double distance(Mark other) {
            return Math.hypot(across - other.across, up - other.up);
        }
    }

    private final List<Mark> marks = new ArrayList<>();
    private double damage;
    private double meters;
    private Armor.@Nullable Zone zone;
    private long last = Long.MIN_VALUE;

    public TargetBlockEntity(BlockPos pos, BlockState state) {
        super(ModContent.targetType(), pos, state);
    }

    public List<Mark> marks() {
        return marks;
    }

    /** What the last shot would have done to a body, all of its pellets together. */
    public double damage() {
        return damage;
    }

    public double meters() {
        return meters;
    }

    /** Where the last bullet hit, or null beside the figure. */
    public Armor.@Nullable Zone zone() {
        return zone;
    }

    /** How far apart the two holes are that are farthest from each other, in centimeters. */
    public double group() {
        double most = 0;
        for (int i = 0; i < marks.size(); i++) {
            for (int j = i + 1; j < marks.size(); j++) {
                most = Math.max(most, marks.get(i).distance(marks.get(j)));
            }
        }
        return most * 100 / 16;
    }

    /** Returns whether it is the first hit in this tick. */
    boolean hit(Mark mark, Armor.@Nullable Zone where, double damage, double meters, long now) {
        boolean first = now != last;
        last = now;
        marks.add(mark);
        if (marks.size() > MOST) {
            marks.removeFirst();
        }
        this.damage = first ? damage : this.damage + damage;
        this.zone = first || where != null ? where : zone;
        this.meters = meters;
        sync();
        return first;
    }

    /** Returns whether there was anything on it. */
    boolean clear() {
        boolean any = !marks.isEmpty();
        marks.clear();
        damage = meters = 0;
        zone = null;
        sync();
        return any;
    }

    private void sync() {
        if (level != null && !level.isClientSide()) {
            setChanged();
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
        }
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        output.putIntArray("marks", marks.stream().flatMapToInt(m -> java.util.stream.IntStream.of(Math.round(m.across * FINE), Math.round(m.up * FINE))).toArray());
        output.putDouble("damage", damage);
        output.putDouble("meters", meters);
        output.putString("zone", zone == null ? "" : zone.name());
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        marks.clear();
        int[] saved = input.getIntArray("marks").orElse(new int[0]);
        for (int i = 0; i + 1 < saved.length && marks.size() < MOST; i += 2) {
            marks.add(new Mark((float) saved[i] / FINE, (float) saved[i + 1] / FINE));
        }
        damage = input.getDoubleOr("damage", 0);
        meters = input.getDoubleOr("meters", 0);
        String name = input.getStringOr("zone", "");
        zone = null;
        for (Armor.Zone one : Armor.Zone.values()) {
            zone = one.name().equals(name) ? one : zone;
        }
    }
}
