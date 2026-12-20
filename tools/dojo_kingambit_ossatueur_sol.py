#!/usr/bin/env python3
"""Harmonise l'anneau de sol du hall Kingambit avec celui du dojo Ossatueur.

La source est la couche Main de dojo_ossatueur. Le montage est découpé en tuiles
8x8 transparentes dans une banque dédiée, afin de ne pas modifier la banque native
partagée du hall Kingambit.
"""
from __future__ import annotations

import io
import json
import struct
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SHEET = "Kingambit_Ossatueur_Sol"
LAYER_NAME = "Sol rocheux Ossatueur"


def read_tile_bank(path: Path) -> tuple[int, dict[tuple[int, int], Image.Image]]:
    raw = path.read_bytes()
    tile_size, count = struct.unpack_from("<ii", raw, 0)
    result: dict[tuple[int, int], Image.Image] = {}
    for i in range(count):
        x, y, offset = struct.unpack_from("<iiq", raw, 8 + i * 16)
        length = struct.unpack_from("<q", raw, offset)[0]
        image = Image.open(io.BytesIO(raw[offset + 8 : offset + 8 + length])).convert("RGBA")
        if image.size != (tile_size, tile_size):
            raise ValueError(f"Tuile {path.name} ({x},{y}) : taille inattendue {image.size}")
        result[(x, y)] = image
    return tile_size, result


def render_layer(ground: dict, layer_name: str, sheet_path: Path) -> Image.Image:
    layer = next(item for item in ground["Layers"] if item["Name"] == layer_name)
    tile_size, bank = read_tile_bank(sheet_path)
    grid = layer["Tiles"]
    canvas = Image.new("RGBA", (len(grid) * tile_size, len(grid[0]) * tile_size), (0, 0, 0, 0))
    for x, column in enumerate(grid):
        for y, cell in enumerate(column):
            for track in cell.get("Layers", []):
                frame = track["Frames"][0]
                canvas.alpha_composite(
                    bank[(frame["TexLoc"]["X"], frame["TexLoc"]["Y"])],
                    (x * tile_size, y * tile_size),
                )
    return canvas


def encode_tile_bank(tiles: dict[tuple[int, int], Image.Image]) -> bytes:
    ordered = sorted(tiles.items(), key=lambda item: (item[0][1], item[0][0]))
    pngs: list[tuple[int, int, bytes]] = []
    for (x, y), image in ordered:
        stream = io.BytesIO()
        image.save(stream, format="PNG", optimize=False)
        pngs.append((x, y, stream.getvalue()))
    offset = 8 + 16 * len(pngs)
    offsets: list[int] = []
    for _, _, data in pngs:
        offsets.append(offset)
        offset += 8 + len(data)
    raw = bytearray(struct.pack("<ii", 8, len(pngs)))
    for (x, y, _), data_offset in zip(pngs, offsets):
        raw.extend(struct.pack("<iiq", x, y, data_offset))
    for _, _, data in pngs:
        raw.extend(struct.pack("<q", len(data)))
        raw.extend(data)
    return bytes(raw)


