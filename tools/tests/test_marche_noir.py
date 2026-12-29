#!/usr/bin/env python3
"""Contrôles statiques du lot 1.0.0 des souterrains de Rêverie ; ne remplace
pas l'essai dans PMDO (aucun binaire moteur ici).

Périmètre verrouillé :
- réseau réduit au seul chemin sud→nord v19 validé (sol + grille régénérée,
  calque séparé), avec Mascaïman / Crocorible / Escroco comme bodyguards
  devant la grille — géométrie v19 inchangée, seuls les MapChars sont ajoutés ;
- salle du Marché noir = disposition validée de l'éditeur complet 8124
  (37 items : 24 pièces cuites + 13 PNJ), installée en ambiance « jour » par
  défaut (les 3 autres ambiances restent des candidats artwork) ;
- chaîne de la scène raccourcie : village <-> défilé <-> marché, plus aucun
  renvoi aux lacets (fichiers, passages et marqueur associés retirés).

Comme l'ancien test, tout est vérifié sans affaiblissement : bornes des
obstacles, rendu moteur sans orphelin, égalité des grilles avec les JSON de
référence, BFS boîte 16x16 (spawns, partenaires, déclencheurs, contacts de
dialogue à 1 px), segments de cinématique libres, contrat Lua d'init.
"""
from collections import deque
import json
import re
import struct
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import render_ground_moteur as renderer  # noqa: E402

ART = ROOT / 'artwork/reverie-marche-noir/version-integree-meublee-v1'
RESEAU = ART / 'reseau-souterrain-v1'
DEFILE_GROUND = ROOT / 'game/Data/Ground/reverie_defile.rsground'
DEFILE_TILE = ROOT / 'game/Content/Tile/Destiny_reverie_defile.tile'
MARCHE_GROUND = ROOT / 'game/Data/Ground/reverie_marche_noir.rsground'
MARCHE_TILE = ROOT / 'game/Content/Tile/Destiny_reverie_marche_noir.tile'
MUSIC = ROOT / 'game/Content/Music/Shady Shop.ogg'
SCENE = ROOT / 'game/Data/Script/destiny/souterrain_scene.lua'
COLLISIONS_8124 = ART / 'collisions_marche_noir_8124.json'
PLACEMENTS_8124 = ART / 'placements_marche_noir_8124.json'
DISPO_8124 = ART / 'editeur-complet/disposition_validee_8124.json'
CAND_DEFILE = RESEAU / 'carte_v19_bodyguards/reverie_defile.rsground'
CAND_DEFILE_TILE = RESEAU / 'carte_v19_bodyguards/Destiny_reverie_defile.tile'
V19_GROUND = RESEAU / 'carte_v19/reverie_defile.rsground'
V19_APERCU = RESEAU / 'carte_v19/apercu_carte_v19.png'
MEUBLEE_JOUR = ART / 'ambiances_8124/reverie_marche_noir_jour_meublee.png'

GARDES = [('Mascaïman', 'sandile', 160, 104, 7),
          ('Crocorible', 'krookodile', 184, 104, 0),
          ('Escroco', 'krokorok', 208, 104, 1)]


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8-sig'))['Object']


def obstacles_ok(obj: dict) -> np.ndarray:
    """Tags 0/1 et Bounds 8x8 pour chaque case ; retourne la grille [gy][gx]."""
    cols = obj['obstacles']
    nx, ny = len(cols), len(cols[0])
    g = np.zeros((ny, nx), dtype=bool)
    for gx, col in enumerate(cols):
        for gy, cell in enumerate(col):
            assert cell.get('Bounds') == {'X': gx * 8, 'Y': gy * 8, 'Width': 8, 'Height': 8}, (gx, gy)
            assert cell.get('Tags') in (0, 1), (gx, gy)
            g[gy, gx] = bool(cell['Tags'])
    return g


def boites_solides(obj: dict):
    """Boîtes bloquantes : MapChars (loc + Collider) et GroundObjects non passables."""
    ent = obj['Entities'][0]
    blocs = []
    for c in ent.get('MapChars', []):
        if c.get('CollisionDisabled'):
            continue
        loc, col = c['serializationLoc'], c.get('Collider') or {}
        blocs.append((loc['X'] + col.get('X', 0), loc['Y'] + col.get('Y', 0),
                      col.get('Width', 16), col.get('Height', 16)))
    for o in ent.get('GroundObjects', []):
        if not o.get('Passable'):
            b = o['Collider']
            blocs.append((b['X'], b['Y'], b['Width'], b['Height']))
    return blocs


