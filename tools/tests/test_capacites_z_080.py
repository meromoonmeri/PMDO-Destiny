#!/usr/bin/env python3
"""Vérifie les fiches, banques et fonctions Z assemblées dans la base."""
from pathlib import Path
import json, re, hashlib
R=Path(__file__).resolve().parents[2]
def read(path):return json.loads((R/path).read_text(encoding='utf-8-sig'))['Object']
manifest=json.loads((R/'docs/manifest-capacites-z-080.json').read_text(encoding='utf-8'))
rows=manifest['fiches'];assert len(rows)==35 and len({x['id'] for x in rows})==35
index=read('base/Data/Skill/index.idx')
module=(R/'base/Data/Script/origin/destiny_z080.lua').read_text(encoding='utf-8-sig')
events=(R/'base/Data/Script/origin/event_battle.lua').read_text(encoding='utf-8-sig')
assert "require 'origin.destiny_z080'" in events
assert "luanet.load_assembly('RogueEssence')" in module
for row in rows:
    o=read('base/Data/Skill/'+row['id']+'.json');s=index[row['id']]
    assert not o['Released'] and not s['Released'],row['id']
    assert o['Name']==s['Name'] and o['Desc']==s['Description'],row['id']
    assert o['Data']['Element']==s['Element'] and o['Data']['Category']==s['Category'],row['id']
    assert o['Data']['HitRate']==s['HitRate'] and o['BaseCharges']==s['BaseCharges'],row['id']
    for name in row['scripts']:
        assert len(re.findall(r'function\s+(?:BATTLE_SCRIPT|CONDITION_SCRIPT)\.'+re.escape(name)+r'\s*\(',module))==1,name
assert len(manifest['banques'])==84
for name in ['ApocalypseV1_Charge','SeleneV1_Charge','FaucheV1_Charge']:
    assert ('base/Content/Particle/'+name+'.dir') in manifest['banques']
for rel,expected in manifest['banques'].items():
    assert hashlib.sha256((R/rel).read_bytes()).hexdigest()==expected,rel

# Les trois Z ne doivent pas désactiver durablement le talent d'un Pokémon.
assert 'IntrinsicDisabled' not in module
engine=(R/'engine/RogueEssence/RogueEssence/Dungeon/DSceneAction.cs').read_text(encoding='utf-8-sig')
assert engine.count('IgnoreZTargetIntrinsic(')==4
assert 'effect.Passive is Intrinsic' in engine and 'ReferenceEquals(effect.EventChar, target)' in engine
for ident in ('searing_sunraze_smash','menacing_moonraze_maelstrom','light_that_burns_the_sky'):
    assert 'data.ID == "'+ident+'"' in engine
# Pas de variables de touche partagées entre utilisateurs/actions.
assert 'local cible_avant' not in module and 'local hp_avant' not in module
assert 'PMDC.Dungeon.TotalHPLost' in module
assert 'context:GetContextStateInt(total,true,0)' in module
assert 'object.ReferenceEquals(map, _ZONE.CurrentMap)' in module
# Patati ne doit ni modifier le statut global none, ni stocker une cible globale.
assert 'patati_hp_avant' not in module and 'patati_cible' not in module
assert "StatusEffects:Add('none'" not in module
assert 'target:DestinyHideSprite(120)' in module and 'user:DestinyHideSprite(120)' in module
assert 'luanet.ctype(PMDC.Dungeon.HPLost)' in module
char=(R/'engine/RogueEssence/RogueEssence/Dungeon/Characters/Character.cs').read_text(encoding='utf-8-sig')
assert '[JsonIgnore]\n        private ulong destinyHiddenUntil' in char
assert 'public bool DestinySpriteHidden' in char and 'Math.Min(600, Math.Max(0, frames))' in char
assert 'if (DestinySpriteHidden)\n                drawEffects.Add(DrawEffect.Absent)' in char
print('OK : 35 fiches Z, scripts et 84 banques assemblées ; accès joueur non vérifié.')
