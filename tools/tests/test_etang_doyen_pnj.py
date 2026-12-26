#!/usr/bin/env python3
"""Étang du Doyen : peuplement selon l'ambiance (etangdudoyen_scene.lua).

- Régime « draco » (jour, crépuscule) : Dracoloss sur la plateforme centrale
  (376,224), Lougarok forme Jour au point vert (272,416) le jour, forme
  Crépusculaire (2) au crépuscule — Mentali au point
  bleu (460,424).
- Première arrivée : cinématique unique (gardes, partenaire, Dracoloss qui
  atterrit en volant / Mélotic qui émerge de l'eau), puis chaque PNJ raconte
  une histoire quotidienne tournante (références PMD).
- Régime « melotic » (aube, nuit) : Mélotic dans l'eau devant la plateforme
  (320,272) avec l'animation de nage, Lougarok forme Nuit au point vert,
  Noctali au point bleu.

Vérifie le mapping espèce/forme/poste dans la scène, l'existence des espèces
et que les postes terrestres sont libres dans la grille d'obstacles.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCENE = ROOT / 'game/Data/Script/destiny/etangdudoyen_scene.lua'
GROUND = ROOT / 'game/Data/Ground/etangdudoyen_jour.rsground'
MONSTER = ROOT / 'base/Data/Monster'
POSTES_TERRESTRES = {'plateforme': (376, 224), 'vert': (272, 416), 'bleu': (460, 424),
                     'scene_hero': (368, 448), 'scene_partenaire': (400, 448)}


def libre(obs, x, y):
    return all(obs[cx][cy].get('Tags') == 0
               for cx in range(x // 8, x // 8 + 2) for cy in range(y // 8, y // 8 + 2))


def main() -> None:
    txt = SCENE.read_text(encoding='utf-8')
    # Régimes et espèces.
    assert "'aube'" in txt and "'nuit'" in txt and "'melotic'" in txt
    for espece in ('dragonite', 'milotic', 'lycanroc', 'espeon', 'umbreon'):
        assert f"'{espece}'" in txt, espece
        assert (MONSTER / f'{espece}.json').exists(), espece
    assert 'forme_vert = 2' in txt and "amb == 'crepuscule' then forme_vert = 2" in txt  # Crépuscule (2) au crépuscule, Jour (0) le jour
    assert "'lycanroc', 1" in txt  # forme Nuit (régime melotic)
    # Cinématique de première arrivée + histoires quotidiennes.
    assert 'scene.JouerPremiereVisite(map' in txt
    assert 'EtangDoyenPremiereVisite' in txt
    assert "'DUN_Fly'" in txt and "'DUN_Waterfall'" in txt  # atterrissage / émergence
    assert 'scene.DialogueDoyen(personnage, activator)' in txt
    assert '(journee_etang() % #liste) + 1' in txt  # rotation par journée de sauvegarde
    for ref in ('Grand Canyon', 'Tour du Temps', 'Darkrai', 'Shaymin', 'Alakazam', 'Uxie'):
        assert ref in txt, ref
    # Actions PNJ branchées dans les 4 variantes de carte.
    for amb in ('aube', 'jour', 'crepuscule', 'nuit'):
        init = (ROOT / f'game/Data/Script/destiny/ground/etangdudoyen_{amb}/init.lua').read_text(encoding='utf-8')
        for acteur in ('Doyen_Draco', 'Doyen_Melotic', 'Doyen_Lougarok', 'Doyen_Mentali'):
            assert f'{acteur}_Action(personnage, activator)' in init, (amb, acteur)
            assert 'scene.DialogueDoyen(personnage, activator)' in init, (amb, acteur)
    assert "'Doyen_Melotic'" in txt and "'Doyen_Draco'" in txt
    assert txt.count('scene.SynchroniserDoyen(map') == 4  # définition + Init, Enter, GameLoad
    assert 'scene.PreparerNage(map, melo)' in txt  # nage réservée à Mélotic
    # Postes.
    for x, y in list(POSTES_TERRESTRES.values()) + [(320, 272), (272, 72), (376, 168)]:
        assert f'{{{x}, {y}}}' in txt, (x, y)
    # Formes Lougarok : 0 = Midday, 1 = Midnight, 2 = Dusk (données PMDO).
    lyc = json.loads((MONSTER / 'lycanroc.json').read_text(encoding='utf-8-sig'))
    formes = lyc['Object']['Forms'] if 'Object' in lyc else lyc['Forms']
    assert formes[0]['FormName']['DefaultText'] == 'Midday Lycanroc'
    assert formes[1]['FormName']['DefaultText'] == 'Midnight Lycanroc'
    assert formes[2]['FormName']['DefaultText'] == 'Dusk Lycanroc'
    # Postes terrestres libres dans les obstacles ; Mélotic est dans l'eau (téléportée).
    obs = json.loads(GROUND.read_text(encoding='utf-8'))['Object']['obstacles']
    for nom, (x, y) in POSTES_TERRESTRES.items():
        assert libre(obs, x, y), nom
    assert not libre(obs, 320, 272)  # eau : case occupée, Mélotic y est téléportée pour la nage
    print('test_etang_doyen_pnj: OK (draco jour/crépuscule, melotic aube/nuit, gardes par ambiance, 1re arrivée + histoires du jour)')


if __name__ == '__main__':
    main()
