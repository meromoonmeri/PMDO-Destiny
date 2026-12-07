#!/usr/bin/env python3
"""Inventaire de trois motifs floraux animés de Réverie, sans modifier la carte.

Les tuiles non détectées et les autres objets exigent une revue visuelle : il
ne s'agit pas d'une preuve d'absence de défaut dans toute la ville.
"""
import collections,gzip,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def inventaire(o):
    groups=collections.defaultdict(list)
    for li in (4,5,6,7,8,9):
        for x,col in enumerate(o['Layers'][li]['Tiles']):
            for y,cell in enumerate(col):
                for track in cell.get('Layers',[]):
                    fs=track.get('Frames',[])
                    if not fs or fs[0]['Sheet']!='Reverie_Geo_13_Objets_frames':continue
                    q=fs[0]['TexLoc'];tx,ty=q['X'],q['Y'];spec=None
                    if 0<=tx<=2 and 0<=ty<=1 and len(fs)==5:spec=('colorée',0,0,3,2)
                    elif 0<=tx<=2 and 8<=ty<=10 and len(fs)==4:spec=('blanche4',0,8,3,3)
                    elif 5<=tx<=7 and 8<=ty<=10 and len(fs)==3:spec=('blanche3',5,8,3,3)
                    if spec:
                        kind,bx,by,w,h=spec;groups[(kind,x-tx+bx,y-ty+by,w,h)].append((li,x,y,tx-bx,ty-by))
    result=[]
    for (kind,x,y,w,h),values in sorted(groups.items()):
        found={(v[3],v[4]) for v in values};missing=sorted({(dx,dy) for dx in range(w) for dy in range(h)}-found)
        result.append({'motif':kind,'origine':[x,y],'cases':len(found),'manquantes':[list(z) for z in missing], 'calques':sorted({v[0] for v in values})})
    return result

if __name__=='__main__':
    o=json.loads(gzip.decompress((ROOT/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];rows=inventaire(o)
    missing=[r for r in rows if r['manquantes']]
    print(json.dumps({'motifs':len(rows),'par_type':dict(collections.Counter(r['motif'] for r in rows)),'motifs_incomplets':missing},ensure_ascii=False,indent=2))
    raise SystemExit(bool(missing))
