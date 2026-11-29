#!/usr/bin/env python3
"""Garde-fou structurel ; ne remplace pas un combat en jeu."""
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'engine/RogueEssence/RogueEssence/Dungeon/Characters/Character.cs'
s=p.read_text()
def method(name,next_name): return s[s.index(name):s.index(next_name,s.index(name)+len(name))]
clean=method('private void DestinyClearTeraState()', 'public void OnRemove()')
for key in ['DestinyTeraVisual = null','Tera080Actif','Tera080Type','Tera080Original1','Tera080Original2']:
 assert key in clean,key
assert 'DestinyClearTeraState();' in method('public void OnRemove()', 'public void FullRestore(')
assert 'DestinyClearTeraState();' in method('public IEnumerator<YieldInstruction> DieSilent()', 'public IEnumerator<YieldInstruction> Die()')
die=method('public IEnumerator<YieldInstruction> Die()', 'public IEnumerator<YieldInstruction> RestoreCharges(')
assert die.index('if (Dead)') < die.index('DestinyClearTeraState();')
print('Téra : nettoyage KO/retrait présent (structure seulement)')
