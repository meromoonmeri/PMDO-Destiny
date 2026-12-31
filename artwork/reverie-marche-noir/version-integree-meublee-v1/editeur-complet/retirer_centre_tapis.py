#!/usr/bin/env python3
"""Tapis central ancien : retrait du blanc qui encercle l'ovale.

Demandes utilisateur (2026-12-31, état final) :
- garder le logo central (crâne à l'étoile + os) ;
- retirer le cercle blanc autour du logo ;
- retirer le blanc qui encercle la forme du tapis (bordure blanche
  en zigzag du pourtour de l'ovale).

Résultat : ovale noir uni + logo blanc central, sans cercle ni bordure.
On repart de la sauvegarde .avant-centre (asset d'origine, défaut 39
corrigé) : anneau = composante blanche centrale 456 px (bbox
x77-179 y12-114) ; bordure = pixels blancs/gris (lum > 55) situés à
<= 11 px de la silhouette (le logo est à >= ~30 px du bord, protégé).
Remplissage par la médiane du noir intérieur (22,18,20). Alpha inchangé.
Variantes d'ambiance réproduites avec les gains canoniques validés
(rint, alpha>0) : jour (1.05,1.02,0.98), aube (1.07,0.89,0.96),
crepuscule (1.10,0.85,0.69), nuit (0.52,0.62,0.94).
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
GAINS = {"jour": (1.05, 1.02, 0.98), "aube": (1.07, 0.89, 0.96),
         "crepuscule": (1.10, 0.85, 0.69), "nuit": (0.52, 0.62, 0.94)}
CENTRE = (128.0, 63.0)


def nettoyer(im):
    a = np.array(im).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3]
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    opaque = alpha > 128
    inside10 = ndimage.binary_erosion(opaque, structure=np.ones((3, 3)), iterations=10)
    # --- anneau (cercle autour du logo) : composante blanche quasi carrée
    white = (lum > 170) & opaque & inside10
    lab, n = ndimage.label(white)
    ring = None
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(xs) < 50:
            continue
        wdt, hgt = xs.max() - xs.min(), ys.max() - ys.min()
        if abs(wdt - hgt) <= 6 and wdt > 80 and abs(xs.mean() - CENTRE[0]) < 3 \
                and abs(ys.mean() - CENTRE[1]) < 3:
            ring = lab == i
            break
    if ring is None:
        raise RuntimeError("anneau/cercle introuvable")
    # --- bordure : blanc/gris dans la bande <= 19 px de la silhouette
    # (la bande est plus épaisse en couronne haut/bas ; le logo est à
    # >= ~27 px du bord et son voisinage est explicitement protégé)
    dist_in = ndimage.distance_transform_edt(opaque)
    border = opaque & (dist_in <= 19) & (lum > 55)
    logo = white & ~ring
    logo_guard = ndimage.binary_dilation(logo, structure=np.ones((3, 3)), iterations=3)
    border &= ~logo_guard
    # couronnes haut/bas : l'ovale touche les bords du canvas au centre,
    # la distance au bord y est trompeuse (29-35 px) ; on traite les zones
    # au-dessus/en dessous du logo (logo y35-86, zones y<24 / y>102)
    yy, xx = np.indices(lum.shape)
    crown = opaque & (lum > 55) & (xx >= 100) & (xx <= 156) \
        & ((yy < 24) | (yy > 102)) & ~logo_guard
    border |= crown
    # croissance limitée le long des pixels clairs du bord extérieur
    # (restes semi-transparents de la lisière blanche, couronnes)
    for _ in range(6):
        grown = ndimage.binary_dilation(border, structure=np.ones((3, 3)))
        add = grown & (alpha > 0) & (lum > 90) & ~logo_guard
        if not add.any():
            break
        border |= add
    mask = ring | border
    # remplissage : médiane du noir intérieur
    dark = inside10 & (lum < 60)
    fill = np.median(rgb[dark], axis=0)
    out = a.copy()
    out[..., :3][mask] = fill
    return (Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA"),
            int(ring.sum()), int(border.sum()), fill)


def variante(im, gains):
    a = np.array(im).astype(np.float32)
    m = a[..., 3] > 0
    for c in range(3):
        a[..., c][m] = np.clip(np.rint(a[..., c][m] * gains[c]), 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def main():
    main_path = HERE / "assets" / "mobilier" / "ancien" / "ancien_tapis_central.png"
    bak = main_path.with_suffix(".png.avant-centre-2026-12-31.bak")
    src = bak if bak.exists() else main_path
    cleaned, n_ring, n_border, fill = nettoyer(Image.open(src).convert("RGBA"))
    print(f"cercle retiré : {n_ring} px ; bordure blanche retirée : {n_border} px ; "
          f"remplissage {fill}")
    cleaned.save(main_path)
    for amb, gains in GAINS.items():
        p = HERE / "assets" / "amb" / amb / "mobilier" / "ancien" / "ancien_tapis_central.png"
        if p.exists():
            variante(cleaned, gains).save(p)
            print("variante réproduite:", amb)


if __name__ == "__main__":
    main()
