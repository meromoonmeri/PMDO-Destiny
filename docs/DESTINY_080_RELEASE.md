# Pokémon Mystery Dungeon: Destiny — Mise à jour 0.8.0

Cette mise à jour Windows reprend la version 0.7.8 et les travaux de la branche Kingambit + Café. Elle est publiée avec une archive complète et une archive de mise à jour depuis la 0.7.8.

## Nouveautés installées

- Nouvelles animations pour 26 capacités de base, dont Charge, Plaquage, Coup d’Boule et Spatio-Rift.
- Améliorations d’autres capacités, dont Lame en Peine, Canon Blindé, Draco-Queue, Frappe Psy et Hurle-Temps ; nouvelles animations et effets pour Après Vous, Hâte, Ère Glaciaire et Maléfice Sylvain.
- Nouvelle séquence de Mégaévolution à la Source. Les contrôles d’espèce, de forme et de QI restent en place.
- Correctifs techniques et ressources supplémentaires intégrés au jeu et au moteur.

## Fonctions pas encore accessibles

**La Téracristallisation et les capacités Z ne sont pas encore jouables normalement.** Leurs ressources et une partie de leur logique sont incluses, mais leurs fiches restent désactivées : les commandes et l’obtention des objets ne sont pas raccordées. Le type Téra Stellaire n’est pas pris en charge. Les nouveaux aménagements de guilde ne sont pas tous installés : les travaux de guilde en atelier ne sont pas une rénovation complète en jeu.

Les animations de base ont été vérifiées par des tests automatisés et des bancs isolés, mais pas par un parcours complet avec tous les Pokémon. La séquence Méga a été testée avec Dracaufeu et les contrôles de QI ; tous les Pokémon et le parcours complet du menu n’ont pas été testés. Hurle-Temps peut déclencher des pièges à distance et sa texture très large peut peser sur certaines machines. Canon Blindé conserve une brûlure garantie non canonique. Le détail des essais et limites est dans `docs/DESTINY_080_INTEGRATION.md` du dépôt.

## Installation Windows

1. Fermez le jeu et **sauvegardez votre dossier `SAVE`** avant toute installation.
2. Pour une nouvelle installation, extrayez `PMDO-Destiny-Windows-x64-0.8.0.zip` dans un nouveau dossier. Pour mettre à jour une installation **0.7.8**, extrayez `PMDO-Destiny-Update-0.7.8-to-0.8.0.zip` dans le dossier parent contenant `PMDO-Destiny` et acceptez le remplacement des fichiers.
3. Suivez le fichier `LISEZ_MOI_MISE_A_JOUR_0.8.0.txt` présent dans l’archive de mise à jour ; s’il demande d’exécuter le script de nettoyage, exécutez-le avant de démarrer.
4. Lancez `JOUER_A_DESTINY.bat`. Conservez votre sauvegarde de secours en cas de problème.

Les fichiers `.sha256` permettent de vérifier l’intégrité des archives téléchargées. Le build et les bancs isolés ne garantissent pas la compatibilité avec toutes les sauvegardes ou configurations Windows.
