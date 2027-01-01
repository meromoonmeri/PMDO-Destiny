#!/usr/bin/env python3
"""Extrait les sprites Idle (8 directions) d'un Pokémon depuis un .chara PMDO.

Le groupe FrameType 0 (Idle) contient une séquence par direction
(0 Bas, 1 Bas-droite, 2 Droite, 3 Haut-droite, 4 Haut, 5 Haut-gauche,
6 Gauche, 7 Bas-gauche), 1 frame par séquence. Sorties dans le dossier
cible : {slug}_idle_{0..7}.png (canvas commun, pieds alignés en bas)
et {slug}.png (direction 0 rognée). Le parseur .chara reprend celui de
construire_editeur_complet.py (_read_node/_parse_blob/unpremultiply).

Usage : python3 extraire_pokemon_chara.py <fichier.chara> <slug> <dossier_sortie>
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def _rd(fmt, data, pos):
    n = struct.calcsize(fmt)
    v = struct.unpack_from(fmt, data, pos)
    return (v[0] if len(v) == 1 else v), pos + n


def _read_node(data, pos=0):
    (position, count), pos = _rd("<qi", data, pos)
    kids = {}
    for _ in range(count):
        key, pos = _rd("<i", data, pos)
        sub, pos = _read_node(data, pos)
        kids[key] = sub
    return {"pos": position, "kids": kids}, pos


def _walk(node):
    yield node
    for k in sorted(node["kids"]):
        yield from _walk(node["kids"][k])


def _parse_blob(blob):
    pos = 0
    length, pos = _rd("<q", blob, pos)
    png = blob[pos:pos + length]
    pos += length
    image = Image.open(io.BytesIO(png)).convert("RGBA")
    (tw, th), pos = _rd("<ii", blob, pos)
    (_shadow, offcount), pos = _rd("<ii", blob, pos)
    pos += offcount * 32
    keycount, pos = _rd("<i", blob, pos)
    groups = {}
    for _ in range(keycount):
        (ft, internal, copyof), pos = _rd("<iii", blob, pos)
        g = {"internal": internal, "copy": copyof, "seqs": []}
        if copyof <= -1:
            (_r, _h, _ret, seqcount), pos = _rd("<iiii", blob, pos)
            for _s in range(seqcount):
                fc, pos = _rd("<i", blob, pos)
                frames = []
                for _f in range(fc):
                    (fx, fy, dur), pos = _rd("<iii", blob, pos)
                    flip, pos = _rd("?", blob, pos)
                    (ox, oy, sx, sy), pos = _rd("<iiii", blob, pos)
                    frames.append((fx, fy, dur, bool(flip), ox, oy, sx, sy))
                g["seqs"].append(frames)
        groups[ft] = g
    return {"image": image, "tw": tw, "th": th, "groups": groups}


def unpremultiply(im):
    a = np.asarray(im).astype(np.float32)
    al = a[:, :, 3]
    keep = al > 0
    out = a.copy()
    if np.any(keep) and np.all(a[keep, :3] <= al[keep, None] + 1):
        out[keep, :3] = np.clip(np.rint(a[keep, :3] * 255.0 / al[keep, None]), 0, 255)
    out[al == 0] = 0
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def trim_alpha(im, thr=0):
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.where(a > thr)
    if len(xs) == 0:
        return None
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    chara_path, slug, outdir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    raw = chara_path.read_bytes()
    root, _hdr = _read_node(raw)
    positions = sorted({nd["pos"] for nd in _walk(root) if nd["pos"]})
    blob = None
    idle_group = None
    for i, p in enumerate(positions):
        end = positions[i + 1] if i + 1 < len(positions) else len(raw)
        try:
            d = _parse_blob(raw[p:end])
        except Exception:
            continue
        g = d["groups"].get(0)
        if g and g["copy"] > -1:  # Idle = copie d'un autre groupe (ex. Koffing/Smogogo : copie du groupe 1)
            g = d["groups"].get(g["copy"], g)
        if g and g["copy"] <= -1 and len(g["seqs"]) >= 8:
            blob = d
            idle_group = g
            break
    if blob is None:
        print(f"ERREUR : groupe Idle (0) introuvable dans {chara_path}")
        return 1
    atlas = unpremultiply(blob["image"])
    tw, th = blob["tw"], blob["th"]
    trimmed = []
    for dir_idx in range(8):
        fx, fy, _dur, flip, _ox, _oy, _sx, _sy = idle_group["seqs"][dir_idx][0]
        tile = atlas.crop((fx * tw, fy * th, fx * tw + tw, fy * th + th))
        if flip:
            tile = tile.transpose(Image.FLIP_LEFT_RIGHT)
        t = trim_alpha(tile)
        trimmed.append(t if t is not None else tile)
    W = max(t.width for t in trimmed)
    H = max(t.height for t in trimmed)
    outdir.mkdir(parents=True, exist_ok=True)
    infos = {}
    for dir_idx, t in enumerate(trimmed):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(t, ((W - t.width) // 2, H - t.height))
        dest = outdir / f"{slug}_idle_{dir_idx}.png"
        canvas.save(dest)
        infos[str(dir_idx)] = {"src": dest.name, "w": W, "h": H}
    trimmed[0].save(outdir / f"{slug}.png")
    print(json.dumps({"slug": slug, "chara": str(chara_path), "tile": [tw, th],
                      "canvas": [W, H], "pose": [trimmed[0].width, trimmed[0].height],
                      "dirs": infos}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
