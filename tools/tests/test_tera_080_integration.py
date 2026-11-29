#!/usr/bin/env python3
"""Vérifie Téra Explosion et les banques raccordées, pas l'accès du joueur."""
from pathlib import Path
import json, struct, io
from PIL import Image
R=Path(__file__).resolve().parents[2]
def read(path): return json.loads((R/path).read_text(encoding='utf-8-sig'))['Object']
rows=json.loads((R/'docs/manifest-tera-080.json').read_text(encoding='utf-8'))
assert len(rows)==19
assert len({x['element'] for x in rows})==19
for row in rows:
    for field,folder,count in [('charge','Particle',64),('pluie','BG',1),('impact','Particle',76)]:
        path=R/'base/Content'/folder/(row[field]+'.dir')
        raw=path.read_bytes(); size=struct.unpack_from('<q',raw)[0]
        assert 0<size<=len(raw)-24,path
        image=Image.open(io.BytesIO(raw[8:8+size])); w,h,d,c=struct.unpack_from('<iiii',raw,size+8)
        assert d==0 and c==count and image.size==(w*c,h) and image.getbbox(),path
skill=read('base/Data/Skill/tera_blast.json'); index=read('base/Data/Skill/index.idx')['tera_blast']
assert not skill['Released'] and not index['Released']
assert skill['Name']==index['Name'] and skill['Desc']==index['Description']
assert skill['Data']['Element']==index['Element']=='normal'
assert skill['Data']['HitRate']==index['HitRate']==-1
assert any(e['Value'].get('Script')=='Tera080_Preparer' for e in skill['Data']['BeforeActions'])
events=(R/'base/Data/Script/origin/event_battle.lua').read_text(encoding='utf-8-sig')
module=(R/'base/Data/Script/destiny/tera_080.lua').read_text(encoding='utf-8-sig')
assert "require 'destiny.tera_080'" in events and 'function BATTLE_SCRIPT.Tera080_Preparer(' in module
assert 'function M.activer(ch)' in module and 'function M.desactiver(ch)' in module
assert 'tbl.Tera080Original1,tbl.Tera080Original2=original1,original2' in module
assert 'tbl.Tera080Actif=true' in module and 'tbl.Tera080Actif=nil' in module
assert 'context.Data.Category=M.categorie(context.User)' in module
assert "palier('mod_attack')" in module and "palier('mod_special_attack')" in module
assert 'AtkLevelMult' in module and 'if atk>special' in module
print('OK : Téra Explosion et 57 banques raccordées. Accès joueur non inclus dans ce contrôle.')
