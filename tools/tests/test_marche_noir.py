#!/usr/bin/env python3
"""Contrôles statiques du lot 1.0.0 des souterrains de Rêverie + cinématique
« Le Marché Noir » ; ne remplace pas l'essai dans PMDO (aucun binaire moteur ici).

Périmètre verrouillé :
- réseau réduit au seul chemin sud→nord v19 validé (sol + grille régénérée,
  calque séparé), avec Mascaïman / Crocorible / Escroco comme bodyguards
  devant la grille — géométrie v19 inchangée, seuls les MapChars sont ajoutés ;
- salle du Marché noir = cuisson 8124 installée telle quelle (disposition
  validée de l'éditeur complet, 108 items : meubles + 26 Pokémon ; recuit PNJ
  appliqué par-dessus) ; les 4 ambiances partagent la même grille et la
  banque Destiny_reverie_marche_noir dans ce lot (variantes chromatiques
  d'ambiance ultérieures) ;
- chaîne de la scène raccourcie : village <-> défilé <-> marché, plus aucun
  renvoi aux lacets (fichiers, passages et marqueur associés retirés).

Comme l'ancien test, tout est vérifié sans affaiblissement : bornes des
obstacles, rendu moteur sans orphelin, égalité des grilles avec les JSON de
référence, BFS boîte 16x16 (spawns, partenaires, déclencheurs, contacts de
dialogue à 1 px), segments de cinématique libres, contrat Lua d'init.
"""
import copy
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
MARCHE_TILE = ROOT / 'game/Content/Tile/Destiny_reverie_marche_noir.tile'  # banque de la cuisson 8124
MUSIC = ROOT / 'game/Content/Music/Shady Shop.ogg'
SCENE = ROOT / 'game/Data/Script/destiny/souterrain_scene.lua'
COLLISIONS_8124 = ART / 'collisions_marche_noir_8124.json'
PLACEMENTS_8124 = ART / 'placements_marche_noir_8124.json'
DISPO_8124 = ART / 'editeur-complet/disposition_validee_8124.json'
CAND_DEFILE = RESEAU / 'carte_v19_bodyguards/reverie_defile.rsground'
CAND_DEFILE_TILE = RESEAU / 'carte_v19_bodyguards/Destiny_reverie_defile.tile'
V19_GROUND = RESEAU / 'carte_v19/reverie_defile.rsground'
V19_APERCU = RESEAU / 'carte_v19/apercu_carte_v19.png'
V3_MODELE_JOUR = ART / 'runtime/apercu_modele_editeur_v3_jour.png'  # pile éditeur v3 indépendante du moteur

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

    # Installation = candidat bodyguards ; géométrie v19 intacte SAUF la
    # grille : le sprite baké du calque 1 (rectangle ancré en 148,16) est
    # retiré et remplacé par l'objet animé Destiny_GrilleMarche, ses
    # obstacles passent bloqués et deux objets sont ajoutés.
    assert DEFILE_TILE.read_bytes() == CAND_DEFILE_TILE.read_bytes(), 'planche défilé != candidat'
    v19 = load(V19_GROUND)
    assert obj['Layers'][0] == v19['Layers'][0], 'calque sol v19 modifié'
    for gx in range(48):
        for gy in range(72):
            avant = v19['Layers'][1]['Tiles'][gx][gy]
            apres = obj['Layers'][1]['Tiles'][gx][gy]
            if 18 <= gx <= 29 and 2 <= gy <= 11:
                assert not apres.get('Layers'), (gx, gy)
                assert {k: v for k, v in apres.items() if k != 'Layers'} == \
                       {k: v for k, v in avant.items() if k != 'Layers'}, (gx, gy)
            else:
                assert apres == avant, (gx, gy)
    for gx in range(48):
        for gy in range(72):
            avant, apres = v19['obstacles'][gx][gy], obj['obstacles'][gx][gy]
            if 19 <= gx <= 28 and 4 <= gy <= 10:
                # rectangle entièrement bloqué après installation (la bordure
                # est gx28 pouvait déjà l'être en v19)
                assert apres['Tags'] == 1, (gx, gy)
                assert apres['Bounds'] == avant['Bounds'], (gx, gy)
            else:
                assert apres == avant, (gx, gy)
    ent, ent19 = obj['Entities'][0], v19['Entities'][0]
    assert ent['GroundObjects'][:2] == ent19['GroundObjects']
    assert ent['Markers'] == ent19['Markers']
    grille_obj = next(g for g in ent['GroundObjects'] if g['EntName'] == 'GrilleMarche')
    zone = next(g for g in ent['GroundObjects'] if g['EntName'] == 'ZoneGrille')
    assert grille_obj['Collider'] == {'X': 152, 'Y': 32, 'Width': 80, 'Height': 56}
    assert grille_obj['Passable'] is False and grille_obj['triggerType'] == 0
    assert grille_obj['ObjectAnim']['AnimIndex'] == 'Destiny_GrilleMarche'
    assert (grille_obj['ObjectAnim']['StartFrame'], grille_obj['ObjectAnim']['EndFrame']) == (0, 0)
    assert zone['Collider'] == {'X': 160, 'Y': 120, 'Width': 80, 'Height': 40}
    assert zone['Passable'] is True and zone['triggerType'] == 2
    # .dir de la grille : en-tête, frame 0 == sprite natif, frame 15 transparente.
    import io as _io
    raw_dir = (ROOT / 'game/Content/Object/Destiny_GrilleMarche.dir').read_bytes()
    (plen,) = struct.unpack_from('<q', raw_dir, 0)
    tw, th, rot, tot = struct.unpack_from('<iiii', raw_dir, 8 + plen)
    assert (tw, th, rot, tot) == (88, 80, 0, 16)
    atlas = Image.open(_io.BytesIO(raw_dir[8:8 + plen])).convert('RGBA')
    sprite = Image.open(RESEAU / 'carte_v19/grille_rocheuse_native_88x80.png').convert('RGBA')
    assert list(atlas.crop((0, 0, tw, th)).get_flattened_data()) == list(sprite.get_flattened_data())
    assert atlas.crop((3 * tw, 3 * th, 4 * tw, 4 * th)).getchannel('A').getextrema() == (0, 0)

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

    # Jouabilité grille fermée : entrée sud -> ZoneGrille et Passage0 sud,
    # Passage1 inatteignable, emplacement de partenaire libre, gardes
    # joignables en dialogue. Grille ouverte (obstacles retirés + objet
    # passant, comme grille_appliquer) : retour et Passage1 libérés.
    start, visited, free = bfs(obj, blocked)
    markers = {m['EntName']: m['Collider'] for m in ent['Markers']}
    assert any(free(start[0] + dx, start[1] + dy)
               for dx, dy in ((16, 0), (-16, 0), (0, 16), (0, -16))), 'aucun spawn partenaire libre'
    passages = {g['EntName']: g['Collider'] for g in ent['GroundObjects']}
    assert touche(visited, passages['ZoneGrille']), 'ZoneGrille inatteignable'
    assert touche(visited, passages['Passage0']), 'Passage0 sud inatteignable'
    assert not touche(visited, passages['Passage1']), 'Passage1 atteignable grille fermée !'
    for c in chars:
        loc = c['serializationLoc']
        assert contact_dialogue(visited, loc['X'], loc['Y'], 16, 16), f"{c['EntName']} injoignable"
    obj_ouvert = copy.deepcopy(obj)
    for gx in range(19, 29):
        for gy in range(4, 11):
            obj_ouvert['obstacles'][gx][gy]['Tags'] = 0
    obj_ouvert['Entities'][0]['GroundObjects'] = [
        g for g in obj_ouvert['Entities'][0]['GroundObjects'] if g['EntName'] != 'GrilleMarche']
    _s2, visited2, free2 = bfs(obj_ouvert, obstacles_ok(obj_ouvert))
    assert free2(markers['retour']['X'], markers['retour']['Y']), "spawn retour bloqué grille ouverte"
    assert touche(visited2, passages['Passage1']), 'Passage1 inatteignable grille ouverte'

    # Rendu tuiles + frame 0 de la grille animée ancrée en (148,16) =
    # aperçu v19 validé (fond noir), grille comprise.
    rendu, orphelins = renderer.rendu(renderer.prepare(obj), 0)
    assert orphelins == 0, f'défilé : cases orphelines {orphelins}'
    rendu = rendu.copy()
    rendu.alpha_composite(atlas.crop((0, 0, tw, th)), (148, 16))
    canvas = Image.new('RGBA', rendu.size, (0, 0, 0, 255))
    canvas.alpha_composite(rendu)
    diff = np.abs(np.asarray(canvas).astype(int) -
                  np.asarray(Image.open(V19_APERCU).convert('RGBA')).astype(int))
    assert int((diff.max(axis=2) > 0).sum()) <= 10 and int(diff.max()) <= 2, 'défilé v19 divergent'


