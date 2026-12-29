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

Aucun rendu généré n'est inventé ici : les géométries sont celles des maps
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
OUT_AMB = HERE / "ambiances_8124"
OUT_RT = HERE / "runtime_8124"
EDITEUR124 = HERE / "editeur-complet"
DISPO124 = EDITEUR124 / "disposition_validee_8124.json"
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
def placements_source():
    """Pièces cuites + surcharges PNJ depuis disposition_validee_8124.json (éditeur complet).

    Les pièces pokemon_* (extra.npc) ne sont PAS cuites : ce sont les PNJ, positionnés
    comme MapChars (surcharge des coordonnées runtime, marchands réalignés ensuite).
    Coordonnées de la disposition conservées telles quelles (validées dans l'éditeur ;
    l'alignement brasero/dalle/lumière reste exact)."""
    dispo = json.loads(DISPO124.read_text(encoding="utf-8"))
    catalogue = {d["id"]: d for d in json.loads((EDITEUR124 / "catalogue.json").read_text(encoding="utf-8"))}
    pieces, npc_over = [], {}
    for p in sorted(dispo["items"], key=lambda i: i.get("z", 0)):
        if p["id"].startswith("pokemon_"):
            ex = p.get("extra") or {}
            if ex.get("npc"):
                npc_over[ex["npc"]] = (p["x"], p["y"], ex.get("dir", 0))
            continue
        c = catalogue[p["id"]]
        pieces.append({
            "uid": len(pieces), "id": p["id"], "nom": c["name"], "section": c["section"],
            "fichier": p["fichier"], "fichier_source": p["fichier"],
            "mode": c.get("mode"), "col": c.get("col"),
            "x_source": p["x"], "y_source": p["y"], "x": p["x"], "y": p["y"],
            "largeur": p["largeur"], "hauteur": p["hauteur"],
            "retourne": bool(p.get("retourne")), "z": p.get("z", 0),
        })
    return pieces, npc_over


def footprints(pieces: list[dict]) -> dict[int, list[tuple[int, int]]]:
    """Empreintes au sol (clé = uid de pièce, les ids peuvent se répéter).

    - stand : bande basse 16 px ; comptoir/caisse : boîte complète ;
    - brasero : seule la base (rect catalogue col, retourné si la pièce l'est) ;
    - dalles (mode sol) et lumières : aucune cellule (marchables / pure lumière)."""
    out = {}
    for p in pieces:
        if p["id"].endswith("_stand"):
            cs = cells_of(p["x"], p["y"] + p["hauteur"] - 16, p["largeur"], 16)
        elif p["mode"] == "sol" or p["id"].startswith("lumiere_"):
            cs = []
        elif p["id"].startswith("brasero_") and p.get("col"):
            col = p["col"]
            cx = (p["largeur"] - col["x"] - col["w"]) if p["retourne"] else col["x"]
            cs = cells_of(p["x"] + cx, p["y"] + col["y"], col["w"], col["h"])
        else:
            cs = cells_of(p["x"], p["y"], p["largeur"], p["hauteur"])
        out[p["uid"]] = cs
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


