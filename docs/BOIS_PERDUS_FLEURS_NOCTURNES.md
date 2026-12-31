# Bois Perdus — mise à jour Fleurs nocturnes

## Changement approuvé

Base : `PMDCollab/RawAsset/TileDtef/MystifyingForest`, commit `cc5fed660939e64c0d5ea7b2379e1a656da5c701`. Variante de palette et rares corolles natives créées par code, approuvées sur une maquette DTEF. Les graphismes sources restent des ressources dérivées de Pokémon Mystery Dungeon ; leurs droits et crédits sont conservés, sans revendication de création entièrement originale.

- Nouvelle banque indépendante `BoisPerdusFleursNocturnes.tile`, cases de 24 px.
- Les identifiants `lost_wood_wall`, `lost_wood_floor`, `lost_wood_secondary` restent inchangés et pointent sur cette banque.
- 47 raccords par matière ; 57 variantes de mur, 47 d'eau, 49 de sol.
- 1 641 positions de cellules ; deux couches animées de seize phases, durées sources de 25 et 15 ticks. Le scintillement du raccord d'eau FF est entièrement transparent dans la source : seul son premier calque anime ce raccord, conformément au DTEF.
- Suppression des seules étapes de placement des ruines : sept étages aller et sept étages retour.
- Suppression du seul bloc Lua qui ajoute la couche des galets de rivière.
- Rivière, sentiers, géométrie des salles, escaliers, rencontres, objets, musique, leçons et scripts narratifs conservés. Le code de création des lucioles n'est pas modifié. Leurs positions aléatoires ne sont pas garanties identiques, puisque le générateur ne tire plus les galets/ruines.

Les anciennes ressources (ruines, galets et forêt) ne sont pas supprimées : elles restent disponibles pour les références existantes et le retour arrière.

## Export et index

Les données `.tile` et AutoTile sont exportées par `tools/exporter_bois_perdus_fleurs.py`, en suivant l'agencement des variantes et phases de `DtefImportHelper.cs` et le format natif de `ImportHelper.SaveTileSheet`. Alpha prémultiplié pour les PNG stockés dans le `.tile`. Il ne s'agit pas d'un import effectué par l'éditeur graphique.

L'installateur du lot fusionne **uniquement l'entrée de cette nouvelle banque** dans `game/Content/Tile/index.idx`. Il ne remplace pas l'index entier par celui de l'environnement de travail. Les entrées des autres banques sont conservées octet pour octet.

Pour reproduire l'export dans un dossier de travail séparé, avec Python, Pillow et NumPy :

```sh
python tools/exporter_bois_perdus_fleurs.py --source art/dtef/BoisPerdusFleursNocturnes --sortie /chemin/export-test --modeles game/Data/AutoTile
```

## Contrôles

```sh
python tools/tests/test_bois_perdus_fleurs.py
```

Ce contrôle compare pixel par pixel et alpha prémultiplié les 1 641 cellules avec le DTEF, vérifie toutes les références des autotiles et des phases, et les quatorze générateurs sans ruines, avec leurs leçons et leur musique.

Le lot inclut aussi un banc Lua exécutant le script de décoration sur 200 cartes doublées : sol praticable et escalier préservés, rivière et lucioles présentes, aucune couche galets. Ce sont des doublures d'API, **pas un test moteur**.

Les anciens tests `test_lost_wood_refonte.py`, `test_lost_wood_dtef.py`, `test_lost_wood_raccords.py`, `test_lost_wood_reproduction.py` restent des contrôles de l'ancien décor ; leurs attentes de ruines, de banque Treehouse et de durées 17/9 ne valident pas cette version. Ils n'ont pas été artificiellement comptés comme passants ou silencieusement réécrits.

## Limite de validation

L'environnement présent ne contient pas l'installation graphique PMDO complète et ses dépendances de ressources. Aucun lancement natif du nouveau biome, aucune capture moteur ni parcours des quatorze cartes n'est revendiqué. La capture native précédemment approuvée concernait le ruban, pas cette forêt. Après installation dans un jeu complet, vérifier le rendu animé, les raccords artistiques, les lucioles, les accès et les événements dans PMDO.

Cette mise à jour concerne uniquement le biome des Bois Perdus. Elle ne remplace pas le lot du ruban V5.
