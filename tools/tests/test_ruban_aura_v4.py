#!/usr/bin/env python3
from pathlib import Path
import unittest,sys,struct,io
import numpy as np
from PIL import Image
import soundfile as sf
from banc_etoile_quiz_v2 import QuizHarness
ROOT=Path(__file__).resolve().parents[2]
TYPES=('Normal','Feu','Eau','Plante','Electrik','Glace','Tenebres')

def harness():
 h=QuizHarness(ROOT)
 h.lua.execute('''SOUND.LoopBattleSE=function(_,name)
  if fail_sound then error('boucle injectée')end
  sound_events[#sound_events+1]={name=name,frame=frame,op='loop'}
 end
 SOUND.FadeOutBattleSE=function(_,name,fade)
  if fail_sound then error('arrêt injecté')end
  sound_events[#sound_events+1]={name=name,frame=frame,op='stop'}
 end
 function state()return find_upvalue(current.callback,'etat')end''')
 return h

def bounded(h,n):
 h.lua.execute('''UI.WaitForChoice=function()
  for i=1,'''+str(n)+''' do
   frame=frame+1;driver(frame);current.callback({})
   if capture~=nil then capture(frame,current)end
   if closed then return end
  end
 end''')

class RubanV4Tests(unittest.TestCase):
 def test_seven_palettes_hold_release_and_reveal(self):
  for slug in TYPES:
   with self.subTest(palette=slug):
    h=harness();(ok,x,y),n=h.run(slug,incolore=True,input_fn=lambda f:[0] if 35<=f<=520 else [])
    self.assertTrue(ok);self.assertEqual((x,y),(160,120));self.assertGreater(n,500)
    (ok,*_),n=h.run(slug,auto=True);self.assertTrue(ok);self.assertEqual(n,180)
    plays=[e['name'] for e in h.events]
    self.assertEqual(plays,['Destiny_Quiz_Etoile_Toucher_V3','Destiny_Quiz_Etoile_Souffle_V3','Destiny_Quiz_Etoile_Souffle_V3','Destiny_Quiz_Etoile_Pret_V3','Destiny_Quiz_Etoile_Revelation_V3'])
    self.assertEqual(h.logs,[])

 def test_right_mouse_hold_release_is_supported(self):
  h=harness()
  (ok,x,y),n=h.run('Eau',incolore=True,input_fn=lambda f:[30] if 35<=f<=520 else [])
  self.assertTrue(ok);self.assertEqual((x,y),(160,120));self.assertGreater(n,500)

 def test_early_release_resets_charge(self):
  h=harness();states={}
  def capture(f,_):
   if f in (90,101,199,300):states[f]=(h.lua.globals().state().etape,int(h.lua.globals().state().charge))
  (ok,*_),n=h.run(incolore=True,input_fn=lambda f:[0] if 35<=f<=100 or 200<=f<=700 else [],capture=capture)
  self.assertTrue(ok);self.assertGreater(states[90][1],0);self.assertEqual(states[101],('attente',0));self.assertEqual(states[199],('attente',0));self.assertGreater(states[300][1],0)

 def test_repeated_clicks_do_not_accumulate(self):
  h=harness();bounded(h,300)
  result,n=h.run(incolore=True,input_fn=lambda f:[29] if f>=35 and f%15==0 else [])
  self.assertFalse(result[0]);self.assertLessEqual(h.lua.globals().state().charge,1)

 def test_input_from_previous_dialogue_must_be_released(self):
  h=harness();bounded(h,200);result,n=h.run(incolore=True,input_fn=lambda f:[0])
  self.assertFalse(result[0]);self.assertEqual(h.lua.globals().state().charge,0);self.assertEqual(h.events,[])

 def test_mouse_must_touch_star_but_confirm_is_accessible(self):
  h=harness();h.lua.globals()._GAME.MetaInputManager.MouseLoc=h.lua.table_from({'X':5,'Y':5});bounded(h,100)
  result,n=h.run(incolore=True,input_fn=lambda f:[29] if f>=35 else [])
  self.assertFalse(result[0]);self.assertEqual(h.lua.globals().state().charge,0)
  h=harness();result,n=h.run(incolore=True,input_fn=lambda f:[30] if 35<=f<=510 else [])
  self.assertTrue(result[0])

 def test_ready_requires_lift_and_minimum_delay(self):
  h=harness();states={}
  def capture(f,_):
   if f in (480,520):states[f]=h.lua.globals().state().etape
  result,n=h.run(incolore=True,input_fn=lambda f:[0] if 35<=f<=550 else [],capture=capture)
  self.assertEqual(states,{480:'pret',520:'pret'});self.assertTrue(result[0]);self.assertEqual(n,551)

 def test_no_input_rescue_is_bounded(self):
  h=harness();result,n=h.run(incolore=True)
  self.assertTrue(result[0]);self.assertGreater(n,2700);self.assertLess(n,3300)

 def test_sound_failures_do_not_block_or_spam(self):
  h=harness();h.lua.globals().fail_sound=True;result,n=h.run(incolore=True,input_fn=lambda f:[0] if 35<=f<=510 else [])
  self.assertTrue(result[0]);self.assertLessEqual(len(h.logs),3)

 def test_menu_failures_are_diagnosed(self):
  for flag in ('fail_construction','fail_menu'):
   h=harness();setattr(h.lua.globals(),flag,True);result,n=h.run(auto=True)
   self.assertIs(result,False);self.assertEqual(len(h.logs),1)

 def test_update_failure_stops_loop_before_return(self):
  h=harness()
  def capture(f,_):
   if f==40:h.lua.globals().RogueElements.Loc=None
  result,n=h.run(incolore=True,input_fn=lambda f:[0] if f>=35 else [],capture=capture)
  self.assertFalse(result[0]);self.assertEqual(n,41);self.assertTrue(h.lua.globals().closed)
  self.assertEqual(h.lua.globals().sound_events[len(h.lua.globals().sound_events)].op,'stop');self.assertEqual(len(h.logs),1)

 def test_native_banks_premultiplication_opaque_background_and_nonempty_star(self):
  specs=[('Quiz_Ruban_Fond_Aura_V5',320,240,97)]
  for t in TYPES:specs.extend([(f'Quiz_Ruban_Forme_{t}_V4',192,216,97),(f'Quiz_Etoile_Aura_{t}_V3',320,240,96)])
  for name,w,h,count in specs:
   with self.subTest(bank=name):
    b=(ROOT/f'game/Content/Object/{name}.dir').read_bytes();n=struct.unpack_from('<q',b)[0]
    self.assertEqual(len(b),8+n+16);self.assertEqual(struct.unpack_from('<iiii',b,8+n),(w,h,0,count))
    a=np.array(Image.open(io.BytesIO(b[8:8+n])).convert('RGBA'),dtype=np.int16)
    self.assertEqual(a.shape,(h*((count+7)//8),w*8,4));self.assertTrue(np.all(a[:,:,:3]<=a[:,:,3:4]+1))
    for i in range(count):
     tile=a[(i//8)*h:(i//8+1)*h,(i%8)*w:(i%8+1)*w,3]
     if 'Fond' in name:self.assertTrue(np.all(tile==255))
     if 'Forme' in name:self.assertEqual(bool(tile.sum()),i!=0)

 def test_audio_stereo_headroom_ends_and_loop_join(self):
  for name in ('Toucher','Souffle','Pret','Revelation'):
   with self.subTest(sound=name):
    a,sr=sf.read(ROOT/f'game/Content/Sound/Battle/Destiny_Quiz_Etoile_{name}_V3.ogg',always_2d=True)
    self.assertEqual(sr,44100);self.assertEqual(a.shape[1],2);self.assertTrue(np.isfinite(a).all());self.assertLess(abs(a).max(),.70)
    self.assertGreater(abs(a).max(),.1)
    if name=='Souffle':self.assertLess(abs(a[0]-a[-1]).max(),.03)
    else:self.assertLess(abs(a[-32:]).max(),.015)

if __name__=='__main__':unittest.main(verbosity=2)
