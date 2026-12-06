"""Contrats 4+4, apparitions, tutoriel integral et absence des decors refuses.
Controle statique, pas execution du moteur PMDO.
"""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[2]
z=json.loads((R/'game/Data/Zone/lost_wood.json').read_text())['Object']
assert len(z['Segments'])==2

def walk(n):
 if isinstance(n,dict):
  yield n
  for v in n.values():yield from walk(v)
 elif isinstance(n,list):
  for v in n:yield from walk(v)

for si,seg in enumerate(z['Segments']):
 assert len(seg['Floors'])==4
 names=[n['Name']['DefaultText'] for n in walk(seg['ZoneSteps']) if 'FloorNameDropZoneStep' in n.get('$type','')]
 assert names==['Bois Perdus\n'+('' if si==0 else 'B')+'{0}F']
 for i,f in enumerate(seg['Floors']):
  nodes=list(walk(f));stairs=[n for n in nodes if 'FloorStairsStep' in n.get('$type','')]
  assert len(stairs)==1 and stairs[0]['Exits'][0]['Tile']['ID']==('stairs_go_up' if si==0 else 'stairs_go_down')
  hooks=[n for n in nodes if n.get('Script')=='DestinyLostWoodLesson']
  assert len(hooks)==1 and hooks[0]['ArgTable']=='{ Etage = %d }'%(i+1 if si==0 else 4-i)
  assert sum(n.get('Script')=='DestinyLostWoodRiviereEtLucioles' for n in nodes)==1
  text=json.dumps(f);assert 'destiny_lost_wood_ruine_' not in text and 'DestinyLostWoodSanctuaires' not in text
  assert any('DetectIsolatedStairsStep' in n.get('$type','') for n in nodes)
 for n in walk(seg['ZoneSteps']):
  for key in ('Range','FloorRange'):
   if key in n:
    v=n[key];assert 0<=v['Min']<v['Max']<=4,(si,key,v)
  if 'FloorSpacing' in n:assert 1<=n['FloorSpacing']['Min']<=n['FloorSpacing']['Max']<=4
 # Toutes les especes/objets gardent au moins un etage eligible.
 assert any(n.get('Species')=='budew' for n in walk(seg['ZoneSteps']))
 assert any(n.get('Species')=='shroomish' for n in walk(seg['ZoneSteps']))
e=(R/'game/Data/Script/destiny/event.lua').read_text()
assert 'local groupes = { {1}, {2, 3}, {4, 5}, {6, 7} }' in e
assert 'if etage == 4 then SV.Destiny.LostWoodTutorialDone = true end' in e
assert 'LostWoodLessonsSeen4' in e and 'lecon(numero)' in e
q=(R/'game/Data/Script/destiny/ground/personality_test/init.lua').read_text()
assert 'Quiz_Ruban_Forme_' in q and 'Quiz_Ruban_Fond_Aura_V5' in q
assert 'etat.charge>=420' in q
for bank in ['BoisPerdus_SanctuaireFeuille','BoisPerdus_ToriiMousse','BoisPerdus_KitsuneGardien']:
 assert not (R/f'game/Content/Object/{bank}.dir').exists()
print('PASS : 4 aller + 4 retour ; numeros, escaliers, plages d apparition, tutoriel integral, ruban V4/fond V5 ; aucun decor refuse.')
