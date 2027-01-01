#!/usr/bin/env python3
"""Planches sur fond magenta a partir des PNG source Destiny du repo.

Source (HEAD) : art/source/objets_mega_z/png/objets/{mega_*,held_z_*}.png
               (exports des sprites au sol 14x14 des fiches Destiny)
Registre        : art/source/objets_mega_z/Registre.json (noms FR des Cristaux Z)
Catalogue       : tools/icones_mega/Catalogue-des-pierres.json (espece par Mega-Gemme)

Sorties dans artwork/icones/ :
- planche_megagemmes_destiny_48_sur_magenta.png (grille 6x8, ordre alphabetique des ids)
- planche_cristaux_z_destiny_35_sur_magenta.png (grille 7x5, ordre alphabetique des ids)
- megagemmes_sur_magenta/<id>_sur_magenta.png (un fichier par emoticone, x6)
- cristaux_z_sur_magenta/<id>_sur_magenta.png
- INVENTAIRE_PLANCHES_MEGAGEMMES_CRISTAUXZ.md (position grille -> objet)
Aucun fichier du jeu n'est modifie : lecture seule via `git show HEAD:`.
"""
import io, json, subprocess
from pathlib import Path
from PIL import Image

ROOT = Path('/home/user/PMDO-Destiny')
OUT = ROOT / 'artwork' / 'icones'
MAGENTA = (255, 0, 255, 255)
SCALE = 6
PAD = 6  # marge magenta autour de chaque sprite (avant echelle)

def git_show(path):
    return subprocess.check_output(['git', 'show', f'HEAD:{path}'], cwd=ROOT, timeout=120)

def sprite_png(item_id):
    path = f'art/source/objets_mega_z/png/objets/{item_id}.png'
    return Image.open(io.BytesIO(git_show(path))).convert('RGBA')

def on_magenta(sprite):
    w, h = sprite.size
    canvas = Image.new('RGBA', (w * SCALE, h * SCALE), MAGENTA)
    big = sprite.resize((w * SCALE, h * SCALE), Image.NEAREST)
    canvas.alpha_composite(big)
    return canvas

def build_sheet(ids, cols, dest):
    rows = (len(ids) + cols - 1) // cols
    sprites = [sprite_png(i) for i in ids]
    mw = max(s.width for s in sprites) * SCALE
    mh = max(s.height for s in sprites) * SCALE
    cw, ch = mw + 2 * PAD * SCALE // SCALE * 6, mh + 12  # marge 6px ecran autour
    cw, ch = mw + 12, mh + 12
    sheet = Image.new('RGBA', (cw * cols, ch * rows), MAGENTA)
    for idx, (item_id, spr) in enumerate(zip(ids, sprites)):
        col, row = idx % cols, idx // cols
        big = spr.resize((spr.width * SCALE, spr.height * SCALE), Image.NEAREST)
        x = col * cw + (cw - big.width) // 2
        y = row * ch + (ch - big.height) // 2
        sheet.alpha_composite(big, (x, y))
    sheet.save(dest)
    print(f'{dest.name}: {len(ids)} sprites, grille {cols}x{rows}, {sheet.width}x{sheet.height}')
    return sprites

# --- inventaires depuis le repo ---
mega_ids = sorted(p.name[:-4] for p in ROOT.glob('x') )  # placeholder ignore
import subprocess as sp
def ls(prefix):
    out = sp.check_output(['git', 'ls-files', prefix], cwd=ROOT, text=True)
    return [l.strip() for l in out.splitlines() if l.strip()]

mega_paths = ls('art/source/objets_mega_z/png/objets/mega_*.png')
z_paths = ls('art/source/objets_mega_z/png/objets/held_z_*.png')
mega_ids = sorted(Path(p).stem for p in mega_paths)
z_ids = sorted(Path(p).stem for p in z_paths)
print('mega:', len(mega_ids), 'z:', len(z_ids))

# noms
catalogue = {e['id']: e for e in json.loads(git_show('tools/icones_mega/Catalogue-des-pierres.json'))}
registre = {e['id']: e for e in json.loads(git_show('art/source/objets_mega_z/Registre.json'))['items']}

