#!/usr/bin/env python3
"""Contrôle 11 calques, index de tuiles et compilation non destructive."""
from pathlib import Path
import hashlib,ijson,json,sys,tempfile,gzip
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools'));import compiler_carte_reverie as compiler
GAME=ROOT/'game';dev=GAME/'Data/Ground/WaterfallVillageCapital_Dev.rsground';jeu=GAME/'Data/Ground/WaterfallVillageCapital.rsground';tiles=GAME/'Content/Tile'
assert dev.is_file() and jeu.is_file();assert (GAME/'Data/Script/destiny/ground/WaterfallVillageCapital_Dev/init.lua').read_bytes()==(GAME/'Data/Script/destiny/ground/WaterfallVillageCapital/init.lua').read_bytes()
assert len([p for p in tiles.glob('Reverie_Geo_*.tile') if not p.stem.endswith('_FILTRE')])==14 and (tiles/'Reverie_Corrections_Audit.tile').is_file()
lot=json.loads((ROOT/'tools/reverie_polish_manifest.json').read_text(encoding='utf-8'))
names=[];water=0;seq=[];durations={}
with dev.open('rb') as f:
 assert f.read(3)==b'\xef\xbb\xbf'
 for i,layer in enumerate(ijson.items(f,'Object.Layers.item')):
  names.append(layer['Name']);seq.append(0);assert layer['Visible'] and layer['Layer']==(4 if i==10 else 0)
  for col in layer['Tiles']:
   for cell in col:
    for anim in cell.get('Layers',[]):
     seq[i]+=1
     subset=[fr for fr in anim['Frames'] if fr['Sheet']=='Reverie_Geo_11_Cascades_frames']
     if subset:
      assert all(not fr['Sheet'] or fr in subset for fr in anim['Frames']);assert len(anim['Frames'])==4 and anim['FrameLength'] in (6,10);water+=1;durations[anim['FrameLength']]=durations.get(anim['FrameLength'],0)+1
