# Réverie — harmonisation de la falaise sud-ouest

La grande paroi sud-ouest et son pied ont été harmonisés avec les tuiles de falaises de la référence PMU. Le relief, la cascade, son écume, l'escalier et les autres secteurs de la ville sont conservés. Cinq cellules de lisière autour de la cascade sont restées intactes pour protéger les raccords de gazon.

- Zone : de part et d'autre de la cascade sud-ouest, dans les lignes 238 à 254 de la carte (cellules de 8 pixels).
- 1 219 cellules de la couche de falaises, appliquées aux dix variantes de Réverie.
- 24 tuiles de paroi extraites de la référence PMU ; pour les tuiles de sommet et de pied, leur transparence est composée sur le gazon local. Les extraits sont conservés dans `art/source/reverie_falaises_pmu/`.
- Les pistes non-falaise, notamment les pistes animées présentes dans les cellules, sont conservées. Les autres calques, événements et collisions sont inchangés ; la restauration des dix cartes avant la passe est vérifiée par empreinte.
- Les autres falaises n'ont pas été remplacées lors de cette passe. En particulier, les raccords autour de l'eau et des reliefs nécessitent une inspection propre à chaque secteur.
- Validation automatique : 153 contrôles réussis, aucune erreur ni expiration ; index de tuiles conforme. Le rendu complet hors moteur ne signale aucune tuile orpheline.

Une visite en jeu reste nécessaire pour apprécier le raccord et les animations de la cascade. Cette modification est locale et ne modifie pas la publication 0.8.5.
