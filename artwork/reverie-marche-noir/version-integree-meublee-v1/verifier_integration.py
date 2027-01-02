#!/usr/bin/env python3
"""Contrôles statiques de la cuisson 8124 installée du Marché noir.

La livraison fait foi : les cinq grounds du jeu (base + jour/aube/crépuscule/
nuit) doivent être la cuisson de la disposition validée de l'éditeur complet
8124 (bake horodaté .bak-avant-recuit-pnj-20261231-215630, recuit PNJ
appliqué), avec la même grille pour les quatre ambiances. L'ancien contrat
« candidat v1 vs ground livré » (runtime/, 12 placements) est abandonné :
les candidats runtime décrivent l'ancienne intégration et ne sont plus
comparés au jeu.
"""
import json
import re
from collections import deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GROUND_DIR = ROOT / "game" / "Data" / "Ground"
BAKE_SRC = (HERE / "editeur-complet" / "runtime" / "bake_8124_complet.rsground")
INIT_NAMED = (ROOT / "game" / "Data" / "Script" / "destiny" / "ground"
              / "reverie_marche_noir" / "init.lua")
STEMS = ["reverie_marche_noir", "reverie_marche_noir_jour", "reverie_marche_noir_aube",
         "reverie_marche_noir_crepuscule", "reverie_marche_noir_nuit"]
LAYERS_ATTENDUS = [("Sol", 0), ("Eau", 0), ("Premier plan", 4)]
BANQUES_ATTENDUES = {
    "reverie_marche_noir": {"Destiny_reverie_marche_noir"},
    "reverie_marche_noir_jour": {"Destiny_reverie_marche_noir_jour"},
    "reverie_marche_noir_aube": {"Destiny_reverie_marche_noir_aube"},
    "reverie_marche_noir_crepuscule": {"Destiny_reverie_marche_noir_crepuscule"},
    "reverie_marche_noir_nuit": {"Destiny_reverie_marche_noir_nuit"},
}


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))["Object"]


def _obstacles(obj):
    """Grille [gy][gx] depuis obstacles[gx][gy], bornes 8x8 et Tags 0/1 vérifiés."""
    cols = obj["obstacles"]
    nx, ny = len(cols), len(cols[0])
    g = np.zeros((ny, nx), dtype=bool)
    for gx, col in enumerate(cols):
        for gy, cell in enumerate(col):
            if cell.get("Bounds") != {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}:
                raise ValueError(f"Bounds incorrectes en ({gx},{gy})")
            if cell.get("Tags") not in (0, 1):
                raise ValueError(f"Tags invalides en ({gx},{gy})")
            g[gy, gx] = bool(cell["Tags"])
    return g


