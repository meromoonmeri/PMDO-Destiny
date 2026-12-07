#!/usr/bin/env python3
"""Vérifie que l'atlas de bassins est reproductible depuis le lac de Réverie."""
from pathlib import Path
from PIL import Image
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from reproduire_bassins_reverie import make_bank, TILE, ATLAS
from lib_tiles import read_tilesheet
atlas, bank = make_bank()
size, existing = read_tilesheet(TILE)
assert size == 8 and existing.keys() == bank.keys() and len(bank) == 145
assert all(existing[k].tobytes() == v.tobytes() for k, v in bank.items())
assert Image.open(ATLAS).convert('RGBA').tobytes() == atlas.tobytes()
print('PASS : banque et atlas reproductibles pixel par pixel depuis le lac existant.')
