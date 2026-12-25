#!/usr/bin/env python3
"""Aligne la Rive Est de nuit sur la Falaise Promontoire (rive ouest).

Le ciel/les nuages et la mer sont inversés horizontalement pour la côte est :
la lune et son reflet restent ensemble au-dessus de la mer. Le sentier gris et
les pixels de roche sont repris de la falaise ouest; les données de jeu
(collisions, objets, marqueurs et sorties) restent inchangées.
"""
from __future__ import annotations

import copy
import io
import json
import struct
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import animer_pont_rive_reverie as animation
import render_ground_moteur as runtime

NOM_EST = "rive_est_reverie_nuit"
NOM_OUEST = "falaise_promontoire_nuit"
LAYER_SEA = "00_Mer_Sharpedo_Animes"
LAYER_TERRAIN_OUEST = "01_Promontoire_Terrain"
LAYER_TERRAIN_EST = "Terrain"
LAYER_PATH = "Chemin Promontoire"
LAYER_ROCK = "Rochers Promontoire"
MAP_W, MAP_H, TILE = 80, 64, 8

SKY_ASSETS = {
    "FALAISE_PROMONTOIRE_NUIT_CIEL": "FALAISE_PROMONTOIRE_NUIT_CIEL_RIVE_EST",
    "FALAISE_PROMONTOIRE_NUIT_ETOILES": "FALAISE_PROMONTOIRE_NUIT_ETOILES_RIVE_EST",
    "FALAISE_PROMONTOIRE_NUIT_NUAGES_HORIZON": "FALAISE_PROMONTOIRE_NUIT_NUAGES_HORIZON_RIVE_EST",
}


def image_terrain(renderer, promontoire: dict) -> Image.Image:
    obj = copy.deepcopy(promontoire)
    terrain = next(layer for layer in obj["Layers"] if layer["Name"] == LAYER_TERRAIN_OUEST)
    obj["Layers"] = [terrain]
    obj["Background"] = {"BGAnim": {"AnimIndex": "", "Alpha": 255}}
    obj["Decorations"] = []
    return animation.rendre(renderer, obj).convert("RGBA")


def composante_sentier(image: Image.Image) -> Image.Image:
    pixels = np.asarray(image)
    r, g, b, alpha = (pixels[:, :, i] for i in range(4))
    saturation = np.maximum.reduce((r, g, b)).astype(np.int16) - np.minimum.reduce((r, g, b)).astype(np.int16)
    yy, xx = np.indices((MAP_H * TILE, MAP_W * TILE))
    raw = ((alpha > 0) & (saturation < 18) & (r > 35) & (r < 160)
           & (g > 35) & (g < 160) & (b > 35) & (b < 160)
           & (xx < 395) & (yy > 230) & (yy < 322)).astype(np.uint8) * 255
    closed = np.asarray(Image.fromarray(raw).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))) > 0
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
    flipped = Image.fromarray(rgba).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    # Le décalage de 64 px fait coïncider la bouche du sentier avec le pont est.
    canvas = Image.new("RGBA", (MAP_W * TILE, MAP_H * TILE), (0, 0, 0, 0))
    canvas.alpha_composite(flipped, (-64, 0))
    return canvas


def couche_roche(image: Image.Image) -> Image.Image:
    """Prend les pixels de paroi rocheuse ouest, en excluant herbe et sentier."""
    rgba = np.asarray(image).copy()
    r, g, b, alpha = (rgba[:, :, i] for i in range(4))
    yy, _xx = np.indices((MAP_H * TILE, MAP_W * TILE))
    # La roche de Promontoire est peu saturée et se trouve sous la ligne de sol;
    # l'herbe (plus verte) et le chemin sont donc laissés à la carte est.
    mask = ((alpha > 0) & (yy >= 315)
            & ((g.astype(np.int16) - b.astype(np.int16)) < 36)
            & ((r.astype(np.int16) - b.astype(np.int16)) < 52))
    rgba[:, :, 3] = np.where(mask, alpha, 0).astype(np.uint8)
    return Image.fromarray(rgba).transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def layer_from_image(image: Image.Image, name: str, sheet: str, ajout) -> dict:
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
                "Frames": [{"Sheet": sheet, "TexLoc": {"X": tx, "Y": ty}}],
                "FrameLength": 60,
            }]})
        tiles.append(column)
    return {"Name": name, "Layer": 0, "Visible": True, "Tiles": tiles}


