# Marché noir — VERSION VALIDÉE FINALE des maps (4 ambiances vides) + éditeur de placement

> **Note aux futurs agents qui travailleront sur le Marché noir : partez de ces fichiers.**
> Ce sont les maps de la salle principale **validées par l’auteur comme version finale** :
> layout conservé, sol refait dans la texture rocheuse de référence, 4 ambiances filtrées,
> magenta retiré (maps isolées sur transparent), eau animée.
> **Les maps livrées ici sont VIDES : aucun immobilier n’y est posé.**
> Le placement du mobilier se fait ensuite avec l’éditeur fourni (`editeur/`), qui exporte
> un JSON de coordonnées natives. Ne régénérez pas une nouvelle géométrie sans demande explicite.

Branche de dépôt : `wip/reverie-integration-kingambit-cafe` (PMDO-Destiny).
Génération : aperçu généré d’après la texture rocheuse de référence, le sprite d’eau et l’aperçu
du layout (fenêtre + eau), master dans `source/marche-noir-regeneree.png`, détourage magenta par
rapport de canaux avec désmélange de la frange, réduction uniforme à 672 × 448 px
(84 × 56 cases de 8 px). Script de post-traitement reproductible : `source/appliquer_ambiances_eau.py`
(chemins relatifs à adapter ; les paramètres des ambiances sont dans le dictionnaire `AMBIANCES`).

## Contenu

### `ambiances/` — les 4 maps validées (vides, sans immobilier)

Même géométrie et mêmes collisions pour les 4 fichiers, 672 × 448, fond transparent :

| Fichier | Ambiance | Filtre global | Vitre de la fenêtre nord |
|---|---|---|---|
| `reverie_marche_noir_jour.png` | Jour | blanc lumineux neutre | blanche |
| `reverie_marche_noir_aube.png` | Aube | rose doré léger | rose clair |
| `reverie_marche_noir_crepuscule.png` | Crépuscule | orange | orange |
| `reverie_marche_noir_nuit.png` | Nuit | bleu nuit assombri | bleu nuit |

Versions animées (eau) des 4 ambiances : `reverie_marche_noir_<ambiance>_eau-animee.png`
(APNG, 5 images × 180 ms, boucle). Animation dans la silhouette d’origine des chutes et bassins :
balancement descendant de la chute, tourbillon/ondulation du bassin, écume.
Calque eau seul (transparent hors eau) : `calque_eau_anime.png`, pour animer dans le moteur.
Planche de contrôle des 4 ambiances sur damier : `comparaison_4_ambiances.png`.

Layout conservé par rapport à l’aperçu de référence : fenêtre ronde en pierre au nord-centre,
2 chutes d’eau avec bassins au nord, passage ouest, entrée sud au centre.
Sol **sans petits cailloux** : grands aplats fondus de terre/roche tassée, tons chauds de la
texture rocheuse de référence. Roche en formations brunes/ocre, bords sombres et nets,
aucune frange claire résiduelle.

### `editeur/` — aperçu éditeur pour placer l’immobilier

`editeur/index.html` (+ `assets/`, `catalogue.json`, `README.md` dans le dossier) :
on y place le mobilier à la souris sur les 4 ambiances (magnétisme grille 8 px, glisser-déplacer,
retourner, dupliquer, ordre de rendu). Lancement : servir le dossier en HTTP
(`python3 -m http.server 8123 --bind 0.0.0.0`) — aucun token ni service externe n’est requis.

Mobilier récupérable dans l’éditeur :

- **Marché noir (16 pièces)** : éléments détourés existants du dépôt
  (`artwork/reverie-marche-noir/elements/` : stands, comptoirs et caisses Ectoplasma/Corboss/Mimiqui,
  4 braseros). Le layout d’origine (`elements/positions.json`) est pré-chargé dans l’éditeur.
  ⚠️ Ces éléments sont des guides : leurs bas et coins peuvent être incomplets.
- **Halcyon (20 pièces)** : banques natives du Café Métano
  (`Metano_Town_Cafe_Objects` et `_Objects_Over`, Halcyon commit `da6c2130…`, via
  `projet-creation-pmdo`) découpées par composantes connexes, pixels natifs inchangés :
  tables rondes, comptoir long, étagère à bocaux, tonneaux, plantes, tapis, panneau, caisses.
  Les banques Under/Fringe ne sont pas incluses. Styles plus clairs que la roche sombre : à doser.

Exports de l’éditeur :

- `placements_marche_noir.json` : coordonnées natives (coin haut-gauche, px sur 672 × 448,
  grille 8 px), taille, retournement, ordre `z`, fichier et section de chaque meuble.
  **C’est ce JSON qui sert de source pour l’intégration runtime.**
- `marche_noir_<ambiance>_meuble.png` : composition 672 × 448 (teinte des meubles approximée).

Les placements sont autosauvegardés dans le navigateur de l’auteur (localStorage) :
si un placement auteur existe, c’est le JSON exporté qu’il faudra lui demander.

## Ce qui n’est volontairement PAS fait ici

- **Aucun immobilier intégré au runtime** : les maps ci-dessus sont vides ; les grounds PMDO
  existants (`game/Data/Ground/reverie_marche_noir_*.rsground`) ne sont **pas remplacés** par ce commit.
- Collisions des objets à générer depuis le JSON d’export de l’éditeur, au moment de l’intégration.
- Trajets de la cinématique (`destiny/chemin.lua`) à recalculer sur la grille finale et arrêts
  bloqués/superposés à corriger ; accessibilité des PNJ à revérifier.
- Noms des PNJ, passages et scripts existants : inchangés, à conserver.
- Réduction de palette native PMDO (méthode projet-création) : à appliquer à l’intégration si le
  moteur l’exige pour les nouvelles couches.
- **Non testé en jeu** à ce stade.

## Recommandation pour la reprise

1. Placer le mobilier dans `editeur/` sur l’ambiance voulue, exporter le JSON.
2. Intégrer : déposer les meubles comme objets indépendants (avec collisions), garder les
   4 géométries d’ambiance strictement identiques, brancher l’eau animée (APNG ou calque moteur).
3. Recalculer les trajets de cinématique, vérifier que chaque PNJ reste joignable pour lui parler,
   lancer les tests sans les affaiblir, et tester en jeu.
