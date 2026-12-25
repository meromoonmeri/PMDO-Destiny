#!/usr/bin/env python3
"""Harmonise uniquement la texture du sol nu de Kingambit avec Ossatueur.

La composition de la salle est conservée : anneau de pierres, emblème,
accessoires, ombres et animations Kingambit ne sont pas redessinés. Un calque
transparent ne remplace que les pixels de sol ocre nu.
"""
from __future__ import annotations

import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
TARGET_SHEET = "Kingambit_Accueil_Natif"
NEW_SHEET = "Kingambit_Ossatueur_Floor"
LAYER_NAME = "Texture du sol Ossatueur"
# Zone réellement dégagée au centre du dojo Ossatueur, à l'intérieur de son anneau.
# On prélève le rendu de la carte (pas des tuiles isolées répétées en bandes).
SOURCE_TEXTURE_BOX = (226, 201, 278, 238)


def read_bank(path: Path) -> tuple[int, dict[tuple[int, int], Image.Image]]:
    raw = path.read_bytes()
    tile_size, count = struct.unpack_from("<ii", raw, 0)
    tiles: dict[tuple[int, int], Image.Image] = {}
    for i in range(count):
        x, y, offset = struct.unpack_from("<iiq", raw, 8 + 16 * i)
        length = struct.unpack_from("<q", raw, offset)[0]
        image = Image.open(io.BytesIO(raw[offset + 8 : offset + 8 + length])).convert("RGBA")
        if image.size != (tile_size, tile_size):
            raise ValueError(f"Tuile ({x},{y}) de {path.name} : taille inattendue {image.size}")
        tiles[(x, y)] = image
    return tile_size, tiles


def encode_bank(tiles: dict[tuple[int, int], Image.Image]) -> bytes:
    ordered = sorted(tiles.items(), key=lambda item: (item[0][1], item[0][0]))
    payloads: list[tuple[int, int, bytes]] = []
    for (x, y), image in ordered:
        stream = io.BytesIO()
        image.save(stream, format="PNG", optimize=False)
        payloads.append((x, y, stream.getvalue()))
    offset = 8 + 16 * len(payloads)
    offsets = []
    for _, _, payload in payloads:
        offsets.append(offset)
        offset += 8 + len(payload)
    result = bytearray(struct.pack("<ii", 8, len(payloads)))
    for (x, y, _), image_offset in zip(payloads, offsets):
        result.extend(struct.pack("<iiq", x, y, image_offset))
    for _, _, payload in payloads:
        result.extend(struct.pack("<q", len(payload)))
        result.extend(payload)
    return bytes(result)


def is_floor_color(image: np.ndarray) -> np.ndarray:
    pixels = image.astype(np.int16)
    r, g, b = pixels[:, :, :3].transpose(2, 0, 1)
    return (
        (r > 175)
        & (g > 90)
        & (g < 220)
        & (b < 120)
        & (r - g > 25)
        & (g - b > 20)
        & (pixels[:, :, 3] > 0)
    )


def make_ground_mask(render: Image.Image) -> np.ndarray:
    width, height = render.size
    region = Image.new("L", (width, height), 0)
    ImageDraw.Draw(region).polygon(
        [
            (318, 205), (452, 205), (488, 220), (514, 244), (529, 277),
            (530, 315), (513, 344), (484, 369), (449, 389), (415, 403),
            (385, 410), (351, 404), (319, 389), (290, 369), (263, 344),
            (242, 319), (232, 290), (238, 260), (258, 237), (286, 219),
        ],
        fill=255,
    )
    protect = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(protect)
    # Contours serrés des accessoires et des détails Kingambit : pas de texture
    # repeinte sur ces objets, ni sur le pourtour rocheux de la salle.
    draw.ellipse((252, 249, 302, 292), fill=255)  # vasque et eau
    draw.ellipse((278, 288, 314, 321), fill=255)  # pots et petits objets
    draw.polygon([(308, 317), (337, 316), (345, 330), (338, 349), (315, 349), (306, 338)], fill=255)
    draw.polygon([(447, 274), (469, 274), (479, 288), (473, 307), (450, 307), (443, 294)], fill=255)
    draw.polygon([(462, 293), (493, 282), (501, 329), (482, 338), (463, 322)], fill=255)  # bûches
    return is_floor_color(np.asarray(render)) & (np.asarray(region) > 0) & (np.asarray(protect) == 0)


def render_day(obj: dict, bank: dict[tuple[int, int], Image.Image]) -> Image.Image:
    layer = next(item for item in obj["Layers"] if item["Name"] == "jour")
    grid = layer["Tiles"]
    out = Image.new("RGBA", (len(grid) * 8, len(grid[0]) * 8), (0, 0, 0, 0))
    for x, column in enumerate(grid):
        for y, cell in enumerate(column):
            for track in cell.get("Layers", []):
                frame = track["Frames"][0]
                if frame["Sheet"] != TARGET_SHEET:
                    continue
                out.alpha_composite(
                    bank[(frame["TexLoc"]["X"], frame["TexLoc"]["Y"])],
                    (x * 8, y * 8),
                )
    return out