def build() -> None:
    map_path = ROOT / "game/Data/Ground/dojo_kingambit.rsground"
    reference_path = ROOT / "game/Data/Ground/dojo_ossatueur.rsground"
    king_sheet = ROOT / "game/Content/Tile/Kingambit_Accueil_Natif.tile"
    marowak_sheet = ROOT / "game/Content/Tile/MarowakDojo.tile"

    data = json.loads(map_path.read_text(encoding="utf-8-sig"))
    obj = data["Object"]
    original_layers = [layer for layer in obj["Layers"] if layer["Name"] != LAYER_NAME]
    obj["Layers"] = original_layers
    king_base = render_layer(obj, "jour", king_sheet)

    reference = json.loads(reference_path.read_text(encoding="utf-8-sig"))["Object"]
    ossatueur_floor = render_layer(reference, "Main", marowak_sheet)
    if king_base.size != (768, 576) or ossatueur_floor.size != (504, 432):
        raise ValueError(f"Dimensions inattendues : Kingambit={king_base.size}, Ossatueur={ossatueur_floor.size}")

    # Masque précis des pierres actuelles de Kingambit (alternance rouge/charbon),
    # uniquement dans l'anneau. Le petit inpaint ne touche ni les props ni les murs.
    rgba = np.asarray(king_base).copy()
    red_channel, green, blue = rgba[:, :, :3].astype(np.int16).transpose(2, 0, 1)
    yy, xx = np.indices(red_channel.shape)
    cx, cy = 385, 270
    outer = ((xx - cx) / 96.0) ** 2 + ((yy - cy) / 56.0) ** 2 <= 1.0
    inner = ((xx - cx) / 62.0) ** 2 + ((yy - cy) / 25.0) ** 2 >= 1.0
    gray_rocks = (
        (red_channel < 125)
        & (green < 125)
        & (blue < 125)
        & (np.abs(red_channel - green) < 30)
        & (np.abs(green - blue) < 30)
    )
    red_rocks = (
        (red_channel > 95)
        & (red_channel < 190)
        & (green < 110)
        & (blue < 100)
        & (red_channel > green * 1.25)
        & (red_channel > blue * 1.3)
    )
    old_rock_mask = ((outer & inner & (gray_rocks | red_rocks)).astype(np.uint8) * 255)
    old_rock_mask = cv2.dilate(
        old_rock_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=1
    )
    filled_rgb = cv2.inpaint(rgba[:, :, :3], old_rock_mask, 3, cv2.INPAINT_TELEA)
    base_after_erase = np.dstack((filled_rgb, rgba[:, :, 3]))

    # Reprend le tapis central d'Ossatueur à l'échelle pixel-art (nearest neighbour).
    source_crop = ossatueur_floor.crop((170, 166, 334, 260)).resize((180, 100), Image.Resampling.NEAREST)
    source_mask = Image.new("L", source_crop.size, 0)
    ImageDraw.Draw(source_mask).ellipse((0, 0, 179, 99), fill=255)
    patch_left, patch_top = 295, 220
    source_layer = Image.new("RGBA", king_base.size, (0, 0, 0, 0))
    source_layer.alpha_composite(source_crop, (patch_left, patch_top))
    patch_mask = Image.new("L", king_base.size, 0)
    patch_mask.paste(source_mask, (patch_left, patch_top))

    # L'overlay efface l'ancien anneau et pose la référence Ossatueur par-dessus.
    overlay_alpha = np.maximum(old_rock_mask, np.asarray(patch_mask))
    final_rgb = np.asarray(base_after_erase)[:, :, :3].copy()
    source_rgba = np.asarray(source_layer)
    source_pixels = np.asarray(patch_mask) > 0
    final_rgb[source_pixels] = source_rgba[:, :, :3][source_pixels]
    overlay = np.dstack((final_rgb, overlay_alpha))

    # Convertit l'overlay en tuiles 8x8 dédupliquées; cellules hors retouche restent vides.
    tile_coords: dict[bytes, tuple[int, int]] = {}
    tiles: dict[tuple[int, int], Image.Image] = {}
    grid: list[list[dict]] = []
    overlay_image = Image.fromarray(overlay, "RGBA")
    for x in range(96):
        column = []
        for y in range(72):
            cell_image = overlay_image.crop((x * 8, y * 8, x * 8 + 8, y * 8 + 8))
            key = cell_image.tobytes()
            if not np.asarray(cell_image.getchannel("A"), dtype=np.uint8).any():
                column.append({"AutoTileset": "", "Associates": [], "Layers": [], "NeighborCode": -1})
                continue
            if key not in tile_coords:
                index = len(tile_coords)
                coord = (index % 64, index // 64)
                tile_coords[key] = coord
                tiles[coord] = cell_image
            tx, ty = tile_coords[key]
            column.append(
                {
                    "AutoTileset": "",
                    "Associates": [],
                    "Layers": [
                        {
                            "Frames": [{"Sheet": SHEET, "TexLoc": {"X": tx, "Y": ty}}],
                            "FrameLength": 1,
                        }
                    ],
                    "NeighborCode": -1,
                }
            )
        grid.append(column)

    layer = {"Name": LAYER_NAME, "Layer": 0, "Visible": True, "Tiles": grid}
    jour_index = next(i for i, item in enumerate(obj["Layers"]) if item["Name"] == "jour")
    obj["Layers"].insert(jour_index + 1, layer)
    (ROOT / "game/Content/Tile" / f"{SHEET}.tile").write_bytes(encode_tile_bank(tiles))
    map_path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    preview = Image.alpha_composite(king_base, overlay_image)
    preview.save(ROOT / "dojo_kingambit-sol-ossatueur-apercu.png")
    print(f"OK : {len(tiles)} tuiles dédiées, {np.count_nonzero(overlay_alpha)} pixels superposés.")
    print(f"Aperçu : {ROOT / 'dojo_kingambit-sol-ossatueur-apercu.png'}")


if __name__ == "__main__":
    build()
