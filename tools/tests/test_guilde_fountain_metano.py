#!/usr/bin/env python3
"""Integrity checks for the generated East Corridor fountain and Metano loop."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from lib_tiles import read_tilesheet

ART = ROOT / 'art/guilde_destiny_reseau/couloir_est'
TILE = ROOT / 'game/Content/Tile/Destiny_Guilde_Couloir_Est_Fontaine.tile'
GROUND = ROOT / 'game/Data/Ground/guilde_destiny_couloir_est.rsground'
SHEET = 'Destiny_Guilde_Couloir_Est_Fontaine'


def main():
    manifest = json.loads((ART/'reconstruction_fontaine.json').read_text())
    assert manifest['manual_pixel_art'] is False
    assert manifest['animation']['frames'] == 4
    assert manifest['animation']['frame_length_ticks'] == 10
    assert manifest['metano_source']['reference_commit'] == 'da6c2130d641507447e6386a5e47a296e8cb4c71'

    frames = [np.array(Image.open(ART/f'fontaine_couloir_est_metano_phase_{i}.png').convert('RGBA')) for i in range(1,5)]
    assert all(a.shape == (56,64,4) for a in frames)
    # Four phases are distinct; transition 4 -> 1 is explicitly included in the cycle.
    changes = [np.any(frames[i] != frames[(i+1)%4], axis=2) for i in range(4)]
    counts = [int(m.sum()) for m in changes]
    assert all(n > 0 for n in counts), counts
    # Only the keyed pool opening changes; wood, outline, and alpha silhouettes remain fixed.
    changed = np.logical_or.reduce(changes)
    ys, xs = np.where(changed)
    assert int(xs.min()) >= 10 and int(xs.max()) <= 53
    assert int(ys.min()) >= 15 and int(ys.max()) <= 35
    assert all(np.array_equal(frames[0][:,:,3], frames[i][:,:,3]) for i in range(1,4))
    assert np.all(np.stack([f[:,:,3] for f in frames], axis=0) == frames[0][None,:,:,3])
    assert all(np.array_equal(frames[0][:,:,3], frames[i][:,:,3]) for i in range(1,4))

    tile_size, bank = read_tilesheet(TILE)
    assert tile_size == 8
    data = json.loads(GROUND.read_text(encoding='utf-8-sig'))['Object']
    layer = data['Layers'][9]['Tiles']
    selected = 0
    x0,y0 = manifest['map_tile_origin']
    for tx in range(8):
        for ty in range(7):
            cell = layer[x0+tx][y0+ty]
            layers = [l for l in cell.get('Layers',[]) if l.get('Frames') and l['Frames'][0].get('Sheet') == SHEET]
            if not layers:
                continue
            selected += 1
            anim = layers[0]
            assert anim['FrameLength'] == 10
            assert len(anim['Frames']) == 4
            for p, frame in enumerate(anim['Frames']):
                loc = frame['TexLoc']
                assert loc == {'X':tx,'Y':ty+p*7}
                assert (loc['X'],loc['Y']) in bank
                # Match stored .tile patch to the exported RGBA frame exactly.
                expected = np.array(Image.fromarray(frames[p], 'RGBA').crop((tx*8,ty*8,tx*8+8,ty*8+8)))
                expected[:,:,:3] = np.round(expected[:,:,:3].astype(np.float32) * expected[:,:,3:4] / 255).astype(np.uint8)
                got = bank[(loc['X'],loc['Y'])]
                assert got.tobytes() == Image.fromarray(expected,'RGBA').tobytes(), (tx,ty,p)
    assert selected == 51
    assert all(data['obstacles'][x][y]['Tags'] == 1 for x in range(28,32) for y in range(21,24))
    print(f'PASS: generated source, 4 distinct Metano phases; loop transitions changed pixels {counts}; {selected} animated map cells; .tile frames resolve; center collisions retained.')


if __name__ == '__main__':
    main()
