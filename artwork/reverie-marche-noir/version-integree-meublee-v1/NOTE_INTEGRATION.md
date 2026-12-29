# Marché noir — intégration v1 du mobilier sur les maps validées

> Intégration des pièces de l'éditeur sur les 4 maps **validées finales** (vides),
> dans un **nouveau dossier** : `version-integree-meublee-v1/`.
> L'ancienne version (`version-validee-ambiances-vides/`), les grounds runtime
> (`game/Data/Ground/reverie_marche_noir.rsground`,
> `game/Content/Tile/Destiny_reverie_marche_noir.tile`) et les scripts existants
> ne sont **pas modifiés** tant que l'intégration n'est pas validée en jeu.
> Branche de base : `wip/reverie-integration-kingambit-cafe` @ `9260855`.
> **Non testé en jeu** (voir § Tests).

## Source des placements — repli signalé

Aucun `placements_marche_noir.json` d'auteur n'est présent dans le dépôt
(l'éditeur autosauvegarde dans le navigateur, localStorage non versionné).
Conformément au prompt de reprise, l'intégration repart donc du **layout
pré-chargé de l'éditeur** : `DEFAULT_LAYOUT` de `editeur/index.html`, identique
à `elements/positions.json` de la branche `release/0.9.9` (vérifié par HTTP) —
12 pièces Marché noir (3 stands, 3 comptoirs, 6 caisses), coordonnées sources
conservées dans le JSON (`x_source_positions_json`, `y_source_positions_json`),
coordonnées d'intégration alignées sur la grille 8 px (magnétisme de l'éditeur).
**Si l'auteur retrouve son export JSON, il suffit de le déposer ici et de
relancer `construire_integration.py`** — rien d'autre ne dépend des positions
en dur (collisions, marchands et candidats runtime sont recalculés).

## Contenu du lot

| Fichier | Rôle |
|---|---|
| `placements_marche_noir.json` | 12 objets indépendants (format d'export éditeur + `id`, fichier source, calque, cellules de collision par pièce) |
| `collisions_marche_noir.json` | grille 84×56 (2801 cellules bloquées / 4704), boîte de chaque PNJ, marqueurs, passages, règle de dérivation |
| `ambiances/reverie_marche_noir_<amb>_meublee.png` | 4 maps meublées 672×448 (sol validé + mobilier teinté par ambiance, filtres `AMBIANCES` repris de `source/appliquer_ambiances_eau.py`) |
| `ambiances/reverie_marche_noir_<amb>_meublee_eau-animee.png` | idem, eau animée APNG 5 × 180 ms (frames des validées, mobilier au premier plan) |
| `runtime/calques/` | par ambiance : `sol.png` (validée + stands/caisses/comptoirs), `eau-animee.png` (calque eau seul, masque inchangé), `premier-plan.png` (bandes basses des comptoirs) |
| `runtime/reverie_marche_noir_<amb>.rsground` + `Destiny_reverie_marche_noir_<amb>.tile` | candidats runtime (4713 tuiles uniques/banque) — **à installer seulement après validation en jeu** (voir § Installation) |
| `runtime/reverie_marche_noir/init.lua` | script candidat : noms/textes/passages inchangés, 4 coordonnées alignées (ci-dessous) |
| `apercu_comparatif.png` | ancienne map runtime / nouvelle meublée (jour) / sol validé vide / collisions+PNJ |
| `apercu_collisions.png` | revue collisions : bloqué (rouge), PNJ (cyan), entrée/retour (jaune), passages (vert), couloir de cinématique (magenta) |
| `construire_integration.py` / `verifier_integration.py` | construction reproductible + contrôles (nouveau test dépôt : `tools/tests/test_marche_noir_integration.py`) |

## Calques, eau, mobilier

Comme l'ancien ground, découpés en tuiles natives de 8 px (aucun
rééchantillonnage) :

- **Sol** (Layer 0) : map validée de l'ambiance + stands + caisses + comptoirs.
- **Eau** (Layer 0, calque propre) : les 5 frames du calque validé, teintées
  par ambiance, `FrameLength` 11 (≈ 180 ms à 60 fps), même silhouette
  (2772 px, aucun débordement).
