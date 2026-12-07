# Raccord local de l’eau — capture près de la maison rose

Une recherche de correspondance des captures indique un emplacement probable de la rive est de la rivière, près de la maison rose (pixels de carte autour de 1168–1183, 1048–1068). Le motif étant répétitif, l’identification n’est pas absolue.

Une petite zone de 120 pixels, répartie sur six cellules du calque 3, remplace le décrochement sombre par une portion continue des quatre phases de `Metano_Town_River_Animation_1..4`. La portion provient de l’atlas Métano à partir du pixel (1104, 241), commit Halcyon `da6c2130d641507447e6386a5e47a296e8cb4c71` ; l’extraction et les coordonnées sont dans `art/source/reverie_couture_capture/`. Les droits de cette source n’ont pas été vérifiés. La découpe a été choisie pour limiter les différences le long de la couture tout en conservant le contour et l’herbe existants ; elle n’est pas une tuile native entière. Les quatre phases sont synchronisées à 10 images.

Les dix cartes sont synchronisées. La retouche ne change ni les collisions ni les autres éléments hors des cellules ciblées. Le test `tools/tests/test_reverie_couture_capture_eau.py` vérifie les pixels extraits, leur nature aquatique sur tout le cycle de 240 images, l’absence de décor au-dessus et la restauration des dix cartes depuis le manifeste. Les tests et l’aperçu ne remplacent pas une inspection en jeu.

Cette correction est locale : elle ne garantit pas la disparition de tous les autres raccords bleus carrés de la ville. En particulier, la jonction du pont ouest mérite toujours une inspection et une retouche séparées.
