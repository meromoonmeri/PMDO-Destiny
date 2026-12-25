#!/usr/bin/env python3
"""Abaisse la lune dans les deux ciels nocturnes sans déplacer l'horizon."""
from __future__ import annotations
import io, struct
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
FILES=("FALAISE_PROMONTOIRE_NUIT_CIEL", "FALAISE_PROMONTOIRE_NUIT_CIEL_RIVE_EST")
SHIFT=18

def move_moon(path: Path) -> tuple[int,int]:
    raw=path.read_bytes(); n=struct.unpack_from('<q',raw,0)[0]
    atlas=Image.open(io.BytesIO(raw[8:8+n])).convert('RGBA')
    fw,fh,rotation,count=struct.unpack_from('<iiii',raw,8+n)
    cols=max(1,atlas.width//fw); out=atlas.copy(); centers=[]
    for idx in range(count):
        x=(idx%cols)*fw; y=(idx//cols)*fh
        frame=atlas.crop((x,y,x+fw,y+fh)).convert('RGBA')
        a=np.asarray(frame).copy(); rgb=a[:,:,:3].astype(np.int16)
        # The moon body is the brightest connected object in this moon-only sky layer.
        bright=(rgb[:,:,0]>155)&(rgb[:,:,1]>145)&(rgb[:,:,2]>95)
        yy,xx=np.where(bright)
        if len(xx)<100: raise RuntimeError(f"Lune introuvable dans {path.name}, frame {idx}")
        cx=int(round(float(np.median(xx)))); centers.append(cx)
        # Idempotent: do not lower a sky that has already been moved.
        if float(np.mean(yy)) > 72:
            continue
        # Reconstruct the undisturbed horizontal sky gradient outside the halo.
        bg=np.zeros((fh,3),dtype=np.int16)
        grid=np.arange(fw)
        outside=np.abs(grid-cx)>112
        for row in range(fh): bg[row]=np.median(rgb[row,outside],axis=0)
        delta=np.maximum(rgb-bg[:,None,:],0)
        # Keep the effect local to the moon and its blue halo, then shift it down.
        xxgrid=np.abs(grid[None,:]-cx)<=112
        yygrid=np.arange(fh)[:,None] < min(fh,135)
        local=xxgrid & yygrid
        delta=np.where(local[:,:,None],delta,0)
        shifted=np.zeros_like(delta)
        if SHIFT<fh: shifted[SHIFT:]=delta[:-SHIFT]
        new=rgb-delta+shifted
        a[:,:,:3]=np.clip(new,0,255).astype(np.uint8)
        out.paste(Image.fromarray(a,'RGBA'),(x,y))
    buf=io.BytesIO();out.save(buf,format='PNG',optimize=False);png=buf.getvalue()
    path.write_bytes(struct.pack('<q',len(png))+png+raw[8+n:])
    return min(centers),max(centers)

if __name__=='__main__':
    for name in FILES:
        left,right=move_moon(ROOT/'game/Content/BG'/f'{name}.dir')
        print(f'{name}: lune abaissée de {SHIFT}px (centre x={left}..{right})')
