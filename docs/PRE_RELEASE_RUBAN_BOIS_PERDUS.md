# Candidat pré-release — ruban et Bois Perdus 4+4

## Contenu demandé
- Ruban d’aura inspiré d’Explorateurs du Ciel : sept palettes, maintien continu, relâchement, sons et effets.
- Fond temporaire natif 320×240 V5 ; carte Dream et questionnaire préservés.
- Bois Perdus : quatre étages à l’aller et quatre au retour, ordre de générateurs inversé.
- Fleurs nocturnes, rivière, chemins et lucioles ; anciennes ruines et galets retirés du placement.
- Aucun des temples, torii ou gardiens proposés puis refusés n’est inclus.
- Sept leçons intégrales réparties sur quatre étages ; transitions de scénario et gestion des échecs conservées.

## Provenance et restauration
Le ruban est adapté des références EoS/Chunsoft, pas revendiqué comme création exclusive Destiny. Les sons sont des synthèses originales ; le fond V5 est procédural. La source d’étoile antérieure produite est conservée avec sa provenance pour traçabilité et n’est pas le ruban actif. Les fichiers V3 sont préservés.
La forêt dérive du DTEF MystifyingForest de PMDCollab/RawAsset, référence épinglée dans art/source/bois_perdus_fleurs_nocturnes. Les crédits existants ne sont pas modifiés.
Les anciens contrats de biome sont conservés dans tools/tests/historical/bois_perdus_ancien, remplacés par des contrôles exacts de pixels, d’animation et du parcours 4+4.
L’index Tile est réproduit par l’outil existant depuis toutes les banques ; aucun index local incomplet n’est publié.
Cette modification s’applique par commit descendant de la référence fbafed44ebd15afdb82a1278ae05f0b05073ad02, sans réécriture d’historique ni suppression des autres ressources.

## Vérifications locales de ce candidat
- 13 tests ruban : maintien, relâchement anticipé, clic droit, sept palettes, erreurs injectées, formats binaires, alpha et sons.
- 1641 cellules florales comparées pixel à pixel, 47 raccords par matière, phases 25/15 ticks.
- Contrats 4+4 : noms, escaliers, plages d’apparition et leçons.
- Tests Lua simulés des transitions et des leçons/statues.
- Validateur complet du quiz.
Ces tests locaux ne sont pas une exécution graphique de ce nouveau candidat. La capture native antérieure n’est pas une capture de cette nouvelle build.

## Publication
Déclencher Build Windows en mode build sur la branche de ce candidat. Une build lancée n’est pas une pré-release publiée : attendre son résultat et conserver les exigences de validation et de redistribution du workflow de publication existant. Aucun de ces verrous n’est désactivé.

## Sauvegardes
Reprendre hors donjon après sauvegarde de précaution. Ne pas charger une sauvegarde active dans les anciens étages 5 à 7, désormais supprimés du parcours.
