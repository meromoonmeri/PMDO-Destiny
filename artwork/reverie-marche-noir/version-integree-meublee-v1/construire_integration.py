#!/usr/bin/env python3
"""Marché noir — intégration v1 du mobilier sur les maps VALIDÉES FINALES.

Entrées (jamais modifiées) :
- maps vides validées : ../version-validee-ambiances-vides/ambiances/
  (4 ambiances 672x448, géométries strictement identiques, eau APNG 5x180 ms)
- placements : layout PRÉ-CHARGÉ de l'éditeur (const DEFAULT_LAYOUT dans
  editeur/index.html), issu de elements/positions.json du dépôt Destiny 0.9.9.
  AUCUN placements_marche_noir.json d'auteur n'est présent dans le dépôt
  (export localStorage non versionné) : ce repli est signalé dans la note.
- ground runtime existant : game/Data/Ground/reverie_marche_noir.rsground
  (template des entités/marqueurs/passages ; le fichier runtime n'est PAS
  écrasé — les candidats sont écrits dans runtime/ du présent dossier).

Sorties (nouveau dossier version-integree-meublee-v1/) :
- placements_marche_noir.json (format d'export de l'éditeur + collisions)
- collisions_marche_noir.json (grille 84x56 dérivée de la géométrie validée)
- ambiances/ : 4 maps meublées + 4 versions eau animée (APNG)
- runtime/calques/ : sol / eau animée / premier plan par ambiance
- runtime/*.rsground + *.tile : candidats runtime (1 par ambiance,
  même AssetName, mêmes collisions — à installer après validation en jeu)
- runtime/reverie_marche_noir/init.lua : script candidat (coordonnées des
  marchands alignées sur les comptoirs, textes/noms/passages inchangés)
- apercu_comparatif.png, apercu_collisions.png

Aucun rendu produit n'est inventé ici : les géométries sont celles des maps
validées ; seules les teintes d'ambiance de ../source/appliquer_ambiances_eau.py
sont appliquées aux pièces de mobilier, comme l'éditeur le fait pour ses
aperçus (filtres AMBIANCES repris à l'identique).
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
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VALIDE = HERE.parent / "version-validee-ambiances-vides"
AMB_DIR = VALIDE / "ambiances"
EDITEUR = VALIDE / "editeur"
OUT_AMB = HERE / "ambiances"
OUT_RT = HERE / "runtime"
OUT_CAL = OUT_RT / "calques"
OLD_GROUND = ROOT / "game/Data/Ground/reverie_marche_noir.rsground"
OLD_TILE = ROOT / "game/Content/Tile/Destiny_reverie_marche_noir.tile"
OLD_INIT = ROOT / "game/Data/Script/destiny/ground/reverie_marche_noir/init.lua"
SCENE = ROOT / "game/Data/Script/destiny/souterrain_scene.lua"

sys.path.insert(0, str(ROOT / "tools"))
from lib_tiles import write_tilesheet  # noqa: E402

W, H, NX, NY = 672, 448, 84, 56
AMBIANCES = ["jour", "aube", "crepuscule", "nuit"]

# Filtres repris de ../version-validee-ambiances-vides/source/appliquer_ambiances_eau.py
AMBIANCE_FILTERS = {
    "jour": ((1.05, 1.02, 0.98), 1.04, 1.02),
    "aube": ((1.07, 0.89, 0.96), 1.02, 1.07),
    "crepuscule": ((1.10, 0.85, 0.69), 0.95, 1.06),
    "nuit": ((0.52, 0.62, 0.94), 0.78, 1.05),
}


def snap8(v: int) -> int:
    """Magnétisme grille 8 px de l'éditeur (arrondi au multiple le plus proche)."""
    return int((int(v) + 4) // 8 * 8)


def tint(im: Image.Image, amb: str) -> Image.Image:
    """Teinte d'ambiance appliquée aux meubles (même formule que les maps)."""
    mult, expo, sat = AMBIANCE_FILTERS[amb]
    a = np.asarray(im).astype(np.float32)
    rgb = a[:, :, :3] * np.array(mult, np.float32)[None, None, :] * expo
    lum = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2])[..., None]
    rgb = np.clip(lum + (rgb - lum) * sat, 0, 255)
    alpha = a[:, :, 3]
    rgb[alpha == 0] = 0
    return Image.fromarray(np.dstack([rgb.astype(np.uint8), alpha.astype(np.uint8)]), "RGBA")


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
            for gy in range(y // 8, (y + h - 1) // 8 + 1)]


# ---------------------------------------------------------------- placements
def placements_source() -> list[dict]:
    """Layout pré-chargé de l'éditeur (repli signalé : pas d'export auteur)."""
    html = (EDITEUR / "index.html").read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_LAYOUT=\[(.*?)\];", html, re.S)
    assert m, "DEFAULT_LAYOUT introuvable dans editeur/index.html"
    raw = re.findall(r'\["([^"]+)",(\d+),(\d+)\]', m.group(1))
    catalogue = {d["id"]: d for d in json.loads((EDITEUR / "catalogue.json").read_text(encoding="utf-8"))}
    pieces = []
    for z, (pid, x, y) in enumerate(raw, start=1):
        x, y = int(x), int(y)
        d = catalogue[pid]
        pieces.append({
            "id": pid, "nom": d["name"], "section": d["section"],
            "fichier": d["src"].replace("assets/mobilier/", ""),
            "fichier_source": "artwork/reverie-marche-noir/version-validee-ambiances-vides/editeur/" + d["src"],
            "x_source": x, "y_source": y, "x": snap8(x), "y": snap8(y),
            "largeur": d["w"], "hauteur": d["h"], "retourne": False, "z": z,
        })
    return pieces


def footprints(pieces: list[dict]) -> dict[str, list[tuple[int, int]]]:
    """Empreintes au sol par pièce indépendante (une entrée du JSON = un objet).

    - stand (buste du marchand sur la roche) : bande de contact basse (16 px)
    - caisse / comptoir : boîte opaque complète (meuble posé au sol)
    """
    out = {}
    for p in pieces:
        if p["id"].endswith("_stand"):
            cs = cells_of(p["x"], p["y"] + p["hauteur"] - 16, p["largeur"], 16)
        else:
            cs = cells_of(p["x"], p["y"], p["largeur"], p["hauteur"])
        out[p["id"]] = cs
    return out


# ---------------------------------------------------------------- collisions
def grille_base() -> np.ndarray:
    """Grille bloqué/libre dérivée de la géométrie validée (ambiance jour).

    Règle par cellule de 8 px : libre si alpha présent, pas d'eau, texture de
    sol lisse (écart-type de luminance < 10) assez lumineuse (>= 55), et
    atteignable depuis le centre par flood-fill 4-connexe. Le reste est bloqué.
    Surcharge documentée : le couloir d'entrée ouest (colonnes 1-6, rangées
    27-28) est forcé libre — sol visible entre les deux lobes rocheux, dont le
    gravier du seuil dépasse le seuil de texture (sinon le passage ouest
    Passage0 serait inaccessible bien que dessiné).
    """
    im = Image.open(AMB_DIR / "reverie_marche_noir_jour.png").convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    alpha, rgb = a[:, :, 3], a[:, :, :3]
    # les 4 ambiances partagent la même géométrie (alpha identique en les 4)
    for amb in AMBIANCES:
        other = np.asarray(Image.open(AMB_DIR / f"reverie_marche_noir_{amb}.png").convert("RGBA"))[:, :, 3]
        assert np.array_equal(other, alpha.astype(np.uint8)), amb
    cand = np.zeros((NY, NX), bool)
    for gy in range(NY):
        for gx in range(NX):
            cell = rgb[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8]
            al = alpha[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8]
            m = al > 128
            if m.mean() < 0.5:
                continue
            pix = cell[m]
            lum = pix.mean(axis=1)
            water = ((pix[:, 2] > pix[:, 0] + 22) & (pix[:, 2] >= pix[:, 1] - 8) & (pix[:, 0] < 165)).mean()
            if water >= 0.34:
                continue
            if lum.std() < 10 and lum.mean() >= 55:
                cand[gy, gx] = True
    seen = np.zeros_like(cand)
    assert cand[28, 42], "cellule centrale censée être du sol"
    q = deque([(28, 42)])
    seen[28, 42] = True
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= nx < NX and 0 <= ny < NY and cand[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    blocked = ~seen
    for gx in range(1, 7):
        for gy in (27, 28):
            blocked[gy, gx] = False
    return blocked


MARCHANDS = {"Ectoplasma": "ectoplasma_comptoir", "Corboss": "corboss_comptoir", "Mimiqui": "mimiqui_comptoir"}


def positions_pnj(blocked: np.ndarray, pieces: list[dict], empreintes: dict) -> dict[str, tuple[int, int]]:
    """Positions finales des 13 PNJ (noms inchangés).

    Les marchands sont alignés derrière LEUR comptoir de l'éditeur : bas de
    leur boîte 16x48 exactement sur la face avant des cellules du comptoir
    (même règle que le runtime actuel, validée par tools/tests/test_marche_noir.py),
    centrés sur le comptoir. Miaouss est aligné sur la grille 8 px (494,230 ->
    496,232) pour rester joignable dans le modèle de dialogue à 1 px.
    Tous les autres PNJ conservent leurs coordonnées runtime.
    """
    doc = json.loads(OLD_GROUND.read_text(encoding="utf-8-sig"))
    chars = doc["Object"]["Entities"][0]["MapChars"]
    npc = {c["EntName"]: (c["serializationLoc"]["X"], c["serializationLoc"]["Y"]) for c in chars}
    by_id = {p["id"]: p for p in pieces}
    for name, pid in MARCHANDS.items():
        p = by_id[pid]
        front = (max(gy for _, gy in empreintes[pid]) + 1) * 8
        nx, ny = snap8(p["x"] + p["largeur"] // 2 - 8), front - 48
        npc[name] = (nx, ny)
        for gx, gy in cells_of(nx, ny, 16, 48):
            blocked[gy, gx] = True
    npc["Miaouss"] = (496, 232)
    return npc


# ------------------------------------------------------------------- images
def composer(amb: str, pieces: list[dict]):
    """Retourne (meublée, frames animées,:sol, eau_frames, premier) pour une ambiance."""
    base_frames = load_frames(AMB_DIR / f"reverie_marche_noir_{amb}_eau-animee.png")
    assert len(base_frames) == 5
    calque = load_frames(AMB_DIR / "calque_eau_anime.png")
    assert len(calque) == 5
    water_mask = np.asarray(calque[0])[:, :, 3] > 0
    for f in calque:
        assert np.array_equal(np.asarray(f)[:, :, 3] > 0, water_mask)

    # meubles teintés, dans l'ordre z des placements
    meubles = []
    for p in pieces:
        im = Image.open(VALIDE / "editeur" / p["fichier_source"].split("/editeur/")[1]).convert("RGBA")
        meubles.append((p, tint(im, amb)))

    def applique(canvas: Image.Image, selection: list[str] | None = None) -> Image.Image:
        out = canvas.copy()
        for p, tim in meubles:
            if selection is not None and p["id"] not in selection:
                continue
            out.alpha_composite(tim, (p["x"], p["y"]))
        return out

    sol = applique(base_frames[0])
    meublees_animees = [applique(f) for f in base_frames]
    # calque eau teinté de l'ambiance (pixels des frames animées validées, masque inchangé)
    eau_frames = []
    for f in base_frames:
        fr = np.zeros((H, W, 4), np.uint8)
        arr = np.asarray(f)
        fr[water_mask] = arr[water_mask]
        eau_frames.append(Image.fromarray(fr, "RGBA"))
    # premier plan : bande basse (16 px) de chaque comptoir, comme le runtime actuel
    premier = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for p, tim in meubles:
        if p["id"].endswith("_comptoir"):
            bande = tim.crop((0, p["hauteur"] - 16, p["largeur"], p["hauteur"]))
            premier.alpha_composite(bande, (p["x"], p["y"] + p["hauteur"] - 16))
    return meublees_animees[0], meublees_animees, sol, eau_frames, premier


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

    def track(self, crops: list[Image.Image], frame_length: int) -> dict:
        frames = []
        for crop in crops:
            loc = self.texloc(crop)
            assert loc is not None
            frames.append({"Sheet": self.sheet, "TexLoc": {"X": loc[0], "Y": loc[1]}})
        return {"Frames": frames, "FrameLength": frame_length}

    def calque_tiles(self, images: list[Image.Image], frame_length: int) -> list[list[dict]]:
        cols = []
        for gx in range(NX):
            col = []
            for gy in range(NY):
                crops = [im.crop((gx * 8, gy * 8, gx * 8 + 8, gy * 8 + 8)) for im in images]
                if np.asarray(crops[0])[:, :, 3].max() == 0 and all(
                        np.asarray(c)[:, :, 3].max() == 0 for c in crops):
                    col.append(cellule_vide())
                else:
                    track = self.track(crops, frame_length)
                    col.append({"AutoTileset": "", "Associates": [], "Layers": [track], "NeighborCode": -1})
            cols.append(col)
        return cols


def construire_runtime(amb: str, sol, eau_frames, premier, blocked, npc):
    doc = json.loads(OLD_GROUND.read_text(encoding="utf-8-sig"))
    obj = copy.deepcopy(doc["Object"])
    sheet = f"Destiny_reverie_marche_noir_{amb}"
    bank = Banque(sheet)
    obj["Layers"] = [
        {"Name": "Sol", "Layer": 0, "Visible": True, "Tiles": bank.calque_tiles([sol], 1)},
        {"Name": "Eau", "Layer": 0, "Visible": True, "Tiles": bank.calque_tiles(eau_frames, 11)},
        {"Name": "Premier plan", "Layer": 4, "Visible": True,
         "Tiles": bank.calque_tiles([premier], 1)},
    ]
    obj["obstacles"] = [[{"Tags": int(bool(blocked[gy, gx])),
                          "Bounds": {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}}
                         for gy in range(NY)] for gx in range(NX)]
    for c in obj["Entities"][0]["MapChars"]:
        x, y = npc[c["EntName"]]
        c["serializationLoc"] = {"X": x, "Y": y}
    obj["Comment"] = f"Rêverie · souterrains — candidat intégré v1 ({amb}), non testé en jeu"
    out_doc = {"Version": doc.get("Version"), "Object": obj}
    tile_path = OUT_RT / f"{sheet}.tile"
    write_tilesheet(tile_path, bank.cells)
    ground_path = OUT_RT / f"reverie_marche_noir_{amb}.rsground"
    ground_path.write_bytes(json.dumps(out_doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    return ground_path, tile_path, len(bank.cells)


def init_candidat(npc) -> Path:
    txt = OLD_INIT.read_text(encoding="utf-8-sig")
    old = json.loads(OLD_GROUND.read_text(encoding="utf-8-sig"))["Object"]["Entities"][0]["MapChars"]
    coords_old = {c["EntName"]: (c["serializationLoc"]["X"], c["serializationLoc"]["Y"]) for c in old}
    for name in ("Ectoplasma", "Corboss", "Mimiqui", "Miaouss"):
        ox, oy = coords_old[name]
        nx, ny = npc[name]
        motif = rf"{ox},\s*{oy},\s*{ox},\s*{oy}"
        assert len(re.findall(motif, txt)) == 1, (name, motif)
        txt = re.sub(motif, f"{nx},{ny},{nx},{ny}", txt)
    dest = OUT_RT / "reverie_marche_noir" / "init.lua"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(txt, encoding="utf-8")
    return dest


# -------------------------------------------------------------------- aperçus
def damier(w: int, h: int, s: int = 16) -> Image.Image:
    base = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    px = np.asarray(base).copy()
    yy, xx = np.mgrid[0:h, 0:w]
    px[((xx // s) + (yy // s)) % 2 == 1] = (205, 205, 205, 255)
    return Image.fromarray(px, "RGBA")


def aperçus(meublee_jour, blocked, npc):
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except Exception:
        font = ImageFont.load_default()
    # ancienne map : rendu moteur du ground runtime actuel (non modifié)
    import render_ground_moteur as moteur
    ancienne, err = moteur.rendu(moteur.prepare(moteur.charge("reverie_marche_noir")), 0)
    assert err == 0
    sol_vide = Image.open(AMB_DIR / "reverie_marche_noir_jour.png").convert("RGBA")

    def panneau(img, label):
        p = Image.new("RGBA", (W, H + 30), (25, 25, 25, 255))
        p.alpha_composite(damier(W, H), (0, 30))
        p.alpha_composite(img, (0, 30))
        ImageDraw.Draw(p).text((12, 5), label, fill=(255, 255, 255, 255), font=font)
        return p

    # collisions sur la meublée : bloqué (rouge), PNJ (cyan), marqueurs, couloir cinématique
    overlay = meublee_jour.copy()
    ov = np.asarray(overlay).copy()
    for gy in range(NY):
        for gx in range(NX):
            if blocked[gy, gx]:
                blk = ov[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8]
                blk[:, :, 0] = (blk[:, :, 0].astype(int) + 200) // 2 + 60
                blk[:, :, 1] = (blk[:, :, 1].astype(int)) // 3
                blk[:, :, 2] = (blk[:, :, 2].astype(int)) // 3
    overlay = Image.fromarray(ov, "RGBA")
    dr = ImageDraw.Draw(overlay)
    for name, (x, y) in npc.items():
        h = 48 if name in MARCHANDS else 16
        dr.rectangle([x, y, x + 15, y + h - 1], outline=(0, 230, 255, 255))
        dr.text((x + 17, y), name, fill=(0, 230, 255, 255))
    dr.rectangle([56, 216, 71, 231], outline=(255, 235, 0, 255), width=2)
    dr.rectangle([328, 384, 343, 399], outline=(255, 235, 0, 255), width=2)
    dr.rectangle([8, 192, 31, 255], outline=(0, 255, 120, 255), width=2)
    dr.rectangle([304, 408, 367, 431], outline=(0, 255, 120, 255), width=2)
    for yy in (208, 216):
        dr.line([(56, yy + 8), (288, yy + 8)], fill=(255, 0, 255, 255), width=2)
    overlay.save(HERE / "apercu_collisions.png")

    sheet = Image.new("RGBA", (W * 2, (H + 30) * 2), (25, 25, 25, 255))
    sheet.alpha_composite(panneau(ancienne, "ANCIENNE MAP (runtime actuel)"), (0, 0))
    sheet.alpha_composite(panneau(meublee_jour, "NOUVELLE MAP MEUBLEE (jour, integree v1)"), (W, 0))
    sheet.alpha_composite(panneau(sol_vide, "REFERENCE SOL VALIDE VIDE (jour)"), (0, H + 30))
    sheet.alpha_composite(panneau(overlay, "COLLISIONS + PNJ + MARQUEURS (jour)"), (W, H + 30))
    sheet.save(HERE / "apercu_comparatif.png")


# ----------------------------------------------------------------------- main
def main() -> None:
    for d in (OUT_AMB, OUT_RT, OUT_CAL):
        d.mkdir(parents=True, exist_ok=True)
    pieces = placements_source()
    empreintes = footprints(pieces)
    blocked = grille_base()
    for pid, cs in empreintes.items():
        for gx, gy in cs:
            blocked[gy, gx] = True
    npc = positions_pnj(blocked, pieces, empreintes)

    # placements_marche_noir.json (format d'export de l'éditeur + extension intégration)
    items = []
    for p in pieces:
        cs = empreintes[p["id"]]
        item = {k: p[k] for k in ("nom", "fichier", "section", "x", "y", "largeur", "hauteur", "retourne", "z")}
        item["id"] = p["id"]
        item["fichier_source"] = p["fichier_source"]
        item["x_source_positions_json"] = p["x_source"]
        item["y_source_positions_json"] = p["y_source"]
        item["calque"] = ("Premier plan (bande basse)" if p["id"].endswith("_comptoir")
                          else "Sol")
        item["collision"] = {
            "cellules": [list(c) for c in cs],
            "x_px": [min(c[0] for c in cs) * 8, (max(c[0] for c in cs) + 1) * 8],
            "y_px": [min(c[1] for c in cs) * 8, (max(c[1] for c in cs) + 1) * 8],
        }
        items.append(item)
    doc_p = {
        "source": "Editeur Marche noir — layout PRE-CHARGE (DEFAULT_LAYOUT, positions.json Destiny 0.9.9), "
                  "repli faute d'export auteur dans le depot (voir NOTE_INTEGRATION.md). "
                  "Coordonnees natives coin haut-gauche, grille 8 px (x_source bruts conserves).",
        "map": {"largeur": W, "hauteur": H, "grille": 8, "ambiance": "commune-aux-4 (memes placements)"},
        "items": items,
    }
    (HERE / "placements_marche_noir.json").write_text(json.dumps(doc_p, ensure_ascii=False, indent=1), encoding="utf-8")

    # collisions_marche_noir.json
    doc_c = {
        "format": "grille[row y][col x] : '1' = bloque, '0' = libre (cellule 8 px, 84x56)",
        "largeur": NX, "hauteur": NY,
        "grille": ["".join("1" if blocked[gy, gx] else "0" for gx in range(NX)) for gy in range(NY)],
        "derivation": "geometrie validee (jour) : alpha + eau + texture sol lisse + flood-fill centre ; "
                      "empreintes meubles ; boites des marchands ; surcharge couloir d'entree ouest "
                      "(cols 1-6, rangees 27-28 forcees libres, sol visible entre les lobes).",
        "pnj": {n: {"x": x, "y": y, "boite_h": 48 if n in MARCHANDS else 16} for n, (x, y) in npc.items()},
        "marqueurs": {"entrance": [56, 216], "retour": [328, 384]},
        "passages": {"Passage0": [8, 192, 24, 64], "Passage1": [304, 408, 64, 24]},
    }
    (HERE / "collisions_marche_noir.json").write_text(json.dumps(doc_c, ensure_ascii=False, indent=1), encoding="utf-8")

    infos = {}
    for amb in AMBIANCES:
        meublee, animees, sol, eau_frames, premier = composer(amb, pieces)
        meublee.save(OUT_AMB / f"reverie_marche_noir_{amb}_meublee.png")
        animees[0].save(OUT_AMB / f"reverie_marche_noir_{amb}_meublee_eau-animee.png",
                        save_all=True, append_images=animees[1:], duration=180, loop=0, disposal=0)
        sol.save(OUT_CAL / f"reverie_marche_noir_{amb}_sol.png")
        premier.save(OUT_CAL / f"reverie_marche_noir_{amb}_premier-plan.png")
        eau_frames[0].save(OUT_CAL / f"reverie_marche_noir_{amb}_eau-animee.png",
                           save_all=True, append_images=eau_frames[1:], duration=180, loop=0, disposal=0)
        g, t, ntiles = construire_runtime(amb, sol, eau_frames, premier, blocked, npc)
        infos[amb] = (g.name, t.name, ntiles)
        print(f"{amb}: meublee + animee + calques + runtime ({ntiles} tuiles uniques)")

    init_candidat(npc)
    aperçus(Image.open(OUT_AMB / "reverie_marche_noir_jour_meublee.png").convert("RGBA"), blocked, npc)
    print("placements:", len(pieces), "cellules bloquees:", int(blocked.sum()), "/", NX * NY)
    print("pnj:", npc)
    print("runtime:", infos)
    print("OK : integration construite dans", HERE)


if __name__ == "__main__":
    main()
