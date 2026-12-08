#!/usr/bin/env python3
"""Every row of the art pack manifest carries the art licence, an author and a tool, and its file exists. A font may
instead be under the SIL Open Font License 1.1 (OFL-1.1), with OFL.txt beside it (Teko, game ROBO-265). A sound may
instead be under CC0-1.0, CC-BY-3.0, CC-BY-4.0 or CC-BY-SA-3.0, when sounds/CREDITS.txt names its file (game ROBO-312)."""
import os
import sys

manifest = sys.argv[1]
root = os.path.dirname(manifest)
bad = 0
CC = {"CC0-1.0", "CC-BY-3.0", "CC-BY-4.0", "CC-BY-SA-3.0"}
credits_path = os.path.join(root, "sounds", "CREDITS.txt")
credits = open(credits_path, encoding="utf-8").read().split("\n") if os.path.isfile(credits_path) else []
for n, line in enumerate(open(manifest, encoding="utf-8"), 1):
    cols = line.rstrip("\n").split("\t")
    if n == 1 or line.startswith("#"):
        continue
    ofl = len(cols) >= 8 and cols[6] == "OFL-1.1" and cols[2] == "font" and os.path.isfile(os.path.join(root, os.path.dirname(cols[1]), "OFL.txt"))
    cc = len(cols) >= 8 and cols[6] in CC and cols[2] == "sound" and os.path.basename(cols[1]) in credits
    if len(cols) < 8 or (cols[6] != "LicenseRef-RV2-Art" and not ofl and not cc) or not cols[4] or not cols[5] or not os.path.isfile(os.path.join(root, cols[1])):
        print(f"{manifest}:{n}: bad row: {line.strip()}")
        bad += 1
sys.exit(1 if bad else 0)
