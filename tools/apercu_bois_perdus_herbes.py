"""Maquette navigateur autonome : vrai pixel art, pas une capture du moteur."""
from pathlib import Path
import json, sys, io, base64
from PIL import Image
from lib_tiles import read_tilesheet
ROOT=Path(__file__).resolve().parents[1]

def main():
    out=Path(sys.argv[1] if len(sys.argv)>1 else '/home/user/bois-perdus-hautes-herbes');out.mkdir(parents=True,exist_ok=True)
    source=ROOT/'art/source/bois_perdus_sous_bois';doc=json.loads((source/'Apercus/Carte-demonstration.json').read_text())
    grid=doc['terrain'];path=doc['path'];w,h=doc['width'],doc['height']
    im=Image.open(source/'Apercus/Variante-et-sentiers.png').convert('RGBA')
    grass=[['.' for x in range(w)] for y in range(h)]
    for cx,cy,rx,ry in ((10,11,3,2),(19,11,3,2),(22,16,4,2),(10,20,2,3),(19,5,3,2)):
        for y in range(h):
            for x in range(w):
                if grid[y][x]=='.' and path[y][x]!='p' and ((x-cx)/rx)**2+((y-cy)/ry)**2<=1:grass[y][x]='g'
    bank=ROOT/'base/Content/Tile/TallGrassDark.tile';_,cells=read_tilesheet(bank)
    tiles=json.loads((ROOT/'base/Data/AutoTile/tall_grass_dark.json').read_text(encoding='utf-8-sig'))['Object']['Tiles']
    def adjacency(x,y):
        same=lambda dx,dy:0<=x+dx<w and 0<=y+dy<h and grass[y+dy][x+dx]=='g'
        dirs=((0,1),(-1,0),(0,-1),(1,0));bits=[same(*d) for d in dirs];code=sum(int(b)<<i for i,b in enumerate(bits))
        for i,d in enumerate(((-1,1),(-1,-1),(1,-1),(1,1))):
            if bits[i] and bits[(i+1)%4] and same(*d):code|=1<<(4+i)
        return code
    for y in range(h):
        for x in range(w):
            if grass[y][x]=='g':
                for layer in tiles[f'Tilex{adjacency(x,y):02X}'][0]:
                    loc=layer['Frames'][0]['TexLoc'];im.alpha_composite(cells[(loc['X'],loc['Y'])],(x*24,y*24))
    im.save(out/'Bois-Perdus-hautes-herbes.png');buf=io.BytesIO();im.save(buf,format='PNG');img=base64.b64encode(buf.getvalue()).decode()
    data=json.dumps(dict(w=w,h=h,grid=grid,grass=grass))
    html='''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bois Perdus · Hautes herbes</title>
<style>body{margin:0;background:#101a15;color:#ecedcd;font:16px system-ui}main{max-width:1000px;margin:36px auto;padding:0 18px}h1{font-size:30px;margin-bottom:10px}p{line-height:1.6;color:#c0ccb5}small{color:#b0bea9}canvas{width:100%;height:auto;image-rendering:pixelated;display:block;background:#000;border-radius:8px;margin:18px 0;outline:1px solid #415b43}button{padding:12px 18px;background:#294a36;color:#e7eed5;border:1px solid #719078;border-radius:7px;cursor:pointer;margin:4px}#state{color:#d6ec8f;font-weight:700}.badge{font-size:12px;letter-spacing:2px;color:#a8cb86}footer{margin:26px 0;font-size:13px;color:#9aa895}</style>
<main><div class="badge">BOIS PERDUS / PACK VALIDÉ</div><h1>Quitter le sentier. Entrer dans les herbes.</h1>
<p>Utilisez les <b>flèches</b> ou les boutons pour déplacer le repère doré. Dans les herbes, sa visibilité se resserre ; hors des herbes, la vue normale revient.</p>
<div id="state"></div><canvas id="map" width="912" height="624" tabindex="0" aria-label="Maquette interactive des hautes herbes"></canvas>
<div><button onclick="move(0,-1)">↑</button><button onclick="move(-1,0)">←</button><button onclick="move(0,1)">↓</button><button onclick="move(1,0)">→</button><button onclick="jump()">Entrer / sortir des herbes</button></div>
<p><b>Conservés :</b> eau et parois canoniques, sous-bois naturel, sentiers assortis. Les lucioles et les quatre étages par direction restent dans le jeu.</p>
<footer>MAQUETTE NAVIGATEUR — pas une capture ni un test PMDO. Carte de démonstration fixe ; repère symbolique, eau figée. Le moteur conserve ses propres règles de lumière, de mémoire et de vision d’équipe. Dessins : MystifyingForest / PMDCollab RawAsset et hautes herbes natives PMDO. Adaptation du sol/sentier assistée par code.</footer></main>
<script>const D=__DATA__,canvas=document.getElementById('map'),ctx=canvas.getContext('2d'),image=new Image();let px=13,py=11;
function draw(){ctx.drawImage(image,0,0);const g=D.grass[py][px]==='g';if(g){ctx.fillStyle='rgba(2,9,5,.91)';for(let y=0;y<D.h;y++)for(let x=0;x<D.w;x++)if(Math.abs(x-px)>1||Math.abs(y-py)>1)ctx.fillRect(x*24,y*24,24,24)}ctx.fillStyle='#f4da79';ctx.strokeStyle='#483411';ctx.lineWidth=2;ctx.beginPath();ctx.arc(px*24+12,py*24+12,6,0,Math.PI*2);ctx.fill();ctx.stroke();document.getElementById('state').textContent=g?'Dans les hautes herbes · Vision rapprochée (3 × 3 cases)':'Hors des herbes · Vue normale';}
function move(dx,dy){let x=px+dx,y=py+dy;if(x<0||y<0||x>=D.w||y>=D.h||D.grid[y][x]!=='.')return;px=x;py=y;draw()}
function jump(){if(D.grass[py][px]==='g'){px=13;py=11}else{px=10;py=11}draw()}
window.addEventListener('keydown',e=>{const d={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.key];if(d){e.preventDefault();move(...d)}});image.onload=draw;image.src='data:image/png;base64,__IMG__';</script></html>'''.replace('__DATA__',data).replace('__IMG__',img)
    (out/'Apercu-hautes-herbes.html').write_text(html)
    print(out/'Apercu-hautes-herbes.html')
if __name__=='__main__':main()
