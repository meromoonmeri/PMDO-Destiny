#!/usr/bin/env python3
"""Vérifie la nomenclature et l'intégrité des banques renommées, sans les reconstruire."""
from __future__ import annotations

import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


def lire_json(path: str):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))


class NomenclatureRessources(unittest.TestCase):
    def test_banques_presentes_et_identiques(self):
        rows = lire_json('docs/manifest-nomenclature-ressources.json')['ressources']
        self.assertEqual(Counter(r['famille'] for r in rows), {'particule': 9, 'objet': 112})
        self.assertEqual(len({r['path'].casefold() for r in rows}), len(rows))
        for row in rows:
            with self.subTest(path=row['path']):
                self.assertEqual(hashlib.sha256((ROOT / row['path']).read_bytes()).hexdigest(), row['sha256'])

    def test_manifestes_et_cles_objets(self):
        furniture = lire_json('art/guilde_destiny_reseau/immobilier_guilde/Destiny_Guilde_Immobilier_Manifest.json')
        self.assertEqual(len(furniture), 135)
        for name, item in furniture.items():
            with self.subTest(name=name):
                self.assertEqual(item['dir_object'], 'Guilde_Imm_' + name)
        # Seules les banques renommées sont obligatoirement matérialisées dans un clone sparse.
        rows = lire_json('docs/manifest-nomenclature-ressources.json')['ressources']
        registered = {Path(row['path']).stem for row in rows if row['famille'] == 'objet'}
        self.assertEqual(len(registered), 112)
        destinations = {item['dir_object'] for item in furniture.values()}
        pmu = lire_json('art/guilde_destiny_reseau/banque_pmu_destiny/Destiny_PMU_Guilde_Manifest.json')
        destinations.update(pmu.get('dir_objects', {}))
        # Les dix variantes PMU sont contrôlées via les clés du sous-dictionnaire existant.
        def keys(value):
            if isinstance(value, dict):
                for key, nested in value.items():
                    yield key
                    yield from keys(nested)
            elif isinstance(value, list):
                for nested in value:
                    yield from keys(nested)
        destinations.update(key for key in keys(pmu) if key.startswith('Guilde_PMU_'))
        self.assertTrue(registered <= destinations, registered - destinations)

    def test_constructeurs_formats_et_variantes(self):
        path = ROOT / 'tools/build_toute_banque_pmu_destiny.py'
        tree = ast.parse(path.read_text(encoding='utf-8'))
        function_names = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
        self.assertIn('fit_image_to_reference_mask', function_names)
        main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'main')
        specs = next(node.value for node in ast.walk(main) if isinstance(node, ast.Assign)
                     and any(isinstance(t, ast.Name) and t.id == 'variant_specs' for t in node.targets))
        names = [ast.literal_eval(row.elts[0]) for row in specs.elts]
        self.assertEqual(len(names), 10)
        expression = next(node.value for node in ast.walk(main) if isinstance(node, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == 'dname' for t in node.targets)
                          and isinstance(node.value, ast.JoinedStr)
                          and any(isinstance(part, ast.Name) and part.id == 'variant_name' for part in ast.walk(node.value)))
        # Évaluation de la seule expression de formatage, sans importer ou exécuter le constructeur.
        code = compile(ast.Expression(expression), '<format-objet>', 'eval')
        for index, name in enumerate(names, 1):
            result = eval(code, {'__builtins__': {}}, {'idx': index, 'variant_name': name})
            self.assertTrue((ROOT / 'game/Content/Object' / (result + '.dir')).is_file(), result)


if __name__ == '__main__':
    unittest.main(verbosity=2)
