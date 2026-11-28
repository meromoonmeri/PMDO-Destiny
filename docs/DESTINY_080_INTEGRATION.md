# Destiny 0.8.0 — intégration en cours

## Base

La branche de développement descend de `wip/reverie-integration-kingambit-cafe` au commit de la 0.7.8. Ce document est un état d'avancement, pas une déclaration que toutes les nouveautés de la 0.8.0 sont terminées.

## Capacités intégrées à la base du jeu

- **Lame en Peine :** fiche activée, index mis à jour, banques V6 calibrées, script d'effet chargé par les événements de combat. Dégâts Feu physiques puissance 90, soin égal à la moitié des dégâts. La fiche d'espèce de Malvalame déclare l'apprentissage au niveau 48.
- **Canon Blindé :** fiche activée, index mis à jour, rayon V2 corrigé et effet d'impact. Attaque Feu spéciale puissance 120, zone en bande sur 3 cases, baisse de la Défense et de la Défense Spéciale du lanceur. L'adaptation conserve la brûlure expérimentale à 100 % (sous réserve des règles du moteur), non canonique. La fiche Carmadura déclare l'apprentissage au niveau 62.

Ces déclarations d'apprentissage n'ont pas encore été vérifiées par une partie naturelle. Les positions de la charge de Lame en Peine sont calibrées pour Malvalame et peuvent ne pas convenir à d'autres sprites ou poses.

## Vérification

Les fichiers de gameplay destinés à la branche ont été installés temporairement dans une copie isolée et exécutés par `ProcessUseSkill`. Lame en Peine a réussi huit directions, avec dégâts, ennemi témoin latéral, charges et soin vérifiés. Canon Blindé a réussi huit directions, trois cibles et deux témoins, charges et baisse des défenses, ainsi qu'une collision contre un mur avec témoin derrière. Les journaux sont dans `docs/preuves-080/`. La copie de test et ses sauvegardes ont été restaurées ensuite.

Ces bancs ne couvrent pas toutes les immunités, les interruptions, les murs diagonaux, la progression ou les sauvegardes en jeu. Un test CI contrôle la cohérence des fiches, index, scripts, ressources et déclarations d'apprentissage, pas le moteur complet.

## Reste à réaliser

La téracristallisation, l'ensemble des capacités Z et des autres capacités de base, ainsi que les autres travaux de guilde et de Méga restent à intégrer et tester avant de présenter une 0.8.0 comme mise à jour complète. Les prototypes archivés ne sont pas automatiquement jouables. Aucun projet de supprimer ou remplacer les sauvegardes du joueur.
