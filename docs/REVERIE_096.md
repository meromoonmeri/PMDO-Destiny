# Pokémon Mystery Dungeon: Destiny 0.9.6 — Étang du Doyen : dialogues réécrits, captures moteur

**État : candidat de publication — ne pas considérer comme release vérifiée.**

## Changements prévus

- Cinématique de première arrivée à l'Étang du Doyen refondue selon le guide de mise en scène : caméra dynamique (panoramiques horizontaux puis verticaux, plan d'ouverture, plan d'accueil, arrivée du Doyen suivie), chorégraphie synchronisée des gardes et de l'équipe, réactions émotives façon PMD et sons associés. La musique d'ambiance démarre à l'ouverture et n'est jamais coupée.
- Dialogues réécrits dans la voix des anciennes cinématiques du projet (tutoiement direct, hésitations, chute sur le garde vert fier de monter la garde jour et nuit), avec goutte de sueur du garde vert quand le Doyen est introuvable. Aucune réplique ne décrit l'étang.
- Formes de Lougarok selon l'ambiance : Jour le jour, Crépusculaire au crépuscule, Nuit à l'aube et la nuit. Dracoloss atterrit en vol sur la plateforme le jour ; Mélotic émerge de l'eau à l'aube et la nuit.

## Validation

- Le harnais Lua de la scène passe en régimes jour et nuit (atterrissage de Dracoloss, émergence de Mélotic, restauration caméra/collision), de même que les tests versionnés de l'Étang (`test_etang_doyen_pnj`, `test_etang_objets_ambiances`).
- La cinématique complète a été capturée dans le moteur (méthode banc Lua + captures PNG 640×480, montage de séquence) en ambiance jour et en ambiance nuit : l'enchaînement des dialogues, l'atterrissage de Dracoloss et l'émergence de Mélotic sont confirmés sur ces captures. La capture reste à confirmer sur le build Windows par un joueur.
- Le build Windows et la suite de validation complète sont exécutés par le workflow Build Windows sur le SHA exact. Ces contrôles ne remplacent pas une partie jouée dans PMDO.

## Validation encore requise avant publication

Ne pas considérer cette publication comme vérifiée avant la validation gameplay sur le build Windows et l'autorisation de redistribution documentée.
