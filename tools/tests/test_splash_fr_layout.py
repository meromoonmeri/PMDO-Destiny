#!/usr/bin/env python3
"""Prevent the French native splash from clipping without removing credit words."""
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[2]
values = {e.get('name'): e.findtext('value', '') for e in ET.parse(ROOT/'base/Strings/strings.fr.resx').getroot().findall('data')}
expected = {
    'GAME_SPLASH': "Ceci est un fangame a but non lucratif cree par les fans de Pokémon Donjon Mystere. S'il-vous-plait supportez la franchise en achetant les jeux officiels. Pokemon Donjon Mystere est une propriete de Nintendo, Creatures Inc, GAMEFREAK Inc and Spike Chunsoft",
    'GAME_LOAD_READY': "Appuyez sur n'importe quelle touche pour continuer",
}
for key, words in expected.items():
    lines = values[key].split('\\n')
    assert ' '.join(' '.join(lines).split()) == words, f'{key}: wording or credits changed'
    assert max(map(len, lines)) <= 36, f'{key}: line exceeds safe native width'
    assert len(lines) <= (12 if key == 'GAME_SPLASH' else 2), f'{key}: excessive vertical wrapping'
print('PASS French splash: safe line widths, exact existing wording and all credit names preserved.')