- **Premier plan** (Layer 4) : bande basse (16 px) de chaque comptoir —
  même principe que le runtime actuel (le devant du comptoir passe devant
  le marchand, dont la boîte 16×48 est conservée).

Chaque pièce reste un **objet indépendant** dans `placements_marche_noir.json`
(coordonnées, z, fichier, collision propres) ; elle est encodée en tuiles
dans le calque qui la concerne. Pas de `GroundObject` animé/ObjectAnim :
ce format n'est pas adapté aux meubles statiques (l'ancien ground lui-même
les porte en tuiles) — à revoir seulement si l'auteur veut des objets
déplaçables en jeu.

Les 4 ambiances partagent **exactement** les mêmes placements et la même
grille de collisions (vérifié par le vérifieur). La silhouette alpha des
maps meublées est celle des validées (0 px ajouté, 0 px retiré).

## Collisions

Grille dérivée de la géométrie validée (jour ; alpha identique pour les 4) :
cellule libre si alpha présent, pas d'eau, texture de sol lisse
(écart-type de luminance < 10, luminance ≥ 55) et atteignable depuis le
centre (flood-fill). Puis empreintes des 12 pièces (stand = bande de
contact basse 16 px ; caisse/comptoir = boîte complète) et boîtes des
marchands. Une seule surcharge, documentée dans les deux JSON : le couloir
d'entrée ouest (colonnes 1–6, rangées 27–28) est forcé libre — sol visible
entre les deux lobes rocheux dont le gravier du seuil dépasse le seuil de
texture ; sans cela le passage ouest `Passage0` serait inaccessible.

## PNJ et cinématique

Noms, textes, passages (`Passage0` ouest, `Passage1` sud) et marqueurs
(`entrance` 56,216 ; `retour` 328,384) : inchangés. 4 coordonnées bougent,
par alignement sur les comptoirs de l'éditeur (règle du runtime actuel :
bas de la boîte du marchand exactement sur la face avant du comptoir) et la
grille 8 px — dans le **script candidat** et les `.rsground` candidats :

| PNJ | Avant | Après | Motif |
|---|---|---|---|
| Ectoplasma | (128,128) | (160,152) | centré sur son comptoir éditeur, face avant y=200 |
| Corboss | (328,104) | (328,144) | face avant y=192 (x inchangé) |
| Mimiqui | (536,128) | (512,152) | centré sur son comptoir, face avant y=200 |
| Miaouss | (494,230) | (496,232) | aligné grille 8 px (joignable dans le modèle de dialogue à 1 px) |

Les 9 autres PNJ gardent leurs coordonnées runtime (Cornebre (251,208)
compris — la cinématique le fait regagner ce poste).

**Cinématique** (`game/Data/Script/destiny/souterrain_scene.lua`, le
« chemin.lua » du prompt) : **aucun changement nécessaire**. Tous les
segments `marcher()` des trois acteurs (héros, partenaire, Cornebre,
relevés dans le fichier, départs = marqueurs) ont été revérifiés libres sur
la grille finale (échantillonnage tous les 4 px, boîte 16×16). Le vérifieur
refait ce contrôle à chaque exécution.

## Tests

- Avant l'intégration : `python3 tools/tests/test_marche_noir.py` → **PASS**
  (contrôle statique uniquement, comme son en-tête le dit).
- Après l'intégration : idem → **PASS** (le runtime n'a pas bougé) ;
  `python3 tools/tests/test_marche_noir_integration.py` → **PASS** :
  placements et sources, grille identique dans les 4 candidats, marqueurs/
  passages/noms inchangés, BFS entrée→retour, passages ouest et sud
  atteignables, les 13 PNJ joignables pour le dialogue, boîtes des marchands
  dans les cellules de leur comptoir, segments de cinématique libres,
  APNG 5×180 ms, et recomposition des candidats depuis leurs `.tile`
  égale aux maps meublées animées (≤ 10 px et écart ≤ 2 : arrondis alpha).
- `python3 tools/fix_marhtile_marche_noir.py --check` → **échec
  préexistant, inchangé** (il échoue avant comme après ce lot) :
  `personnage inaccessible : Ectoplasma`. Sa métrique de proximité (≤ 24 px)
  est incompatible avec le collider marchand 16×48 introduit côté wip ;
  le test entretenu `test_marche_noir.py` (modèle face-avant) passe.
  Le script n'a pas été affaibli ni retouché.
