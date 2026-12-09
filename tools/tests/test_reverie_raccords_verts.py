#!/usr/bin/env python3
"""Raccords de gazon : preuve pixel par pixel et protection des animations et décors."""
from pathlib import Path
from PIL import Image
import collections, gzip, hashlib, json, sys

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches

meta = json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']
part = meta['raccords_verts_ville']
lac_cases = {tuple(row['cellule']) for row in meta['grand_lac_berges']['cellules']}
anim_avant = {tuple(row['cellule']): row['avant'] for row in meta['animation_metano_rivieres']['cellules']}
lisiere_cases = {tuple(row['cellule']) for row in meta['lisieres_naturelles']['cellules']} | {tuple(row['cellule']) for row in meta['suite_chemins_naturels']['lisieres_retires']} | {tuple(row['cellule']) for row in meta['courbes_carrefour_nord']['lisieres_retires']} | {tuple(row['cellule']) for row in meta['traces_sable_metano']['lisieres_retires']}
traces_avant = {tuple(row['cellule']): row['contenu'] for row in meta['traces_sable_metano']['cellules_avant']}
nord_avant = {tuple(row['cellule']): row['contenu'] for row in meta['courbes_carrefour_nord']['cellules_avant']}
suite_avant = {tuple(row['cellule']): row['contenu'] for row in meta['suite_chemins_naturels']['cellules_avant']}
gap_cases = {tuple(row['cellule']) for row in meta['raccord_cascade_maison_sud']['cellules']}
ecume_avant = {tuple(row['cellule']):row['contenu'] for row in meta['ecume_sud_abaissee']['cellules_avant']}
reflets_avant = {tuple(row['cellule']):row['contenu'] for row in meta['reflets_eau']['cellules_avant']}
fragments_avant = {tuple(row['cellule']):row['contenu'] for row in meta['fragments_lacs']['cellules_avant']}
sud_avant = {tuple(row['cellule']):row['contenu'] for row in meta['retouches_habitat_sud']['cellules_avant']}
tente_avant = {tuple(row['cellule']):row['contenu'] for row in meta['retrait_tente_bellossom']['cellules_avant']}
size, bank = read_tilesheet(R/'game/Content/Tile'/(part['banque']+'.tile'))
atlas = Image.open(R/'art/reverie/tilesheets'/(part['banque']+'.png')).convert('RGBA')
assert size == 8 and len(bank) == part['nombre_tuiles'] == 2550
for (x, y), tile in bank.items():
    assert tile.tobytes() == atlas.crop((x*8, y*8, x*8+8, y*8+8)).tobytes()
rows = {tuple(row['cellule']): row for row in part['cellules']}
assert len(rows) == part['nombre_cases'] == 4908
assert collections.Counter(row['type'] for row in rows.values()) == {'rive': 487, 'chemin': 4421}
colors = {tuple(c) for c in part['couleurs_sources']}
assert len(colors) == 5
obj = json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object']
layers = obj['Layers']
sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr,reverie_finitions_ponctuelles as _fp;_fp.annuler(layers);_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
# Rejouer l'état historique avant les arbres et les falaises.
for rec in json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))['cellules']:
 i,x,y=rec['cellule'];layers[i]['Tiles'][x][y]=rec['avant']
for rec in json.loads(gzip.decompress((R/'tools/reverie_falaises_sud.json.gz').read_bytes()))['cellules']:
 i,x,y=rec['cellule'];layers[i]['Tiles'][x][y]=rec['avant']
for row in meta['sous_bois_naturel']['cellules_avant']:
 i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
for row in meta['chemins_restants']['cellules_avant']:
 i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
for row in meta['couture_capture_eau']['cellules_avant']:
 i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
for row in meta['herbe_berges_locales']['cellules_avant']:
    i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
for row in meta['comparaison_eau_metano']['cellules_avant']:
    i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
# Rejouer l'état historique avant la passe eau canonique.
for row in meta['eau_canonique']['cellules_avant']:
    i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']


def get_tile(frame):
    q = frame['TexLoc']
    return Planches.tuile(frame['Sheet'], q['X'], q['Y']) if frame['Sheet'] else None


def grass(pixel):
    r, g, b, a = pixel
    return a == 255 and 170 <= r <= 230 and 190 <= g <= 235 and g >= r-16 and 40 <= b <= 125


