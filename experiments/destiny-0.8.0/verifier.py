#!/usr/bin/env python3
"""Contrôles statiques de la tranche expérimentale. Ne remplace pas un test jeu."""
from pathlib import Path
import io, json, struct
from PIL import Image

R = Path(__file__).resolve().parent
rows = json.loads((R / 'manifest.json').read_text(encoding='utf-8'))
assert len(rows) == 19
assert len({row['charge'] for row in rows}) == 19
for v in rows:
    for field, folder, count in [('charge', 'Particle', 64), ('pluie', 'BG', 1), ('impact', 'Particle', 76)]:
        p = R / 'Content' / folder / (v[field] + '.dir')
        raw = p.read_bytes()
        n = struct.unpack_from('<q', raw)[0]
        assert 0 < n <= len(raw) - 24, p
        im = Image.open(io.BytesIO(raw[8:8+n]))
        w, h, d, c = struct.unpack_from('<iiii', raw, n+8)
        assert c == count and d == 0 and im.size == (w*c, h), p
        assert im.getbbox() is not None, p
s = json.loads((R / 'Data/Skill/tera_blast.json').read_text(encoding='utf-8'))['Object']
assert not s['Released']
assert s['Data']['Element'] == 'normal' and s['Data']['HitRate'] == -1
assert s['HitboxAction']['Range'] == 4 and s['HitboxAction']['TargetAlignments'] == 4
assert any(x['Value'].get('Script') == 'Tera080_Preparer' for x in s['Data']['BeforeActions'])
print('OK : 57 banques et fiche expérimentale non publiée. Aucun test runtime effectué ici.')
