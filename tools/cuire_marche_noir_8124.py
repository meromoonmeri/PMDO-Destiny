#!/usr/bin/env python3
"""Cuiseur du Marché noir 8124 — disposition éditeur -> tuiles PMDO réelles.

Lit editeur-complet/disposition_validee_8124.json (108 items) et compose,
pour CHAQUE ambiance (banque et feuilles propres par ambiance, comme les
autres maps à variantes), dans la grille 84x56 de 8 px :
- Sol        : fond `reverie_marche_noir_<amb>_sans-eau.png` + meubles des
               calques éditeur `sol` puis `objets` (ordre éditeur :
               calque, bas d'objet, z), frame 0 pour les GIF animés ;
- Eau        : `calque_eau_<amb>.gif` (5 frames natives, FrameLength 9
               = 150 ms comme le GIF éditeur) ;
- Premier plan : meubles du calque `premier_plan` + flammes animées des
               braseros `objets` (poses natives des GIF, déphasées par
               brasero comme l'éditeur, FrameLength 9) ; les pixels du
               calque `objets` situés sur l'eau (objets au-dessus de
               l'eau dans l'éditeur) sont retirés du Sol et cuits ici.

Modèle de l'aperçu LIVE de l'éditeur (pas l'export PNG plat) :
halos `lumiere_*` en fondu écran sur la pile complète, nuit = pile jour
+ NUIT_FILTER + teinte #182242 + vitres, aube/crépuscule/nuit =
restauration des couleurs du jour près des flammes (miroir jour).

Sprites utilisés : les variantes pré-teintées `assets/amb/<amb>/` de
l'éditeur (srcAmb ; la nuit réutilise la pile jour filtrée, comme
l'aperçu live). Le ground de base `reverie_marche_noir` cuit l'ambiance jour
sur la feuille Destiny_reverie_marche_noir ; `_jour`, `_aube`,
`_crepuscule`, `_nuit` ont leurs feuilles/banques homonymes.

Les items `pokemon` ne sont PAS cuits en tuiles : ce sont les MapChars
(recuit PNJ de l'éditeur, appliqué après écriture des grounds).

Obstacles : grille du modèle 215630 (réserve sud libérée) + empreintes
« bande basse » (16 px, alpha) des meubles `objets` solides, ajoutées
une par une seulement si la jouabilité reste prouvée (BFS
entrée->Passage0, ouest scellé, contacts PNJ nommés, spawn du guide
et segments de cinématique libres). Les boîtes des PNJ nommés hors
marchands sont ensuite re-libérées.

PNJ d'ambiance (MapChars slug) : repositionnés au centre de leur item
éditeur `pokemon` seulement s'ils en sont très éloignés (>40 px : les
deux gastly/spiritomb hors placement du bake d'origine) ; les autres
gardent leur position du modèle, déjà proche de l'éditeur. Les 13 PNJ
nommés gardent leurs positions du contrat runtime (doc_c / init.lua).

Écrit : les 5 banques .tile, les 5 grounds du jeu (même grille et mêmes
Entities par ambiance), une copie modèle du bake dans
editeur-complet/runtime/bake_8124_complet.rsground, puis lance le recuit
PNJ officiel (appliquer_pnj_marche.recuire) et resynchronise les Entities
des 4 ambiances. Aperçu de rendu (base jour) dans /tmp/cuiseur_rendu.png.
Preuve moteur comparative : tools/preuve_moteur_marche_noir.py.
"""
from __future__ import annotations

import copy
import io
import json
import re
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1"
ED = ART / "editeur-complet"
DISPO = ED / "disposition_validee_8124.json"
MAPS = ED / "assets/maps"
TEMPLATE = (ED / "runtime"
            / "reverie_marche_noir.rsground.bak-avant-recuit-pnj-20261231-215630")
TILE_DIR = ROOT / "game/Content/Tile"
GROUND_DIR = ROOT / "game/Data/Ground"
MODEL_OUT = ED / "runtime/bake_8124_complet.rsground"
SCENE = ROOT / "game/Data/Script/destiny/souterrain_scene.lua"
# (stem du ground, ambiance finale, feuille). La nuit se construit sur la
# pile jour finalisée (filtre + teinte + restauration, modèle live).
AMBIANCES = [
    ("reverie_marche_noir", "jour", "Destiny_reverie_marche_noir"),
    ("reverie_marche_noir_jour", "jour", "Destiny_reverie_marche_noir_jour"),
    ("reverie_marche_noir_aube", "aube", "Destiny_reverie_marche_noir_aube"),
    ("reverie_marche_noir_crepuscule", "crepuscule",
     "Destiny_reverie_marche_noir_crepuscule"),
    ("reverie_marche_noir_nuit", "nuit", "Destiny_reverie_marche_noir_nuit"),
]
LAYERS_IDX = {"sol": 0, "objets": 1, "premier_plan": 2}
NX, NY = 84, 56
W, H = NX * 8, NY * 8

sys.path.insert(0, str(ROOT / "tools"))
from lib_tiles import write_tilesheet  # noqa: E402


# ------------------------------------------------------------------ images
def load_frames(path: Path) -> list[Image.Image]:
    im = Image.open(path)
    frames = []
    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i)
        frames.append(im.convert("RGBA").copy())
    return frames


def amb_sprite_path(item: dict, amb_sprites: str) -> Path:
    rel = item["fichier_complet"]
    assert rel.startswith("assets/")
    return ED / "assets/amb" / amb_sprites / rel[len("assets/"):]


def sprite_frames(item: dict, amb_sprites: str) -> list[Image.Image]:
    frames = load_frames(amb_sprite_path(item, amb_sprites))
    if item.get("retourne"):
        frames = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in frames]
    return frames


def draw_key(item: dict):
    return (LAYERS_IDX[item["layer"]], item["y"] + item["hauteur"], item["z"])


def resample4(frames: list[Image.Image], animated: bool) -> list[Image.Image]:
    """4 poses pour le Premier plan (contrat de l'ancien bake : 4x3)."""
    if not animated or len(frames) == 1:
        return [frames[0]] * 4
    idx = [round(i * (len(frames) - 1) / 3) for i in range(4)]
    return [frames[i] for i in idx]


