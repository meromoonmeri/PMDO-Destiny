#!/usr/bin/env python3
"""Contrôle des dépendances de Draco-Queue, Frappe Psy et Hurle-Temps."""
import json
import xml.etree.ElementTree as ET
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def skill(name): return json.loads((R/'base/Data/Skill'/f'{name}.json').read_text(encoding='utf-8-sig'))['Object']
xml=ET.parse(R/'base/Base/GFXParams.xml').getroot(); actions=xml.find('Actions')
assert actions[114].findtext('Name')=='DracoTailEnergy'
assert actions[114].findtext('Fallback')=='Swing'
assert skill('dragon_tail')['HitboxAction']['CharAnimData']['ActionType']==114
assert skill('roar_of_time')['HitboxAction']['CharAnimData']['ActionType']==30
script=(R/'base/Data/Script/origin/event_battle.lua').read_text(encoding='utf-8-sig')
for ability,fn in [('psystrike','FrappePsyV2_Spheres'),('roar_of_time','HurleTemps_PorteeEtage')]:
    assert any(x['Value'].get('Script')==fn for x in skill(ability)['Data']['BeforeActions'])
    assert script.count('function BATTLE_SCRIPT.'+fn+'(')==1
for path in ['Chara/483.chara','Chara/621.chara','Particle/DracoQueueV2_Impact.dir','Particle/FrappePsyV2_Petite.dir','Particle/FrappePsyV2_Sphere.dir','Particle/FrappePsyV2_Formation.dir','Particle/FrappePsyV2_Fuite.dir','Particle/FrappePsyV2_Impact.dir','Particle/HurleTempsV3_Flux.dir','Particle/HurleTempsV2_Charge.dir','Particle/HurleTempsV1_Etincelles.dir']:
    assert (R/'base/Content'/path).is_file(), path
print('OK : Draco-Queue, Frappe Psy et Hurle-Temps : fiches, scripts et ressources présents.')
