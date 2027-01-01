#!/usr/bin/env python3
"""Correction du tapis central ancien (defaut (39)) — bande blanche.

Point de depart : l'asset brut d'origine
``assets/mobilier/ancien/ancien_tapis_central.png.avant-retouche-39.bak``
(l'asset courant lui est identique a l'octet pres au 2026-12-31).

Correction (ajout uniquement, aucun pixel retire) :
en haut et en bas, la bordure blanche brodee devenait une ligne plate
horizontale (y=0-1 / y=124-125) puis s'arretait en cassure (y=2 / y=123),
au lieu de se prolonger en courbe le long de l'ovale comme sur les cotes.
On prolonge donc la bande blanche existante par un arc d'ellipse lisse
(centre (128, 62.5), a=118, b=57.5, trait de 2 px), symetrique haut/bas,
de x=52 a x=204, raccorde aux broderies existantes sur les epaules.
Silhouette, alpha et motif central sont inchanges.

Les 4 variantes d'ambiance ``assets/amb/{jour,aube,crepuscule,nuit}/...``
sont ensuite redu_packs depuis l'asset corrige avec les gains canoniques
(arrondi au plus proche, clip 0-255, pixels alpha>0 uniquement) :
jour (1.05, 1.02, 0.98), aube (1.07, 0.89, 0.96),
crepuscule (1.10, 0.85, 0.69), nuit (0.52, 0.62, 0.94).
(Gains verifies au pixel pres sur les variantes anterieures : a un
reste pres lie a 162 px d'anciennes tentatives, absents du .bak.)

Sauvegardes avant ecrasement (creees une seule fois) :
``*.avant-courbe-2026-12-31.bak`` a cote de chaque fichier touche.
Aucune publication, aucun commit : travail editeur uniquement.
"""
import math
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ANCIEN = HERE / "assets" / "mobilier" / "ancien"
BAK_BRUT = ANCIEN / "ancien_tapis_central.png.avant-retouche-39.bak"
BASE = ANCIEN / "ancien_tapis_central.png"
SUFFIX_BAK = ".avant-courbe-2026-12-31.bak"
BLANC = (250, 250, 250, 255)
AMBIANCE_GAINS = {
    "jour": (1.05, 1.02, 0.98),
    "aube": (1.07, 0.89, 0.96),
    "crepuscule": (1.10, 0.85, 0.69),
    "nuit": (0.52, 0.62, 0.94),
}
# Arc de prolongement de la bande (ellipse inscrite dans l'ovale du tapis).
CX, CY, A, B = 128.0, 62.5, 118.0, 57.5
X_MIN, X_MAX = 52, 204


def sauvegarder(path: Path) -> None:
    bak = path.with_name(path.name + SUFFIX_BAK)
    if path.exists() and not bak.exists():
        shutil.copy2(path, bak)
        print(f"sauvegarde : {bak.name}")


def corriger(arr: np.ndarray) -> tuple[np.ndarray, int]:
    out = arr.copy()
    opaque = out[:, :, 3] > 10
    deja_blanc = opaque & (out[:, :, 0] > 180) & (out[:, :, 1] > 180) & (out[:, :, 2] > 180)
    ajoutes = 0
    for x in range(X_MIN, X_MAX + 1):
        dx = x - CX
        if abs(dx) >= A:
            continue
        y_haut = CY - B * math.sqrt(1 - (dx / A) ** 2)
        for yy in {int(round(y_haut)), int(round(y_haut)) + 1}:
            for y in (yy, 125 - yy):  # symetrique haut / bas
                if 0 <= y < out.shape[0] and opaque[y, x] and not deja_blanc[y, x]:
                    out[y, x] = BLANC
                    ajoutes += 1
    return out, ajoutes


def teinter(arr: np.ndarray, gains: tuple[float, float, float]) -> np.ndarray:
    out = arr.copy()
    opaque = arr[:, :, 3] > 0
    for c in range(3):
        out[:, :, c] = np.where(
            opaque,
            np.clip(np.rint(arr[:, :, c].astype(float) * gains[c]), 0, 255),
            arr[:, :, c],
        )
    return out


def main() -> None:
    brut = np.array(Image.open(BAK_BRUT).convert("RGBA"))
    assert brut.shape == (126, 257, 4), brut.shape
    corrige, ajoutes = corriger(brut)
    assert np.array_equal(brut[:, :, 3], corrige[:, :, 3]), "alpha modifie !"
    print(f"pixels blancs ajoutes (haut+bas) : {ajoutes}")

    sauvegarder(BASE)
    Image.fromarray(corrige).save(BASE)
    print(f"ecrit : {BASE}")

    for amb, gains in AMBIANCE_GAINS.items():
        dest = HERE / "assets" / "amb" / amb / "mobilier" / "ancien" / "ancien_tapis_central.png"
        sauvegarder(dest)
        Image.fromarray(teinter(corrige, gains)).save(dest)
        print(f"ecrit : amb/{amb}/.../ancien_tapis_central.png")


if __name__ == "__main__":
    main()
