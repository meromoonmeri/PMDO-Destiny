#!/usr/bin/env python3
"""Contrôles structurels ; les bancs en jeu sont séparés."""
import copy, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))['Object']
manifest=json.loads((ROOT/'docs/integration-080-lot-special.json').read_text(encoding='utf-8'))
keys={'HitboxAction':['PreActions','ActionFX','Emitter','TileEmitter'],'Data':['IntroFX','HitFX'],'Explosion':['IntroFX','ExplodeFX','Emitter','TileEmitter']}
def neutral(x,name):
    x=copy.deepcopy(x)
    for section,fields in keys.items():
        for field in fields:x[section].pop(field,None)
    if name in ('mimic','horn_leech'):
        x['HitboxAction'].pop('Anim',None)
        if name=='horn_leech':x['HitboxAction'].pop('AnimOffset',None)
    if name=='sky_drop':x['Data']['BeforeTryActions'][0]['Value']['NewData'].pop('HitFX',None)
    return x
def digest(o,n):return hashlib.sha256(json.dumps(neutral(o,n),sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
assert {x['id'] for x in manifest}=={'sky_drop','mimic','horn_leech'}
for x in manifest:
    o=read(ROOT/'base/Data/Skill'/f"{x['id']}.json")
    assert digest(o,x['id'])==x['empreinte_mecanique_sha256'], x['id']
    for path in x['banques']:assert (ROOT/path).is_file(),path
skill=read(ROOT/'base/Data/Skill/after_you.json');index=read(ROOT/'base/Data/Skill/index.idx')['after_you']
assert skill['Released'] and index['Released']
assert skill['HitboxAction']['$type']=='RogueEssence.Dungeon.SelfAction, RogueEssence'
assert any(e['Value'].get('Script')=='ApresVousEquipeV2' for e in skill['Data']['OnHits'])
assert skill['Name']==index['Name'] and skill['Desc']==index['Description']
script=(ROOT/'base/Data/Script/origin/event_battle.lua').read_text(encoding='utf-8-sig')
assert 'function BATTLE_SCRIPT.ApresVousEquipeV2(' in script and 'EnumerateChars()' in script
assert (ROOT/'base/Content/Particle/ApresVousV2_Eclat.dir').is_file()
index_all=read(ROOT/'base/Data/Skill/index.idx')
for name,element,category,power,range_ in [('glaciate','ice',2,60,4),('forests_curse','grass',2,30,5)]:
    o=read(ROOT/'base/Data/Skill'/f'{name}.json');summ=index_all[name]
    assert o['Released'] and summ['Released'] and o['Data']['Element']==summ['Element']==element
    assert o['Data']['Category']==summ['Category']==category and summ['BasePower']==power
    assert o['HitboxAction']['Range']==range_ and summ['Name']==o['Name'] and summ['Description']==o['Desc']
    assert any(state.get('Power')==power for state in o['Data']['SkillStates'])
freeze=read(ROOT/'base/Data/Skill/glaciate.json')['Data']['OnHits']
assert any(e['Value'].get('Chance')==9 and any(b.get('StatusID')=='freeze' for b in e['Value'].get('BaseEvents',[])) for e in freeze)
curse=read(ROOT/'base/Data/Skill/forests_curse.json')['Data']['OnHits']
assert any(e['Value'].get('TargetElement')=='grass' for e in curse)
assert any(any(b.get('StatusID')=='immobilized' for b in e['Value'].get('BaseEvents',[])) for e in curse)
haste=read(ROOT/'base/Data/Skill/agility.json')
assert any(e['Value'].get('Script')=='HateV2_Reflets' for e in haste['Data']['BeforeActions'])
assert 'function BATTLE_SCRIPT.HateV2_Reflets(' in script
for p in ['EreGlaciaireV3_Charge.dir','EreGlaciaireV8_Sol.dir','EreGlaciaireV8_Pics.dir','MaleficeV3_Reseau.dir','MaleficeV3_AttacheAvant.dir','MaleficeV3_AttacheArriere.dir','HateV1_Allie.dir']:
    assert (ROOT/'base/Content/Particle'/p).is_file(),p
assert (ROOT/'base/Content/BG/EreGlaciaireV3_Tempete.dir').is_file()
print('OK : Chute Libre, Copie, Encornebois, Hâte, Après Vous, Ère Glaciaire et Maléfice Sylvain raccordées.')
