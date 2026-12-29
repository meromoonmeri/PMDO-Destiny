#!/usr/bin/env python3
"""Restaure les Bounds 8x8 des obstacles du réseau souterrain de Rêverie.

Cause racine des « collisions ignorées » (Mission 1, base v0.9.8) :
le moteur (GroundMap.findWalls + AABB.Hit.Resolve) trouve les murs par
leur Tags puis résout le heurt contre GroundWall.Bounds. Une cellule
sérialisée sans Bounds vaut Rect(0,0,0,0) : elle ne bloque alors rien
en jeu, alors que les contrôles statiques sur les Tags passent au vert.
GroundMap.OnDeserialized ne recalcule jamais ces rectangles.

Ce script, de façon reproductible :
- pose Bounds={X:8*gx, Y:8*gy, Width:8, Height:8} sur chaque cellule
  qui n'en a pas (ou dont le rectangle est faux) ;
- ne touche **jamais** aux Tags, ni aux entités, calques ou tuiles ;
- refuse d'écrire un fichier dont le format d'origine ne se réécrit pas
  à l'identique (JSON compact, ensure_ascii=False, BOM éventuel conservé) ;
- vérifie après écriture que seuls des Bounds ont été ajoutés.

Portée : les trois cartes du réseau souterrain (un même make() dans
souterrain_scene) et les 4 variantes d'ambiance du marché (Mission 2,
dérivées du premier par tools/install_marche_noir_4_grounds.py, Bounds déjà
présents), dont le format est stable en aller-retour. Les ponts pont_reverie_* (autre format d'écriture, autre
route) présentent le même défaut mesuré mais demandent leur propre
migration de format avant réparation — voir le rapport de mission.

Usage : python3 tools/fix_obstacles_bounds.py [--check]
  --check : ne rien écrire, échoue si une cellule n'a pas son Bounds.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUNDS = (
    'reverie_marche_noir',
    'reverie_marche_noir_aube',
    'reverie_marche_noir_jour',
    'reverie_marche_noir_crepuscule',
    'reverie_marche_noir_nuit',
    'reverie_defile',
    'reverie_lacets',
)
TILE = 8


def lire(path: Path):
    raw = path.read_bytes()
    bom = raw.startswith(b'\xef\xbb\xbf')
    doc = json.loads(raw.decode('utf-8-sig'))
    # L'aller-retour doit être stable : sinon le fichier serait réécrit
    # dans un autre dialecte JSON et le diff deviendrait illisible.
    rt = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    assert rt == (raw[3:] if bom else raw), f'{path.name}: format non stable en aller-retour'
    return doc, bom


def ecrire(path: Path, doc: dict, bom: bool) -> None:
    out = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    path.write_bytes((b'\xef\xbb\xbf' if bom else b'') + out)


def reparer(path: Path, check_only: bool) -> int:
    doc, bom = lire(path)
    obstacles = doc['Object']['obstacles']
    tags_avant = [[cell.get('Tags') for cell in col] for col in obstacles]
    poses = 0
    for gx, column in enumerate(obstacles):
        for gy, cell in enumerate(column):
            attendu = {'X': gx * TILE, 'Y': gy * TILE, 'Width': TILE, 'Height': TILE}
            if cell.get('Bounds') != attendu:
                poses += 1
                if not check_only:
                    cell['Bounds'] = attendu
    if check_only:
        print(f'{path.name}: {poses} cellule(s) sans Bounds correct')
        return poses
    if poses:
        ecrire(path, doc, bom)
        # Relecture : seuls des Bounds ont pu changer.
        doc2 = json.loads(path.read_text(encoding='utf-8-sig'))
        obs2 = doc2['Object']['obstacles']
        for gx, column in enumerate(obs2):
            for gy, cell in enumerate(column):
                assert cell['Bounds'] == {'X': gx * TILE, 'Y': gy * TILE, 'Width': TILE, 'Height': TILE}, (gx, gy)
                assert cell.get('Tags') == tags_avant[gx][gy], (gx, gy)
    print(f'{path.name}: Bounds posés sur {poses} cellule(s), Tags inchangés')
    return poses


def main() -> int:
    check_only = '--check' in sys.argv[1:]
    total = 0
    for name in GROUNDS:
        total += reparer(ROOT / 'game/Data/Ground' / f'{name}.rsground', check_only)
    if check_only and total:
        print(f'ÉCHEC : {total} cellule(s) sans Bounds correct')
        return 1
    print('OK : Bounds des obstacles conformes au moteur')
    return 0


if __name__ == '__main__':
    sys.exit(main())
