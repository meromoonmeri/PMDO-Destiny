#!/usr/bin/env python3
"""Contrat couloir installé : preuve moteur 100 % + voyage traversable.

- rendu moteur tick 0 == calque sol de cuisson (runtime/calques), 0 px ;
- planche PortailCouloir_<amb>.dir installée == calque portail-ferme de
  cuisson composée sur le sol (0 px) ;
- grille d'obstacles installée : entrée -> PassageNord atteignable une
  fois le portail ouvert (le rectangle du portail est libre dans la
  grille ; l'objet PortailCouloir bloque tant qu'il est fermé).
Preuve complète éditeur (pile + portail ouvert) : tools/preuve_moteur_couloir.py
et tools/simuler_voyage_dev.py.
"""
import io
import json
import struct
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'artwork/reverie-marche-noir/version-integree-meublee-v1'
CAL = ART / 'couloir-integre/runtime/calques'
sys.path.insert(0, str(ROOT / 'tools'))
import render_ground_moteur as rgm  # noqa: E402

PORTAIL_RECT = (144, 44)


def _dir_frame0(amb: str) -> Image.Image:
    raw = (ROOT / f'game/Content/Object/PortailCouloir_{amb}.dir').read_bytes()
    ln, = struct.unpack_from('<q', raw, 0)
    strip = Image.open(io.BytesIO(raw[8:8 + ln])).convert('RGBA')
    return strip.crop((0, 0, 96, 96))


def _load(stem: str) -> dict:
    return json.loads((ROOT / f'game/Data/Ground/{stem}.rsground')
                      .read_text(encoding='utf-8-sig'))['Object']


def _cells(col: dict) -> list[tuple[int, int]]:
    return [(gx, gy) for gx in range(col['X'] // 8, (col['X'] + col['Width'] - 1) // 8 + 1)
            for gy in range(col['Y'] // 8, (col['Y'] + col['Height'] - 1) // 8 + 1)]


def test_couloir_preuve_et_voyage() -> None:
    for amb in ('jour', 'aube', 'crepuscule', 'nuit'):
        stem = f'reverie_couloir_{amb}'
        obj = _load(stem)
        rendu, orph = rgm.rendu(rgm.prepare(obj), 0)
        assert orph == 0, f'{stem} : {orph} cases orphelines'
        sol_calque = Image.open(CAL / f'{stem}_sol.png').convert('RGBA')
        assert np.array_equal(np.asarray(rendu), np.asarray(sol_calque)), \
            f'{stem} : rendu moteur != calque sol de cuisson'
        # Planche portail installée == calque de cuisson (composée sur le sol).
        x0, y0 = PORTAIL_RECT
        zone = sol_calque.crop((x0, y0, x0 + 96, y0 + 96))
        tuile_calque = Image.open(CAL / f'{stem}_portail-ferme.png').convert('RGBA')
        attendu = Image.alpha_composite(zone, tuile_calque)
        obtenu = Image.alpha_composite(zone, _dir_frame0(amb))
        assert np.array_equal(np.asarray(attendu), np.asarray(obtenu)), \
            f'{stem} : planche .dir != calque portail-ferme de cuisson'
        # Voyage : entrée -> PassageSud (fermé) et -> PassageNord (ouvert).
        grille = [[bool(obj['obstacles'][gx][gy].get('Tags'))
                   for gy in range(len(obj['obstacles'][gx]))]
                  for gx in range(len(obj['obstacles']))]
        ent = next(m for m in obj['Entities'][0]['Markers']
                   if m.get('EntName') == 'entrance')
        portail = next(o for o in obj['Entities'][0]['GroundObjects']
                       if o.get('EntName') == 'PortailCouloir')
        bloquees = set(_cells(portail['Collider']))
        nord = set(_cells(next(o for o in obj['Entities'][0]['GroundObjects']
                               if o.get('EntName') == 'PassageNord')['Collider']))
        sud = set(_cells(next(o for o in obj['Entities'][0]['GroundObjects']
                              if o.get('EntName') == 'PassageSud')['Collider']))

        def atteignable(cibles, extra_bloquees=frozenset()):
            seen, q = set(), deque()
            for c in _cells(ent['Collider']):
                if not grille[c[0]][c[1]] and c not in extra_bloquees:
                    seen.add(c)
                    q.append(c)
            while q:
                gx, gy = q.popleft()
                if (gx, gy) in cibles:
                    return True
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (gx + dx, gy + dy)
                    if 0 <= n[0] < len(grille) and 0 <= n[1] < len(grille[0]) \
                            and n not in seen and not grille[n[0]][n[1]] \
                            and n not in extra_bloquees:
                        seen.add(n)
                        q.append(n)
            return False

        assert atteignable(sud, bloquees), f'{stem} : PassageSud inaccessible (portail fermé)'
        assert atteignable(nord), f'{stem} : PassageNord inaccessible (portail ouvert)'
