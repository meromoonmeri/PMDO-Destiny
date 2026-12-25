"""Vérifie le reflet à l'est et le sentier/les rochers de référence."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import fix_rive_est_nuit_promontoire as fix
import render_ground_moteur as runtime


def image_couche(layer: dict, sheet: str) -> Image.Image:
    image = Image.new("RGBA", (fix.MAP_W * fix.TILE, fix.MAP_H * fix.TILE), (0, 0, 0, 0))
    for x, column in enumerate(layer["Tiles"]):
        for y, cell in enumerate(column):
            for sub in cell.get("Layers") or []:
                for frame in sub.get("Frames") or []:
                    assert frame["Sheet"] == sheet
                    loc = frame["TexLoc"]
                    tile = runtime.Planches.tuile(sheet, loc["X"], loc["Y"])
                    assert tile is not None
                    image.alpha_composite(tile, (x * fix.TILE, y * fix.TILE))
    return image


def test_rive_est_nuit_reflet_chemin_roches_et_animations() -> None:
    east = json.loads((ROOT / "game/Data/Ground/rive_est_reverie_nuit.rsground").read_text(encoding="utf-8-sig"))["Object"]
    west = json.loads((ROOT / "game/Data/Ground/falaise_promontoire_nuit.rsground").read_text(encoding="utf-8-sig"))["Object"]
    layers = {layer["Name"]: layer for layer in east["Layers"]}
    west_layers = {layer["Name"]: layer for layer in west["Layers"]}

    # La lune et les nuages sont inversés pour la rive est; les animations
    # étoilée/nuageuse conservent les mêmes images et la même cadence.
    backgrounds = east["Background"]["Layers"]
    bg_names = [entry["BG"]["BGAnim"]["AnimIndex"] for entry in backgrounds]
    assert bg_names == list(fix.SKY_ASSETS.values())
    source_names = list(fix.SKY_ASSETS.keys())
    for src, dst in zip(source_names, bg_names):
        source = runtime.Dir.frame(src, 0)
        mirrored = runtime.Dir.frame(dst, 0)
        assert source is not None and mirrored is not None
        assert np.array_equal(np.asarray(mirrored), np.asarray(source.transpose(Image.Transpose.FLIP_LEFT_RIGHT)))
    assert runtime.Dir.frame(bg_names[1], 11) is not None
    cloud = backgrounds[2]["BG"]
    assert cloud["RepeatX"] and cloud["BGMovement"]["X"] == 2

    # La mer ouest est retournée: le reflet du croissant de mer se trouve à
    # gauche, sous la lune est, et les vagues restent en 12 phases / 8 ticks.
    sea = layers[fix.LAYER_SEA]["Tiles"]
    west_sea = west_layers[fix.LAYER_SEA]["Tiles"]
    animated = 0
    for x in range(fix.MAP_W):
        for y in range(fix.MAP_H):
            cell = sea[x][y]
            if cell.get("Layers"):
                frames = cell["Layers"][0]["Frames"]
                assert len(frames) == 12 and cell["Layers"][0]["FrameLength"] == 8
                animated += 1
            source = west_sea[fix.MAP_W - 1 - x][y]
            if source.get("Layers"):
                # Les cellules communes sont de vrais miroirs des images source.
                for idx, frame in enumerate(source["Layers"][0]["Frames"]):
                    target = cell["Layers"][0]["Frames"][idx]
                    src_tile = runtime.Planches.tuile(frame["Sheet"], frame["TexLoc"]["X"], frame["TexLoc"]["Y"])
                    dst_tile = runtime.Planches.tuile(target["Sheet"], target["TexLoc"]["X"], target["TexLoc"]["Y"])
                    assert np.array_equal(np.asarray(dst_tile), np.asarray(src_tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)))
            if 64 <= x <= 74 and 19 <= y <= 33 and cell.get("Layers") and not source.get("Layers"):
                for frame in cell["Layers"][0]["Frames"]:
                    tile = runtime.Planches.tuile(frame["Sheet"], frame["TexLoc"]["X"], frame["TexLoc"]["Y"])
                    assert fix.image_blanc_ratio(tile) <= 0.03, "reflet lunaire parasite resté sur l'ancienne rive ouest"
    assert animated >= 1800

    # Les deux calques de détail reprennent exactement les pixels de la falaise
    # ouest (roche inversée; sentier inversé et décalé jusqu'au pont).
    pm, map_renderer = fix.animation.charger_renderer()
    source_terrain = fix.image_terrain(map_renderer, west)
    expected_road = fix.composante_sentier(source_terrain)
    expected_rocks = fix.couche_roche(source_terrain)
    sheet = "Destiny_rive_est_reverie_nuit"
    road = layers[fix.LAYER_PATH]
    rocks = layers[fix.LAYER_ROCK]
    actual_road = np.asarray(image_couche(road, sheet))
    actual_rocks = np.asarray(image_couche(rocks, sheet))
    expected_road_px = np.asarray(expected_road)
    expected_rocks_px = np.asarray(expected_rocks)
    assert np.array_equal(actual_road, expected_road_px)
    visible_rock = expected_rocks_px[:, :, 3] > 0
    assert np.array_equal(actual_rocks[:, :, 3], expected_rocks_px[:, :, 3])
    assert np.array_equal(actual_rocks[visible_rock], expected_rocks_px[visible_rock])
    assert sum(1 for col in rocks["Tiles"] for cell in col if cell.get("Layers")) > 1000

    # Le reflet gauche scintille et les nuages défilent réellement dans le rendu.
    prepared = runtime.prepare(runtime.charge(fix.NOM_EST))
    t0 = np.asarray(runtime.rendu(prepared, 0)[0].convert("RGB"))
    t_sea = np.asarray(runtime.rendu(prepared, int(8 * runtime.TICK_HZ / 60))[0].convert("RGB"))
    t_cloud = np.asarray(runtime.rendu(prepared, int(3 * runtime.TICK_HZ))[0].convert("RGB"))
    left = t0[145:270, 35:135]
    right = t0[145:270, 480:620]
    assert np.count_nonzero(left.min(axis=2) > 220) > 500
    assert np.count_nonzero(right.min(axis=2) > 220) < 100, "reflet encore du mauvais côté"
    assert np.any(t0[145:270, 35:135] != t_sea[145:270, 35:135]), "reflet lunaire immobile"
    assert np.any(t0[:152] != t_cloud[:152]), "nuages immobiles"
