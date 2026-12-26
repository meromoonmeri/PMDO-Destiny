#!/usr/bin/env python3
"""Propage les layers 9/10 (objets) du .rsground Drive (Jour) vers aube/crepuscule/nuit,
avec le filtre d'ambiance (LUT exacte des *_FILTRE existantes, espace premultiplie).
Genere les .tile *_FILTRE manquants dans game/Content/Tile du repo."""
import copy, io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

REPO=Path(__file__).resolve().parents[1]
TILE_DIR=REPO/'game/Content/Tile'
GROUND_DIR=REPO/'game/Data/Ground'
DRIVE=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/home/user/etang_update/etang_drive.rsground')
SUFFIX={'aube':'_AUBE_FILTRE','crepuscule':'_CREP_FILTRE','nuit':'_NUIT_FILTRE'}

def load_raw(name,dir_=TILE_DIR):
    raw=(dir_/f'{name}.tile').read_bytes()
    ts,count=struct.unpack_from('<ii',raw,0); tiles={}
    for i in range(count):
        tx,ty,off=struct.unpack_from('<iiq',raw,8+16*i); ln=struct.unpack_from('<q',raw,off)[0]
        tiles[(tx,ty)]=np.array(Image.open(io.BytesIO(raw[off+8:off+8+ln])).convert('RGBA'),dtype=np.uint8)
    return ts,tiles
def save_raw(name,ts,tiles,dir_=TILE_DIR):
    items=[]
    for (tx,ty) in sorted(tiles):
        arr=tiles[(tx,ty)]
        if not (arr[:,:,3]>0).any(): continue
        buf=io.BytesIO(); Image.fromarray(arr,'RGBA').save(buf,format='PNG')
        items.append((tx,ty,buf.getvalue()))
    hs=8+16*len(items); chunks=[]; offs=[]; cur=hs
    for tx,ty,png in items:
        offs.append((tx,ty,cur)); chunks.append(struct.pack('<q',len(png))); chunks.append(png); cur+=8+len(png)
    out=bytearray(struct.pack('<ii',ts,len(items)))
    for tx,ty,off in offs: out.extend(struct.pack('<iiq',tx,ty,off))
    for c in chunks: out.extend(c)
    (dir_/f'{name}.tile').write_bytes(bytes(out))
    return len(items)
def unprem(arr):
    out=arr.copy(); a=arr[:,:,3]; m=(a>0)&(a<255)
    if m.any():
        af=a[m].astype(np.float32)/255.0
        for ch in range(3): out[:,:,ch][m]=np.clip(np.round(out[:,:,ch][m].astype(np.float32)/af),0,255)
    out[a==0]=0; return out
def apply_luts(arr,luts):
    out=arr.copy(); m=out[:,:,3]>0
    for ch in range(3): out[:,:,ch][m]=luts[ch][out[:,:,ch][m]]
    return out

# --- 1. LUTs exactes (paires opaques Animation -> *_FILTRE) + fit lineaire pour le reste
_,anim_raw=load_raw('Reverie_Town_Animation_Tileset')
anim={k:unprem(v) for k,v in anim_raw.items()}
def build_luts(amb,sfx):
    _,dst_raw=load_raw('Reverie_Town_Animation_Tileset'+sfx)
    dst={k:unprem(v) for k,v in dst_raw.items()}
    pairs=[{} for _ in range(3)]
    for k,sim in anim.items():
        if k not in dst: continue
        sa=sim; da=dst[k]; m=(sa[:,:,3]==255)&(da[:,:,3]==255)
        for ch in range(3):
            for sv,dv in zip(sa[:,:,ch][m].tolist(),da[:,:,ch][m].tolist()):
                assert pairs[ch].get(sv,dv)==dv,'conflit LUT'
                pairs[ch][sv]=dv
    luts=[]
    for ch in range(3):
        xs=np.array(sorted(pairs[ch]),dtype=np.float64); ys=np.array([pairs[ch][int(k)] for k in xs],dtype=np.float64)
        slope,intercept=np.polyfit(xs,ys,1)
        luts.append(np.array([pairs[ch].get(v,int(np.clip(round(slope*v+intercept),0,255))) for v in range(256)],dtype=np.uint8))
        print(f'[lut] {amb} canal{ch}: {len(pairs[ch])} valeurs exactes, pente={slope:.4f} ordonnee={intercept:.2f}')
    # preuve : regeneration dans l'espace premultiplie stocke
    bad=badopaque=0
    for k,sarr in anim_raw.items():
        if k not in dst_raw: continue
        r=apply_luts(sarr,luts); d=dst_raw[k]
        if not (r==d).all(): bad+=1
        m=d[:,:,3]==255
        if not (r[:,:, :3][m]==d[:,:, :3][m]).all(): badopaque+=1
    print(f'[lut] {amb}: regeneration -> {bad} tuile(s) differente(s) au total, {badopaque} sur pixels opaques')
    assert badopaque==0
    return luts
