# Pokémon Mystery Dungeon: Destiny 1.0.1 — Couloir de Rêverie, Marché noir prouvé au moteur

**État : candidat de publication — ne pas considérer comme release vérifiée avant le build Windows CI et la validation en jeu.**

## Changements

- **Marché noir recuit depuis la disposition éditeur exacte (v3)** :
  sources de l'éditeur cuites telles quelles (aucune re-teinte : les
  variantes `assets/amb/` et les maps sans-eau sont la référence),
  coordonnées **sans snap** (12 pièces n'étaient plus déplacées),
  ordre de dessin `drawOrder` fidèle (sol → eau native → objets →
  premier plan), halos des brasiers cuits en fondu écran sur une
  couche dédiée. Preuve par rendu moteur (`tools/render_ground_moteur.py`) :
  0 tuile orpheline, écart ≤ ±1 LSB hors sprites PNJ et halos pulsants,
  sur les 4 ambiances × 6 frames d'animation. Le candidat « jour » est
  le ground par défaut `reverie_marche_noir`.
- **Couloir de Rêverie intégré depuis la disposition réelle de
  l'éditeur** (39 pièces décor, 8 PNJ) : base postérisée 256 couleurs
  (aplats nets anti-flou « produit », validée par l'auteur), couches du
  portail en pack net (pixels sources exacts), cuisson par ambiance
  au **modèle d'affichage fidèle de l'éditeur** (pile prémultipliée
  base → portail → objets → fondu `#tint` → filtre CSS du groupe
  `#scene`), tuiles du portail résolues sur la pile complète.
  **Ombres portées des braseros** : aplat pixel 56×20 à quatre
  niveaux d'alpha (aucun dégradé ni flou), produit par
  `generer_ombre_brasero.py` et ajouté automatiquement sous chaque
  brasero par l'éditeur et la cuisson, sans toucher à la disposition
  ni aux collisions (mode `sol`).
  Preuve moteur : sol + portail à 0 px (jour) / ≤31 px à ±1 LSB
  (autres ambiances), frames de flammes à 0 px, 0 damier.
- **Cinématique du portail câblée** sur le patron Réverie/Marché
  (`destiny.couloir_scene` + bibliothèque `destiny.cinematique`) :
  seuil devant l'arche, caméra, rotations désynchronisées
  (héros/partenaire face au portail, deux PNJ les plus proches en
  gardes), 5 dialogues avec portraits, tremblement puis ouverture
  (bascule brutale de la planche 16 frames, `Passable`), gardes
  écartés, **une seule fois par sauvegarde**
  (`SV.Destiny.PortailCouloirOuvert`). PNJ interactifs au clic
  (dialogues par espèce réproduits dans `destiny.couloir_pnj_data`).
  Guide mis à jour : `docs/GUIDE_CUTSCENE_COULOIR.md`.
- **Éditeur couloir** : base adapt256 par défaut, bouton
  « Sauvegarder (serveur) » avec repli automatique en téléchargement
  JSON si le serveur est injoignable ; catalogue complet PMU + objets
  PMDO `.dir` et Pokémon PNJ directionnels (déjà en 1.0.0 pour le
  Marché, alignés ici).

## Validation

- Contrôles statiques : syntaxe Lua vérifiée sur toutes les scènes
  Destiny (lupa) ; rendus moteur recomposés pour le Marché noir
  (4 ambiances × 6 frames, tick par tick) et le couloir
  (4 ambiances, portail inclus via la tuile `.dir` extraite).
- Le recuit v3 ne change **que le rendu** : la grille de collisions
  jouable validée en 1.0.0 (2845 cellules bloquées), la cinématique
  `destiny.souterrain_scene` et les textes/positions des 13 PNJ de
  `ground/reverie_marche_noir/init.lua` sont conservés à l'identique.
  Les contrôles statiques CI ont été alignés sur ce contrat 1.0.1
  (calques v3, planche jour, référence de rendu indépendante, variantes
  d'ambiance non jouables) ; l'ancienne disposition 37 items est figée
  en snapshot pour le vérificateur des candidats 8124 historiques.
- Reste à confirmer sur le build Windows CI / en jeu : timings et
  animation d'ouverture du portail du couloir en partie réelle,
  câblage des destinations `PassageNord` / `PassageSud` dans les
  données Map PMDO (le couloir relie le sud au Marché noir), et
  rendu en jeu des deux cinématiques.
