"""V3 : adaptation visuelle du fond du ruban EoS, ressources PMDO et sons originaux.
La capture de référence est utilisée pour reconstituer le dégradé bleu tramé,
pas pour importer le ruban. Source étoile V2 conservée, crédits non modifiés.
"""
from pathlib import Path
import sys,math,json,hashlib,shutil,io,struct,argparse
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import signal
import soundfile as sf
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
ROOT=parser.parse_args().root.resolve()
SOURCE=ROOT/'art/source/quiz_etoile_v3'
def write_dir(frames,path,cols):
 w,h=frames[0].size;atlas=Image.new('RGBA',(w*cols,h*math.ceil(len(frames)/cols)))
 for i,f in enumerate(frames):atlas.paste(f,((i%cols)*w,(i//cols)*h))
 a=np.array(atlas,dtype=np.float32);a[:,:,:3]*=a[:,:,3:4]/255;a[a[:,:,3]==0]=0
 buf=io.BytesIO();Image.fromarray(a.astype('uint8')).save(buf,format='PNG',optimize=True);data=buf.getvalue()
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(struct.pack('<q',len(data))+data+struct.pack('<iiii',w,h,0,len(frames)))
COLORS={'Normal':'#E8E5FF','Feu':'#FF793F','Eau':'#479FFF','Plante':'#61D54D','Electrik':'#FFD33F','Glace':'#99ECFF','Tenebres':'#9D6BE4'}
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def color(s):return np.array([int(s[i:i+2],16) for i in (1,3,5)])
source=Image.open(SOURCE/'etoile_source_v2.png').convert('RGBA')
source=source.resize((114,round(source.height*114/source.width)),Image.Resampling.LANCZOS)
a=np.array(source,dtype=float);lum=a[:,:,:3].mean(2,keepdims=True)/255
neutral=a.copy();neutral[:,:,:3]=np.clip(lum*255*np.array([.96,.985,1.0]),0,255)
reference=Image.open(SOURCE/'reference_eos.png').convert('RGB').resize((256,192),Image.Resampling.NEAREST)
ref=np.array(reference);# les 32 premières colonnes sont sans objet, et le fond est horizontal
blue=np.tile(ref[:,:32,:],(1,8,1))
blue=Image.fromarray(blue).resize((320,240),Image.Resampling.NEAREST)
b=np.array(blue,dtype=float);yy,xx=np.mgrid[:240,:320];r=np.hypot((xx-159.5)*.93,(yy-119.5));ang=np.arctan2(yy-119.5,xx-159.5)
cream=np.zeros_like(b)+np.array([255,255,142]);center=np.exp(-(r/104)**2)
cream=cream*(1-center[:,:,None]*.74)+np.array([255,255,242])*center[:,:,None]*.74
backgrounds=[]
for i in range(97):
 if i<=64:
  t=i/64;p=0 if i==0 else min(1,t*1.6)
  rings=(.5+.5*np.cos(r*.15-t*math.tau*7))**7
  weight=np.exp(-((r-68)/56)**2)*(1-np.exp(-(r/35)**2))
  breathe=.62+.38*math.sin(t*math.tau*5)**2
  boost=(rings*12+center*13)*weight*p*breathe
  rgb=np.clip(b+boost[:,:,None]*np.array([.2,1.5,1.2]),0,255)
 else:
  t=smooth((i-65)/15) if i<=80 else 1
  rgb=b*(1-t)+cream*t
  flash=math.sin(math.pi*min(1,(i-65)/15))**5*52 if i<=80 else 0
  rgb=np.clip(rgb+flash,0,255)
 backgrounds.append(Image.fromarray(np.uint8(rgb)).convert('RGBA'))
write_dir(backgrounds,ROOT/'game/Content/Object/Quiz_Etoile_Fond_Eos_V3.dir',8)
for slug,hexcolor in COLORS.items():
 target=color(hexcolor);tinted=neutral.copy();amount=.88
 tinted[:,:,:3]=np.clip(lum*(target*.88+255*.12)[None,None,:]*1.08,0,255)
 # Conserver les facettes très claires, saturer le corps sans détruire les valeurs.
 highlight=np.clip((lum-.82)/.18,0,1)*.64
 tinted[:,:,:3]=tinted[:,:,:3]*(1-highlight)+255*highlight
 sh,sw=a.shape[:2];sy,sx=np.mgrid[:sh,:sw];dist=np.hypot((sx-sw/2)/(sw*.65),(sy-sh*.55)/(sh*.65))
 frames=[]
 for i in range(97):
  im=Image.new('RGBA',(192,216));pixels=neutral.copy();scale=1;alpha=1
  if i==0:frames.append(im);continue
  if i<=24:
   t=i/24;scale=.92+.08*smooth(t);alpha=smooth(t)
  elif i<=48:scale=1+.010*math.sin((i-25)/24*math.tau)
  elif i<=80:
   t=(i-49)/31;mask=smooth((t*2-dist)/.35)[:,:,None]
   pixels[:,:,:3]=neutral[:,:,:3]*(1-mask)+tinted[:,:,:3]*mask
   edge=np.exp(-((dist-t*2)/.065)**2)*math.sin(t*math.pi)
   pixels[:,:,:3]=np.clip(pixels[:,:,:3]+edge[:,:,None]*80,0,255)
   scale=1+.025*math.sin(t*math.pi)
  else:
   pixels=tinted.copy();t=(i-81)/16
   glint=np.exp(-((sx/sw+sy/sh*.24-(t*1.7-.15))/.06)**2)
   pixels[:,:,:3]=np.clip(pixels[:,:,:3]+glint[:,:,None]*90,0,255)
  pixels[:,:,3]*=alpha;sprite=Image.fromarray(np.uint8(pixels))
  sprite=sprite.resize((round(sw*scale),round(sh*scale)),Image.Resampling.LANCZOS)
  im.alpha_composite(sprite,(96-sprite.width//2,108-sprite.height//2));frames.append(im)
 write_dir(frames,ROOT/f'game/Content/Object/Quiz_Etoile_Forme_{slug}_V3.dir',8)
 # 48 images d'ondes d'aura, 24 d'éclosion lumineuse, 24 de petits reflets.
 effects=[]
 for i in range(96):
  im=Image.new('RGBA',(320,240));d=ImageDraw.Draw(im);t=i/48
  if i<48:
   for k in range(3):
    life=(t+k/3)%1;radius=36+76*life;opacity=round(math.sin(math.pi*life)**2*36)
    box=(160-radius,120-radius*.82,160+radius,120+radius*.82)
    d.ellipse(box,outline=(105,226,255,opacity),width=1)
  elif i<72:
   t=(i-48)/24;radius=26+150*smooth(t);opacity=round((1-t)**2*180)
   d.ellipse((160-radius,120-radius,160+radius,120+radius),outline=(*map(int,target),opacity),width=2)
   for k in range(16):
    angle=k*math.tau/16;inner=radius*(.45+.08*(k%3));outer=inner+18*(1-t)
    d.line((160+math.cos(angle)*inner,120+math.sin(angle)*inner,160+math.cos(angle)*outer,120+math.sin(angle)*outer),fill=(255,255,245,opacity),width=1)
  else:
   t=(i-72)/24
   for k in range(5):
    life=(t+k*.21)%1;opacity=round(math.sin(life*math.pi)**5*255)
    px=160+math.cos(k*2.399)* (54+7*(k%2));py=120+math.sin(k*2.399)*(55+9*(k%2));arm=1+round(math.sin(life*math.pi)**4*5)
    d.line((round(px)-arm-1,round(py),round(px)+arm+1,round(py)),fill=(230,167,20,opacity),width=3)
    d.line((round(px),round(py)-arm-1,round(px),round(py)+arm+1),fill=(230,167,20,opacity),width=3)
    d.line((round(px)-arm,round(py),round(px)+arm,round(py)),fill=(255,255,231,opacity),width=1)
    d.line((round(px),round(py)-arm,round(px),round(py)+arm),fill=(255,255,231,opacity),width=1)
    if opacity>140:d.point((round(px),round(py)),fill=(255,255,255,255))
  effects.append(im)
 write_dir(effects,ROOT/f'game/Content/Object/Quiz_Etoile_Aura_{slug}_V3.dir',8)
 print('V3',slug)
# Synthèse à niveaux modérés, avec enveloppes et véritable boucle périodique.
SR=44100;audio_info={}
def save(name,a,loop=False):
 if a.ndim==1:a=np.c_[a,a]
 peak=max(1e-8,abs(a).max());a=a/peak*.47
 path=ROOT/f'game/Content/Sound/Battle/Destiny_Quiz_Etoile_{name}_V3.ogg';path.parent.mkdir(parents=True,exist_ok=True)
 sf.write(path,a,SR,format='OGG',subtype='VORBIS');audio_info[name]={'duration':len(a)/SR,'peak_before_ogg':float(abs(a).max()),'loop':loop}
def bell(freq,dur=.8):
 t=np.arange(round(dur*SR))/SR;y=np.zeros_like(t)
 for n,amp in [(1,1),(2.01,.32),(3.98,.11)]:y+=amp*np.sin(math.tau*freq*n*t)*np.exp(-t*(3.5+n))
 y*=np.minimum(1,t/.012)*np.minimum(1,(dur-t)/.05);return y
save('Toucher',bell(523.25,.85)+.35*bell(783.99,.85))
t=np.arange(SR*2)/SR
# Fréquences entières et modulation 0,5 Hz : jonction périodique deux secondes.
a=np.sin(math.tau*220*t)*.17+np.sin(math.tau*440*t+.4)*.09+np.sin(math.tau*660*t)*.035
a*=.78+.22*np.cos(math.tau*.5*t)
save('Souffle',np.c_[a,a*.96+np.sin(math.tau*442*t)*.015],True)
y=np.zeros(round(1.55*SR))
for k,f in enumerate([659.255,783.991,987.767,1318.51]):
 a=bell(f,1.10);start=round(k*.105*SR);n=min(len(a),len(y)-start);y[start:start+n]+=a[:n]*(.70-k*.10)
save('Pret',y)
dur=3.20;t=np.arange(round(dur*SR))/SR;y=np.zeros_like(t)
for k,f in enumerate([261.626,391.995,523.251,659.255,783.991,1046.502]):
 start=.05+k*.072;u=np.maximum(0,t-start);env=(1-np.exp(-u*8))*np.exp(-u*(1.4+k*.22))*(t>=start)
 y+=np.sin(math.tau*f*u+.7*np.exp(-u*4))*env/(1+k*.28)
y*=np.minimum(1,(dur-t)/.16);right=np.roll(y,round(.012*SR))*.96;right[:round(.012*SR)]=0
save('Revelation',np.c_[y,right])
prov={'reference':'https://lparchive.org/Pokemon-Mystery-Dungeon-Explorers-of-Sky/Update%2001/','background':'Reconstitution du fond bleu horizontal tramé à partir de la bande gauche sans objet de la capture 32-pmdsky0029.png. Fond de référence EoS/Chunsoft, pas revendiqué original. Variation crème et effets procéduraux.','star':'Source visuelle générée V2 conservée et retraitée ; aucune prétention de création exclusivement humaine.','audio':'Quatre nouvelles synthèses originales, pas des extractions Nintendo.','sounds':audio_info,'colors':COLORS}
p=ROOT/'art/source/quiz_etoile_v3/PROVENANCE.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(prov,indent=2,ensure_ascii=False))
print('15 native banks and 4 new OGG complete')