def positions_pnj(blocked: np.ndarray, pieces: list[dict], empreintes: dict, npc_over: dict):
    """Positions finales des 13 PNJ (noms inchangés) pour l'intégration 8124.

    Base = coordonnées du runtime actuel ; surcharges = positions validées dans
    l'éditeur 8124 (pokemon_*, extra.npc), arrondies grille 8 px — sauf marchands,
    réalignés derrière leur comptoir de la disposition (règle v1 : bas de la boîte
    16x48 sur la face avant des cellules du comptoir), et Miaouss (496,232)."""
    doc = json.loads(OLD_GROUND.read_text(encoding="utf-8-sig"))
    chars = doc["Object"]["Entities"][0]["MapChars"]
    npc = {c["EntName"]: (c["serializationLoc"]["X"], c["serializationLoc"]["Y"]) for c in chars}
    for name, (x, y, _d) in npc_over.items():
        if name in npc and name not in MARCHANDS and name != "Miaouss":
            npc[name] = (snap8(x), snap8(y))
    by_id = {}
    for p in pieces:
        by_id.setdefault(p["id"], p)
    for name, pid in MARCHANDS.items():
        p = by_id[pid]
        front = (max(gy for _, gy in empreintes[p["uid"]]) + 1) * 8
        nx, ny = snap8(p["x"] + p["largeur"] // 2 - 8), front - 48
        npc[name] = (nx, ny)
        for gx, gy in cells_of(nx, ny, 16, 48):
            blocked[gy, gx] = True
    npc["Miaouss"] = (496, 232)
    return npc


# ------------------------------------------------------------------- images
BASSIN_FORCE = {"jour": 0.38, "aube": 0.58, "crepuscule": 0.82, "nuit": 1.0}


def _flip(im: Image.Image, flip: bool) -> Image.Image:
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def _screen(canvas: Image.Image, src: Image.Image, x: int, y: int, force: float) -> None:
    """Blend écran du bassin de lumière dans le sol (cuite par ambiance)."""
    dst = np.asarray(canvas).astype(float)
    s = np.asarray(src).astype(float)
    h, w = s.shape[:2]
    y0, y1 = max(0, y), min(dst.shape[0], y + h)
    x0, x1 = max(0, x), min(dst.shape[1], x + w)
    if y1 <= y0 or x1 <= x0:
        return
    sub = s[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (sub[:, :, 3:4] / 255.0) * force
    d = dst[y0:y1, x0:x1, :3] / 255.0
    scr = 1 - (1 - d) * (1 - (sub[:, :, :3] / 255.0))
    dst[y0:y1, x0:x1, :3] = np.clip((d * (1 - a) + scr * a) * 255.0, 0, 255)
    canvas.paste(Image.fromarray(dst.astype(np.uint8), "RGBA"), (0, 0))


def composer(amb: str, pieces: list[dict]):
    """Sol (meubles cuits + lumières screen) / eau animée / premier plan animé (brasiers)."""
    base_frames = load_frames(AMB_DIR / f"reverie_marche_noir_{amb}_eau-animee.png")
    assert len(base_frames) == 5
    calque = load_frames(AMB_DIR / "calque_eau_anime.png")
    assert len(calque) == 5
    water_mask = np.asarray(calque[0])[:, :, 3] > 0
    for f in calque:
        assert np.array_equal(np.asarray(f)[:, :, 3] > 0, water_mask)

    meubles, braseros, lumieres = [], [], []
    for p in pieces:
        path = EDITEUR124 / p["fichier"]
        if p["id"].startswith("brasero_"):
            frames = [_flip(tint(f, amb), p["retourne"]) for f in load_frames(path)]
            braseros.append((p, frames))
        elif p["id"].startswith("lumiere_"):
            lumieres.append((p, _flip(tint(Image.open(path).convert("RGBA"), amb), p["retourne"])))
        else:
            im = _flip(tint(Image.open(path).convert("RGBA"), amb), p["retourne"])
            meubles.append((p, im))

    def applique(canvas: Image.Image) -> Image.Image:
        out = canvas.copy()
        for p, tim in meubles:
            out.alpha_composite(tim, (p["x"], p["y"]))
        return out

    sol = applique(base_frames[0])
    for p, tim in lumieres:
        _screen(sol, tim, p["x"], p["y"], BASSIN_FORCE[amb])
    meublees_animees = []
    for f in base_frames:
        fr = applique(f)
        for p, tim in lumieres:
            _screen(fr, tim, p["x"], p["y"], BASSIN_FORCE[amb])
        meublees_animees.append(fr)
    eau_frames = []
    for f in base_frames:
        fr = np.zeros((H, W, 4), np.uint8)
        arr = np.asarray(f)
        fr[water_mask] = arr[water_mask]
        eau_frames.append(Image.fromarray(fr, "RGBA"))
    n_frames = max([len(fr) for _, fr in braseros], default=1)
    premier_frames = []
    for i in range(n_frames):
        premier = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for p, tim in meubles:
            if p["id"].endswith("_comptoir"):
                bande = tim.crop((0, p["hauteur"] - 16, p["largeur"], p["hauteur"]))
                premier.alpha_composite(bande, (p["x"], p["y"] + p["hauteur"] - 16))
        for p, frames in braseros:
            premier.alpha_composite(frames[i % len(frames)], (p["x"], p["y"]))
        premier_frames.append(premier)
    meublee = sol.copy()
    meublee.alpha_composite(premier_frames[0])
    return meublee, meublees_animees, sol, eau_frames, premier_frames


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

    def texloc_force(self, crop: Image.Image):
        """TexLoc même pour une case transparente (frame sans flamme sur la case)."""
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
            loc = self.texloc_force(crop)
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


def construire_runtime(amb: str, sol, eau_frames, premier_frames, blocked, npc, npc_dirs=None):
    doc = json.loads(OLD_GROUND.read_text(encoding="utf-8-sig"))
    obj = copy.deepcopy(doc["Object"])
    sheet = f"Destiny_reverie_marche_noir_{amb}"
    bank = Banque(sheet)
    obj["Layers"] = [
        {"Name": "Sol", "Layer": 0, "Visible": True, "Tiles": bank.calque_tiles([sol], 1)},
        {"Name": "Eau", "Layer": 0, "Visible": True, "Tiles": bank.calque_tiles(eau_frames, 11)},
        {"Name": "Premier plan", "Layer": 4, "Visible": True,
         "Tiles": bank.calque_tiles(premier_frames, 3 if len(premier_frames) > 1 else 1)},
    ]
    obj["obstacles"] = [[{"Tags": int(bool(blocked[gy, gx])),
                          "Bounds": {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}}
                         for gy in range(NY)] for gx in range(NX)]
    for c in obj["Entities"][0]["MapChars"]:
        x, y = npc[c["EntName"]]
        c["serializationLoc"] = {"X": x, "Y": y}
        if npc_dirs and c["EntName"] in npc_dirs:
            c["Direction"] = npc_dirs[c["EntName"]]
            c["serializationDir"] = npc_dirs[c["EntName"]]
    obj["Comment"] = f"Rêverie · souterrains — candidat intégré 8124 ({amb}) : disposition validée de l'éditeur complet 8124 (meubles, dalles, brasiers animés, lumières cuites, PNJ repositionnés), non testé en jeu"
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
    # 8124 : TOUTES les positions du script candidat suivent le ground candidat
    # (disposition : non-marchands surchargés, marchands réalignés, Miaouss forcé).
    for name in coords_old:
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
    overlay.save(HERE / "apercu_collisions_8124.png")

    sheet = Image.new("RGBA", (W * 2, (H + 30) * 2), (25, 25, 25, 255))
    sheet.alpha_composite(panneau(ancienne, "ANCIENNE MAP (runtime actuel)"), (0, 0))
    sheet.alpha_composite(panneau(meublee_jour, "NOUVELLE MAP MEUBLEE (jour, integree 8124)"), (W, 0))
    sheet.alpha_composite(panneau(sol_vide, "REFERENCE SOL VALIDE VIDE (jour)"), (0, H + 30))
    sheet.alpha_composite(panneau(overlay, "COLLISIONS + PNJ + MARQUEURS (jour)"), (W, H + 30))
    sheet.save(HERE / "apercu_comparatif_8124.png")


# ----------------------------------------------------------------------- main
def main() -> None:
    for d in (OUT_AMB, OUT_RT, OUT_CAL):
        d.mkdir(parents=True, exist_ok=True)
    pieces, npc_over = placements_source()
    empreintes = footprints(pieces)
    blocked = grille_base()
    for cs in empreintes.values():
        for gx, gy in cs:
            blocked[gy, gx] = True
    npc = positions_pnj(blocked, pieces, empreintes, npc_over)
    npc_dirs = {n: d for n, (_x, _y, d) in npc_over.items()}

    # placements_marche_noir.json (format d'export de l'éditeur + extension intégration)
    items = []
    for p in pieces:
        cs = empreintes[p["uid"]]
        item = {k: p[k] for k in ("nom", "fichier", "section", "x", "y", "largeur", "hauteur", "retourne", "z")}
        item["id"] = p["id"]
        item["fichier_source"] = p["fichier_source"]
        item["x_source_positions_json"] = p["x_source"]
        item["y_source_positions_json"] = p["y_source"]
        item["calque"] = ("Premier plan (bande basse)" if p["id"].endswith("_comptoir")
                          else "Premier plan (brasiers animés)" if p["id"].startswith("brasero_")
                          else "Sol (lumière cuite screen)" if p["id"].startswith("lumiere_")
                          else "Sol")
        item["collision"] = {
            "cellules": [list(c) for c in cs],
            "x_px": ([min(c[0] for c in cs) * 8, (max(c[0] for c in cs) + 1) * 8] if cs else None),
            "y_px": ([min(c[1] for c in cs) * 8, (max(c[1] for c in cs) + 1) * 8] if cs else None),
        }
        items.append(item)
    doc_p = {
        "source": "Editeur complet 8124 — disposition VALIDEE (disposition_validee_8124.json) prise telle quelle : "
                  "meubles/dalles cuits au sol, brasiers animes au premier plan, lumieres cuites en screen, "
                  "PNJ positionnes (extra.npc) — voir construire_integration_8124.py.",
        "map": {"largeur": W, "hauteur": H, "grille": 8, "ambiance": "commune-aux-4 (memes placements)"},
        "items": items,
    }
    (HERE / "placements_marche_noir_8124.json").write_text(json.dumps(doc_p, ensure_ascii=False, indent=1), encoding="utf-8")

    # collisions_marche_noir.json
    doc_c = {
        "format": "grille[row y][col x] : '1' = bloque, '0' = libre (cellule 8 px, 84x56)",
        "largeur": NX, "hauteur": NY,
        "grille": ["".join("1" if blocked[gy, gx] else "0" for gx in range(NX)) for gy in range(NY)],
        "derivation": "geometrie validee (jour) : alpha + eau + texture sol lisse + flood-fill centre ; "
                      "empreintes 8124 (stands bande basse, comptoirs/caisses pleines, bases de brasiers, "
                      "dalles et lumieres libres) ; boites des marchands ; surcharge couloir d'entree ouest "
                      "(cols 1-6, rangees 27-28 forcees libres, sol visible entre les lobes).",
        "pnj": {n: {"x": x, "y": y, "boite_h": 48 if n in MARCHANDS else 16} for n, (x, y) in npc.items()},
        "marqueurs": {"entrance": [56, 216], "retour": [328, 384]},
        "passages": {"Passage0": [8, 192, 24, 64], "Passage1": [304, 408, 64, 24]},
    }
    (HERE / "collisions_marche_noir_8124.json").write_text(json.dumps(doc_c, ensure_ascii=False, indent=1), encoding="utf-8")

    infos = {}
    for amb in AMBIANCES:
        meublee, animees, sol, eau_frames, premier_frames = composer(amb, pieces)
        meublee.save(OUT_AMB / f"reverie_marche_noir_{amb}_meublee.png")
        # Aperçu APNG : eau animée + premier plan figé frame 0 (le runtime anime
        # les deux calques indépendamment : eau 5x180 ms, brasiers 4x50 ms).
        apercu_frames = []
        for fr in animees:
            ap = fr.copy(); ap.alpha_composite(premier_frames[0]); apercu_frames.append(ap)
        apercu_frames[0].save(OUT_AMB / f"reverie_marche_noir_{amb}_meublee_eau-animee.png",
                              save_all=True, append_images=apercu_frames[1:], duration=180, loop=0, disposal=0)
        sol.save(OUT_CAL / f"reverie_marche_noir_{amb}_sol.png")
        premier_frames[0].save(OUT_CAL / f"reverie_marche_noir_{amb}_premier-plan.png")
        if len(premier_frames) > 1:
            premier_frames[0].save(OUT_CAL / f"reverie_marche_noir_{amb}_premier-plan-anime.png",
                                   save_all=True, append_images=premier_frames[1:], duration=50, loop=0, disposal=0)
        eau_frames[0].save(OUT_CAL / f"reverie_marche_noir_{amb}_eau-animee.png",
                           save_all=True, append_images=eau_frames[1:], duration=180, loop=0, disposal=0)
        g, t, ntiles = construire_runtime(amb, sol, eau_frames, premier_frames, blocked, npc, npc_dirs)
        infos[amb] = (g.name, t.name, ntiles)
        print(f"{amb}: meublee + animee + calques + runtime ({ntiles} tuiles uniques)")

    init_candidat(npc)
    aperçus(Image.open(OUT_AMB / "reverie_marche_noir_jour_meublee.png").convert("RGBA"), blocked, npc)
    print("placements:", len(pieces), "cellules bloquees:", int(blocked.sum()), "/", NX * NY)
    print("pnj:", npc)
    print("runtime:", infos)
    print("OK : integration 8124 construite dans", HERE)


if __name__ == "__main__":
    main()