# mini descriptions FR des fiches (sert a documenter l'usage en donjon sans inventer)
def fiche_fr(item_id):
    pref = 'addons/Mega_Stones_Reverie/Data/Item'
    try:
        d = json.loads(git_show(f'{pref}/{item_id}.json'))['Object']
    except Exception:
        try:
            d = json.loads(git_show(f'base/Data/Item/{item_id}.json'))['Object']
        except Exception:
            return '', (d.get('Name', {}).get('DefaultText', '') if 'd' in dir() else '')
    nom = d.get('Name', {}).get('DefaultText', '')
    desc = d.get('Desc', {}).get('LocalTexts', {}).get('fr', '') or d.get('Desc', {}).get('DefaultText', '')
    return nom, desc

mega_dir = OUT / 'megagemmes_sur_magenta'; mega_dir.mkdir(parents=True, exist_ok=True)
z_dir = OUT / 'cristaux_z_sur_magenta'; z_dir.mkdir(parents=True, exist_ok=True)

build_sheet(mega_ids, 6, OUT / 'planche_megagemmes_destiny_48_sur_magenta.png')
build_sheet(z_ids, 7, OUT / 'planche_cristaux_z_destiny_35_sur_magenta.png')

for item_id in mega_ids:
    on_magenta(sprite_png(item_id)).save(mega_dir / f'{item_id}_sur_magenta.png')
for item_id in z_ids:
    on_magenta(sprite_png(item_id)).save(z_dir / f'{item_id}_sur_magenta.png')
print('individuels:', len(list(mega_dir.glob('*.png'))), 'mega,', len(list(z_dir.glob('*.png'))), 'z')

# --- inventaire markdown ---
lines = []
lines.append('# Planches Méga-Gemmes et Cristaux Z sur fond magenta — inventaire\n')
lines.append('Sources réelles du repo Destiny (HEAD) : `art/source/objets_mega_z/png/objets/`, noms via '
             '`tools/icones_mega/Catalogue-des-pierres.json` et `art/source/objets_mega_z/Registre.json`. '
             'Grilles lues de gauche à droite, ligne par ligne. Un fichier individuel sur magenta par '
             'émoticône est dans `megagemmes_sur_magenta/` et `cristaux_z_sur_magenta/`.\n')
lines.append('## Méga-Gemmes — 48 objets (47 Méga-Gemmes + Météorite Delta), grille 6 colonnes × 8 lignes\n')
lines.append('| # | Ligne × Colonne | Id | Objet | Pokémon (espèce) | Usage en donjon (description de la fiche) |')
lines.append('|---|---|---|---|---|---|')
for idx, item_id in enumerate(mega_ids):
    e = catalogue.get(item_id, {})
    nom_fiche, desc = fiche_fr(item_id)
    espece = e.get('espece', '')
    nom = e.get('nom') or nom_fiche or item_id
    lines.append(f"| {idx+1} | {idx//6+1}×{idx%6+1} | `{item_id}` | {nom} | {espece} | {desc} |")
lines.append('')
lines.append('## Cristaux Z — 35 objets (18 génériques de type + 17 signatures), grille 7 colonnes × 5 lignes\n')
lines.append('| # | Ligne × Colonne | Id | Cristal Z (nom FR du registre) | Type / espèce | Usage en donjon (description de la fiche) |')
lines.append('|---|---|---|---|---|---|')
for idx, item_id in enumerate(z_ids):
    e = registre.get(item_id, {})
    nom_fiche, desc = fiche_fr(item_id)
    nom = e.get('name') or nom_fiche or item_id
    detail = f"type: {e.get('element','')}"
    if e.get('kind') == 'signature':
        detail += f" — signature {e.get('species_forms', {})}"
    lines.append(f"| {idx+1} | {idx//7+1}×{idx%7+1} | `{item_id}` | {nom} | {detail} | {desc} |")
lines.append('')
lines.append('Note loot : les fiches ci-dessus décrivent l\'usage en donjon (une fois par étage pour les '
             'Méga-Gemmes ; commande Z pour les Cristaux Z). Aucun taux de spawn en donjon n\'est inventé '
             'ici : les objets sont ceux des fiches Destiny/add-on listées, à brancher dans les tables de '
             'loot existantes si l\'on veut les rendre trouvables en donjon.\n')
(OUT / 'INVENTAIRE_PLANCHES_MEGAGEMMES_CRISTAUXZ.md').write_text('\n'.join(lines), encoding='utf-8')
print('inventaire:', OUT / 'INVENTAIRE_PLANCHES_MEGAGEMMES_CRISTAUXZ.md')
