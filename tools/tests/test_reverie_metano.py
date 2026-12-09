#!/usr/bin/env python3
"""Retouches localisées, synchronisation des 10 cartes, garde-fous de gameplay."""
from pathlib import Path
import collections,copy,gzip,hashlib,json,struct,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text(encoding='utf-8'))['retouches_metano']
changes={tuple(c) for c in m['cases_modifiees']}
arr=json.loads((R/m['arrondis']['manifeste']).read_text(encoding='utf-8'))
arr_cases={tuple(row['cellule']) for row in arr['cellules']}
assert len(arr_cases)==m['arrondis']['nombre_cases']==170
import reverie_fringe_calques as _fr,reverie_cafe_tapis as _ct,reverie_pont_nord as _pn,reverie_decors_vides as _dv
decors_cases={(i,x,y) for i,x,y,_,_ in _dv.charger()['cellules']}
import reverie_finitions_ponctuelles as _fp
fin_cases={(i,x,y) for i,x,y,_,_ in _fp.charger()['cellules']}
pont_cases={(6,x,y) for x,y,_ in _pn.charger()['cellules']}
cafe_cases={(6,x,y) for x,y,_ in _ct.charger()['cellules']}
fringe_cases={(i,x,y) for x,y,t,_ in _fr.charger()['cellules'] for i in (t,10)}
arbres_bord_cases={tuple(row['cellule']) for row in json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))['cellules']}
falaises_cases={tuple(row['cellule']) for row in json.loads(gzip.decompress((R/'tools/reverie_falaises_sud.json.gz').read_bytes()))['cellules']}
sous_bois_cases={tuple(row['cellule']) for row in m['sous_bois_naturel']['cellules_avant']}
chemins_restants_cases={tuple(row['cellule']) for row in m['chemins_restants']['cellules_avant']}
couture_capture_cases={tuple(row['cellule']) for row in m['couture_capture_eau']['cellules_avant']}
herbe_berges_cases={tuple(row['cellule']) for row in m['herbe_berges_locales']['cellules_avant']}
comparaison_cases={tuple(row['cellule']) for row in m['comparaison_eau_metano']['cellules_avant']}
canon_cases={tuple(row['cellule']) for row in m['eau_canonique']['cellules_avant']}
reflets_cases={tuple(row['cellule']) for row in m['reflets_eau']['cellules_avant']}
frag_cases={tuple(row['cellule']) for row in m['fragments_lacs']['cellules_avant']}
sud_cases={tuple(row['cellule']) for row in m['retouches_habitat_sud']['cellules_avant']}
old_cases={(1,x,y) for i,x,y in changes if i==1 and (i,x,y) not in sud_cases and (i,x,y) not in falaises_cases} | {(0,x,326) for x in range(28,33)} | {(0,x,81) for x in range(176,186)}
rive_cases={tuple(row['cellule']) for row in m['rive_detail']['cellules']}
assert rive_cases=={(3,35,149),(3,35,150)}
cascade_cases={tuple(row['cellule']) for row in m['cascade_boutique']['cellules']}
assert len(cascade_cases)==48
arbres_cases={tuple(row['cellule']) for row in m['arbres_interieurs']['cellules']}
assert arbres_cases=={(6,53,104),(6,63,334)}
fleurs_cases={tuple(row['cellule']) for row in m['fleurs']['cellules']}
assert fleurs_cases=={(7,54,105),(7,54,106),(7,54,107),(6,86,88),(6,34,334)}
buches_cases={tuple(row['cellule']) for row in m['fragment_buches']['cellules']}
assert buches_cases=={(4,x,y) for x in range(100,103) for y in range(366,368)}
fleurs_masquees={tuple(row['cellule']) for row in m['fleurs_masquees']['cellules']}
assert len(fleurs_masquees)==128
bassins_cases={tuple(row['cellule']) for row in m['bassins']['cellules']}
assert len(bassins_cases)==339
raccords_verts={tuple(row['cellule']) for row in m['raccords_verts_ville']['cellules']}
assert len(raccords_verts)==4908
lac_cases={tuple(row['cellule']) for row in m['grand_lac_berges']['cellules']}
assert len(lac_cases)==675
anim_cases={tuple(row['cellule']) for row in m['animation_metano_rivieres']['cellules']}
assert len(anim_cases)==588
lisieres_cases={tuple(row['cellule']) for row in m['lisieres_naturelles']['cellules']}
assert len(lisieres_cases)==m['lisieres_naturelles']['nombre_cases']==7284
interstice_cases={tuple(row['cellule']) for row in m['raccord_cascade_maison_sud']['cellules']}
assert len(interstice_cases)==32
ecume_cases={tuple(row) for row in m['ecume_sud_abaissee']['cellules_modifiees']}
assert len(ecume_cases)==92
suite_cases={tuple(row['cellule']) for row in m['suite_chemins_naturels']['cellules_avant']}
assert len(m['suite_chemins_naturels']['cellules'])==59
nord_cases={tuple(row['cellule']) for row in m['courbes_carrefour_nord']['cellules_avant']}
assert len(m['courbes_carrefour_nord']['cellules'])==112
trace_cases={tuple(row['cellule']) for row in m['traces_sable_metano']['cellules_avant']}
assert len(m['traces_sable_metano']['cellules'])==152
tente_cases={tuple(row['cellule']) for row in m['retrait_tente_bellossom']['cellules_avant']}
assert len(tente_cases)==110
assert len(old_cases)==61 and changes==fin_cases|decors_cases|pont_cases|cafe_cases|fringe_cases|arbres_bord_cases|falaises_cases|sous_bois_cases|chemins_restants_cases|couture_capture_cases|herbe_berges_cases|comparaison_cases|canon_cases|reflets_cases|frag_cases|sud_cases|tente_cases|old_cases|arr_cases|rive_cases|cascade_cases|arbres_cases|fleurs_cases|buches_cases|fleurs_masquees|bassins_cases|raccords_verts|lac_cases|anim_cases|lisieres_cases|interstice_cases|ecume_cases|suite_cases|nord_cases|trace_cases
assert sum(i==1 for i,x,y in changes)==48+len(falaises_cases)
assert all(92<=x<=110 and 159<=y<=172 for i,x,y in changes if i==1 and (i,x,y) not in sud_cases and (i,x,y) not in falaises_cases)
common=None
for name,meta in m['cartes'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc
 assert len(raw)==meta['octets'] and hashlib.sha256(raw).hexdigest()==meta['sha256']
 import reverie_decors_vides as _dv;raw=_rc.sans(_dv.sans(raw,name),name)
 a=raw.index(b'"Layers":')+len(b'"Layers":');z=raw.index(b',"AssetName":',a)
 assert hashlib.sha256(raw[:a]+raw[z:]).hexdigest()==meta['sha256_hors_calques'],name
 if common is None:common=raw[a:z]
 else:assert common==raw[a:z],name
assert common is not None
layers=json.loads(common);assert len(layers)==11
h=hashlib.sha256()
for i,l in enumerate(layers):
 for x,col in enumerate(l['Tiles']):
  for y,cell in enumerate(col):
   if (i,x,y) not in changes:
    h.update(json.dumps(cell,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode());h.update(b'\n')
assert h.hexdigest()==m['sha256_cases_hors_zones']
tsize,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile")
assert tsize==8 and len(bank)==m['cellules_banque']
for i,x,y in changes:
 if i!=1 or (i,x,y) in sud_cases or (i,x,y) in falaises_cases:continue
 cell=layers[i]['Tiles'][x][y]
 assert len(cell['Layers'])==1 and len(cell['Layers'][0]['Frames'])==1
 f=cell['Layers'][0]['Frames'][0];loc=f['TexLoc'];assert f['Sheet']==m['banque'] and (loc['X'],loc['Y']) in bank
# Cinq références de sable remplacées sans altérer les autres pistes ou données.
_,sand=read_tilesheet(R/'game/Content/Tile/Reverie_Geo_02_Chemins_sable.tile')
assert sand[259,39].getextrema()[3]==(255,255)
for row in m['couture_sud']['cases']+m['couture_est']['cases']:
 i,x,y=row['cellule'];cell=copy.deepcopy(layers[i]['Tiles'][x][y])
 if (i,x,y) in arr_cases:cell['Layers'].pop()
 f=cell['Layers'][-1]['Frames'][0]
 assert f['Sheet']=='Reverie_Geo_02_Chemins_sable' and f['TexLoc']=={'X':259,'Y':39}
 old=copy.deepcopy(cell);old['Layers'][-1]['Frames'][0]['TexLoc']={'X':row['texloc_avant'][0],'Y':row['texloc_avant'][1]}
 assert hashlib.sha256(json.dumps(old,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()==row['sha256_cellule_avant']
# Les fragments au pied de l'escalier sont transparents ; l'herbe native reste dessous.
for x,y in [(770,1370),(772,1371),(838,1370),(839,1371)]:
 cell=layers[1]['Tiles'][x//8][y//8];f=cell['Layers'][0]['Frames'][0];loc=f['TexLoc'];im=bank[loc['X'],loc['Y']]
 assert im.getpixel((x%8,y%8))[3]==0,(x,y)
print('PASS : 10 cartes, 46 cellules d’escalier et 15 cellules de coutures 170 superpositions et 2 masques de rive, autres cellules et métadonnées préservées, bouts au pied transparents.')
