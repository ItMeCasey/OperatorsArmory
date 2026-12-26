# A test add-on: a new gun platform with its own magazine and round, and one armor piece.
from addon_content import armor, gun, part, round_like, takes, tree

part("tern_receiver", "Tern T-9", "k9_receiver", gun="tern", colors={"poly": "tan", "poly2": "tan2"}, stats={"rpm": 700})
part("tern_magazine", "Tern T-9 Magazine", "m9c_magazine_long", slot="tern_mag")
takes("tern_receiver", "m9c_mag", "tern_mag")
round_like("tern_9", "9x19 Tern Load", "round_9_fmj", damage=7)
gun("tern", tree("tern_receiver", barrel=tree("k9_barrel_short"), mag=tree("tern_magazine")))
part("tern_vest", "Tern Vest", "soft_vest", colors={"navy": "olive", "navy2": "olive2"})
armor("tern_vest", tree("tern_vest"))
