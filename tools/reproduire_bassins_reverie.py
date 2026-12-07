#!/usr/bin/env python3
"""Reproduit et contrôle la banque des bassins depuis le lac du doyen.

Usage : python tools/reproduire_bassins_reverie.py [--write]
Par défaut, aucune écriture : contrôle pixel par pixel la banque et l'atlas.
--write régénère les deux fichiers. La carte source et ses animations ne sont
jamais modifiées. Réduction au plus proche voisin et palette de rive existante.
"""
from collections import deque
from pathlib import Path
import gzip, json, sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from lib_tiles import read_tilesheet, write_tilesheet
from render_ground_moteur import Planches

NAME = 'Destiny_Reverie_Bassins_Cascades'
TILE = ROOT / 'game/Content/Tile' / (NAME + '.tile')
ATLAS = ROOT / 'art/reverie/tilesheets' / (NAME + '.png')


def make_bank():
    data = gzip.decompress((ROOT / 'payload/WaterfallVillageCapital.rsground.gz').read_bytes())
    obj = json.loads(data.decode('utf-8-sig'))['Object']
    x0, y0, x1, y1 = 880, 1920, 1240, 2224
    image = Image.new('RGBA', (x1-x0, y1-y0))
    for layer in obj['Layers'][:3]:
        for x in range(x0//8, x1//8):
            for y in range(y0//8, y1//8):
                for track in layer['Tiles'][x][y].get('Layers', []):
                    frames = track.get('Frames', [])
                    if frames:
                        f = frames[0]; q = f['TexLoc']
                        tile = Planches.tuile(f['Sheet'], q['X'], q['Y'])
                        if tile:
                            image.alpha_composite(tile, (x*8-x0, y*8-y0))
    width, height = image.size
    pixels = image.load()
    water = bytearray(width * height)
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            water[y*width+x] = int(a > 0 and b > r+10 and g > r+10 and b > 90)
    seen = bytearray(width*height); largest = []
    for p, yes in enumerate(water):
        if not yes or seen[p]:
            continue
        seen[p] = 1; q = deque([p]); component = []
        while q:
            cur = q.popleft(); component.append(cur); x = cur % width; y = cur // width
            for ny in range(max(0, y-1), min(height, y+2)):
                for nx in range(max(0, x-1), min(width, x+2)):
                    pos = ny*width+nx
                    if water[pos] and not seen[pos]:
                        seen[pos] = 1; q.append(pos)
        if len(component) > len(largest):
            largest = component
    assert len(largest) == 46475
    left = min(p % width for p in largest)-4; right = max(p % width for p in largest)+5
    top = min(p // width for p in largest)-4; bottom = max(p // width for p in largest)+5
    alpha = bytearray(width*height)
    for p in largest:
        alpha[p] = 255
    mask = Image.frombytes('L', (width, height), bytes(alpha))
    image.putalpha(mask); source = image.crop((left, top, right, bottom))
    atlas = Image.new('RGBA', (27*8, 6*8)); bank = {}
    for w, h, offset in ((120, 48, 0), (96, 48, 15)):
        pond = source.resize((w, h), Image.Resampling.NEAREST)
        original_alpha = pond.getchannel('A'); mp = original_alpha.load(); p = pond.load()
        for y in range(h):
            for x in range(w):
                if mp[x, y] and any(not mp[nx, ny] for ny in range(max(0, y-1), min(h, y+2)) for nx in range(max(0, x-1), min(w, x+2))):
                    p[x, y] = (80, 128, 184, 255)
        atlas.paste(pond, (offset*8, 0))
        for y in range(h//8):
            for x in range(w//8):
                im = pond.crop((x*8, y*8, x*8+8, y*8+8))
                if im.getchannel('A').getbbox():
                    bank[(offset+x, y)] = im
    return atlas, bank


def main():
    atlas, bank = make_bank()
    if '--write' in sys.argv[1:]:
        write_tilesheet(TILE, bank); atlas.save(ATLAS)
        print('Banque et atlas régénérés ; cartes inchangées.')
    else:
        size, existing = read_tilesheet(TILE)
        assert size == 8 and existing.keys() == bank.keys()
        assert all(existing[k].tobytes() == v.tobytes() for k, v in bank.items())
        assert Image.open(ATLAS).convert('RGBA').tobytes() == atlas.tobytes()
        print(f'PASS : banque et atlas reproductibles ({len(bank)} tuiles).')


if __name__ == '__main__':
    main()
