#!/usr/bin/env python3
"""Les ressources de talismans Téra restent inaccessibles tant que leur système manque."""
from pathlib import Path
import hashlib, io, json, struct
from PIL import Image
R=Path(__file__).resolve().parents[2]
def obj(p): return json.loads((R/p).read_text(encoding='utf-8-sig'))['Object']
rows=json.loads((R/'docs/manifest-talismans-tera-080.json').read_text(encoding='utf8'))
assert len(rows)==19 and len({x['id'] for x in rows})==19 and len({x['type'] for x in rows})==19
index=obj('base/Data/Item/index.idx')
for row in rows:
    ident=row['id']; kind=row['type']; item=obj('base/Data/Item/'+ident+'.json'); summary=index[ident]
    assert ident=='held_tera_'+kind and item['Sprite']=='Tera_Embleme_'+kind
    assert item['Released']==summary['Released']==(kind!='stellar') and item['Name']==summary['Name']
    assert item['Icon']==summary['Icon'] and item['UsageType']==summary['UsageType']
    assert item['SortCategory']==summary['SortOrder'] and item['MaxStack']==summary['MaxStack']
    assert item['CannotDrop']==summary['CannotDrop'] and item['BagEffect']==summary['BagEffect']
    assert {v['$type'].split(', ')[0] for v in item['ItemStates']}=={v['type'] for v in summary['States']}
    raw=(R/'base/Content/Item'/(item['Sprite']+'.dir')).read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256']
    n=struct.unpack_from('<q',raw)[0];assert n+24==len(raw)
    image=Image.open(io.BytesIO(raw[8:8+n]));assert image.size==(16,16) and image.getbbox()
    assert struct.unpack_from('<iiii',raw,n+8)==(16,16,0,1)
print('OK : 19 talismans Téra V2 et index synchronisé ; accès joueur non inclus.')
