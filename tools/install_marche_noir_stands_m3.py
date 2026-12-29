#!/usr/bin/env python3
"""Mission 3 (v1) : stands du Marché noir en objets indépendants.

Avant : bustes des marchands et comptoirs peints dans les tuiles du fond
(4 calques du legacy, 1 par variante). Après :
- les rectangles des stands dans les tuiles sont reconstruits en miroir
  depuis les bandes de grotte voisines (aucune autre tuile n'est touchée) ;
- chaque marchand a, sur le même tapis derrière son comptoir :
  * un tapis PMU (`Guilde_Imm_pmu_tapis_*`, déjà dans le dépôt),
  * son buste frontal en objet (`Destiny_Marche_Buste_*`, emballés depuis
    les PNG fournis par l'auteur au format `.dir` du projet),
  * un comptoir PMU (`Guilde_PMU_Cpt_*`, déjà dans le dépôt), tactile :
    le toucher depuis le sud déclenche le dialogue du marchand
    (voir `destiny/marche_noir_scene.lua`, `brancher_comptoir`) ;
- les MapChars des 3 marchands sont repositionnés derrière leur buste
  (ils restent les acteurs des dialogues et de la cinématique, mais leur
  sprite chibi est masqué par le buste, dessiné après eux).

Les obstacles (Tags/Bounds) ne sont pas modifiés : les cellules des
anciens comptoirs restent bloquées, le joueur interagit depuis le sud.
Applicable au legacy (4 calques) comme aux 4 variantes ; idempotent.

Usage : python3 tools/install_marche_noir_stands_m3.py
"""
from __future__ import annotations

import copy
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUND_DIR = ROOT / 'game/Data/Ground'
OBJECT_DIR = ROOT / 'game/Content/Object'

# Rectangles des stands dans la grille (gx0, gx1, gy0, gy1 inclus), bandes
# donneuses propres en miroir (colonnes), et layout des objets.
# base_y : bord sud de l'ancien comptoir (interaction depuis le sud).
STANDS = (
    {
        'vendeur': 'Ectoplasma', 'cx': 160, 'base_y': 184,
        'rect': (11, 27, 8, 23), 'donneur': (0, 10),
        'buste': 'Destiny_Marche_Buste_Ectoplasma',
        'comptoir': 'Guilde_PMU_Cpt_151',
        'tapis': 'Guilde_Imm_tapis_embleme_amethyste',
    },
    {
        'vendeur': 'Corboss', 'cx': 336, 'base_y': 160,
        'rect': (35, 49, 6, 20), 'donneur': (28, 34),
        'buste': 'Destiny_Marche_Buste_Corboss',
        'comptoir': 'Guilde_PMU_Cpt_153',
        'tapis': 'Guilde_Imm_tapis_embleme_rubis',
    },
    {
        'vendeur': 'Mimikyu', 'cx': 536, 'base_y': 184,
        'rect': (58, 77, 8, 23), 'donneur': (78, 83),
        'buste': 'Destiny_Marche_Buste_Mimikyu',
        'comptoir': 'Guilde_PMU_Cpt_156',
        'tapis': 'Guilde_Imm_tapis_embleme_saphir',
    },
)
# Le MapChar de Mimiqui s'appelle « Mimikyu » dans les entités.
NOMS_MAPCHAR = {'Mimikyu': 'Mimiqui'}
GROUNDS = (
    'reverie_marche_noir',
    'reverie_marche_noir_aube',
    'reverie_marche_noir_jour',
    'reverie_marche_noir_crepuscule',
    'reverie_marche_noir_nuit',
)


def lire(path: Path):
    raw = path.read_bytes()
    bom = raw.startswith(b'\xef\xbb\xbf')
    doc = json.loads(raw.decode('utf-8-sig'))
    body = raw[3:] if bom else raw
    rt = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    assert rt == body, f'{path.name}: format non stable en aller-retour'
    return doc, bom


def ecrire(path: Path, doc: dict, bom: bool) -> None:
    out = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    path.write_bytes((b'\xef\xbb\xbf' if bom else b'') + out)


def dims_dir(nom: str) -> tuple[int, int]:
    raw = (OBJECT_DIR / f'{nom}.dir').read_bytes()
    n = struct.unpack_from('<q', raw)[0]
    assert len(raw) == 8 + n + 16, f'{nom}.dir: format inattendu'
    w, h, d, f = struct.unpack_from('<iiii', raw, 8 + n)
    assert d == 0 and f == 1 and w > 0 and h > 0, f'{nom}.dir: en-tête inattendu'
    return w, h


def segment_opaque(rect: tuple, gy: int, cote: str, opaque: list) -> list:
    """Cellules donneuses contiguës et opaques d'un côté du rectangle."""
    gx0, gx1, _, _ = rect
    seg = []
    gx = gx0 - 1 if cote == 'gauche' else gx1 + 1
    pas = -1 if cote == 'gauche' else 1
    while 0 <= gx < len(opaque) and opaque[gx][gy]:
        if any(r[0] <= gx <= r[1] and r[2] <= gy <= r[3] for r in RECTANGLES):
            break
        seg.append(gx)
        gx += pas
    return seg


def colonne_miroir(gx: int, rect_l: int, segment: list) -> int:
    largeur = len(segment)
    phase = (gx - rect_l) % (2 * largeur)
    indice = phase if phase < largeur else 2 * largeur - 1 - phase
    return segment[indice]


