#!/usr/bin/env python3
"""Génère les vignettes des maps installées (game/Data/Ground/*.rsground)
avec le rendu moteur (tools/render_ground_moteur.py), pour l'éditeur de
sélection des maps. Sortie : thumbs/<stem>.png (taille native)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GROUND = ROOT / "game" / "Data" / "Ground"
THUMBS = HERE / "thumbs"
sys.path.insert(0, str(ROOT / "tools"))
import render_ground_moteur as moteur  # noqa: E402


def main() -> None:
    THUMBS.mkdir(parents=True, exist_ok=True)
    stems = sorted(p.stem for p in GROUND.rglob("*.rsground"))
    print(f"{len(stems)} map(s) dans {GROUND}")
    for stem in stems:
        dest = THUMBS / f"{stem}.png"
        try:
            img, err = moteur.rendu(moteur.prepare(moteur.charge(stem)), 0)
            img.convert("RGBA").save(dest)
            print(f"  {stem}: {img.width}x{img.height} err={err} -> {dest.name}")
        except Exception as exc:  # vignette de remplacement lisible
            im = Image.new("RGBA", (384, 256), (34, 30, 26, 255))
            ImageDraw.Draw(im).text((12, 12), f"{stem}\nERREUR: {exc}", fill=(255, 180, 120, 255))
            im.save(dest)
            print(f"  {stem}: ERREUR {exc} (vignette de remplacement)")


if __name__ == "__main__":
    main()
