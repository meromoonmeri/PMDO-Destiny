#!/usr/bin/env python3
"""Ajoute les 9 nouvelles sheets *_FILTRE de l'Etang au game/Content/Tile/index.idx
(format TileGuide de RogueEssence) par copie streaming, sans tout charger en memoire."""
import shutil, struct, sys
from pathlib import Path
TILE_DIR=Path(__file__).resolve().parents[1]/'game/Content/Tile'
IDX=TILE_DIR/'index.idx'
NEW=['Reverie_Town_Objects_AUBE_FILTRE','Reverie_Town_Objects_CREP_FILTRE','Reverie_Town_Objects_NUIT_FILTRE',
     'PMD_TREES_AUBE_FILTRE','PMD_TREES_CREP_FILTRE','PMD_TREES_NUIT_FILTRE',
     'Reverie_Geo_14_Paysages_composites_AUBE_FILTRE','Reverie_Geo_14_Paysages_composites_CREP_FILTRE','Reverie_Geo_14_Paysages_composites_NUIT_FILTRE']
def read7(f):
    v=0; s=0
    while True:
        b=f.read(1)
        if not b: raise EOFError
        x=b[0]; v|=(x&0x7f)<<s; s+=7
        if not x&0x80: break
    return v
def write7(f,v):
    while v>=0x80:
        f.write(bytes([(v&0x7f)|0x80])); v>>=7
    f.write(bytes([v]))
def tile_header_positions(name):
    raw=(TILE_DIR/f'{name}.tile').read_bytes()[:8]
    ts,cnt=struct.unpack('<ii',raw)
    full=(TILE_DIR/f'{name}.tile').read_bytes(); pos={}
    for i in range(cnt):
        tx,ty,off=struct.unpack_from('<iiq',full,8+16*i); pos[(tx,ty)]=off
    return ts,pos
def node_bytes(name,ts,pos):
    import io
    buf=io.BytesIO()
    nb=name.encode('utf-8'); write7(buf,len(nb)); buf.write(nb)
    buf.write(struct.pack('<ii',ts,len(pos)))
    for (x,y),p in sorted(pos.items()): buf.write(struct.pack('<iiq',x,y,p))
    return buf.getvalue()

mode=sys.argv[1] if len(sys.argv)>1 else 'maj'
if mode=='check':
    with open(IDX,'rb') as f:
        (n,)=struct.unpack('<i',f.read(4)); print('noeuds=',n)
        want={'PMD_TREES','Reverie_Town_Objects','Reverie_Town_Animation_Tileset_AUBE_FILTRE'}
        found={}
        for _ in range(n):
            ln=read7(f); name=f.read(ln).decode(); ts,cnt=struct.unpack('<ii',f.read(8))
            if name in want:
                pos={}
                for _ in range(cnt):
                    x,y,p=struct.unpack('<iiq',f.read(16)); pos[(x,y)]=p
                found[name]=(ts,pos); print(name,'ts',ts,'entrees',cnt)
            else:
                f.seek(cnt*16,1)
        print('fin a',f.tell(),'taille',IDX.stat().st_size)
        for name in NEW: print('nouveau present?',name,name in found)
        for name in want:
            if name in found:
                ts,pos=tile_header_positions(name)
                print(name,'index==en-tete .tile :',found[name][1]==pos)
else:
    shutil.copy2(IDX,'/tmp/index_tile_etang_backup.idx')
    print('backup -> /tmp/index_tile_etang_backup.idx')
    tmp=TILE_DIR/'.index_tile_en_cours.tmp'
    present=set()
    with open(IDX,'rb') as src, open(tmp,'wb') as dst:
        (n,)=struct.unpack('<i',src.read(4))
        assert n>0
        dst.write(struct.pack('<i',n+len(NEW)))
        for _ in range(n):
            start=src.tell()
            ln=read7(src); name=src.read(ln).decode(); present.add(name)
            ts,cnt=struct.unpack('<ii',src.read(8)); src.seek(cnt*16,1)
            end=src.tell()
            assert end-start>=8+ln+8
            src.seek(start)
            remaining=end-start
            while remaining>0:
                chunk=src.read(min(1<<20,remaining)); dst.write(chunk); remaining-=len(chunk)
    missing=[s for s in NEW if s in present]
    assert not missing, f'deja presents: {missing}'
    with open(tmp,'ab') as dst:
        for name in NEW:
            ts,pos=tile_header_positions(name)
            dst.write(node_bytes(name,ts,pos))
            print('ajoute',name,'ts',ts,'entrees',len(pos))
    tmp.replace(IDX)
    print('index mis a jour:',IDX.stat().st_size,'octets')
