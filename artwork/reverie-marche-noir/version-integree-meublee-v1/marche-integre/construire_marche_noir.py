#!/usr/bin/env python3
"""Builder du Marché noir — RECONSTRUCTION DE ZÉRO, modèle couloir.

L'ancienne approche (calques séparés Sol/Eau/Objets/Premier plan avec
halos « compensés » dans le Premier plan) s'avérait incompatible avec le
moteur / PMDO dev : en jeu, les halos sortaient en disques jaunes pleins
et le sol disparaissait. On repart donc sur le schéma PROUVÉ du couloir
(construire_couloir.py) :

- UN SEUL calque moteur « Sol » (Layer 0) ;
- la pile éditeur COMPLÈTE est cuite dans le canevas pour chaque pose
  (6 poses synchronisées eau/flammes/halos, 150 ms) : fond -> items sol
  -> eau -> objets -> premier plan -> (nuit : filtre + vitres + teinte)
  -> restauration jour près des flammes -> halos en fondu écran. Tout
  est résolu dans l'image : le moteur ne fait que dessiner la tuile de
  la pose courante, rien à compenser, aucun calque à composer ;
- cellules identiques sur toutes les poses -> 1 pose ; FrameLength 9
  uniforme (comme le couloir) ;
- une banque .tile par ambiance (noms historiques conservés) ;
- PNJ : entités du template + recuit sur la disposition (directions
  éditeur, carrés/colliders 16x16 visibles et déplaçables dans le mod dev).

Sorties : runtime/ (banques .tile + grounds), puis --install copie dans
game/, lance le recuit PNJ et régénère game/Content/Tile/index.idx
(indispensable : le moteur cherche chaque tuile à l'offset de l'index ;
un index périmé = tuiles fausses en jeu).

Usage : python3 construire_marche_noir.py [--install]
"""
import copy
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ART = ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1"
ED = ART / "editeur-complet"
OUT_RT = HERE / "runtime"
DISPO = ED / "disposition_validee_8124.json"
TILE_DIR = ROOT / "game" / "Content" / "Tile"
GROUND_DIR = ROOT / "game" / "Data" / "Ground"
MODEL_OUT = ED / "runtime/bake_8124_complet.rsground"

sys.path.insert(0, str(ROOT / "tools"))
from lib_tiles import write_tilesheet  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "cuiseur_marche_noir", ROOT / "tools" / "cuire_marche_noir_8124.py")
cz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cz)

W, H = cz.W, cz.H
NX, NY = cz.NX, cz.NY
AMBIANCES = cz.AMBIANCES


# ------------------------------------------------------------------ pile cuite
def _pile_pose(build: dict, k: int) -> np.ndarray:
    """Pile complète (prémultipliée) de la pose k, ordre éditeur :
    fond -> items sol -> eau -> objets -> premier plan."""
    c = cz._pm(build["bg"])
    for it in build["sol_items"]:
        cz._tamponner(c, cz.frame_k(build["cache"][id(it)], k, it),
                      it["x"], it["y"])
    eau = build["eau_frames"]
    cz._sur_plein(c, cz._pm(eau[k % len(eau)]))
    for it in build["objets_items"] + build["premier_items"]:
        cz._tamponner(c, cz.frame_k(build["cache"][id(it)], k, it),
                      it["x"], it["y"])
    return c


def _avec_halos(u: np.ndarray, build: dict, k: int) -> np.ndarray:
    """Halos lumiere_* en fondu écran sur la pile, pose k synchronisée."""
    for lum in build["lumiere_items"]:
        cz._ecran_sur(u, cz.frame_k(build["cache"][id(lum)], k, lum),
                      lum["x"], lum["y"])
    return u


def _grp_sol_pose(build: dict, k: int) -> np.ndarray:
    """Items du calque sol seuls (pose k), sur transparent."""
    c = np.zeros((H, W, 4))
    for it in build["sol_items"]:
        cz._tamponner(c, cz.frame_k(build["cache"][id(it)], k, it),
                      it["x"], it["y"])
    return c


def _poses_ambiance(amb: str, build: dict, jour_build: dict,
                    dispo: dict) -> list[Image.Image]:
    """Les n poses PIL de l'ambiance : pile complète cuite par pose."""
    n = len(jour_build["pp_frames"])
    jour_u = [_avec_halos(_pile_pose(jour_build, k), jour_build, k)
              for k in range(n)]
    w = None
    if amb != "jour":
        w = cz._poids_restauration(dispo, amb, jour_build)[:, :, None]
    poses = []
    for k in range(n):
        if amb == "nuit":
            # Pile de nuit (cf. cuiseur._cible_nuit_pm, eau à la pose k) :
            # fond filtré -> vitres -> sol filtré -> groupe items filtré
            # (objets + premier plan + halos en fondu normal) -> eau
            # filtrée (z éditeur) -> teinte.
            u = cz._vitres_pm(cz._filtre_nuit_pm(cz._pm(jour_build["bg"])))
            u = cz._sur_plein(u, cz._filtre_nuit_pm(
                _grp_sol_pose(jour_build, k)))
            u = cz._sur_plein(u, cz._filtre_nuit_pm(
                cz._premix_nuit(jour_build, k)))
            eau = jour_build["eau_frames"]
            u = cz._sur_plein(u, cz._filtre_nuit_pm(cz._pm(eau[k % len(eau)])))
            u = cz._teinte_nuit_pm(u)
        else:
            u = _pile_pose(build, k)
        if w is not None:
            u = u * (1.0 - w) + jour_u[k] * w
            if amb != "nuit":
                u = _avec_halos(u, build, k)
        elif amb == "jour":
            u = _avec_halos(u, build, k)
        poses.append(cz._straight_u8(u))
    return poses


