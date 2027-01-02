#!/usr/bin/env python3
"""Builder du Marché noir — reconstruction de la map en calques séparés,
comme le builder du couloir (construire_couloir.py).

Chaque ambiance est reconstruite depuis la disposition éditeur 8124 en
calques moteur distincts, dans l'ordre de l'éditeur :
  Sol (fond sans-eau + items sol [+ vitres la nuit, sous les items])
  -> Eau (GIF natif 5 poses, 150 ms ; la nuit : au-dessus des objets,
     comme le z-index de l'éditeur)
  -> Objets (poses natives des meubles animés)
  -> Premier plan (Top : items premier_plan + halos lumiere_* compensés
     en fondu écran — le moteur ne connaît que le fondu normal).

La nuit applique le filtre NUIT + la teinte #182242 par calque (le
multiplie commute avec la composition) et la restauration jour près des
flammes par calque ; la frame 0 du Premier plan est ensuite ajustée au
pixel près sur la pile live de référence (même solveur que le cuiseur).

Sorties : runtime/ (banques .tile + grounds), puis --install copie dans
game/, lance le recuit PNJ (directions éditeur) et régénère
game/Content/Tile/index.idx (indispensable : le moteur cherche chaque
tuile à l'offset de l'index).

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
AMBIANCES = cz.AMBIANCES


# ------------------------------------------------------------------ calques
def _empile(build: dict, items: list, k: int) -> np.ndarray:
    """Items empilés (pose k) sur transparent, flottant prémultiplié."""
    c = np.zeros((H, W, 4))
    for it in items:
        cz._tamponner(c, cz.frame_k(build["cache"][id(it)], k, it),
                      it["x"], it["y"])
    return c


def _transforme(pm: np.ndarray, amb: str, w, pm_jour: np.ndarray) -> np.ndarray:
    """Filtre+teinte nuit (par calque) puis restauration jour (miroir)."""
    if amb == "nuit":
        pm = cz._teinte_nuit_pm(cz._filtre_nuit_pm(pm))
    if w is not None:
        pm = pm * (1.0 - w) + pm_jour * w
    return pm


def _calques(amb: str, build: dict, jour_build: dict, dispo: dict,
             builds: dict):
    """Retourne (noms_et_types, canvases bas par calque, pp_frames PIL, ref).

    Calques bas dans l'ordre moteur : Sol, [Eau|Objets selon ambiance],
    puis Premier plan (Top) compensé.
    """
    nuit = amb == "nuit"
    w = (cz._poids_restauration(dispo, amb, jour_build)[:, :, None]
         if amb != "jour" else None)
    grp_sol_jour = cz._grp_sol_pm(jour_build)

    # --- Sol : fond (+ vitres la nuit) + items sol.
    if nuit:
        sol_pm = cz._vitres_pm(cz._filtre_nuit_pm(cz._pm(jour_build["bg"])))
        sol_pm = cz._sur_plein(sol_pm, cz._filtre_nuit_pm(grp_sol_jour))
        sol_pm = cz._teinte_nuit_pm(sol_pm)
        sol_jour_pm = cz._pm(jour_build["sol_base"])
    else:
        sol_pm = cz._pm(build["sol_base"])
        sol_jour_pm = cz._pm(jour_build["sol_base"])
    if w is not None:
        sol_pm = sol_pm * (1.0 - w) + sol_jour_pm * w
    sol_img = cz._straight_u8(sol_pm)

    # --- Eau : 5 poses natives (filtrées la nuit).
    eau_imgs = []
    for j in range(5):
        pm = cz._pm((jour_build if nuit else build)["eau_frames"][j])
        pm = _transforme(pm, amb, w, cz._pm(jour_build["eau_frames"][j]))
        eau_imgs.append(cz._straight_u8(pm))

    # --- Objets : poses natives (flammes comprises).
    n_pp = len(build["pp_frames"])
    objets_imgs = []
    for k in range(n_pp):
        pm = _empile(build, build["objets_items"], k)
        pm_j = _empile(jour_build, jour_build["objets_items"], k)
        objets_imgs.append(cz._straight_u8(_transforme(pm, amb, w, pm_j)))

    # --- Premier plan : prémix (premier plan + halos) compensé pour que
    # la composition moteur retombe sur la pile live complète.
    ordre_nuit = nuit  # la nuit, l'eau passe au-dessus des objets (z éditeur)
    def sous_baked_pm(k_eau: int, k_obj: int) -> np.ndarray:
        bas = [cz._pm(sol_img)]
        eau_pm = cz._pm(eau_imgs[k_eau])
        obj_pm = cz._pm(objets_imgs[k_obj])
        if ordre_nuit:
            bas.append(obj_pm)
            bas.append(eau_pm)
        else:
            bas.append(eau_pm)
            bas.append(obj_pm)
        u = bas[0]
        for b in bas[1:]:
            u = cz._sur_plein(u, b)
        return u

    merged0 = cz._merged_raw(build, 0)
    merged_jour0 = cz._merged_raw(jour_build, 0)
    pp_imgs = []
    for k in range(n_pp):
        premix = _empile(build, build["premier_items"], k)
        if nuit:
            for lum in build["lumiere_items"]:
                cz._tamponner(premix,
                              cz.frame_k(build["cache"][id(lum)], k, lum),
                              lum["x"], lum["y"])
            cible = cz._cible_nuit_pm(jour_build, k, grp_sol_jour)
        else:
            cible = cz._sur_plein(merged0.copy(), premix.copy())
            # Halos en fondu écran sur la pile brute (pose k synchronisée).
            u = cible
            for lum in build["lumiere_items"]:
                halo = cz.frame_k(build["cache"][id(lum)], k, lum)
                scr, ha = cz._ecran_sur(u, halo, lum["x"], lum["y"])
                cz._halo_dans_premix(premix, scr, ha, lum["x"], lum["y"])
            cible = cz._sur_plein(merged0.copy(), premix.copy())
        if w is not None:
            kj = min(k, len(jour_build["pp_frames"]) - 1)
            premix_j = cz._pp_avec_halos(jour_build, kj, merged_jour0)
            cible_j = cz._sur_plein(merged_jour0.copy(), premix_j)
            cible = cible * (1.0 - w) + cible_j * w
        pa = premix[:, :, 3:4]
        comp = premix.copy()
        comp[:, :, :3] = np.clip(
            cible[:, :, :3] - sous_baked_pm(0, 0)[:, :, :3] * (1.0 - pa),
            0.0, pa)
        pp_imgs.append(cz._straight_u8(comp))

    ref = cz._reference_live(amb, dispo, builds)

    # Ajustement exact frame 0 : le solveur du cuiseur travaille sur le
    # composite des calques bas ; ses pixels « via sol » sont reportés
    # dans le canevas Objets frame 0 (pose 0 uniquement).
    def _rt(img):
        return Image.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, 0)), img)

    bas0 = [sol_img, eau_imgs[0], objets_imgs[0]] if not ordre_nuit \
        else [sol_img, objets_imgs[0], eau_imgs[0]]
    composite = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for b in bas0:
        composite = Image.alpha_composite(composite, _rt(b))
    comp_adj, pp_imgs = cz._ajuster_frame0(
        composite, [Image.new("RGBA", (W, H), (0, 0, 0, 0))], pp_imgs, ref, amb)
    delta = np.asarray(comp_adj) != np.asarray(composite)
    if delta.any():
        # Le composite du solveur vaut la cible sur ces pixels : pour la
        # reproduire en calques, la cible va dans Objets (frame 0) et les
        # calques du dessous sont vidés au même pixel (sinon leurs alphas
        # se composent par-dessus).
        ref_arr = np.asarray(ref)
        m = delta.any(axis=2)
        arr_o = np.array(objets_imgs[0])
        arr_o[m] = ref_arr[m]
        objets_imgs[0] = Image.fromarray(arr_o)
        arr_s = np.array(sol_img)
        arr_s[m] = (0, 0, 0, 0)
        sol_img = Image.fromarray(arr_s)
        arr_e = np.array(eau_imgs[0])
        arr_e[m] = (0, 0, 0, 0)
        eau_imgs[0] = Image.fromarray(arr_e)
        print(f"  [{amb}] frame 0 : {int(m.sum())} px reportés au calque Objets")

    layers = [("Sol", 0, [sol_img], 1)]
    if ordre_nuit:
        layers.append(("Objets", 0, objets_imgs, 9))
        layers.append(("Eau", 0, eau_imgs, 9))
    else:
        layers.append(("Eau", 0, eau_imgs, 9))
        layers.append(("Objets", 0, objets_imgs, 9))
    layers.append(("Premier plan", 4, pp_imgs, 9))
    return layers


# ------------------------------------------------------------------ assemblage
def construire(install: bool) -> None:
    dispo = json.loads(DISPO.read_text(encoding="utf-8-sig"))
    template = json.loads(cz.TEMPLATE.read_text(encoding="utf-8-sig"))["Object"]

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
        amb_eff = "jour" if amb == "nuit" else amb
        layers = _calques(amb, builds[amb_eff], builds["jour"], dispo, builds)
        bank = cz.Banque(sheet)
        layers_tiles = [bank.calque_tiles(imgs, fl) for _n, _t, imgs, fl in layers]
        counts = [sum(1 for col in t for c in col if c.get("Layers"))
                  for t in layers_tiles]
        write_tilesheet(OUT_RT / f"{sheet}.tile", bank.cells)
        obj = copy.deepcopy(template)
        obj["AssetName"] = stem
        obj["Layers"] = [
            {"Name": nom, "Layer": typ, "Visible": True, "Tiles": tiles}
            for (nom, typ, _i, _f), tiles in zip(layers, layers_tiles)
        ]
        obj["obstacles"] = cz.obstacles_cells(grille)
        obj["Entities"] = copy.deepcopy(ent)
        obj["Comment"] = (
            "Rêverie · souterrains — Marché noir reconstruit par calques "
            f"(builder marche-integre, ambiance {amb}) : Sol/Eau/Objets/"
            "Premier plan séparés, halos compensés, filtre nuit éditeur cuit")
        doc = {"Version": "0.8.12.0", "Object": obj}
        (OUT_RT / f"{stem}.rsground").write_text(
            json.dumps(doc, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8")
        print(f"{stem}: banque {sheet}.tile ({len(bank.cells)} tuiles, "
              f"cellules par calque = {counts})")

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
