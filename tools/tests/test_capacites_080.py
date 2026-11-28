#!/usr/bin/env python3
"""Vérification structurelle des deux capacités intégrées pour Destiny 0.8.0.
Les bancs en jeu sont séparés ; ce test ne remplace pas un parcours joueur.
"""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'base'
def read(path): return json.loads(path.read_text(encoding='utf-8-sig'))['Object']
summary=read(BASE/'Data/Skill/index.idx')
scripts=(BASE/'Data/Script/origin/event_battle.lua').read_text(encoding='utf-8-sig')
checks={'bitter_blade': ('LameV6_Espace',90,10,1), 'armor_cannon': ('CanonBlinde_Impact',120,5,2)}
for name,(script,power,charges,category) in checks.items():
    s=read(BASE/'Data/Skill'/f'{name}.json'); data=s['Data']; idx=summary[name]
    assert s['Released'] and idx['Released']
    assert s['BaseCharges']==idx['BaseCharges']==charges
    assert data['Element']==idx['Element']=='fire' and data['Category']==idx['Category']==category
    assert idx['BasePower']==power
    assert any(x.get('Power')==power for x in data['SkillStates'])
    assert idx['Name']==s['Name'] and idx['Description']==s['Desc']
    assert f'function BATTLE_SCRIPT.{script}(' in scripts
    all_events=data['BeforeHits']+data['OnHits']+data['AfterActions']
    assert any(x['Value'].get('Script')==script for x in all_events)

def nodes(v):
    if isinstance(v,dict):
        yield v
        for x in v.values():yield from nodes(x)
    elif isinstance(v,list):
        for x in v:yield from nodes(x)
for name in checks:
    s=read(BASE/'Data/Skill'/f'{name}.json')
    for node in nodes(s):
        anim=node.get('AnimIndex')
        if isinstance(anim,str) and anim.startswith(('LameV6_', 'CanonBlindeV2')):
            assert (BASE/'Content/Particle'/f'{anim}.dir').exists() or (BASE/'Content/Beam'/f'{anim}.beam').exists(), anim
for anim,folder,ext in [('LameV6_Ame','Particle','dir'),('CanonBlindeV2_DestructionFeu','Particle','dir')]:
    assert anim in scripts and (BASE/'Content'/folder/f'{anim}.{ext}').is_file()
assert any(x['Value'].get('$type','').endswith('HPDrainEvent, PMDC') for x in read(BASE/'Data/Skill/bitter_blade.json')['Data']['AfterActions'])
statuses={x['Value'].get('StatusID') for x in read(BASE/'Data/Skill/armor_cannon.json')['Data']['AfterActions']}
assert {'mod_defense','mod_special_defense'}<=statuses
for mon,source,skill in [('ceruledge','base','bitter_blade'),('armarouge','game','armor_cannon')]:
    assert skill in json.dumps(read(ROOT/source/'Data/Monster'/f'{mon}.json'))
print('OK: capacités, index, scripts, ressources et apprentissage déclaratif cohérents.')
