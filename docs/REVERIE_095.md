# Pokémon Mystery Dungeon: Destiny 0.9.5 — Étang du Doyen : cinématique de première arrivée

**État : candidat de publication — ne pas considérer comme release vérifiée.**

## Changements prévus

- Étang du Doyen (aube, jour, crépuscule, nuit) : les deux couches « objets » du Drive sont propagées aux quatre ambiances, obstacles conservés, et le filtre de lumière de chaque ambiance est appliqué aux nouvelles tuiles, à la tente et au panneau (`*_FILTRE`). La musique d'ambiance est restaurée et les décorations animées (rayons de lumière, grand Doyen qui nage) sont intégrées.
- Cinématique de première arrivée à l'Étang : les gardes accueillent les explorateurs (Lougarok prend sa forme Crépusculaire à la première arrivée de jour), le partenaire cherche le Doyen du regard, puis Dracoloss atterrit en vol sur la plateforme — ou Mélotic émerge de l'eau à l'aube et la nuit — avec réactions émotives façon PMD et sons associés.
- PNJ quotidiens de l'Étang : Dracoloss/Mélotic et les gardes racontent des histoires tournantes selon le jour de Réverie (7 histoires pour le Grand Doyen, 5 pour chaque garde), branchées sur les quatre cartes de l'Étang.
- Collisions alignées sur l'art visuel pour le Marché noir, les allées, la Rive Est et le Promontoire, avec un compagnon non bloquant dans les allées.

## Contrôles automatisés

Les tests versionnés de l'Étang passent sur le candidat : `test_etang_doyen_pnj` (régimes Dracoloss/Mélotic, formes de Lougarok, histoires quotidiennes, robustesse de la cinématique), `test_etang_objets_ambiances` (quatre ambiances, feuilles `*_FILTRE`, objets au sol et index de streaming) et le harnais Lua de la scène (première arrivée jour/aube avec atterrissage et émergence, restauration caméra/collision). Le build Windows et la suite de validation complète sont exécutés par le workflow Build Windows sur le SHA exact. Ces contrôles ne remplacent pas une partie jouée dans PMDO.

## Validation encore requise avant publication

La capture vidéo complète de la cinématique dans le moteur n'a pas pu être obtenue dans l'environnement de développement utilisé pour ce candidat (mémoire insuffisante au premier rendu soutenu de l'Étang) : l'ouverture de la cinématique et la carte ont été rendues par le moteur, mais la séquence entière reste à valider en jeu sur le build Windows — défilement des dialogues, atterrissage de Dracoloss, émergence de Mélotic l'aube/la nuit et histoires quotidiennes des quatre ambiances. Ne pas considérer cette publication comme vérifiée avant cette validation gameplay et l'autorisation de redistribution documentée.
