#!/usr/bin/env python3
"""Apercu levee : rendu defile sans layer1 (calque grille vide) + frames .dir ancrees (148,16)."""
import io, json, struct, sys
from pathlib import Path
from PIL import Image

ROOT = Path('/home/user/PMDO-Destiny')
sys.path.insert(0, str(ROOT / 'tools'))
import preview_maps

src = ROOT / 'game/Data/Ground/reverie_defile.rsground'
doc = json.loads(src.read_text(encoding='utf-8-sig'))
doc['Object']['Layers'][1]['Visible'] = False
tmp = Path('/tmp/reverie_defile_sans_grille.rsground')
tmp.write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')

renderer = preview_maps.GroundRenderer()
base, meta = renderer.render(tmp)  # PIL RGBA plein format
base.save('/tmp/defile_sans_layer1.png')
print('base sans layer1:', base.size)

raw = (ROOT / 'game/Content/Object/Destiny_GrilleMarche.dir').read_bytes()
(plen,) = struct.unpack_from('<q', raw, 0)
tw, th, rot, tot = struct.unpack_from('<iiii', raw, 8 + plen)
at = Image.open(io.BytesIO(raw[8:8 + plen])).convert('RGBA')

def frame(i):
    return at.crop(((i % 4) * tw, (i // 4) * th, (i % 4 + 1) * tw, (i // 4 + 1) * th))

W, H = tw, th
strip = Image.new('RGBA', (W * 4 + 30, H + 30), (255, 255, 255, 255))
for k, idx in enumerate((0, 5, 10, 15)):
    crop = base.crop((148, 16, 148 + W, 16 + H)).copy()
    crop.alpha_composite(frame(idx))
    strip.paste(crop, (5 + k * (W + 7), 4), crop)
out = ROOT / 'artwork/reverie-marche-noir/version-integree-meublee-v1/cinematique_grille_apercu_v2.png'
strip.save(out)
print('apercu v2:', out)
# aussi crop centre sans grille pour voir le fond reapparu en frame15
base.crop((120, 0, 264, 128)).save('/tmp/crop_sans_grille.png')
