#!/usr/bin/env python3
"""Structural checks for the opt-in Z action and inventory access."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[2]
read=lambda p:(R/p).read_text(encoding='utf-8-sig')
obj=lambda p:json.loads(read(p))['Object']
rules=json.loads(read('docs/regles-capacites-z-080.json'))
assert len(rules)==35 and len({r['crystal'] for r in rules})==35
items=obj('base/Data/Item/index.idx')
for r in rules:
 assert items[r['crystal']]['Released'] and obj('base/Data/Item/'+r['crystal']+'.json')['Released'],r['id']
for path in ('base/Data/Universal.json','game/Data/Universal.json'):
 u=obj(path)
 for key,name in [('InitActionData','Z081_Preparer'),('OnActions','Z081_Engager')]:
  assert sum(e['Value'].get('Script')==name for e in u[key])==1,(path,name)
s=read('base/Data/Script/destiny/z_joueur_081.lua')
for token in ('context.DestinyZRequest','regles.options(context.User,context.UsageSlot)','RogueEssence.Data.BattleData(entry.Data)','SV.Destiny.Z081Utilisee=true','copy.Category=baseCategory'):assert token in s,token
menu=read('base/Data/Script/origin/services/menu_tools/init.lua')
for token in ('SKILL_CHOSEN_MENU','Utiliser capacité Z','action:AddArg(8080)','DungeonSegmentEnd','ReferenceEquals'):assert token in menu,token
source=read('game/Data/Script/destiny/source_menu.lua')
for token in ("'Cristaux Z'",'cristaux_z_source()','team:AddToInv'):assert token in source,token
assert 'DestinyZRequest' in read('engine/RogueEssence/RogueEssence/Dungeon/GameEffects/BattleContext.cs')
assert 'action.ArgCount > 1 && action[1] == 8080' in read('engine/RogueEssence/RogueEssence/Dungeon/DSceneZone.cs')
assert "require 'destiny.z_joueur_081'" in read('base/Data/Script/origin/event_battle.lua')
print('OK : commande Z, 35 cristaux activés, conversion par action et acquisition Source structurées.')
