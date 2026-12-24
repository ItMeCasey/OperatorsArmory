package com.itmecasey.oa.fire;

import com.itmecasey.oa.ModContent;
import com.itmecasey.oa.gun.Grenade;
import com.itmecasey.oa.item.Rounds;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoveSimulationType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.projectile.ItemSupplier;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/** A grenade after it left the hand. It bounces and rolls until its fuse is through; a smoke then lies there and pours it out. */
public final class ThrownGrenade extends Projectile implements ItemSupplier {
    private static final EntityDataAccessor<ItemStack> ITEM = SynchedEntityData.defineId(ThrownGrenade.class, EntityDataSerializers.ITEM_STACK);
    private static final double GRAVITY = .05;
    /** Slower than this it lands without a sound and does not bounce, in blocks a tick. */
    private static final double SOFT = .14;

    /** How far it has tumbled, in degrees. Only for how it is drawn. */
    public float spin;
    public float spinBefore;
    private int age;
    private boolean struck;

    public ThrownGrenade(EntityType<? extends ThrownGrenade> type, Level level) {
        super(type, level);
    }

    public ThrownGrenade(ServerLevel level, LivingEntity owner, ItemStack stack) {
        this(ModContent.grenadeType(), level);
        setOwner(owner);
        ItemStack live = stack.copyWithCount(1);
        // no pin and no lever
        live.set(ModContent.PULLED, false);
        entityData.set(ITEM, live);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(ITEM, ItemStack.EMPTY);
    }

    @Override
    public ItemStack getItem() {
        return entityData.get(ITEM);
    }

    public int age() {
        return age;
    }

    @Override
    protected double getDefaultGravity() {
        return GRAVITY;
    }

    @Override
    public MoveSimulationType getMoveSimulationType() {
        return MoveSimulationType.SERVER_AND_CLIENT;
    }

    @Override
    public void tick() {
        super.tick();
        fly();
        if (!(level() instanceof ServerLevel level)) {
            return;
        }
        Grenade grenade = Grenade.of(Rounds.id(getItem()));
        if (grenade == null) {
            discard();
            return;
        }
        age++;
        if (grenade.kind() == Grenade.Kind.SMOKE) {
            if (age >= grenade.fuse() && !Smokes.pour(level, this, grenade, age - grenade.fuse())) {
                discard();
            }
        } else if (age >= grenade.fuse() || grenade.impact() && struck) {
            discard();
            Blasts.go(level, this, grenade);
        }
    }

    private void fly() {
        boolean wet = isInWater();
        Vec3 going = getDeltaMovement().scale(wet ? .8 : .985).add(0, wet ? -GRAVITY / 3 : -getGravity(), 0);
        LivingEntity body = level().isClientSide() ? null : struck(going);
        Vec3 from = position();
        move(MoverType.SELF, going);
        Vec3 went = position().subtract(from);
        boolean x = !Mth.equal(went.x, going.x);
        boolean y = !Mth.equal(went.y, going.y);
        boolean z = !Mth.equal(went.z, going.z);
        double hard = Math.max(x ? Math.abs(going.x) : 0, Math.max(y ? Math.abs(going.y) : 0, z ? Math.abs(going.z) : 0));
        double grip = y ? .72 : 1;
        Vec3 after = new Vec3((x ? -going.x * .4 : going.x) * grip, y ? Math.abs(going.y) > SOFT ? -going.y * .35 : 0 : going.y, (z ? -going.z * .4 : going.z) * grip);
        if (body != null) {
            after = new Vec3(-going.x * .15, going.y * .3, -going.z * .15);
            hard = going.length();
        }
        setDeltaMovement(after.horizontalDistanceSqr() < 1e-5 ? new Vec3(0, after.y, 0) : after);
        spinBefore = spin;
        spin += (float) (after.horizontalDistance() * (y ? 170 : 45));
        struck |= hard > SOFT;
        if (hard > SOFT) {
            needsSync = true;
            if (!level().isClientSide()) {
                level().playSound(null, getX(), getY(), getZ(), ModContent.sound("bounce"), SoundSource.PLAYERS, (float) Math.min(1, .25 + hard), .9F + random.nextFloat() * .2F);
            }
        }
    }

    /** Someone it hits on the way. It drops down in front of them. */
    private LivingEntity struck(Vec3 going) {
        if (going.lengthSqr() < .04) {
            return null;
        }
        for (Entity entity : level().getEntities(this, getBoundingBox().expandTowards(going), this::canHitEntity)) {
            if (entity instanceof LivingEntity living && (entity != getOwner() || age > 5) && !getBoundingBox().intersects(entity.getBoundingBox())) {
                return living;
            }
        }
        return null;
    }

    @Override
    public boolean canUsePortal(boolean ignorePassenger) {
        return true;
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        if (!getItem().isEmpty()) {
            output.store("Item", ItemStack.CODEC, getItem());
        }
        output.putInt("Age", age);
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        entityData.set(ITEM, input.read("Item", ItemStack.CODEC).orElse(ItemStack.EMPTY));
        age = input.getIntOr("Age", 0);
    }
}
