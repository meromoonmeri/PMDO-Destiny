#!/usr/bin/env python3
"""Bassins : rejeu des pistes, collisions et connexité pour les dix variantes."""
from collections import deque
from pathlib import Path
import copy, gzip, hashlib, json, sys

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
from PIL import Image, ImageChops

m = json.loads((R / 'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['bassins']
rows = {tuple(r['cellule']): r for r in m['cellules']}
assert len(rows) == 376
assert [len(v['pistes']) for v in m['deplacements']] == [76, 21, 21]
assert m['delta_pistes'][1:] == [0] * 10
size, bank = read_tilesheet(R / 'game/Content/Tile' / (m['banque'] + '.tile'))
assert size == 8 and len(bank) == m['delta_pistes'][0] == 145

with gzip.open(R / 'payload/WaterfallVillageCapital.rsground.gz', 'rb') as f:
    obj = json.loads(f.read().decode('utf-8-sig'))['Object']
layers = obj['Layers']
expected = {key: copy.deepcopy(row['avant']) for key, row in rows.items()}
# Retirer seulement les pistes des trois objets, sans toucher aux écumes sous l'arbre.
for move in m['deplacements']:
    for track in move['pistes']:
        cell = expected[tuple(track['origine'])]
        assert cell['Layers'].count(track['piste']) == 1
        cell['Layers'].remove(track['piste'])
        if not cell['Layers']:
            expected[tuple(track['origine'])] = {}
for move in m['deplacements']:
    for track in move['pistes']:
        key = tuple(track['destination'])
        assert not expected[key].get('Layers')
        expected[key] = {'AutoTileset': '', 'Associates': [], 'Layers': [track['piste']], 'NeighborCode': -1}
        # Les destinations sont dégagées de toute autre piste, quelle qu'en soit la phase.
        _, x, y = key
        for i in range(1, len(layers)):
            cell = layers[i]['Tiles'][x][y]
            for t in cell.get('Layers', []):
                if i == 6 and t == track['piste']:
                    continue
                assert not any(f.get('Sheet') for f in t.get('Frames', [])), (move['nom'], i, x, y)

water_cells = set()
for pond in m['bassins']:
    for row in pond['cellules']:
        key = tuple(row['cellule']); coord = tuple(row['tuile'])
        im = bank[coord]
        assert im.getchannel('A').getbbox()
        water_cells.add(key[1:])
        expected[key]['Layers'].append({'Frames': [{'Sheet': m['banque'], 'TexLoc': {'X': coord[0], 'Y': coord[1]}}], 'FrameLength': 60})
for (i, x, y), row in rows.items():
    actual = layers[i]['Tiles'][x][y]
    assert actual == expected[i, x, y], (i, x, y)
    digest = hashlib.sha256(json.dumps(actual, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    assert digest == row['sha256_apres']


# Les sept images d'écume préexistantes conservent leur cadence et recouvrent
# bien l'eau ; le bassin est sous l'animation et ne la remplace pas.
for pond in m['bassins']:
    px, py, w, h = pond['zone_pixels']; water = Image.new('RGBA', (w, h))
    for row in pond['cellules']:
        _, x, y = row['cellule']; u, v = row['tuile']
        water.alpha_composite(bank[u, v], (x*8-px, y*8-py))
    for phase in range(7):
        foam = Image.new('RGBA', (w, h)); tracks = 0
        for i in (6, 7):
            for x in range(px//8, (px+w)//8):
                for y in range(py//8, (py+h)//8):
                    for track in layers[i]['Tiles'][x][y].get('Layers', []):
                        frames = track.get('Frames', [])
                        if not frames:
                            continue
                        first = frames[0]; pos = first['TexLoc']
                        if first['Sheet'] != 'Reverie_Geo_13_Objets_frames' or not (1 <= pos['X'] <= 13 and 44 <= pos['Y'] <= 48 and len(frames) == 7):
                            continue
                        assert track['FrameLength'] == 60
                        frame = frames[phase]; pos = frame['TexLoc']
                        tile = Planches.tuile(frame['Sheet'], pos['X'], pos['Y'])
                        if tile:
                            foam.alpha_composite(tile, (x*8-px, y*8-py))
                        tracks += 1
        overlap = ImageChops.multiply(foam.getchannel('A'), water.getchannel('A')).histogram()
        assert tracks and sum(overlap[1:]) > 1000, (pond['nom'], phase)


occupied = set(water_cells)
for move in m['deplacements']:
    x, y = move['destination']; w, h = move['taille']
    occupied.update((a, b) for a in range(x, x+w) for b in range(y, y+h))

def free_grid(grid, width):
    """Positions libres d'un carré aligné de width cases (8 px chacune)."""
    w, h = len(grid), len(grid[0])
    return bytearray(all(grid[x + dx][y + dy] == 0 for dx in range(width) for dy in range(width))
                     for y in range(h - width + 1) for x in range(w - width + 1)), w - width + 1, h - width + 1


def labels(free, w, h):
    lab = [0] * (w * h); number = 0
    for start, yes in enumerate(free):
        if not yes or lab[start]:
            continue
        number += 1; lab[start] = number; q = deque([start])
        while q:
            i = q.popleft(); x = i % w; y = i // w
            for j in (i - 1 if x else -1, i + 1 if x + 1 < w else -1,
                      i - w if y else -1, i + w if y + 1 < h else -1):
                if j >= 0 and free[j] and not lab[j]:
                    lab[j] = number; q.append(j)
    return lab


for name, rec in m['obstacles'].items():
    raw = gzip.decompress((R / 'payload' / (name + '.rsground.gz')).read_bytes())
    oa = raw.index(b'"obstacles":') + len(b'"obstacles":'); oz = raw.index(b',"rand":', oa)
    la = raw.index(b'"Layers":') + len(b'"Layers":'); lz = raw.index(b',"AssetName":', la)
    ea = raw.index(b'"Entities":') + len(b'"Entities":')
    entities = json.loads(raw[ea:-2])
    for entity_layer in entities:
        for kind in ('MapChars', 'GroundObjects', 'Markers', 'Spawners'):
            for entity in entity_layer.get(kind, []):
                c = entity.get('Collider', {}); loc = entity.get('serializationLoc', {}) if kind == 'MapChars' else {}
                x = c.get('X', 0) + loc.get('X', 0); y = c.get('Y', 0) + loc.get('Y', 0)
                w = c.get('Width', 0); h = c.get('Height', 0)
                if w and h:
                    assert not any((a, b) in occupied for a in range(x//8, (x+w-1)//8+1) for b in range(y//8, (y+h-1)//8+1)), (name, kind, entity.get('EntName'))
    after = json.loads(raw[oa:oz]); before = copy.deepcopy(after)
    for x, y, old in rec['tags_avant']:
        assert old in (0, 1) and after[x][y]['Tags'] == 1-old
        if old == 1:
            assert (x, y) not in occupied
            assert not any(f.get('Sheet') for layer in layers[1:] for tr in layer['Tiles'][x][y].get('Layers', []) for f in tr.get('Frames', [])), (name, x, y)
        before[x][y]['Tags'] = old
    restored = json.dumps(before, ensure_ascii=False, separators=(',', ':')).encode()
    assert hashlib.sha256(raw[:oa] + restored + raw[oz:la] + raw[lz:]).hexdigest() == rec['sha256_hors_calques_avant']
    for x, y in water_cells:
        assert after[x][y]['Tags'] != 0, (name, x, y)
    for move in m['deplacements']:
        x, y = move['destination']; w, h = move['taille']
        assert all(after[a][b]['Tags'] != 0 for a in range(x, x+w) for b in range(y, y+h))
    # Les ouvertures sont contrôlées ci-dessus ; aucun composant antérieurement
    # accessible et encore libre n'est coupé en deux, y compris en 16/24 px.
    bgrid = [[c['Tags'] for c in col] for col in before]
    agrid = [[c['Tags'] for c in col] for col in after]
    for width in (1, 2, 3):
        oldfree, w, h = free_grid(bgrid, width); newfree, _, _ = free_grid(agrid, width)
        oldlabels = labels(oldfree, w, h); newlabels = labels(newfree, w, h); mapping = {}
        for old, new in zip(oldlabels, newlabels):
            if old and new:
                assert old not in mapping or mapping[old] == new, (name, width, old)
                mapping[old] = new

print('PASS : 2 bassins, 118 pistes d’objets déplacées intactes, eau bloquée, 10 variantes et connexité 8/16/24 px.')
