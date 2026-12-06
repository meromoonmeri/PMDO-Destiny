#!/usr/bin/env python3
"""Contrôle les nouveaux calques, sons et vrais callbacks du quiz (doubles)."""
from pathlib import Path
import unittest,struct,io,sys
import numpy as np
import soundfile as sf
from PIL import Image
from banc_etoile_quiz_v2 import QuizHarness
ROOT=Path(__file__).resolve().parents[2]
TYPES=('Normal','Eau','Feu','Plante','Electrik','Glace','Tenebres')

@unittest.skipIf('Quiz_Ruban_Forme_' in (ROOT/'game/Data/Script/destiny/ground/personality_test/init.lua').read_text(), 'Suite historique V2 : comportement remplacé par les tests V3 maintien/relâchement')
class EtoileV2Tests(unittest.TestCase):
    def test_all_color_phases_finish_with_two_synchronized_sounds(self):
        for slug in TYPES:
            with self.subTest(type=slug):
                h=QuizHarness(ROOT);(ok,x,y),frames=h.run(slug,auto=True,anchor=(48,176))
                self.assertTrue(ok);self.assertEqual(frames,247)
                self.assertAlmostEqual(x,160,places=3);self.assertAlmostEqual(y,104,places=3)
                self.assertEqual([e['name'] for e in h.events],['Destiny_Quiz_Etoile_Ascension_V2','Destiny_Quiz_Etoile_Eclosion_V2'])
                self.assertEqual([e['frame'] for e in h.events],[1,135]);self.assertEqual(h.logs,[])

    def test_clicks_resonate_then_unlock_once(self):
        h=QuizHarness(ROOT);(ok,x,y),frames=h.run(incolore=True,input_fn=lambda f:[29] if f in (35,65,95,125) else [])
        self.assertTrue(ok);self.assertEqual(frames,142)
        self.assertEqual([e['name'] for e in h.events],['Destiny_Quiz_Etoile_Resonance_V2']*3+['Destiny_Quiz_Etoile_Eveil_V2'])
        self.assertEqual([e['frame'] for e in h.events],[35,65,95,125])

    def test_confirm_and_right_mouse_are_supported(self):
        for key in (0,30):
            with self.subTest(key=key):
                h=QuizHarness(ROOT);(ok,*_),frames=h.run(incolore=True,input_fn=lambda f:[key] if f>=30 else [])
                self.assertTrue(ok);self.assertLess(frames,200)
                self.assertEqual(sum(e['name'].endswith('Eveil_V2') for e in h.events),1)

    def test_previous_dialogue_input_is_not_consumed(self):
        h=QuizHarness(ROOT)
        def keys(f):return [0] if f<=30 or f>=70 else []
        (ok,*_),frames=h.run(incolore=True,input_fn=keys)
        self.assertTrue(ok);self.assertGreaterEqual(h.events[0]['frame'],70)

    def test_no_input_has_bounded_visual_rescue(self):
        h=QuizHarness(ROOT);(ok,*_),frames=h.run(incolore=True)
        self.assertTrue(ok);self.assertLess(frames,3000)

    def test_absent_sound_does_not_block_visuals_or_spam_log(self):
        h=QuizHarness(ROOT);h.lua.globals().fail_sound=True
        (ok,*_),frames=h.run(incolore=True,input_fn=lambda f:[29] if f>=35 else [])
        self.assertTrue(ok);self.assertEqual(len(h.logs),2)
        self.assertTrue(all('son ' in s for s in h.logs))

    def test_construction_and_menu_failures_are_diagnosed(self):
        for flag,term in [('fail_construction','construction'),('fail_menu','ouverture du menu')]:
            with self.subTest(stage=term):
                h=QuizHarness(ROOT);setattr(h.lua.globals(),flag,True)
                result,frames=h.run(auto=True)
                self.assertIs(result,False);self.assertEqual(frames,0)
                self.assertEqual(len(h.logs),1);self.assertIn(term,h.logs[0])

    def test_update_failure_returns_to_fallback_with_diagnostic(self):
        h=QuizHarness(ROOT)
        # Corrompre une API de rendu après l'ouverture pour exercer pcall(maj_interne).
        def capture(frame,menu):
            if frame==4:h.lua.globals().RogueElements.Loc=None
        result,frames=h.run(auto=True,capture=capture)
        self.assertFalse(result[0]);self.assertEqual(frames,5)
        self.assertEqual(len(h.logs),1);self.assertIn('mise à jour',h.logs[0])

    def test_28_banks_have_native_format_clean_edges_and_premultiplied_alpha(self):
        specs=[('Particle','Particule',24,24,24),('Object','Halo',192,192,81),('Object','Ondes',224,224,36),('Object','Forme',192,216,73)]
        for slug in TYPES:
            for folder,name,w,h,count in specs:
                with self.subTest(type=slug,layer=name):
                    path=ROOT/f'game/Content/{folder}/Quiz_Etoile_{name}_{slug}_V2.dir'
                    data=path.read_bytes();n=struct.unpack_from('<q',data)[0]
                    self.assertEqual(len(data),8+n+16);self.assertEqual(struct.unpack_from('<iiii',data,8+n),(w,h,0,count))
                    atlas=np.array(Image.open(io.BytesIO(data[8:8+n])).convert('RGBA'),dtype=np.int16)
                    self.assertTrue(np.all(atlas[:,:,:3]<=atlas[:,:,3:4]+1))
                    cols=atlas.shape[1]//w
                    for i in range(count):
                        a=atlas[(i//cols)*h:(i//cols+1)*h,(i%cols)*w:(i%cols+1)*w,3]
                        self.assertEqual(int(np.max(np.r_[a[0],a[-1],a[:,0],a[:,-1]])),0)
                        if name=='Forme':self.assertEqual(bool(a.sum()),i!=0)

    def test_sounds_are_stereo_finite_with_headroom_and_soft_ends(self):
        for name in ('Resonance','Eveil','Ascension','Eclosion'):
            with self.subTest(sound=name):
                a,sr=sf.read(ROOT/f'game/Content/Sound/Battle/Destiny_Quiz_Etoile_{name}_V2.ogg',always_2d=True)
                self.assertEqual(sr,44100);self.assertEqual(a.shape[1],2)
                self.assertTrue(np.isfinite(a).all());self.assertLess(np.max(abs(a)),.80)
                self.assertGreater(np.max(abs(a)),.08)
                self.assertLess(np.max(abs(a[-32:])),.01)

if __name__=='__main__':unittest.main(verbosity=2)
