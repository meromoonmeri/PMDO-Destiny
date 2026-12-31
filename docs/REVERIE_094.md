# Pokémon Mystery Dungeon: Destiny 0.9.4 — candidat Rive Est et Marché noir

**État : candidat de publication — ne pas considérer comme release vérifiée.**

## Changements prévus

- Rive Est et Falaise du Promontoire : chemin miroir raccordé au pont, pont visible sur les deux cartes dans les quatre ambiances, écume animée et parcours prolongé jusqu’à la rive opposée.
- Marché noir : restauration des Bounds 8×8 de la grille de collisions, dégagement des trajets vers les étals et correction de la position du partenaire à l’entrée.
- Corrections visuelles de la salle du Marché noir et repositionnement du groupe près du passage.

## Contrôles automatisés

Six tests `pytest` passent sur le candidat : rendu et références des cartes Rive Est/Promontoire dans les quatre ambiances, miroir exact de la mer animée, chemin/pont, contrôles statiques du Marché noir et position de la lune nocturne. Un contrat Lua exécuté avec doubles confirme la réactivation des collisions joueur/partenaire à l’entrée. Ces contrôles ne remplacent pas une partie jouée dans PMDO.

## Validation encore requise avant publication

L’essai PMDO a chargé `rive_est_reverie_jour` et exécuté l’entrée de carte, mais la capture après transition reste noire. L’affichage jouable des cartes, la traversée réelle vers le Promontoire et l’accès en jeu aux marchands du Marché noir ne sont donc **pas confirmés**. Le build Windows et son smoke test doivent être vérifiés sur le run Actions du SHA exact avant toute publication. Ne pas créer/taguer une release publique 0.9.4 avant ces validations gameplay et l’autorisation de redistribution documentée.
