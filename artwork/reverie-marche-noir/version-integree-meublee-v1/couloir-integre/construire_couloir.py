#!/usr/bin/env python3
"""Couloir de Rêverie — cuisson PMDO de la disposition de l'éditeur couloir.

Même chaîne que le Marché noir (construire_integration.py, qualité
Reverie) adaptée au canvas couloir 384x672 (grille 48x84 cellules de 8px) :

Entrée : disposition_couloir.json (export de l'éditeur couloir, bouton
« Sauvegarder (serveur) » du port 8126 — les dépôts navigateur seuls ne
sont pas lisibles depuis le sandbox). Jointure catalogue.json pour les
src/tailles/modes/collisions des pièces.

Sorties (dossier runtime/ du présent dossier, staging) :
- reverie_couloir_{aube,jour,crepuscule,nuit}.tile : banques 8px uniques
  par ambiance, modèle d'affichage FIDÈLE de l'éditeur (pile prémultipliée
  base->portail->objets->teinte #tint, puis filtre CSS du groupe #scene ;
  positions exactes sans snap ; brasiers GIF multi-frames) ;
- reverie_couloir_{amb}.rsground : template Marché (AssetName propre
  reverie_couloir_{amb}), calque Sol unique, obstacles dérivés de la
  base + empreintes des pièces, PNJ en MapChars (espèce + direction du
  pavé éditeur), objet PortailCouloir (planche 16 frames fermé/ouvert,
  bascule brutale) + passages Nord/Sud + marqueur entrance ;
- objets/PortailCouloir_{amb}.dir : planches portail teintées par ambiance ;
- placements_couloir.json / collisions_couloir.json (traçabilité) ;
- apercu_couloir_jour.png / apercu_collisions_couloir.png (revue humaine) ;
- couloir_pnj_data.lua : définitions PNJ produites pour destiny.couloir_scene.

--install : copie tiles/rsgrounds/.dir/données PNJ dans game/ (PMDO),
avec sauvegardes .avant-couloir-2026-12-30.bak si un fichier existe déjà.
Les scripts de scène (destiny/couloir_scene.lua, ground/reverie_couloir/
init.lua) sont écrits à la main dans game/ et ne sont pas réproduits ici.
"""
from __future__ import annotations

import argparse
import copy
import io
import json
import shutil
import struct
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ED = HERE.parent / "editeur-complet"
ROOT = ED.parents[3]
OUT_RT = HERE / "runtime"
OUT_CAL = OUT_RT / "calques"
OUT_OBJ = OUT_RT / "objets"
GAME_TILE = ROOT / "game/Content/Tile"
GAME_GROUND = ROOT / "game/Data/Ground"
GAME_OBJECT = ROOT / "game/Content/Object"
GAME_SCRIPT = ROOT / "game/Data/Script/destiny"
TEMPLATE_GROUND = ROOT / "game/Data/Ground/reverie_marche_noir.rsground"
TEMPLATE_DEFILE = ROOT / "game/Data/Ground/reverie_defile.rsground"
BASE_DIR = ED / "assets/couloir-base"

sys.path.insert(0, str(ROOT / "tools"))
from lib_tiles import write_tilesheet  # noqa: E402

W, H, NX, NY = 384, 672, 48, 84
AMBIANCES = ["jour", "aube", "crepuscule", "nuit"]
# Ambiances EXACTES de l'éditeur couloir (AMBIANCES JS) : filtre CSS appliqué
# à #scene (groupe entier) ; #tint (fondu overlay/multiply) est DANS le groupe,
# donc fondu AVANT le filtre. Aucune teinte Marché réappliquée par pièce.
CSS_AMBIANCES = {
    "jour":       {"filter": [], "tint": None, "glow": 0.0, "restore": 0.0, "rayon": 105, "ombre_var": 0.07},
    "aube":       {"filter": [("brightness", 1.06), ("sepia", 0.30),
                              ("saturate", 1.18), ("hue", -10.0)],
                   "tint": ((255, 158, 181), "overlay", 0.35), "glow": 0.08, "restore": 0.35, "rayon": 95, "ombre_var": 0.09},
    "crepuscule": {"filter": [("brightness", 0.93), ("sepia", 0.45),
                              ("saturate", 1.28), ("hue", -18.0), ("contrast", 1.06)],
                   "tint": ((255, 123, 51), "overlay", 0.38), "glow": 0.12, "restore": 0.55, "rayon": 100, "ombre_var": 0.11},
    # Nuit adaptee au couloir (interieur grotte/bois) : moins de bleu
    # "exterieur", moins de rotation de teinte (qui verdissait), couleurs
    # gardees ; pres des braseros, retour local aux couleurs du jour.
    "nuit":       {"filter": [("brightness", 0.62), ("saturate", 0.82),
                              ("hue", 6.0), ("contrast", 1.05)],
                   "tint": ((24, 34, 66), "multiply", 0.30), "glow": 0.18,
                   "restore": 0.92, "rayon": 105, "ombre_var": 0.13},
}
# FLAME_ANIM de l'éditeur : les flammes statiques sont affichées (et sauvées)
# en version animée — la cuisson suit l'affichage.
FLAME_ANIM = {
    "brasero_haut_gauche": "brasero_haut_gauche_anime",
    "brasero_haut_droit": "brasero_haut_droit_anime",
    "brasero_bas_gauche": "brasero_bas_gauche_anime",
    "brasero_bas_droit": "brasero_bas_droit_anime",
    "brasero_haut_gauche_complet": "brasero_haut_gauche_complet_anime",
    "brasero_haut_droit_complet": "brasero_haut_droit_complet_anime",
    "brasero_bas_gauche_complet": "brasero_bas_gauche_complet_anime",
    "brasero_bas_droit_complet": "brasero_bas_droit_complet_anime",
    "ledian_dojo_anime_objet_01": "ledian_dojo_anime_objet_01_anime",
    "ledian_dojo_anime_objet_02": "ledian_dojo_anime_objet_02_anime",
    "ledian_dojo_anime_objet_03": "ledian_dojo_anime_objet_03_anime",
    "ledian_dojo_anime_objet_04": "ledian_dojo_anime_objet_04_anime",
}
PORTAIL_RECT = (144, 44)          # origine éditeur (pack net, même géométrie)
PORTAIL_COLLIDER = {"X": 144, "Y": 44, "Width": 96, "Height": 88}
SPAWN = (192, 624)                # centre du marqueur entrance (bas du couloir)
ENTRANCE_COLLIDER = {"X": 184, "Y": 616, "Width": 16, "Height": 16}
BAK_SUFFIX = ".avant-couloir-2026-12-30.bak"

