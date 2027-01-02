# Pokémon Mystery Dungeon: Destiny 1.0.6 — Correctif : la cuisson 8124 du Marché noir réellement installée (la 1.0.5 livrait l'ancien recuit v3), cinématiques rejouées une fois, météo du couloir réparée

**État : correctif de publication — la validation en jeu reste requise (PMDO Dev).**

## Le problème corrigé

La 1.0.5 déclarait les grounds du Marché noir dans la zone Rêverie mais
livrait les anciennes tuiles du « recuit v3 » (corrigé en 1.0.1), pas la
cuisson de la disposition validée en éditeur (8124, 108 objets). La cuisson
8124 existait (bake horodaté du 31/12, recuit PNJ appliqué) sans jamais
avoir été réinstallée dans `game/Data/Ground/` après la restauration v3.

## Changements

- **Marché noir = cuisson 8124 installée** : les cinq grounds (base +
  jour/aube/crépuscule/nuit) sont le bake de l'éditeur complet 8124 —
  meubles, dalles, brasiers animés, obstacles de la disposition finale
  (3464 cases bloquées) et les PNJ de la disposition (13 nommés aux
  positions de l'init.lua + PNJ d'ambiance). Les quatre ambiances partagent
  la même grille et la banque jour dans ce lot ; les variantes
  chromatiques d'ambiance (banques recolorées + calque Lumières) suivront.
- **Météo du couloir réparée** : `meteo.CarteCouloir()` référençait une
  table `cartes_couloir` inexistante ; elle est maintenant définie.
- **Cinématiques rejouées une fois** : les flags de sauvegarde de la grille
  du défilé (`MarcheNoirGrilleOuverte`) et du portail du couloir
  (`PortailCouloirOuvert`) sont versionnés (suffixe `V2`) pour que les
  parties existantes revoient les cinématiques actuelles.
- **Contrôles alignés** : `test_marche_8124_installe` et le vérificateur
  d'intégration décrivent désormais le contrat de la cuisson 8124
  installée (3 calques, banque partagée, obstacles du bake) au lieu du
  recuit v3 ; le générateur `appliquer_cine_souterrain.py` suit le flag V2.

## Limites connues

- Rendu d'ambiance aube/crépuscule/nuit du Marché noir : grille et planche
  du jour en attendant les banques recolorées et le calque Lumières.
- Cuissons guilde d'intérieur (15 salles) toujours non régénérées en jeu.
- Validation en jeu réel (PMDO Dev) à confirmer par l'auteur.
