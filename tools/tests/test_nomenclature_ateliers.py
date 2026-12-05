#!/usr/bin/env python3
"""Contrôles sans reconstruction des banques ni exécution des générateurs d'images."""
import ast
import csv
import importlib.util
import io
import json
from pathlib import Path
import re
import tokenize
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
GUILDE = ROOT / 'docs/atelier-destiny/Guilde'


def document(nom):
    texte = (GUILDE / nom).read_text(encoding='utf-8')
    return json.loads(re.search(r'<script\b[^>]*type="application/json"[^>]*>(.*?)</script>', texte, re.S)[1])


class NomenclatureAteliers(unittest.TestCase):
    def test_catalogues_identifiants_et_schemas(self):
        for nom, nombre in [('Mobilier', 647), ('Mobilier-Etudes', 677),
                            ('Comptoirs-et-Falaise', 685), ('Drapeaux-Foyers-Bibliotheque', 693)]:
            with self.subTest(catalogue=nom):
                d = document('Guilde-Destiny-'+nom+'.html')
                self.assertEqual(len(d['catalog']), nombre)
                self.assertEqual(len(d['rooms']), 15)
                self.assertEqual(len({a['id'] for a in d['catalog']}), nombre)
                self.assertFalse(any(a['id'].startswith(('halcyon-', 'ia-')) for a in d['catalog']))
                self.assertIn('mobilier', d)
                self.assertNotIn('halcyon', d)
                for a in d['catalog']:
                    self.assertNotIn('generation', a)

    def test_familles_pmu_et_lecteur(self):
        index = json.loads((GUILDE/'PMU-Orientations/Inventaire-sources-PMU.json').read_text())
        self.assertNotIn('IA', index['familles'])
        self.assertEqual(index['familles']['Variante'], 10)
        self.assertIn('hors_variantes_existantes', index)
        src = ast.parse((GUILDE/'PMU-Orientations/Sources/Reconstituer.py').read_text())
        images = next(ast.literal_eval(n.value) for n in src.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == 'SOURCE_IMAGES' for t in n.targets))
        fonction = next(n for n in src.body if isinstance(n, ast.FunctionDef) and n.name == 'caption')
        env = {'SOURCE_IMAGES': images}
        exec(compile(ast.Module(body=[fonction], type_ignores=[]), '<lecteur-pmu>', 'exec'), env)
        variantes = [r for r in index['objets'] if r['famille'] == 'Variante']
        self.assertEqual(len(variantes), 10)
        for row in variantes:
            self.assertTrue(env['caption'](row)[0])
        produire = ast.parse((GUILDE/'PMU-Orientations/Sources/Produire.py').read_text())
        familles = next(ast.literal_eval(n.value) for n in produire.body if isinstance(n, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == 'FAMILIES' for t in n.targets))
        self.assertIn('Variante', familles)
        self.assertNotIn('IA', familles)

    def test_csv_pmu_et_chemins_du_kit(self):
        with zipfile.ZipFile(GUILDE/'PMU-Orientations/Kit-Destiny-PMU-8-orientations.zip') as z:
            self.assertIsNone(z.testzip())
            noms = set(z.namelist())
            lignes = list(csv.reader(io.StringIO((GUILDE/'PMU-Orientations/Index-PMU-8.csv').read_text()), delimiter=';'))
            for row in lignes[1:]:
                self.assertNotEqual(row[2], 'IA')
                for p in [row[5], row[10]]:
                    self.assertIn(p, noms)
            self.assertFalse(any(re.search(r'halcyon|(?:^|[/_-])(?:ia|ai)(?=[/_.-]|$)', p, re.I) for p in noms))

    def test_fragments_bornes_et_ambiguites(self):
        p = GUILDE/'Mobilier-Guilde/Sources/Fragments.py'
        spec = importlib.util.spec_from_file_location('fragments_test', p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        self.assertEqual(m.remplacer_fragment('const a="bonjour";', "const a='bonjour';", 'ok'), 'ok')
        self.assertEqual(m.remplacer_fragment('a + b', 'a+b', 'c'), 'c')
        for texte, avant in [('x+x', 'x'), ('x', 'y'), ('a+b; a + b', 'a  + b')]:
            with self.assertRaises(ValueError):
                m.remplacer_fragment(texte, avant, 'z')

    def test_identifiants_python_non_natifs(self):
        noms = []
        for dossier in [ROOT/'tools', ROOT/'docs', ROOT/'art', ROOT/'experiments/ateliers-destiny-2026']:
            for p in dossier.rglob('*.py'):
                if '/sauvegarde-' in str(p):
                    continue
                for t in tokenize.generate_tokens(io.StringIO(p.read_text(encoding='utf-8-sig')).readline):
                    if t.type == tokenize.NAME and re.search(r'halcyon|(?:^|_)(?:ia|ai)(?:_|$)', t.string, re.I):
                        noms.append((str(p.relative_to(ROOT)), t.start[0], t.string))
        self.assertEqual(noms, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
