#!/usr/bin/env python3
"""Nettoyage LÉGER de la roche du Marché noir — repart de la version d'avant.

L'utilisateur a rejeté la reconstruction lissée (posterisation/palette
continue = autre texture). On restaure donc les bases d'origine
(.avant-roche-2026-12-31.bak) et on ne corrige QUE les pixels inconstants :
- frange verte semi-transparente du détourage repeinte en ton de roche
  voisine (champ normalisé) ;
- pixels aberrants isolés (étincelles crème/noires perdues dans la trame) :
  remplacés par la médiane locale, seulement si l'écart est fort ;
- grain harmonisé très légèrement (fondu 28% vers un flou sigma 0.9
  normalisé dans le masque) — formes, palette et ombres d'origine
  inchangées.

Masque roche : celui de corriger_roche_marche_noir.py (hors sol, eau,
fenêtre). Remplacements seulement dans la roche érodée (bords protégés),
fondu sur 3 px autour des zones protégées. Alpha inchangé.

Usage :
  python3 nettoyer_roche_leger.py --proto   # prototype aube plain
  python3 nettoyer_roche_leger.py           # applique aux 24 bases vides
"""
from __future__ import annotations
import hashlib
import importlib.util
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "corr", HERE / "corriger_roche_marche_noir.py")
corr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(corr)


def clean(im):
    a = np.array(im).astype(np.float32)
    rgb = a[..., :3]
    alpha = a[..., 3]
    rock, green, _gray, protect = corr.masks(
        rgb.astype(np.uint8), alpha.astype(np.uint8))
    if rock.sum() < 1000:
        raise ValueError("pas de roche")
    out = rgb.copy()
    w = rock.astype(np.float32)
    # champ couleur normalisé dans la roche (pour la frange verte)
    den = ndimage.gaussian_filter(w, 2.0)
    field = np.stack([
        ndimage.gaussian_filter(rgb[..., c] * w, 2.0) / np.maximum(den, 1e-6)
        for c in range(3)], axis=-1)
    # harmonisation douce du grain (28% vers flou sigma 0.9 normalisé)
    den_small = ndimage.gaussian_filter(w, 0.9)
    soft = np.stack([
        ndimage.gaussian_filter(out[..., c] * w, 0.9) / np.maximum(den_small, 1e-6)
        for c in range(3)], axis=-1)
    rock_in = ndimage.binary_erosion(rock, structure=np.ones((3, 3)))
    out[rock_in] = out[rock_in] * 0.72 + soft[rock_in] * 0.28
    # pixels aberrants isolés -> médiane locale (seuils forts)
    for size, thr, blend, er in ((3, 34, 0.85, 1), (5, 46, 0.70, 2)):
        med = np.stack([ndimage.median_filter(out[..., c], size=size)
                        for c in range(3)], axis=-1)
        diff = np.abs(out - med).max(axis=2)
        zone = ndimage.binary_erosion(rock, structure=np.ones((3, 3)),
                                      iterations=er)
        sel = zone & (diff > thr)
        if sel.any():
            out[sel] = out[sel] * (1 - blend) + med[sel] * blend
    # fondu court autour des zones protégées (évite les coutures nettes)
    dist = ndimage.distance_transform_edt(~protect)
    band = rock & (dist > 0) & (dist < 3)
    if band.any():
        f = (dist[band] / 3.0)[..., None].astype(np.float32)
        out[band] = rgb[band] * (1.0 - f) + out[band] * f
    # frange verte : repeinte par le champ roche voisin (alpha conservé)
    near = ndimage.binary_dilation(rock, structure=np.ones((11, 11)))
    left = green & near & ~rock
    if left.any():
        out[left] = field[left] * 0.92
    res = a.copy()
    use_rock = rock | left
    res[..., :3][use_rock] = out[use_rock]
    return Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), "RGBA"), rock


def main():
    import sys
    if "--proto" in sys.argv:
        src = corr.HERE / "assets" / "maps" / "reverie_marche_noir_aube.png"
        out_im, rock = clean(Image.open(src).convert("RGBA"))
        dst = Path("/home/user/crops_v25/proto_leger_aube.png")
        out_im.save(dst)
        print(f"proto léger -> {dst} (roche {100*rock.mean():.1f}%)")
        return
    cache = {}
    for f in corr.targets():
        src = f.with_suffix(".png.avant-roche-2026-12-31.bak")
        if not src.exists():
            print("sans backup, ignoré:", f)
            continue
        im = Image.open(src).convert("RGBA")
        h = hashlib.md5(im.tobytes()).hexdigest()
        if h not in cache:
            cache[h], _ = clean(im)
        cache[h].save(f)
        print("nettoyé (léger):", f.relative_to(corr.ROOT))


if __name__ == "__main__":
    main()
