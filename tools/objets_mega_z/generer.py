#!/usr/bin/env python3
"""Sprites natifs des 35 Cristaux Z et liaisons de fiches PMDO.
Les 48 dessins Méga existants (dont Météorite Delta) sont exportés sans retouche.
Nouveaux dessins Z procéduraux en 14×14 et glyphes 11×11, pas un rip officiel.
"""
from pathlib import Path
import hashlib,io,json,re,sys
from copy import deepcopy
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/icones_mega'))
from generer_icones_mega import dirsheet,read_dir,extend_font,parts_font,models,draw_gem,BASE_ICON
PUA=0xe380
COLORS={'normal':'d3c6ab','fire':'ef8956','water':'62bfea','grass':'8fcb63','electric':'f4d966','ice':'a9e9ed','fighting':'df9071','poison':'bb7bd4','ground':'d3b36c','flying':'a7bceb','psychic':'ed8daf','bug':'b5ca66','rock':'c2aa7b','ghost':'a28acb','dragon':'a28ce5','dark':'aa849a','steel':'a9c5d0','fairy':'f0b1d2'}
# Gravures 5×5 dessinées à la taille native ; 1 représente un pixel du symbole.
SYMBOLS={
'normal':['00100','01110','11111','01110','00100'],
'fire':['00100','00110','01101','11011','01110'],
'water':['00100','01110','01110','11011','01110'],
'grass':['00011','00111','01110','11100','10000'],
'electric':['00110','01100','11111','00110','01100'],
'ice':['10101','01110','11111','01110','10101'],
'fighting':['01110','11110','11111','01111','01110'],
'poison':['01110','10101','11111','01110','01010'],
'ground':['00000','00100','01110','11011','11111'],
'flying':['00011','00110','01111','11110','11000'],
'psychic':['01110','10001','10111','10100','01110'],
'bug':['01010','01110','11111','01110','01010'],
'rock':['00110','01111','11001','11101','01110'],
'ghost':['01110','11111','10101','11111','10101'],
'dragon':['00110','01111','11100','10110','00100'],
'dark':['00110','01100','11000','01100','00110'],
'steel':['01110','11011','10001','11011','01110'],
'fairy':['00100','10101','01110','10101','00100'],
'catastropika':['10010','11010','01110','00110','01100'],
'ten_million_volt_thunderbolt':['11111','01110','10101','01110','00100'],
'stoked_sparksurfer':['00001','00111','11100','00110','01111'],
'extreme_evoboost':['10001','11011','01110','10101','01110'],
'pulverizing_pancake':['11011','11111','10101','11111','01110'],
'genesis_supernova':['00100','01110','11011','00101','01110'],
'sinister_arrow_raid':['00100','01110','10101','00100','00100'],
'malicious_moonsault':['10001','11111','10101','01110','11011'],
'oceanic_operetta':['00110','00101','00100','11100','11000'],
'splintered_stormshards':['10001','11011','10101','01110','00100'],
'lets_snuggle_forever':['10010','11011','10101','01110','10110'],
'clangorous_soulblaze':['10101','01110','11011','01110','10101'],
'guardian_of_alola':['01110','11011','10101','11011','00100'],
'searing_sunraze_smash':['10101','01110','11011','01110','10101'],
'menacing_moonraze_maelstrom':['01110','11000','10000','11000','01110'],
'light_that_burns_the_sky':['10101','00100','11111','00100','10101'],
'soul_stealing_7_star_strike':['01010','11111','10101','01110','11111'],
}

def digest(raw):return hashlib.sha256(raw).hexdigest()
def write(path,raw):path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
def png(im):
    b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
