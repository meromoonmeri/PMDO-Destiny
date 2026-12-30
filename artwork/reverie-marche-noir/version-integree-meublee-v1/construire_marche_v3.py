#!/usr/bin/env python3
"""Marché noir v3 — cuisson fidèle à l'APERÇU ÉDITEUR (pixel-exact).

Corrige les trois écarts de la v2 par rapport à ce qui est affiché dans
l'éditeur du Marché noir (index.html) :
1. Teintes : la v2 ré-teintait les pièces natives avec ci.tint() (gains x
   exposition x saturation), alors que l'éditeur affiche ses variantes
   pré-teintées assets/amb/<amb>/ (gains seuls, _teinte_array) et les maps
   canoniques telles quelles. Ici : AUCUNE re-teinte — les fichiers amb/
   et les maps sans-eau de l'éditeur sont cuits tels quels.
2. Positions : la v2 snappait (snap8) les x/y, déplaçant 12 pièces dont
   les brasiers (ex. 353 -> 352). Ici : coordonnées EXACTES de la
   disposition, compositées sur le canevas puis découpées en cellules 8 px.
3. Ordre/calques : reproduction exacte de drawOrder() de l'éditeur
   (layerOf, y+hauteur, z) : calque 0 -> Sol, eau native entre sol et
   objets, calques 1+2 -> Premier plan ENTIERS (pas de bande de stand),
   puis les halos de lumière des brasiers skytemple cuits en fondu écran
   (screen) sur une couche dédiée, positions de addLightFor().

PNJ : inchangés (MapChars du ground installé, positions moteur validées
v1.0.0 ; les poses statiques réduites de l'éditeur ne sont pas des sprites
moteur). Collisions : grille_base() + empreintes aux coordonnées exactes.

Sorties : runtime/ (anciens candidats v2 -> runtime/avant-v2/) puis
installation game/ (.avant-v3-2026-12-30.bak ; le .bak GitHub de la v2,
.avant-moteur-2026-12-30.bak, est préservé). Le candidat « jour » devient
le défaut reverie_marche_noir.rsground.
"""
from __future__ import annotations

import copy
import io
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ED = HERE / "editeur-complet"
OUT_RT = HERE / "runtime"
OLD_GROUND = ROOT / "game/Data/Ground/reverie_marche_noir.rsground"
DISPO = ED / "disposition_validee_8124.json"

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
import construire_integration as ci  # load_frames, grille_base, Banque, cells_of, AMBIANCES
from lib_tiles import write_tilesheet

W, H, NX, NY = ci.W, ci.H, ci.NX, ci.NY
AMBIANCES = ci.AMBIANCES
BAK = ".avant-v3-2026-12-30.bak"


def default_layer(d: dict) -> int:
    """Réplique de defaultLayer() de l'éditeur (index.html)."""
    if d.get("mode") == "sol" or re.search(r"tapis|paillasson", d["id"] + " " + (d.get("name") or ""), re.I):
        return 0
    if d.get("source_dir") and "/BG/" in d["source_dir"]:
        return 0
    if "-over" in d["id"] or "_over_" in d["id"] or d.get("mode") == "overlay":
        return 2
    return 1


def charger_pieces() -> list[dict]:
    catalogue = {d["id"]: d for d in json.loads((ED / "catalogue.json").read_text(encoding="utf-8"))}
    disp = json.loads(DISPO.read_text(encoding="utf-8-sig"))
    pieces = []
    for it in disp["items"]:
        d = catalogue[it["id"]]
        if d.get("type") == "pokemon":
            continue  # PNJ : personnages runtime, MapChars inchangés
        rel = d["src"][len("assets/"):]
        pieces.append({
            "id": it["id"], "rel": rel,
            "x": int(it["x"]), "y": int(it["y"]),  # coordonnées EXACTES (pas de snap)
            "w": int(it.get("largeur") or 0), "h": int(it.get("hauteur") or 0),
            "flip": bool(it.get("retourne")),
            "z": it.get("z", 0), "layer": int((it.get("extra") or {}).get("layer", default_layer(d))
                                              if isinstance(it.get("extra"), dict) else default_layer(d)),
        })
    # ordre EXACT de l'éditeur : (layerOf, y+hauteur, z)
    pieces.sort(key=lambda p: (p["layer"], p["y"] + p["h"], p["z"]))
    return pieces