def digest_cells(indices, restore=False):
    h = hashlib.sha256()
    for i in indices:
        for x, col in enumerate(layers[i]['Tiles']):
            for y, cell in enumerate(col):
                if (i, x, y) in reflets_avant:
                    cell = reflets_avant[(i,x,y)]
                if (i, x, y) in fragments_avant:
                    cell = fragments_avant[(i,x,y)]
                if (i, x, y) in sud_avant:
                    cell = sud_avant[(i,x,y)]
                if (i, x, y) in tente_avant:
                    cell = tente_avant[(i,x,y)]
                if (i, x, y) in traces_avant:
                    cell = traces_avant[(i,x,y)]
                if (i, x, y) in nord_avant:
                    cell = nord_avant[(i,x,y)]
                if (i, x, y) in suite_avant:
                    cell = suite_avant[(i,x,y)]
                if (i, x, y) in ecume_avant:
                    cell = ecume_avant[(i,x,y)]
                if (restore and (i, x, y) in rows) or (i, x, y) in lac_cases or (i, x, y) in lisiere_cases or (i, x, y) in gap_cases:
                    cell = {}
                elif (i, x, y) in anim_avant:
                    cell = anim_avant[(i,x,y)]
                h.update(json.dumps(cell, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())
                h.update(b'\n')
    return h.hexdigest()

# La seule modification des couches est l'ajout local des masques décrits.
assert digest_cells([i for i in range(len(layers)) if i != 3]) == part['sha256_autres_calques']
assert digest_cells([3], restore=True) == part['sha256_calque3_avant']

pixels_total = 0
for key, row in rows.items():
    i, x, y = key
    assert i == 3 and 0 < x < 199 and 0 < y < 371
    cell = suite_avant.get(key, nord_avant.get(key, traces_avant.get(key, sud_avant.get(key, fragments_avant.get(key, reflets_avant.get(key, layers[i]['Tiles'][x][y]))))))
    assert cell == {'AutoTileset': '', 'Associates': [], 'Layers': [{'Frames': [{'Sheet': part['banque'], 'TexLoc': {'X': row['tuile'][0], 'Y': row['tuile'][1]}}], 'FrameLength': 60}], 'NeighborCode': -1}
    patch = bank[tuple(row['tuile'])]
    mask = [p for p in range(64) if patch.getpixel((p%8, p//8))[3]]
    assert mask == row['pixels'] and mask
    pixels_total += len(mask)
    # Aucun pixel de décor ou d'objet, y compris arbres et fleurs, n'est couvert
    # dans aucune de ses phases ; les arbres de bordure restent inchangés.
    for upper in layers[4:]:
        for track in upper['Tiles'][x][y].get('Layers', []):
            for frame in track.get('Frames', []):
                if frame['Sheet'] in (meta['grand_lac_berges']['banque'], meta['lisieres_naturelles']['banque']):
                    assert (10, x, y) in lac_cases|lisiere_cases
                    continue  # Surcouches de gazon vérifiées par leurs propres tests.
                tile = get_tile(frame)
                if tile:
                    assert all(tile.getpixel((p%8, p//8))[3] == 0 for p in mask), (key, frame['Sheet'])
    if row['type'] == 'rive':
        low = Image.new('RGBA', (8,8))
        for j in (0, 1):
            for track in layers[j]['Tiles'][x][y].get('Layers', []):
                frames = track.get('Frames', [])
                assert len(frames) <= 1
                if frames:
                    tile = get_tile(frames[0])
                    if tile:
                        low.alpha_composite(tile)
        pictures = []
        for track in layers[2]['Tiles'][x][y].get('Layers', []):
            pictures.extend(tile for f in track.get('Frames', []) if (tile := get_tile(f)))
        assert pictures
        assert any(a and b > r+10 and g > r+10 and b > 90 for tile in pictures for r,g,b,a in tile.getdata())
        for p in mask:
            xy = (p%8, p//8); base = low.getpixel(xy)
            assert grass(base) and patch.getpixel(xy) == base
            samples = [tile.getpixel(xy) for tile in pictures]
            assert any(s[3] and s[:3] in colors for s in samples)
            assert all(not s[3] or s[:3] in colors for s in samples), (key, xy, samples)
    else:
        base_tracks = layers[0]['Tiles'][x][y].get('Layers', [])
        assert len(base_tracks) >= 2 and all(len(t.get('Frames', [])) == 1 for t in base_tracks)
        assert base_tracks[0]['Frames'][0]['Sheet'] == 'Reverie_Geo_01_Sol_herbe'
        terrain = {'Reverie_Geo_01_Sol_herbe','Reverie_Geo_02_Chemins_sable','Reverie_Geo_07_Terrains_mixtes'}
        assert all(t['Frames'][0]['Sheet'] in terrain for t in base_tracks)
        first = get_tile(base_tracks[0]['Frames'][0]); composed = Image.new('RGBA', (8,8))
        for t in base_tracks:
            tile = get_tile(t['Frames'][0])
            if tile:
                composed.alpha_composite(tile)
        for p in mask:
            xy = (p%8, p//8); fore = composed.getpixel(xy); under = first.getpixel(xy)
            assert fore[3] == 255 and fore[:3] in colors and grass(under) and fore != under
            assert patch.getpixel(xy) == under
        # On ne couvre jamais les falaises ni la rivière, même animée.
        for j in (1, 2):
            for track in layers[j]['Tiles'][x][y].get('Layers', []):
                for frame in track.get('Frames', []):
                    tile = get_tile(frame)
                    if tile:
                        assert all(tile.getpixel((p%8, p//8))[3] == 0 for p in mask), (key, frame['Sheet'])

assert pixels_total == part['nombre_pixels'] == 66957
print('PASS : 4908 raccords, uniquement gazon, décors et arbres protégés dans toutes les phases ; autres calques intacts.')
