#!/usr/bin/env python3
"""Aligne la Rive Est de nuit sur la Falaise Promontoire (rive ouest).

La mer et le ciel/nuages reprennent les données animées de la falaise ouest.
Le vieux chemin sableux est remplacé par une copie miroir du sentier gris de
Promontoire, décalée de 8 tuiles vers le pont pour que les deux se raccordent.
Les collisions, marqueurs, objets et autres calques restent ceux de la Rive Est.
"""
from __future__ import annotations

import copy
import io
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import animer_pont_rive_reverie as animation

NOM_EST = "rive_est_reverie_nuit"
NOM_OUEST = "falaise_promontoire_nuit"
LAYER_SEA = "00_Mer_Sharpedo_Animes"
LAYER_TERRAIN_OUEST = "01_Promontoire_Terrain"
LAYER_PATH = "Chemin Promontoire"
MAP_W, MAP_H, TILE = 80, 64, 8
SHIFT_X = 8 * TILE


def reflet_lunaire(image: Image.Image) -> bool:
    """Détecte aussi les reflets diffus sur plusieurs cellules voisines."""
    pixels = list(image.convert("RGBA").getdata())
    blancs = sum(1 for r, g, b, a in pixels if a > 200 and min(r, g, b) > 170)
    return blancs * 100 > len(pixels) * 8


def tuile_mer_sans_second_reflet(lecteur, source, x: int, y: int, frame: int) -> Image.Image:
    """Mirror generic same-row water, not a faint second lunar reflection."""
    sx = MAP_W - 1 - x

    def lire(col: int, index: int) -> Image.Image:
        track = source[col][y].get("Layers") or []
        frames = track[0].get("Frames") or [] if track else []
        tex = frames[min(index, len(frames) - 1)]["TexLoc"]
        img = lecteur.get_tile(int(tex["X"]), int(tex["Y"]))
        if img is None or img.size != (TILE, TILE):
            raise RuntimeError(f"Tuile de mer invalide en {(col, y, index)}")
        return img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    def ratio(image: Image.Image) -> float:
        arr = np.asarray(image.convert("RGBA"))
        return float(np.count_nonzero((arr[:, :, 3] > 200) & (arr[:, :, :3].min(axis=2) > 170))) / (TILE * TILE)

    original = lire(sx, frame)
    if ratio(original) <= 0.03:
        return original

    candidates = []
    for col in range(MAP_W):
        tracks = source[col][y].get("Layers") or []
        frames = tracks[0].get("Frames") or [] if tracks else []
        if not frames:
            continue
        score = max(ratio(lire(col, idx)) for idx in range(len(frames)))
        if score <= 0.03:
            candidates.append((abs(col - sx), score, col))
    if not candidates:
        raise RuntimeError(f"Aucune eau générique sans reflet sur la rangée {y}")
    col = min(candidates)[2]
    return lire(col, frame)