def render_ossatueur_main(map_path: Path, bank_path: Path) -> Image.Image:
    data = json.loads(map_path.read_text(encoding="utf-8-sig"))
    obj = data["Object"]
    layer = next(item for item in obj["Layers"] if item["Name"] == "Main")
    tile_size, bank = read_bank(bank_path)
    grid = layer["Tiles"]
    rendered = Image.new("RGBA", (len(grid) * tile_size, len(grid[0]) * tile_size), (0, 0, 0, 0))
    for x, column in enumerate(grid):
        for y, cell in enumerate(column):
            for track in cell.get("Layers", []):
                frame = track["Frames"][0]
                if frame["Sheet"] == "MarowakDojo":
                    rendered.alpha_composite(
                        bank[(frame["TexLoc"]["X"], frame["TexLoc"]["Y"])],
                        (x * tile_size, y * tile_size),
                    )
    return rendered


def build() -> None:
    map_path = ROOT / "game/Data/Ground/dojo_kingambit.rsground"
    target_bank_path = ROOT / "game/Content/Tile/Kingambit_Accueil_Natif.tile"
    source_map_path = ROOT / "game/Data/Ground/dojo_ossatueur.rsground"
    source_bank_path = ROOT / "game/Content/Tile/MarowakDojo.tile"
    new_bank_path = ROOT / "game/Content/Tile" / f"{NEW_SHEET}.tile"
    obsolete_bank = ROOT / "game/Content/Tile/Kingambit_Ossatueur_Sol.tile"

    data = json.loads(map_path.read_text(encoding="utf-8-sig"))
    obj = data["Object"]
    # Idempotent : retire les calques de texture précédents avant de reconstruire.
    obj["Layers"] = [
        layer for layer in obj["Layers"]
        if layer["Name"] not in (LAYER_NAME, "Sol rocheux Ossatueur")
    ]

    target_size, target_bank = read_bank(target_bank_path)
    if target_size != 8:
        raise ValueError(f"Taille de banque Kingambit inattendue : {target_size}")

    # Prélèvement direct d'une zone ocre dégagée du vrai dojo Ossatueur.
    # Une tuile source est rendue dans son contexte avant d'être échantillonnée,
    # afin de reprendre son grain exact plutôt qu'un petit motif strié.
    source_render = render_ossatueur_main(source_map_path, source_bank_path)
    source_patch = source_render.crop(SOURCE_TEXTURE_BOX).convert("RGB")
    source_pixels = np.asarray(source_patch)
    if not np.all(is_floor_color(np.dstack((source_pixels, np.full(source_pixels.shape[:2], 255, dtype=np.uint8))))):
        raise ValueError("La zone source du dojo Ossatueur n'est pas entièrement du sol ocre")

    # Miroir des bords du prélèvement pour obtenir une répétition discrète,
    # en gardant chaque pixel de texture du sol d'origine.
    mirrored_x = np.concatenate((source_pixels, source_pixels[:, ::-1, :]), axis=1)
    texture = np.concatenate((mirrored_x, mirrored_x[::-1, :, :]), axis=0)

    base = render_day(obj, target_bank)
    if base.size != (768, 576):
        raise ValueError(f"Dimensions inattendues pour le hall Kingambit : {base.size}")
    mask = make_ground_mask(base)
    yy, xx = np.indices(mask.shape)
    texture_pixels = texture[yy % texture.shape[0], xx % texture.shape[1]]

    # Sprite RGBA transparent : seules les zones identifiées comme sol nu sont
    # visibles; les tuiles de l'anneau, les accessoires et les effets restent en dessous.
    overlay = np.zeros((base.height, base.width, 4), dtype=np.uint8)
    overlay[:, :, :3][mask] = texture_pixels[mask]
    overlay[:, :, 3][mask] = 255
    overlay_image = Image.fromarray(overlay, "RGBA")

    coords: dict[bytes, tuple[int, int]] = {}
    new_tiles: dict[tuple[int, int], Image.Image] = {}
    grid: list[list[dict]] = []
    for x in range(96):
        column = []
        for y in range(72):
            image = overlay_image.crop((x * 8, y * 8, x * 8 + 8, y * 8 + 8))
            alpha = np.asarray(image.getchannel("A"))
            if not alpha.any():
                column.append({"AutoTileset": "", "Associates": [], "Layers": [], "NeighborCode": -1})
                continue
            key = image.tobytes()
            if key not in coords:
                index = len(coords)
                coord = (index % 64, index // 64)
                coords[key] = coord
                new_tiles[coord] = image
            tx, ty = coords[key]
            column.append(
                {
                    "AutoTileset": "",
                    "Associates": [],
                    "Layers": [
                        {
                            "Frames": [{"Sheet": NEW_SHEET, "TexLoc": {"X": tx, "Y": ty}}],
                            "FrameLength": 1,
                        }
                    ],
                    "NeighborCode": -1,
                }
            )
        grid.append(column)

    texture_layer = {"Name": LAYER_NAME, "Layer": 0, "Visible": True, "Tiles": grid}
    day_index = next(i for i, layer in enumerate(obj["Layers"]) if layer["Name"] == "jour")
    obj["Layers"].insert(day_index + 1, texture_layer)
    new_bank_path.write_bytes(encode_bank(new_tiles))
    if obsolete_bank.exists():
        obsolete_bank.unlink()
    map_path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    preview = Image.alpha_composite(base, overlay_image)
    preview.save(ROOT / "dojo_kingambit-sol-ossatueur-apercu.png")
    preview.save(ROOT / "dojo_kingambit-sol-ossatueur-apercu.webp", "WEBP", lossless=True, method=6)
    print(f"OK : texture seulement, {int(mask.sum())} pixels du sol nu, {len(new_tiles)} tuiles 8x8.")
    print("Anneau, accessoires et effets Kingambit conservés.")


if __name__ == "__main__":
    build()
