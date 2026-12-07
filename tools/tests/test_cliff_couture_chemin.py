#!/usr/bin/env python3
"""Couture du sud : 4 ambiances, 4 phases et combat 8 phases sans dérive hors zone."""
from pathlib import Path
import hashlib,json,struct,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
manifest=json.loads((R/'tools/cliffdaytest_couture_manifest.json').read_text())
banks={}
for name,meta in manifest['tiles'].items():
 p=R/'game/Content/Tile'/(name+'.tile');raw=p.read_bytes();ts,n=struct.unpack_from('<ii',raw,0);selected={tuple(x) for x in meta['modifiees']};h=hashlib.sha256()
 for i in range(n):
  x,y,off=struct.unpack_from('<iiq',raw,8+16*i)
  if (x,y) in selected:continue
  size=struct.unpack_from('<q',raw,off)[0];h.update(struct.pack('<ii',x,y));h.update(raw[off+8:off+8+size])
 assert h.hexdigest()==meta['sha256_hors_modifications'],name
 _,banks[name]=read_tilesheet(p)
for name,b in banks.items():
 if name=='CLIFFDAYTEST_BATTLE_BASE_24':continue
 for ph in range(4):
  donor=b[92,96+99*ph];assert donor.getextrema()[3]==(255,255) and len(set(donor.getdata()))==1
  for x in (92,93,94):assert b[x,95+99*ph].tobytes()==donor.tobytes(),(name,ph,x)
base=banks['CLIFFDAYTEST_BATTLE_BASE_24'];day=banks['PICHU_CLIFF_DAY_TERRAIN']
for ph in range(8):
 for gx in (92,93,94):
  bx=gx//3;px=(gx%3)*8
  assert base[bx,31+33*ph].crop((px,16,px+8,24)).tobytes()==day[gx,95+99*(ph%4)].tobytes(),(ph,gx)
print('PASS : couture limitée, 4 ambiances et 8 phases combat synchronisées ; reste des banques intact.')