def obj(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def rgb(hexcode):return tuple(bytes.fromhex(hexcode))
def mix(a,b,ratio):return tuple(round(x*(1-ratio)+y*ratio) for x,y in zip(a,b))

def draw(row,n):
    assert n in (11,14)
    key=row['element'] if row['kind']=='generic' else row['id']
    pattern=SYMBOLS[key];base=rgb(COLORS[row['element']]);ivory=(255,249,216);ink=(32,30,51)
    im=Image.new('RGBA',(n,n));mask=Image.new('1',(n,n));d=ImageDraw.Draw(mask)
    points=([(0,6),(4,2),(9,2),(13,6),(9,11),(4,11)] if n==14 else [(0,5),(3,1),(7,1),(10,5),(7,9),(3,9)])
    d.polygon(points,fill=1);m=mask.load();p=im.load()
    def inside(x,y):return 0<=x<n and 0<=y<n and m[x,y]
    for y in range(n):
        for x in range(n):
            if not inside(x,y):continue
            edge=not all(inside(x+dx,y+dy) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
            if edge:c=mix(base,ink,.76)
            elif y<n*.38:c=mix(base,ivory,.55)
            elif y>n*.66:c=mix(base,ink,.36)
            elif x<n*.3:c=mix(base,ivory,.25)
            else:c=base
            p[x,y]=(*c,255)
    # Signatures : deux facettes dorées, type : facettes argentées.
    jewel=(255,213,105) if row['kind']=='signature' else (212,237,242)
    for x in (1,n-2):
        for y in range(n//2-1,n//2+2):
            if inside(x,y):p[x,y]=(*jewel,255)
    start=(n-5)//2
    for y,line in enumerate(pattern):
        for x,pixel in enumerate(line):
            if pixel=='1' and inside(start+x,start+y):
                # Enfoncement sombre bordé d’un reflet clair ; pas de réduction.
                p[start+x,start+y]=(*(ivory if (x+y)%4==0 else ink),255)
    return im

def patch_icon(raw,key,slot):
    text=raw.decode('utf-8-sig')
    regex='("'+re.escape(key)+'"'+r'\s*:\s*\{\s*"\$type"\s*:\s*"[^\"]*"\s*,\s*"Icon"\s*:\s*)-?\d+'
    text,count=re.subn(regex,lambda m:m[1]+str(slot),text,count=1);assert count==1,key
    return (b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+text.encode('utf-8')

def main():
    rows=obj(ROOT/'docs/regles-capacites-z-080.json');assert len(rows)==35
    output=ROOT/'art/source/objets_mega_z';glyphs={};registry=[]
    index_path=ROOT/'base/Data/Item/index.idx';raw_index=index_path.read_bytes();before_index=json.loads(raw_index.decode('utf-8-sig'))
    addon=ROOT/'addons/Mega_Stones_Reverie';addon_index=obj(addon/'Data/Item/index.idx')
    reserved=set()
    for folder in ('base','game','addons/Mega_Stones_Reverie'):
        for key,value in obj(ROOT/folder/'Data/Item/index.idx')['Object'].items():
            if isinstance(value,dict) and key not in {r['crystal'] for r in rows}:reserved.add(value.get('Icon',-1))
    assert set(range(PUA-BASE_ICON,PUA-BASE_ICON+len(rows))).isdisjoint(reserved)
    for i,row in enumerate(rows):
        key=row['crystal'];sprite='Destiny_Z_'+key.removeprefix('held_z_');slot=PUA+i-BASE_ICON
        large,small=draw(row,14),draw(row,11);glyphs[PUA+i]=small
        bank=dirsheet(large)
        for folder in (ROOT/'base',addon):write(folder/'Content/Item'/(sprite+'.dir'),bank)
        item_path=ROOT/'base/Data/Item'/(key+'.json');native=obj(item_path);old=deepcopy(native)
        native['Object'].update(Sprite=sprite,Icon=slot)
        # Ne pas changer les règles, les états d’objet, l’équipement ou la disponibilité.
        expected=deepcopy(old);expected['Object'].update(Sprite=sprite,Icon=slot);assert expected==native
        raw=(json.dumps(native,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        write(item_path,raw);write(addon/'Data/Item'/(key+'.json'),raw)
        raw_index=patch_icon(raw_index,key,slot)
        summary=deepcopy(before_index['Object'][key]);summary['Icon']=slot;addon_index['Object'][key]=summary
        write(output/'png/objets'/(key+'.png'),png(large));write(output/'png/menu'/(key+'.png'),png(small))
        registry.append(dict(id=key,name=row['crystal_name_fr'],family='z',kind=row['kind'],element=row['element'],species_forms=row.get('species_forms',{}),sprite=sprite,icon=slot,glyph=f'U+{PUA+i:04X}',sha256=digest(bank)))
    write(index_path,raw_index)
    write(addon/'Data/Item/index.idx',(json.dumps(addon_index,ensure_ascii=False,indent=2)+'\n').encode())
    fonts={}
    for folder,source in (('base','base'),('game','destiny'),('addons/Mega_Stones_Reverie','mega')):
        for name in ('text.font','text.zh-hans.font'):
            raw=(output/'polices-originales'/source/name).read_bytes()
            native,info=extend_font(raw,glyphs);write(ROOT/folder/'Content/Font'/name,native);fonts[folder+'/'+name]=info
    aliases=obj(ROOT/'base/Editor/Aliases/Item_Icon.json')
    for row in registry:aliases[str(row['icon'])]=row['name']
    write(ROOT/'base/Editor/Aliases/Item_Icon.json',(json.dumps(aliases,ensure_ascii=False,indent=2)+'\n').encode())
    # Export fidèle des dessins Méga existants et de leurs pictogrammes, sans les remplacer.
    themes=list(models(ROOT/'tools/icones_mega/Modeles-des-gemmes.tsv'))
    for model in themes:
        path=addon/'Data/Item'/(model.id+'.json');item=obj(path)['Object'];bank=(addon/'Content/Item'/(item['Sprite']+'.dir')).read_bytes();large=read_dir(bank)
        small=draw_gem(model,11)
        write(output/'png/objets'/(model.id+'.png'),png(large));write(output/'png/menu'/(model.id+'.png'),png(small))
        registry.append(dict(id=model.id,name=item['Name']['LocalTexts'].get('fr',item['Name']['DefaultText']),family='delta' if model.species=='rayquaza' else 'mega',species=model.species,form=model.form,sprite=item['Sprite'],icon=item['Icon'],sha256=digest(bank)))
    write(output/'Registre.json',(json.dumps(dict(items=registry,fonts=fonts,method='Nouveaux cristaux Z : dessin procédural aux tailles natives. Méga-Gemmes : dessins existants conservés, données et crédits préservés.'),ensure_ascii=False,indent=2)+'\n').encode())
    print('35 Cristaux Z dessinés et reliés ; 47 Méga-Gemmes et Météorite Delta exportées sans retouche. 83 sprites + 83 glyphes.')

if __name__=='__main__':main()