# ------------------------------------------------------------------ tuiles
def _calque_mono(bank: "cz.Banque", images: list[Image.Image],
                 frame_length: int) -> list:
    """Découpage 8x8 d'UN calque (modèle couloir) : cellule vide si
    transparente sur toutes les poses ; 1 pose si les crops sont
    identiques partout ; sinon les n poses, FrameLength uniforme."""
    cols = []
    for gx in range(NX):
        col = []
        for gy in range(NY):
            crops = [im.crop((gx * 8, gy * 8, gx * 8 + 8, gy * 8 + 8))
                     for im in images]
            if all(np.asarray(c)[:, :, 3].max() == 0 for c in crops):
                col.append(cz.cellule_vide())
                continue
            if len(crops) > 1 and all(
                    np.array_equal(np.asarray(crops[0]), np.asarray(c))
                    for c in crops[1:]):
                crops = crops[:1]
            frames = [{"Sheet": bank.sheet, "TexLoc": {"X": x, "Y": y}}
                      for x, y in (bank.texloc(c) for c in crops)]
            col.append({"AutoTileset": "", "Associates": [], "NeighborCode": -1,
                        "Layers": [{"Frames": frames,
                                    "FrameLength": frame_length}]})
        cols.append(col)
    return cols


# ------------------------------------------------------------------ assemblage
def construire(install: bool) -> None:
    dispo = json.loads(DISPO.read_text(encoding="utf-8-sig"))
    template_doc = json.loads(cz.TEMPLATE.read_text(encoding="utf-8-sig"))
    template = template_doc["Object"]

    builds: dict[str, dict] = {}
    for amb in ("jour", "aube", "crepuscule"):
        builds[amb] = cz.build_layers(dispo, amb, amb)
    grille, ajoutes, refuses = cz.compute_obstacles(
        template, dispo, builds["jour"]["cache"])
    print(f"obstacles: {int(grille.sum())} bloquées ; empreintes: {ajoutes}")
    print(f"empreintes refusées (jouabilité): {refuses}")
    ent, moves = cz.repositionner_ambiance(template, dispo, grille)
    for mv in moves:
        print("  PNJ:", mv)

    OUT_RT.mkdir(parents=True, exist_ok=True)
    for stem, amb, sheet in AMBIANCES:
        build = builds["jour"] if amb == "nuit" else builds[amb]
        poses = _poses_ambiance(amb, build, builds["jour"], dispo)
        bank = cz.Banque(sheet)
        tiles = _calque_mono(bank, poses, 9)
        n_anim = sum(1 for col in tiles for c in col if c.get("Layers")
                     and len(c["Layers"][0]["Frames"]) > 1)
        n_stat = sum(1 for col in tiles for c in col if c.get("Layers")
                     and len(c["Layers"][0]["Frames"]) == 1)
        write_tilesheet(OUT_RT / f"{sheet}.tile", bank.cells)
        obj = copy.deepcopy(template)
        obj["AssetName"] = stem
        obj["Layers"] = [
            {"Name": "Sol", "Layer": 0, "Visible": True, "Tiles": tiles},
        ]
        obj["obstacles"] = cz.obstacles_cells(grille)
        obj["Entities"] = copy.deepcopy(ent)
        obj["Comment"] = (
            "Rêverie · souterrains — Marché noir reconstruit de zéro "
            f"(builder marche-integre monocouche, ambiance {amb}) : pile "
            "éditeur complète cuite en tuiles, modèle couloir, "
            "compatible PMDO dev")
        doc = {"Version": template_doc.get("Version", "0.8.12.0"),
               "Object": obj}
        (OUT_RT / f"{stem}.rsground").write_text(
            json.dumps(doc, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8")
        print(f"{stem}: banque {sheet}.tile ({len(bank.cells)} tuiles, "
              f"{len(poses)} poses, cellules statiques={n_stat} "
              f"animées={n_anim})")

    if not install:
        print(f"runtime -> {OUT_RT} (relancer avec --install pour game/)")
        return

    for stem, _amb, sheet in AMBIANCES:
        shutil.copy2(OUT_RT / f"{sheet}.tile", TILE_DIR / f"{sheet}.tile")
        shutil.copy2(OUT_RT / f"{stem}.rsground", GROUND_DIR / f"{stem}.rsground")
    print("installé dans game/")

    sys.path.insert(0, str(ED))
    import appliquer_pnj_marche as pnj_recuit  # noqa: E402
    res = pnj_recuit.recuire(dispo)
    print(f"recuit PNJ: associes={len(res.get('associes') or [])} "
          f"crees={res.get('crees')}")
    ground_base = GROUND_DIR / f"{AMBIANCES[0][0]}.rsground"
    base_doc = json.loads(ground_base.read_text(encoding="utf-8-sig"))
    ent_final = base_doc["Object"]["Entities"]
    for stem, _amb, _sheet in AMBIANCES[1:]:
        p = GROUND_DIR / f"{stem}.rsground"
        doc = json.loads(p.read_text(encoding="utf-8-sig"))
        doc["Object"]["Entities"] = copy.deepcopy(ent_final)
        p.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")),
                     encoding="utf-8")
    ground_base.write_text(
        json.dumps(base_doc, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8")
    MODEL_OUT.write_text(ground_base.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"MapChars finaux: {len(ent_final[0]['MapChars'])}")

    subprocess.run([sys.executable, str(ROOT / "tools" / "build_tile_index.py")],
                   check=True)
    print("index régénéré")


if __name__ == "__main__":
    construire("--install" in sys.argv)
