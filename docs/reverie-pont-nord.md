# Pont nord

Le long pont qui traverse le grand lac (6 colonnes × 48 lignes, calque 6) utilisait des planches de `Reverie_Geo_14_Paysages_composites` dont deux sur cinq portaient des **pixels d'eau bleue figés sur le bord droit** : une encoche bleue statique qui ne suit pas l'animation de l'eau. Le bord droit n'avait pas non plus la même arête que le bord gauche.

Correction (dix cartes) :

- nouvelle banque `Destiny_Reverie_Pont_Nord` (même motif de planches, 6 × 8 tuiles) ; le bord droit reprend l'arête du bord gauche retournée et tous les pixels d'eau cuits sont retirés (l'eau animée du calque du dessous apparaît à la place) ;
- une ombre translucide de 3 pixels est posée sur l'eau le long du bord est (colonne 99, lignes 36 à 77) ;
- aucune collision, entrée ni autre calque n'est modifié. Les extraits d'art sont dans `art/source/reverie_pont_nord/`.

Le détail des cases et leur état d'origine sont dans `tools/reverie_pont_nord.json.gz` ; `annuler(layers)` dans `tools/reverie_pont_nord.py` rétablit l'état précédent.
