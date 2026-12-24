#!/usr/bin/env bash
# Runs the viewers part of the client tour once for each set of optional mods, frames in neoforge-26.3/run/viewers/<first mod>_*.png.
cd "$(dirname "$0")/.." || exit 1
shots=neoforge-26.3/run/screenshots
mkdir -p neoforge-26.3/run/viewers
for mods in "$@"; do
    rm -f $shots/oa_*
    python scripts/client_tour.py viewers "$mods" | grep -v "OA-TOUR shot"
    for f in $shots/oa_*.png; do cp "$f" "neoforge-26.3/run/viewers/${mods%%,*}_$(basename "$f")"; done
done