# Décalages de frames des brasiers animés (même convention que l'éditeur).
FLAME_OFFSETS = {"haut_gauche": 0, "haut_droit": 2, "bas_gauche": 4, "bas_droit": 3}

# Ombre portée des braseros (référence joueur : capture du brasero avec son
# ombre brune sous la coupe). Aplat pixel 56x20 à 4 niveaux d'alpha, AUCUN
# dégradé/flou : produit par generer_ombre_brasero.py. L'ombre est ajoutée
# automatiquement sous chaque brasero (mode "sol" : aucune collision),
# juste avant lui dans l'ordre de la pile, à l'identique dans l'éditeur.
OMBRE_SRC = "assets/couloir-base/ombre_brasero_couloir.png"
OMBRE_W, OMBRE_H = 56, 20
OMBRE_DX, OMBRE_DY = -3, -6   # centre : (centre_piece + DX*s, pieds + DY*s)
BRASERO_PREFIXES = ("brasero_", "ledian_dojo_anime_objet_02", "Guilde_PMU_DecB_294")


def est_brasero(ident: str) -> bool:
    return any(ident.startswith(p) for p in BRASERO_PREFIXES)


def piece_ombre(base: dict, it: dict, numero: int) -> dict:
    """Pièce 'sol' de l'ombre, au ras du pied du brasero (centre éditeur)."""
    s = base["scale"]
    ombre = load_frames(ED / OMBRE_SRC)[0]
    sw, sh = max(1, round(OMBRE_W * s)), max(1, round(OMBRE_H * s))
    if (sw, sh) != ombre.size:
        ombre = ombre.resize((sw, sh), Image.NEAREST)
    cx = it["x"] + OMBRE_DX * s
    cy = it["y"] + base["h"] / 2 + OMBRE_DY * s
    return {"id": f"ombre_brasero_couloir_{numero}",
            "nom": "Ombre portée du brasero (auto)",
            "x": int(round(cx - sw / 2)), "y": int(round(cy - sh / 2)),
            "w": sw, "h": sh, "scale": s, "flip": False,
            "z": base["z"] - 0.001, "src": OMBRE_SRC, "mode": "sol",
            "blend": None, "col": None, "type": None,
            "frames": [ombre], "offset": 0}

# Dialogues génériques des PNJ au clic (éditables ici, réproduits à chaque
# cuisson dans couloir_pnj_data.lua). Ton aligné sur le Marché noir.
DIALOGUES_ESPECE = {
    "sandile": "Chut… on garde le couloir, alors on voit tout, tout, tout.",
    "krokorok": "Le premier qui court dans le couloir, je lui croque les baskets.",
    "krookodile": "Le portail veille. Moi aussi. Circulation, les ptits.",
    "weavile": "Psst… une plume contre un secret, ça se négocie vite.",
    "scizor": "Touche pas aux brasiers. Ils ronflent, et ils mordent.",
    "dragapult": "Zzz… encore cinq minutes… le portail est à moi…",
    "zangoose": "Si tu sens les griffes, c'est que t'as couru trop vite.",
    "murkrow": "J'ai tout vu d'en haut. Tout. Et je dis rien.",
    "gulpin": "Si y'a des pommes vers le portail, je m'en occupe !",
    "sneasel": "Le premier qui ouvre le portail sans frapper, il nettoie le couloir !",
    "gengar": "Bienvenue au couloir ! Ici, les passages se trouvent dans l'ombre !",
    "honchkrow": "Ici, on pose pas de questions. Compris ?",
    "mimikyu": "Psst… par le portail, on arrive direct au marché !",
    "meowth": "Bon… la clé tourne pas. Mais regarde-moi cette finition, trop belle !",
}
DIALOGUE_DEFAUT = "On garde le couloir. Toi, tu passes doucement."


