package com.itmecasey.oa.item;

/** Holds many rounds of one kind. {@code only} is the round a box is made for, or empty when it takes any. */
public final class AmmoBoxItem extends HolderItem {
    final String only;
    final int capacity;

    public AmmoBoxItem(Properties properties, String only, int capacity) {
        super(properties);
        this.only = only;
        this.capacity = capacity;
    }
}