- **Non testé en jeu** : pas de binaire PMDO/modèle d'éditeur dans cet
  environnement. Rendu, échelle réelle des sprites de marchands derrière
  les bandes Premier plan et déclenchement des passages restent à valider
  en jeu (même réserve que `NOTE_VERSION_VALIDEE_FINALE.md`).

Reproduction :

```sh
python3 artwork/reverie-marche-noir/version-integree-meublee-v1/construire_integration.py
python3 artwork/reverie-marche-noir/version-integree-meublee-v1/verifier_integration.py
python3 tools/tests/test_marche_noir.py
python3 tools/tests/test_marche_noir_integration.py
```

## Installation du candidat (après validation en jeu seulement)

1. Sauvegarder `reverie_marche_noir.rsground`, `Destiny_reverie_marche_noir.tile`
   et `ground/reverie_marche_noir/init.lua` actuels.
2. Copier le couple `.rsground` + `.tile` de l'ambiance choisie vers
   `game/Data/Ground/` et `game/Content/Tile/` (les noms de banque sont
   uniques par ambiance, ex. `Destiny_reverie_marche_noir_jour.tile`).
3. Fusionner/régénérer `index.idx` des tuiles (`tools/build_tile_index.py`,
   cf. guide projet-création) et remplacer `init.lua` par le candidat
   (coordonnées des marchands liées au `.rsground` candidat).
4. Tester en jeu : entrée ouest, couloir de cinématique, dialogue des
   3 marchands face à leurs comptoirs, sortie sud.

## Écarts restants

- **Braseros** (4 pièces de la palette, non pré-chargées) : non placés.
  Leurs positions anciennes (flammes du Premier plan actuel : nord
  x≈244–272 et 395–424, sud x≈235–266 et 405–434, bases y≈171/367)
  chevauchent les bassins de la géométrie validée au nord — à placer dans
  l'éditeur par l'auteur, puis ajouter leurs empreintes.
- **Tables, tabourets, tapis central** : absents de la géométrie validée
  (le tapis rouge de l'ancienne map n'y est pas) et du pré-chargement.
  Les trios de PNJ conservent leurs positions sur le sol nu ; les textes
  qui parlent de « table » sont à revalider visuellement.
- **Pièces Halcyon** : aucune placée (le pré-chargement ne contient que
  du Marché noir) — choix de l'auteur dans l'éditeur.
- **Ambiances en jeu** : les candidats gardent le même `AssetName`
  (`reverie_marche_noir`, installation d'une ambiance à la fois). Le
  branchement météo/zone (cartes par ambiance dans `meteo_reverie.lua`,
  index de zone, scripts par ambiance) reste à faire après validation.
- **Palette native** : crops RGBA 8×8 sans réduction supplémentaire —
  les maps validées sont le rendu réduit de l'auteur et les pièces sont
  des pixels existants (seule la teinte d'ambiance est appliquée, comme
  dans l'éditeur). Si le moteur exige une palette commune pour ces
  couches, l'appliquer au lot candidat avant installation.
- **Pièces guides** : les éléments de l'éditeur sont notés « bas et coins
  possiblement incomplets » par la note validée ; les empreintes
  ci-dessus en tiennent compte mais un contrôle visuel en jeu reste requis
  (notamment les stands qui mordent sur les bassins aux coins).
- `fix_marhtile_marche_noir.py --check` : échec préexistant décrit plus haut.

## Éditeur complet (replacement)

`editeur-complet/` (même dossier, voir `README_EDITEUR_COMPLET.md`) : l'éditeur
validé étendu aux 356 objets PMU Destiny, à l'ancien tapis central extrait de
l'ancien sol, et aux sprites des 13 PNJ (espèces réelles du `.rsground`,
collider affiché 16×16 / marchands 16×48), avec collisions des meubles
affichées/exportées et recherche dans la palette. À utiliser pour placer les
braseros et tout nouvel immobilier, puis réexporter
`placements_marche_noir.json` à réintégrer. Non testé en jeu.
