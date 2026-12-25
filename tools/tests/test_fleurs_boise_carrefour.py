#!/usr/bin/env python3
"""Vérifie les animations florales ajoutées aux deux cartes extérieures."""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHEET = 'Destiny_Reverie_Fleurs_Exterieures'
EXPECTED = {
    'sentier_boise_reverie': {
        'colored': [(31, 3), (31, 8), (31, 14), (29, 20), (32, 25), (15, 26), (12, 32)],
        'white': [],
        'collision_sha256': 'f0a257d28a346692b0024efde86c249a7020548285ba55fb1237d1ff8384cb58',
        'entities_sha256': '6f39c2939c5a3273d8a50090996b2575cc32cd8d15136cf8ffe875d6a8645b11',
        'base_layer_sha256': 'b76d6521a8fd57d5ac2a9b3cacc443247029539fe7b582d7586c6c4bdf48a7ae',
    },
    'carrefour_falaises_reverie': {
        'colored': [(39, 1), (7, 13), (43, 13), (12, 42), (36, 43), (0, 44), (16, 46), (44, 56), (50, 58), (12, 64), (17, 65), (7, 66)],
        'white': [(19, 30), (32, 41), (6, 44), (51, 44), (4, 54), (14, 57), (30, 59), (45, 58), (19, 62), (32, 64), (51, 85), (15, 88), (31, 92), (31, 96)],
        'collision_sha256': '11e7d9760ad29cb207fde38642187fcaaab262deb137ebb5a372f8506c6e762f',
        'entities_sha256': '4c1e40e73121401e25435ddb813a2f90fddfd1abcf36400ef2c0823c6bbe5bdb',
        'base_layer_sha256': 'b3954e627962756ed21f3698e32a8b87bbe16f65e84857951e76aa61ce69777b',
    },
}


def canonical_hash(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def track_frames(cell: dict) -> list[dict]:
    tracks = cell.get('Layers', [])
    assert len(tracks) == 1
    track = tracks[0]
    assert track['FrameLength'] == 60
    assert all(frame['Sheet'] == SHEET for frame in track['Frames'])
    return track['Frames']


def check_map(stem: str, expected: dict) -> set[tuple[int, int]]:
    path = ROOT / 'game/Data/Ground' / f'{stem}.rsground'
    obj = json.loads(path.read_text(encoding='utf-8-sig'))['Object']
    assert len(obj['Layers']) == 2
    base, animation = obj['Layers']
    assert base['Name'] != 'Fleurs animées' and base['Layer'] == 0
    assert animation['Name'] == 'Fleurs animées' and animation['Layer'] == 1
    assert canonical_hash(obj['obstacles']) == expected['collision_sha256']
    assert canonical_hash(obj['Entities']) == expected['entities_sha256']
    assert canonical_hash(base) == expected['base_layer_sha256']
    assert len(animation['Tiles']) == len(base['Tiles'])
    assert len(animation['Tiles'][0]) == len(base['Tiles'][0])

    used: set[tuple[int, int]] = set()
    refs: set[tuple[int, int]] = set()
    for origin in expected['colored']:
        x, y = origin
        for dy in range(2):
            for dx in range(3):
                assert (x + dx, y + dy) not in used
                used.add((x + dx, y + dy))
                frames = track_frames(animation['Tiles'][x + dx][y + dy])
                assert len(frames) == 5
                refs.update((f['TexLoc']['X'], f['TexLoc']['Y']) for f in frames)
    for origin in expected['white']:
        x, y = origin
        for dy in range(3):
            for dx in range(3):
                assert (x + dx, y + dy) not in used
                used.add((x + dx, y + dy))
                frames = track_frames(animation['Tiles'][x + dx][y + dy])
                assert len(frames) == 4
                refs.update((f['TexLoc']['X'], f['TexLoc']['Y']) for f in frames)

    # The rest of the animation layer is intentionally blank.
    animated = {(x, y) for x, col in enumerate(animation['Tiles'])
                for y, cell in enumerate(col) if cell.get('Layers')}
    assert animated == used
    return refs


def test_outdoor_flower_animations_preserve_collisions() -> None:
    refs = set()
    for stem, expected in EXPECTED.items():
        refs |= check_map(stem, expected)

    tile_path = ROOT / 'game/Content/Tile' / f'{SHEET}.tile'
    raw = tile_path.read_bytes()
    tile_size, count = struct.unpack_from('<ii', raw)
    assert tile_size == 8
    present = {struct.unpack_from('<ii', raw, 8 + i * 16) for i in range(count)}
    assert refs <= present