def extraire_sentier(renderer, promontoire: dict) -> Image.Image:
    """Découpe le sentier gris principal du terrain ouest, sans son herbe."""
    ref = copy.deepcopy(promontoire)
    terrain = next(layer for layer in ref["Layers"] if layer["Name"] == LAYER_TERRAIN_OUEST)
    ref["Layers"] = [terrain]
    ref["Background"] = {"BGAnim": {"AnimIndex": "", "Alpha": 255}}
    ref["Decorations"] = []
    image = animation.rendre(renderer, ref).convert("RGBA")
    pixels = np.asarray(image)
    r, g, b, alpha = (pixels[:, :, i] for i in range(4))
    saturation = np.maximum.reduce((r, g, b)).astype(np.int16) - np.minimum.reduce((r, g, b)).astype(np.int16)
    yy, xx = np.indices((MAP_H * TILE, MAP_W * TILE))
    # Le sentier est la longue zone grise sur l'herbe; limiter le masque écarte
    # les rochers et petites marques isolées du reste de la falaise.
    raw = ((alpha > 0) & (saturation < 18) & (r > 35) & (r < 160)
           & (g > 35) & (g < 160) & (b > 35) & (b < 160)
           & (xx < 395) & (yy > 230) & (yy < 322)).astype(np.uint8) * 255
    closed = np.asarray(Image.fromarray(raw).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))) > 0

    # Choisir le plus grand raccordé de pixels neutres (le sentier continu).
    visited = np.zeros(closed.shape, dtype=np.bool_)
    best: list[tuple[int, int]] = []
    for sy in range(230, 322):
        for sx in range(395):
            if not closed[sy, sx] or visited[sy, sx]:
                continue
            queue = deque([(sx, sy)])
            visited[sy, sx] = True
            component: list[tuple[int, int]] = []
            while queue:
                x, y = queue.popleft()
                component.append((x, y))
                for ny in range(max(230, y - 1), min(322, y + 2)):
                    for nx in range(max(0, x - 1), min(395, x + 2)):
                        if closed[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            queue.append((nx, ny))
            if len(component) > len(best):
                best = component
    if len(best) < 8000:
        raise RuntimeError(f"Sentier de Promontoire non reconnu ({len(best)} pixels)")

    mask = np.zeros(closed.shape, dtype=np.bool_)
    for x, y in best:
        mask[y, x] = True
    rgba = pixels.copy()
    rgba[:, :, 3] = np.where(mask, alpha, 0).astype(np.uint8)
    path = Image.fromarray(rgba).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    canvas = Image.new("RGBA", (MAP_W * TILE, MAP_H * TILE), (0, 0, 0, 0))
    canvas.alpha_composite(path, (-SHIFT_X, 0))
    return canvas


def layer_chemin(image: Image.Image, nom_planche: str, ajout) -> dict:
    tiles: list[list[dict]] = []
    for x in range(MAP_W):
        column = []
        for y in range(MAP_H):
            crop = image.crop((x * TILE, y * TILE, (x + 1) * TILE, (y + 1) * TILE))
            if crop.getchannel("A").getbbox() is None:
                column.append({"Layers": []})
                continue
            tx, ty = ajout.texloc(crop)
            column.append({"Layers": [{
                "Frames": [{"Sheet": nom_planche, "TexLoc": {"X": tx, "Y": ty}}],
                "FrameLength": 60,
            }]})
        tiles.append(column)
    return {"Name": LAYER_PATH, "Layer": 0, "Visible": True, "Tiles": tiles}


def refs_planche(layer: dict, sheet: str) -> set[tuple[int, int]]:
    out = set()
    for column in layer["Tiles"]:
        for cell in column:
            for sub in cell.get("Layers") or []:
                for frame in sub.get("Frames") or []:
                    if frame.get("Sheet") == sheet:
                        loc = frame["TexLoc"]
                        out.add((int(loc["X"]), int(loc["Y"])))
    return out


def appliquer() -> tuple[int, int]:
    pm, renderer = animation.charger_renderer()
    # La sélection originale à 25 % laissait subsister une bande blanche
    # pourtant visible, car le reflet se répartit sur plusieurs tuiles.
    animation.est_reflet_dense = reflet_lunaire
    animation.tuile_donor = tuile_mer_sans_second_reflet
    plan = animation.preparer("nuit", renderer, pm)
    doc = animation.charger(NOM_EST)
    obj = doc["Object"]
    prom = animation.charger(NOM_OUEST)
    layers = {layer["Name"]: layer for layer in obj["Layers"]}
    if LAYER_SEA not in layers or LAYER_PATH not in layers or "Terrain" not in layers:
        raise RuntimeError("La Rive Est de nuit n'a pas les calques attendus")

    sheet = plan["sheet_rive"]
    sheet_path = ROOT / "game/Content/Tile" / f"{sheet}.tile"
    tile_size, original_entries = animation.lire_banque(sheet_path.read_bytes())
    if tile_size != TILE:
        raise RuntimeError(f"Taille de tuile inattendue: {tile_size}")
    ajout = animation.AjoutTuiles(plan["entrees_rive"])

    # Réindexer uniquement les nouveaux pixels de mer réellement référencés,
    # en conservant les entrées originales et en évitant les tuiles de terrain
    # intermédiaires non utilisées par ce correctif.
    plan_entries = {(x, y): png for x, y, png in plan["entrees_rive"]}
    sea = copy.deepcopy(plan["doc_rive"]["Object"]["Layers"][0])
    for column in sea["Tiles"]:
        for cell in column:
            for sub in cell.get("Layers") or []:
                for frame in sub.get("Frames") or []:
                    if frame.get("Sheet") != sheet:
                        continue
                    old = frame["TexLoc"]
                    png = plan_entries[(int(old["X"]), int(old["Y"]))]
                    tile = Image.open(io.BytesIO(png)).convert("RGBA")
                    tx, ty = ajout.texloc(tile)
                    frame["TexLoc"] = {"X": tx, "Y": ty}

    path_image = extraire_sentier(renderer, prom["Object"])
    road = layer_chemin(path_image, sheet, ajout)
    background = copy.deepcopy(prom["Object"]["Background"])
    obj["Background"] = background
    obj["Layers"] = [
        sea,
        layers["Terrain"],
        road,
        layers.get("Pont Avant-plan", {"Name": "Pont Avant-plan", "Layer": 0, "Visible": True,
                                        "Tiles": [[{"Layers": []} for _ in range(MAP_H)] for _ in range(MAP_W)]}),
    ]

    # Garder dans la planche uniquement ses entrées originales et les nouvelles
    # tuiles réellement appelées par la mer ou le sentier.
    refs = refs_planche(sea, sheet) | refs_planche(road, sheet)
    original_pos = {(x, y) for x, y, _ in original_entries}
    kept_new = [entry for entry in ajout.entrees if (entry[0], entry[1]) in refs and (entry[0], entry[1]) not in original_pos]
    final_entries = list(original_entries) + kept_new
    animation.ecrire_banque(sheet_path, tile_size, final_entries)
    ground_path = ROOT / "game/Data/Ground" / f"{NOM_EST}.rsground"
    ground_path.write_bytes(json.dumps(doc, ensure_ascii=False).encode("utf-8"))
    return len(refs), len(kept_new)


def main() -> int:
    refs, added = appliquer()
    print(f"Rive Est nuit corrigée : chemin miroir de Promontoire, mer 12×8 et fond animé identiques; {refs} tuiles référencées, {added} ajoutées.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
