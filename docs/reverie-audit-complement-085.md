# Réverie — nouvel audit visuel et complément de sous-bois

## Parcours de la ville

Relecture de la carte de 1 600 × 2 976 pixels en six bandes, puis examen rapproché des ponts, berges, cascades, maisons et secteurs boisés. Les textures, les chemins et les rives ont été comparés aux rendus de référence disponibles. Les rendus sont des vues hors moteur : ils ne montrent pas tous les personnages ni l'animation complète.

## Retouches retenues

Quatre éléments déjà présents dans Réverie ont été réutilisés localement :

- bouquet coloré dans le bosquet à l'est du quartier central : `(1496, 904)` ;
- jeune pousse dans le bosquet sud-est : `(904, 2616)` ;
- bouquet coloré entre les arbres de la bordure sud : `(240, 2920)` ;
- fleurs blanches près de la bordure sud-est : `(1280, 2920)`.

Les emplacements sont alignés sur la grille de huit pixels ; les trois bouquets conservent les pistes animées d'origine. La pousse occupe des cases déjà bloquées. Aucun événement, obstacle, arbre, chemin, bâtiment, escalier ou bassin n'a été modifié. Les quatre placements portent sur 25 cellules et sont synchronisés dans les dix variantes des cartes ; les états antérieurs sont conservés dans le manifeste de sous-bois.

## Points identifiés mais non modifiés

- **Jonction du pont ouest**, vers `(336, 1536)` : la rive forme encore un angle abrupt. Les essais précédents introduisaient des coupures ; aucun collage n'a été intégré faute d'un résultat satisfaisant dans les phases d'animation.
- **Bassin du bâtiment violet à l’ouest**, vers `(432, 1248)` : l’extrémité droite de l’eau forme un angle presque droit au pied du pont. Repéré sur douze instants du rendu hors moteur ; sa transition doit être arrondie sans recouvrir le pont ni créer une ligne bleue coupée. Aucune retouche intégrée à ce stade.
- **Eau autour de la maison rose et du canal est** : les raccords semblent cohérents sur les images examinées, mais doivent être vérifiés en mouvement dans le moteur.
- **Cascade sud-ouest** : le bas de la chute présente une zone bleue uniforme au-dessus de l'écume à la phase examinée. À revoir en animation avant toute retouche : cette image seule ne suffit pas à établir un défaut.

Une visite en jeu reste nécessaire pour contrôler les effets animés, les positions des habitants et la circulation sur une sauvegarde réelle.
