#!/usr/bin/env python3
"""Extrait les sprites Idle ANIMÉS (GIF, 8 directions) d'un Pokémon depuis un .chara PMDO.

Dans les .chara, le groupe FrameType 0 (Idle) ne contient qu'1 frame par
direction. L'animation idle rejouable correspond au groupe dont la 1re frame
est tenue longtemps (durée ~40, unités 60 fps) — FT1 pour la plupart des
espèces (vérifié au pixel sur les GIF existants : gengar, sableye, mimikyu).
Sélection : meilleur groupe (8 séquences, >=2 frames), priorité à une 1re
durée de 35-45 puis à FT1. Chaque frame est rognée à son bbox dans la tuile,
décalée par les offsets (ox, oy) de la frame, puis composée sur un canvas
commun à toutes les directions (largeur arrondie au multiple de 8, min 32 ;
8 px réservés en bas). Durées GIF = durée chara * 1000/60 ms (min 20 ms).

Sorties dans le dossier cible : {slug}_idle_{0..7}.gif et {slug}.png (pose = 1re frame dir 0 rognée).

Usage : python3 extraire_pokemon_anime.py <fichier.chara> <slug> <dossier_sortie>
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extraire_pokemon_chara import _parse_blob, _read_node, _walk, unpremultiply  # noqa: E402


def _resolve(groups, ft):
    seen = set()
    g = groups.get(ft)
    while g is not None and g["copy"] > -1 and g["copy"] not in seen:
        seen.add(g["copy"])
        g = groups.get(g["copy"])
    return g


def _choisir_groupe(groups):
    """Meilleur groupe animé (>=8 séquences, >=2 frames/séquence uniforme)."""
    best = None
    for ft in sorted(groups):
        g = _resolve(groups, ft)
        if g is None or len(g["seqs"]) < 8:
            continue
        counts = {len(s) for s in g["seqs"]}
        if len(counts) != 1 or counts.pop() < 2:
            continue
        d0 = g["seqs"][0][0][2]
        score = 0
        if 35 <= d0 <= 45:
            score += 100
        if all(s[0][2] == d0 for s in g["seqs"]):
            score += 20
        if ft == 1:
            score += 10
        cand = (score, -ft, ft, g)
        if best is None or cand[:2] > best[:2]:
            best = cand
    return best


def extraire(chara_path, slug, outdir):
    raw = Path(chara_path).read_bytes()
    root, _hdr = _read_node(raw)
    positions = sorted({nd["pos"] for nd in _walk(root) if nd["pos"]})
    chosen = None
    for i, p in enumerate(positions):
        end = positions[i + 1] if i + 1 < len(positions) else len(raw)
        try:
            d = _parse_blob(raw[p:end])
        except Exception:
            continue
        cand = _choisir_groupe(d["groups"])
        if cand and cand[0] >= 50:
            chosen = (d, cand[2], cand[3])
            break
        if chosen is None and cand:
            chosen = (d, cand[2], cand[3])
    if chosen is None:
        raise SystemExit(f"ERREUR : aucun groupe animé (>=8 séq., >=2 frames) dans {chara_path}")
    d, ft, g = chosen
    atlas = unpremultiply(d["image"])
    tw, th = d["tw"], d["th"]

    # Frames rognées + position (bbox tuile + offsets), toutes directions.
    dirs_frames = []
    minx = miny = 10 ** 9
    maxx = maxy = -10 ** 9
    for dir_idx in range(8):
        rows = []
        for (fx, fy, dur, flip, ox, oy, _sx, _sy) in g["seqs"][dir_idx]:
            tile = atlas.crop((fx * tw, fy * th, fx * tw + tw, fy * th + th))
            if flip:
                tile = tile.transpose(Image.FLIP_LEFT_RIGHT)
            bb = tile.getbbox()
            if bb is None:
                rows.append((None, dur))
                continue
            trim = tile.crop(bb)
            x, y = bb[0] + ox, bb[1] + oy
            rows.append((trim, dur, x, y))
            minx, miny = min(minx, x), min(miny, y)
            maxx, maxy = max(maxx, x + trim.width), max(maxy, y + trim.height)
        dirs_frames.append(rows)
    uw, uh = maxx - minx, maxy - miny
    W = max(32, int(math.ceil(uw / 8.0)) * 8)
    H = max(32, int(math.ceil((uh + 8) / 8.0)) * 8)
    dx = (W - uw) // 2 - minx
    dy = (H - 8 - uh) // 2 - miny

    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    pose = None
    for dir_idx, rows in enumerate(dirs_frames):
        frames, durs = [], []
        for row in rows:
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if row[0] is not None:
                canvas.alpha_composite(row[0], (row[2] + dx, row[3] + dy))
            frames.append(canvas)
            durs.append(max(20, int(round(row[1] * 1000.0 / 60.0))))
        frames[0].save(outdir / f"{slug}_idle_{dir_idx}.gif", format="GIF",
                       save_all=True, append_images=frames[1:], duration=durs,
                       loop=0, disposal=2, optimize=False)
        if dir_idx == 0 and rows and rows[0][0] is not None:
            pose = rows[0][0]
    if pose is not None:
        pose.save(outdir / f"{slug}.png")
    return {"slug": slug, "chara": str(chara_path), "ft": ft,
            "frames_par_dir": len(dirs_frames[0]),
            "durs_dir0": [r[1] for r in dirs_frames[0]],
            "canvas": [W, H],
            "pose": [pose.width, pose.height] if pose else None}


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    info = extraire(sys.argv[1], sys.argv[2], sys.argv[3])
    print(json.dumps(info, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
