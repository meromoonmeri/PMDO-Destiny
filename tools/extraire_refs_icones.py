#!/usr/bin/env python3
import io, struct, subprocess
from pathlib import Path
from PIL import Image

ROOT = '/home/user/PMDO-Destiny'
OUT = Path('/tmp/refs_icones'); OUT.mkdir(exist_ok=True)
NAMES = [
    'game/Content/Item/MegaStone.dir',
    'game/Content/Item/MegaStoneDelta.dir',
    'base/Content/Item/Orb_Pink.dir',
    'base/Content/Item/Orb_Red.dir',
    'base/Content/Item/Tera_Embleme_fairy.dir',
]
for path in NAMES:
    raw = subprocess.check_output(['git', 'show', f'HEAD:{path}'], cwd=ROOT, timeout=60)
    (plen,) = struct.unpack_from('<q', raw, 0)
    tw, th, rot, tot = struct.unpack_from('<iiii', raw, 8 + plen)
    atlas = Image.open(io.BytesIO(raw[8:8 + plen])).convert('RGBA')
    frame0 = atlas.crop((0, 0, tw, th))
    name = Path(path).stem
    # version sur fond magenta (presentation demandee), x6 nearest
    fond = Image.new('RGBA', (tw, th), (255, 0, 255, 255))
    fond.alpha_composite(frame0)
    big = fond.resize((tw * 6, th * 6), Image.NEAREST)
    dest = OUT / f'{name}_magenta_x6.png'
    big.save(dest)
    print(name, 'tile', tw, th, 'frames', tot, '->', dest)