def build_layers(dispo: dict, amb: str, amb_sprites: str):
    """Images d'une ambiance d'assets : sol, eau (5 frames natives),
    premier plan SANS halos (pixels objets sur eau + animés natifs),
    halos séparés. La finalisation par ambiance (filtre/teinte nuit,
    restauration jour près des flammes, halos en fondu écran, ajustement
    exact frame 0) est appliquée ensuite par _finaliser_ambiance, pour
    reproduire l'aperçu LIVE de l'éditeur (le modèle de l'export PNG plat
    ne suffit pas : halos écran, miroir jour restauré, filtre nuit)."""
    bg = Image.open(MAPS / f"reverie_marche_noir_{amb}_sans-eau.png").convert("RGBA")
    assert bg.size == (W, H), bg.size
    meubles = [i for i in dispo["items"] if i["type"] == "meuble"]
    cache = {id(i): sprite_frames(i, amb_sprites) for i in meubles}

    # Eau : GIF natif du calque Eau (5 frames) — masque d'union pour les
    # pixels d'objets situés sur l'eau.
    eau_frames = load_frames(MAPS / f"calque_eau_{amb}.gif")
    assert len(eau_frames) == 5, len(eau_frames)
    assert all(f.size == (W, H) for f in eau_frames)
    water_union = np.zeros((H, W), bool)
    for f in eau_frames:
        water_union |= np.asarray(f)[:, :, 3] > 0

    # Sol de base : fond sans-eau + calque sol uniquement.
    sol_items = sorted((i for i in meubles if i["layer"] == "sol"), key=draw_key)
    objets_items = sorted((i for i in meubles if i["layer"] == "objets"), key=draw_key)
    sol_base = bg.copy()
    for it in sol_items:
        sol_base.alpha_composite(cache[id(it)][0], (it["x"], it["y"]))

    # Calque objets (frame 0 des animés) sur transparent.
    objets_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for it in objets_items:
        objets_img.alpha_composite(cache[id(it)][0], (it["x"], it["y"]))

    # Fidélité éditeur : les objets passent AU-DESSUS de l'eau. Le moteur
    # dessine Sol -> Eau -> Premier plan : les pixels d'objets situés sur
    # l'eau sont donc retirés du Sol et ré-injectés, masqués, en tête du
    # Premier plan (sous flammes et bandeaux).
    masque_eau = (np.asarray(objets_img)[:, :, 3] > 0) & water_union
    sol = sol_base.copy()
    sol.alpha_composite(objets_img, (0, 0))
    img_sur_eau = None
    if masque_eau.any():
        arr = np.array(sol)
        arr[masque_eau] = np.array(sol_base)[masque_eau]
        sol = Image.fromarray(arr)
        oa = np.array(objets_img)
        oa[~masque_eau] = 0
        img_sur_eau = Image.fromarray(oa)
        print(f"  [{amb}] pixels objets sur eau -> Premier plan : "
              f"{int(masque_eau.sum())}")

    def is_lumiere(i):
        return i["id"].startswith("lumiere_")

    # Premier plan animé : braseros objets (flammes natives, déphasées par
    # brasero comme dans l'éditeur) + calque premier_plan hors halos.
    # Les halos lumiere_* sont appliqués en fondu écran par la finalisation.
    anim_objets = sorted((i for i in meubles if i["layer"] == "objets"
                          and len(cache[id(i)]) > 1), key=draw_key)
    premier_items = sorted((i for i in meubles if i["layer"] == "premier_plan"
                            and not is_lumiere(i)), key=draw_key)
    lumiere_items = sorted((i for i in meubles if i["layer"] == "premier_plan"
                            and is_lumiere(i)), key=draw_key)
    poses = anim_objets + [i for i in premier_items if len(cache[id(i)]) > 1]
    n_pp = max([len(cache[id(i)]) for i in poses], default=1)
    pp_frames = []
    for k in range(n_pp):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if img_sur_eau is not None:
            im.alpha_composite(img_sur_eau, (0, 0))
        for it in anim_objets:
            im.alpha_composite(frame_k(cache[id(it)], k, it), (it["x"], it["y"]))
        for it in premier_items:
            im.alpha_composite(frame_k(cache[id(it)], k, it), (it["x"], it["y"]))
        pp_frames.append(im)

    return {"bg": bg, "sol": sol, "sol_base": sol_base, "objets_img": objets_img,
            "eau_frames": eau_frames, "pp_frames": pp_frames,
            "cache": cache, "sol_items": sol_items, "objets_items": objets_items,
            "premier_items": premier_items, "lumiere_items": lumiere_items,
            "amb": amb}


# Déphasage (en poses de 150 ms) de chaque brasero skytemple animé — même
# table que l'éditeur (BRASERO_SKY_OFFSETS).
# NB : aucun déphasage appliqué à la pose k (l'éditeur démarre toutes les
# flammes GIF en frame 0 ; les offsets skytemple ne concernent que la
# pulsation des halos en aperçu, pas la pose des flammes).
SKY_OFFSETS = {}


def frame_k(frames: list[Image.Image], k: int, item: dict) -> Image.Image:
    """Pose k d'un sprite animé (boucle native, déphasage brasero éditeur)."""
    if len(frames) == 1:
        return frames[0]
    return frames[(k + SKY_OFFSETS.get(item.get("id", ""), 0)) % len(frames)]


# ------------------------------------------------------------------ modèle live
# Reproduction de l'aperçu LIVE de l'éditeur (index.html) :
# - base = pile de l'ambiance (assets pré-teintés ; nuit = pile jour) ;
# - nuit : filtre CSS NUIT_FILTER sur la pile + vitres de fenêtres (fond
#   nuit par masque) + teinte #182242 multiply 30 % (nightTint) ;
# - miroir jour (dayMirror) : retour aux couleurs du jour près des flammes,
#   rayon RAYON_BY_AMB, intensité RESTORE_BY_AMB (repli flicker ~0,95) ;
# - halos lumiere_* en fondu écran (screen) sur la pile complète.
RESTORE_BY_AMB = {"jour": 0.0, "aube": 0.35, "crepuscule": 0.55, "nuit": 0.92}
RAYON_BY_AMB = {"jour": 105, "aube": 95, "crepuscule": 100, "nuit": 110}
RESTORE_FLICKER = 0.95
NUIT_TINT = np.array([0x18, 0x22, 0x42], dtype=np.float64) / 255.0


def _pm(img: Image.Image) -> np.ndarray:
    """PIL RGBA -> float64 prémultiplié (H, W, 4), composantes 0..1."""
    a = np.asarray(img).astype(np.float64)
    al = a[:, :, 3:4] / 255.0
    return np.dstack([a[:, :, :3] / 255.0 * al, al])


