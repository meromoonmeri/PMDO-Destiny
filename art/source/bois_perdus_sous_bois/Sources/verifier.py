#!/usr/bin/env python3
"""Contrôles indépendants d’identité de l’eau, de format et des raccords."""
from pathlib import Path
from PIL import Image
import itertools,json,re
import numpy as np
from generer import ROOT,REF,SLOTS,INDEX,mask,adjacency,tile,sha,git_blob
import xml.etree.ElementTree as ET

def main():
    meta=json.loads((ROOT/'References/SOURCE.json').read_text());frames=sorted(REF.glob('*_frame*.png'))
    assert len(frames)==32
    assert {re.match(r'tileset_0_frame(\d)_\d+\.(\d+)\.png',p.name).groups() for p in frames}=={('0','25'),('1','15')}
    for name,blob in meta['blobs'].items():assert git_blob(REF/name)==blob
    assert len(INDEX)==47 and SLOTS.count(-1)==1
    for folder in sorted((ROOT/'DTEF').iterdir()):
        assert ET.parse(folder/'tileset.dtef.xml').getroot().attrib['dimensions']=='24'
        for v in range(3):
            before=Image.open(REF/f'tileset_{v}.png').convert('RGBA');after=Image.open(folder/f'tileset_{v}.png').convert('RGBA')
            assert before.size==after.size==(432,192)
            assert before.crop((0,0,144,192)).tobytes()==after.crop((0,0,144,192)).tobytes()
            assert before.crop((144,0,288,192)).tobytes()==after.crop((144,0,288,192)).tobytes()
            for code in INDEX:assert tile(after,2,code).getchannel('A').getextrema()==(255,255)
            # Emplacement DTEF réservé : aucun dessin accidentel dans la case vide.
            j=SLOTS.index(-1);x=(12+j%6)*24;y=j//6*24
            assert not after.crop((x,y,x+24,y+24)).getchannel('A').getbbox()
        for file in frames:assert sha(file)==sha(folder/file.name),(folder,file.name)
        assert sha(REF/'tileset_more.png')==sha(folder/'tileset_more.png')
    # Les deux côtés d’un raccord doivent s’ouvrir exactement sur les mêmes pixels.
    checks=0
    for vertical in (False,True):
        w,h=(3,4) if vertical else (4,3)
        centers=((1,1),(1,2)) if vertical else ((1,1),(2,1))
        others=[(x,y) for y in range(h) for x in range(w) if (x,y) not in centers]
        for bits in range(1<<len(others)):
            grid=[['.' for _ in range(w)] for _ in range(h)]
            for x,y in centers:grid[y][x]='p'
            for i,(x,y) in enumerate(others):
                if bits>>i&1:grid[y][x]='p'
            a,b=[mask(adjacency(grid,x,y,'p')) for x,y in centers]
            one,two=(a[23,:],b[0,:]) if vertical else (a[:,23],b[:,0])
            assert np.array_equal(one,two),(vertical,bits)
            checks+=1
    assert checks==2048
    report=dict(result='PASS',source_pngs=36,dtef_folders=2,variants_per_folder=3,adjacency_masks=47,water_animation_pngs_identical_per_folder=32,water_static_regions_identical=6,walls_static_regions_identical=6,path_adjacency_cases=checks,water_timing_ticks={'layer0':25,'layer1':15},pmdo_native_import_tested=False,game_modified=False)
    (ROOT/'VALIDATION.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
