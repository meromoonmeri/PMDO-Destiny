#!/usr/bin/env python3
"""Structural checks for Tera appearance; gameplay tests are documented separately."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]
read=lambda p:(ROOT/p).read_text(encoding='utf-8-sig')
char=read('engine/RogueEssence/RogueEssence/Dungeon/Characters/Character.cs')
action=read('engine/RogueEssence/RogueEssence/Dungeon/Characters/CharAction.cs')
anim=read('engine/RogueEssence/RogueEssence/Dungeon/Characters/CharAnimation.cs')
lua=read('base/Data/Script/destiny/tera_080.lua')
types=['normal','fire','water','grass','electric','ice','fighting','poison','ground','flying','psychic','bug','rock','ghost','dragon','dark','steel','fairy']
section=char.split('private static string DestinyTeraCrown(string type)',1)[1].split('public void Draw(SpriteBatch',1)[0]
pairs=dict(re.findall(r'case "([a-z]+)": return "([A-Za-z0-9_]+)";',section))
assert set(pairs)==set(types),pairs
for asset in pairs.values():
 p=ROOT/'base/Content/Particle'/f'{asset}.dir'
 assert p.is_file() and p.stat().st_size>1000,p
for token in ('public string DestinyTeraVisual;', 'DestinyTeraVisual = null;', 'currentCharAction.DestinyVisualOpacity','currentCharAction.DrawDestinyCrystal', 'Appearance == CurrentForm', '!Unidentifiable', 'ActionPointType.Head','-LocHeight'):
 assert token in char,token
assert 'DestinyVisualOpacity => currentAnim.DestinyVisualOpacity' in action
assert 'DestinyVisualOpacity => opacity' in anim and 'DrawDestinyCrystal' in anim
assert 'ch.DestinyTeraVisual=elem' in lua and 'ch.DestinyTeraVisual=nil' in lua and 'group[i].DestinyTeraVisual=nil' in lua
assert 'SetTexture(' not in char+action+anim
print('OK: 18 banques Téra, rendu par personnage et nettoyage structurés.')
