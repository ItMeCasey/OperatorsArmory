package com.itmecasey.oa.item;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.fire.ThrownGrenade;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Fires a parachute flare from the inventory high up, where it hangs and lights what is below. */
public class FlareGunItem extends Item {
    private static final String ROUND = "oa:grenade_parachute_flare";
    private static final float SPEED = 2.4F;

    public FlareGunItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            ItemStack round = player.getInventory().getItem(i);
            if (!Rounds.id(round).equals(ROUND)) {
                continue;
            }
            if (level instanceof ServerLevel server) {
                ThrownGrenade flare = new ThrownGrenade(server, player, round.copyWithCount(1));
                flare.setPos(player.getX(), player.getEyeY() - .1, player.getZ());
                flare.shootFromRotation(player, player.getXRot(), player.getYRot(), 0, SPEED, .5F);
                server.addFreshEntity(flare);
                server.playSound(null, player, ModContent.sound("shot_g12"), SoundSource.PLAYERS, .8F, 1.4F);
                round.consume(1, player);
            }
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.PASS;
    }
}