assert names==['Base','Cliffs','River','Layer 4','Objects Under','Objects Under Anim','Objects','Objects Anim','Objects Over','Objects Over Anim','Fringe']
assert water==792 and durations=={10:712,6:80},(water,durations)
# Comptes des calques : chaque retrait et ajout local est identifié dans les passes documentées.
avant,apres=lot['pistes']['avant'],lot['pistes']['apres']
assert seq==lot['retouches_metano']['pistes'] and sum(avant)==177423
fpd=lot['retouches_metano']['finitions_ponctuelles']['pistes_par_calque']  # finitions ponctuelles : delta par calque
assert seq[0]==fpd[0]+lot['recadrage_sud']['pistes'][0]+lot['retouches_metano']['arrondis']['nombre_cases']-2
assert seq[1]==fpd[1]+lot['recadrage_sud']['pistes'][1]-2+lot['retouches_metano']['falaises_sud']['delta_pistes']
assert seq[2]==fpd[2]+lot['recadrage_sud']['pistes'][2]+len(lot['retouches_metano']['cascade_boutique']['cellules'])+lot['retouches_metano']['bassins']['delta_pistes'][2]+lot['retouches_metano']['ecume_sud_abaissee']['pistes_cascade_prolongees']
assert seq[3]==fpd[3]+lot['recadrage_sud']['pistes'][3]+sum(1 for row in lot['retouches_metano']['chemins_restants']['placements'] if row['cellule'][0]==3)+lot['retouches_metano']['couture_capture_eau']['nombre_cases']+lot['retouches_metano']['herbe_berges_locales']['nombre_cases']+len(lot['retouches_metano']['rive_detail']['cellules'])+lot['retouches_metano']['raccords_verts_ville']['nombre_cases']+lot['retouches_metano']['raccord_cascade_maison_sud']['pistes_ajoutees']+len(lot['retouches_metano']['suite_chemins_naturels']['cellules'])+len(lot['retouches_metano']['courbes_carrefour_nord']['cellules'])+len(lot['retouches_metano']['traces_sable_metano']['cellules'])+len(lot['retouches_metano']['retouches_habitat_sud']['cellules'])+len(lot['retouches_metano']['fragments_lacs']['cellules'])+sum(1 for row in lot['retouches_metano']['reflets_eau']['pistes'] if row['cellule'][0]==3)+sum(1 for row in lot['retouches_metano']['eau_canonique']['coutures'] if row['cellule'][0]==3)-sum(1 for row in lot['retouches_metano']['eau_canonique']['reflets_ajoutes_retires'] if row[0]==3)
delta=lot['retouches_metano']['fleurs_masquees']['delta_pistes']
assert seq[4]==fpd[4]+lot['recadrage_sud']['pistes'][4]-len(lot['retouches_metano']['fragment_buches']['cellules'])+delta[4]
assert seq[5]==fpd[5]+lot['recadrage_sud']['pistes'][5]+delta[5]
assert seq[6]==fpd[6]+lot['retouches_metano']['arbres_bord_complets']['delta_pistes']+lot['recadrage_sud']['pistes'][6]+sum(1 for row in lot['retouches_metano']['sous_bois_naturel']['placements'] if row['cellule'][0]==6)+sum(1 for row in lot['retouches_metano']['chemins_restants']['placements'] if row['cellule'][0]==6)+len(lot['retouches_metano']['arbres_interieurs']['cellules'])+delta[6]-lot['retouches_metano']['retrait_tente_bellossom']['pistes_retires']-1+1+42+418  # +1 : coin droit du tapis du café ; +42 : ombre du pont nord ; +418 : décors de l'herbe nue
assert seq[7]==fpd[7]+lot['recadrage_sud']['pistes'][7]+sum(1 for row in lot['retouches_metano']['sous_bois_naturel']['placements'] if row['cellule'][0]==7)+3+delta[7]-1+36+sum(1 for row in lot['retouches_metano']['reflets_eau']['pistes'] if row['cellule'][0]==7)-sum(1 for row in lot['retouches_metano']['eau_canonique']['reflets_ajoutes_retires'] if row[0]==7)
assert seq[8]==fpd[8]+lot['recadrage_sud']['pistes'][8]+lot['retouches_metano']['calques_devant_personnages']['vers_calque_8']
assert seq[9]==fpd[9]+lot['recadrage_sud']['pistes'][9]+lot['retouches_metano']['calques_devant_personnages']['vers_calque_9']+len(lot['retouches_metano']['eau_canonique']['rive_maison_rose']['placements'])
assert seq[10]==0==lot['retouches_metano']['calques_devant_personnages']['calque_fringe_apres']
assert [i for i,(a,b) in enumerate(zip(avant,apres)) if a!=b]==[0,6]
assert avant[0]-apres[0]==sum(z['pistes_statiques_regroupees'] for z in lot['chemins'])
assert apres[6]-avant[6]==76*len(lot['arbres'])-sum(a['cellules_rognées'] for a in lot['arbres'])
with gzip.open(ROOT/'tools/reverie_reference_0.4.19/WaterfallVillageCapital_Dev.rsground.gz','rb') as f:
 assert f.read(3)==b'\xef\xbb\xbf';assert sum(1 for _ in ijson.items(f,'Object.Layers.item'))==37
with tempfile.TemporaryDirectory() as tmp:
 dst=Path(tmp)/'test.rsground';compiler.compile_map(dev,tiles,dst)
 assert hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256(jeu.read_bytes()).digest()
 existing=Path(tmp)/'personnel.rsground';existing.write_bytes(b'proteger')
 try:compiler.compile_map(dev,tiles,existing);raise AssertionError('Destination existante non protégée')
 except ValueError:pass
 assert existing.read_bytes()==b'proteger'
print('PASS 11 calques, cascades, compilation exacte et protection des fichiers ; témoin historique 37 calques.')
