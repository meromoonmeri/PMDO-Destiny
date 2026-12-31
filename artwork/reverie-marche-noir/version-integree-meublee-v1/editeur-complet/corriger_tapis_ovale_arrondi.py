#!/usr/bin/env python3
"""Tapis central ancien : ovale complet et arrondi (2026-12-31).

Historique des demandes :
1. « il doit être harmonieux et arrondi » (capture avec plats haut/bas) ;
2. tentative de calottes locales haut/bas seulement — rejetée par
   l'utilisateur (« non, la version d'avant ») ;
3. état restauré : la version ovale complet ci-dessous.

Silhouette = ellipse complète inscrite dans le canvas 257x126
(centre (128,62.5), rx=119 conservé, ry=57.5 -> y5..120), bord
anti-aliasé ~2 px. La nouvelle ellipse est incluse dans l'ancienne
(ry d'origine ~64,4, coupée par le cadre) : texture intérieure et logo
central intégralement conservés, aucun pixel inventé. Source toujours
la sauvegarde .avant-plat-2026-12-31.bak (idempotent). Variantes
d'ambiance réproduites (gains canoniques validés, rint, alpha>0).
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
GAINS = {"jour": (1.05, 1.02, 0.98), "aube": (1.07, 0.89, 0.96),
         "crepuscule": (1.10, 0.85, 0.69), "nuit": (0.52, 0.62, 0.94)}
CX, CY, RX, RY = 128.0, 62.5, 119.0, 57.5


def arrondir(im):
    a = np.array(im).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - CX) / RX) ** 2 + ((yy - CY) / RY) ** 2)
    alpha_new = np.clip((1.015 - d) / 0.03, 0, 1) * 255.0
    rgb = a[..., :3].copy()
    old_opaque = a[..., 3] > 128
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    fill = np.median(rgb[old_opaque & (lum < 60)], axis=0)
    zone_new = alpha_new > 0
    rgb[zone_new & ~old_opaque] = fill
    out = a.copy()
    out[..., :3] = rgb
    out[..., 3] = alpha_new
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def variante(im, gains):
    a = np.array(im).astype(np.float32)
    m = a[..., 3] > 0
    for c in range(3):
        a[..., c][m] = np.clip(np.rint(a[..., c][m] * gains[c]), 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def main():
    main_path = HERE / "assets" / "mobilier" / "ancien" / "ancien_tapis_central.png"
    bak = main_path.with_suffix(".png.avant-plat-2026-12-31.bak")
    rounded = arrondir(Image.open(bak).convert("RGBA"))
    rounded.save(main_path)
    print("ovale complet arrondi restauré (source: sauvegarde .avant-plat)")
    for amb, gains in GAINS.items():
        p = HERE / "assets" / "amb" / amb / "mobilier" / "ancien" / "ancien_tapis_central.png"
        if p.exists():
            variante(rounded, gains).save(p)
            print("variante réproduite:", amb)


if __name__ == "__main__":
    main()
