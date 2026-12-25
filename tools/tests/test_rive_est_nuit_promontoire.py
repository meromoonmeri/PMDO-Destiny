"""Validation statique et visuelle du raccord nocturne Rive Est / Promontoire."""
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


def test_rive_est_nuit_reprend_chemin_mer_et_ciel_du_promontoire() -> None:
    east = json.loads((ROOT / "game/Data/Ground/rive_est_reverie_nuit.rsground").read_text(encoding="utf-8-sig"))["Object"]
    west = json.loads((ROOT / "game/Data/Ground/falaise_promontoire_nuit.rsground").read_text(encoding="utf-8-sig"))["Object"]
    layers = {layer["Name"]: layer for layer in east["Layers"]}
    west_layers = {layer["Name"]: layer for layer in west["Layers"]}

    # Même ciel, étoiles et nuages que la falaise ouest; le ciel lunaire est
    # identique et le défilement nuageux reste actif.
    assert east["Background"] == west["Background"]
    cloud = next(layer["BG"] for layer in east["Background"]["Layers"]
                 if "NUAGES_HORIZON" in layer["BG"]["BGAnim"]["AnimIndex"])
    assert cloud["RepeatX"] and cloud["BGMovement"]["X"] == -2

    # La partie de mer commune aux deux falaises est reprise à l'identique;
    # toute la mer est bien animée sur 12 images / 8 ticks.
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
            if west_sea[x][y].get("Layers"):
                assert cell == west_sea[x][y], f"mer du promontoire divergente en {(x, y)}"
    assert animated >= 1700

    # Le sentier est dérivé pixel pour pixel du chemin gris ouest, inversé et
    # raccordé au pont. La vieille texture jaune de Rive Est n'est plus utilisée.
    road = layers[fix.LAYER_PATH]
    assert road["Name"] == fix.LAYER_PATH
    rendered_road = Image.new("RGBA", (fix.MAP_W * fix.TILE, fix.MAP_H * fix.TILE), (0, 0, 0, 0))
    for x, column in enumerate(road["Tiles"]):
        for y, cell in enumerate(column):
            for sub in cell.get("Layers") or []:
                assert len(sub["Frames"]) == 1 and sub["FrameLength"] == 60
                frame = sub["Frames"][0]
                assert frame["Sheet"] == "Destiny_rive_est_reverie_nuit"
                tile = runtime.Planches.tuile(frame["Sheet"], frame["TexLoc"]["X"], frame["TexLoc"]["Y"])
                assert tile is not None
                rendered_road.alpha_composite(tile, (x * fix.TILE, y * fix.TILE))
    pm, map_renderer = fix.animation.charger_renderer()
    expected_road = fix.extraire_sentier(map_renderer, west)
    assert np.array_equal(np.asarray(rendered_road), np.asarray(expected_road))

    # Vérification animée sur rendu moteur : scintillement de mer et nuages
    # en mouvement, pas seulement des champs de configuration.
    prepared = runtime.prepare(runtime.charge(fix.NOM_EST))
    t0 = np.asarray(runtime.rendu(prepared, 0)[0].convert("RGB"))
    t_sea = np.asarray(runtime.rendu(prepared, int(8 * runtime.TICK_HZ / 60))[0].convert("RGB"))
    t_cloud = np.asarray(runtime.rendu(prepared, int(3 * runtime.TICK_HZ))[0].convert("RGB"))
    assert np.any(t0[144:272, 500:620] != t_sea[144:272, 500:620]), "reflet lunaire de mer non animé"
    assert np.any(t0[:152] != t_cloud[:152]), "nuages immobiles"
