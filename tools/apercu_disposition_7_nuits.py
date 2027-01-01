#!/usr/bin/env python3
"""Aperçus de la disposition nocturne du Marché noir (7 nuits).
Utilise le plan généré par generer_dialogues_pnj.py (plans nuit par nuit)
sur le fond nuit sans-eau de la map, avec les vraies positions de la
disposition 8124 et les sprites idle des Pokémon."""
import sys, json
sys.path.insert(0, '/home/user/PMDO-Destiny/tools')
import generer_dialogues_pnj as G
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ED = Path('/home/user/PMDO-Destiny/artwork/reverie-marche-noir/version-integree-meublee-v1/editeur-complet')
OUTD = Path('/home/user/apercus_1.0.2')
base = Image.open(ED/'assets/maps/reverie_marche_noir_nuit_sans-eau.png').convert('RGBA')
W, H = base.size
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
fontb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)

placed = G.places_depuis_disposition()
plans = G.plan_des_nuits(placed)
cat = {e['id']: e for e in json.load(open(ED/'catalogue.json', encoding='utf-8'))}

def sprite(slug):
    p = ED/f'assets/pokemon/{slug}_idle_0.gif'
    if not p.exists():
        p = ED/f'assets/pokemon/{slug}.png'
    im = Image.open(p); im.seek(0)
    return im.convert('RGBA').copy()

def taille_catalogue(espece):
    e = cat.get(f'pokemon_{espece}')
    if e and e.get('dirs') and '0' in e['dirs']:
        return e['dirs']['0']['w'], e['dirs']['0']['h']
    p = ED/f'assets/pokemon/{espece}_idle_0.gif'
    return Image.open(p).size if p.exists() else (32, 48)

def poser(canvas, slug, x, y):
    im = sprite(slug); ow, oh = im.size
    big = im.resize((ow*2, oh*2), Image.NEAREST)
    px = x + ow//2 - big.width//2
    py = y + oh - 8 - big.height
    canvas.alpha_composite(big, (px, py))

tiles = []
for n in range(1, 8):
    pl = plans[n]
    canvas = base.copy()
    pos = {}
    for pp in placed:
        pos[pp['ent']] = (pp['x'], pp['y'], pp['espece'])
    for d in pl['deplacements']:
        if d['ent'] in pos:
            esp = pos[d['ent']][2]
            pos[d['ent']] = (d['x'], d['y'], esp)
    absents = set(pl['absents'])
    drawlist = []
    for ent, (xx, yy, esp) in pos.items():
        if ent not in absents:
            drawlist.append((yy, ent, xx, esp))
    drawlist.sort()
    for yy, ent, xx, esp in drawlist:
        poser(canvas, esp, xx, yy)
    for v in pl['visiteurs']:
        poser(canvas, v['espece'], v['x'], v['y'])
    dr = ImageDraw.Draw(canvas)
    for a in pl['absents']:
        pp = next(p for p in placed if p['ent'] == a)
        ow, oh = taille_catalogue(pp['espece'])
        cx, cy = pp['x'] + ow//2, pp['y'] + oh - 8
        dr.line([(cx-9, cy-9), (cx+9, cy+9)], fill=(255, 90, 90, 255), width=3)
        dr.line([(cx-9, cy+9), (cx+9, cy-9)], fill=(255, 90, 90, 255), width=3)
    plan = pl['promeneur']
    if plan:
        pp = pos[plan['ent']]
        dr.rectangle([pp[0]-3, pp[1]-3, pp[0]+40, pp[1]+13], fill=(30, 90, 200, 255))
        dr.text((pp[0]+1, pp[1]-1), 'P', fill=(255, 255, 255, 255), font=fontb)
    sheet = Image.new('RGBA', (W, H+62), (10, 10, 16, 255))
    sheet.alpha_composite(canvas, (0, 62))
    d2 = ImageDraw.Draw(sheet)
    d2.rectangle([0, 0, W, 62], fill=(8, 8, 14, 255))
    d2.text((10, 6), f"NUIT {n} — absents (croix rouge) : {', '.join(pl['absents'])}", fill=(255, 214, 110, 255), font=fontb)
    vits = " · ".join(f"{v['nom']} chez {v['spot_de']}" for v in pl['visiteurs'])
    d2.text((10, 28), f"Visiteurs : {vits}", fill=(220, 230, 255, 255), font=font)
    deps_txt = " <-> ".join(d['ent'] for d in pl['deplacements'][:2]) if len(pl['deplacements']) >= 2 else "—"
    prom_txt = plan['ent'] if plan else "—"
    d2.text((10, 46), f"Echanges : {deps_txt}... · Promeneur (P bleu) : {prom_txt}", fill=(170, 255, 200, 255), font=font)
    sheet.convert('RGB').save(OUTD/f'disposition_nuit{n}.png')
    tiles.append(sheet.resize((504, int(504*(H+62)/W)), Image.LANCZOS))
    print(f"nuit {n} sauvée")

cw, ch = tiles[0].size
sheet2 = Image.new('RGBA', (cw*2+18, ch*4+50), (16, 14, 24, 255))
d3 = ImageDraw.Draw(sheet2)
big = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
d3.text((14, 12), "Marché noir — disposition des 7 nuits", fill=(255, 220, 120, 255), font=big)
for i, t in enumerate(tiles):
    sheet2.alpha_composite(t, (6 + (i % 2)*(cw+6), 44 + (i // 2)*(ch+6)))
note = Image.new('RGBA', (cw, ch), (30, 26, 40, 255))
dn = ImageDraw.Draw(note)
dn.text((16, 20), "Croix rouge = absent ce soir-la", fill=(255, 120, 120, 255), font=fontb)
dn.text((16, 52), "P bleu = promeneur de la nuit", fill=(150, 190, 255, 255), font=fontb)
dn.text((16, 84), "Sprites x2 pour la lisibilite,", fill=(230, 230, 230, 255), font=font)
dn.text((16, 106), "positions reelles de la disposition.", fill=(230, 230, 230, 255), font=font)
sheet2.alpha_composite(note, (6 + cw + 6, 44 + 3*(ch+6)))
sheet2.convert('RGB').save(OUTD/'disposition_7_nuits.png')
sheet2.convert('RGB').save(ED/'apercu_disposition_7_nuits.png')
print('contact sheet sauvée:', sheet2.size)
