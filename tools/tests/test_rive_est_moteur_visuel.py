#!/usr/bin/env python3
"""Checks Rive Est grass tile choice and native sea/cloud animation visibility."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import render_ground_moteur as renderer

AMBIANCES = {'aube': 'Aube', 'jour': 'Jour', 'crepuscule': 'Crepuscule', 'nuit': 'Nuit'}


def main() -> None:
    for amb, bank in AMBIANCES.items():
        obj = renderer.charge(f'rive_est_reverie_{amb}')
        layers = {l['Name']: l for l in obj['Layers']}
        terrain = layers['Terrain']
        path = layers['Chemin Promontoire']
        sea = layers['00_Mer_Sharpedo_Animes']

        grass_refs = []
        for col in terrain['Tiles']:
            for cell in col:
                for sub in cell.get('Layers', []):
                    for fr in sub.get('Frames', []):
                        if fr['Sheet'] == f'Destiny_Promontoire_{bank}':
                            grass_refs.append((fr['TexLoc']['X'], fr['TexLoc']['Y']))
        # Four bridge-edge cells were restored to the canonical grass atlas.
        assert len(grass_refs) == 1063, (amb, len(grass_refs))
        assert set(grass_refs) <= {(7, 0), (8, 0)}, (amb, set(grass_refs))
        # Verify the chemin retains its Rive Est-specific atlas, not canonical tiles.
        path_refs = [fr['Sheet'] for col in path['Tiles'] for cell in col
                     for sub in cell.get('Layers', []) for fr in sub.get('Frames', [])]
        assert path_refs and set(path_refs) == {f'Destiny_rive_est_reverie_{amb}'}

        animated = 0
        for col in sea['Tiles']:
            for cell in col:
                for sub in cell.get('Layers', []):
                    frames = sub.get('Frames', [])
                    if len(frames) > 1:
                        animated += 1
                        assert len(frames) == 12 and sub['FrameLength'] == 8
        assert animated == 1075, (amb, animated)
        # Animated water is revealed only where static Terrain was a pure-water
        # underlay; all such cells have a native sea tile beneath them.
        exposed = sum(1 for x, col in enumerate(terrain['Tiles'])
                      for y, cell in enumerate(col)
                      if not cell.get('Layers') and sea['Tiles'][x][y].get('Layers'))
        assert exposed >= 700, (amb, exposed)

        clouds = [entry['BG'] for entry in obj['Background']['Layers']
                  if 'NUAGES_HORIZON' in entry['BG']['BGAnim']['AnimIndex']]
        west = json.loads((ROOT / f'game/Data/Ground/falaise_promontoire_{amb}.rsground').read_text(encoding='utf-8-sig'))['Object']
        west_clouds = [entry['BG'] for entry in west['Background']['Layers']
                       if 'NUAGES_HORIZON' in entry['BG']['BGAnim']['AnimIndex']]
        assert len(clouds) == len(west_clouds) == 1
        assert clouds[0]['RepeatX'] and clouds[0]['BGMovement']['X'] == -west_clouds[0]['BGMovement']['X']

    # Confirm visible image changes, not just metadata: animated sea phase and
    # scrolling cloud layer both alter the rendered frame.
    prepared = renderer.prepare(renderer.charge('rive_est_reverie_jour'))
    im0 = np.asarray(renderer.rendu(prepared, 0)[0].convert('RGB'))
    im1 = np.asarray(renderer.rendu(prepared, int(8 * renderer.TICK_HZ / 60))[0].convert('RGB'))
    im_cloud = np.asarray(renderer.rendu(prepared, int(3 * renderer.TICK_HZ))[0].convert('RGB'))
    assert np.any(im0[320:512, :128] != im1[320:512, :128]), 'mer immobile dans le rendu'
    assert np.any(im0[:152] != im_cloud[:152]), 'nuages immobiles dans le rendu'
    print('OK : 4 ambiances, herbe canonique (1063 références), chemin intact, mer 12 phases et nuages défilants visibles.')


if __name__ == '__main__':
    main()