def _straight_u8(pm: np.ndarray) -> Image.Image:
    al = pm[:, :, 3:4]
    rgb = np.where(al > 1e-9, pm[:, :, :3] / np.maximum(al, 1e-9), 0.0)
    out = np.dstack([np.clip(rgb, 0, 1), np.clip(al, 0, 1)]) * 255.0
    return Image.fromarray(np.rint(out).astype(np.uint8))


def _sur_plein(dst_pm: np.ndarray, src_pm: np.ndarray) -> np.ndarray:
    """dst = src sur dst (pleine image), en place."""
    sa = src_pm[:, :, 3:4]
    dst_pm[:, :, :3] = src_pm[:, :, :3] + dst_pm[:, :, :3] * (1.0 - sa)
    dst_pm[:, :, 3:4] = src_pm[:, :, 3:4] + dst_pm[:, :, 3:4] * (1.0 - sa)
    return dst_pm


def _tamponner(canvas_pm: np.ndarray, sprite: Image.Image, x: int, y: int) -> None:
    sp = _pm(sprite)
    h, w = sp.shape[:2]
    reg = canvas_pm[y:y + h, x:x + w]
    sa = sp[:, :, 3:4]
    reg[:, :, :3] = sp[:, :, :3] + reg[:, :, :3] * (1.0 - sa)
    reg[:, :, 3:4] = sp[:, :, 3:4] + reg[:, :, 3:4] * (1.0 - sa)


def _ecran_sur(canvas_pm: np.ndarray, halo: Image.Image, x: int, y: int):
    """Fondu écran du halo sur la pile ; retourne (teinte écran, alpha halo)."""
    w, h = halo.size
    reg = canvas_pm[y:y + h, x:x + w]
    arr = np.asarray(halo).astype(np.float64)
    ha = arr[:, :, 3:4] / 255.0
    hrgb = arr[:, :, :3] / 255.0
    ba = reg[:, :, 3:4]
    brgb = np.where(ba > 1e-9, reg[:, :, :3] / np.maximum(ba, 1e-9), 0.0)
    scr = 1.0 - (1.0 - brgb) * (1.0 - hrgb)
    out_rgb = (1.0 - ha) * brgb + ha * scr
    out_a = ha + ba * (1.0 - ha)
    reg[:, :, :3] = out_rgb * out_a
    reg[:, :, 3:4] = out_a
    return scr, ha


def _filtre_nuit_pm(pm: np.ndarray) -> np.ndarray:
    """NUIT_FILTER CSS : brightness(.62) saturate(.82) hue-rotate(6deg) contrast(1.05)."""
    a = pm[:, :, 3:4]
    rgb = np.where(a > 1e-9, pm[:, :, :3] / np.maximum(a, 1e-9), 0.0)
    rgb = rgb * 0.62
    s = 0.82
    sat = np.array([[0.213 + 0.787 * s, 0.715 - 0.715 * s, 0.072 - 0.072 * s],
                    [0.213 - 0.213 * s, 0.715 + 0.285 * s, 0.072 - 0.072 * s],
                    [0.213 - 0.213 * s, 0.715 - 0.715 * s, 0.072 + 0.928 * s]])
    rgb = rgb @ sat.T
    t = np.radians(6.0)
    c, sn = np.cos(t), np.sin(t)
    hue = np.array([[0.213 + 0.787 * c - 0.213 * sn, 0.715 - 0.715 * c - 0.715 * sn,
                     0.072 - 0.072 * c + 0.928 * sn],
                    [0.213 - 0.213 * c + 0.143 * sn, 0.715 + 0.285 * c + 0.140 * sn,
                     0.072 - 0.072 * c - 0.283 * sn],
                    [0.213 - 0.213 * c - 0.787 * sn, 0.715 - 0.715 * c + 0.715 * sn,
                     0.072 + 0.928 * c + 0.072 * sn]])
    rgb = rgb @ hue.T
    rgb = np.clip((rgb - 0.5) * 1.05 + 0.5, 0.0, 1.0)
    out = pm.copy()
    out[:, :, :3] = rgb * a
    return out


def _teinte_nuit_pm(pm: np.ndarray) -> np.ndarray:
    """nightTint : #182242 en multiply à 30 % (prémultiplié : facteur direct)."""
    out = pm.copy()
    out[:, :, :3] = out[:, :, :3] * (0.70 + 0.30 * NUIT_TINT)
    return out


_VITRES = {}


def _vitres_pm(pm: np.ndarray) -> np.ndarray:
    """Vitres des fenêtres : fond nuit à travers le masque (windowMirror)."""
    if "fond" not in _VITRES:
        _VITRES["fond"] = _pm(Image.open(
            MAPS / "reverie_marche_noir_nuit_sans-eau.png").convert("RGBA"))
        masq = Image.open(MAPS / "fenetre_vitres_masque.png").convert("RGBA")
        _VITRES["m"] = (np.asarray(masq)[:, :, 3:4].astype(np.float64) / 255.0)
    m = _VITRES["m"]
    fond = _VITRES["fond"]
    out = pm.copy()
    out[:, :, :3] = fond[:, :, :3] * m + pm[:, :, :3] * (1.0 - m)
    out[:, :, 3:4] = m + pm[:, :, 3:4] * (1.0 - m)
    return out


def _poids_restauration(dispo: dict, amb: str, build: dict) -> np.ndarray:
    """Poids du miroir jour (H, W) : RESTORE × masque radial des flammes."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    w = np.zeros((H, W))
    for it in dispo["items"]:
        if it.get("type") != "meuble":
            continue
        if not (str(it["id"]).startswith("brasero_")
                or str(it["id"]).startswith("town_home_fire_06")):
            continue
        fr0 = build["cache"][id(it)][0]
        cx, cy = it["x"] + fr0.width / 2, it["y"] + fr0.height * 0.40
        rayon = RAYON_BY_AMB[amb] * (0.55 if str(it["id"]).startswith(
            "town_home_fire_06") else 1.0)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        w = np.maximum(w, np.clip((rayon - d) / (0.55 * rayon), 0.0, 1.0))
    return w * RESTORE_BY_AMB[amb] * RESTORE_FLICKER


def _pile_reference(build: dict) -> np.ndarray:
    """Pile complète sans halos (float prémultiplié) : fond -> sol -> eau
    frame 0 -> objets -> premier plan, ordre de l'éditeur."""
    c = _pm(build["bg"])
    for it in build["sol_items"]:
        _tamponner(c, build["cache"][id(it)][0], it["x"], it["y"])
    _sur_plein(c, _pm(build["eau_frames"][0]))
    for it in build["objets_items"]:
        _tamponner(c, build["cache"][id(it)][0], it["x"], it["y"])
    for it in build["premier_items"]:
        _tamponner(c, build["cache"][id(it)][0], it["x"], it["y"])
    return c


