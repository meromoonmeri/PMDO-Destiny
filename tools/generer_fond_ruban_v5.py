"""Fond d'aura proche d'EoS, dessiné procéduralement à 320x240.
Aucun pixel de capture n'est répété. Fond temporaire de menu PMDO natif.
"""
from pathlib import Path
import argparse,io,struct,json,math
import numpy as np
from PIL import Image
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);R=p.parse_args().root.resolve()
y,x=np.mgrid[:240,:320];dy=abs((y-119.5)/119.5)
# Palette et répartition proches du fond du ruban, avec interpolation native.
positions=[0,.18,.40,.66,1]
stops=np.array([[0,132,231],[0,115,211],[0,77,169],[0,43,131],[0,16,107]])
blue=np.stack([np.interp(dy,positions,stops[:,c]) for c in range(3)],axis=2)
bayer=np.array([[0,2],[3,1]],dtype=float)/4-.375
dither=np.tile(bayer,(120,160))
r=np.hypot((x-159.5)*.93,(y-119.5));core=np.exp(-(r/98)**2)
cream=np.array([255,255,156])[None,None,:]*(1-core[:,:,None]*.78)+np.array([255,255,242])[None,None,:]*core[:,:,None]*.78
frames=[]
for i in range(97):
 if i<=64:
  t=i/64;p=0 if i==0 else min(1,t*1.5)
  pulse=.5+.5*math.sin(t*math.tau*4)
  rings=(.5+.5*np.cos(r*.115-t*math.tau*5))**9
  light=(rings*4.5+core*(4+5*pulse))*p
  a=blue+light[:,:,None]*np.array([.10,1.20,.80])
 else:
  t=max(0,min(1,(i-65)/15));t=t*t*(3-2*t)
  a=blue*(1-t)+cream*t
  a+=math.sin(t*math.pi)**5*28
 # Tramage discret en pixels natifs : pas de grandes bandes ni de motif recopié.
 a=np.clip(np.round((a+dither[:,:,None]*3)/4)*4,0,255).astype('uint8')
 frames.append(Image.fromarray(a).convert('RGBA'))
cols=8;w,h=320,240;atlas=Image.new('RGBA',(w*cols,h*math.ceil(len(frames)/cols)))
for i,f in enumerate(frames):atlas.paste(f,((i%cols)*w,(i//cols)*h))
buf=io.BytesIO();atlas.save(buf,format='PNG',optimize=True);b=buf.getvalue()
p=R/'game/Content/Object/Quiz_Ruban_Fond_Aura_V5.dir';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(struct.pack('<q',len(b))+b+struct.pack('<iiii',w,h,0,len(frames)))
S=R/'art/source/ruban_fond_v5';S.mkdir(parents=True,exist_ok=True);frames[0].save(S/'fond_bleu_320x240.png');frames[96].save(S/'fond_revele_320x240.png')
(S/'PROVENANCE.json').write_text(json.dumps({'background':'Fond procédural nouveau, inspiré visuellement de la scène du ruban EoS. Aucun pixel de capture copié ou répété dans ce fond V5.','reference':'https://lparchive.org/Pokemon-Mystery-Dungeon-Explorers-of-Sky/Update%2001/','resolution':[320,240],'aspect':'4:3','bank_frames':97,'animation':'Bleu profond, centre cyan, pulsations légères, transition crème. Géométrie et tramage calculés en pixels natifs.','ribbon_audio':'Le ruban EoS adapté V4 et les sons originaux V3 sont réutilisés sans nouvelle revendication d’auteur.'},ensure_ascii=False,indent=2))
print('Fond V5 natif 320x240, 97 poses, créé :',p)
