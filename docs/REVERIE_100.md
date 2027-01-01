# Pokémon Mystery Dungeon: Destiny 1.0.0 — Le chemin du sud et le Marché noir

**État : candidat de publication — ne pas considérer comme release vérifiée avant le build Windows CI et la validation en jeu.**

## Changements

- **Réseau réduit au chemin sud→nord** : le défilé v19 validé (sol, obstacles,
  grille réproduite et son ombre) avec Mascaïman, Crocorible et Escroco comme
  gardes devant la grille ; les lacets sont retirés du jeu (cartes, zone et
  contrôles associés nettoyés : `reverie.json`, `index.idx`, `check_088.py`,
  tests `allees`/`rive` alignés).
- **Salle du Marché noir** installée depuis la disposition validée 8124
  (24 pièces cuites + 13 PNJ), ambiance jour par défaut.
- **Cinématique « Le Marché Noir » (première arrivée, une seule fois)** :
  - Scène 1 devant la grille : Crocorible énonce les trois règles (ce qui se
    voit en bas reste en bas, pas de bagarre, on ne demande rien).
  - Scène 2 : tremblement, puis la grille **se lève en animation** (objet
    `Destiny_GrilleMarche`, 16 frames ancré sur le sprite v19) avec le son de
    porte de guilde PMD du projet et un clank de fin ; la grille **reste
    ouverte** ensuite (flag de sauvegarde, obstacles rouverts à chaque entrée).
  - Entrée dans la salle **par le sud** (le couloir de la grille débouche sur
    le sud de la salle ; collisions sud libérées, ancien accès ouest scellé).
  - Scènes 3-7 : visite guidée par Crocorible — Mimiqui (objets de donjon
    uniques, clés spéciales vers les lieux à Cristaux Z), Ectoplasma (CT sur
    mesure propres au jeu), Corboss (certaines Méga-Gemmes, trésors sans
    provenance) — puis rappel de la règle n°1 et contrôle rendu. Gestuelle
    désynchronisée, sons d'émotes associés aux réactions du partenaire.
- Chaîne courte : village ↔ défilé ↔ marché, sans renvoi aux lacets.

## Validation

- Contrôles statiques : suite `tools/tests` du Marché noir et des allées au
  vert (rendus moteur recomposés, BFS grille fermée/ouverte, segments de
  cinématique libres, `.dir` de la grille relu, contrat runtime Lua).
- Le build Windows et la suite de validation complète sont exécutés par le
  workflow Build Windows sur le SHA exact ; la durée réelle de la cinématique
  (≈ 5 min au rythme de lecture), la levée de grille en jeu et la persistance
  de l'ouverture restent à confirmer sur le build publié.
