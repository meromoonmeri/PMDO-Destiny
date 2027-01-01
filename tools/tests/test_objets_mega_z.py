#!/usr/bin/env python3
"""Banques objet, glyphes, données et mécaniques Mega/Z ; pas de simulation graphique."""
from pathlib import Path
import hashlib,json,struct,sys
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/icones_mega'))
from generer_icones_mega import read_dir,parts_font,premult,BASE_ICON
from PIL import Image
SOURCE=ROOT/'art/source/objets_mega_z'

def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def canonical(d):return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    reg=load(SOURCE/'Registre.json');rows=reg['items'];original=load(SOURCE/'Contrats-originaux.json')
    assert Counter(r['family'] for r in rows)=={'z':35,'mega':47,'delta':1}
    assert len({r['id'] for r in rows})==len({r['sprite'] for r in rows})==len({r['icon'] for r in rows})==83
    assert not any('sesame' in r['id'] or 'key_stone' in r['id'] for r in rows)
    addon=ROOT/'addons/Mega_Stones_Reverie';index=load(ROOT/'base/Data/Item/index.idx')['Object'];index_addon=load(addon/'Data/Item/index.idx')['Object'];alias=load(ROOT/'base/Editor/Aliases/Item_Icon.json')
    checksums=set()
    for r in rows:
        raw=(addon/'Content/Item'/(r['sprite']+'.dir')).read_bytes();digest=hashlib.sha256(raw).hexdigest()
        assert digest==r['sha256'];checksums.add(digest)
        im=read_dir(raw);assert im.size==(14,14) and im.getpixel((0,0))[3]==0
        exported=Image.open(SOURCE/'png/objets'/(r['id']+'.png')).convert('RGBA');assert exported.tobytes()==im.tobytes()
        assert Image.open(SOURCE/'png/menu'/(r['id']+'.png')).size==(11,11)
        data=load(addon/'Data/Item'/(r['id']+'.json'));item=data['Object']
        assert item['Released'] and item['Sprite']==r['sprite'] and item['Icon']==r['icon']==index_addon[r['id']]['Icon']
        if r['family']=='z':
            base=load(ROOT/'base/Data/Item'/(r['id']+'.json'));assert base==data
            assert (ROOT/'base/Content/Item'/(r['sprite']+'.dir')).read_bytes()==raw
            assert index[r['id']]['Icon']==r['icon'] and alias[str(r['icon'])]==r['name']
            assert item['UsageType']==0 and index_addon[r['id']]==index[r['id']]
            assert {x['$type'].split(',')[0] for x in item['ItemStates']}=={'PMDC.Dungeon.EquipState','PMDC.Dungeon.HeldState'}
            base['Object'].pop('Icon');base['Object'].pop('Sprite');assert canonical(base)==original['z_mechanics'][r['id']]
        else:
            assert canonical(data)==original['mega_data'][r['id']]
            assert digest==original['mega_banks'][r['sprite']]
    assert len(checksums)==83,'Chaque banque possède un dessin distinct.'
    for folder,key in (('base','base'),('game','destiny'),('addons/Mega_Stones_Reverie','mega')):
        for font in ('text.font','text.zh-hans.font'):
            old=parts_font((SOURCE/'polices-originales'/key/font).read_bytes())
            new=parts_font((ROOT/folder/'Content/Font'/font).read_bytes())
            im,n,rect,meta,chars,cmap=new
            assert n==old[1]+{'base':36,'game':35,'addons/Mega_Stones_Reverie':36}[folder] and rect.startswith(old[2]) and chars.startswith(old[4]) and meta==old[3]
            assert im.crop((0,0,*old[0].size)).tobytes()==old[0].tobytes()
            for r in rows:
                if folder=='base' and r['family']!='z':continue
                glyph,visible=cmap[BASE_ICON+r['icon']];assert visible
                x,y,w,h=struct.unpack_from('<4i',rect,glyph*16);assert (w,h)==(11,11)
                expected=premult(Image.open(SOURCE/'png/menu'/(r['id']+'.png')).convert('RGBA'))
                assert im.crop((x,y,x+w,y+h)).tobytes()==expected.tobytes(),(font,r['id'])
    print('PASS : 35 Cristaux Z + 47 Méga-Gemmes + Delta ; 83 banques 14×14 et glyphes 11×11. Six polices : anciens caractères intacts. Effets, formes et restrictions inchangés.')

if __name__=='__main__':main()
