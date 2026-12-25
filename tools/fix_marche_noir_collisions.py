#!/usr/bin/env python3
"""Restaure les bounds de collision attendus par RogueEssence pour le Marché noir.

Le tableau obstacles était présent et tagué, mais toutes ses cellules avaient
perdu Bounds. Les cartes comparables (Reverie Town/Promontoire) définissent une
boîte 8x8 par cellule; sans ces rectangles, le moteur ne peut pas appliquer les
Tags à la position du héros/compagnon.
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "game/Data/Ground/reverie_marche_noir.rsground"
TILE = 8
# Léger décalage du trio posé au bord du couloir vers la boutique Mimiqui.
# Leur empreinte 16x16 formait un bouchon avec les collisions activées.
SHOPPER_POSITIONS = {
    "Roublenard": {"X": 397, "Y": 189},
    "Scorvol": {"X": 426, "Y": 219},
    "Tenefix": {"X": 397, "Y": 251},
}


def main() -> None:
    doc = json.loads(MAP.read_text(encoding="utf-8-sig"))
    grid = doc["Object"]["obstacles"]
    for x, column in enumerate(grid):
        for y, cell in enumerate(column):
            cell["Bounds"] = {"X": x * TILE, "Y": y * TILE, "Width": TILE, "Height": TILE}
    chars = {c["EntName"]: c for c in doc["Object"]["Entities"][0]["MapChars"]}
    for name, position in SHOPPER_POSITIONS.items():
        chars[name]["serializationLoc"] = position
    MAP.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{MAP.name}: bounds 8x8 ajoutés à {sum(map(len, grid))} cellules; Tags conservés")


if __name__ == "__main__":
    main()
