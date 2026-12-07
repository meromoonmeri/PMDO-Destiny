# Réverie — raccords de chemins supplémentaires

La revue des chemins a comparé les formes et les teintes du sol au calque de base de Métano Town. Les formes anguleuses ne sont pas toutes des erreurs : notamment, un bord de l’allée est correspond à une forme native de Métano et a été conservé.

Deux raccords ont été repris :

- **Palier de l’escalier est** : suppression d’un fragment de bordure d’herbe/sable coupé au milieu du palier. Le fragment de remplacement provient d’un palier natif Métano (origine `(704, 248)` dans la carte source). Il est posé sur le calque 6, immédiatement après le paysage existant, sous les personnages et sans recouvrir les poteaux ni l’escalier.
- **Chemin vers le pont sud** : raccord d’une bande horizontale claire coupant le dégradé du sable, avec un extrait de chemin Métano (origine `(209, 236)`). Il est posé sur le calque 3, sous les décors, sans modifier les contours extérieurs du chemin ou le pont.

La découpe est locale : 213 pixels sur 10 cellules, sans modification des collisions, événements, obstacles ou arbres. Les extraits et empreintes sont dans `art/source/reverie_chemins_restants/` et `tools/reverie_polish_manifest.json`. Ils proviennent du calque de base du dépôt Palikadude/Halcyon au commit `da6c2130d641507447e6386a5e47a296e8cb4c71` ; droits de redistribution non vérifiés. Ce sont des extraits masqués, pas une reproduction entière des tuiles de la carte source.

Le test `tools/tests/test_reverie_chemins_restants.py` vérifie les pixels extraits, l’absence de recouvrement du décor ou des animations, ainsi que la restauration exacte des dix cartes. L’aperçu et les tests ne remplacent pas une inspection en jeu et ne garantissent pas que tous les défauts aient été trouvés.
