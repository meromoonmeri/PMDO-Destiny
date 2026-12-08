#!/usr/bin/env python3
"""Collisions de Réverie Town, posées comme celles de Metano Town (PMU).

Règles appliquées (cases de 8 px du tableau `obstacles`, seule la valeur `Tags` change) :
- arbres : le houppier est bloqué, les rangées basses et les coins restent libres, comme
  dans le motif dominant des arbres de Metano ;
- falaises : toute la paroi est bloquée, escaliers, rampes et passages restent libres ;
- rochers, buissons et autres décors solides posés sur le sol praticable : bloqués ;
- cases bloquées sans objet visible autour du pied des arbres : libérées ;
- eau, ponts, gués, entités et accès aux personnages : inchangés.

Seules les cases dont les calques sont identiques à ceux de la carte de référence ET dont
l'état de collision est identique à celui de la carte de référence sont modifiées : les
variantes de secteur gardent leurs blocages propres.

`annuler(obstacles, nom)` rétablit exactement l'état précédent, pour les tests historiques.
"""
from __future__ import annotations
import gzip, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFESTE = ROOT / 'tools/reverie_collisions.json.gz'


def charger() -> dict:
    return json.loads(gzip.decompress(MANIFESTE.read_bytes()))


def appliquer(obstacles: list, nom: str, donnees: dict | None = None) -> list:
    donnees = donnees or charger()
    carte = donnees['cartes'][nom]
    for x, y in carte['bloquer']:
        obstacles[x][y]['Tags'] = 1
    for x, y in carte['liberer']:
        obstacles[x][y]['Tags'] = 0
    return obstacles


def annuler(obstacles: list, nom: str, donnees: dict | None = None) -> list:
    donnees = donnees or charger()
    carte = donnees['cartes'][nom]
    for x, y in carte['bloquer']:
        obstacles[x][y]['Tags'] = 0
    for x, y in carte['liberer']:
        obstacles[x][y]['Tags'] = 1
    return obstacles


def sans(raw: bytes, nom: str, donnees: dict | None = None) -> bytes:
    """Octets de la carte `nom` avant la passe de collisions (pour les tests historiques)."""
    nom = nom.removesuffix('.rsground').removesuffix('.gz')
    a = raw.index(b'"obstacles":') + 12
    texte = raw[a:].decode('utf-8')
    obstacles, fin = json.JSONDecoder().raw_decode(texte)
    annuler(obstacles, nom, donnees)
    neuf = json.dumps(obstacles, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    return raw[:a] + neuf + raw[a + len(texte[:fin].encode('utf-8')):]
