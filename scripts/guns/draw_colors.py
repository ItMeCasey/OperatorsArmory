"""Colors shared by the painter and the parts that come in several."""
# the smokes: name, and the color of the smoke and of the band on the can
SMOKES = {"white": ("White", (226, 228, 230)), "red": ("Red", (206, 46, 40)), "orange": ("Orange", (236, 124, 32)), "yellow": ("Yellow", (240, 204, 48)), "green": ("Green", (62, 164, 66)),
          "blue": ("Blue", (48, 98, 206)), "purple": ("Purple", (138, 62, 190))}

# what armor and clothing can be colored: three colors each, the second is the darkest and also colors straps and boots
PATTERNS = {
    "black": ("Black", [(44, 46, 52)] * 3), "gray": ("Gray", [(112, 117, 124)] * 3), "white": ("White", [(214, 218, 222)] * 3), "tan": ("Tan", [(168, 142, 100)] * 3), "olive": ("Olive", [(92, 98, 62)] * 3), "navy": ("Navy", [(48, 58, 84)] * 3),
    "woodland": ("Woodland", [(98, 104, 62), (44, 52, 34), (112, 84, 54)]), "desert": ("Desert", [(188, 164, 120), (138, 106, 72), (212, 194, 154)]), "urban": ("Urban", [(134, 139, 146), (74, 79, 88), (178, 183, 189)]),
    "winter": ("Winter", [(216, 220, 224), (138, 148, 160), (184, 192, 200)])}
