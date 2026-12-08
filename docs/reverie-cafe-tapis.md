# Tapis rouge de l'entrée du café

Le tapis (6 × 3 cases, tuiles 483..489 × 8..10 de `Reverie_Geo_08_Batiments_objets`) était posé sur les deux dernières rangées du bâtiment. Les bases de piliers, dessinées après lui dans la même case, rognaient ses deux coins du haut, et la tuile (489,8) n'existe pas dans la banque, ce qui laissait le coin supérieur droit sans frange.

Correction (calque 6, dix cartes) :

- le tapis descend d'une rangée : ses coins du haut passent sous les bases de piliers au lieu d'être découpés ;
- le coin supérieur droit reprend la tuile de frange (489,9) ;
- aucune collision, entrée ni objet n'est modifié.

Le détail des cases et leur état d'origine sont dans `tools/reverie_cafe_tapis.json.gz` ; `annuler(layers)` dans `tools/reverie_cafe_tapis.py` rétablit l'état précédent.
