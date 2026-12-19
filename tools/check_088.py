import json,xml.etree.ElementTree as ET
from pathlib import Path
r=Path(__file__).resolve().parents[1]
def data(p):return json.loads((r/p).read_bytes())
assert ET.parse(r/'engine/PMDC/PMDC.csproj').findtext('.//AssemblyVersion')=='0.8.14'
assert data('docs/SOURCE_LOCK.json')['game_version']=='0.8.14'
for d in ['base','game']:
 for f in (r/d/'Data/Item').glob('*.json'):
  if b'AutoReviveEvent' in f.read_bytes():
   states=data(f)['Object']['ItemStates'];assert any('ReviveState' in x['$type'] and x['HPDenominator']>0 for x in states),f
z=data('game/Data/Zone/reverie.json')['Object']['GroundMaps'];assert z==data('game/Data/Zone/index.idx')['Object']['reverie']['Grounds']
for n in ['reverie_defile','reverie_marche_noir','reverie_lacets','dojo_kingambit_sanctuaire']+['ponton_sablefin_'+a for a in ['jour','aube','crepuscule','nuit']]:
 assert n in z and data('game/Data/Ground/'+n+'.rsground')['Object']['AssetName']==n
 assert (r/'game/Data/Script/destiny/ground'/n/'init.lua').is_file()
print('Destiny 0.8.8 : moteur, états de résurrection, zones et raccords déclarés OK')
