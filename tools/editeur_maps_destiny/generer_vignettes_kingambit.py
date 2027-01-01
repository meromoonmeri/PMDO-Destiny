#!/usr/bin/env python3
"""Vignettes de TOUTES les maps de la branche kingambit (clone sparse local
dans /home/user/gh_kingambit) avec le rendu moteur, pour l'éditeur de
sélection des maps. Les banques .tile manquantes sont matérialisées à la
demande depuis le clone blobless (git show). Copie ensuite les .rsground
dans maps_kingambit/ (source servie par servir_maps.py)."""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CLONE = Path("/home/user/gh_kingambit")
GROUND = CLONE / "game" / "Data" / "Ground"
THUMBS = HERE / "thumbs"
COPIE = HERE / "maps_kingambit"
sys.path.insert(0, str(ROOT / "tools"))
import render_ground_moteur as moteur  # noqa: E402

moteur.ROOT = CLONE


def ensure_tile(nom: str) -> bool:
    for base in ("game/Content/Tile", "base/Content/Tile"):
        dest = CLONE / base / f"{nom}.tile"
        if dest.is_file():
            return True
        r = subprocess.run(["git", "-C", str(CLONE), "show", f"HEAD:{base}/{nom}.tile"],
                           capture_output=True)
        if r.returncode == 0 and r.stdout:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(r.stdout)
            return True
    return False


def manquantes():
    return [n for n, (raw, _pos) in moteur.Planches._slots.items() if raw is None]


def vignette_erreur(stem: str, exc) -> None:
    im = Image.new("RGBA", (384, 256), (34, 30, 26, 255))
    ImageDraw.Draw(im).text((12, 12), f"{stem}\nERREUR: {exc}", fill=(255, 180, 120, 255))
    im.save(THUMBS / f"{stem}.png")


def main() -> None:
    THUMBS.mkdir(parents=True, exist_ok=True)
    COPIE.mkdir(parents=True, exist_ok=True)
    stems = sorted(p.stem for p in GROUND.rglob("*.rsground"))
    print(f"{len(stems)} map(s) kingambit dans {GROUND}", flush=True)
    ok = 0
    for stem in stems:
        dest = THUMBS / f"{stem}.png"
        try:
            o = moteur.charge(stem)
            p = moteur.prepare(o)
            for _ in range(3):
                miss = manquantes()
                if not miss:
                    break
                fetched = 0
                for nom in miss:
                    if ensure_tile(nom):
                        fetched += 1
                    moteur.Planches._slots.pop(nom, None)
                if not fetched:
                    break
                p = moteur.prepare(o)
            img, err = moteur.rendu(p, 0)
            if max(img.width, img.height) > 512:
                s = 512 / max(img.width, img.height)
                img = img.resize((round(img.width * s), round(img.height * s)), Image.NEAREST)
            img.convert("RGBA").save(dest)
            ok += 1
            print(f"  {stem}: {img.width}x{img.height} err={err}", flush=True)
        except Exception as exc:
            vignette_erreur(stem, exc)
            print(f"  {stem}: ERREUR {exc}", flush=True)
    for p in GROUND.rglob("*.rsground"):
        shutil.copy(p, COPIE / p.name)
    print(f"Terminé : {ok}/{len(stems)} vignettes moteur OK ; {len(stems)} .rsground copiés dans {COPIE}", flush=True)


if __name__ == "__main__":
    main()
