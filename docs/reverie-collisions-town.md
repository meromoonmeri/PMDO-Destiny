# Collisions de Réverie Town comme Réverie Town (PMU)

Seul le tableau `obstacles` change (valeur `Tags`, 0 libre / 1 bloqué). Le détail des cases est dans
`tools/reverie_collisions.json.gz` (module `tools/reverie_collisions.py`, `annuler()` rétablit l'état précédent).

Règles apprises sur Réverie Town, appliquées à `WaterfallVillageCapital` (3 602 cases bloquées, 2 133 libérées) :

- **Arbres** : le houppier est bloqué ; rangées basses et coins restent libres comme dans le motif dominant de Réverie. Les 172 arbres de bord et de ville suivent le même motif.
- **Falaises** : toute la paroi est bloquée (1 405 cases qui restaient franchissables) ; escaliers, rampes et passages restent libres.
- **Décors solides** (rochers, buissons, panneaux…) posés sur un sol praticable : bloqués, sauf deux groupes retirés parce qu'ils fermaient un passage (berge est de la rivière à `(44,213)` et `(115,290)`).
- **Cases bloquées sans objet visible** au pied des arbres : libérées (zone carrée trop large autour du houppier).
- **Eau, ponts, gués, entités** : inchangés. Les 2 003 cases d'eau praticables sont presque toutes des planches de ponts ou des pas japonais ; le test « tout bloquer » fermait des accès aux personnages et a été écarté.

Les neuf autres cartes (centre, nord, étang, résidentiel, copies Dev) portent les mêmes calques ; leurs blocages de secteur sont conservés : seules les cases dont les calques et la collision sont identiques à la carte principale sont modifiées.

Contrôle hors jeu : aucune entité (PNJ, objets, marqueurs) n'est rendue inaccessible ; la zone accessible 2×2 passe de 21 613 à 19 197 positions, presque uniquement des cases sous les houppiers et les parois, et 17 positions seulement perdues sans case bloquée (poches fermées entre arbres et falaises). Non vérifié en jeu.