def frames_piece(p: dict, amb: str) -> list[Image.Image]:
    """Frames de la variante pré-teintée affichée par l'éditeur, telles quelles."""
    fr = ci.load_frames(ED / "assets" / "amb" / amb / p["rel"])
    if (p["w"], p["h"]) != fr[0].size:
        fr = [f.resize((p["w"], p["h"]), Image.NEAREST) for f in fr]
    if p["flip"]:
        fr = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in fr]
    return fr


def composer(amb: str, pieces: list[dict]):
    """(sol, eau, premier, lumieres) — reproduction des canevas de l'éditeur."""
    base = Image.open(ED / "assets" / "maps" / f"reverie_marche_noir_{amb}_sans-eau.png").convert("RGBA")
    assert base.size == (W, H)
    fl_sol = [(p, frames_piece(p, amb)) for p in pieces if p["layer"] == 0]
    fl_prem = [(p, frames_piece(p, amb)) for p in pieces if p["layer"] >= 1]
    n_sol = max([len(f) for _, f in fl_sol], default=1)
    n_prem = max([len(f) for _, f in fl_prem], default=1)
    eau = ci.load_frames(ED / "assets" / "maps" / f"calque_eau_{amb}.gif")

    sol = []
    for i in range(n_sol):
        c = base.copy()
        for p, fr in fl_sol:
            c.alpha_composite(fr[i % len(fr)], (p["x"], p["y"]))
        sol.append(c)
    premier = []
    for i in range(n_prem):
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for p, fr in fl_prem:
            c.alpha_composite(fr[i % len(fr)], (p["x"], p["y"]))
        premier.append(c)

    # Halos des brasiers skytemple : fondu écran (blend=screen de l'éditeur),
    # positions de addLightFor() : cx = x + round(l/2), foot = y + h - 40,
    # lx = cx - 75, ly = foot - 48 (image 150x84). Cuits par frame sur le
    # fond composé complet (sol + eau[i%5] + premier[i]), alpha = alpha du halo
    # (sur fond opaque, screen CSS = aL*screen(F,L) + (1-aL)*F : la tuile
    # alpha-over reproduit alors exactement le fondu écran).
    lum_src = ED / "assets" / "amb" / amb / "mobilier" / "marche-noir" / "lumiere_brasero_skytemple.png"
    lum = np.asarray(Image.open(lum_src).convert("RGBA")).astype(np.float32) / 255.0
    braseros = [p for p in pieces if p["id"].startswith("brasero_") and p["id"].endswith("_skytemple")]
    rects = []
    for p in braseros:
        cx = p["x"] + round(p["w"] / 2)
        foot = p["y"] + p["h"] - 40
        rects.append((cx - 75, foot - 48))
    lumieres = []
    for i in range(n_prem):
        backdrop = sol[i % n_sol].copy()
        backdrop.alpha_composite(eau[i % len(eau)], (0, 0))
        backdrop.alpha_composite(premier[i], (0, 0))
        bd = np.asarray(backdrop).astype(np.float32) / 255.0
        glow = np.zeros((H, W, 4), np.float32)
        lh, lw = lum.shape[:2]
        # Fondu écran CSS complet (Porter-Duff + blend screen), valable aussi
        # sur fond semi-transparent (lits de bassins du fond sans-eau) :
        #   ao = as + ab(1-as)
        #   Co = as(1-ab)Cs + as*ab*B(Cb,Cs) + (1-as)ab*Cb   (prémultiplié)
        #   B(screen) = 1-(1-Cb)(1-Cs)
        # La tuile (Ct = Co/ao, at = ao) redessinée alpha-over sur le même
        # fond par le moteur reproduit alors exactement le fondu écran.
        for (lx, ly) in rects:
            cb = bd[ly:ly + lh, lx:lx + lw, :3]
            ab = bd[ly:ly + lh, lx:lx + lw, 3:4]
            cs = lum[:, :, :3]
            a_s = lum[:, :, 3:4]
            blend = 1.0 - (1.0 - cb) * (1.0 - cs)
            co = a_s * (1.0 - ab) * cs + a_s * ab * blend + (1.0 - a_s) * ab * cb
            ao = a_s + ab * (1.0 - a_s)
            sub = glow[ly:ly + lh, lx:lx + lw]
            assert sub[:, :, 3].max() == 0, "halos superposés non gérés"
            m = lum[:, :, 3] > 0
            sub[m, :3] = np.where(ao[m] > 0, co[m] / np.maximum(ao[m], 1e-6), 0.0)
            sub[m, 3] = ao[m, 0]
            glow[ly:ly + lh, lx:lx + lw] = sub
        lumieres.append(Image.fromarray(np.clip(glow * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGBA"))
    return sol, eau, premier, lumieres


def empreintes(pieces: list[dict]) -> dict[str, list[tuple[int, int]]]:
    out = {}
    for p in pieces:
        if p["id"].endswith("_stand"):
            cs = ci.cells_of(p["x"], p["y"] + p["h"] - 16, p["w"], 16)
        else:
            cs = ci.cells_of(p["x"], p["y"], p["w"], p["h"])
        out[p["id"]] = [(gx, gy) for gx, gy in cs if 0 <= gx < NX and 0 <= gy < NY]
    return out


def calque_tiles_v3(bank: ci.Banque, images: list[Image.Image], frame_length: int):
    """Comme Banque.calque_tiles, mais une frame entièrement transparente
    d'une cellule animée (bord de flamme) reçoit la tuile transparente
    partagée au lieu de faire échouer track()."""
    trans_loc = None

    def loc_of(crop: Image.Image):
        nonlocal trans_loc
        loc = bank.texloc(crop)
        if loc is not None:
            return loc
        if trans_loc is None:
            t = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
            buf = io.BytesIO()
            t.save(buf, format="PNG", optimize=False)
            trans_loc = (len(bank.by_bytes) % 64, len(bank.by_bytes) // 64)
            bank.by_bytes[buf.getvalue()] = trans_loc
            bank.cells[trans_loc] = t
        return trans_loc

    cols = []
    for gx in range(NX):
        col = []
        for gy in range(NY):
            crops = [im.crop((gx * 8, gy * 8, gx * 8 + 8, gy * 8 + 8)) for im in images]
            if all(np.asarray(c)[:, :, 3].max() == 0 for c in crops):
                col.append(ci.cellule_vide())
            else:
                frames = [{"Sheet": bank.sheet, "TexLoc": {"X": loc_of(c)[0], "Y": loc_of(c)[1]}}
                          for c in crops]
                col.append({"Layers": [{"Frames": frames, "FrameLength": frame_length}]})
        cols.append(col)
    return cols


def construire_runtime(amb, sol, eau, premier, lumieres, blocked):
    doc = json.loads(OLD_GROUND.read_text(encoding="utf-8-sig"))
    obj = copy.deepcopy(doc["Object"])
    sheet = f"Destiny_reverie_marche_noir_{amb}"
    bank = ci.Banque(sheet)
    obj["Layers"] = [
        {"Name": "Sol", "Layer": 0, "Visible": True,
         "Tiles": calque_tiles_v3(bank, sol, 9 if len(sol) > 1 else 1)},
        {"Name": "Eau", "Layer": 0, "Visible": True,
         "Tiles": calque_tiles_v3(bank, eau, 9)},
        {"Name": "Premier plan", "Layer": 4, "Visible": True,
         "Tiles": calque_tiles_v3(bank, premier, 9 if len(premier) > 1 else 1)},
        {"Name": "Lumières", "Layer": 5, "Visible": True,
         "Tiles": calque_tiles_v3(bank, lumieres, 9 if len(lumieres) > 1 else 1)},
    ]
    obj["obstacles"] = [[{"Tags": int(bool(blocked[gy, gx])),
                         "Bounds": {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}}
                        for gy in range(NY)] for gx in range(NX)]
    # MapChars : inchangés (template = ground installé)
    obj["AssetName"] = "reverie_marche_noir"
    obj["Comment"] = (f"Rêverie · souterrains — Marché noir cuit depuis l'aperçu éditeur "
                      f"exact (v3, {amb}), rendu moteur vérifié, non testé en jeu")
    out_doc = {"Version": doc.get("Version"), "Object": obj}
    tile_path = OUT_RT / f"{sheet}.tile"
    write_tilesheet(tile_path, bank.cells)
    ground_path = OUT_RT / f"reverie_marche_noir_{amb}.rsground"
    ground_path.write_bytes(json.dumps(out_doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    return ground_path, tile_path, len(bank.cells)


def main() -> None:
    pieces = charger_pieces()
    print(f"disposition : {len(pieces)} pièces décor (PNJ runtime inchangés)")
    # diagnostic animations (frames/durées des variantes jour)
    for p in pieces:
        path = ED / "assets" / "amb" / "jour" / p["rel"]
        im = Image.open(path)
        n = getattr(im, "n_frames", 1)
        if n > 1:
            durs = []
            for i in range(n):
                im.seek(i)
                durs.append(im.info.get("duration", 100))
            print(f"  animé : {p['id']} — {n} frames, durées {durs} ms (couche : {'Sol' if p['layer']==0 else 'Premier'})")
        im.close()
    # La v3 ne recuit que le RENDU : la grille de collisions jouable validée
    # en 1.0.0 (référence 8124 + couloir sud libéré + ancien couloir ouest
    # scellé) est conservée à l'identique. Une dérivation depuis grille_base()
    # bloquait 1441 cellules supplémentaires et rendait la salle impraticable.
    doc_c = json.loads((HERE / "collisions_marche_noir_8124.json").read_text(encoding="utf-8"))
    blocked = np.array([[c == "1" for c in row] for row in doc_c["grille"]])
    blocked[50:56, 40:44] = False
    for gy in (27, 28):
        blocked[gy, 1:11] = True
    blocked[29, 4:11] = True
    assert blocked.shape == (NY, NX)
    print(f"cellules bloquées (grille 1.0.0 inchangée) : {int(blocked.sum())}/{NX * NY}")

    OUT_RT.mkdir(parents=True, exist_ok=True)
    avant = OUT_RT / "avant-v2"
    avant.mkdir(exist_ok=True)
    for amb in AMBIANCES:
        for f in (OUT_RT / f"Destiny_reverie_marche_noir_{amb}.tile",
                  OUT_RT / f"reverie_marche_noir_{amb}.rsground"):
            if f.is_file():
                shutil.copy(f, avant / f.name)
    for amb in AMBIANCES:
        sol, eau, premier, lumieres = composer(amb, pieces)
        g, t, nt = construire_runtime(amb, sol, eau, premier, lumieres, blocked)
        print(f"{amb}: sol×{len(sol)} eau×{len(eau)} premier×{len(premier)} lumières×{len(lumieres)} — {nt} tuiles uniques")

    def inst(src: Path, dst: Path) -> None:
        if dst.exists():
            shutil.copy(dst, dst.with_name(dst.name + BAK))
        shutil.copy(src, dst)
        print(f"  installé : {dst.relative_to(ROOT)}")

    for amb in AMBIANCES:
        inst(OUT_RT / f"Destiny_reverie_marche_noir_{amb}.tile",
             ROOT / "game/Content/Tile" / f"Destiny_reverie_marche_noir_{amb}.tile")
        inst(OUT_RT / f"reverie_marche_noir_{amb}.rsground",
             ROOT / "game/Data/Ground" / f"reverie_marche_noir_{amb}.rsground")
    inst(OUT_RT / "reverie_marche_noir_jour.rsground",
         ROOT / "game/Data/Ground/reverie_marche_noir.rsground")
    print("OK : candidats v3 installés (jour = défaut reverie_marche_noir.rsground)")


if __name__ == "__main__":
    main()
