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
REF = 'hal' + 'cyon'  # ancien nom de reference (motif de controle, jamais ecrit en dur)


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
                self.assertFalse(any(a['id'].startswith((REF+'-', 'ia-')) for a in d['catalog']))
                self.assertIn('mobilier', d)
                self.assertNotIn(REF, d)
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
            self.assertFalse(any(re.search(re.escape(REF)+r'|(?:^|[/_-])(?:ia|ai)(?=[/_.-]|$)', p, re.I) for p in noms))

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
                    if t.type == tokenize.NAME and re.search(re.escape(REF)+r'|(?:^|_)(?:ia|ai)(?:_|$)', t.string, re.I):
                        noms.append((str(p.relative_to(ROOT)), t.start[0], t.string))
        self.assertEqual(noms, [])


    def test_producteur_mobilier_canonique(self):
        source=(GUILDE/'Mobilier-Guilde/Sources/Fabriquer.py').read_text()
        self.assertNotIn("'id':f'"+REF+"-",source)
        self.assertIn("'id':f'mobilier-",source)

    def test_lecteurs_planches_deux_schemas(self):
        for chemin,variable in [('Mobilier-Guilde/Sources/Planches.py','j'),
                                ('Mobilier-Guilde-Etudes/Sources/Planche.py','d')]:
            arbre=ast.parse((GUILDE/chemin).read_text())
            expressions=[n for n in ast.walk(arbre) if isinstance(n,ast.Subscript)
                         and isinstance(n.slice,ast.Constant) and n.slice.value=='bois'
                         and isinstance(n.value,ast.IfExp)]
            self.assertEqual(len(expressions),1)
            code=compile(ast.Expression(expressions[0]),'<lecture-sans-dessin>','eval')
            for cle in ['mobilier',REF]:
                self.assertEqual(eval(code,{variable:{cle:{'bois':'pixels-inchanges'}}}), 'pixels-inchanges')

    def test_banque_pose_identifiants_et_alias(self):
        source=ast.parse((GUILDE/'Mobilier-Posable-8-Sens/Sources/Banque.py').read_text())
        fonction=next(n for n in source.body if isinstance(n,ast.FunctionDef) and n.name=='normaliser_entree')
        env={'LEGACY':REF};exec(compile(ast.Module(body=[fonction],type_ignores=[]),'<metadata-only>','exec'),env)
        for ancien,nouveau in [(REF+'-banc-lierre','mobilier-banc-lierre'),
                               (REF+'-ia-bureau-lierre','mobilier-etude-bureau-lierre'),
                               ('Guilde_Imm_coffre','Guilde_Imm_coffre')]:
            entree={'id':ancien,'code':ancien,'alias':[ancien],'v':[[0,2,2,8,8,4,8]],'anim':[[1,2]]}
            sortie=env['normaliser_entree'](entree)
            self.assertEqual(sortie['id'],nouveau)
            self.assertIn(ancien,sortie['alias'])
            self.assertEqual(sortie['v'],entree['v']);self.assertEqual(sortie['anim'],entree['anim'])
            self.assertEqual(env['normaliser_entree'](sortie),sortie)
        with zipfile.ZipFile(GUILDE/'Mobilier-Posable-8-Sens/Atelier-Immobilier-Destiny-8-Sens.zip') as z:
            paquet=json.loads(z.read('Atelier/Banque.js').decode().split('=',1)[1].strip().removesuffix(';'))
            objets=paquet['ob'];self.assertEqual(len(objets),1108)
            self.assertEqual(len({a['id'] for a in objets}),1108)
            self.assertFalse(any(a['id'].startswith(REF+'-') for a in objets))
            aliases={}
            for a in objets:
                self.assertEqual(len(a['v']),8)
                for ancien in a['alias']:
                    self.assertIn(aliases.get(ancien,a['id']),[a['id']]);aliases[ancien]=a['id']
            self.assertEqual(sum(k.startswith(REF+'-') for k in aliases),0)
            lignes=list(csv.DictReader(io.StringIO(z.read('Index-poses.csv').decode('utf-8-sig')),delimiter=';'))
            self.assertEqual(len(lignes),8864)
            par_code={a['code']:a for a in objets}
            for r in lignes:
                self.assertNotIn(REF,r['Code'].lower())
                self.assertEqual(r['Nom'],par_code[r['Code']]['nom'])
                self.assertEqual(r['Famille'],par_code[r['Code']]['famille'])

    def test_onglets_courants(self):
        for nom in ['Comptoirs-et-Falaise','Drapeaux-Foyers-Bibliotheque']:
            html=(GUILDE/('Guilde-Destiny-'+nom+'.html')).read_text()
            table=re.search(r'atlasTabs\s*=\s*\{([^}]+)\}',html)[1]
            self.assertIn("mobilier:'tab-mobilier'",table)
            self.assertNotIn(REF+":",table)

    def test_constructeurs_sans_ecriture_import(self):
        for nom in ['build_immobilier_guilde_pmu_contraste.py','build_toute_banque_pmu_destiny.py']:
            code=(ROOT/'tools'/nom).read_text();arbre=ast.parse(code)
            self.assertNotIn('Path("/var/tmp/PMDO-Destiny")',code)
            self.assertIn('--check-inputs',code)
            self.assertIn('--variant-source-dir',code)
            for noeud in arbre.body:
                self.assertFalse(isinstance(noeud,ast.Expr) and isinstance(noeud.value,ast.Call)
                                 and isinstance(noeud.value.func,ast.Attribute) and noeud.value.func.attr=='mkdir')


if __name__ == '__main__':
    unittest.main(verbosity=2)