def _halo_dans_premix(premix_pm: np.ndarray, scr: np.ndarray, ha: np.ndarray,
                      x: int, y: int) -> None:
    """Injecte le halo (écran sur la pile) dans le prémix du calque :
    le moteur le composera sur le dessous et retrouvera l'écran."""
    h, w = ha.shape[:2]
    reg = premix_pm[y:y + h, x:x + w]
    reg[:, :, :3] = scr * ha + reg[:, :, :3] * (1.0 - ha)
    reg[:, :, 3:4] = ha + reg[:, :, 3:4] * (1.0 - ha)


def _reference_live(amb_label: str, dispo: dict, builds: dict) -> Image.Image:
    """Pile complète de référence (modèle live, eau frame 0)."""
    amb_eff = "jour" if amb_label == "nuit" else amb_label
    jour_u = _pile_reference(builds["jour"])
    for lum in builds["jour"]["lumiere_items"]:
        _ecran_sur(jour_u, builds["jour"]["cache"][id(lum)][0],
                   lum["x"], lum["y"])
    if amb_label == "nuit":
        u = _cible_nuit_pm(builds["jour"], 0, _grp_sol_pm(builds["jour"]))
        w = _poids_restauration(dispo, amb_label, builds["jour"])[:, :, None]
        u = u * (1.0 - w) + jour_u * w
        return _straight_u8(u)
    u = _pile_reference(builds[amb_eff])
    if amb_label != "jour":
        w = _poids_restauration(dispo, amb_label, builds["jour"])[:, :, None]
        u = u * (1.0 - w) + jour_u * w
    for lum in builds[amb_eff]["lumiere_items"]:
        _ecran_sur(u, builds[amb_eff]["cache"][id(lum)][0], lum["x"], lum["y"])
    return _straight_u8(u)


def _merged_raw(build: dict, j: int) -> np.ndarray:
    """Composite brut Sol+Eau (pose d'eau j) + objets, flottant prémultiplié."""
    m = _sur_plein(_pm(build["sol_base"]), _pm(build["eau_frames"][j]))
    _sur_plein(m, _pm(build["objets_img"]))
    return m


def _pp_avec_halos(build: dict, k: int, merged_raw0: np.ndarray):
    """Prémix Premier plan (flottant) de la pose k, halos écran (pose k,
    synchronisés comme les flammes) appliqués sur la pile brute complète
    (merged_raw0 + prémix). Retourne le prémix."""
    premix = _pm(build["pp_frames"][k])
    u = _sur_plein(merged_raw0.copy(), premix.copy())
    for lum in build["lumiere_items"]:
        halo = frame_k(build["cache"][id(lum)], k, lum)
        scr, ha = _ecran_sur(u, halo, lum["x"], lum["y"])
        _halo_dans_premix(premix, scr, ha, lum["x"], lum["y"])
    return premix


def _grp_sol_pm(build: dict) -> np.ndarray:
    """Calque sol seul (items du calque sol, frame 0) sur transparent."""
    c = np.zeros((H, W, 4))
    for it in build["sol_items"]:
        _tamponner(c, build["cache"][id(it)][0], it["x"], it["y"])
    return c


def _premix_nuit(build_jour: dict, k: int) -> np.ndarray:
    """Groupe items de nuit (objets + premier plan + halos en fondu
    NORMAL) : à la nuit, itemsLayer filtrée (NUIT_FILTER) forme un
    groupe isolé — les halos écran de la journée y deviennent un fondu
    normal sur les items inférieurs, puis le groupe est filtré."""
    premix = np.zeros((H, W, 4))
    for it in build_jour["objets_items"] + build_jour["premier_items"]:
        _tamponner(premix, frame_k(build_jour["cache"][id(it)], k, it),
                   it["x"], it["y"])
    for lum in build_jour["lumiere_items"]:
        _tamponner(premix, frame_k(build_jour["cache"][id(lum)], k, lum),
                   lum["x"], lum["y"])
    return premix


def _sous_nuit_pm(build_jour: dict, j: int, grp_sol: np.ndarray) -> np.ndarray:
    """Sous-pile de nuit (fond filtré -> vitres -> sol filtré -> eau
    filtrée -> teinte), pose d'eau j. Ordre DOM/z de l'éditeur :
    mapImg filtrée, windowMirror non filtrée sous les items, eau z=14
    au-dessus du groupe items filtré, nightTint sur le tout."""
    base = _vitres_pm(_filtre_nuit_pm(_pm(build_jour["bg"])))
    base = _sur_plein(base, _filtre_nuit_pm(grp_sol))
    base = _sur_plein(base, _filtre_nuit_pm(_pm(build_jour["eau_frames"][j])))
    return _teinte_nuit_pm(base)


def _cible_nuit_pm(build_jour: dict, k: int, grp_sol: np.ndarray) -> np.ndarray:
    """Pile de nuit complète (avant restauration jour), pose pp k,
    eau frame 0 : comme _sous_nuit_pm avec le groupe items (objets +
    premier plan + halos normaux) filtré entre le sol et l'eau."""
    base = _vitres_pm(_filtre_nuit_pm(_pm(build_jour["bg"])))
    base = _sur_plein(base, _filtre_nuit_pm(grp_sol))
    base = _sur_plein(base, _filtre_nuit_pm(_premix_nuit(build_jour, k)))
    base = _sur_plein(base, _filtre_nuit_pm(_pm(build_jour["eau_frames"][0])))
    return _teinte_nuit_pm(base)


