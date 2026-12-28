package com.itmecasey.oa.range;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Armor;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

/** A target the size of a player, two blocks high. FACING points at whoever stands in front. Paper lets bullets through, steel stops them and rings. */
public class TargetBlock extends Block implements EntityBlock {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    /** Where the drawn figure stands on the board, in sixteenths of a block: its feet, its eyes and the bottom of its head. */
    private static final double FEET = 3;
    private static final double EYES = 27.7;
    private static final double HEAD = 24;
    private static final double HALF_WIDTH = 4.5;

    private final boolean steel;
    /** By half and facing: the parts that bullets hit, and those with the stand. */
    private final VoxelShape[] boards = new VoxelShape[8];
    private final VoxelShape[] shapes = new VoxelShape[8];

    public TargetBlock(Properties properties, boolean steel) {
        super(properties);
        this.steel = steel;
        double[][] board = steel ? new double[][] {{3, 8, 7.4, 13, 23.8, 8.4}, {5.2, 24, 7.4, 10.8, 30.4, 8.4}} : new double[][] {{2, 2, 7.4, 14, 31.4, 8.2}};
        double[][] stand = {{1, 0, 3, 15, 1, 13}};
        for (Direction facing : Direction.Plane.HORIZONTAL) {
            for (DoubleBlockHalf half : DoubleBlockHalf.values()) {
                int i = index(half, facing);
                boards[i] = shape(board, half, facing);
                shapes[i] = Shapes.or(boards[i], shape(stand, half, facing));
            }
        }
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(HALF, DoubleBlockHalf.LOWER));
    }

    private static int index(DoubleBlockHalf half, Direction facing) {
        return facing.get2DDataValue() * 2 + half.ordinal();
    }

    private static VoxelShape shape(double[][] boxes, DoubleBlockHalf half, Direction facing) {
        VoxelShape out = Shapes.empty();
        double under = half == DoubleBlockHalf.LOWER ? 0 : 16;
        for (double[] b : boxes) {
            double y0 = Math.max(0, b[1] - under);
            double y1 = Math.min(16, b[4] - under);
            if (y1 > y0) {
                double[] p = turned(b[0] - 8, b[2] - 8, facing);
                double[] q = turned(b[3] - 8, b[5] - 8, facing);
                out = Shapes.or(out, box(Math.min(p[0], q[0]) + 8, y0, Math.min(p[1], q[1]) + 8, Math.max(p[0], q[0]) + 8, y1, Math.max(p[1], q[1]) + 8));
            }
        }
        return out;
    }

    /** From the model, which faces north, to the world; both from the middle of the block. */
    private static double[] turned(double x, double z, Direction facing) {
        return switch (facing) {
            case EAST -> new double[] {-z, x};
            case SOUTH -> new double[] {-x, -z};
            case WEST -> new double[] {z, -x};
            default -> new double[] {x, z};
        };
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, HALF);
    }

    public boolean steel() {
        return steel;
    }

    private static BlockPos lower(BlockState state, BlockPos pos) {
        return state.getValue(HALF) == DoubleBlockHalf.LOWER ? pos : pos.below();
    }

    /** What a bullet did: the place on the figure, null beside it, and the damage a body would have taken. */
    public record Hit(Armor.@Nullable Zone zone, double damage) {
        public boolean head() {
            return zone != null && zone.slot() == Armor.Zone.HEAD.slot();
        }
    }

    /** A bullet hit it here. Null when it only hit the stand. {@code damage} is what it would do to a body, {@code head} what a hit to the head multiplies that by. */
    public @Nullable Hit hit(ServerLevel level, BlockPos pos, BlockState state, Vec3 at, double damage, double head, double meters) {
        BlockPos lower = lower(state, pos);
        if (!(level.getBlockEntity(lower) instanceof TargetBlockEntity target)) {
            return null;
        }
        double x = (at.x - lower.getX() - .5) * 16;
        double z = (at.z - lower.getZ() - .5) * 16;
        double across = switch (state.getValue(FACING)) {
            case EAST -> z;
            case SOUTH -> -x;
            case WEST -> -z;
            default -> x;
        };
        double up = (at.y - lower.getY()) * 16;
        if (up < 1.5) {
            return null;
        }
        Armor.Zone zone = zone(across, up);
        Hit hit = new Hit(zone, zone == null ? 0 : damage * (zone.slot() == Armor.Zone.HEAD.slot() ? head : 1));
        boolean first = target.hit(new TargetBlockEntity.Mark((float) across, (float) up), zone, hit.damage(), meters, level.getGameTime());
        if (steel && first) {
            level.playSound(null, at.x, at.y, at.z, ModContent.sound("target_steel"), SoundSource.BLOCKS, 2, .97F + level.getRandom().nextFloat() * .06F);
        }
        return hit;
    }

    /** The place on the figure, or null beside it. */
    static Armor.@Nullable Zone zone(double across, double up) {
        boolean head = up >= HEAD;
        double wide = head ? 2.8 : up < 12.5 ? 3.2 : HALF_WIDTH + .5;
        return up < FEET || up > 30.6 || Math.abs(across) > wide ? null : Armor.zone(head, (up - FEET) / (EYES - FEET), -1, across / HALF_WIDTH);
    }

    @Override
    public @Nullable BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockPos above = context.getClickedPos().above();
        Level level = context.getLevel();
        return above.getY() <= level.getMaxY() && level.getBlockState(above).canBeReplaced(context) ? defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite()) : null;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity by, ItemStack stack) {
        super.setPlacedBy(level, pos, state, by, stack);
        level.setBlockAndUpdate(pos.above(), state.setValue(HALF, DoubleBlockHalf.UPPER));
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction side, BlockPos neighborPos, BlockState neighbor,
            RandomSource random) {
        if (side == state.getValue(HALF).getDirectionToOther() && !(neighbor.is(this) && neighbor.getValue(HALF) != state.getValue(HALF))) {
            return Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, level, ticks, pos, side, neighborPos, neighbor, random);
    }

    /** In creative the lower half must go without its drop, or breaking the upper half would give the target back. */
    @Override
    public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        BlockPos lower = lower(state, pos);
        BlockState other = level.getBlockState(lower);
        if (!level.isClientSide() && player.preventsBlockDrops() && !lower.equals(pos) && other.is(this) && other.getValue(HALF) == DoubleBlockHalf.LOWER) {
            level.setBlock(lower, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
            level.levelEvent(player, 2001, lower, Block.getId(other));
        }
        return super.playerWillDestroy(level, pos, state, player);
    }

    /** A fresh sheet, or fresh paint. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide() && level.getBlockEntity(lower(state, pos)) instanceof TargetBlockEntity target && target.clear()) {
            level.playSound(null, pos, ModContent.sound(steel ? "target_paint" : "target_paper"), SoundSource.BLOCKS, 1, 1);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return state.getValue(HALF) == DoubleBlockHalf.LOWER ? new TargetBlockEntity(pos, state) : null;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes[index(state.getValue(HALF), state.getValue(FACING))];
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return boards[index(state.getValue(HALF), state.getValue(FACING))];
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return false;
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return rotate(state, mirror.getRotation(state.getValue(FACING)));
    }
}
