#!/usr/bin/env python3
"""Variante DTEF autonome de MystifyingForest : sous-bois et sentiers assortis.
Aucun fichier du jeu n’est modifié. Eau/animations copiées depuis la référence.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import hashlib,json,math,random,re,shutil
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'References/MystifyingForest'
OUT=ROOT/'DTEF'
SLOTS=(137,155,19,9,10,3,205,255,55,5,0,6,76,110,38,12,1,-1,63,207,11,8,15,2,159,111,14,13,4,7,127,239,77,39,27,139,191,223,141,23,46,78,143,31,79,47,95,175)
INDEX={code:i for i,code in enumerate(SLOTS) if code>=0}
TILE=24
SOIL=[(119,71,71),(103,63,63),(135,79,71),(159,87,79),(95,55,39)]
FLOOR=[(103,79,55),(87,71,47),(119,87,63),(135,103,71),(79,63,39)]
TRAIL=[(135,95,71),(119,79,55),(151,111,79),(167,127,87),(103,71,47)]
MOSS=[(55,95,47),(0,79,55),(79,143,63)]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git_blob(p):
    b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def same(a,b):return a.tobytes()==b.tobytes()
def tile(sheet,part,code):
    i=INDEX[code];x=(part*6+i%6)*24;y=i//6*24
    return sheet.crop((x,y,x+24,y+24))

def mask(code):
    """47 voisinages : S,W,N,E puis SW,NW,NE,SE (convention PMDO)."""
    s,w,n,e=[bool(code&(1<<i)) for i in range(4)]
    a=np.ones((24,24),dtype=bool)
    if not n:a[:4,:]=False
    if not s:a[20:,:]=False
    if not w:a[:,:4]=False
    if not e:a[:,20:]=False
    for y in range(24):
        for x in range(24):
            # Arrondis extérieurs ; les centres et croisements restent ouverts.
            for cx,cy,missing in ((8,8,not n and not w),(15,8,not n and not e),(8,15,not s and not w),(15,15,not s and not e)):
                qx=(x<8 if cx==8 else x>15);qy=(y<8 if cy==8 else y>15)
                if missing and qx and qy and (x-cx)**2+(y-cy)**2>16:a[y,x]=False
            # Coins rentrants si la diagonale n’existe pas ; rayon égal à la bordure.
            for cx,cy,active,bit in ((0,23,s and w,4),(0,0,n and w,5),(23,0,n and e,6),(23,23,s and e,7)):
                if active and not code&(1<<bit) and (x-cx)**2+(y-cy)**2<16:a[y,x]=False
    return a

def textures(base,variant):
    source=np.array(tile(base,2,255));ground=source.copy();clean=source.copy()
    rng=random.Random(725+variant)
    for y in range(24):
        for x in range(24):
            rgb=tuple(source[y,x,:3]);ind=SOIL.index(rgb) if rgb in SOIL else None
            if ind is not None:ground[y,x,:3]=FLOOR[ind];clean[y,x,:3]=TRAIL[ind]
            else:clean[y,x,:3]=TRAIL[(x*7+y*3)%5]
    # Les variantes partagent la même bordure ; uniquement leurs intérieurs changent.
    centers=[(8,9,4,3),(16,16,3,4)] if variant==0 else ([(10,14,5,3),(16,7,3,2)] if variant==1 else [(8,7,3,3),(14,15,5,3)])
    for y in range(4,20):
        for x in range(4,20):
            rgb=tuple(source[y,x,:3])
            if rgb not in SOIL:continue # fleurs et petites pousses canoniques conservées
            inside=any(((x-cx)/rx)**2+((y-cy)/ry)**2<1 for cx,cy,rx,ry in centers)
            if inside and rng.random()<.76:ground[y,x,:3]=MOSS[0 if rgb in SOIL[:2] else 1 if rng.random()<.72 else 2]
            elif variant and rng.random()<.08:ground[y,x,:3]=FLOOR[rng.randrange(5)]
    if variant:
        decor=np.array(tile(Image.open(REF/f'tileset_{variant}.png').convert('RGBA'),2,255))
        for y in range(4,20):
            for x in range(4,20):
                if decor[y,x,3] and tuple(decor[y,x,:3]) not in SOIL:
                    ground[y,x]=decor[y,x] # pousses/fleurs de la variante native, sans retouche de palette
    return ground,clean

def path_tile(ground,clean,code):
    a=ground.copy();m=mask(code)
    a[m]=clean[m]
    for y in range(24):
        for x in range(24):
            if not m[y,x]:continue
            # Ombre de terre d’un pixel, sans trait de séparation entre cases jointes.
            border=any(0<=x+dx<24 and 0<=y+dy<24 and not m[y+dy,x+dx] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
            if border:a[y,x,:3]=(95,71,39)
    return Image.fromarray(a)

def adjacency(grid,x,y,target):
    h,w=len(grid),len(grid[0]);same=lambda dx,dy:0<=x+dx<w and 0<=y+dy<h and grid[y+dy][x+dx]==target
    dirs=((0,1),(-1,0),(0,-1),(1,0));bits=[same(*d) for d in dirs];code=sum(int(b)<<i for i,b in enumerate(bits))
    for i,d in enumerate(((-1,1),(-1,-1),(1,-1),(1,1))):
        if bits[i] and bits[(i+1)%4] and same(*d):code|=1<<(4+i)
    assert code in INDEX;return code

def demo(sheets,paths,original=False):
    w,h=38,26;grid=[['.' for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if x<2 or y<2 or x>w-3 or y>h-3:grid[y][x]='#'
    # Petits massifs en lisière : leur silhouette vient des vrais autotiles.
    for cx,cy,rx,ry in ((6,6,3,2),(17,5,4,2),(7,16,2,3),(22,19,3,3),(26,5,2,2),(32,20,3,2)):
        for y in range(2,h-2):
            for x in range(2,w-2):
                if ((x-cx)/rx)**2+((y-cy)/ry)**2<1:grid[y][x]='#'
    for y in range(h):
        c=30+round(math.sin(y*.29));
        for x in range(c,c+3):grid[y][x]='~'
    for y in range(9,13):
        for x in range(4,9):
            if ((x-6)/2.5)**2+((y-10.5)/2)**2<1:grid[y][x]='~'
    # Liaisons et bifurcations assorties, sans pont ajouté ni passage dans l’eau.
    path=[['.' for _ in range(w)] for _ in range(h)]
    for y in range(3,h-2):
        c=13+round(math.sin(y*.30)*2)
        for x in range(c,c+2):
            if grid[y][x]=='.':path[y][x]='p'
    for y in (8,14,22):
        for x in range(4,28):
            if grid[y][x]=='.':path[y][x]='p'
    path[17][25]='p';path[17][26]='p';path[18][25]='p';path[18][26]='p'
    image=Image.new('RGBA',(w*24,h*24));water=[];variant_grid=[]
    for y in range(h):
        vr=[]
        for x in range(w):
            v=int.from_bytes(hashlib.blake2s(f'{x}:{y}'.encode(),digest_size=2).digest(),'little')%3;vr.append(v)
            ground=tile(sheets[v],2,255)
            if not ground.getchannel('A').getbbox():ground=tile(sheets[0],2,255)
            image.alpha_composite(ground,(x*24,y*24))
            char=grid[y][x]
            if char=='~':
                code=adjacency(grid,x,y,'~');image.alpha_composite(tile(sheets[0],1,code),(x*24,y*24));water.append([x,y,code])
            elif char=='#':
                code=adjacency(grid,x,y,'#');a=tile(sheets[v],0,code)
                if not a.getchannel('A').getbbox():a=tile(sheets[0],0,code)
                image.alpha_composite(a,(x*24,y*24))
            elif not original and path[y][x]=='p':
                code=adjacency(path,x,y,'p');image.alpha_composite(tile(paths[v],2,code),(x*24,y*24))
        variant_grid.append(vr)
    return image,dict(width=w,height=h,terrain=grid,path=path,water=water,variants=variant_grid)

def main():
    original_meta=json.loads((ROOT/'References/SOURCE.json').read_text())
    for filename,blob in original_meta['blobs'].items():assert git_blob(REF/filename)==blob,filename
    base=Image.open(REF/'tileset_0.png').convert('RGBA');sets={};report=[]
    for name in ('MystifyingForest_SousBois','MystifyingForest_Sentiers'):
        dest=OUT/name;dest.mkdir(parents=True,exist_ok=True);result=[]
        for v in range(3):
            native=Image.open(REF/f'tileset_{v}.png').convert('RGBA');im=native.copy();ground,clean=textures(base,v)
            for index,code in enumerate(SLOTS):
                if code<0:continue
                x=(12+index%6)*24;y=index//6*24
                patch=Image.fromarray(ground) if name.endswith('SousBois') else path_tile(ground,clean,code)
                im.paste(patch,(x,y))
            assert same(im.crop((0,0,288,192)),native.crop((0,0,288,192)))
            im.save(dest/f'tileset_{v}.png');result.append(im)
            report.append(dict(folder=name,file=f'tileset_{v}.png',water_pixels_identical=True,forest_walls_identical=True))
        for f in REF.glob('*.png'):
            if '_frame' in f.name or f.name=='tileset_more.png':
                shutil.copyfile(f,dest/f.name);assert sha(f)==sha(dest/f.name)
        (dest/'tileset.dtef.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<DungeonTileset dimensions="24">\n</DungeonTileset>\n')
        sets[name]=result
    previews=ROOT/'Apercus';previews.mkdir(exist_ok=True)
    image,layout=demo(sets['MystifyingForest_SousBois'],sets['MystifyingForest_Sentiers'])
    # Aperçu à la phase zéro des deux couches, pas seulement le fond de rivière.
    initial_layers=[Image.open(REF/'tileset_0_frame0_0.25.png').convert('RGBA'),Image.open(REF/'tileset_0_frame1_0.15.png').convert('RGBA')]
    for x,y,code in layout['water']:
        for layer in initial_layers:image.alpha_composite(tile(layer,1,code),(x*24,y*24))
    image.save(previews/'Variante-et-sentiers.png');original=[Image.open(REF/f'tileset_{v}.png').convert('RGBA') for v in range(3)]
    before,_=demo(original,original,True)
    for x,y,code in layout['water']:
        for layer in initial_layers:before.alpha_composite(tile(layer,1,code),(x*24,y*24))
    before.save(previews/'Original-reference.png')
    (previews/'Carte-demonstration.json').write_text(json.dumps(layout,indent=2)+'\n')
    manifest=dict(source=original_meta,method='Adaptation procédurale pixel par pixel : sous-bois terreux/moussu, sentiers assortis. Parois et région eau inchangées ; 32 fichiers d’animation copiés octet pour octet. Pas de génération d’image par modèle.',tile_size=24,adjacency_masks=47,terrain_variants=3,checks=report,animations=[dict(file=f.name,sha256=sha(f)) for f in sorted(REF.glob('*_frame*.png'))],game_modified=False,native_pmdo_import_tested=False)
    (ROOT/'PROVENANCE_ET_CONTROLES.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print('Deux DTEF, 3 variantes × 47 raccords ; 32 animations canoniques intactes par DTEF. Aucun fichier du jeu modifié.')

if __name__=='__main__':main()
