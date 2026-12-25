#!/usr/bin/env python3
"""Reconstruit les 4 Rives Est comme miroir de la Falaise Promontoire.

Le terrain, les falaises, les rochers, le chemin, la mer et les fonds sont
repris de la carte Promontoire correspondante et retournés horizontalement.
Le chemin est décalé de 8 tuiles vers le pont; le pont de la Rive Est est
conservé au premier plan. Collisions, objets, marqueurs et passages restent
ceux de la Rive Est.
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
import add_promont_bridge as bridge_builder

AMBIANCES = {"aube": "Aube", "jour": "Jour", "crepuscule": "Crepuscule", "nuit": "Nuit"}
MAP_W, MAP_H, TILE = 80, 64, 8
PATH_LAYER = "Chemin Promontoire"
MIRROR_LAYER = "Promontoire (miroir)"
BRIDGE_LAYER = "Pont Rive Est"


def render_terrain(renderer, obj: dict, layer_name: str) -> Image.Image:
    clone = copy.deepcopy(obj)
    layer = next(layer for layer in clone["Layers"] if layer["Name"] == layer_name)
    clone["Layers"] = [layer]
    clone["Background"] = {"BGAnim": {"AnimIndex": "", "Alpha": 255}}
    clone["Decorations"] = []
    return animation.rendre(renderer, clone).convert("RGBA")


def detect_night_path_cells(image: Image.Image) -> set[tuple[int, int]]:
    """Use the shared map geometry to locate the path cells for all palettes."""
    px = np.asarray(image)
    r, g, b, alpha = (px[:, :, i] for i in range(4))
    sat = np.maximum.reduce((r, g, b)).astype(np.int16) - np.minimum.reduce((r, g, b)).astype(np.int16)
    yy, xx = np.indices((MAP_H * TILE, MAP_W * TILE))
    raw = ((alpha > 0) & (sat < 18) & (r > 35) & (r < 160)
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
            component = []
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
        raise RuntimeError(f"Sentier de nuit non détecté ({len(best)} pixels)")
    return {(x // TILE, y // TILE) for x, y in best}


def read_dir(path: Path):
    raw = path.read_bytes()
    length = struct.unpack_from("<q", raw, 0)[0]
    atlas = Image.open(io.BytesIO(raw[8:8 + length])).convert("RGBA")
    frame_w, frame_h, rotation, frames = struct.unpack_from("<iiii", raw, 8 + length)
    return raw, atlas, frame_w, frame_h, rotation, frames


def mirror_dir(source_name: str) -> str:
    source = ROOT / "game/Content/BG" / f"{source_name}.dir"
    target_name = f"{source_name}_RIVE_EST"
    target = ROOT / "game/Content/BG" / f"{target_name}.dir"
    raw, atlas, fw, fh, _rotation, count = read_dir(source)
    columns = max(1, atlas.width // fw)
    out = Image.new("RGBA", atlas.size, (0, 0, 0, 0))
    for index in range(count):
        x, y = (index % columns) * fw, (index // columns) * fh
        crop = atlas.crop((x, y, x + fw, y + fh)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        out.alpha_composite(crop, (x, y))
    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=False)
    png = buf.getvalue()
    target.write_bytes(struct.pack("<q", len(png)) + png + raw[8 + struct.unpack_from("<q", raw, 0)[0]:])
    return target_name


def mirror_background(west_obj: dict) -> dict:
    bg = copy.deepcopy(west_obj["Background"])
    for entry in bg.get("Layers") or []:
        layer = entry["BG"]
        old = layer["BGAnim"]["AnimIndex"]
        layer["BGAnim"]["AnimIndex"] = mirror_dir(old)
        movement = layer.get("BGMovement") or {}
        if movement.get("X", 0):
            movement["X"] = -movement["X"]
            layer["BGMovement"] = movement
    return bg


def alpha_white_ratio(tile: Image.Image) -> float:
    a = np.asarray(tile.convert("RGBA"))
    return float(np.count_nonzero((a[:, :, 3] > 200) & (a[:, :, :3].min(axis=2) > 170))) / (TILE * TILE)


def flipped_cell(cell: dict, reader, adder, sheet: str) -> dict:
    result = copy.deepcopy(cell)
    for sub in result.get("Layers") or []:
        frames = []
        for frame in sub.get("Frames") or []:
            loc = frame["TexLoc"]
            tile = reader.get_tile(int(loc["X"]), int(loc["Y"]))
            if tile is None or tile.size != (TILE, TILE):
                raise RuntimeError(f"Tuile source absente: {loc}")
            x, y = adder.texloc(tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
            frames.append({"Sheet": sheet, "TexLoc": {"X": x, "Y": y}})
        sub["Frames"] = frames
    return result


def build_mirrored_sea(west_obj: dict, reader, adder, sheet: str) -> dict:
    west = next(layer for layer in west_obj["Layers"] if layer["Name"].startswith("00_Mer"))
    source = west["Tiles"]
    # Strict horizontal mirror: do not keep extra east-side water stamps that
    # have no counterpart on Promontoire (most visibly in the night variant).
    active = {(x, y) for x in range(MAP_W) for y in range(MAP_H)
              if source[MAP_W - 1 - x][y].get("Layers")}
    safe_cache: dict[int, int] = {}

    def safe_x(row: int, preferred: int) -> int:
        if row in safe_cache:
            return safe_cache[row]
        options = []
        for x in range(MAP_W):
            tracks = source[x][row].get("Layers") or []
            if not tracks:
                continue
            frames = tracks[0].get("Frames") or []
            ratios = []
            for frame in frames:
                loc = frame["TexLoc"]
                tile = reader.get_tile(int(loc["X"]), int(loc["Y"]))
                ratios.append(1.0 if tile is None else alpha_white_ratio(tile))
            options.append((max(ratios), abs(x - preferred), x))
        if not options:
            raise RuntimeError(f"Aucune tuile de mer pour la rangée {row}")
        safe_cache[row] = min([item for item in options if item[0] <= 0.03] or options)[2]
        return safe_cache[row]

    tiles = []
    for x in range(MAP_W):
        col = []
        for y in range(MAP_H):
            sx = MAP_W - 1 - x
            if source[sx][y].get("Layers"):
                cell = flipped_cell(source[sx][y], reader, adder, sheet)
            elif (x, y) in active:
                cell = flipped_cell(source[safe_x(y, sx)][y], reader, adder, sheet)
            else:
                cell = {"Layers": []}
            col.append(cell)
        tiles.append(col)
    return {"Name": west["Name"], "Layer": west["Layer"], "Visible": west["Visible"], "Tiles": tiles}


def build_mirrored_terrain(west_layer: dict, path_cells: set[tuple[int, int]], reader, adder, sheet: str):
    """Mirror the terrain while leaving its road pixels for one seamless path overlay."""
    mirror_tiles = [[{"Layers": []} for _ in range(MAP_H)] for _ in range(MAP_W)]
    for sx in range(MAP_W):
        for y in range(MAP_H):
            if (sx, y) in path_cells:
                continue
            mirror_tiles[MAP_W - 1 - sx][y] = flipped_cell(west_layer["Tiles"][sx][y], reader, adder, sheet)
    return {**copy.deepcopy(west_layer), "Name": MIRROR_LAYER, "Tiles": mirror_tiles}


def mirrored_path_image(renderer, west_obj: dict, road_mask: Image.Image) -> Image.Image:
    """Mirror one continuous raster of trail, including its bridge-side extension."""
    terrain=render_terrain(renderer,west_obj,"01_Promontoire_Terrain")
    pixels=np.asarray(terrain).copy()
    pixels[:,:,3]=np.where(np.asarray(road_mask)>0,pixels[:,:,3],0).astype(np.uint8)
    west_path=Image.fromarray(pixels)
    extension=bridge_builder.make_extension(renderer,west_obj,road_mask)
    west_path.alpha_composite(extension)
    return west_path.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def detect_bridge_mask(renderer, night_east: dict) -> Image.Image:
    """Capture the existing wooden bridge from the East terrain layer once."""
    image = render_terrain(renderer, night_east, "Terrain")
    rgba = np.asarray(image)
    r, g, b, a = (rgba[:, :, i] for i in range(4))
    yy, xx = np.indices((MAP_H * TILE, MAP_W * TILE))
    wood = ((a > 0) & (xx < 200) & (yy > 185) & (yy < 330)
            & (r > 88) & (g > 65) & (b < 62)).astype(np.uint8) * 255
    return Image.fromarray(wood).filter(ImageFilter.MaxFilter(3))


def bridge_image(renderer, east_obj: dict, mask: Image.Image) -> Image.Image:
    image = render_terrain(renderer, east_obj, "Terrain")
    rgba = np.asarray(image).copy()
    rgba[:, :, 3] = np.where(np.asarray(mask) > 0, rgba[:, :, 3], 0).astype(np.uint8)
    return Image.fromarray(rgba)


def layer_from_image(image: Image.Image, name: str, sheet: str, adder) -> dict:
    tiles = []
    for x in range(MAP_W):
        col = []
        for y in range(MAP_H):
            crop = image.crop((x * TILE, y * TILE, (x + 1) * TILE, (y + 1) * TILE))
            if crop.getchannel("A").getbbox() is None:
                col.append({"Layers": []})
                continue
            tx, ty = adder.texloc(crop)
            col.append({"Layers": [{"Frames": [{"Sheet": sheet, "TexLoc": {"X": tx, "Y": ty}}], "FrameLength": 60}]})
        tiles.append(col)
    return {"Name": name, "Layer": 0, "Visible": True, "Tiles": tiles}


def needed_refs(layers: list[dict], sheet: str) -> set[tuple[int, int]]:
    refs = set()
    for layer in layers:
        for col in layer["Tiles"]:
            for cell in col:
                for sub in cell.get("Layers") or []:
                    for frame in sub.get("Frames") or []:
                        if frame.get("Sheet") == sheet:
                            xy = frame["TexLoc"]
                            refs.add((int(xy["X"]), int(xy["Y"])))
    return refs


def build_all() -> None:
    pm, renderer = animation.charger_renderer()
    night_west = animation.charger("falaise_promontoire_nuit")["Object"]
    night_terrain = render_terrain(renderer, night_west, "01_Promontoire_Terrain")
    path_cells = detect_night_path_cells(night_terrain)
    core = bridge_builder.night_helpers.composante_sentier(night_terrain)
    core_mask = bridge_builder.recover_source_road_mask(core)
    road_mask = bridge_builder.full_path_mask(night_terrain, core_mask)
    night_east = animation.charger("rive_est_reverie_nuit")["Object"]
    bridge_mask = detect_bridge_mask(renderer, night_east)
    plans = []
    for ambiance, bank in AMBIANCES.items():
        west_doc = animation.charger(f"falaise_promontoire_{ambiance}")
        east_doc = animation.charger(f"rive_est_reverie_{ambiance}")
        west, east = west_doc["Object"], east_doc["Object"]
        west_layers = {layer["Name"]: layer for layer in west["Layers"]}
        east_layers = {layer["Name"]: layer for layer in east["Layers"]}
        sheet = f"Destiny_rive_est_reverie_{ambiance}"
        sheet_path = ROOT / "game/Content/Tile" / f"{sheet}.tile"
        tile_size, old_entries = animation.lire_banque(sheet_path.read_bytes())
        if tile_size != TILE:
            raise RuntimeError(f"{ambiance}: taille de tuile inattendue")
        adder = animation.AjoutTuiles(old_entries)
        reader = pm.SheetReader(ROOT / "game/Content/Tile" / f"Destiny_Promontoire_{bank}.tile")

        sea = build_mirrored_sea(west, reader, adder, sheet)
        if "Sentier vers le pont Rive Est" not in west_layers:
            raise RuntimeError("Le pont/sentier de la Falaise doit être construit avant la Rive Est")
        land = build_mirrored_terrain(west_layers["01_Promontoire_Terrain"], path_cells, reader, adder, sheet)
        road = layer_from_image(mirrored_path_image(renderer, west, road_mask), PATH_LAYER, sheet, adder)
        bridge = layer_from_image(bridge_image(renderer, east, bridge_mask), BRIDGE_LAYER, sheet, adder)
        reader.close()

        base = copy.deepcopy(east_layers["Terrain"])
        # These one-frame white surf stamps sit above the animated sea and look frozen.
        # Remove their overlays; the 12-frame animated sea remains underneath.
        for x in (1, 2, 5, 6, 9, 10, 13, 14, 17):
            base["Tiles"][x][50] = {"Layers": []}
        front = east_layers.get("Pont Avant-plan", {"Name": "Pont Avant-plan", "Layer": 0,
                "Visible": True, "Tiles": [[{"Layers": []} for _ in range(MAP_H)] for _ in range(MAP_W)]})
        east["Background"] = mirror_background(west)
        east["Layers"] = [sea, base, land, road, bridge, front]
        layers_written = [sea, land, road, bridge]
        refs = needed_refs(layers_written, sheet)
        old_positions = {(x, y) for x, y, _ in old_entries}
        additions = [entry for entry in adder.entrees
                     if (entry[0], entry[1]) in refs and (entry[0], entry[1]) not in old_positions]
        payload = animation.ecrire_banque
        plans.append((sheet_path, tile_size, list(old_entries) + additions,
                      ROOT / "game/Data/Ground" / f"rive_est_reverie_{ambiance}.rsground",
                      json.dumps(east_doc, ensure_ascii=False).encode("utf-8"), len(active(sea)),
                      sum(bool(c.get("Layers")) for col in road["Tiles"] for c in col)))
    for sheet_path, tile_size, entries, map_path, map_data, _sea, _road in plans:
        animation.ecrire_banque(sheet_path, tile_size, entries)
        map_path.write_bytes(map_data)
    for _s, _t, _e, map_path, _d, sea_count, road_count in plans:
        print(f"{map_path.stem}: mer miroir {sea_count} cellules animées; chemin raccordé ({road_count} cellules), rochers Promontoire, pont conservé")


def active(layer: dict) -> set[tuple[int, int]]:
    return {(x, y) for x, col in enumerate(layer["Tiles"]) for y, cell in enumerate(col) if cell.get("Layers")}


if __name__ == "__main__":
    build_all()
