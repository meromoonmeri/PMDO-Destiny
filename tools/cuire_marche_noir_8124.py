#!/usr/bin/env python3
"""Cuiseur du Marché noir 8124 — disposition éditeur -> tuiles PMDO réelles.

Lit editeur-complet/disposition_validee_8124.json (108 items) et compose,
pour CHAQUE ambiance (banque et feuilles propres par ambiance, comme les
autres maps à variantes), dans la grille 84x56 de 8 px :
- Sol        : fond `reverie_marche_noir_<amb>_sans-eau.png` + meubles des
               calques éditeur `sol` puis `objets` (ordre éditeur :
               calque, bas d'objet, z), frame 0 pour les GIF animés ;
- Eau        : `calque_eau_<amb>.gif` (5 frames, FrameLength 11) ;
- Premier plan : meubles du calque `premier_plan` (halos `lumiere_*`
               inclus, comme l'export PNG de l'éditeur qui les dessine en
               alpha normal) + flammes ; les pixels du calque `objets`
               situés sur l'eau (fidélité export : objets au-dessus de
               l'eau) sont retirés du Sol et cuits ici
               animées des braseros `objets` (GIF 6 frames rééchantillonnées
               en 4 poses, FrameLength 3, comme l'ancien bake 215630).

Sprites utilisés : les variantes pré-teintées `assets/amb/<amb>/` de
l'éditeur (srcAmb ; la nuit réutilise les sprites jour, comme l'export
PNG de l'éditeur — le filtre écran NUIT_FILTER n'est pas exportable en
tuiles). Le ground de base `reverie_marche_noir` cuit l'ambiance jour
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
# (stem du ground, ambiance du fond/eau, ambiance des sprites, feuille)
AMBIANCES = [
    ("reverie_marche_noir", "jour", "jour", "Destiny_reverie_marche_noir"),
    ("reverie_marche_noir_jour", "jour", "jour", "Destiny_reverie_marche_noir_jour"),
    ("reverie_marche_noir_aube", "aube", "aube", "Destiny_reverie_marche_noir_aube"),
    ("reverie_marche_noir_crepuscule", "crepuscule", "crepuscule",
     "Destiny_reverie_marche_noir_crepuscule"),
    ("reverie_marche_noir_nuit", "nuit", "jour", "Destiny_reverie_marche_noir_nuit"),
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
    """(sol, eau_frames, pp_frames, cache) pour une ambiance."""
    bg = Image.open(MAPS / f"reverie_marche_noir_{amb}_sans-eau.png").convert("RGBA")
    assert bg.size == (W, H), bg.size
    meubles = [i for i in dispo["items"] if i["type"] == "meuble"]
    cache = {id(i): sprite_frames(i, amb_sprites) for i in meubles}

    def is_lumiere(i):
        return i["id"].startswith("lumiere_")

    # Eau : GIF natif du calque Eau (5 frames) — chargée d'abord pour le
    # masque d'union (tout pixel eau sur au moins une des 5 frames).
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

    # Fidélité à l'export éditeur (btnPNG) : les objets passent AU-DESSUS
    # de l'eau. Le moteur dessine Sol -> Eau -> Premier plan : les pixels
    # d'objets situés sur l'eau sont donc retirés du Sol et ré-injectés,
    # masqués, en tête du Premier plan (sous flammes et bandeaux). Sans
    # cela, l'eau du moteur teinte ces pixels (95 px d'écart aux cascades).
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

    # Premier plan animé : pixels objets sur eau, braseros objets (flammes),
    # puis calque premier_plan — halos lumiere_* INCLUS (l'export PNG de
    # l'éditeur les dessine en alpha normal ; le fondu écran n'est qu'un
    # effet CSS de l'aperçu libre, non exportable).
    anim_objets = sorted((i for i in meubles if i["layer"] == "objets"
                          and len(cache[id(i)]) > 1), key=draw_key)
    premier_items = sorted((i for i in meubles if i["layer"] == "premier_plan"),
                           key=draw_key)
    pp_frames = []
    for k in range(4):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if img_sur_eau is not None:
            im.alpha_composite(img_sur_eau, (0, 0))
        for it in anim_objets:
            im.alpha_composite(resample4(cache[id(it)], True)[k], (it["x"], it["y"]))
        for it in premier_items:
            fr = cache[id(it)]
            im.alpha_composite(resample4(fr, len(fr) > 1)[k], (it["x"], it["y"]))
        pp_frames.append(im)

    # Ajustement exact de la frame 0 du Premier plan. Le moteur (et sa
    # simulation render_ground_moteur) composite chaque calque sur un
    # fond transparent avant de le poser : cette double composition
    # arrondit certains pixels semi-transparents à ±1 par rapport au
    # composite séquentiel de l'éditeur. On cherche donc, pour chaque
    # pixel divergent, la valeur du Premier plan qui — après exactement
    # la même composition — reproduit le pixel éditeur. L'alpha
    # d'origine est conservé tant que possible (aucun changement
    # d'animation : les frames 1-3 restent la pré-composition standard).
    ref = bg.copy()
    for it in sol_items:
        ref.alpha_composite(cache[id(it)][0], (it["x"], it["y"]))
    ref.alpha_composite(eau_frames[0], (0, 0))
    for it in objets_items:
        ref.alpha_composite(cache[id(it)][0], (it["x"], it["y"]))
    for it in premier_items:
        fr = cache[id(it)]
        ref.alpha_composite(resample4(fr, len(fr) > 1)[0], (it["x"], it["y"]))

    def _rt(img: Image.Image) -> Image.Image:
        """Composition sur transparent (aller-retour d'un calque moteur)."""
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
    if n_diff:
        ua = np.asarray(sous_pp)
        ys, xs = np.nonzero(diff_mask)
        cible = ra[ys, xs].copy()          # (n,4) référence éditeur
        p_cur = np.array(pp_frames[0])[ys, xs].copy()
        p_new = p_cur.copy()
        resolus = np.zeros((n_diff, 3), bool)   # par canal couleur

        def _sonde(idx: int | np.ndarray, p_arr: np.ndarray) -> np.ndarray:
            """Compose (Sol+Eau)+PP pour les pixels idx, comme le moteur."""
            u = Image.fromarray(ua[ys[idx], xs[idx]].reshape(1, -1, 4).copy())
            p = Image.fromarray(p_arr.reshape(1, -1, 4).copy())
            return np.asarray(Image.alpha_composite(u, _rt(p))).reshape(-1, 4)

        for da in (0, 1, -1, 2, -2, 3, -3, 4, -4, 6, -6, 8, -8):
            restants = np.nonzero(~resolus.all(axis=1))[0]
            if restants.size == 0:
                break
            # Nouvel alpha candidat : les canaux résolus sous l'ancien
            # alpha ne comptent plus (re-résolution complète ce tour).
            resolus[restants] = False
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
        # Repli : alpha 255, couleur = référence (composition exacte).
        restants = np.nonzero(~resolus.all(axis=1))[0]
        n_repli = 0
        if restants.size:
            essai = p_cur[restants].copy()
            essai[:, :3] = cible[restants, :3]
            essai[:, 3] = 255
            out = _sonde(restants, essai)
            ok = (out == cible[restants]).all(axis=1)
            p_new[restants[ok]] = essai[ok]
            resolus[restants[ok]] = True
            n_repli = int(ok.sum())
        pa = np.array(pp_frames[0])
        pa[ys, xs] = p_new
        pp_frames[0] = Image.fromarray(pa)
        n_ok = int(resolus.all(axis=1).sum())
        print(f"  [{amb}] frame 0 PP ajustée au pixel près : {n_diff} px "
              f"divergents, {n_ok} résolus (dont {n_repli} en alpha 255)")

    return sol, eau_frames, pp_frames, cache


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

    # Images par ambiance (fond/eau de l'ambiance, sprites amb/<amb>/).
    builds: dict[str, tuple] = {}
    for amb in ("jour", "aube", "crepuscule", "nuit"):
        amb_sprites = "jour" if amb == "nuit" else amb
        builds[amb] = build_layers(dispo, amb, amb_sprites)

    # Obstacles / PNJ : une seule grille et un seul jeu d'Entities pour tous.
    grille, ajoutes, refuses = compute_obstacles(template, dispo, builds["jour"][3])
    print(f"obstacles: {int(grille.sum())} bloquées ; empreintes ajoutées: {ajoutes}")
    print(f"empreintes refusées (jouabilité): {refuses}")
    ent, moves = repositionner_ambiance(template, dispo, grille)
    print("PNJ d'ambiance repositionnés (éditeur):")
    for m in moves:
        print("  ", m)

    objs = {}
    for stem, amb, _amb_sprites, sheet in AMBIANCES:
        sol, eau_frames, pp_frames, _cache = builds[amb]
        bank = Banque(sheet)
        layers_tiles = [
            bank.calque_tiles([sol], 1),
            bank.calque_tiles(eau_frames, 11),
            bank.calque_tiles(pp_frames, 3),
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
                          f"({amb}) : disposition éditeur cuite en tuiles (fond sans-eau, "
                          "meubles sol/objets, eau animée, premier plan et flammes de "
                          "braseros animées)")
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
    for stem, _amb, _as, _sheet in AMBIANCES[1:]:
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
