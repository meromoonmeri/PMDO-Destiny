# Bois Perdus — SousBois, Sentiers et hautes herbes

## Périmètre

Pack SousBois/Sentiers validé par Kaori après livraison séparée. Installé sur les huit étages existants (4 aller + 4 retour), sans changer les équipes, rencontres, leçons, escaliers, musiques ou règles de combat. Ni temples, ni ruines, ni galets ajoutés. Lucioles conservées.

- `BoisPerdusSousBois.tile` : sol terreux/moussu et parois/eau canoniques MystifyingForest.
- `BoisPerdusSentiers.tile` et `lost_wood_sentiers` : chemins assortis en autotiles natifs à 47 raccords.
- Anciens DTEF et banque `BoisPerdusFleursNocturnes`, anciens sentiers et autres sources conservés. Anciens trois autotiles actifs sauvegardés dans `art/source/bois_perdus_sous_bois/avant/AutoTile/` ; leur test pixel historique continue de tourner séparément du nouveau test actif.

## Hautes herbes

Terrain **local** `lost_wood_grass`, dérivé de `base/Data/Terrain/grass.json`. Graphisme existant `tall_grass_dark` / `TallGrassDark.tile` du jeu de base, utilisé sans redessiner ni recolorer. Leurs crédits/provenance restent ceux des assets natifs ; aucune nouvelle attribution d'auteur.

- Terrain passable (`BlockType = 0`), feuillage natif (`FoliageTerrainState`), bloque la lumière comme le feuillage natif.
- `OnRefresh` utilise deux `PMDC.Dungeon.SetSightEvent` : `TileSight` et `CharSight = Murky (2)`, soit la case occupée et ses huit voisines.
- Hooks locaux de carte `OnWalks`, `OnMapStarts`, `OnTurnStarts`, `OnTurnEnds` : `RefreshTraits()`, puis `UpdateExploration()`. Le hook reste présent **hors** des herbes pour que sortir rétablisse les passifs/valeurs habituels, au lieu de forcer arbitrairement `Clear` et d'effacer un effet de statut.
- Pas de statut persistant ni changement global des valeurs de vision des Bois Perdus. Mémoire d'exploration et vision partagée restent gérées par PMDO ; ce n'est pas un écran noir qui efface la carte.
- Massifs elliptiques irréguliers, tirages déterministes via `map.Rand`. Pas de remplacement de l'eau, des murs, des sols à texture stable, des décors ou des sentiers. Rayon de deux cases réservé autour des entrées et escaliers déjà produits. Effets présents protégés via `HasTileEffect` et `TrySetTile`.
- Aucun nouveau combat aléatoire, malus de statistiques ou règle de rencontre ajouté. Les interactions normales du feuillage natif restent celles du moteur.

## Sources et reproduction

Snapshot exact du pack approuvé : `art/source/bois_perdus_sous_bois/` (`References`, `DTEF`, `Sources`, `Apercus`, provenance). Les mentions `game_modified: false` / import non testé de ce snapshot décrivent sa livraison **avant** intégration, pas l'état actuel du jeu.

```
python tools/integrer_bois_perdus_sous_bois.py
python tools/tests/test_bois_perdus_herbes.py
python tools/tests/test_bois_perdus_fleurs.py
python tools/tests/test_bois_perdus_4_etages.py
python tools/apercu_bois_perdus_herbes.py CHEMIN_SORTIE
```

L'export réutilise le convertisseur DTEF du projet, écrit deux banques `.tile`, quatre autotiles et leur index de données. L'index binaire des planches est construit comme les autres assets par le circuit de build ; il n'est pas suivi dans Git. Ne pas remplacer un index complet par celui d'un checkout sparse.

## Contrôles effectués

- 386 cellules de base référencées par les quatre autotiles actifs : comparaison pixel à pixel au pack approuvé.
- Eau/parois des six atlas inchangées face aux références ; phases et durées d'animation canoniques contrôlées.
- Ancien pack préservé : 1 641 cellules natives contrôlées pixel à pixel.
- Génération Lua exécutée avec doublures sur **200 graines × 2** : reproductibilité, **61 950 cases d'herbes** au total, sentiers et passages, zone réservée aux escaliers, effets et décors protégés, lucioles présentes.
- Hook de recalcul : 100 entrées/sorties avec doublure du recalcul natif, cas de statut de vision conservé et absence de personnage.
- Contrats 4+4, tutoriel et non-régression des transitions Lua existantes : PASS.
- Export reproductible et syntaxe JavaScript de la maquette : PASS.

**Ce ne sont pas des tests graphiques PMDO.** À jouer dans le moteur : entrée/sortie par pas et diagonales, changement de meneur, équipiers dispersés/vision partagée, déplacement forcé et téléportation, sauvegarde/rechargement dans les herbes, interactions des talents/objets/statuts, découpe de feuillage et rendu des couches/animations. Le test de statut simulé ne certifie pas l'ordre de tous les passifs natifs.

## Maquette

`tools/apercu_bois_perdus_herbes.py` fabrique une page HTML autonome et une image. Pixels issus du pack et du feuillage natif ; plan fixe et repère doré, eau figée, obscurité simulée. **Pas une capture du moteur**, pas un remplacement de sa vision partagée. Aucun test natif ni nouvelle release n'est revendiqué par cette livraison.
