#!/usr/bin/env python3
"""Retire 'reverie_lacets' des listes GroundMaps/Grounds de la zone reverie
(reverie.json + index.idx), par chirurgie textuelle validée (format d'origine
préservé), et vérifie l'égalité des deux listes comme check_088.py."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path('/home/user/PMDO-Destiny')

def show(path):
    return subprocess.check_output(['git', 'show', f'HEAD:{path}'], cwd=ROOT, timeout=120).decode('utf-8-sig')

def retirer(raw, path):
    needle = '"reverie_lacets"'
    n = raw.count(needle)
    assert n == 1, (path, n)
    i = raw.index(needle)
    # Cas liste pretty-printée : l'entrée occupe sa propre ligne.
    debut = raw.rfind('\n', 0, i) + 1
    fin = raw.find('\n', i)
    ligne = raw[debut:fin].strip() if fin >= 0 else ''
    if ligne in ('"reverie_lacets",', '"reverie_lacets"'):
        if ligne.endswith(','):
            out = raw[:debut] + raw[fin+1:]
        else:
            # Dernier élément sans virgule : retirer aussi la virgule précédente.
            j = raw.rfind(',', 0, debut)
            out = raw[:j] + raw[fin:]
    else:
        avant = raw[max(0, i-3):i]
        apres = raw[i+len(needle):i+len(needle)+3]
        if avant.endswith(', '):
            out = raw[:i-2] + raw[i+len(needle):]
        elif apres.startswith(', '):
            out = raw[:i] + raw[i+len(needle)+2:]
        else:
            out = raw[:i] + raw[i+len(needle):]
    doc = json.loads(out)
    assert 'reverie_lacets' not in out
    return out, doc

outs = {}
for path in ('game/Data/Zone/reverie.json', 'game/Data/Zone/index.idx'):
    raw = show(path)
    out, doc = retirer(raw, path)
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    outs[path] = doc
    print('nettoye:', path, len(raw), '->', len(out), 'octets')

z = outs['game/Data/Zone/reverie.json']['Object']['GroundMaps']
idx = outs['game/Data/Zone/index.idx']['Object']['reverie']['Grounds']
print('GroundMaps reverie.json:', len(z), '| Grounds index.idx:', len(idx))
assert z == idx, 'les listes zone/index divergent apres nettoyage'
assert 'reverie_defile' in z and 'reverie_marche_noir' in z
print('OK : listes identiques, defile+marche presents, lacets absent.')
