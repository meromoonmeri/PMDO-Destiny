from __future__ import annotations

import io
import json
import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SHEET = "Kingambit_Ossatueur_Sol"
LAYER_NAME = "Sol rocheux Ossatueur"


def test_kingambit_rocky_floor_uses_ossatueur_overlay() -> None:
    ground_path = ROOT / "game/Data/Ground/dojo_kingambit.rsground"
    ground = json.loads(ground_path.read_text(encoding="utf-8-sig"))["Object"]
    layers = ground["Layers"]
    names = [layer["Name"] for layer in layers]
    assert names[:5] == ["jour", LAYER_NAME, "aube", "crepuscule", "nuit"]

    layer = layers[1]
    assert layer["Layer"] == 0 and layer["Visible"] is True
    assert len(layer["Tiles"]) == 96
    assert all(len(column) == 72 for column in layer["Tiles"])

    references: set[tuple[int, int]] = set()
    active_cells = 0
    for column in layer["Tiles"]:
        for cell in column:
            tracks = cell.get("Layers", [])
            if not tracks:
                continue
            active_cells += 1
            assert len(tracks) == 1
            track = tracks[0]
            assert track["FrameLength"] == 1
            assert len(track["Frames"]) == 1
            frame = track["Frames"][0]
            assert frame["Sheet"] == SHEET
            references.add((frame["TexLoc"]["X"], frame["TexLoc"]["Y"]))
    assert active_cells > 0

    tile_path = ROOT / "game/Content/Tile" / f"{SHEET}.tile"
    raw = tile_path.read_bytes()
    tile_size, count = struct.unpack_from("<ii", raw, 0)
    assert tile_size == 8 and count > 0
    entries: dict[tuple[int, int], Image.Image] = {}
    for i in range(count):
        x, y, offset = struct.unpack_from("<iiq", raw, 8 + 16 * i)
        length = struct.unpack_from("<q", raw, offset)[0]
        image = Image.open(io.BytesIO(raw[offset + 8 : offset + 8 + length])).convert("RGBA")
        assert image.size == (8, 8)
        entries[(x, y)] = image
    assert references <= entries.keys()
    assert all(image.getchannel("A").getbbox() for image in entries.values())