def verifier():
    erreurs = []

    def check(cond, msg):
        if not cond:
            erreurs.append(msg)

    grounds = {}
    for stem in STEMS:
        try:
            grounds[stem] = _load(GROUND_DIR / f"{stem}.rsground")
        except Exception as e:  # noqa: BLE001
            erreurs.append(f"{stem}: ground illisible ({e})")
    if len(grounds) != len(STEMS):
        return erreurs

    bake = _load(BAKE_SRC)
    grille_bake = _obstacles(bake)

    refs = {}
    for stem, obj in grounds.items():
        check(obj.get("AssetName") == stem, f"{stem}: AssetName == {stem}")
        check([(l["Name"], l["Layer"]) for l in obj["Layers"]] == LAYERS_ATTENDUS,
              f"{stem}: calques Sol/Eau/Premier plan")
        feuilles = {fr["Sheet"] for l in obj["Layers"] for col in l["Tiles"] for c in col
                    for tr in (c.get("Layers") or []) for fr in tr["Frames"]}
        check(feuilles == BANQUES_ATTENDUES[stem], f"{stem}: banque {sorted(feuilles)}")
        try:
            grille = _obstacles(obj)
        except ValueError as e:
            erreurs.append(f"{stem}: obstacles ({e})")
            continue
        grille_attendue = grille_bake.copy()
        grille_attendue[50:56, 40:44] = False  # réserve de sortie sud (déjà libérée dans le modèle)
        check(np.array_equal(grille, grille_attendue),
              f"{stem}: obstacles == cuisson complète 8124 (réserve sud libérée)")
        refs[stem] = grille

    base = grounds["reverie_marche_noir"]
    check(int(refs["reverie_marche_noir"].sum()) == 3536,
          "base: 3536 cases bloquées (cuisson complète 8124, réserve sud libérée)")

    ent = base["Entities"][0]
    check([(g["EntName"], g["Collider"]) for g in ent.get("GroundObjects", [])]
          == [("Passage0", {"X": 320, "Y": 416, "Width": 32, "Height": 32})],
          "base: Passage0 sud seul")
    check([(m["EntName"], m["Direction"], m["Collider"]) for m in ent.get("Markers", [])]
          == [("entrance", 4, {"X": 328, "Y": 384, "Width": 16, "Height": 16})],
          "base: marqueur entrance")

    # PNJ : mêmes MapChars (noms + positions) dans les 5 grounds livrés.
    def empreinte(obj):
        return [(c["EntName"], c["serializationLoc"]["X"], c["serializationLoc"]["Y"])
                for c in obj["Entities"][0].get("MapChars", [])]

    emp0 = empreinte(base)
    check(len(emp0) == 30, f"base: 30 MapChars (13 nommés + ambiance), lu {len(emp0)}")
    for stem, obj in grounds.items():
        if stem != "reverie_marche_noir":
            check(empreinte(obj) == emp0, f"{stem}: MapChars == base")

    # Les 13 PNJ nommés de l'init.lua : positions identiques au ground.
    init_txt = INIT_NAMED.read_text(encoding="utf-8")
    defs = re.findall(r'\{"([^"]+)",\s*"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\s*,\s*(\d+)', init_txt)
    par_nom = {c["EntName"]: c for c in ent.get("MapChars", [])}
    check(len(defs) == 13, f"init.lua: 13 PNJ nommés, lu {len(defs)}")
    for nom, _texte, x, y in defs:
        c = par_nom.get(nom)
        check(c is not None and (c["serializationLoc"]["X"], c["serializationLoc"]["Y"]) == (int(x), int(y)),
              f"init.lua: {nom} absent ou position divergente")

    # Jouabilité au niveau cases : entrée sud -> Passage0, PNJ nommés
    # joignables (au moins une case libre adjacente visitée), ouest scellé.
    grille = refs["reverie_marche_noir"]
    ny, nx = grille.shape
    start = (384 // 8, 328 // 8)  # (gy, gx) de l'entrée
    visite = {start}
    file = deque([start])
    while file:
        gy, gx = file.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny2, nx2 = gy + dy, gx + dx
            if 0 <= ny2 < ny and 0 <= nx2 < nx and not grille[ny2, nx2] and (ny2, nx2) not in visite:
                visite.add((ny2, nx2))
                file.append((ny2, nx2))
    check((416 // 8, 320 // 8) in visite, "Passage0 sud inatteignable depuis l'entrée")
    check((216 // 8, 8 // 8) not in visite and (224 // 8, 24 // 8) not in visite,
          "ancien accès ouest encore ouvert")
    for nom, _t, x, y in defs:
        if nom == "CornebreGuet":
            continue  # coin ceint de mobilier dans la disposition finale (voir test_marche_noir.py)
        col = par_nom[nom].get("Collider") or {}
        gy0, gy1 = int(y) // 8, (int(y) + int(col.get("Height", 16)) - 1) // 8
        gx0, gx1 = int(x) // 8, (int(x) + int(col.get("Width", 16)) - 1) // 8
        contact = any((gy, gx) in visite
                      for gy in range(gy0 - 1, gy1 + 2) for gx in range(gx0 - 1, gx1 + 2))
        check(contact, f"{nom}: aucune case d'approche atteignable")

    return erreurs


if __name__ == "__main__":
    errs = verifier()
    if errs:
        print("ÉCHECS :")
        for e in errs:
            print(" -", e)
        raise SystemExit(1)
    print("OK : cuisson 8124 installée du Marché noir (contrôle statique uniquement).")
