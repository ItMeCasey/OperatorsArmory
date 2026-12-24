package com.itmecasey.oa.bench;

import com.itmecasey.barelycore.api.look.SyncedBlockEntity;
import com.itmecasey.oa.ModContent;
import net.minecraft.core.BlockPos;
import net.minecraft.world.Containers;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** The gun on the bench. Clients get it too, to draw it lying there. */
public class GunsmithWorkbenchBlockEntity extends SyncedBlockEntity {
    private final SimpleContainer gun = new SimpleContainer(1) {
        @Override
        public void setChanged() {
            super.setChanged();
            sync();
        }
    };

    public GunsmithWorkbenchBlockEntity(BlockPos pos, BlockState state) {
        super(ModContent.benchType(), pos, state);
    }

    public SimpleContainer container() {
        return gun;
    }

    public ItemStack gun() {
        return gun.getItem(0);
    }

    private void sync() {
        if (level != null && !level.isClientSide()) {
            setChanged();
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
        }
    }

    @Override
    public void preRemoveSideEffects(BlockPos pos, BlockState state) {
        if (level != null && !level.isClientSide()) {
            Containers.dropItemStack(level, pos.getX(), pos.getY(), pos.getZ(), gun.removeItemNoUpdate(0));
        }
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        output.store("gun", ItemStack.OPTIONAL_CODEC, gun());
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        gun.getItems().set(0, input.read("gun", ItemStack.OPTIONAL_CODEC).orElse(ItemStack.EMPTY));
    }
}
