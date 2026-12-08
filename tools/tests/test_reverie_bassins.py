#!/usr/bin/env python3
"""Bassins : rejeu des pistes, collisions et connexité pour les dix variantes."""
from collections import deque
from pathlib import Path
import copy, gzip, hashlib, json, sys

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools'))
from render_ground_moteur import Planches
from PIL import Image, ImageChops

manifest = json.loads((R / 'tools/reverie_polish_manifest.json').read_text())['retouches_metano']
m = manifest['bassins']
gap_obstacles = manifest['raccord_cascade_maison_sud']['obstacles']
rows = {tuple(r['cellule']): r for r in m['cellules']}
assert len(rows) == 339
assert [len(v['pistes']) for v in m['deplacements']] == [76, 21, 21]
assert m['delta_pistes'] == [0, 0, 140, 0, 0, 0, 0, 0, 0, 0, 0]

with gzip.open(R / 'payload/WaterfallVillageCapital.rsground.gz', 'rb') as f:
    obj = json.loads(f.read().decode('utf-8-sig'))['Object']
layers = obj['Layers']
rec = m['raccord_herbe']; mapping = {}
for ref in rec['references']:
    f = ref['origine']; q = f['TexLoc']; mapping[(f['Sheet'], q['X'], q['Y'])] = ref['tuile']
def raccord(track):
    track = copy.deepcopy(track)
    for f in track['Frames']:
        q = f['TexLoc']; key = (f['Sheet'], q['X'], q['Y'])
        if key in mapping:
            x, y = mapping[key]; f['Sheet'] = rec['banque']; f['TexLoc'] = {'X': x, 'Y': y}
    return track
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

water_cells = set(); copied = 0
for pond in m['bassins']:
    assert len(pond['cellules']) == 54
    for row in pond['cellules']:
        key = tuple(row['cellule']); i, sx, sy = row['source']
        assert i == 2 and 32 <= sx < 48 and 255 <= sy < 260
        tracks = [raccord(t) for t in layers[i]['Tiles'][sx][sy].get('Layers', [])]
        assert tracks
        assert all(t['FrameLength'] in (10, 60) and len(t['Frames']) in (1, 4) for t in tracks)
        copied += len(tracks); water_cells.add(key[1:])
        if not expected[key].get('Layers'):
            expected[key] = {'AutoTileset': '', 'Associates': [], 'Layers': [], 'NeighborCode': -1}
        expected[key]['Layers'].extend(tracks)
assert copied == 140
for (i, x, y), row in rows.items():
    actual = layers[i]['Tiles'][x][y]
    assert actual == expected[i, x, y], (i, x, y)
    digest = hashlib.sha256(json.dumps(actual, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    assert digest == row['sha256_apres']


# Les sept images d'écume préexistantes conservent leur cadence et recouvrent
# bien l'eau ; le bassin est sous l'animation et ne la remplace pas.
for pond in m['bassins']:
    px, py, w, h = pond['zone_pixels']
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
        for waterphase in range(4):
            water = Image.new('RGBA', (w, h))
            for row in pond['cellules']:
                _, x, y = row['cellule']; i, sx, sy = row['source']
                for original in layers[i]['Tiles'][sx][sy].get('Layers', []):
                    track = raccord(original); frames = track['Frames']; frame = frames[waterphase % len(frames)]; pos = frame['TexLoc']
                    tile = Planches.tuile(frame['Sheet'], pos['X'], pos['Y'])
                    if tile:
                        water.alpha_composite(tile, (x*8-px, y*8-py))
            pxs = list(water.getdata())
            blue = Image.new('L', water.size); blue.putdata([a if b > r+10 and g > r+10 and b > 90 else 0 for r,g,b,a in pxs])
            overlap = ImageChops.multiply(foam.getchannel('A'), blue).histogram()
            assert tracks and sum(overlap[1:]) > 500, (pond['nom'], phase, waterphase, sum(overlap[1:]))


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
    raw = gzip.decompress((R / 'payload' / (name + '.rsground.gz')).read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc;import reverie_decors_vides as _dv0;raw=_rc.sans(_dv0.sans(raw,name),name)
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
    for x, y, old in gap_obstacles[name]['tags_avant']:
        assert before[x][y]['Tags'] == 1
        before[x][y]['Tags'] = old
    # Rejouer l'empreinte de la tente pour le témoin historique des bassins.
    if name.startswith(('reverie_centre', 'reverie_nord', 'WaterfallVillageCapital')):
        for x, y in json.loads((R / 'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['retrait_tente_bellossom']['obstacles_retablis']:
            assert before[x][y]['Tags'] == 0
            before[x][y]['Tags'] = 1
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

print('PASS : 140 pistes natives, transparence de fond appliquée, écume 7 phases et rive 4 phases, 10 variantes et connexité 8/16/24 px.')
