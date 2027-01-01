# Réverie Town : décors dans l'herbe nue

Comparaison avec Réverie Town (PMU) : 5,7 petits décors isolés pour 1 000 cases, contre 3,3 à Réverie.
L'herbe de Réverie restait nue sur de larges plages (pelouses ouvertes, abords des chemins).

## Ce qui est posé
- 166 motifs copiés depuis la ville elle-même : bouquets orange et rose, fleurs blanches, buissons,
  touffes d'herbe, rocher et souche. Aucun nouvel asset.
- Calques d'objets 4 à 9 : 463 cases modifiées par carte, 454 pistes ajoutées nettes.
- Buissons épais, rocher et souche : 51 cases bloquées (comme dans Réverie Town) ; le reste est
  traversable.

## Garde-fous
- Herbe de fond seule, aucun calque de falaise, de rive ou de chemin à moins d'une case.
- Marge de 3 cases autour de toute entité (PNJ, boutiques, entrées, objets posés).
- Aucun chevauchement entre décors ; une case de marge entre motifs.
- Composantes connexes des cases praticables comparées avant/après : aucune scission.

## Réversibilité
`tools/reverie_decors_vides.py` : `annuler(layers)`, `annuler_obstacles(obstacles, nom)` et `sans(raw, nom)`
rendent la carte exacte d'avant ; `tools/reverie_decors_vides.json.gz` garde les cases d'origine.
Test : `tools/tests/test_reverie_decors_vides.py`.

## Non vérifié
Visite en jeu (circulation autour des décors bloquants, sauvegardes : sortir et rentrer du secteur).
Les grandes pelouses restantes demandent des choix de composition (arbres supplémentaires) qui ne
sont pas faits ici.
