#!/usr/bin/env python3
"""Étang du Doyen : les 2 layers supplémentaires « objets » du .rsground Drive
(Layer 9 / Layer 10) doivent être présents dans les 4 ambiances, avec le filtre
d'ambiance appliqué aux sheets (suffixes *_FILTRE), les 3 GroundObjects propagés,
et les nouvelles sheets déclarées dans game/Content/Tile/index.idx (sinon le
moteur retombe sur la sheet d'erreur noire : GraphicsManager.GetTile).

Régénération : tools/propager_etang_objets_ambiances.py puis
tools/maj_index_tile_etang.py (mode par défaut).
"""
from __future__ import annotations

import json
import mmap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GROUND = ROOT / 'game/Data/Ground'
TILE = ROOT / 'game/Content/Tile'
AMBIANCES = ('jour', 'aube', 'crepuscule', 'nuit')
SUFFIXE = {'jour': '', 'aube': '_AUBE_FILTRE', 'crepuscule': '_CREP_FILTRE', 'nuit': '_NUIT_FILTRE'}
BASES = ('Reverie_Town_Animation_Tileset', 'Reverie_Town_Objects',
         'PMD_TREES', 'Reverie_Geo_14_Paysages_composites')


def carte(amb: str) -> dict:
    return json.loads((GROUND / f'etangdudoyen_{amb}.rsground').read_text(encoding='utf-8'))['Object']


def sheets_des_layers(obj: dict, indices) -> set:
    out = set()
    for li in indices:
        for col in obj['Layers'][li]['Tiles']:
            for t in col:
                if not t:
                    continue
                for lay in t.get('Layers') or []:
                    for fr in lay.get('Frames') or []:
                        if fr.get('Sheet'):
                            out.add(fr['Sheet'])
    return out


def main() -> None:
    obstacles_ref = None
    for amb in AMBIANCES:
        obj = carte(amb)
        assert len(obj['Layers']) == 11, (amb, len(obj['Layers']))
        assert [obj['Layers'][i]['Name'] for i in (9, 10)] == ['Layer 9', 'Layer 10']
        for li in (9, 10):
            grille = obj['Layers'][li]['Tiles']
            assert len(grille) == 96 and len(grille[0]) == 72, (amb, li)
        attendues = {b + SUFFIXE[amb] for b in BASES}
        assert sheets_des_layers(obj, (9, 10)) == attendues, (amb, sheets_des_layers(obj, (9, 10)))
        assert len(obj['Entities'][0].get('GroundObjects') or []) == 3, amb
        # Filtre d'ambiance aussi sur les objets (tentes/panneau) : sheets *_FILTRE dédiées.
        idx_attendus = tuple(b + SUFFIXE[amb] for b in ('Tent', 'Tent', 'Sign'))
        idx_reels = tuple((g.get('ObjectAnim') or {}).get('AnimIndex')
                            for g in obj['Entities'][0]['GroundObjects'])
        assert idx_reels == idx_attendus, (amb, idx_reels)
        for s in set(idx_attendus):
            assert (ROOT / 'game/Content/Object' / f'{s}.dir').exists(), (amb, s)
        assert obj.get('Music') == 'Luminous Spring.ogg', amb
        noms = [m.get('EntName') for m in obj['Entities'][0].get('Markers') or []]
        assert noms == ['Main_Entrance_Marker', 'entrance', 'centre_pierre', 'grand_doyen'], (amb, noms)
        if obstacles_ref is None:
            obstacles_ref = obj['obstacles']
        assert obj['obstacles'] == obstacles_ref, amb
        for s in attendues:
            assert (TILE / f'{s}.tile').exists(), (amb, s)
    # Déclaration dans Tile/index.idx (recherche binaire des noms de sheets).
    with open(TILE / 'index.idx', 'rb') as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        for amb in ('aube', 'crepuscule', 'nuit'):
            for b in BASES:
                nom = (b + SUFFIXE[amb]).encode('utf-8')
                assert mm.find(nom) >= 0, nom
        mm.close()
    print('test_etang_objets_ambiances: OK (4 ambiances, filtre *_FILTRE, GO=3, index.idx)')


if __name__ == '__main__':
    main()