LUTS={amb:build_luts(amb,sfx) for amb,sfx in SUFFIX.items()}

# --- 2. Generation des sheets filtre manquantes
for base in ['Reverie_Town_Objects','PMD_TREES','Reverie_Geo_14_Paysages_composites']:
    ts,tiles=load_raw(base)
    for amb,sfx in SUFFIX.items():
        new={k:apply_luts(v,LUTS[amb]) for k,v in tiles.items()}
        n=save_raw(base+sfx,ts,new)
        print(f'[genere] {base}{sfx}.tile ({n} tuiles, ts={ts})')

# --- 3. Propagation rsground
def load_doc(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
drive=load_doc(DRIVE)['Object']
new_layers=copy.deepcopy(drive['Layers'][9:11])
assert [l['Name'] for l in new_layers]==['Layer 9','Layer 10']
drive_gos=copy.deepcopy(drive['Entities'][0].get('GroundObjects') or [])
assert len(drive_gos)==3
KNOWN={'Reverie_Town_Animation_Tileset','Reverie_Town_Objects','PMD_TREES','Reverie_Geo_14_Paysages_composites'}
def remap_layers(layers,amb):
    out=copy.deepcopy(layers); sfx=SUFFIX[amb]
    for L in out:
        for col in L['Tiles']:
            for t in col:
                if not t: continue
                for lay in t.get('Layers') or []:
                    for fr in lay.get('Frames') or []:
                        s=fr.get('Sheet') or ''
                        if s in KNOWN: fr['Sheet']=s+sfx
                        elif s!='': raise AssertionError(f'sheet inconnue {s!r}')
    return out
def nz_count(L):
    return sum(1 for col in L['Tiles'] for t in col if t and (t.get('Tile') or t.get('AutoTileset') or t.get('Layers')))
for amb in ['jour','aube','crepuscule','nuit']:
    p=GROUND_DIR/f'etangdudoyen_{amb}.rsground'
    doc=load_doc(p); o=doc['Object']; orig=copy.deepcopy(o)
    assert len(o['Layers'])==9,(amb,len(o['Layers']))
    assert len(o['Entities'][0].get('GroundObjects') or [])==0
    o['Layers']=o['Layers']+(new_layers if amb=='jour' else remap_layers(new_layers,amb))
    o['Entities'][0]['GroundObjects']=copy.deepcopy(drive_gos)
    assert o['Layers'][:9]==orig['Layers']
    assert o['obstacles']==orig['obstacles']
    assert o['Entities'][0].get('Markers')==orig['Entities'][0].get('Markers')
    assert o['Entities'][0].get('MapChars')==orig['Entities'][0].get('MapChars')
    assert o.get('Music')==orig.get('Music') and o.get('AssetName')==orig.get('AssetName')
    assert o.get('Decorations')==orig.get('Decorations')
    sheets=set()
    for L in o['Layers'][9:]:
        assert len(L['Tiles'])==96 and len(L['Tiles'][0])==72
        for col in L['Tiles']:
            for t in col:
                if not t: continue
                for lay in t.get('Layers') or []:
                    for fr in lay.get('Frames') or []:
                        if fr.get('Sheet'): sheets.add(fr['Sheet'])
    for s in sheets: assert (TILE_DIR/f'{s}.tile').exists(),f'sheet manquante {s}'
    counts=[nz_count(o['Layers'][9]),nz_count(o['Layers'][10])]
    p.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'[rsground] {amb}: layers=11, tuiles L9/L10={counts}, GO=3, sheets={sorted(sheets)}, {p.stat().st_size} octets')
print('TERMINE')