def bfs(obj: dict, blocked: np.ndarray):
    """Positions 16x16 (pas de 8 px) atteignables depuis le marqueur entrance."""
    nx, ny = blocked.shape[1], blocked.shape[0]
    blocs = boites_solides(obj)

    def free(x: int, y: int) -> bool:
        if not (0 <= x <= nx * 8 - 16 and 0 <= y <= ny * 8 - 16):
            return False
        if blocked[y // 8:(y + 15) // 8 + 1, x // 8:(x + 15) // 8 + 1].any():
            return False
        return not any(x < bx + bw and x + 16 > bx and y < by + bh and y + 16 > by
                       for bx, by, bw, bh in blocs)

    markers = {m['EntName']: m['Collider'] for m in obj['Entities'][0]['Markers']}
    start = (markers['entrance']['X'], markers['entrance']['Y'])
    assert free(*start), 'spawn entrance bloqué'
    visited = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
            pt = (x + dx, y + dy)
            if pt not in visited and free(*pt):
                visited.add(pt)
                q.append(pt)
    return start, visited, free


def touche(visited, collider: dict) -> bool:
    return any(x < collider['X'] + collider['Width'] and x + 16 > collider['X']
               and y < collider['Y'] + collider['Height'] and y + 16 > collider['Y']
               for x, y in visited)


def contact_dialogue(visited, x: int, y: int, w: int, h: int) -> bool:
    """Une position visiteuse dont la boîte avancée d'1 px rencontre le PNJ."""
    return any((px + dx) < x + w and (px + dx) + 16 > x
               and (py + dy) < y + h and (py + dy) + 16 > y
               for px, py in visited for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))


def defs_init(path: Path):
    txt = path.read_text(encoding='utf-8-sig')
    return [(m.group(1), m.group(2), int(m.group(3)), int(m.group(4)))
            for m in re.finditer(r'\{"([^"]+)",\s*"([^"]*)",\s*(\d+),\s*(\d+),\s*\d+,\s*\d+\}', txt)]


def rendu_tolere(obj: dict, reference: Image.Image, fond_noir: bool, minute: str) -> None:
    rendu, orphelins = renderer.rendu(renderer.prepare(obj), 0)
    assert orphelins == 0, f'{minute} : cases orphelines {orphelins}'
    if fond_noir:
        canvas = Image.new('RGBA', rendu.size, (0, 0, 0, 255))
        canvas.alpha_composite(rendu)
        rendu = canvas.convert('RGBA')
    diff = np.abs(np.asarray(rendu).astype(int) - np.asarray(reference.convert('RGBA')).astype(int))
    npx = int((diff.max(axis=2) > 0).sum())
    assert npx <= 10 and int(diff.max()) <= 2, f'{minute} : rendu divergent ({npx} px, écart {int(diff.max())})'