def make_mirrored_bg(source_name: str, target_name: str) -> None:
    """Flip every frame in a .dir animation atlas without changing its layout."""
    src = ROOT / "game/Content/BG" / f"{source_name}.dir"
    dst = ROOT / "game/Content/BG" / f"{target_name}.dir"
    raw = src.read_bytes()
    png_len = struct.unpack_from("<q", raw, 0)[0]
    atlas = Image.open(io.BytesIO(raw[8:8 + png_len])).convert("RGBA")
    frame_w, frame_h, rotation, frames = struct.unpack_from("<iiii", raw, 8 + png_len)
    cols = max(1, atlas.width // frame_w)
    mirrored = Image.new("RGBA", atlas.size, (0, 0, 0, 0))
    for i in range(frames):
        x, y = (i % cols) * frame_w, (i // cols) * frame_h
        frame = atlas.crop((x, y, x + frame_w, y + frame_h)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        mirrored.alpha_composite(frame, (x, y))
    buf = io.BytesIO()
    mirrored.save(buf, format="PNG", optimize=False)
    png = buf.getvalue()
    dst.write_bytes(struct.pack("<q", len(png)) + png + raw[8 + png_len:])


def image_blanc_ratio(image: Image.Image) -> float:
    arr = np.asarray(image.convert("RGBA"))
    return float(np.count_nonzero((arr[:, :, 3] > 200) & (arr[:, :, :3].min(axis=2) > 170))) / (TILE * TILE)


def sea_cell_image(lecteur, cell: dict, added, sheet: str, flip: bool = True) -> dict:
    result = copy.deepcopy(cell)
    for sub in result.get("Layers") or []:
        frames = []
        for frame in sub.get("Frames") or []:
            loc = frame["TexLoc"]
            tile = lecteur.get_tile(int(loc["X"]), int(loc["Y"]))
            if tile is None or tile.size != (TILE, TILE):
                raise RuntimeError(f"Tuile de mer manquante: {loc}")
            if flip:
                tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            tx, ty = added.texloc(tile)
            frames.append({"Sheet": sheet, "TexLoc": {"X": tx, "Y": ty}})
        sub["Frames"] = frames
    return result


def mirrored_sea(prom: dict, east_layers: dict, sheet: str, added, reader) -> dict:
    west = next(layer for layer in prom["Layers"] if layer["Name"] == LAYER_SEA)
    east_old = east_layers[LAYER_SEA]
    src = west["Tiles"]
    existing = east_old["Tiles"]
    active = set()
    for x in range(MAP_W):
        for y in range(MAP_H):
            if existing[x][y].get("Layers"):
                active.add((x, y))
            if src[MAP_W - 1 - x][y].get("Layers"):
                active.add((x, y))

    # Choose stable wave strips from the same row, never a lunar-reflection tile.
    safe_cache: dict[int, int] = {}
    def safe_column(y: int, preferred: int) -> int:
        if y in safe_cache:
            return safe_cache[y]
        options = []
        for sx in range(MAP_W):
            tracks = src[sx][y].get("Layers") or []
            if not tracks:
                continue
            track = tracks[0]
            frames = track.get("Frames") or []
            if not frames:
                continue
            ratios = []
            for frame in frames:
                loc = frame["TexLoc"]
                tile = reader.get_tile(int(loc["X"]), int(loc["Y"]))
                ratios.append(1.0 if tile is None else image_blanc_ratio(tile))
            score = max(ratios)
            options.append((score, abs(sx - preferred), sx))
        if not options:
            raise RuntimeError(f"Aucune tuile de mer sur la rangée {y}")
        safe = [option for option in options if option[0] <= 0.03]
        safe_cache[y] = min(safe or options)[2]
        return safe_cache[y]

    tiles = []
    for x in range(MAP_W):
        column = []
        for y in range(MAP_H):
            source_x = MAP_W - 1 - x
            if src[source_x][y].get("Layers"):
                cell = sea_cell_image(reader, src[source_x][y], added, sheet, True)
            elif (x, y) in active:
                generic_x = safe_column(y, source_x)
                cell = sea_cell_image(reader, src[generic_x][y], added, sheet, True)
            else:
                cell = {"Layers": []}
            column.append(cell)
        tiles.append(column)
    return {"Name": west["Name"], "Layer": west["Layer"], "Visible": west["Visible"], "Tiles": tiles}


def apply_background(east_obj: dict, west_obj: dict) -> dict:
    bg = copy.deepcopy(west_obj["Background"])
    for entry in bg.get("Layers") or []:
        layer = entry["BG"]
        old_name = layer["BGAnim"]["AnimIndex"]
        if old_name in SKY_ASSETS:
            layer["BGAnim"]["AnimIndex"] = SKY_ASSETS[old_name]
        movement = layer.get("BGMovement") or {}
        if "NUAGES_HORIZON" in old_name:
            movement["X"] = -movement.get("X", 0)
            layer["BGMovement"] = movement
    return bg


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


def appliquer() -> tuple[int, int, int]:
    pm, renderer = animation.charger_renderer()
    prom = animation.charger(NOM_OUEST)["Object"]
    east_doc = animation.charger(NOM_EST)
    east = east_doc["Object"]
    east_layers = {layer["Name"]: layer for layer in east["Layers"]}
    if LAYER_SEA not in east_layers or LAYER_TERRAIN_EST not in east_layers:
        raise RuntimeError("Calques mer/terrain absents de la Rive Est de nuit")
    sheet = "Destiny_rive_est_reverie_nuit"
    sheet_path = ROOT / "game/Content/Tile" / f"{sheet}.tile"
    tile_size, old_entries = animation.lire_banque(sheet_path.read_bytes())
    if tile_size != TILE:
        raise RuntimeError(f"Taille de tuile inattendue: {tile_size}")
    added = animation.AjoutTuiles(old_entries)
    reader = pm.SheetReader(ROOT / "game/Content/Tile" / "Destiny_Promontoire_Nuit.tile")

    sea = mirrored_sea(prom, east_layers, sheet, added, reader)
    source_terrain = image_terrain(renderer, prom)
    road_image = composante_sentier(source_terrain)
    rock_image = couche_roche(source_terrain)
    road = layer_from_image(road_image, LAYER_PATH, sheet, added)
    rock = layer_from_image(rock_image, LAYER_ROCK, sheet, added)
    front = east_layers.get("Pont Avant-plan", {"Name": "Pont Avant-plan", "Layer": 0,
              "Visible": True, "Tiles": [[{"Layers": []} for _ in range(MAP_H)] for _ in range(MAP_W)]})

    for source, target in SKY_ASSETS.items():
        make_mirrored_bg(source, target)
    east["Background"] = apply_background(east, prom)
    east["Layers"] = [sea, east_layers[LAYER_TERRAIN_EST], rock, road, front]

    refs = refs_planche(sea, sheet) | refs_planche(rock, sheet) | refs_planche(road, sheet)
    old_pos = {(x, y) for x, y, _ in old_entries}
    new_entries = [entry for entry in added.entrees
                   if (entry[0], entry[1]) in refs and (entry[0], entry[1]) not in old_pos]
    animation.ecrire_banque(sheet_path, tile_size, list(old_entries) + new_entries)
    ground_path = ROOT / "game/Data/Ground" / f"{NOM_EST}.rsground"
    ground_path.write_bytes(json.dumps(east_doc, ensure_ascii=False).encode("utf-8"))
    reader.close()
    return len(active_cells(sea)), sum(1 for col in road["Tiles"] for cell in col if cell.get("Layers")), sum(1 for col in rock["Tiles"] for cell in col if cell.get("Layers"))


def active_cells(layer: dict) -> set[tuple[int, int]]:
    return {(x, y) for x, col in enumerate(layer["Tiles"]) for y, cell in enumerate(col) if cell.get("Layers")}


def main() -> int:
    sea_count, road_count, rock_count = appliquer()
    print(f"Rive Est nuit alignée au Promontoire : mer miroir animée ({sea_count} cellules), sentier raccordé ({road_count}), rochers repris ({rock_count}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
