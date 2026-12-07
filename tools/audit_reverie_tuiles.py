"""Audit non destructif de toutes les références de tuiles des 10 payloads Réverie."""
import gzip,json,struct,collections,hashlib,argparse,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]; banks={}; results={}
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--json',type=Path,help='Rapport JSON facultatif');args=ap.parse_args()
def keys(s):
 if s in banks:return banks[s]
 for base in ['game/Content/Tile','base/Content/Tile']:
  p=R/base/(s+'.tile')
  if p.exists():
   data=p.read_bytes();ts,n=struct.unpack_from('<ii',data,0);banks[s]=(ts,{struct.unpack_from('<ii',data,8+16*i) for i in range(n)});return banks[s]
 banks[s]=None;return None
for p in sorted((R/'payload').glob('*.rsground.gz')):
 if not p.name.startswith(('WaterfallVillageCapital','reverie_')):continue
 obj=json.loads(gzip.decompress(p.read_bytes()).decode('utf-8-sig'))['Object'];count=collections.Counter();bad=[];empty=[]
 for li,layer in enumerate(obj['Layers']):
  for x,col in enumerate(layer['Tiles']):
   for y,cell in enumerate(col):
    for t in cell.get('Layers',[]):
     frames=t.get('Frames',[])
     if len(frames)>1:count['pistes_animees']+=1
     if frames and (t.get('FrameLength') or 0)<=0:bad.append(['duree',li,x,y])
     for f in frames:
      s=f.get('Sheet') or '';loc=f.get('TexLoc') or {};key=(loc.get('X'),loc.get('Y'));count['images']+=1
      if not s:count['frames_vides']+=1;empty.append([li,x,y,key]);continue
      val=keys(s)
      if val is None:bad.append(['planche_absente',s,li,x,y])
      elif key not in val[1]:bad.append(['tuile_absente',s,*key,li,x,y])
 count['planches'] = len({f['Sheet'] for layer in obj['Layers'] for col in layer['Tiles'] for cell in col for t in cell.get('Layers',[]) for f in t.get('Frames',[]) if f.get('Sheet')})
 results[p.name]={'dimensions':[len(obj['obstacles']),len(obj['obstacles'][0])],'calques':len(obj['Layers']),'counts':dict(count),'anomalies':bad[:100], 'total_anomalies':len(bad),'frames_vides_exemples':empty[:5],'sha256_obstacles':hashlib.sha256(json.dumps(obj['obstacles'],sort_keys=True,separators=(',',':')).encode()).hexdigest()}
 print(p.name, dict(count),'anomalies',len(bad),flush=True)
if len(results)!=10:raise SystemExit('Les dix payloads Réverie sont requis.')
if args.json:
 args.json.parent.mkdir(parents=True,exist_ok=True);args.json.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if any(r['total_anomalies'] for r in results.values()):raise SystemExit('Références invalides : voir le rapport.')
print('PASS : toutes les références non vides et durées contrôlées ; les images vides restent à interpréter dans leur animation.')
