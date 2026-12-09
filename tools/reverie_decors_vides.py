#!/usr/bin/env python3
"""Petits décors posés dans les plages d'herbe nue de Réverie Town, à la densité de Metano Town.

Metano Town compte environ 5,7 petits décors isolés (touffes, fleurs, buissons, rochers, souches)
pour 1 000 cases, Réverie Town 3,3 : l'herbe y restait nue sur de larges plages. Les motifs déjà
présents dans la ville (bouquets orange et rose, fleurs blanches, buisson, touffes, rocher, souche)
sont copiés sur de l'herbe seule, loin des chemins, des rives, des falaises, des bâtiments et de tout
personnage ou objet posé. Les buissons épais, rochers et souches sont bloquants, comme dans Metano
Town ; aucun passage n'est coupé (vérifié par composantes connexes des cases praticables).

`annuler(layers)` rétablit les calques d'origine ; `annuler_obstacles(obstacles, nom)` rétablit les
collisions d'origine d'une carte. Les tests historiques s'en servent pour retrouver les cartes d'avant.
"""
from __future__ import annotations
import copy, gzip, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTE = ROOT / 'tools/reverie_decors_vides.json.gz'


def _fp():
    import reverie_finitions_ponctuelles as fp
    return fp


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
    """Octets de la carte `nom` avant la passe des décors (calques et collisions), pour les tests historiques."""
    if donnees is None:  # défaire d'abord la passe suivante (finitions ponctuelles)
        raw = _fp().sans(raw, nom)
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