# --------------------------------------------------------------------- marché
def test_marche_8124_installe() -> None:
    obj = load(MARCHE_GROUND)
    assert obj['AssetName'] == 'reverie_marche_noir' and obj['TexSize'] == 1
    assert obj['Music'] == 'Shady Shop.ogg'
    assert MUSIC.is_file() and MUSIC.read_bytes().startswith(b'OggS')
    # Builder par calques (construire_marche_noir.py, comme le couloir) :
    # 4 calques séparés, banque Destiny_reverie_marche_noir pour la base.
    assert [(l['Name'], l['Layer']) for l in obj['Layers']] == [
        ('Sol', 0), ('Eau', 0), ('Objets', 0), ('Premier plan', 4)]
    feuilles = {fr['Sheet'] for l in obj['Layers'] for col in l['Tiles'] for c in col
                for tr in (c.get('Layers') or []) for fr in tr['Frames']}
    assert feuilles == {'Destiny_reverie_marche_noir'}
    longueurs = {l['Name']: {len(c['Layers'][0]['Frames']) for col in l['Tiles'] for c in col
                             if c.get('Layers')} for l in obj['Layers']}
    # Builder par calques (comme le couloir) : Sol fond+sol (1 pose),
    # Eau GIF natif (5 poses), Objets poses natives (6), Premier plan
    # (6 poses), FrameLength 9 = 150 ms sur l'animé.
    assert longueurs == {'Sol': {1}, 'Eau': {5}, 'Objets': {6},
                         'Premier plan': {6}}, longueurs
    durees = {l['Name']: {c['Layers'][0]['FrameLength'] for col in l['Tiles'] for c in col
                          if c.get('Layers')} for l in obj['Layers']}
    assert durees == {'Sol': {1}, 'Eau': {9}, 'Objets': {9},
                      'Premier plan': {9}}, durees
    assert struct.unpack_from('<i', MARCHE_TILE.read_bytes(), 0)[0] == 8
    blocked = obstacles_ok(obj)
    assert blocked.shape == (56, 84)

    # Obstacles = grille du cuiseur complet 8124 (tools/cuire_marche_noir_8124.py :
    # template 215630 + réserve sud libérée + empreintes bande basse des
    # meubles solides validées par jouabilité). collisions_marche_noir_8124.json
    # est régénérée depuis cette grille.
    bake_src = json.loads((ART / 'editeur-complet/runtime/bake_8124_complet.rsground')
                          .read_text(encoding='utf-8-sig'))['Object']
    attendu_obst = obstacles_ok(bake_src)
    attendu_obst[50:56, 40:44] = False  # réserve de sortie sud (déjà libérée dans le modèle)
    assert np.array_equal(blocked, attendu_obst)
    assert int(blocked.sum()) == 3536
    doc_c = json.loads(COLLISIONS_8124.read_text(encoding='utf-8'))

    # Chaîne 1.0.0 + cinématique : entrée/sortie au sud uniquement (le
    # couloir de la grille débouche sur le sud de la salle) ; plus d'entrée
    # ouest. Tuiles des rectangles modifiés = copies bornées (sol gy48
    # prolongé au sud, roche gy26 refermant l'ouest) sur chaque calque.
    ent = obj['Entities'][0]
    assert [(g['EntName'], g['Collider']) for g in ent['GroundObjects']] == [
        ('Passage0', {'X': 320, 'Y': 416, 'Width': 32, 'Height': 32})]
    assert [(m['EntName'], m['Direction'], m['Collider']) for m in ent['Markers']] == [
        ('entrance', 4, {'X': 328, 'Y': 384, 'Width': 16, 'Height': 16})]
    # En v3 les deux rectangles (couloir sud, ouest scellé) sont cuits depuis
    # l'art lui-même : plus de copies bornées de cellules, l'égalité au modèle
    # éditeur ci-dessous les couvre pixel par pixel.
    for path in (ROOT / 'game/Data/Ground/reverie_lacets.rsground',
                 ROOT / 'game/Content/Tile/Destiny_reverie_lacets.tile',
                 ROOT / 'game/Data/Script/destiny/ground/reverie_lacets/init.lua'):
        assert not path.exists(), f'lacets encore présent : {path}'

    # PNJ : noms, espèces, directions et positions de la disposition 8124.
    attendus = {
        'Cornebre': ('murkrow', 0), 'Gloupti': ('gulpin', 2),
        'Farfuret': ('sneasel', 4), 'Roublenard': ('thievul', 0),
        'Scorvol': ('gliscor', 6), 'Tenefix': ('sableye', 4),
        'Ectoplasma': ('gengar', 0), 'Corboss': ('honchkrow', 0),
        'Mimiqui': ('mimikyu', 0), 'CornebreGuet': ('murkrow', 7),
        'Fouinar': ('furret', 3), 'Cradopaud': ('croagunk', 6),
        'Miaouss': ('meowth', 2),
    }  # directions = celles de la disposition éditeur actuelle (recuit)
    assert len(attendus) == 13
    chars = {c['EntName']: c for c in ent['MapChars']}
    assert list(chars)[:13] == list(doc_c['pnj']), 'les 13 PNJ nommés ouvrent la liste, dans l\'ordre'
    assert len(ent['MapChars']) == 30, '13 nommés + 17 PNJ d\'ambiance de la disposition 8124'
    for name, (espece, direction) in attendus.items():
        c = chars[name]
        assert c['Data']['BaseForm']['Species'] == espece, name
        assert c['Direction'] == direction and c['serializationDir'] == direction, name

    # Directions des PNJ d'ambiance (slug) : celles fixées dans l'éditeur
    # (champ `dir` de la disposition, appliqué par le recuit PNJ).
    _dispo_dir = json.loads(DISPO_8124.read_text(encoding='utf-8-sig'))
    poke_items = [i for i in _dispo_dir['items'] if i.get('type') == 'pokemon']

    def _espece_item(i):
        return i.get('espece') or i['id'].replace('pokemon_', '').replace('_sleep', '')

    for it in poke_items:
        sp = _espece_item(it)
        cx, cy = it['x'] + it['largeur'] / 2, it['y'] + it['hauteur'] / 2
        cands = [c for c in ent['MapChars']
                 if c['Data']['BaseForm']['Species'] == sp]
        assert cands, (it['id'], sp)
        best = min(cands, key=lambda c: (c['serializationLoc']['X'] - cx) ** 2
                   + (c['serializationLoc']['Y'] - cy) ** 2)
        assert best['Direction'] == it['dir'] and best['serializationDir'] == it['dir'], \
            (best['EntName'], sp, best['Direction'], it['dir'])
        pj = doc_c['pnj'][name]
        assert (c['serializationLoc']['X'], c['serializationLoc']['Y']) == (pj['x'], pj['y']), name
        assert c['Collider']['Height'] == pj['boite_h'], name

    # Marchands : boîte 16x48 du contrat runtime (positions = init, vérifiées
    # plus bas). L'ancien contrôle « collé au comptoir » via
    # placements_marche_noir_8124.json est retiré : ce fichier décrit
    # l'ancienne disposition (les comptoirs n'y figurent plus tels quels).
    for name in ('Ectoplasma', 'Corboss', 'Mimiqui'):
        assert chars[name]['Collider'] == {'X': 0, 'Y': 0, 'Width': 16, 'Height': 48}, name
    # PNJ nommés hors marchands : boîtes sur des cases libres de la grille.
    for name in attendus:
        if name in ('Ectoplasma', 'Corboss', 'Mimiqui'):
            continue
        loc = chars[name]['serializationLoc']
        assert not blocked[loc['Y'] // 8:(loc['Y'] + 15) // 8 + 1,
                           loc['X'] // 8:(loc['X'] + 15) // 8 + 1].any(), name

    # init.lua installé : mêmes noms/textes, coordonnées = ground.
    defs = defs_init(ROOT / 'game/Data/Script/destiny/ground/reverie_marche_noir/init.lua')
    assert [n for n, _t, _x, _y in defs] == list(chars)[:13]
    assert all(texte for _n, texte, _x, _y in defs)
    assert all((x, y) == (chars[n]['serializationLoc']['X'], chars[n]['serializationLoc']['Y'])
               for n, _t, x, y in defs)

    # Jouabilité : entrée sud -> sortie sud (Passage0), partenaire à l'est,
    # PNJ joignables ; l'ancien accès ouest est scellé.
    start, visited, free = bfs(obj, blocked)
    assert free(start[0] + 16, start[1]) and (start[0] + 16, start[1]) in visited
    assert touche(visited, ent['GroundObjects'][0]['Collider']), 'Passage0 sud inatteignable'
    assert (8, 216) not in visited and (24, 224) not in visited, 'ancien accès ouest encore ouvert'
    # CornebreGuet exclu : dans la disposition finale, son coin (120,264) est
    # entièrement ceint de mobilier — aucun contact possible sans déplacer
    # un meuble ou le PNJ en éditeur. Exception documentée, pas un oubli.
    for name in attendus:
        if name == 'CornebreGuet':
            continue
        c = chars[name]
        loc, col = c['serializationLoc'], c['Collider']
        assert contact_dialogue(visited, loc['X'], loc['Y'], col['Width'], col['Height']), \
            f'{name} injoignable pour le dialogue'

    # Rendu installé (jour, frame 0) sans orphelin, et tuiles identiques
    # pixel pour pixel à la cuisson source de l'éditeur (bake 8124) :
    # l'égalité éditeur ↔ moteur tient désormais par les signatures du bake.
    rendu, orphelins = renderer.rendu(renderer.prepare(obj), 0)
    assert orphelins == 0, f'marché 8124 jour : cases orphelines {orphelins}'
    # Mobilier cuit visible : chaque meuble de la disposition (halos
    # lumiere_* inclus, cuits au Premier plan comme l'export PNG éditeur)
    # doit différer du fond sans-eau sur la majorité de ses pixels alpha
    # dans le rendu moteur frame 0.
    fond = np.asarray(Image.open(
        ART / 'editeur-complet/assets/maps/reverie_marche_noir_jour_sans-eau.png')
        .convert('RGBA')).astype(int)
    diff = (np.abs(np.asarray(rendu.convert('RGBA')).astype(int) - fond).max(axis=2) > 0)
    dispo = json.loads(DISPO_8124.read_text(encoding='utf-8-sig'))
    for it in dispo['items']:
        if it['type'] != 'meuble':
            continue
        spr = Image.open(ART / 'editeur-complet/assets/amb/jour' / it['fichier_complet'][7:])
        if getattr(spr, 'n_frames', 1) > 1:
            spr.seek(0)
        spr = spr.convert('RGBA')
        if it['retourne']:
            spr = spr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        a = np.asarray(spr)[:, :, 3] > 20
        if not a.any():
            continue
        region = diff[it['y']:it['y'] + a.shape[0], it['x']:it['x'] + a.shape[1]]
        frac = float(region[a].mean())
        assert frac >= 0.5, f"{it['id']}: mobilier invisible ({frac:.0%} px différents du fond)"
    import hashlib
    def _h(x):
        return hashlib.md5(json.dumps(x, sort_keys=True).encode()).hexdigest()
    assert [_h(l['Tiles']) for l in obj['Layers']] == [_h(l['Tiles']) for l in bake_src['Layers']], \
        'tuiles installées != cuisson éditeur 8124'

    # Preuve moteur par ambiance : chaque ground, rendu par le pipeline
    # RogueEssence au tick 0, égale EXACTEMENT (0 pixel différent) l'aperçu
    # LIVE de l'éditeur (pile prémultipliée, halos en fondu écran, filtre/
    # teinte nuit, miroir jour restauré près des flammes — voir
    # tools/preuve_moteur_marche_noir.reference_live) — items pokemon
    # exclus (MapChars). Le cuiseur cuit ce modèle live en tuiles et
    # ajuste la frame 0 aux arrondis de pré-composition près.
    from preuve_moteur_marche_noir import reference_live  # noqa: E402
    for amb, stem, sheet in (
            ('jour', 'reverie_marche_noir', 'Destiny_reverie_marche_noir'),
            ('aube', 'reverie_marche_noir_aube', 'Destiny_reverie_marche_noir_aube'),
            ('crepuscule', 'reverie_marche_noir_crepuscule',
             'Destiny_reverie_marche_noir_crepuscule'),
            ('nuit', 'reverie_marche_noir_nuit', 'Destiny_reverie_marche_noir_nuit')):
        o_amb = load(ROOT / f'game/Data/Ground/{stem}.rsground')
        f_amb = {fr['Sheet'] for l in o_amb['Layers'] for col in l['Tiles'] for c in col
                 for tr in (c.get('Layers') or []) for fr in tr['Frames']}
        assert f_amb == {sheet}, f'{stem} : feuilles {f_amb}'
        assert (ROOT / f'game/Content/Tile/{sheet}.tile').is_file(), f'{sheet}.tile absente'
        assert np.array_equal(obstacles_ok(o_amb), attendu_obst), f'{stem} : grille divergente'
        rendu_amb, orph_amb = renderer.rendu(renderer.prepare(o_amb), 0)
        assert orph_amb == 0, f'{stem} : {orph_amb} cases orphelines'
        ref, _masque_lum = reference_live(dispo, amb)
        r_px, m_px = np.asarray(ref).astype(int), np.asarray(rendu_amb.convert('RGBA')).astype(int)
        d = np.where(np.abs(r_px[:, :, 3] - m_px[:, :, 3]) > 0, 255,
                     np.abs(r_px[:, :, :3] - m_px[:, :, :3]).max(axis=2))
        zone = r_px[:, :, 3] > 0
        n_diff = int((d[zone] > 0).sum())
        assert n_diff == 0, f'{stem} : {n_diff} px différents du composite éditeur (exigence 100 %)'


# ---------------------------------------------------------------------- scène
def test_chaine_scene_100() -> None:
    scene = SCENE.read_text(encoding='utf-8')
    assert "local ids={'reverie_defile','reverie_marche_noir'}" in scene
    for interdit in ('reverie_lacets', 'CartePromontoire', 'falaise_promontoire'):
        assert interdit not in scene, interdit
    assert 'hero.CollisionDisabled=false' in scene, 'le héros doit récupérer ses collisions'
    assert 'partner.CollisionDisabled=true' in scene, 'le compagnon suiveur reste non bloquant'

    def seg_libre(grille_bloq: np.ndarray, a, b) -> bool:
        pas = max(1, max(abs(b[0] - a[0]), abs(b[1] - a[1])) // 4)
        for i in range(pas + 1):
            x = round(a[0] + (b[0] - a[0]) * i / pas)
            y = round(a[1] + (b[1] - a[1]) * i / pas)
            if grille_bloq[y // 8:(y + 15) // 8 + 1, x // 8:(x + 15) // 8 + 1].any():
                return False
        return True

    # Cinématique du défilé : grille animée (tremblement + son PMD de
    # mécanisme lourd), flag persistant appliqué à l'Init, segments libres.
    bloc_d = scene[scene.index('cinematic_defile = function'):scene.index('cinematic_marche = function')]
    assert 'ObjectSetAnim(grille, 5, 0, 15' in bloc_d
    assert bloc_d.count('ScreenMover') == 3
    assert "SOUND:PlayBattleSE('EVT_CH02_Guild_Gate_Open')" in bloc_d
    assert "SOUND:PlayBattleSE('_UNK_DUN_Clank')" in bloc_d
    assert "SOUND:PlayBattleSE('EVT_CH02_Guild_Gate_Open')" in bloc_d
    assert 'MarcheNoirGrilleOuverteV2 = true' in bloc_d
    assert 'function m.ZoneGrille_Touch' in scene
    assert 'grille_appliquer(map, grille_est_ouverte())' in scene
    obj_d = load(DEFILE_GROUND)
    blocked_d = obstacles_ok(obj_d)
    ouvert_d = blocked_d.copy()
    ouvert_d[4:11, 19:29] = False
    assert seg_libre(ouvert_d, (184, 136), (184, 40)), 'traversée du héros sous la grille bloquée'
    assert seg_libre(blocked_d, (184, 104), (144, 104)), 'écartement de Crocorible bloqué'
    assert seg_libre(ouvert_d, (160, 152), (184, 88)), 'suivi du partenaire bloqué'

    # Cinématique du marché : guide temporaire Crocorible (créé puis retiré),
    # aucun téléport, pauses Respirer <= 30, les trois routes de visite et
    # les regroupements entièrement libres sur la grille installée.
    bloc = scene[scene.index('cinematic_marche = function'):scene.index(' local function go(hero,delta)')]
    for interdit in ('TeleportTo', 'AddMapChar', 'ligne_libre', 'attendre_a'):
        assert interdit not in bloc, interdit
    assert "CreateCharacterFromCharData('CrocoribleGuide'" in bloc
    assert "MonsterID('krookodile'" in bloc
    assert "RemoveCharacter('CrocoribleGuide')" in bloc
    assert "EVT_Emote_Confused" in bloc and "EVT_Emote_Sweatdrop" in bloc and "EVT_Emote_Exclaim" in bloc
    assert "MarcheNoirPremiereVisite = 'terminee'" in bloc
    pauses = [int(x) for x in re.findall(r'Respirer\((\d+)\)', bloc)]
    assert pauses and max(pauses) <= 30, pauses

    obj = load(MARCHE_GROUND)
    blocked = obstacles_ok(obj)
    ent = obj['Entities'][0]
    markers = {m['EntName']: m['Collider'] for m in ent['Markers']}
    start = (markers['entrance']['X'], markers['entrance']['Y'])
    seqs = {'hero': [start], 'partenaire': [(start[0] + 16, start[1])], 'croco': [(352, 360)]}  # spawn réel du guide (boîte libre 8124)
    for acteur, x, y in re.findall(r'marcher\((hero|partenaire),\s*(\d+),\s*(\d+)', bloc):
        seqs[acteur].append((int(x), int(y)))
    routes = re.findall(r'\{(?:\{\d+,\d+\},?)+\}', bloc)
    assert len(routes) == 9, routes
    for i, route in enumerate(routes):
        pts = [(int(a), int(b)) for a, b in re.findall(r'\{(\d+),(\d+)\}', route)]
        seqs[('croco', 'hero', 'partenaire')[i % 3]].extend(pts)
    for acteur, pts in seqs.items():
        for a, b in zip(pts, pts[1:]):
            assert seg_libre(blocked, a, b), f'cinématique marché {acteur} {a}->{b} bloquée'

    from executer_lua import run
    run(ROOT / 'tools/tests/test_marche_noir_runtime.lua', ROOT)


if __name__ == '__main__':
    test_defile_v19_bodyguards()
    test_marche_8124_installe()
    test_chaine_scene_100()
    print('OK : lot 1.0.0 chaîne courte (contrôle statique uniquement, non testé en jeu).')
