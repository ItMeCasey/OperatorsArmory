"""Makes another mod's models, icons, item definitions, data and names from its content.py, with none of the mod's own sheets copied.

    python scripts/guns/addon.py <mod id> <content.py> <resources folder>
"""
import os
import sys
from pathlib import Path

if __name__ == "__main__":
    mod, content, out = sys.argv[1:]
    os.environ |= {"OA_ADDON_ID": mod, "OA_ADDON": str(Path(content).resolve()), "OA_ADDON_OUT": str(Path(out).resolve())}
    import make_assets

    make_assets.main()
