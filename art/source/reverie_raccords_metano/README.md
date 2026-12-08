# Retouches de Réverie — sources et limites

- **Escalier** : flancs adaptés de l'escalier de `metano_town` (la référence) et intégrés dans les dix payloads Réverie ; les excroissances au pied ont été retirées. Les images `escalier_*` documentent cet essai accepté. La banque utilisée est `Destiny_Reverie_Raccords_Naturels.tile`.
- **Chemins, travail partiel** : 210 des 494 tuiles de `Reverie_Raccords_Polish.tile` ont été remplacées par des tuiles 8×8 de la banque native `Metano_Town_Base.tile`, choisies pour leur silhouette sable/herbe identique et leur faible différence de couleur. Elles apparaissent dans 217 cellules de la carte principale. Le tracé des cartes n'a pas été modifié par cette substitution. Cela ne certifie pas les autres raccords, ni l'ensemble des chemins à 100 %. L'ancien essai de texture artificielle a été retiré des cartes.
- **Bords arrondis** : les deux angles du carrefour est et quatre portions d’allées ont été remplacés par des compositions du calque Base natif de Métano, ajustées aux tracés existants. Les 170 superpositions de 8×8 pixels utilisent `Destiny_Reverie_Chemins_Arrondis.tile` ; les pistes antérieures restent en dessous. Les rectangles source et destination, les empreintes et les cellules concernées figurent dans `manifeste_arrondis.json`.
- **Raccord de rive** : la bande d’herbe carrée a été supprimée à la jonction avec le sable ; deux masques transparents sur le calque suivant ne recouvrent que 25 pixels verts identiques sur les quatre phases de la rivière. Les quatre images, leur cadence et les autres pixels restent inchangés.
- **Coutures de chemin** : cinq cellules au sud et dix cellules au carrefour est ont été raccordées avec une tuile de sable opaque native. Les autres pistes de ces cellules et les calques restent identiques ; les dix variantes sont synchronisées.
- **Falaise de jour et ambiances** : trois cases de sable au carrefour sud ont été remplacées avec un donneur immédiatement voisin ; quatre phases terrain et huit phases de la banque de combat ont été synchronisées. `tools/cliffdaytest_couture_manifest.json` et son test bornent les changements.
- `manifeste_tuiles.json` documente les coordonnées, les empreintes et la source des 210 tuiles. `tuiles_de_metano.png` en conserve une copie pour les contrôles locaux. L'atlas éditeur et la banque runtime ont été synchronisés.

Source de référence : dépôt de référence, commit `da6c2130d641507447e6386a5e47a296e8cb4c71`. Attribution ne vaut pas autorisation : vérifier les droits applicables à ces ressources avant toute redistribution.

Les aperçus sont des rendus statiques, pas un test en jeu. L'audit visuel exhaustif des autres chemins et intersections n'est pas terminé ; la détection par pixels repère certaines coupures, pas tous les défauts possibles. Vérifier l’état Git et les droits avant toute diffusion.

- **Compléments visuels** : deux fleurs et deux arbres intérieurs corrigés, une cascade synchronisée, et un fragment de bûches tronqué retiré au sud. Les arbres en bord de carte sont conservés.

- **Superpositions de fleurs** : huit fleurs animées déplacées de quelques cases pour ne plus être masquées ; sept spécimens presque entièrement cachés retirés. Les pistes de décor non florales, obstacles et événements restent inchangés ; voir `fleurs_masquees` dans le manifeste.
