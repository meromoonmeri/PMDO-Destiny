# Pokémon Mystery Dungeon: Destiny 1.0.5 — Marché noir et couloir jouables en 4 ambiances, mobilier et PNJ, nuits éclairées, météo de Rêverie unifiée, cinématique et dialogues variantes du couloir

Mise à jour de contenu : **Marché noir** et **couloir souterrain** jouables en
jeu (4 ambiances), avec mobilier, PNJ et éclairages de nuit ; branchement
complet aux scènes et à la météo de Rêverie. La guilde d'intérieur reçoit ses
maps HD natives améliorées (voir § Guilde).

## Marché noir — nouvelle map intégrée en jeu

- Les 4 ambiances validées (jour, aube, crépuscule, nuit) sont désormais des
  **grounds jouables ordinaires** : `reverie_marche_noir_<ambiance>.rsground`
  déclarés dans la zone Rêverie, `AssetName` propre (stem) et `init.lua` par
  variante (`game/Data/Script/destiny/ground/reverie_marche_noir_<ambiance>/`).
  Plus aucune exemption dans `tools/validate.py` : les contrôles structurels
  s'appliquent intégralement.
- **Eau animée** conservée (5 frames, calque propre, même silhouette).
- **Mobilier intégré** depuis la disposition validée de l'éditeur complet
  8124 (`disposition_validee_8124.json` : stands, comptoirs, caisses, braseros,
  banques Réverie/PMU) — voir `placements_marche_noir_8124.json`.
- **Collisions intégrées** (`collisions_marche_noir_8124.json`), grille 84×56.

## Couloir souterrain

- Nouveau couloir reliant le Marché noir, en 4 ambiances
  (`reverie_couloir_<ambiance>.rsground`, scripts par variante).
- **Cinématique / cutscene du couloir** : portail ouvert/fermé, grille
  coulissante, gardes et lumière ; procédure documentée dans
  `docs/GUIDE_CUTSCENE_COULOIR.md` (mis à jour), scène dans
  `game/Data/Script/destiny/couloir_scene.lua`.
- **Dialogues variantes** par ambiance et par état du portail.

## PNJ et dispositions de nuit

- **PNJ** : marchands et candidats du Marché noir repositionnés sur la
  disposition validée (13 boîtes PNJ dans les collisions), directions et
  sprites PMDO ; script de scène synchronisé
  (`ground/reverie_marche_noir/init.lua`, variantes par ambiance).
- **7 plans de nuit** du Marché noir (`apercu_disposition_7_nuits`) :
  points lumineux, braseros et halos distribués par ambiance.
- **Météo de Rêverie unifiée** : `game/Data/Script/destiny/meteo_reverie.lua`,
  resynchronisation des variantes d'ambiance dans `souterrain_scene.lua`
  (le passage jour → nuit change de ground sans casser la scène).

## Système de missions façon Halcyon

- Façade missions de Rêverie branchée comme à Halcyon : shim hérité
  `Completer`/`NotifierRetour`, alias `Zone=Donjon`, cœur
  `missions_quotidiennes` (1.0.4), complété ici par le branchement des
  nouvelles cartes : `CarteMarcheNoir()` / `CarteCouloir()` et synchronisation
  `PassageAmbiance*` entre zone, scènes et grounds d'ambiance.

## Aperçus des maps (outils de création)

- **Éditeur 8123** (`version-validee-ambiances-vides`) : les 4 maps validées
  finales (vides, eau animée), layout conservé — source visuelle de
  l'intégration. Note de référence : `NOTE_VERSION_VALIDEE_FINALE.md`.
- **Éditeur complet 8124** : placement du mobilier, des PNJ et des plans de
  nuit sur les 4 ambiances ; exports `placements_marche_noir_8124.json`,
  `collisions_marche_noir_8124.json`, `disposition_validee_8124.json`.

## Guilde — nouvelles maps d'intérieur améliorées

- **En jeu (PMDO)** : les 15 salles `guilde_destiny_*` en HD natif (aucun
  redimensionnement, grille de cases native), plus la façade de la falaise en
  4 ambiances (`guilde_cliff_*`) et ses ombres/nuages ; objets et portes
  (`Guilde_Destiny_Porte_Salon_Ouverte/Fermée`, fenêtres par ambiance).
- **Côté web (livrables séparés, hors dépôt PMDO)** : éditeur guilde (port
  8135) et finale « Guild Final Version — HD native » mis à jour — verdure
  lierre alternée 01/02 par salle, **enroulement de la verdure sur les
  colonnes corrigé** (clip à la silhouette dans l'Accueil et les Missions),
  escaliers au jeu d'ombres cohérent (référence Accueil), halos de lumière
  lisses (plus de pointillés), alpha binaire net partout (feuillages, seuil,
  contours au matte), panneau « Cartes du projet » à fond bleu avec aperçus
  nets. Disposition du mobilier guilde conservée à l'identique.

## Validation

- Tests du Marché noir : `tools/tests/test_marche_noir.py` +
  `test_marche_noir_integration.py` (verts).
- `tools/validate.py` sans exemption d'ambiance : tous les grounds déclarés
  en zone, scripts et tuiles contrôlés.
- CI : Build Windows sur `publication/1.0.5` (branche miroir
  `destiny-avancement-beta`), puis release vérifiée `v1.0.5`.

## Limite connue

- La validation **gameplay en jeu** (parcours complet Marché noir → couloir →
  cinématique, PNJ et transitions d'ambiance) reste à confirmer par l'auteur
  en jeu réel ; la release 1.0.5 est lancée à sa demande explicite.
