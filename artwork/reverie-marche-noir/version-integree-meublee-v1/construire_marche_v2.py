#!/usr/bin/env python3
"""Marché noir v2 — cuisson depuis la disposition EXACTE de l'éditeur
(disposition_validee_8124.json), animations de flammes multi-frames.

Remplace les candidats v1 (cuits depuis l'ancien DEFAULT_LAYOUT) pour que
le rendu moteur soit pixel-identique à l'aperçu éditeur (hors sprites
PNJ, qui sont des personnages animés en jeu). Même chaîne que
construire_integration.py : filtres d'ambiance canoniques, calques
Sol/Eau/Premier plan, banques .tile 8px, collisions de la géométrie
validée + empreintes de la disposition.

Sorties : runtime/ (candidats, anciens sauvegardés dans runtime/avant-dispo/)
puis installation game/ : banques + grounds par ambiance, et le candidat
« jour » comme reverie_marche_noir.rsground par défaut (original GitHub
sauvegardé en .avant-moteur-2026-12-30.bak).
"""
from __future__ import annotations

import copy
import io
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ED = HERE / "editeur-complet"
VALIDE = HERE.parent / "version-validee-ambiances-vides"
AMB_DIR = VALIDE / "ambiances"
OUT_RT = HERE / "runtime"
OLD_GROUND = ROOT / "game/Data/Ground/reverie_marche_noir.rsground"
DISPO = ED / "disposition_validee_8124.json"

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
import construire_integration as ci  # tint, load_frames, grille_base, Banque, AMBIANCES
from lib_tiles import write_tilesheet

W, H, NX, NY = ci.W, ci.H, ci.NX, ci.NY
FLAME_OFFSETS = {"haut_gauche": 0, "haut_droit": 2, "bas_gauche": 4, "bas_droit": 3}
BAK = ".avant-moteur-2026-12-30.bak"


def pieces_depuis_disposition() -> list[dict]:
    catalogue = {d["id"]: d for d in json.loads((ED / "catalogue.json").read_text(encoding="utf-8"))}
    disp = json.loads(DISPO.read_text(encoding="utf-8"))
    pieces = []
    for it in disp["items"]:
        e = catalogue.get(it["id"])
        if e is None or e.get("type") == "pokemon":
            continue  # PNJ : personnages runtime, positions inchangées (cf. main)
        frames = ci.load_frames(ED / e["src"])
        lw, lh = int(it.get("largeur") or frames[0].width), int(it.get("hauteur") or frames[0].height)
        if (lw, lh) != frames[0].size:
            frames = [f.resize((lw, lh), Image.NEAREST) for f in frames]
        if it.get("retourne"):
            frames = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in frames]
        off = 0
        for mot, val in FLAME_OFFSETS.items():
            if mot in it["id"]:
                off = val
                break
        pieces.append({"id": it["id"], "x": ci.snap8(int(it["x"])), "y": ci.snap8(int(it["y"])),
                       "largeur": lw, "hauteur": lh, "z": it.get("z", 0),
                       "frames": frames, "offset": off})
    pieces.sort(key=lambda p: p["z"])
    return pieces


def empreintes_v2(pieces: list[dict]) -> dict[str, list[tuple[int, int]]]:
    out = {}
    for p in pieces:
        if p["id"].endswith("_stand"):
            cs = ci.cells_of(p["x"], p["y"] + p["hauteur"] - 16, p["largeur"], 16)
        else:
            cs = ci.cells_of(p["x"], p["y"], p["largeur"], p["hauteur"])
        out[p["id"]] = [(gx, gy) for gx, gy in cs if 0 <= gx < NX and 0 <= gy < NY]
    return out


def composer_v2(amb: str, pieces: list[dict], n_frames: int):
    """(sol_frames, eau_frames, premier_frames) — eau natif v1, flammes animées."""
    base_frames = ci.load_frames(AMB_DIR / f"reverie_marche_noir_{amb}_eau-animee.png")
    calque = ci.load_frames(AMB_DIR / "calque_eau_anime.png")
    water_mask = np.asarray(calque[0])[:, :, 3] > 0
    sol = []
    premier = [Image.new("RGBA", (W, H), (0, 0, 0, 0)) for _ in range(n_frames)]
    for i in range(n_frames):
        canvas = base_frames[0].copy()
        sol.append(canvas)
    for p in pieces:
        frames = [ci.tint(f, amb) for f in p["frames"]]
        nf = len(frames)
        phase = p["offset"] % nf if nf > 1 else 0
        bande = p["id"].endswith("_stand") or p["id"].endswith("_comptoir")
        for i in range(n_frames):
            fr = frames[(i + phase) % nf]
            sol[i].alpha_composite(fr, (p["x"], p["y"]))
            if bande:
                b = fr.crop((0, p["hauteur"] - 16, p["largeur"], p["hauteur"]))
                premier[i].alpha_composite(b, (p["x"], p["y"] + p["hauteur"] - 16))
    eau_frames = []
    for f in base_frames:
        fr = np.zeros((H, W, 4), np.uint8)
        arr = np.asarray(f)
        fr[water_mask] = arr[water_mask]
        eau_frames.append(Image.fromarray(fr, "RGBA"))
    return sol, eau_frames, premier


