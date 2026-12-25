from __future__ import annotations

import io
import json
import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SHEET = "Kingambit_Ossatueur_Floor"
TEXTURE_LAYER = "Texture du sol Ossatueur"
ORIGINAL_LAYERS = [
    "jour", "aube", "crepuscule", "nuit", "Brasero ouest", "Brasero NO", "Brasero NE",
    "Brasero est", "Verrou Gauche 0", "Verrou Gauche 1", "Verrou Gauche 2",
    "Verrou Droite 0", "Verrou Droite 1", "Verrou Droite 2", "Seuil",
]


def test_kingambit_only_adds_ossatueur_ground_texture() -> None:
    ground = json.loads(
        (ROOT / "game/Data/Ground/dojo_kingambit.rsground").read_text(encoding="utf-8-sig")
    )["Object"]
    layers = ground["Layers"]
    names = [layer["Name"] for layer in layers]
    assert names == [ORIGINAL_LAYERS[0], TEXTURE_LAYER, *ORIGINAL_LAYERS[1:]]
    assert all(layer["Layer"] == 0 for layer in layers)

    texture = layers[1]
    assert texture["Visible"] is True
    assert len(texture["Tiles"]) == 96
    assert all(len(column) == 72 for column in texture["Tiles"])
    active_cells = 0
    references: set[tuple[int, int]] = set()
    for column in texture["Tiles"]:
        for cell in column:
            tracks = cell.get("Layers", [])
            if not tracks:
                continue
            active_cells += 1
            assert len(tracks) == 1
            track = tracks[0]
            assert track["FrameLength"] == 1 and len(track["Frames"]) == 1
            frame = track["Frames"][0]
            assert frame["Sheet"] == SHEET
            references.add((frame["TexLoc"]["X"], frame["TexLoc"]["Y"]))
    assert active_cells > 0

    # Aucun autre calque (anneau, décor ou variantes d'éclairage) ne référence
    # la nouvelle feuille de texture.
    for layer in [layers[0], *layers[2:]]:
        for column in layer["Tiles"]:
            for cell in column:
                for track in cell.get("Layers", []):
                    assert all(frame["Sheet"] != SHEET for frame in track["Frames"])

    raw = (ROOT / "game/Content/Tile" / f"{SHEET}.tile").read_bytes()
    tile_size, count = struct.unpack_from("<ii", raw, 0)
    assert tile_size == 8 and count > 0
    bank = {}
    for i in range(count):
        x, y, offset = struct.unpack_from("<iiq", raw, 8 + 16 * i)
        length = struct.unpack_from("<q", raw, offset)[0]
        image = Image.open(io.BytesIO(raw[offset + 8 : offset + 8 + length])).convert("RGBA")
        assert image.size == (8, 8) and image.getchannel("A").getbbox()
        bank[(x, y)] = image
    assert references <= bank.keys()
    assert (ROOT / "dojo_kingambit-sol-ossatueur-apercu.png").is_file()
    assert (ROOT / "dojo_kingambit-sol-ossatueur-apercu.webp").is_file()
