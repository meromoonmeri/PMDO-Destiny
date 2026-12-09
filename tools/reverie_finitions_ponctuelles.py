#!/usr/bin/env python3
"""Finitions ponctuelles de Réverie Town signalées en jeu.

- Café : les socles des deux piliers de l'entrée étaient rognés côté porte (la banque d'origine
  n'a pas les tuiles intérieures) ; leur moitié intérieure est redessinée par symétrie autour de
  l'axe du pilier, et l'interstice de 4 pixels d'herbe entre la porte et le tapis est comblé par
  le prolongement du tapis (banque `Destiny_Reverie_Cafe_Pieds`, 8 tuiles posées sur le calque 6).
- Lisière du lac nord-ouest (colonne 49, lignes 38..46) : tronçon de liane et franges de sable
  sans suite, retirés.
- Monticule rogné avec caillou flottant (colonnes 92..95, lignes 344..347) : retiré, collisions
  rendues à l'herbe.
- Rocher rogné posé par la passe des décors en (122, 360) : retiré.

`annuler(layers)` / `annuler_obstacles(obstacles, nom)` rétablissent les cases d'origine ;
`sans(raw, nom)` renvoie la carte d'avant, pour les tests historiques.
"""
from __future__ import annotations
import copy, gzip, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTE = ROOT / 'tools/reverie_finitions_ponctuelles.json.gz'
BANQUE = 'Destiny_Reverie_Cafe_Pieds'


def charger() -> dict:
    return json.loads(gzip.decompress(MANIFESTE.read_bytes()))


def annuler(layers: list, donnees: dict | None = None) -> list:
    donnees = donnees or charger()
    for i, x, y, avant, _ in donnees['cellules']:
        layers[i]['Tiles'][x][y] = copy.deepcopy(avant)
    return layers


def annuler_obstacles(obstacles: list, nom: str, donnees: dict | None = None) -> list:
    donnees = donnees or charger()
    for x, y, avant, _ in donnees['obstacles'][nom.removesuffix('.rsground').removesuffix('.gz')]:
        obstacles[x][y]['Tags'] = avant
    return obstacles


def sans(raw: bytes, nom: str, donnees: dict | None = None) -> bytes:
    donnees = donnees or charger()
    nom = nom.removesuffix('.rsground').removesuffix('.gz')
    oa = raw.index(b'"obstacles":') + 12
    texte = raw[oa:].decode('utf-8')
    obstacles, fin = json.JSONDecoder().raw_decode(texte)
    ob = oa + len(texte[:fin].encode('utf-8'))
    a = raw.index(b'"Layers":') + 9
    b = raw.index(b',"AssetName":', a)
    layers = json.loads(raw[a:b])
    annuler_obstacles(obstacles, nom, donnees)
    annuler(layers, donnees)
    return (raw[:oa] + json.dumps(obstacles, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
            + raw[ob:a] + json.dumps(layers, ensure_ascii=False, separators=(',', ':')).encode() + raw[b:])
