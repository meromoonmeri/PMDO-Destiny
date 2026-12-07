# Réverie : retouches supplémentaires des chemins

Après examen de la carte en six bandes et de 48 angles candidats, quatre zones où le tracé présentait des angles trop abrupts ont été reprises : carrefour nord, chemin près de la maison de pierre, bord du chemin du lac sud et bifurcation sud. Les autres candidats n'ont pas été remplacés mécaniquement : certains étaient déjà naturels ou se trouvaient près d'un pont, d'un bâtiment ou de l'eau.

Les 1 747 pixels visibles des retouches proviennent du calque de sol natif de Métano Town, dépôt Palikadude/Halcyon, commit `da6c2130d641507447e6386a5e47a296e8cb4c71`. Les quatre extraits de vérification, coordonnées et empreintes figurent dans `art/source/reverie_raccords_metano/suite_chemins/` et `tools/reverie_polish_manifest.json`. Attribution et origine documentées ; les droits de redistribution de ces ressources restent à vérifier.

Les fragments sont masqués et placés sur le calque 3, sous les décors et les personnages. Les pixels des lisières du calque supérieur qui auraient recouvert ces retouches ont été découpés, sans ajouter de pixels sur ce calque. Les arbres, objets, ponts, eau, animations, escalier, entités et obstacles n'ont pas été déplacés ni modifiés. Les dix variantes partagent les mêmes calques.

`tools/tests/test_reverie_suite_chemins.py` vérifie la correspondance avec les extraits de référence, la restauration des anciennes pistes, le découpage des lisières et l'absence de recouvrement des autres éléments dans toutes leurs images. Les tests existants continuent à contrôler les lisières, l'escalier et les métadonnées des dix cartes. Un contrôle automatisé ou un rendu statique ne remplace pas une visite interactive en jeu et ne garantit pas l'absence de tout défaut visuel.
