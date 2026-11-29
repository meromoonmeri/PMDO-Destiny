# Pokémon Mystery Dungeon: Destiny 0.8.1 — préversion expérimentale

Cette préversion est issue de la branche `wip/reverie-integration-kingambit-cafe`. **Sauvegardez votre dossier `SAVE` avant toute installation ou mise à jour.** Les mécaniques ci-dessous sont nouvelles et n'ont pas encore été testées exhaustivement en partie complète.

## Téracristallisation

À la Source lumineuse : choisissez « Téracristallisation » pour obtenir l'un des 18 talismans standards ou apprendre Téra Explosion à un Pokémon de l'équipe. En donjon, équipez le talisman puis utilisez l'objet tenu pour activer le type Téra jusqu'à la sortie d'étage. Un second usage pendant la même activation est refusé et le talisman n'est pas consommé. Téra Explosion adapte son type à l'état actif ; sa catégorie compare les statistiques d'attaque et leurs paliers standards. Les modificateurs indirects des talents et objets ne sont pas tous pris en compte. Le type Stellaire n'est pas disponible.

## Capacités Z

À la Source, « Cristaux Z » permet de recevoir un cristal. Équipez-le, puis en donjon ouvrez la liste des capacités, sélectionnez une capacité compatible et choisissez « Utiliser capacité Z ». L'action consomme un PP de la capacité de base, sans la remplacer. Une capacité Z est autorisée par équipe et par segment de donjon. Les 18 cristaux génériques demandent une capacité offensive de même type ; les signatures imposent en plus l'espèce, la forme et la capacité de base. Les bonus Z associés aux capacités de statut ne sont pas implémentés ; la puissance des fiches n'est pas garantie identique aux paliers canoniques.

Pikachu à Casquette étant absent des données, **Pikachu ordinaire** peut utiliser Giga-Tonnerre avec le cristal et la capacité appropriés : c'est une adaptation non canonique.

## État des tests et limites

- Source : obtention d'un cristal Feu, d'un talisman Normal et apprentissage de Téra Explosion par les vrais menus, sur une carte de test. Le déplacement naturel jusqu'à la Source n'a pas été vérifié.
- Téra : objet tenu Feu utilisé dans le moteur, objet conservé, second usage refusé ; nettoyage testé par appel du callback de sortie et `OnRemove`, pas par une transition naturelle complète.
- Z : commande sélectionnée au clavier dans le vrai menu en donjon ; son absence après usage et le PP consommé ont été observés. Un banc a vérifié les dégâts et PP de Pyro-Explosion et Giga-Tonnerre. Les 35 capacités n'ont pas toutes été retestées en combat intégré.
- Les transitions réelles entre segments, KO, sauvegardes/reprises, replays et interactions complexes (talents, interruptions, changements d'équipe) nécessitent encore des tests. Les bancs locaux utilisaient un runtime Linux dont certaines bibliothèques étaient imparfaitement compatibles ; ils ne garantissent pas tous les comportements du build Windows.
- Les limites et adaptations documentées pour la 0.8.0 restent applicables : [notes d'intégration](https://github.com/meromoonmeri/PMDO-Destiny/blob/wip/reverie-integration-kingambit-cafe/docs/DESTINY_080_INTEGRATION.md).

## Vidéo

Une [compilation d'archives de prototypes](https://github.com/meromoonmeri/PMDO-Destiny/releases/tag/showcase-archives-081-brouillon) est disponible comme brouillon. Elle ne démontre pas la version intégrée et **ne valide pas les huit directions pour toutes les capacités**. Le showcase final demandé reste à enregistrer.