def remplir_fond(layer: dict, opaque: list) -> None:
    tiles = layer['Tiles']
    snapshot = copy.deepcopy(tiles)
    for stand in STANDS:
        gx0, gx1, gy0, gy1 = stand['rect']
        for gy in range(gy0, gy1 + 1):
            seg_g = segment_opaque(stand['rect'], gy, 'gauche', opaque)
            seg_d = segment_opaque(stand['rect'], gy, 'droite', opaque)
            segment = seg_g if len(seg_g) >= len(seg_d) else seg_d
            assert segment, f'aucune bande opaque pour {stand["vendeur"]} ligne {gy}'
            for gx in range(gx0, gx1 + 1):
                tiles[gx][gy] = copy.deepcopy(snapshot[colonne_miroir(gx, gx0, segment)][gy])


RECTANGLES = [stand['rect'] for stand in STANDS]


def gabarit_objet(entities: list) -> dict:
    for obj in entities[0].get('GroundObjects', []):
        if obj.get('EntName') == 'Passage0':
            return copy.deepcopy(obj)
    raise AssertionError('gabarit Passage0 introuvable')


def nouvel_objet(gabarit: dict, nom: str, anim: str, declencheur: int,
                 passable: bool, ordre: int, collider: dict, draw_offset: dict) -> dict:
    obj = copy.deepcopy(gabarit)
    obj['EntName'] = nom
    obj['triggerType'] = declencheur
    obj['Passable'] = passable
    obj['EntOrder'] = ordre
    obj['Collider'] = collider
    obj['DrawOffset'] = draw_offset
    obj['ObjectAnim']['AnimIndex'] = anim
    obj['CurrentAnim'] = copy.deepcopy(obj['ObjectAnim'])
    return obj


def installer_stands(obj: dict) -> None:
    entities = obj['Entities'][0]
    gabarit = gabarit_objet(obj['Entities'])
    noms_ajoutes = {f'{prefixe}{stand["vendeur"]}'
                    for stand in STANDS for prefixe in ('Tapis', 'Buste', 'Comptoir')}
    entities['GroundObjects'] = [o for o in entities.get('GroundObjects', [])
                                 if o.get('EntName') not in noms_ajoutes]

    for stand in STANDS:
        cx, base_y = stand['cx'], stand['base_y']
        w_tapis, h_tapis = dims_dir(stand['tapis'])
        w_buste, h_buste = dims_dir(stand['buste'])
        w_cpt, h_cpt = dims_dir(stand['comptoir'])

        # Tapis : à plat au sol, dessiné en premier (nord).
        col_tapis = {'X': cx - 32, 'Y': base_y - 56, 'Width': 64, 'Height': 40}
        off_tapis = {'X': (cx - w_tapis // 2) - col_tapis['X'],
                     'Y': (base_y - 52) - col_tapis['Y']}
        entities['GroundObjects'].append(nouvel_objet(
            gabarit, f"Tapis{stand['vendeur']}", stand['tapis'], 0, True, -10,
            col_tapis, off_tapis))

        # Buste : bas du sprite juste derrière le comptoir, collision propre.
        col_buste = {'X': cx - 24, 'Y': base_y - 32, 'Width': 48, 'Height': 16}
        off_buste = {'X': (cx - w_buste // 2) - col_buste['X'],
                     'Y': (base_y - 8 - h_buste) - col_buste['Y']}
        entities['GroundObjects'].append(nouvel_objet(
            gabarit, f"Buste{stand['vendeur']}", stand['buste'], 0, False, 0,
            col_buste, off_buste))

        # Comptoir PMU : devant le buste, tactile (dialogue depuis le sud).
        col_cpt = {'X': cx - 32, 'Y': base_y - 8, 'Width': 64, 'Height': 16}
        off_cpt = {'X': (cx - w_cpt // 2) - col_cpt['X'],
                   'Y': (base_y - 48) - col_cpt['Y']}
        entities['GroundObjects'].append(nouvel_objet(
            gabarit, f"Comptoir{stand['vendeur']}", stand['comptoir'], 2, False, 10,
            col_cpt, off_cpt))

        # MapChar du marchand : derrière le buste (masqué), acteur conservé.
        nom_char = NOMS_MAPCHAR.get(stand['vendeur'], stand['vendeur'])
        char = next(c for c in entities['MapChars'] if c['EntName'] == nom_char)
        char['serializationLoc'] = {'X': cx - 8, 'Y': base_y - 48}
        char['serializationDir'] = 0
        char['Direction'] = 0


def transformer(path: Path) -> None:
    doc, bom = lire(path)
    obj = doc['Object']
    avant_obstacles = copy.deepcopy(obj['obstacles'])
    sys.path.insert(0, str(ROOT / 'tools'))
    import render_ground_moteur as renderer
    import numpy as np
    for i, layer in enumerate(obj['Layers']):
        apercu = copy.deepcopy(obj)
        for j, autre in enumerate(apercu['Layers']):
            autre['Visible'] = j == i
        image, _ = renderer.rendu(renderer.prepare(apercu), 0)
        alpha = np.asarray(image.convert('RGBA'))[:, :, 3]
        opaque = [[bool(np.all(alpha[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8] >= 250))
                   for gy in range(56)] for gx in range(84)]
        remplir_fond(layer, opaque)
    installer_stands(obj)
    assert obj['obstacles'] == avant_obstacles, f'{path.name}: obstacles modifiés'
    ecrire(path, doc, bom)
    relu, _ = lire(path)
    assert relu['Object']['obstacles'] == avant_obstacles
    print(f'{path.name}: fond reconstruit, 9 objets posés, obstacles inchangés')


def main() -> int:
    for nom in GROUNDS:
        transformer(GROUND_DIR / f'{nom}.rsground')
    return 0


if __name__ == '__main__':
    sys.exit(main())
