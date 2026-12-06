"""Ruban d'aura EoS V4 : détourage des captures de référence, animation et sept palettes.
Le ruban est un élément EoS/Chunsoft adapté, pas une création originale Destiny.
Ne modifie ni questionnaire ni crédits ; les banques V3 restent conservées.
Dépendances : Pillow, numpy, scipy.
"""
from pathlib import Path
import argparse,io,struct,math,json,hashlib
import numpy as np
from PIL import Image
from scipy import ndimage
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);ROOT=p.parse_args().root.resolve()
SRC=ROOT/'art/source/ruban_aura_v4'
COLORS={'Normal':'#E8E5FF','Feu':'#FF793F','Eau':'#479FFF','Plante':'#61D54D','Electrik':'#FFD33F','Glace':'#99ECFF','Tenebres':'#9D6BE4'}
def write_dir(frames,path):
 w,h=frames[0].size;cols=8;atlas=Image.new('RGBA',(w*cols,h*math.ceil(len(frames)/cols)))
 for i,f in enumerate(frames):atlas.paste(f,((i%cols)*w,(i//cols)*h))
 a=np.array(atlas,dtype=np.float32);a[:,:,:3]*=a[:,:,3:4]/255;a[a[:,:,3]==0]=0
 b=io.BytesIO();Image.fromarray(a.astype('uint8')).save(b,format='PNG',optimize=True);data=b.getvalue()
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(struct.pack('<q',len(data))+data+struct.pack('<iiii',w,h,0,len(frames)))
def cut(im):
 a=np.array(im.convert('RGB').resize((256,192),Image.Resampling.NEAREST))
 # Les pixels du fond sont bleus ; contour noir et ombres grises sont conservés.
 bg=(a[:,:,2].astype(int)-a[:,:,1]>12)&(a[:,:,2].astype(int)-a[:,:,0]>40)
 labels,_=ndimage.label(~bg);counts=np.bincount(labels.ravel());counts[0]=0
 alpha=np.uint8(labels==counts.argmax())*255
 out=Image.fromarray(np.dstack((a,alpha))).crop((64,40,192,152))
 # Échelle logique 320x240 ; pas de lissage du contour pixel-art d'origine.
 return out.resize((160,140),Image.Resampling.NEAREST)
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
neutral=cut(Image.open(SRC/'reference_ruban_eos.png'));neutral.save(SRC/'ruban_detoure.png')
gif=Image.open(SRC/'reference_maintien_eos.gif');motion=[]
for i in range(gif.n_frames):gif.seek(i);motion.append(cut(gif))
base=np.array(neutral,dtype=float);h,w=base.shape[:2];yy,xx=np.mgrid[:h,:w];dist=np.hypot((xx-w*.5)/(w*.65),(yy-h*.5)/(h*.65))
for slug,hexcolor in COLORS.items():
 target=np.array([int(hexcolor[i:i+2],16) for i in (1,3,5)])
 lum=base[:,:,:3].mean(2,keepdims=True)/255
 # Valeurs et plis du ruban conservés : noir franc, tissu saturé, plis clairs.
 tinted=base.copy();mix=smooth((lum-.62)/.38)*.32
 tinted[:,:,:3]=np.clip(lum*(target[None,None,:]*(1-mix)+255*mix),0,255)
 frames=[]
 for i in range(97):
  canvas=Image.new('RGBA',(192,216));pixels=base.copy()
  if i==0:frames.append(canvas);continue
  if i<=24:pixels[:,:,3]*=smooth(i/24)
  elif i<=48:
   phase=(i-25)/24*len(motion);k=int(phase);blend=phase-k
   # Interpolation des vingt poses du GIF de référence, sans saut de silhouette.
   pixels=np.array(Image.blend(motion[k%len(motion)],motion[(k+1)%len(motion)],blend),dtype=float)
  elif i<=80:
   t=(i-49)/31;mask=smooth((t*2-dist)/.32)[:,:,None]
   pixels[:,:,:3]=base[:,:,:3]*(1-mask)+tinted[:,:,:3]*mask
   edge=np.exp(-((dist-t*2)/.07)**2)*math.sin(t*math.pi)
   pixels[:,:,:3]=np.clip(pixels[:,:,:3]+edge[:,:,None]*45,0,255)
  else:
   pixels=tinted.copy();t=(i-81)/16
   gleam=np.exp(-((xx/w+yy/h*.18-(t*1.5-.15))/.065)**2)
   pixels[:,:,:3]=np.clip(pixels[:,:,:3]+gleam[:,:,None]*36,0,255)
  # Les poses sont centrées sur le même canevas pour éviter le tremblement du recadrage.
  canvas.alpha_composite(Image.fromarray(np.uint8(pixels)),(16,38));frames.append(canvas)
 write_dir(frames,ROOT/f'game/Content/Object/Quiz_Ruban_Forme_{slug}_V4.dir')
 print('Ruban V4',slug)
provenance={'visual':'Ruban et poses de maintien adaptés de captures du questionnaire Pokémon Mystery Dungeon Explorers of Sky (Chunsoft / Nintendo / The Pokémon Company). Pas une nouvelle création originale Destiny et pas une extraction directe de ROM.','reference_url':'https://lparchive.org/Pokemon-Mystery-Dungeon-Explorers-of-Sky/Update%2001/','source_files':{n:hashlib.sha256((SRC/n).read_bytes()).hexdigest() for n in ('reference_ruban_eos.png','reference_maintien_eos.gif')},'adaptation':'Détourage, adaptation 320x240, interpolation des poses, coloration progressive et reflets assistés/procéduraux. Sept banques natives de 97 poses.','background_audio':'Réutilisation du fond, des auras et des quatre sons originaux V3 ; aucun son EoS extrait.','credits':'Crédits du jeu conservés sans modification ; origine du nouvel actif explicitée ici.','colors':COLORS}
(SRC/'PROVENANCE.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2))
