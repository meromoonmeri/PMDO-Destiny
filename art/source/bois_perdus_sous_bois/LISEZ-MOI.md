# Mystifying Forest — Sous-bois et sentiers

**Pack DTEF séparé, non installé dans Destiny.** Variante proche de la palette d’origine : sol terreux un peu plus végétal, petites touches de mousse et chemins de terre plus clairs. Les parois et l’eau sont conservées à partir des vraies sources de Mystifying Forest.

## Contenu

### `DTEF/MystifyingForest_SousBois`
- Tuiles natives **24×24** ; planches DTEF **432×192**.
- Famille **Wall** : végétation originale, pixels inchangés.
- Famille **Secondary** : eau originale, pixels inchangés.
- Famille **Floor** : nouvelle variante de sous-bois ; trois variations de sol, avec touches de mousse et petits motifs végétaux repris des variantes sources.

### `DTEF/MystifyingForest_Sentiers`
- Même végétation et même eau préservées.
- Famille **Floor** : sentiers de terre assortis au sous-bois, sur fond de sol compatible.
- Les **47 raccords** sont fournis pour les trois variantes : cases isolées, extrémités, lignes, angles, jonctions en T, croisements et coins rentrants.
- Les chemins n’ajoutent ni pont, ni temple, ni ruine, ni galet décoratif. Les détails et reliefs déjà présents dans l’eau source ne sont pas supprimés ou retouchés.

Les deux dossiers sont deux composants du **même pack**, et non deux propositions concurrentes.

## Garantie sur l’eau

- Région eau des trois planches statiques, pour chacun des deux DTEF : comparaison RGBA **pixel par pixel identique** à la source.
- Les **32 fichiers PNG d’animation** sont copiés **octet pour octet** dans chacun des deux dossiers. Leurs SHA-256 sont contrôlés et enregistrés.
- Deux couches de 16 phases : `frame0` à **25 ticks par phase**, `frame1` à **15 ticks par phase**, à 60 ticks par seconde. Les noms, l’ordre et les durées d’origine sont préservés.
- Les colonnes de parois sont elles aussi identiques aux sources. Les fichiers `tileset_more.png` sont conservés sans modification.
- Aucun filtre de couleur global, redessin, simplification ou interpolation n’est appliqué à l’eau.

Les PNG statiques complets sont réencodés parce que leur partie sol change ; ce sont bien leurs **régions eau et parois**, et non le fichier statique entier, qui restent identiques. Les fichiers d’animation, eux, sont identiques jusque dans leurs octets.

## Aperçus

Ouvrir **`Apercu-interactif.html`** : aperçu autonome, sans réseau, avec comparaison de référence et animation des deux couches d’eau à leurs durées sources. Le zoom ×2 conserve des pixels nets.

`Apercus/Variante-et-sentiers.png` est l’assemblage statique à la phase zéro des deux animations. `Apercus/Carte-demonstration.json` décrit la maquette.

**Ce sont des maquettes assemblées depuis les véritables tuiles, pas des captures PMDO, ni une carte jouable déjà installée.** La carte de démonstration sert à montrer la palette et les chemins ; elle n’est pas une modification des Bois Perdus.

## Importation

1. Conserver une copie du projet ou de la carte avant tout essai d’importation.
2. Importer **séparément** les deux dossiers DTEF dans l’éditeur PMDO, avec deux noms distincts pour ne remplacer aucune banque existante.
3. Utiliser le **Floor** de `MystifyingForest_SousBois` comme terrain de fond.
4. Utiliser le **Floor** de `MystifyingForest_Sentiers` pour les tracés de chemins ; calculer leur voisinage entre cases de sentier. Les sentiers sont un choix graphique, pas une modification automatique des collisions.
5. Conserver la famille **Secondary** et ses animations pour l’eau. Vérifier l’animation et les raccords dans le moteur avant une intégration définitive.

La structure des fichiers et les masques suivent `DtefImportHelper` de PMDO. **Aucun import graphique natif de ce nouveau pack n’a encore été exécuté.** Aucun fichier `.rsmap`, `.rsground`, `.tile` ou de progression du jeu actif n’est modifié par ce pack.

## Reproduction et validation

Dépendances : Python, Pillow et NumPy.

```sh
python Sources/generer.py
python Sources/verifier.py
python Sources/apercu.py
```

- 36 PNG de référence vérifiés contre leurs empreintes Git d’origine.
- Deux DTEF, trois variantes et 47 masques d’adjacence chacun.
- Eau statique et parois comparées pixel par pixel ; fichiers d’animation comparés par SHA-256.
- **2 048 configurations de jonction** horizontales et verticales testées : les ouvertures des masques de sentiers correspondent des deux côtés.
- Rapports : `VALIDATION.json`, `PROVENANCE_ET_CONTROLES.json`.

Ces tests vérifient les fichiers, les pixels et la géométrie des raccords, pas une partie jouée ni l’ensemble des possibilités d’importation de tous les éditeurs.

## Sources, crédits et provenance

Source conservée sous `References/MystifyingForest` :

**PMDCollab/RawAsset — `TileDtef/MystifyingForest`**, commit `cc5fed660939e64c0d5ea7b2379e1a656da5c701`.

https://github.com/PMDCollab/RawAsset/tree/cc5fed660939e64c0d5ea7b2379e1a656da5c701/TileDtef/MystifyingForest

Les empreintes Git des fichiers sont enregistrées dans `References/SOURCE.json`. Les ressources graphiques d’origine restent attribuées à leurs ayants droit et contributeurs ; leur simple présence sur GitHub ne vaut pas attestation d’une licence générale de redistribution.

Adaptation du sol et nouveaux masques de sentiers : travail procédural pixel par pixel assisté par l’IA, réalisé pour cette demande. **Aucune image n’a été générée par un modèle d’image**, et cette variante n’est pas présentée comme un rip officiel ni comme une œuvre originale intégralement nouvelle. Les sources sont conservées, sans écrasement des originaux.
