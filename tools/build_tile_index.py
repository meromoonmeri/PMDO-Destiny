#!/usr/bin/env python3
"""Regénère game/Content/Tile/index.idx à partir des en-têtes des planches .tile.

Même construction que ImportHelper.BuildTileIndex du moteur (et que le contrôle de
tools/validate.py) : int32 nombre de planches, puis pour chaque planche (ordre trié
par nom, comparaison ordinale) : nom en chaîne .NET (longueur 7 bits + UTF-8) suivi
de la copie exacte de l'en-tête de la planche (int32 TileSize, int32 count,
count × (int32 X, int32 Y, int64 offset)).

Écriture et contrôle en streaming (le fichier fait ~208 Mio : aucune
version entièrement en mémoire). L'écriture passe par un temporaire puis
un remplacement atomique : un échec en cours de génération laisse intact
l'index précédent.

Usage : python3 tools/build_tile_index.py [--check]
  --check : ne réécrit rien, compare seulement l'index existant à celui calculé.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TILE_DIR = ROOT / 'game' / 'Content' / 'Tile'
TARGET = TILE_DIR / 'index.idx'


def write_7bit(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def tile_paths() -> list[Path]:
    return sorted(TILE_DIR.glob('*.tile'), key=lambda p: p.stem)


def node_bytes(path: Path) -> bytes:
    """En-tête complet d'une planche (8 + count*16 octets), lu en une fois."""
    with path.open('rb') as handle:
        raw = handle.read(8)
        if len(raw) != 8:
            raise ValueError(f'planche tronquée : {path}')
        _, count = struct.unpack('<ii', raw)
        body = handle.read(count * 16)
        if len(body) != count * 16:
            raise ValueError(f'en-tête incomplet : {path}')
        return raw + body


def iter_nodes():
    """(nom encodé .NET, en-tête) de chaque planche, dans l'ordre de l'index."""
    for path in tile_paths():
        name = path.stem.encode('utf-8')
        yield write_7bit(len(name)) + name, node_bytes(path)


def build() -> int:
    """Écrit l'index en streaming via un temporaire atomique. Retourne la taille."""
    tiles = tile_paths()
    tmp = TILE_DIR / 'index.idx.tmp'
    size = 4
    with tmp.open('wb') as out:
        out.write(struct.pack('<i', len(tiles)))
        for path in tiles:
            name = path.stem.encode('utf-8')
            head = node_bytes(path)
            out.write(write_7bit(len(name)))
            out.write(name)
            out.write(head)
            size += len(write_7bit(len(name))) + len(name) + len(head)
    tmp.replace(TARGET)
    return size


def check() -> bool:
    """Compare l'index existant au contenu calculé, sans tout charger."""
    if not TARGET.is_file():
        return False
    tiles = tile_paths()
    with TARGET.open('rb') as handle:
        raw = handle.read(4)
        if len(raw) != 4 or struct.unpack('<i', raw)[0] != len(tiles):
            return False
        for path in tiles:
            name = path.stem.encode('utf-8')
            expected_name = write_7bit(len(name)) + name
            if handle.read(len(expected_name)) != expected_name:
                return False
            expected_head = node_bytes(path)
            if handle.read(len(expected_head)) != expected_head:
                return False
        return handle.read(1) == b''


def main() -> int:
    if '--check' in sys.argv[1:]:
        if check():
            n = len(tile_paths())
            print(f'index.idx conforme ({TARGET.stat().st_size} octets, {n} planches)')
            return 0
        print("index.idx DIFFÈRE de l'index calculé (relancer sans --check pour le réécrire)")
        return 1
    size = build()
    print(f'index.idx écrit : {size} octets, {len(tile_paths())} planches')
    if size > 100 * 1024 * 1024:
        print('ATTENTION : > 100 Mio — fichier généré ignoré par Git, à ne pas versionner en blob ordinaire')
    return 0


if __name__ == '__main__':
    sys.exit(main())