def construire_runtime_v2(amb, sol_frames, eau_frames, premier_frames, blocked, npc):
    # template : le ground Marché actuel (même structure attendue)
    doc = json.loads(OLD_GROUND.read_text(encoding="utf-8-sig"))
    obj = copy.deepcopy(doc["Object"])
    sheet = f"Destiny_reverie_marche_noir_{amb}"
    bank = ci.Banque(sheet)
    obj["Layers"] = [
        {"Name": "Sol", "Layer": 0, "Visible": True,
         "Tiles": bank.calque_tiles(sol_frames, 9 if len(sol_frames) > 1 else 1)},
        {"Name": "Eau", "Layer": 0, "Visible": True,
         "Tiles": bank.calque_tiles(eau_frames, 11)},
        {"Name": "Premier plan", "Layer": 4, "Visible": True,
         "Tiles": bank.calque_tiles(premier_frames, 9 if len(premier_frames) > 1 else 1)},
    ]
    obj["obstacles"] = [[{"Tags": int(bool(blocked[gy, gx])),
                          "Bounds": {"X": gx * 8, "Y": gy * 8, "Width": 8, "Height": 8}}
                         for gy in range(NY)] for gx in range(NX)]
    for c in obj["Entities"][0]["MapChars"]:
        x, y = npc[c["EntName"]]
        c["serializationLoc"] = {"X": x, "Y": y}
    obj["AssetName"] = "reverie_marche_noir"
    obj["Comment"] = (f"Rêverie · souterrains — Marché noir cuit depuis la disposition "
                      f"éditeur exacte (v2, {amb}), rendu moteur vérifié, non testé en jeu")
    out_doc = {"Version": doc.get("Version"), "Object": obj}
    tile_path = OUT_RT / f"{sheet}.tile"
    write_tilesheet(tile_path, bank.cells)
    ground_path = OUT_RT / f"reverie_marche_noir_{amb}.rsground"
    ground_path.write_bytes(json.dumps(out_doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    return ground_path, tile_path, len(bank.cells)


def main() -> None:
    pieces = pieces_depuis_disposition()
    print(f"disposition : {len(pieces)} pièces décor (PNJ runtime inchangés)")
    empreintes = empreintes_v2(pieces)
    blocked = ci.grille_base()
    for cs in empreintes.values():
        for gx, gy in cs:
            blocked[gy, gx] = True
    doc_old = json.loads(OLD_GROUND.read_text(encoding="utf-8-sig"))
    npc = {c["EntName"]: (c["serializationLoc"]["X"], c["serializationLoc"]["Y"])
           for c in doc_old["Object"]["Entities"][0]["MapChars"]}
    n_frames = max(1, max(len(p["frames"]) for p in pieces))
    print(f"frames animées : {n_frames} ; cellules bloquées : {int(blocked.sum())}/{NX * NY}")

    OUT_RT.mkdir(parents=True, exist_ok=True)
    avant = OUT_RT / "avant-dispo"
    avant.mkdir(exist_ok=True)
    for amb in ci.AMBIANCES:
        for f in (OUT_RT / f"Destiny_reverie_marche_noir_{amb}.tile",
                  OUT_RT / f"reverie_marche_noir_{amb}.rsground"):
            if f.is_file():
                shutil.copy(f, avant / f.name)
    for amb in ci.AMBIANCES:
        sol, eau, premier = composer_v2(amb, pieces, n_frames)
        g, t, nt = construire_runtime_v2(amb, sol, eau, premier, blocked, npc)
        print(f"{amb}: {nt} tuiles uniques")

    def inst(src: Path, dst: Path) -> None:
        if dst.exists():
            shutil.copy(dst, dst.with_name(dst.name + BAK))
        shutil.copy(src, dst)
        print(f"  installé : {dst.relative_to(ROOT)}")

    for amb in ci.AMBIANCES:
        inst(OUT_RT / f"Destiny_reverie_marche_noir_{amb}.tile",
             ROOT / "game/Content/Tile" / f"Destiny_reverie_marche_noir_{amb}.tile")
        inst(OUT_RT / f"reverie_marche_noir_{amb}.rsground",
             ROOT / "game/Data/Ground" / f"reverie_marche_noir_{amb}.rsground")
    inst(OUT_RT / "reverie_marche_noir_jour.rsground",
         ROOT / "game/Data/Ground/reverie_marche_noir.rsground")
    print("OK : candidats v2 installés (jour = défaut reverie_marche_noir.rsground)")


if __name__ == "__main__":
    main()