def _finaliser_ambiance(amb_label: str, build: dict, jour_build: dict,
                        dispo: dict, builds: dict):
    """Cuisson fidèle au modèle live, en deux calques cuits :

    - Sol+Eau fusionnés (5 poses d'eau) : composite transformé directement
      (la nuit : pile DOM de l'éditeur — fond filtré, vitres SOUS les
      items, groupe sol filtré, eau filtrée au-dessus, teinte ;
      restauration jour près des flammes) ;
    - Premier plan : prémix compensé en prémultiplié pour que la
      composition moteur sur le Sol+Eau retombe sur la pile live complète
      (à la nuit, prémix = groupe objets/premier/halons normaux filtré).
      La frame 0 est ensuite ajustée au pixel près (_ajuster_frame0).

    Retourne (sol_eau_frames, pp_frames) en images PIL.
    """
    nuit = amb_label == "nuit"
    w = None
    if amb_label != "jour":
        w = _poids_restauration(dispo, amb_label, jour_build)[:, :, None]
    grp_sol_jour = _grp_sol_pm(jour_build) if nuit else None

    # --- Calque Sol+Eau fusionné, transformé par pose d'eau.
    sol_eau = []
    for j in range(5):
        if nuit:
            m = _sous_nuit_pm(jour_build, j, grp_sol_jour)
            sous_jour = _sur_plein(_pm(jour_build["sol_base"]),
                                   _pm(jour_build["eau_frames"][j]))
            m = m * (1.0 - w) + sous_jour * w
        else:
            m = _merged_raw(build, j)
            if w is not None:
                m = m * (1.0 - w) + _merged_raw(jour_build, j) * w
        sol_eau.append(m)

    # --- Premier plan compensé par pose (référence : eau frame 0).
    merged0 = _merged_raw(build, 0)
    merged_jour0 = _merged_raw(jour_build, 0)
    pp_imgs = []
    for k in range(len(build["pp_frames"])):
        if nuit:
            premix = _premix_nuit(jour_build, k)
            cible = _cible_nuit_pm(jour_build, k, grp_sol_jour)
        else:
            premix = _pp_avec_halos(build, k, merged0)
            cible = _sur_plein(merged0.copy(), premix.copy())
        if w is not None:
            kj = min(k, len(jour_build["pp_frames"]) - 1)
            premix_j = _pp_avec_halos(jour_build, kj, merged_jour0)
            cible_j = _sur_plein(merged_jour0.copy(), premix_j)
            cible = cible * (1.0 - w) + cible_j * w
        # Compensation : prémix' tel que prémix' sur sol_eau[0] == cible.
        pa = premix[:, :, 3:4]
        comp = premix.copy()
        comp[:, :, :3] = np.clip(
            cible[:, :, :3] - sol_eau[0][:, :, :3] * (1.0 - pa), 0.0, pa)
        pp_imgs.append(_straight_u8(comp))
    sol_imgs = [_straight_u8(m) for m in sol_eau]
    # Ajustement exact de la frame 0 (sous-PP = Sol+Eau fusionné seul).
    ref = _reference_live(amb_label, dispo, builds)
    vide = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sol_imgs[0], pp_imgs = _ajuster_frame0(sol_imgs[0], [vide], pp_imgs,
                                           ref, amb_label)
    return sol_imgs, pp_imgs


