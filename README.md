# Pokémon Mystery Dungeon: Destiny

## Auteur et lecture des fichiers

**Destiny est un projet de Kaori**, qui déclare son travail créatif comme une création humaine. Les crédits du moteur et des ressources tierces restent distincts et sont conservés dans [CREDITS.md](CREDITS.md).

Les mentions « généré », les scripts de conversion et les comptes d’exécution ne suffisent pas à attribuer les idées ou les contenus à une IA. La [notice auteur et lecture technique](docs/AUTEUR_ET_LECTURE_TECHNIQUE.md) explique les points d’entrée des cinématiques, les données sources et les sorties produites par programme, sans effacer l’assistance ou les apports tiers effectivement documentés.


Base autonome du fangame **Pokémon Mystery Dungeon: Destiny**, construite avec le moteur open source **PMDO 0.8.13**, fusionné avec les adaptations Destiny. Le numéro du moteur est distinct de celui du jeu.

Ce dépôt est volontairement **sans Git LFS, sans sous-module et sans lien symbolique**. Le moteur, les ressources de base et le mod Destiny sont de vrais fichiers présents dans le dépôt.

> **Branche `destiny-unifiee`** : Quest unique rassemblant tout le travail existant (scénario,
> cinématique Pichu × Team Dazzling, falaises nord centre, paquets d'atelier, archives des anciennes
> versions, `WaterfallVillageCapital` de town02). État des lieux, provenance de chaque carte,
> correctifs et fichiers introuvables : [`docs/UNIFICATION_DESTINY.md`](docs/UNIFICATION_DESTINY.md).
> `game/Data/Ground/WaterfallVillageCapital.rsground` (305 Mo > limite GitHub, budget LFS du compte
> épuisé) est livrée compressée dans `payload/` : lancer `python3 tools/unpack_payload.py` après le
> clone (fait automatiquement par `tools/validate.py` et `tools/build_windows.py`). Le même script
> régénère `game/Content/Tile/index.idx` : cet index dépasse lui aussi 100 Mio, mais il est entièrement
> dérivé des en-têtes des planches `.tile` versionnées et reste donc ignoré par Git.
> Phase 2 (planches des cartes falaises restaurées à l'identique) et phase 3 (les 33 cartes « générées »
> de l'atelier `projet-creation-pmdo` reconstruites par leurs `build.py` et intégrées : 28 identiques à
> l'inventaire, 5 reconstructions déclarées) : §11 et §12 du même rapport ; `tools/build_tile_index.py`
> regénère l'index après tout ajout ou toute modification de planche.

## Jouer sous Windows

1. Télécharger `PMDO-Destiny-Windows-x64.zip` dans la section Releases.
2. Extraire tout le ZIP dans un dossier accessible en écriture.
3. Double-cliquer sur **`JOUER_A_DESTINY.bat`**.

PMDO fusionne la quest pendant la construction : le lanceur démarre simplement `Destiny.exe`. Il n'est pas nécessaire d'installer PMDO séparément, de choisir une quest ou de conserver un dossier `MODS`.

Si le son grésille, essayer `JOUER_A_DESTINY_WASAPI.bat`.

## Notes de mise à jour

- [Atelier Destiny — atlas Grand Large, guilde PMU, cinématiques et sources](docs/atelier-destiny/README.md)
- [Réverie Town — bilan illustré des retouches de la ville](docs/atelier-destiny/Bilan-Reverie/Bilan_REVERIE_TOWN.md)
- [Réverie — icônes Méga et baies](docs/ICONES_OBJETS_REVERIE.md)
- [Dojo Kingambit — wooshes PMD, cyclones et Méga](docs/KINGAMBIT_MISE_A_JOUR.md)

- [0.7.4 — Bilans d’expédition, Réverie, comptoirs et Guilde](docs/REVERIE_074.md)
- [0.7.3 — Fosse Cascade et arène de Kabutops](docs/REVERIE_073.md)

## Contenu actuel

- écran-titre animé Destiny : mer et ciel JOUR/NUIT selon l'heure (24 poses), blason Œuf Ailé animé à l'ouverture du menu — voir [`docs/MENU_TITRE.md`](docs/MENU_TITRE.md) ;
- moteur PMDO compilable et inclu dans `engine/` ;
- données et ressources PMDO dans `base/` ;
- quest autonome `destiny` dans `game/`, fusionnée au moteur dans le ZIP ;
- sélection du héros proposée par PMDO ;
- première map technique `destiny_hub`, avec son script et sa zone indexée.

Il s'agit d'un socle de développement jouable, pas encore d'une histoire complète.

## Organisation

| Dossier | Rôle |
|---|---|
| `engine/` | PMDC, RogueEssence et leurs dépendances source matérialisées |
| `base/` | Données et ressources runtime PMDO nécessaires au moteur |
| `game/Content/` | Images et ressources propres à Destiny |
| `game/Data/Ground/` | Maps fixes ouvrables dans l'éditeur |
| `game/Data/Map/` | Futures maps de donjons |
| `game/Data/Zone/` | Zones, donjons et index |
| `game/Data/Script/destiny/` | Scripts Destiny séparés par namespace |
| `game/Strings/` | Traductions et titre du jeu |
| `art/` | Illustrations sources, dont l'écran-titre |
| `tools/` | Validation et construction du ZIP Windows |
| `docs/` | Architecture, provenance et crédits |

## Compiler le ZIP Windows

Prérequis : **.NET SDK 8**, **Python 3** et **Pillow**.

```bash
python -m pip install Pillow
python tools/validate.py
python tools/build_windows.py
```

Sous Windows, il est aussi possible de double-cliquer sur `build_windows.bat`.

Résultats :

- `build/windows/` : dossier du jeu autonome ;
- `dist/PMDO-Destiny-Windows-x64.zip` : archive prête à distribuer.

Les sorties compilées ne sont pas suivies par Git. Une action GitHub manuelle permet aussi de produire le ZIP.

## Vérifier le dépôt

```bash
python tools/validate.py
```

Les résultats du contrôle structurel, de la construction Windows et du parcours runtime jusqu'à la sauvegarde sont consignés dans [`docs/VALIDATION.md`](docs/VALIDATION.md).

Le contrôle vérifie notamment :

- absence de pointeurs Git LFS et de règles `filter=lfs` ;
- absence de sous-modules et de liens symboliques ;
- absence de fichiers dépassant la limite GitHub de 100 Mio ;
- cohérence de la map, de la zone, de l'index et des paramètres de départ ;
- dimensions de l'écran-titre interne PMDO.

## Maps importées de l'atelier guilde-treehouse-pmd

Le 26 octobre 2026, les créations de l'atelier
[`guilde-treehouse-pmd`](https://github.com/meromoonmeri/guilde-treehouse-pmd)
ont été importées (228 cartes au sol + 1 carte de donjon, 1 023 banques de
tuiles, 102 fonds/objets), après audit de provenance et déduplication par
lieu (dernière version de chaque lieu). Elles sont rangées dans trois zones
dédiées — `cotes_metano`, `ateliers_donjons`, `reverie` — en plus de
`destiny_hub`, avec des scripts squelettes ; les raccordements, collisions et
cinématiques viendront ensuite. Rapport complet :
[`docs/IMPORT_GUILDE_TREEHOUSE.md`](docs/IMPORT_GUILDE_TREEHOUSE.md) ;
provenance et crédits : [`CREDITS.md`](CREDITS.md) ; état du projet :
[`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md).

## Moteur et statut

- Moteur : PMDO / PMDC / RogueEssence.
- Notices du moteur : `licenses/` et `base/Licenses/`.

Destiny est un fangame non officiel et non commercial. Pokémon et Pokémon Mystery Dungeon appartiennent à leurs ayants droit respectifs.

## Validation et provenance — candidat de mise à jour

- [Résultats et limites de la migration PMDO 0.8.13](docs/VALIDATION_PMDO_0813.md).
- [Origine humaine, assistance, ressources tierces et niveau de preuve](docs/PREUVES_ORIGINE_HUMAINE.md).
- Suite automatisée complète : `python -m pip install -r tools/requirements-validation.txt`, puis `python tools/run_full_validation.py`. Les résultats ne remplacent pas une partie complète ni la vérification des autorisations de redistribution.
- Aucun fichier, crédit ou fonction n’a été retiré pour fabriquer une apparence de création intégralement humaine.
