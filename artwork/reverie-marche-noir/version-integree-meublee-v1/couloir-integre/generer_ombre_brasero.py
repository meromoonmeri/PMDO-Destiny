#!/usr/bin/env python3
"""Génère l'ombre de brasero du couloir (aplats pixel, AUCUN dégradé flou).

Référence : capture joueur (uploads/image-26.png) — ombre brune elliptique
sous la coupe et les pieds du brasero, bords en marches d'escalier nettes.
Trois niveaux d'opacité seulement + un noyau de contact plus sombre :
aucune interpolation, aucun flou gaussien, aucun élément « produit par le projet ».
"""
from pathlib import Path

import numpy as np
from PIL import Image

ED = Path(__file__).resolve().parent.parent / "editeur-complet"
DEST = ED / "assets/couloir-base/ombre_brasero_couloir.png"
W, H = 56, 20
COULEUR = (30, 18, 6)          # brun très sombre (assombrissement, pas du noir pur)


def ellipse(w, h, cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2


a = np.zeros((H, W), np.uint8)
d = ellipse(W, H, 27.5, 9.5, 28.0, 10.0)
a[d <= 1.00] = 45             # pourtour discret (marche extérieure)
a[d <= 0.72] = 90             # corps de l'ombre
a[d <= 0.40] = 138            # coeur
d2 = ellipse(W, H, 24.0, 11.0, 17.0, 5.0)
a[d2 <= 1.00] = 160           # contact sous les pieds, décalé en bas/gauche

rgba = np.zeros((H, W, 4), np.uint8)
rgba[:, :, :3] = COULEUR
rgba[:, :, 3] = a
DEST.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray(rgba, "RGBA").save(DEST, optimize=False)
print(f"écrit : {DEST} ({W}x{H}, {np.count_nonzero(a)} px d'ombre, "
      f"niveaux alpha {sorted(set(a.flat))})")