def _ajuster_frame0(sol: Image.Image, eau_frames: list, pp_frames: list,
                    ref: Image.Image, amb_label: str) -> list:
    """Ajuste la frame 0 du Premier plan au pixel près : la composition
    moteur (chaque calque sur fond transparent, comme
    render_ground_moteur) arrondit certains pixels semi-transparents à ±1
    par rapport au composite de référence. On sonde Image.alpha_composite
    pixel par pixel divergente (alpha conservé si possible, repli 255)."""
    def _rt(img: Image.Image) -> Image.Image:
        return Image.alpha_composite(
            Image.new("RGBA", img.size, (0, 0, 0, 0)), img)

    sous_pp = _rt(_rt(sol))
    sous_pp = Image.alpha_composite(sous_pp, _rt(eau_frames[0]))

    def _compose_pp(pp_img: Image.Image) -> Image.Image:
        return Image.alpha_composite(sous_pp, _rt(pp_img))

    ra = np.asarray(ref)
    fa = np.asarray(_compose_pp(pp_frames[0]))
    diff_mask = (ra != fa).any(axis=2)
    n_diff = int(diff_mask.sum())
    if not n_diff:
        print(f"  [{amb_label}] frame 0 PP déjà exacte")
        return sol, pp_frames
    ua = np.asarray(sous_pp)
    ys, xs = np.nonzero(diff_mask)
    cible = ra[ys, xs].copy()
    p_cur = np.array(pp_frames[0])[ys, xs].copy()
    p_new = p_cur.copy()
    resolus = np.zeros((n_diff, 3), bool)

    def _sonde(idx, p_arr):
        u = Image.fromarray(ua[ys[idx], xs[idx]].reshape(1, -1, 4).copy())
        p = Image.fromarray(p_arr.reshape(1, -1, 4).copy())
        return np.asarray(Image.alpha_composite(u, _rt(p))).reshape(-1, 4)

    for da in (0, 1, -1, 2, -2, 3, -3, 4, -4, 6, -6, 8, -8):
        restants = np.nonzero(~resolus.all(axis=1))[0]
        if restants.size == 0:
            break
        resolus[restants] = False  # nouvel alpha : tout re-résoudre
        a_try = np.clip(p_cur[restants, 3].astype(int) + da, 0, 255)
        u_r = ua[ys[restants], xs[restants]].astype(float)
        r_r = cible[restants].astype(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            est = np.where(a_try[:, None] > 0,
                           (r_r * 255 - u_r * (255 - a_try[:, None]))
                           / np.maximum(a_try[:, None], 1), 0)
        base = np.clip(np.rint(est), 0, 255).astype(int)
        trial = p_new[restants].copy()
        trial[:, 3] = a_try
        for ch in range(3):
            for d in (0, -1, 1, -2, 2, -3, 3, -4, 4):
                todo = np.nonzero(~resolus[restants, ch])[0]
                if todo.size == 0:
                    break
                essai = trial.copy()
                essai[todo, ch] = np.clip(base[todo, ch] + d, 0, 255)
                out = _sonde(restants[todo], essai[todo])
                ok = (out[:, ch] == cible[restants[todo], ch]) & \
                    (out[:, 3] == cible[restants[todo], 3])
                lignes = restants[todo[ok]]
                p_new[lignes, ch] = essai[todo[ok], ch]
                p_new[lignes, 3] = a_try[todo[ok]]
                trial[todo[ok], ch] = essai[todo[ok], ch]
                resolus[lignes, ch] = True
    restants = np.nonzero(~resolus.all(axis=1))[0]
    n_repli = 0
    if restants.size:
        # Repli opaque (valide seulement si l'alpha cible est 255).
        essai = p_cur[restants].copy()
        essai[:, :3] = cible[restants, :3]
        essai[:, 3] = 255
        out = _sonde(restants, essai)
        ok = (out == cible[restants]).all(axis=1)
        p_new[restants[ok]] = essai[ok]
        resolus[restants[ok]] = True
        n_repli = int(ok.sum())
    restants = np.nonzero(~resolus.all(axis=1))[0]
    for idx in restants:
        # Recherche d'alpha : un alpha PP dont la composition redonne
        # exactement l'alpha cible (les pixels résiduels sont sur des
        # zones quasi transparentes où ±8 ne suffit pas), puis sondage
        # des composantes autour de l'estimation prémultipliée (et de la
        # valeur droite cible en repli).
        a_s = int(ua[ys[idx], xs[idx], 3])
        a_t = int(cible[idx, 3])
        if a_s >= 255:
            cand_a = [int(p_cur[idx, 3])]
        else:
            est_a = (a_t - a_s) * 255.0 / (255 - a_s)
            cand_a = sorted({min(255, max(0, int(round(est_a)) + d))
                             for d in range(-4, 5)})
        u_r = ua[ys[idx], xs[idx]].astype(float)
        trouve = None
        for a_try in cand_a:
            probe = p_cur[idx].copy()
            probe[3] = a_try
            out0 = _sonde(np.array([idx]), probe.reshape(1, 4))[0]
            if out0[3] != a_t:
                continue
            if a_try > 0:
                est = (cible[idx].astype(float)[:3] * 255.0
                       - u_r[:3] * (255 - a_try)) / a_try
            else:
                est = cible[idx].astype(float)[:3]
            bases = [np.clip(np.rint(est), 0, 255).astype(int),
                     cible[idx, :3].astype(int)]
            for base in bases:
                cur = probe.copy()
                bon = True
                for ch in range(3):
                    ok_ch = False
                    for d in (0, -1, 1, -2, 2, -3, 3, -4, 4, -6, 6, -9, 9):
                        cur[ch] = np.clip(base[ch] + d, 0, 255)
                        out = _sonde(np.array([idx]), cur.reshape(1, 4))[0]
                        if out[ch] == cible[idx, ch] and out[3] == a_t:
                            ok_ch = True
                            break
                    if not ok_ch:
                        bon = False
                        break
                if bon:
                    trouve = cur.copy()
                    break
            if trouve is not None:
                break
        if trouve is not None:
            p_new[idx] = trouve
            resolus[idx] = True
            n_repli += 1
    # Dernier recours (pixels où la pré-multiplication en octets ne peut
    # pas représenter la cible en fondu — petits alphas, sauts de
    # quantification) : poser la cible dans le SOL frame 0 et vider le
    # PP au même pixel. La composition moteur retombe alors exactement
    # sur la cible ; les autres poses gardent leur rendu approché.
    restants = np.nonzero(~resolus.all(axis=1))[0]
    n_sol = 0
    if restants.size:
        sol_arr = np.array(sol)
        sol_arr[ys[restants], xs[restants]] = cible[restants]
        sol = Image.fromarray(sol_arr)
        p_new[restants] = (0, 0, 0, 0)
        resolus[restants] = True
        n_sol = int(restants.size)
    pa = np.array(pp_frames[0])
    pa[ys, xs] = p_new
    pp_frames = list(pp_frames)
    pp_frames[0] = Image.fromarray(pa)
    n_ok = int(resolus.all(axis=1).sum())
    print(f"  [{amb_label}] frame 0 PP ajustée au pixel près : {n_diff} px "
          f"divergents, {n_ok} résolus (dont {n_repli} en alpha forcé, "
          f"{n_sol} via sol frame 0)")
    return sol, pp_frames


# ------------------------------------------------------------------ banque
def cellule_vide() -> dict:
    return {"AutoTileset": "", "Associates": [], "Layers": [], "NeighborCode": -1}


class Banque:
    """Crops 8x8 uniques -> banque .tile (même encodage que les bakes)."""

    def __init__(self, sheet: str):
        self.sheet = sheet
        self.by_bytes: dict[bytes, tuple[int, int]] = {}
        self.cells: dict[tuple[int, int], Image.Image] = {}

    def _loc(self, crop: Image.Image) -> tuple[int, int]:
        buf = io.BytesIO()
        crop.save(buf, format="PNG", optimize=False)
        raw = buf.getvalue()
        if raw in self.by_bytes:
            return self.by_bytes[raw]
        idx = len(self.by_bytes)
        loc = (idx % 64, idx // 64)
        self.by_bytes[raw] = loc
        self.cells[loc] = crop.copy()
        return loc

    def texloc(self, crop: Image.Image) -> tuple[int, int]:
        if np.asarray(crop)[:, :, 3].max() == 0:
            crop = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
        return self._loc(crop)

    def calque_tiles(self, images: list[Image.Image], frame_length: int):
        cols = []
        for gx in range(NX):
            col = []
            for gy in range(NY):
                crops = [im.crop((gx * 8, gy * 8, gx * 8 + 8, gy * 8 + 8)) for im in images]
                if all(np.asarray(c)[:, :, 3].max() == 0 for c in crops):
                    col.append(cellule_vide())
                else:
                    frames = [{"Sheet": self.sheet,
                               "TexLoc": {"X": x, "Y": y}}
                              for x, y in (self.texloc(c) for c in crops)]
                    col.append({"AutoTileset": "", "Associates": [], "NeighborCode": -1,
                                "Layers": [{"Frames": frames, "FrameLength": frame_length}]})
            cols.append(col)
        return cols


# ---------------------------------------------------------------- obstacles
def grille_template(obj: dict) -> np.ndarray:
    g = np.zeros((NY, NX), bool)
    for gx, col in enumerate(obj["obstacles"]):
        for gy, cell in enumerate(col):
            g[gy, gx] = bool(cell["Tags"])
    return g


def seg_libre(grille: np.ndarray, a, b) -> bool:
    pas = max(1, max(abs(b[0] - a[0]), abs(b[1] - a[1])) // 4)
    for i in range(pas + 1):
        x = round(a[0] + (b[0] - a[0]) * i / pas)
        y = round(a[1] + (b[1] - a[1]) * i / pas)
        if grille[y // 8:(y + 15) // 8 + 1, x // 8:(x + 15) // 8 + 1].any():
            return False
    return True


def segments_cinematique() -> list[tuple[tuple[int, int], tuple[int, int]]]:
    scene = SCENE.read_text(encoding="utf-8-sig")
    bloc = scene[scene.index("cinematic_marche = function"):scene.index(" local function go(hero,delta)")]
    seqs = {"hero": [(328, 384)], "partenaire": [(344, 384)], "croco": [(352, 360)]}
    for acteur, x, y in re.findall(r"marcher\((hero|partenaire),\s*(\d+),\s*(\d+)", bloc):
        seqs[acteur].append((int(x), int(y)))
    routes = re.findall(r"\{(?:\{\d+,\d+\},?)+\}", bloc)
    for i, route in enumerate(routes):
        pts = [(int(a), int(b)) for a, b in re.findall(r"\{(\d+),(\d+)\}", route)]
        seqs[("croco", "hero", "partenaire")[i % 3]].extend(pts)
    return [(a, b) for pts in seqs.values() for a, b in zip(pts, pts[1:])]


def cellules_visitees(grille: np.ndarray) -> set[tuple[int, int]]:
    start = (384 // 8, 328 // 8)  # (gy, gx) marqueur entrance
    if grille[start]:
        return set()
    seen = {start}
    q = deque([start])
    while q:
        gy, gx = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = gy + dy, gx + dx
            if 0 <= nx < NX and 0 <= ny < NY and not grille[ny, nx] and (ny, nx) not in seen:
                seen.add((ny, nx))
                q.append((ny, nx))
    return seen


def jouable(grille: np.ndarray, named_boxes, segments) -> bool:
    seen = cellules_visitees(grille)
    if not seen:
        return False
    if not any((gy, gx) in seen for gy in range(52, 56) for gx in range(40, 44)):
        return False  # Passage0
    if (27, 1) in seen or (28, 3) in seen:
        return False  # ouest scellé
    for nom, (x, y, w, h) in named_boxes.items():
        if nom == "CornebreGuet":
            continue
        gx0, gy0 = x // 8, y // 8
        gx1, gy1 = (x + w - 1) // 8, (y + h - 1) // 8
        if not any((gy, gx) in seen for gy in range(gy0 - 1, gy1 + 2)
                   for gx in range(gx0 - 1, gx1 + 2)):
            return False
    if grille[360 // 8:(360 + 15) // 8 + 1, 352 // 8:(352 + 15) // 8 + 1].any():
        return False  # spawn du guide (352,360)
    return all(seg_libre(grille, a, b) for a, b in segments)


EXCLUDE_FOOTPRINT_PREFIX = ("town_home_grass", "lumiere_", "tapis_", "ombre_", "ancien_tapis")


def footprint(it: dict, frame: Image.Image) -> set[tuple[int, int]]:
    """Cellules alpha de la bande basse (16 px) du sprite, en coordonnées grille."""
    w, h = frame.size
    a = frame.split()[3].tobytes()
    out = set()
    for yy in range(max(0, h - 16), h):
        row = a[yy * w:(yy + 1) * w]
        for xx, v in enumerate(row):
            if v > 10:
                out.add(((it["x"] + xx) // 8, (it["y"] + yy) // 8))
    return out


def compute_obstacles(template_obj: dict, dispo: dict, cache) -> tuple[np.ndarray, list[str], list[str]]:
    grille = grille_template(template_obj)
    grille[50:56, 40:44] = False  # réserve de sortie sud (le modèle 215630 la scelle)
    chars = template_obj["Entities"][0]["MapChars"]
    named = {}
    for c in chars[:13]:
        col = c.get("Collider") or {}
        loc = c["serializationLoc"]
        named[c["EntName"]] = (loc["X"] + col.get("X", 0), loc["Y"] + col.get("Y", 0),
                               col.get("Width", 16), col.get("Height", 16))
    segments = segments_cinematique()
    assert jouable(grille, named, segments), "grille template déjà injouable (cinématique?)"
    ajoutes, refuses = [], []
    for it in sorted((i for i in dispo["items"] if i["type"] == "meuble" and i["layer"] == "objets"),
                     key=draw_key):
        if it["id"].startswith(EXCLUDE_FOOTPRINT_PREFIX):
            continue
        cells = footprint(it, cache[id(it)][0])
        if not cells:
            continue
        trial = grille.copy()
        for gx, gy in cells:
            if 0 <= gx < NX and 0 <= gy < NY:
                trial[gy, gx] = True
        if np.array_equal(trial, grille):
            continue
        if jouable(trial, named, segments):
            grille = trial
            ajoutes.append(it["id"])
        else:
            refuses.append(it["id"])
    # Re-libérations : réserve sud, entrance, spawn guide, boîtes des nommés
    # hors marchands (les marchands restent derrière leur stand).
    grille[50:56, 40:44] = False
    grille[384 // 8:(384 + 15) // 8 + 1, 328 // 8:(328 + 15) // 8 + 1] = False
    grille[360 // 8:(360 + 15) // 8 + 1, 352 // 8:(352 + 15) // 8 + 1] = False
    for nom, (x, y, w, h) in named.items():
        if nom in ("Ectoplasma", "Corboss", "Mimiqui"):
            continue
        grille[y // 8:(y + h - 1) // 8 + 1, x // 8:(x + w - 1) // 8 + 1] = False
    assert jouable(grille, named, segments), "grille finale injouable après re-libérations"
    return grille, ajoutes, refuses


def obstacles_cells(grille: np.ndarray):
    return [[{"Tags": int(bool(grille[gy, gx])),
              "Bounds": {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}}
             for gy in range(NY)] for gx in range(NX)]


# ---------------------------------------------------------------------- PNJ
def boite_libre(grille: np.ndarray, x: int, y: int, w: int = 16, h: int = 16) -> bool:
    if x < 0 or y < 0 or x + w > W or y + h > H:
        return False
    return not grille[y // 8:(y + h - 1) // 8 + 1, x // 8:(x + w - 1) // 8 + 1].any()


def repositionner_ambiance(template_obj: dict, dispo: dict, grille: np.ndarray):
    """MapChars slug (>=13) -> centre de leur item éditeur si éloignés (>40 px)."""
    ent = copy.deepcopy(template_obj["Entities"])
    chars = ent[0]["MapChars"]
    poke_items = [i for i in dispo["items"] if i["type"] == "pokemon"]
    used: set[int] = set()
    moves = []
    for c in chars[13:]:
        espece = (c.get("Data") or {}).get("BaseForm", {}).get("Species")
        loc = c["serializationLoc"]
        cands = [i for i in poke_items
                 if i.get("espece") == espece and id(i) not in used]
        if not cands:
            continue
        def dist(i):
            cx, cy = i["x"] + i["largeur"] // 2, i["y"] + i["hauteur"] // 2
            return (cx - loc["X"]) ** 2 + (cy - loc["Y"]) ** 2
        it = min(cands, key=dist)
        used.add(id(it))
        if dist(it) <= 40 * 40:
            continue  # déjà près de son emplacement éditeur : ne pas dériver
        cx, cy = it["x"] + it["largeur"] // 2, it["y"] + it["hauteur"] // 2
        targets = [(cx, cy), (it["x"] + 16, it["y"] + 16), (it["x"], it["y"])]
        choix = next(((x, y) for x, y in targets if boite_libre(grille, x, y)), None)
        if choix is None:  # spirale autour du centre, pas de 8 px
            for r in range(1, 6):
                for dx in range(-r, r + 1):
                    for dy in range(-r, r + 1):
                        if max(abs(dx), abs(dy)) != r:
                            continue
                        if boite_libre(grille, cx + dx * 8, cy + dy * 8):
                            choix = (cx + dx * 8, cy + dy * 8)
                            break
                    if choix:
                        break
                if choix:
                    break
        if choix is None:
            continue
        if choix != (loc["X"], loc["Y"]):
            moves.append(f"{c['EntName']} ({loc['X']},{loc['Y']}) -> {choix} [{it['id']}]")
            c["serializationLoc"] = {"X": choix[0], "Y": choix[1]}
    return ent, moves


# --------------------------------------------------------------------- main
def main() -> None:
    dispo = json.loads(DISPO.read_text(encoding="utf-8-sig"))
    template = json.loads(TEMPLATE.read_text(encoding="utf-8-sig"))["Object"]

    # Images par ambiance d'assets pré-teintés (fond/eau/sprites amb/<amb>/).
    # La nuit réutilise la pile jour, finalisée par _finaliser_ambiance.
    builds: dict[str, dict] = {}
    for amb in ("jour", "aube", "crepuscule"):
        builds[amb] = build_layers(dispo, amb, amb)

    # Obstacles / PNJ : une seule grille et un seul jeu d'Entities pour tous.
    grille, ajoutes, refuses = compute_obstacles(template, dispo, builds["jour"]["cache"])
    print(f"obstacles: {int(grille.sum())} bloquées ; empreintes ajoutées: {ajoutes}")
    print(f"empreintes refusées (jouabilité): {refuses}")
    ent, moves = repositionner_ambiance(template, dispo, grille)
    print("PNJ d'ambiance repositionnés (éditeur):")
    for m in moves:
        print("  ", m)

    objs = {}
    for stem, amb, sheet in AMBIANCES:
        amb_eff = "jour" if amb == "nuit" else amb
        sol_frames, pp_frames = _finaliser_ambiance(
            amb, builds[amb_eff], builds["jour"], dispo, builds)
        bank = Banque(sheet)
        layers_tiles = [
            bank.calque_tiles(sol_frames, 9),  # Sol+Eau fusionnés, 5 poses d'eau, 150 ms
            bank.calque_tiles([Image.new("RGBA", (W, H), (0, 0, 0, 0))], 1),
            bank.calque_tiles(pp_frames, 9),    # poses natives, 150 ms
        ]
        counts = [sum(1 for col in t for c in col if c.get("Layers")) for t in layers_tiles]
        write_tilesheet(TILE_DIR / f"{sheet}.tile", bank.cells)
        print(f"{stem}: banque {sheet}.tile ({len(bank.cells)} tuiles, "
              f"cellules Sol/Eau/PP = {counts})")
        obj = copy.deepcopy(template)
        obj["AssetName"] = stem
        obj["Layers"] = [
            {"Name": "Sol", "Layer": 0, "Visible": True, "Tiles": layers_tiles[0]},
            {"Name": "Eau", "Layer": 0, "Visible": True, "Tiles": layers_tiles[1]},
            {"Name": "Premier plan", "Layer": 4, "Visible": True, "Tiles": layers_tiles[2]},
        ]
        obj["obstacles"] = obstacles_cells(grille)
        obj["Entities"] = copy.deepcopy(ent)
        obj["Comment"] = ("Rêverie · souterrains — cuisson complète 8124 par ambiance "
                          f"({amb}) : modèle live éditeur cuit en tuiles (fond sans-eau, "
                          "meubles sol/objets, eau animée 150 ms, premier plan, halos en "
                          "fondu écran, restauration jour près des flammes)")
        objs[stem] = obj
        (GROUND_DIR / f"{stem}.rsground").write_text(
            json.dumps({"Version": "0.8.12.0", "Object": obj}, ensure_ascii=False,
                       separators=(",", ":")), encoding="utf-8")

    # Recuit PNJ officiel (directions/anim/emote éditeur + marche_pnj_data.lua),
    # puis resynchronisation des Entities dans les 4 ambiances.
    sys.path.insert(0, str(ED))
    import appliquer_pnj_marche as pnj_recuit  # noqa: E402
    res = pnj_recuit.recuire(dispo)
    print(f"recuit PNJ: associes={len(res.get('associes') or [])} crees={res.get('crees')}")

    ground_base = GROUND_DIR / f"{AMBIANCES[0][0]}.rsground"
    base_doc = json.loads(ground_base.read_text(encoding="utf-8-sig"))
    ent_final = base_doc["Object"]["Entities"]
    for stem, _amb, _sheet in AMBIANCES[1:]:
        p = GROUND_DIR / f"{stem}.rsground"
        doc = json.loads(p.read_text(encoding="utf-8-sig"))
        doc["Object"]["Entities"] = copy.deepcopy(ent_final)
        p.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")),
                     encoding="utf-8")
    ground_base.write_text(json.dumps(base_doc, ensure_ascii=False, separators=(",", ":")),
                           encoding="utf-8")
    MODEL_OUT.write_text(ground_base.read_text(encoding="utf-8"), encoding="utf-8")
    nchars = len(ent_final[0]["MapChars"])
    print(f"MapChars finaux: {nchars} ; modèle -> {MODEL_OUT.name}")

    # Aperçu de rendu (frame 0, ambiance jour) pour contrôle visuel rapide.
    import lib_tiles as lt
    _, cells = lt.read_tilesheet(str(TILE_DIR / "Destiny_reverie_marche_noir.tile"))
    nx, ny = lt.map_dims(base_doc["Object"])
    rendu = lt.render_map(base_doc["Object"],
                          {"Destiny_reverie_marche_noir": cells}, nx, ny)
    rendu.save("/tmp/cuiseur_rendu.png")
    print("rendu -> /tmp/cuiseur_rendu.png")

    # Index des planches : régénération OBLIGATOIRE après écriture des
    # banques. Le moteur cherche chaque tuile à l'offset de l'index
    # (TileGuide) ; un index périmé décale toutes les lectures ->
    # erreurs BaseSheet ("Error retrieving tile ...") en jeu.
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "tools" / "build_tile_index.py")],
                   check=True)


if __name__ == "__main__":
    main()