# --------------------------------------------------------------------- défilé
def test_defile_v19_bodyguards() -> None:
    obj = load(DEFILE_GROUND)
    assert obj['AssetName'] == 'reverie_defile' and obj['TexSize'] == 1
    assert [(l['Name'], l['Layer']) for l in obj['Layers']] == [('Sol', 0), ('Grille', 4)]
    feuilles = {fr['Sheet'] for l in obj['Layers'] for col in l['Tiles'] for c in col
                for tr in (c.get('Layers') or []) for fr in tr['Frames']}
    assert feuilles == {'Destiny_reverie_defile'}
    assert struct.unpack_from('<i', DEFILE_TILE.read_bytes(), 0)[0] == 8
    blocked = obstacles_ok(obj)
    assert blocked.shape == (72, 48)

    # Installation = candidat bodyguards au bit près ; géométrie = v19 intacte.
    assert DEFILE_GROUND.read_bytes() == CAND_DEFILE.read_bytes(), 'défilé installé != candidat bodyguards'
    assert DEFILE_TILE.read_bytes() == CAND_DEFILE_TILE.read_bytes(), 'planche défilé != candidat'
    v19 = load(V19_GROUND)
    assert obj['Layers'] == v19['Layers'], 'calques v19 modifiés par les bodyguards'
    assert obj['obstacles'] == v19['obstacles'], 'obstacles v19 modifiés par les bodyguards'
    ent, ent19 = obj['Entities'][0], v19['Entities'][0]
    assert ent['GroundObjects'] == ent19['GroundObjects']
    assert ent['Markers'] == ent19['Markers']

    # Les trois bodyguards, devant la grille (bord bas y=96), face au joueur.
    chars = ent['MapChars']
    assert [(c['EntName'], c['Data']['BaseForm']['Species'], c['serializationLoc']['X'],
             c['serializationLoc']['Y'], c['Direction']) for c in chars] == GARDES
    for c, (_n, _s, x, y, d) in zip(chars, GARDES):
        assert c['serializationDir'] == d
        assert c['Data']['BaseForm'] == {'Species': c['Data']['BaseForm']['Species'], 'Form': 0,
                                         'Skin': 'normal', 'Gender': 0}
        assert c['Collider'] == {'X': 0, 'Y': 0, 'Width': 16, 'Height': 16}
        assert not c.get('CollisionDisabled')
        assert not blocked[y // 8:(y + 15) // 8 + 1, x // 8:(x + 15) // 8 + 1].any(), c['EntName']

    # init.lua du défilé : mêmes noms/coordonnées que le ground.
    defs = defs_init(ROOT / 'game/Data/Script/destiny/ground/reverie_defile/init.lua')
    assert [(n, x, y) for n, _t, x, y in defs] == [(c['EntName'], c['serializationLoc']['X'],
                                                    c['serializationLoc']['Y']) for c in chars]
    assert all(texte for _n, texte, _x, _y in defs)

    # Jouabilité : entrée sud -> Passage1 malgré les gardes, retour libre,
    # un emplacement de partenaire libre, gardes joignables en dialogue.
    start, visited, free = bfs(obj, blocked)
    markers = {m['EntName']: m['Collider'] for m in ent['Markers']}
    assert free(markers['retour']['X'], markers['retour']['Y']), 'spawn retour bloqué'
    assert any(free(start[0] + dx, start[1] + dy)
               for dx, dy in ((16, 0), (-16, 0), (0, 16), (0, -16))), 'aucun spawn partenaire libre'
    passages = {g['EntName']: g['Collider'] for g in ent['GroundObjects']}
    assert touche(visited, passages['Passage1']), 'Passage1 (grille) inatteignable'
    assert touche(visited, passages['Passage0']), 'Passage0 sud inatteignable'
    for c in chars:
        loc = c['serializationLoc']
        assert contact_dialogue(visited, loc['X'], loc['Y'], 16, 16), f"{c['EntName']} injoignable"

    # Rendu = aperçu v19 validé (fond noir), grille comprise.
    rendu_tolere(obj, Image.open(V19_APERCU), fond_noir=True, minute='défilé v19')


# --------------------------------------------------------------------- marché
def test_marche_8124_installe() -> None:
    obj = load(MARCHE_GROUND)
    assert obj['AssetName'] == 'reverie_marche_noir' and obj['TexSize'] == 1
    assert obj['Music'] == 'Shady Shop.ogg'
    assert MUSIC.is_file() and MUSIC.read_bytes().startswith(b'OggS')
    assert [(l['Name'], l['Layer']) for l in obj['Layers']] == [('Sol', 0), ('Eau', 0), ('Premier plan', 4)]
    feuilles = {fr['Sheet'] for l in obj['Layers'] for col in l['Tiles'] for c in col
                for tr in (c.get('Layers') or []) for fr in tr['Frames']}
    assert feuilles == {'Destiny_reverie_marche_noir'}
    longueurs = {l['Name']: {len(c['Layers'][0]['Frames']) for col in l['Tiles'] for c in col
                             if c.get('Layers')} for l in obj['Layers']}
    assert longueurs == {'Sol': {1}, 'Eau': {5}, 'Premier plan': {4}}, longueurs
    durees = {l['Name']: {c['Layers'][0]['FrameLength'] for col in l['Tiles'] for c in col
                          if c.get('Layers')} for l in obj['Layers']}
    assert durees == {'Sol': {1}, 'Eau': {11}, 'Premier plan': {3}}, durees
    assert struct.unpack_from('<i', MARCHE_TILE.read_bytes(), 0)[0] == 8
    blocked = obstacles_ok(obj)
    assert blocked.shape == (56, 84)

    # Grille d'obstacles = référence 8124 (2835/4704 bloquées).
    doc_c = json.loads(COLLISIONS_8124.read_text(encoding='utf-8'))
    grille = np.array([[ch == '1' for ch in row] for row in doc_c['grille']])
    assert grille.shape == (56, 84) and np.array_equal(blocked, grille)

    # Chaîne 1.0.0 : seule la sortie ouest subsiste (plus de sud vers les lacets).
    ent = obj['Entities'][0]
    assert [(g['EntName'], g['Collider']) for g in ent['GroundObjects']] == [
        ('Passage0', {'X': 8, 'Y': 192, 'Width': 24, 'Height': 64})]
    assert [(m['EntName'], m['Direction'], m['Collider']) for m in ent['Markers']] == [
        ('entrance', 6, {'X': 56, 'Y': 216, 'Width': 16, 'Height': 16})]
    for path in (ROOT / 'game/Data/Ground/reverie_lacets.rsground',
                 ROOT / 'game/Content/Tile/Destiny_reverie_lacets.tile',
                 ROOT / 'game/Data/Script/destiny/ground/reverie_lacets/init.lua'):
        assert not path.exists(), f'lacets encore présent : {path}'

    # PNJ : noms, espèces, directions et positions de la disposition 8124.
    dispo = json.loads(DISPO_8124.read_text(encoding='utf-8'))
    attendus = {}
    for q in dispo['items']:
        if q['id'].startswith('pokemon_'):
            attendus[q['extra']['npc']] = (q['id'][len('pokemon_'):], q['extra'].get('dir', 0))
    assert len(attendus) == 13
    chars = {c['EntName']: c for c in ent['MapChars']}
    assert list(chars) == list(doc_c['pnj']), 'ordre/noms des 13 PNJ'
    for name, c in chars.items():
        espece, direction = attendus[name]
        assert c['Data']['BaseForm']['Species'] == espece, name
        assert c['Direction'] == direction and c['serializationDir'] == direction, name
        pj = doc_c['pnj'][name]
        assert (c['serializationLoc']['X'], c['serializationLoc']['Y']) == (pj['x'], pj['y']), name
        assert c['Collider']['Height'] == pj['boite_h'], name

    # Marchands : boîte 16x48 collée à la face avant de leur comptoir 8124,
    # entièrement dans les cases bloquées du comptoir.
    placements = {i['id']: i for i in json.loads(PLACEMENTS_8124.read_text(encoding='utf-8'))['items']}
    for name, pid in (('Ectoplasma', 'ectoplasma_comptoir'), ('Corboss', 'corboss_comptoir'),
                      ('Mimiqui', 'mimiqui_comptoir')):
        c = chars[name]
        assert c['Collider'] == {'X': 0, 'Y': 0, 'Width': 16, 'Height': 48}, name
        cells = placements[pid]['collision']['cellules']
        front = (max(gy for _gx, gy in cells) + 1) * 8
        loc = c['serializationLoc']
        assert loc['Y'] + 48 == front, f'{name} non collé au comptoir'
        assert placements[pid]['collision']['x_px'][0] <= loc['X'] and loc['X'] + 16 <= placements[pid]['collision']['x_px'][1]
        assert all(blocked[gy, gx] for gx in range(loc['X'] // 8, (loc['X'] + 15) // 8 + 1)
                   for gy in range(loc['Y'] // 8, (loc['Y'] + 47) // 8 + 1)), name
    # Hors marchands : boîtes sur des cases libres de la grille.
    for name, c in chars.items():
        if name in ('Ectoplasma', 'Corboss', 'Mimiqui'):
            continue
        loc = c['serializationLoc']
        assert not blocked[loc['Y'] // 8:(loc['Y'] + 15) // 8 + 1,
                           loc['X'] // 8:(loc['X'] + 15) // 8 + 1].any(), name

    # init.lua installé : mêmes noms/textes, coordonnées = ground.
    defs = defs_init(ROOT / 'game/Data/Script/destiny/ground/reverie_marche_noir/init.lua')
    assert [n for n, _t, _x, _y in defs] == list(chars)
    assert all(texte for _n, texte, _x, _y in defs)
    assert all((x, y) == (chars[n]['serializationLoc']['X'], chars[n]['serializationLoc']['Y'])
               for n, _t, x, y in defs)

    # Jouabilité : entrée -> sortie ouest, partenaire à l'est, PNJ joignables.
    start, visited, free = bfs(obj, blocked)
    assert free(start[0] + 16, start[1]) and (start[0] + 16, start[1]) in visited
    assert touche(visited, ent['GroundObjects'][0]['Collider']), 'Passage0 ouest inatteignable'
    for name, c in chars.items():
        loc, col = c['serializationLoc'], c['Collider']
        assert contact_dialogue(visited, loc['X'], loc['Y'], col['Width'], col['Height']), \
            f'{name} injoignable pour le dialogue'

    # Rendu installé (jour) = map meublée 8124 jour, premier plan frame 0.
    rendu_tolere(obj, Image.open(MEUBLEE_JOUR), fond_noir=False, minute='marché 8124 jour')


# ---------------------------------------------------------------------- scène
def test_chaine_scene_100() -> None:
    scene = SCENE.read_text(encoding='utf-8')
    assert "local ids={'reverie_defile','reverie_marche_noir'}" in scene
    for interdit in ('reverie_lacets', 'CartePromontoire', 'falaise_promontoire'):
        assert interdit not in scene, interdit
    assert 'hero.CollisionDisabled=false' in scene, 'le héros doit récupérer ses collisions'
    assert 'partner.CollisionDisabled=true' in scene, 'le compagnon suiveur reste non bloquant'

    # Cinématique d'entrée : hôte = Cornebre existant, aucun téléport ni
    # création de personnage, pauses <= 30 frames, poste final = spawn 8124,
    # segments libres sur la grille installée.
    bloc = scene[scene.index('cinematic_marche = function'):scene.index(' local function go(hero,delta)')]
    assert "local corb = CH('Cornebre')" in bloc
    for interdit in ('TeleportTo', 'CreateCharacter', 'AddMapChar', 'RemoveCharacter',
                     'CollisionDisabled', 'ligne_libre', 'attendre_a'):
        assert interdit not in bloc, interdit
    assert 'marcher(corb, 256, 200' in bloc, 'Cornebre doit regagner son poste (256,200)'
    pauses = [int(x) for x in re.findall(r'Respirer\((\d+)\)', bloc)]
    assert pauses and max(pauses) <= 30, pauses

    obj = load(MARCHE_GROUND)
    blocked = obstacles_ok(obj)
    ent = obj['Entities'][0]
    markers = {m['EntName']: m['Collider'] for m in ent['Markers']}
    start = (markers['entrance']['X'], markers['entrance']['Y'])
    corb = next(c for c in ent['MapChars'] if c['EntName'] == 'Cornebre')['serializationLoc']
    seqs = {'hero': [start], 'partenaire': [(start[0] + 16, start[1])],
            'corb': [(corb['X'], corb['Y'])]}
    for acteur, x, y in re.findall(r'marcher\((hero|partenaire|corb),\s*(\d+),\s*(\d+)', bloc):
        seqs[acteur].append((int(x), int(y)))

    def boite_libre(x: int, y: int) -> bool:
        if not (0 <= x <= 84 * 8 - 16 and 0 <= y <= 56 * 8 - 16):
            return False
        return not blocked[y // 8:(y + 15) // 8 + 1, x // 8:(x + 15) // 8 + 1].any()

    for acteur, pts in seqs.items():
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            pas = max(1, max(abs(x2 - x1), abs(y2 - y1)) // 4)
            mauvais = [(round(x1 + (x2 - x1) * i / pas), round(y1 + (y2 - y1) * i / pas))
                       for i in range(pas + 1)]
            mauvais = [p for p in mauvais if not boite_libre(*p)]
            assert not mauvais, f'cinématique {acteur} {(x1, y1)}->{(x2, y2)} bloquée en {mauvais[:1]}'

    from executer_lua import run
    run(ROOT / 'tools/tests/test_marche_noir_runtime.lua', ROOT)


if __name__ == '__main__':
    test_defile_v19_bodyguards()
    test_marche_8124_installe()
    test_chaine_scene_100()
    print('OK : lot 1.0.0 chaîne courte (contrôle statique uniquement, non testé en jeu).')
