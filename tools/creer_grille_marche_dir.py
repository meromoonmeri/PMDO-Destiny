#!/usr/bin/env python3
"""Cree game/Content/Object/Destiny_GrilleMarche.dir (16 frames 88x80, levee 84px)
depuis le sprite natif du projet (carte_v19). Frame 0 = grille fermee (identique au bake),
frame 15 = transparente. Apercu composite sur le rendu du defile."""
import io, struct
from PIL import Image

ROOT = '/home/user/PMDO-Destiny/'
SPR = ROOT + 'artwork/reverie-marche-noir/version-integree-meublee-v1/reseau-souterrain-v1/carte_v19/grille_rocheuse_native_88x80.png'
OUT = ROOT + 'game/Content/Object/Destiny_GrilleMarche.dir'
spr = Image.open(SPR).convert('RGBA')
W, H = spr.size
N = 16
FRAMES = 4  # atlas 4x4

def frame(i):
    shift = round(i * 84 / (N - 1))
    f = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if shift < H:
        f.paste(spr.crop((0, shift, W, H)), (0, 0))
    return f

atlas = Image.new('RGBA', (W * FRAMES, H * FRAMES), (0, 0, 0, 0))
for i in range(N):
    atlas.paste(frame(i), ((i % FRAMES) * W, (i // FRAMES) * H))
buf = io.BytesIO()
atlas.save(buf, format='PNG')
png = buf.getvalue()
with open(OUT, 'wb') as fh:
    fh.write(struct.pack('<q', len(png)))
    fh.write(png)
    fh.write(struct.pack('<iiii', W, H, 0, N))
print('ecrit', OUT, len(png) + 24, 'octets, atlas', atlas.size)

# relecture verification
raw = open(OUT, 'rb').read()
(plen,) = struct.unpack_from('<q', raw, 0)
tw, th, rot, tot = struct.unpack_from('<iiii', raw, 8 + plen)
at = Image.open(io.BytesIO(raw[8:8 + plen])).convert('RGBA')
f0 = at.crop((0, 0, tw, th))
f15 = at.crop(((15 % FRAMES) * tw, (15 // FRAMES) * th, (15 % FRAMES + 1) * tw, (15 // FRAMES + 1) * th))
same = list(f0.getdata()) == list(spr.getdata())
transp = f15.getchannel('A').getextrema() == (0, 0)
print('header tile', tw, th, 'rot', rot, 'frames', tot, '| frame0==sprite:', same, '| frame15 transparente:', transp)

# apercu : rendu defile crop nord + frames 0/7/14/15 ancrees (148,16)
rendu = Image.open('/tmp/apercus_defile/full/reverie_defile.png').convert('RGBA')
strip = Image.new('RGBA', (W * 4 + 30, H + 8), (255, 255, 255, 255))
for k, idx in enumerate((0, 7, 14, 15)):
    base = rendu.crop((148, 16, 148 + W, 16 + H)).copy()
    fr = at.crop(((idx % FRAMES) * tw, (idx // FRAMES) * th, (idx % FRAMES + 1) * tw, (15 // FRAMES + 1) * th)) if False else \
         at.crop(((idx % FRAMES) * tw, (idx // FRAMES) * th, (idx % FRAMES + 1) * tw, (idx // FRAMES + 1) * th))
    base.alpha_composite(fr)
    strip.paste(base, (5 + k * (W + 7), 4), base)
strip.save(ROOT + 'artwork/reverie-marche-noir/version-integree-meublee-v1/cinematique_grille_apercu.png')
print('apercu:', ROOT + 'artwork/reverie-marche-noir/version-integree-meublee-v1/cinematique_grille_apercu.png')
