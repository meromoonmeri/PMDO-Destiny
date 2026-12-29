#!/usr/bin/env python3
"""Dérive les 4 grounds d'ambiance du Marché noir depuis le ground historique.

Mission 2 : `reverie_marche_noir` (4 calques d'ambiance commutés par script)
devient le repli de compatibilité des anciennes sauvegardes. Les cartes
jouées sont désormais `reverie_marche_noir_aube`, `_jour`, `_crepuscule` et
`_nuit` (même principe que `pont_reverie_*`) : un seul calque visible chacune,
mêmes tuiles (banque `Destiny_reverie_marche_noir` inchangée), mêmes
obstacles (Bounds 8x8 de la Mission 1 inclus), mêmes entités, passages et
marqueurs.

Ce script, de façon reproductible :
- refuse un source dont le format ne se réécrit pas à l'identique
  (JSON compact, ensure_ascii=False, BOM UTF-8 conservé) ;
- copie chaque calque d'ambiance tel quel (seul `Visible` passe à True),
  ne touche ni aux `Tiles`, ni aux obstacles, ni aux entités ;
- ne change que `AssetName`, `Comment` et la liste `Layers` ;
- vérifie après écriture l'égalité profonde avec le source.

Usage : python3 tools/install_marche_noir_4_grounds.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'game/Data/Ground/reverie_marche_noir.rsground'
GROUND_DIR = ROOT / 'game/Data/Ground'

# Ordre des calques dans le ground historique (ne pas changer : les tuiles
# référencent la même banque pour les 4 ambiances).
AMBIANCES = (
    ('jour', '00 Jour — eau animée'),
    ('aube', '01 Aube — eau animée'),
    ('crepuscule', '02 Crépuscule — eau et braseros animés'),
    ('nuit', '03 Nuit — eau et braseros animés'),
)


def lire(path: Path):
    raw = path.read_bytes()
    bom = raw.startswith(b'\xef\xbb\xbf')
    doc = json.loads(raw.decode('utf-8-sig'))
    body = raw[3:] if bom else raw
    rt = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    assert rt == body, f'{path.name}: format non stable en aller-retour'
    return doc, bom


def ecrire(path: Path, doc: dict, bom: bool) -> None:
    out = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    path.write_bytes((b'\xef\xbb\xbf' if bom else b'') + out)


def variante(source: dict, moment: str, nom_calque: str, commentaire: str) -> dict:
    obj = copy.deepcopy(source)
    calques = [c for c in obj['Layers'] if c['Name'] == nom_calque]
    assert len(calques) == 1, f'calque introuvable ou dupliqué: {nom_calque}'
    calque = calques[0]
    calque['Visible'] = True
    obj['AssetName'] = f'reverie_marche_noir_{moment}'
    obj['Comment'] = commentaire
    obj['Layers'] = [calque]
    return obj


def main() -> int:
    doc, bom = lire(SOURCE)
    source = doc['Object']
    assert source['AssetName'] == 'reverie_marche_noir'
    noms = [c['Name'] for c in source['Layers']]
    assert noms == [nom for _, nom in AMBIANCES], f'calques sources inattendus: {noms}'

    for moment, nom_calque in AMBIANCES:
        asset = f'reverie_marche_noir_{moment}'
        commentaire = (
            f'Réverie · Marché noir — variante {moment} (Mission 2) ; '
            f'dérivée de reverie_marche_noir, calque unique « {nom_calque} » ; '
            'tuiles, collisions, passages et habitants identiques au source.'
        )
        derived = variante(source, moment, nom_calque, commentaire)
        # Contrôle avant écriture : seul le calque retenu (Visible=True) et
        # les métadonnées AssetName/Comment diffèrent du source.
        assert derived['obstacles'] == source['obstacles'], f'{asset}: obstacles modifiés'
        assert derived['Entities'] == source['Entities'], f'{asset}: entités modifiées'
        ref = next(c for c in source['Layers'] if c['Name'] == nom_calque)
        assert derived['Layers'][0]['Tiles'] == ref['Tiles'], f'{asset}: tuiles modifiées'
        attendu = copy.deepcopy(source)
        attendu['Layers'] = [derived['Layers'][0]]
        for cle in attendu:
            if cle not in ('AssetName', 'Comment', 'Layers'):
                assert derived[cle] == attendu[cle], f'{asset}: champ {cle} modifié'

        path = GROUND_DIR / f'{asset}.rsground'
        ecrire(path, {'Version': doc.get('Version'), 'Object': derived}, bom)
        # Relecture : format stable et contenu identique à l'objet dérivé.
        relu, _ = lire(path)
        assert relu['Object'] == derived, f'{asset}: relecture différente'
        print(f'{path.name}: 1 calque « {nom_calque} », obstacles/entités identiques au source')
    return 0


if __name__ == '__main__':
    sys.exit(main())
