#!/usr/bin/env python3
"""Retrait réversible : décor et collisions seulement, PNJ et boutique conservés."""
from pathlib import Path
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2]
meta=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']
m=meta['retrait_tente_bellossom']
fragments_avant={tuple(z['cellule']):z['contenu'] for z in meta['fragments_lacs']['cellules_avant']}
sud_avant={tuple(z['cellule']):z['contenu'] for z in meta['retouches_habitat_sud']['cellules_avant']}
old={tuple(z['cellule']):z['contenu'] for z in m['cellules_avant']};assert len(old)==m['pistes_retires']==110
T=[tuple(t) for t in m['obstacles_retablis']];assert len(T)==44
assert (R/'game/Content/Tile/Reverie_Tente_Bellossom.tile').is_file()
for name,sha in m['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc;import reverie_decors_vides as _dv0;raw=_rc.sans(_dv0.sans(raw,name),name);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);layers=json.loads(raw[a:b])
 sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr;_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
 for _tree in json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_tree['cellule'];layers[_i]['Tiles'][_x][_y]=_tree['avant']
 for _rec in json.loads(gzip.decompress((R/'tools/reverie_falaises_sud.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_rec['cellule'];layers[_i]['Tiles'][_x][_y]=_rec['avant']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['sous_bois_naturel']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['chemins_restants']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['couture_capture_eau']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['herbe_berges_locales']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['comparaison_eau_metano']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['eau_canonique']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['reflets_eau']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for l in layers:
  for col in l['Tiles']:
   for cell in col:
    for tr in cell.get('Layers',[]):
     assert all(f['Sheet']!='Reverie_Tente_Bellossom' for f in tr.get('Frames',[]))
 for (i,x,y),prior in fragments_avant.items():layers[i]['Tiles'][x][y]=prior
 for (i,x,y),prior in sud_avant.items():layers[i]['Tiles'][x][y]=prior
 for (i,x,y),prior in old.items():
  keep=[tr for tr in prior['Layers'] if not any(f['Sheet']=='Reverie_Tente_Bellossom' for f in tr.get('Frames',[]))]
  current=layers[i]['Tiles'][x][y];assert current.get('Layers',[])==keep
  if keep:
   rest=dict(prior);rest['Layers']=keep;assert current==rest
  else:assert current=={}
  layers[i]['Tiles'][x][y]=prior
 raw=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:]
 a=raw.index(b'"obstacles":')+12;b=raw.index(b',"rand":',a);obstacles=json.loads(raw[a:b]);clear=name.startswith(('WaterfallVillageCapital','reverie_centre','reverie_nord'))
 for x,y in T:
  assert obstacles[x][y]['Tags']==(0 if clear else 1)
  if clear:obstacles[x][y]['Tags']=1
 raw=raw[:a]+json.dumps(obstacles,ensure_ascii=False,separators=(',',':')).encode()+raw[b:]
 assert hashlib.sha256(raw).hexdigest()==sha,name
scripts=[(R/f'game/Data/Script/destiny/ground/WaterfallVillageCapital{s}/init.lua').read_text() for s in ('','_Dev')];assert scripts[0]==scripts[1];s=scripts[0]
assert "nom = 'ComptoirBellossom'" not in s
assert "if map:FindObject('ComptoirBellossom') then GROUND:RemoveObject('ComptoirBellossom') end" in s
assert "habitant_du_quartier(map, 'Bellossom_Boutique', 'bellossom'" in s
assert "function ville.Bellossom_Boutique_Action" in s and "ouvrir_boutique(personnage, 'bellossom', assortiments_bellossom" in s
for item in ('gummi_green','gummi_royal','berry_sitrus','seed_warp'):assert item in s
print('PASS : retrait réversible des 110 pistes et 44 cases du stand ; dix cartes, sauvegardes, PNJ et assortiment préservés.')