def snap8(v: int) -> int:
    return int((int(v) + 4) // 8 * 8)


def load_frames(path: Path) -> list[Image.Image]:
    im = Image.open(path)
    n = getattr(im, "n_frames", 1)
    frames = []
    for i in range(n):
        im.seek(i)
        frames.append(im.convert("RGBA").copy())
    return frames


def cells_of(x: int, y: int, w: int, h: int) -> list[tuple[int, int]]:
    return [(gx, gy) for gx in range(x // 8, (x + w - 1) // 8 + 1)
            for gy in range(y // 8, (y + h - 1) // 8 + 1)
            if 0 <= gx < NX and 0 <= gy < NY]


# ------------------------------------------------------------------ entrées
def charge_disposition(path: Path, catalogue: dict) -> tuple[list[dict], list[dict], dict]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    pieces, pnj, ombres = [], [], []
    for z, it in enumerate(doc.get("items", [])):
        e = catalogue.get(it["id"])
        if e is None:
            print(f"  [ignoré] id hors catalogue : {it['id']}")
            continue
        scale = float(it.get("scale") or 1.0)
        de = catalogue.get(FLAME_ANIM.get(it["id"], it["id"]), e)  # affichage éditeur
        w = max(1, round(de["w"] * scale))
        h = max(1, round(de["h"] * scale))
        x0 = int(round(it["x"] - w / 2))  # centre éditeur -> coin sup. gauche, SANS snap
        y0 = int(round(it["y"] - h / 2))
        base = {"id": it["id"], "nom": e.get("name", it["id"]), "x": x0, "y": y0,
                "w": w, "h": h, "scale": scale, "flip": bool(it.get("flip")),
                "z": it.get("z", z), "src": de["src"], "mode": e.get("mode"),
                "blend": de.get("blend"),
                "col": e.get("col"), "type": e.get("type")}
        if "tapis" in it["id"] and not base.get("mode"):
            base["mode"] = "sol"
        if e.get("type") == "pokemon":
            slug = it["id"][len("pokemon_"):] if it["id"].startswith("pokemon_") else it["id"]
            slug = {"lanssorien_sleep": "dragapult"}.get(slug, slug)
            nom = e.get("name", slug).split(" (")[0].strip() or slug
            base.update({"espece": slug, "ent": nom, "pdir": it.get("pdir") or 0,
                         "cx": int(it["x"]), "cy": int(it["y"])})
            pnj.append(base)
        else:
            frames = load_frames(ED / de["src"])
            if scale != 1.0:
                frames = [f.resize((w, h), Image.NEAREST) for f in frames]
            if base["flip"]:
                frames = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in frames]
            off = 0
            for mot, val in FLAME_OFFSETS.items():
                if mot in it["id"]:
                    off = val
                    break
            base.update({"frames": frames, "offset": off})
            pieces.append(base)
            if est_brasero(it["id"]):   # ombre au sol, SOUS ce brasero
                ombres.append(piece_ombre(base, it, len(ombres)))
    pieces.extend(ombres)
    pieces.sort(key=lambda p: p["z"])
    return pieces, pnj, doc


def empreintes(piece: dict) -> list[tuple[int, int]]:
    """Cellules bloquées d'une pièce (règles documentées, voir GUIDE)."""
    mode = piece.get("mode")
    if mode in ("sol", "panneau", "overlay"):
        return []
    col = piece.get("col")
    if col:
        s = piece["scale"]
        return cells_of(piece["x"] + round(col["x"] * s), piece["y"] + round(col["y"] * s),
                        max(8, round(col["w"] * s)), max(8, round(col["h"] * s)))
    if piece["id"].endswith("_stand"):
        return cells_of(piece["x"], piece["y"] + piece["h"] - 16, piece["w"], 16)
    a = np.asarray(piece["frames"][0])[:, :, 3] > 128
    if piece["h"] > 64:  # grands décors : seul le pied bloque (tronc, base…)
        a[: int(piece["h"] * 0.6), :] = False
    cells = []
    for gy in range(a.shape[0] // 8 + 1):
        for gx in range(a.shape[1] // 8 + 1):
            sub = a[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8]
            if sub.shape == (8, 8) and sub.any():
                X, Y = piece["x"] // 8 + gx, piece["y"] // 8 + gy
                if 0 <= X < NX and 0 <= Y < NY:
                    cells.append((X, Y))
    return cells


# --------------------------------------------------------------- collisions
def grille_base(base_jour: Image.Image) -> np.ndarray:
    """Grille dérivée de la peinture du couloir (opaque : pas d'alpha utile).

    Cellule candidate si texture assez lisse (écart-type de luminance < 26)
    et plancher assez lumineux (moyenne >= 70) ;
    flood-fill 4-connexe depuis la cellule de spawn. Surcharges forcées
    (documentées) : axe vertical central (colonnes 21-26, du spawn au
    seuil du portail) et bande sud (spawn + PassageSud) toujours libres.
    Le rectangle du portail n'est PAS bloqué dans la grille : c'est le
    collider de l'objet PortailCouloir qui bloque tant qu'il est fermé.
    """
    a = np.asarray(base_jour).astype(np.float32)
    rgb, alpha = a[:, :, :3], a[:, :, 3]
    cand = np.zeros((NY, NX), bool)
    for gy in range(NY):
        for gx in range(NX):
            cell = rgb[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8]
            al = alpha[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8]
            m = al > 128
            if m.mean() < 0.5:
                continue
            lum = cell[m].mean(axis=1)
            if lum.std() < 26 and lum.mean() >= 70:
                cand[gy, gx] = True
    sx, sy = SPAWN[0] // 8, SPAWN[1] // 8
    cand[sy, sx] = True
    seen = np.zeros_like(cand)
    q = deque([(sy, sx)])
    seen[sy, sx] = True
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= nx < NX and 0 <= ny < NY and cand[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    blocked = ~seen
    for gx in range(21, 27):            # axe central spawn -> seuil du portail
        for gy in range(17, 79):
            blocked[gy, gx] = False
    for gx in range(22, 26):            # bande sud : spawn + sortie basse
        for gy in range(77, 84):
            blocked[gy, gx] = False
    return blocked


# ------------------------------------------------- modèle d'affichage éditeur
# L'éditeur couloir affiche, dans #scene : base -> portail -> objets (ordre du
# tableau, zIndex = indice) -> #tint (fondu overlay/multiply), puis le FILTRE
# CSS de l'ambiance appliqué au groupe entier. La cuisson reproduit ce modèle
# en float prémultiplié (comme le compositeur du navigateur) : le sol cuit =
# la pile SANS portail ; les tuiles du portail (objet runtime) sont résolues
# pour que, redessinées par-dessus le sol, elles reproduisent la pile COMPLÈTE
# (portail inclus) au pixel près.

def _premult(im: Image.Image) -> np.ndarray:
    a = np.asarray(im).astype(np.float32) / 255.0
    return np.dstack([a[:, :, :3] * a[:, :, 3:4], a[:, :, 3]])


def _straight(p: np.ndarray) -> Image.Image:
    a = p[:, :, 3:4]
    rgb = np.where(a > 0, p[:, :, :3] / np.maximum(a, 1e-6), 0.0)
    out = np.dstack([rgb, a]) * 255.0
    return Image.fromarray(np.clip(np.floor(out + 0.5), 0, 255).astype(np.uint8), "RGBA")


def _region(dst_shape, x, y, w, h):
    Hh, Ww = dst_shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(Ww, x + w), min(Hh, y + h)
    return (slice(y0, y1), slice(x0, x1)), (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))


def _over(dst, src_pm, x, y):
    (ys, xs), (ys2, xs2) = _region(dst.shape, x, y, src_pm.shape[1], src_pm.shape[0])
    if ys.start >= ys.stop or xs.start >= xs.stop:
        return dst
    s = src_pm[ys2, xs2]
    dst[ys, xs] = s + dst[ys, xs] * (1.0 - s[:, :, 3:4])
    return dst


def _screen_over(dst, src_im, x, y):
    """Fondu écran CSS (mix-blend-mode: screen) d'une pièce sur la pile."""
    s = np.asarray(src_im).astype(np.float32) / 255.0
    (ys, xs), (ys2, xs2) = _region(dst.shape, x, y, s.shape[1], s.shape[0])
    if ys.start >= ys.stop or xs.start >= xs.stop:
        return dst
    s = s[ys2, xs2]
    d = dst[ys, xs]
    ab = d[:, :, 3:4]
    cs, a_s = s[:, :, :3], s[:, :, 3:4]
    cb = np.where(ab > 0, d[:, :, :3] / np.maximum(ab, 1e-6), 0.0)
    blend = 1.0 - (1.0 - cb) * (1.0 - cs)
    co = a_s * (1.0 - ab) * cs + a_s * ab * blend + (1.0 - a_s) * d[:, :, :3]
    ao = a_s + ab * (1.0 - a_s)
    dst[ys, xs] = np.dstack([co, ao[:, :, 0]])
    return dst


def _blend_tint(p, amb):
    """#tint de l'éditeur : couleur pleine en fondu overlay/multiply (opacité)."""
    spec = CSS_AMBIANCES[amb]["tint"]
    if not spec:
        return p
    (cr, cg, cb_), mode, op = spec
    cs = np.array([cr, cg, cb_], np.float32) / 255.0
    ab = p[:, :, 3:4]
    cbs = np.where(ab > 0, p[:, :, :3] / np.maximum(ab, 1e-6), 0.0)
    if mode == "multiply":
        blend = cbs * cs
    else:  # overlay
        blend = np.where(cbs < 0.5, 2.0 * cbs * cs, 1.0 - 2.0 * (1.0 - cbs) * (1.0 - cs))
    a_s = float(op)
    co = a_s * (1.0 - ab) * cs + a_s * ab * blend + (1.0 - a_s) * p[:, :, :3]
    ao = a_s + ab * (1.0 - a_s)
    return np.dstack([co, ao[:, :, 0]])


def _filtre(p, amb):
    """Filtre CSS de l'ambiance sur le groupe (valeurs prémultipliées)."""
    for op, v in CSS_AMBIANCES[amb]["filter"]:
        rgb = p[:, :, :3]
        if op == "brightness":
            rgb = rgb * v
        elif op == "contrast":
            rgb = v * rgb + (0.5 - 0.5 * v) * p[:, :, 3:4]
        else:
            if op == "sepia":
                m = np.array([[0.393, 0.769, 0.182], [0.349, 0.686, 0.168],
                              [0.272, 0.534, 0.131]], np.float32)
                m = (1 - v) * np.eye(3, dtype=np.float32) + v * m
            elif op == "saturate":
                m = np.array([[0.213 + 0.787 * v, 0.715 - 0.715 * v, 0.072 - 0.072 * v],
                              [0.213 - 0.213 * v, 0.715 + 0.285 * v, 0.072 - 0.072 * v],
                              [0.213 - 0.213 * v, 0.715 - 0.715 * v, 0.072 + 0.928 * v]], np.float32)
            else:  # hue-rotate (degrés), matrice W3C
                a = np.radians(v)
                c, sn = float(np.cos(a)), float(np.sin(a))
                m = np.array([[0.213 + 0.787 * c - 0.213 * sn, 0.715 - 0.715 * c - 0.715 * sn, 0.072 - 0.072 * c + 0.072 * sn],
                              [0.213 - 0.213 * c + 0.787 * sn, 0.715 + 0.285 * c + 0.285 * sn, 0.072 - 0.072 * c - 0.072 * sn],
                              [0.213 - 0.213 * c - 0.787 * sn, 0.715 - 0.715 * c + 0.715 * sn, 0.072 + 0.928 * c + 0.072 * sn]], np.float32)
            rgb = rgb @ m.T
        p[:, :, :3] = rgb
    return p


def _phase_brasero(cx, cy, largeur, hauteur):
    """Phase de scintillement (0/2/3/4, convention FLAME_OFFSETS) selon le quadrant."""
    haut, gauche = cy < hauteur / 2, cx < largeur / 2
    return {(True, True): 0, (True, False): 2, (False, True): 4, (False, False): 3}[(haut, gauche)]


def _lumiere_braseros(st, amb, pieces, i, jour_pm=None):
    """Lumiere des braseros sur l'image DEJA teinte/filtree de l'ambiance.

    Deux effets, centres sur chaque flamme, scintillement synchronise
    (cycle de 6 frames, phase du quadrant) :
    - "restore" : interpolation locale vers la meme pile en ambiance jour
      (jour_pm) — pres du brasero, la lumiere rend les couleurs du jour ;
    - "glow" : voile chaud screen par-dessus (faible, juste la chaleur).
    Le rayon est une chute douce (smoothstep) d'environ "rayon" px.
    """
    cfg = CSS_AMBIANCES[amb]
    restore = float(cfg.get("restore", 0.0))
    glow = float(cfg.get("glow", 0.0))
    if (restore <= 0 and glow <= 0) or amb == "jour":
        return st
    hh, ww = st.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww]
    mask = np.zeros((hh, ww), np.float32)
    src = None
    chaud = np.array([1.0, 0.60, 0.20], np.float32)
    for p in pieces:
        if not est_brasero(p["id"]):
            continue
        cx = p["x"] + p["w"] / 2
        cy = p["y"] + p["h"] * 0.40
        sc = float(p.get("scale") or 1.0)
        off = _phase_brasero(cx, cy, ww, hh)
        fac = 1.0 + 0.12 * float(np.sin(2.0 * np.pi * ((i + off) % 6) / 6.0 - np.pi / 2))
        d2 = (xx - cx) ** 2 + (yy - cy) ** 2
        if restore > 0:
            r = float(cfg.get("rayon", 105)) * sc
            tt = np.clip(1.0 - d2 / (r * r), 0.0, 1.0)
            fall = tt * tt * (3.0 - 2.0 * tt)
            mask = np.maximum(mask, np.clip(restore * fac * fall, 0.0, 1.0))
        if glow > 0:
            if src is None:
                src = np.zeros((hh, ww, 3), np.float32)
            fall_g = np.exp(-d2 / (2.0 * (34.0 * sc) ** 2))
            src += (chaud * (glow * fac)) * fall_g[:, :, None]
    if restore > 0 and jour_pm is not None and float(mask.max()) > 0.0:
        m = mask[:, :, None]
        st = (1.0 - m) * st + m * jour_pm
    if src is not None:
        src = np.clip(src, 0.0, 1.0)
        ab = st[:, :, 3:4]
        cbs = np.where(ab > 0, st[:, :, :3] / np.maximum(ab, 1e-6), 0.0)
        st[:, :, :3] = (1.0 - (1.0 - cbs) * (1.0 - src)) * ab
    return st


def _pile(amb, pieces, base_pm, i, portail_pm=None):
    """Pile éditeur (prémultiplié) : base -> portail -> objets -> teinte -> filtre."""
    st = base_pm.copy()
    if portail_pm is not None:
        _over(st, portail_pm, PORTAIL_RECT[0], PORTAIL_RECT[1])
    for p in pieces:
        fr = p["frames"]
        frame = fr[(i + p.get("offset", 0)) % len(fr)] if len(fr) > 1 else fr[0]
        if p["id"].startswith("ombre_brasero_couloir_"):
            # Variation subtile de l'ombre du brasero (danse de la flamme),
            # amplitude selon l'ambiance ("ombre_var"), phase du quadrant.
            amp = CSS_AMBIANCES[amb].get("ombre_var", 0.07)
            hh, ww = st.shape[:2]
            off = _phase_brasero(p["x"] + p["w"] / 2, p["y"] + p["h"] / 2, ww, hh)
            fac = 1.0 + amp * float(np.sin(2.0 * np.pi * ((i + off) % 6) / 6.0 - np.pi / 2))
            _over(st, np.clip(_premult(frame) * fac, 0.0, 1.0), p["x"], p["y"])
        elif p.get("blend") == "screen":
            _screen_over(st, frame, p["x"], p["y"])
        else:
            _over(st, _premult(frame), p["x"], p["y"])
    st = _filtre(_blend_tint(st, amb), amb)
    if amb == "jour":
        return st
    # Reference "jour" : meme pile, meme frame, ambiance jour (sans lumiere).
    jour_pm = None
    if CSS_AMBIANCES[amb].get("restore", 0.0) > 0:
        jour_pm = _pile("jour", pieces, base_pm, i, portail_pm)
    return _lumiere_braseros(st, amb, pieces, i, jour_pm)


def _ajuster_portail(sol_im, cible_im, tuile_im, rect, etiquette=""):
    """Ajustement exact des tuiles du portail (arrondis ±1 du solveur flottant).

    Le moteur dessine la planche du portail EN UNE composition alpha au-dessus
    du sol cuit. On cherche, pour chaque pixel divergent, la tuile qui —
    après exactement cette composition (Image.alpha_composite) — reproduit
    le pixel de la pile complète de référence. Alpha d'origine conservé
    autant que possible ; repli alpha 255 exact sinon.
    """
    x0, y0 = rect
    w, h = tuile_im.size
    sous = sol_im.crop((x0, y0, x0 + w, y0 + h))
    ua = np.asarray(sous)
    ra = np.asarray(cible_im.crop((x0, y0, x0 + w, y0 + h)))
    pa = np.array(tuile_im)
    courant = np.asarray(Image.alpha_composite(sous, tuile_im))
    diff = (courant != ra).any(axis=2)
    n = int(diff.sum())
    if not n:
        return tuile_im
    ys, xs = np.nonzero(diff)
    cible = ra[ys, xs].copy()
    p_cur = pa[ys, xs].copy()
    p_new = p_cur.copy()
    resolus = np.zeros((n, 3), bool)

    def sonde(idx, p_arr):
        u = Image.fromarray(ua[ys[idx], xs[idx]].reshape(1, -1, 4).copy())
        p = Image.fromarray(p_arr.reshape(1, -1, 4).copy())
        return np.asarray(Image.alpha_composite(u, p)).reshape(-1, 4)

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
                out = sonde(restants[todo], essai[todo])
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
        essai = p_cur[restants].copy()
        essai[:, :3] = cible[restants, :3]
        essai[:, 3] = 255
        out = sonde(restants, essai)
        ok = (out == cible[restants]).all(axis=1)
        p_new[restants[ok]] = essai[ok]
        resolus[restants[ok]] = True
        n_repli = int(ok.sum())
    pa[ys, xs] = p_new
    print(f"  portail {etiquette}: {n} px ajustés ({int(resolus.all(axis=1).sum())} "
          f"résolus, dont {n_repli} en alpha 255)")
    return Image.fromarray(pa)


def composer(amb: str, pieces: list[dict], n_frames: int, base_img: Image.Image):
    """(sol_frames, tuiles_portail) — sol = pile complète SANS le portail ;
    tuiles_portail[etat] = image 96x96 résolue pour reproduire la pile
    complète (portail inclus) quand le moteur la dessine sur le sol."""
    base_pm = _premult(base_img)
    sol_pm = [_pile(amb, pieces, base_pm, i) for i in range(n_frames)]
    sol = [_straight(p) for p in sol_pm]
    tuiles = {}
    for etat, nom in (("ferme", "portail_ferme_pmdo_net.png"),
                      ("ouvert", "portail_ouvert_pmdo_net.png")):
        portail_im = Image.open(BASE_DIR / nom).convert("RGBA")
        assert portail_im.size == (96, 96), (nom, portail_im.size)
        cible = _pile(amb, pieces, base_pm, 0, _premult(portail_im))
        x0, y0 = PORTAIL_RECT
        tgt = cible[y0:y0 + 96, x0:x0 + 96]
        bd = sol_pm[0][y0:y0 + 96, x0:x0 + 96]
        at = tgt[:, :, 3:4]
        ct = np.where(at > 0, (tgt[:, :, :3] - (1.0 - at) * bd[:, :, :3]) / np.maximum(at, 1e-6), 0.0)
        tuiles[etat] = Image.fromarray(
            np.clip(np.floor(np.dstack([ct, at[:, :, 0]]) * 255.0 + 0.5), 0, 255).astype(np.uint8), "RGBA")
        # Écart toléré : zéro. Ajustement exact (±1 du solveur flottant)
        # pour que la composition moteur (sol cuit + planche) retombe
        # pixel pour pixel sur la pile complète de référence.
        tuiles[etat] = _ajuster_portail(sol[0], _straight(cible), tuiles[etat],
                                        PORTAIL_RECT, f"{amb}/{etat}")
    return sol, tuiles


def ecrire_portail_dir(amb: str, ferme: Image.Image, ouvert: Image.Image) -> Path:
    assert ferme.size == (96, 96) and ouvert.size == (96, 96), (ferme.size, ouvert.size)
    strip = Image.new("RGBA", (96 * 16, 96), (0, 0, 0, 0))
    for i in range(16):
        strip.alpha_composite(ferme if i < 8 else ouvert, (i * 96, 0))
    buf = io.BytesIO()
    strip.save(buf, format="PNG", optimize=False)
    png = buf.getvalue()
    raw = (struct.pack("<q", len(png)) + png + struct.pack("<4i", 96, 96, 0, 16))
    OUT_OBJ.mkdir(parents=True, exist_ok=True)
    dest = OUT_OBJ / f"PortailCouloir_{amb}.dir"
    dest.write_bytes(raw)
    return dest


# ------------------------------------------------------------------- runtime
def cellule_vide() -> dict:
    return {"AutoTileset": "", "Associates": [], "Layers": [], "NeighborCode": -1}


class Banque:
    """Encode les crops 8x8 uniques d'une ambiance dans une banque .tile neuve."""

    def __init__(self, sheet: str):
        self.sheet = sheet
        self.by_bytes: dict[bytes, tuple[int, int]] = {}
        self.cells: dict[tuple[int, int], Image.Image] = {}

    def texloc(self, crop: Image.Image) -> tuple[int, int] | None:
        if np.asarray(crop)[:, :, 3].max() == 0:
            return None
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

    def _loc_transparent(self):
        if getattr(self, "_trans", None) is None:
            t = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
            buf = io.BytesIO()
            t.save(buf, format="PNG", optimize=False)
            self._trans = (len(self.by_bytes) % 64, len(self.by_bytes) // 64)
            self.by_bytes[buf.getvalue()] = self._trans
            self.cells[self._trans] = t
        return self._trans

    def track(self, crops: list[Image.Image], frame_length: int) -> dict:
        frames = []
        for crop in crops:
            loc = self.texloc(crop)
            if loc is None:  # bord de flamme : frame vide de la cellule
                loc = self._loc_transparent()
            frames.append({"Sheet": self.sheet, "TexLoc": {"X": loc[0], "Y": loc[1]}})
        return {"Frames": frames, "FrameLength": frame_length}

    def calque_tiles(self, images: list[Image.Image], frame_length: int) -> list[list[dict]]:
        cols = []
        for gx in range(NX):
            col = []
            for gy in range(NY):
                crops = [im.crop((gx * 8, gy * 8, gx * 8 + 8, gy * 8 + 8)) for im in images]
                if all(np.asarray(c)[:, :, 3].max() == 0 for c in crops):
                    col.append(cellule_vide())
                elif len(crops) > 1 and all(
                        np.array_equal(np.asarray(crops[0]), np.asarray(c)) for c in crops[1:]):
                    track = self.track(crops[:1], frame_length)  # FL uniforme (sinon le moteur de rendu lit 1)
                    col.append({"AutoTileset": "", "Associates": [], "Layers": [track],
                                "NeighborCode": -1})
                else:
                    track = self.track(crops, frame_length)
                    col.append({"AutoTileset": "", "Associates": [], "Layers": [track],
                                "NeighborCode": -1})
            cols.append(col)
        return cols


def objets_passage(template: dict, nom: str, collider: dict) -> dict:
    o = copy.deepcopy(template)
    o["EntName"] = nom
    o["Collider"] = dict(collider)
    o["Passable"] = True
    o["triggerType"] = 2
    return o


def construire_runtime(amb: str, sol_frames, blocked, chars,
                       passage_template, portail_template) -> tuple[Path, Path, int]:
    doc = json.loads(TEMPLATE_GROUND.read_text(encoding="utf-8-sig"))
    obj = copy.deepcopy(doc["Object"])
    sheet = f"reverie_couloir_{amb}"
    bank = Banque(sheet)
    frame_length = 9 if len(sol_frames) > 1 else 1  # GIF éditeur : 150 ms/frame
    obj["Layers"] = [
        {"Name": "Sol", "Layer": 0, "Visible": True,
         "Tiles": bank.calque_tiles(sol_frames, frame_length)},
    ]
    obj["obstacles"] = [[{"Tags": int(bool(blocked[gy, gx])),
                          "Bounds": {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}}
                         for gy in range(NY)] for gx in range(NX)]
    portail = copy.deepcopy(portail_template)
    portail["EntName"] = "PortailCouloir"
    portail["ObjectAnim"]["AnimIndex"] = f"PortailCouloir_{amb}"
    portail["ObjectAnim"]["FrameTime"] = 4
    portail["ObjectAnim"]["StartFrame"] = 0
    portail["ObjectAnim"]["EndFrame"] = 0
    portail["Passable"] = False
    portail["Collider"] = dict(PORTAIL_COLLIDER)
    ent = obj["Entities"][0]
    ent["MapChars"] = chars
    ent["GroundObjects"] = [
        portail,
        objets_passage(passage_template, "PassageNord", {"X": 176, "Y": 48, "Width": 32, "Height": 32}),
        objets_passage(passage_template, "PassageSud", {"X": 176, "Y": 640, "Width": 32, "Height": 32}),
    ]
    ent["Markers"] = [{"EntName": "entrance", "Direction": 4, "EntEnabled": True,
                       "EntOrder": 0, "InteractOrder": 0, "triggerType": 0,
                       "Collider": dict(ENTRANCE_COLLIDER)}]
    ent["Spawners"] = []
    obj["AssetName"] = f"reverie_couloir_{amb}"
    obj["Name"] = {"DefaultText": "Couloir de Rêverie",
                   "LocalTexts": {"fr": "Couloir de Rêverie"}}
    obj["Comment"] = (f"Rêverie · souterrains — couloir cuit depuis l'éditeur "
                      f"({amb}), cinématique du portail dialoguée, non testé en jeu")
    out_doc = {"Version": doc.get("Version"), "Object": obj}
    OUT_RT.mkdir(parents=True, exist_ok=True)
    tile_path = OUT_RT / f"{sheet}.tile"
    write_tilesheet(tile_path, bank.cells)
    ground_path = OUT_RT / f"reverie_couloir_{amb}.rsground"
    ground_path.write_bytes(json.dumps(out_doc, ensure_ascii=False,
                                       separators=(",", ":")).encode("utf-8"))
    return ground_path, tile_path, len(bank.cells)


def chars_pnj(pnj: list[dict], template_char: dict) -> tuple[list[dict], dict[str, tuple[int, int]]]:
    chars, pos = [], {}
    noms_vus: dict[str, int] = {}
    for p in pnj:
        nom = p["ent"]
        noms_vus[nom] = noms_vus.get(nom, 0) + 1
        if noms_vus[nom] > 1:
            nom = f"{nom} {noms_vus[nom]}"
        p["ent_unique"] = nom
        c = copy.deepcopy(template_char)
        c["EntName"] = nom
        c["Data"]["BaseForm"]["Species"] = p["espece"]
        x, y = snap8(p["cx"]) - 8, snap8(p["cy"]) - 8
        c["serializationLoc"] = {"X": x, "Y": y}
        c["Direction"] = int(p.get("pdir") or 0)
        c["serializationDir"] = int(p.get("pdir") or 0)
        chars.append(c)
        pos[nom] = (x, y)
    return chars, pos


def lua_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def ecrire_pnj_data(pnj: list[dict], dest: Path) -> None:
    lignes = ["-- Produit par construire_couloir.py — NE PAS ÉDITER À LA MAIN",
              "-- (réproduit à chaque cuisson depuis la disposition de l'éditeur).",
              "-- Textes des dialogues génériques : DIALOGUES_ESPECE du script",
              "-- de cuisson, ou édition directe ici entre deux cuissons.",
              "return {"]
    for p in pnj:
        texte = DIALOGUES_ESPECE.get(p["espece"], DIALOGUE_DEFAUT)
        lignes.append(
            f"  {{ ent = {lua_str(p['ent_unique'])}, espece = {lua_str(p['espece'])}, "
            f"x = {p['x']}, y = {p['y']}, dir = {int(p.get('pdir') or 0)}, "
            f"texte = {lua_str(texte)} }},")
    lignes.append("}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lignes) + "\n", encoding="utf-8")


# -------------------------------------------------------------------- aperçus
def aperçus(meublee_jour, blocked, pnj_pos, pieces_pnj_frames):
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except Exception:
        font = ImageFont.load_default()
    overlay = meublee_jour.copy()
    ov = np.asarray(overlay).copy()
    for gy in range(NY):
        for gx in range(NX):
            if blocked[gy, gx]:
                blk = ov[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8]
                blk[:, :, 0] = (blk[:, :, 0].astype(int) + 200) // 2 + 60
                blk[:, :, 1] = blk[:, :, 1].astype(int) // 3
                blk[:, :, 2] = blk[:, :, 2].astype(int) // 3
    overlay = Image.fromarray(ov, "RGBA")
    dr = ImageDraw.Draw(overlay)
    for nom, (x, y) in pnj_pos.items():
        dr.rectangle([x, y, x + 15, y + 15], outline=(0, 230, 255, 255))
        dr.text((x + 17, y), nom, fill=(0, 230, 255, 255), font=font)
    dr.rectangle([PORTAIL_COLLIDER["X"], PORTAIL_COLLIDER["Y"],
                  PORTAIL_COLLIDER["X"] + PORTAIL_COLLIDER["Width"],
                  PORTAIL_COLLIDER["Y"] + PORTAIL_COLLIDER["Height"]],
                 outline=(255, 235, 0, 255), width=2)
    dr.rectangle([ENTRANCE_COLLIDER["X"], ENTRANCE_COLLIDER["Y"],
                  ENTRANCE_COLLIDER["X"] + 16, ENTRANCE_COLLIDER["Y"] + 16],
                 outline=(0, 255, 120, 255), width=2)
    overlay.save(HERE / "apercu_collisions_couloir.png")
    meublee_jour.save(HERE / "apercu_couloir_jour.png")


# ---------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--disposition", type=Path, default=ED / "disposition_couloir.json")
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--install", action="store_true",
                    help="copier tiles/rsgrounds/.dir/PNJ data dans game/ (PMDO)")
    args = ap.parse_args()
    global OUT_RT, OUT_CAL, OUT_OBJ
    OUT_RT = args.out / "runtime"
    OUT_CAL = OUT_RT / "calques"
    OUT_OBJ = OUT_RT / "objets"

    if not args.disposition.is_file():
        print(f"ERREUR : disposition introuvable : {args.disposition}\n"
              "Clique « Sauvegarder (serveur) » dans l'éditeur couloir (port 8126), "
              "puis relance la cuisson.")
        return 2

    catalogue = {d["id"]: d for d in json.loads((ED / "catalogue.json").read_text(encoding="utf-8"))}
    pieces, pnj, doc_disp = charge_disposition(args.disposition, catalogue)
    print(f"disposition : {len(pieces)} pièces décor, {len(pnj)} PNJ "
          f"(portail éditeur : {doc_disp.get('portal')!r})")

    base_img = Image.open(BASE_DIR / "base_sans_portail_pmdo_adapt256.png").convert("RGBA")  # base postérisée 256 (validée) ; portail : couches NET
    assert base_img.size == (W, H), base_img.size
    blocked = grille_base(base_img)
    empreintes_pieces = {}
    for p in pieces:
        cs = empreintes(p)
        empreintes_pieces[p["id"]] = cs
        for gx, gy in cs:
            blocked[gy, gx] = True

    doc_m = json.loads(TEMPLATE_GROUND.read_text(encoding="utf-8-sig"))
    template_char = doc_m["Object"]["Entities"][0]["MapChars"][0]
    passage_template = doc_m["Object"]["Entities"][0]["GroundObjects"][0]
    doc_d = json.loads(TEMPLATE_DEFILE.read_text(encoding="utf-8-sig"))
    portail_template = next(o for o in doc_d["Object"]["Entities"][0]["GroundObjects"]
                            if o.get("EntName") == "GrilleMarche")
    chars, pnj_pos = chars_pnj(pnj, template_char)
    for p in pnj:  # localisation + empreinte 16x16 des PNJ
        x, y = pnj_pos[p["ent_unique"]]
        p["x"], p["y"] = x, y
        for gx, gy in cells_of(x, y, 16, 16):
            blocked[gy, gx] = True

    # Rectangle du portail LIBRE dans la grille : c'est l'objet
    # PortailCouloir (collider non passable tant qu'il est fermé) qui
    # bloque le passage, pas les Tuiles d'obstacles. Sans cette libération,
    # la grille de base (flood-fill depuis le spawn, poche du portail
    # inatteignable dans l'image de base) marque tout le rectangle bloqué
    # et PassageNord reste intouchable même portail ouvert.
    for gx, gy in cells_of(PORTAIL_COLLIDER["X"], PORTAIL_COLLIDER["Y"],
                           PORTAIL_COLLIDER["Width"], PORTAIL_COLLIDER["Height"]):
        blocked[gy, gx] = False

    n_frames = 1
    for p in pieces:
        n_frames = max(n_frames, len(p["frames"]))
    print(f"frames animées max : {n_frames} ; cellules bloquées : {int(blocked.sum())}/{NX * NY}")

    for d in (OUT_RT, OUT_CAL, OUT_OBJ):
        d.mkdir(parents=True, exist_ok=True)
    infos = {}
    for amb in AMBIANCES:
        sol_frames, tuiles_portail = composer(amb, pieces, n_frames, base_img)
        sol_frames[0].save(OUT_CAL / f"reverie_couloir_{amb}_sol.png")
        tuiles_portail["ferme"].save(OUT_CAL / f"reverie_couloir_{amb}_portail-ferme.png")
        g, t, ntiles = construire_runtime(amb, sol_frames, blocked,
                                          chars, passage_template, portail_template)
        ecrire_portail_dir(amb, tuiles_portail["ferme"], tuiles_portail["ouvert"])
        infos[amb] = (g.name, t.name, ntiles)
        print(f"{amb}: runtime ({ntiles} tuiles uniques) + PortailCouloir_{amb}.dir")
        if amb == "jour":
            meublee = sol_frames[0].copy()
            meublee.alpha_composite(tuiles_portail["ferme"], PORTAIL_RECT)
            for p in pnj:  # aperçu seulement : 1re frame du GIF du PNJ à sa place
                e = catalogue[p["id"]]
                src = e.get("dirs", {}).get(str(p.get("pdir") or 0)) if e.get("dirs") else None
                if isinstance(src, dict):
                    src = src.get("src")
                src = src or e["src"]
                fr = load_frames(ED / src)[0]
                if p["scale"] != 1.0:
                    fr = fr.resize((max(1, round(fr.width * p["scale"])),
                                    max(1, round(fr.height * p["scale"]))), Image.NEAREST)
                meublee.alpha_composite(fr, (p["x"] + 8 - fr.width // 2,
                                                        p["y"] + 8 - fr.height // 2))

    # traçabilité placements + collisions
    items = []
    for p in pieces:
        cs = empreintes_pieces[p["id"]]
        mode = p.get("mode") or "bloc"
        items.append({"id": p["id"], "nom": p["nom"], "x": p["x"], "y": p["y"],
                      "largeur": p["w"], "hauteur": p["h"], "z": p["z"],
                      "calque": "Sol",
                      "collision_cellules": [list(c) for c in cs]})
    for p in pnj:
        items.append({"id": p["id"], "nom": p["ent_unique"], "espece": p["espece"],
                      "x": p["x"], "y": p["y"], "direction_pdir": int(p.get("pdir") or 0),
                      "calque": "MapChars", "collision_cellules": [list(c) for c in cells_of(p["x"], p["y"], 16, 16)]})
    doc_p = {"source": f"Editeur couloir — disposition serveur ({args.disposition.name}), "
                       f"portail affiche : {doc_disp.get('portal')!r} (cuisson : portail fermé "
                       f"au depart, ouverture par la cinématique)",
             "map": {"largeur": W, "hauteur": H, "grille": 8, "spawn": list(SPAWN)},
             "items": items}
    (HERE / "placements_couloir.json").write_text(
        json.dumps(doc_p, ensure_ascii=False, indent=1), encoding="utf-8")
    doc_c = {"format": "grille[row y][col x] : '1' = bloque, '0' = libre (cellule 8 px, 48x84)",
             "largeur": NX, "hauteur": NY,
             "grille": ["".join("1" if blocked[gy, gx] else "0" for gx in range(NX))
                        for gy in range(NY)],
             "derivation": "base opaque : cellules lisses (std luminance < 26) + flood-fill "
                           "depuis le spawn ; surcharges axe central + bande sud libres ; "
                           "rectangle du portail libre dans la grille (bloqué par l'objet "
                           "PortailCouloir tant qu'il est fermé) ; empreintes pièces + PNJ.",
             "pnj": {n: {"x": x, "y": y} for n, (x, y) in pnj_pos.items()},
             "marqueurs": {"entrance": [SPAWN[0] - 8, SPAWN[1] - 8],
                           "portail": [PORTAIL_COLLIDER["X"], PORTAIL_COLLIDER["Y"]]}}
    (HERE / "collisions_couloir.json").write_text(
        json.dumps(doc_c, ensure_ascii=False, indent=1), encoding="utf-8")

    pnj_data_dest = OUT_RT / "couloir_pnj_data.lua"
    ecrire_pnj_data(pnj, pnj_data_dest)
    aperçus(meublee, blocked, pnj_pos, None)
    print("pnj:", pnj_pos)
    print("runtime:", infos)
    print(f"OK : cuisson staging dans {args.out}")

    if args.install:
        def inst(src: Path, dest_dir: Path) -> None:
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / src.name
            if dest.exists():
                shutil.copy(dest, dest.with_name(dest.name + BAK_SUFFIX))
            shutil.copy(src, dest)
            print(f"  installé : {dest.relative_to(ROOT)}")
        for amb in AMBIANCES:
            inst(OUT_RT / f"reverie_couloir_{amb}.tile", GAME_TILE)
            inst(OUT_RT / f"reverie_couloir_{amb}.rsground", GAME_GROUND)
            inst(OUT_OBJ / f"PortailCouloir_{amb}.dir", GAME_OBJECT)
        inst(pnj_data_dest, GAME_SCRIPT)
        print("installation PMDO terminée (scripts de scène déjà en place dans game/)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
