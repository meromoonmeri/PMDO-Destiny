# Réseau souterrain v1 — tunnel simple sud → nord (candidat, NON testé en jeu)

## État GitHub
- Map éditeur complet 8124 poussée et vérifiée sur le distant :
  `wip/reverie-integration-kingambit-cafe` = `3c9d934`.
- Le candidat ci-dessous est commité dans le même lot de travail, dans un
  dossier neuf. Les grounds runtime (`game/Data/Ground/`) ne sont **pas**
  écrasés tant que le candidat n'est pas validé en jeu.

## Maps actuelles retrouvées (branche sœur, non modifiées)
`origin/fix/collisions-cartes-rive-marche` contient les grounds actuels,
absents de notre branche sparse. Rendus dans `bruts/` :
- `actuel_reverie_defile.png` : 672×224, couloir horizontal ouest→est.
- `actuel_reverie_lacets.png` : 320×480, chemin vertical en zigzag/lacets.

## Choix de conception (confirmés par l'utilisateur)
- **Un seul tunnel presque droit sud → nord**, pas de zigzag, pas de salle.
- **Silhouette irrégulière sur fond noir**, comme les maps actuelles.
- Au nord : la **grotte** (arche sombre + cristaux turquoise) = entrée de
  la salle du Marché noir. Texture rocheuse du **Marché noir**.

## Construction (`construire_tunnel_simple_v2.py`, échantillonnage strict)
Aucun décor IA pour le sol/roche. Pixels copiés 1:1 de
`version-validee-ambiances-vides/ambiances/reverie_marche_noir_jour.png` :
- sol : patchs (lignes 180–320, col. 200–340) + (250–390, 380–520), répétés en miroir ;
- bordure rocheuse : patch (0–140, 40–180), miroir ;
- intérieur de la grotte : patch sombre de la génération v4 ×0,5 ;
- cristaux : pixels turquoise réellement présents dans la v4, détournés
  par couleur et reposés aux pieds de l'arche.
Géométrie : 320×480 (40×60 cases, gabarit `.rsground` de l'actuel
`reverie_lacets`), couloir de 184–208 px de large, axe ±18 px maximum.

## Connexion au réseau (`souterrain_scene.lua`, rang 1)
- `Passage0` sud (128,456, 64×24) → retour au village (`reverie_centre`).
- `Passage1` au seuil de la grotte (146,104, 64×24) → `reverie_marche_noir`.
- Marqueur `entrance` (152,432, dir. nord) : arrivée depuis le sud.
- Marqueur `retour` (170,128, dir. sud) : arrivée depuis le Marché noir.
- `init.lua` candidat : `make(1,{})` (aucun PNJ défini pour ce tunnel).

## Vérifications
- BFS sud → seuil de la grotte : 42 cases, chemin libre vérifié.
- Rendu aller-retour par `tools/lib_tiles` sur les fichiers écrits :
  différence max 0 (le `.tile` reproduit la peinture au pixel près).
- 1504 tuiles uniques ; aperçu collisions : `tunnel_v2/apercu_collisions_tunnel_v2.png`.
- **Non testé en jeu.**

## Versions rejetées (conservées en trace dans `bruts/`, hors commit)
v1 mousse/racines/halos blancs ; v2 salle rectangulaire à ruban clair
(`defile_v1_REJETE_salle_rectangulaire/`) ; v3 îlot flottant à chemins
fuyants ; v4 tunnel plein cadre à ruban clair (réutilisée uniquement
comme source des pixels de bouche/cristaux).

## Point d'attention avant fusion
Le candidat porte l'asset `reverie_defile`, déjà présent sur la branche
sœur `fix/collisions-cartes-rive-marche` (forme horizontale actuelle).
Décider à la fusion s'il remplace le défilé actuel ou prend un autre nom.

## v4 — carte directement sur fond magenta (ardoise actuelle)
Sur demande : pas de sprite de grotte isolé ; la **map complète** est
générée sur magenta pur (hors tunnel = magenta), puis le magenta est
retiré (§3 `key()`) pour isoler le tunnel. La sortie nord n'est pas une
grotte en monticule : le chemin atteint la bordure haute et continue
vers le Marché noir. Aucun cristal.

- Brut : `bruts/carte_tunnel_magenta_brute.png` (848×1264, portrait),
  références lacets actuel + salle brute Marché noir.
- Détourage §3 exact -> `bruts/carte_tunnel_detouree_apercu.png` (sur noir).
- §5 classification sol/roche(bordure)/sombre ; §6 down_class 2×2 sans
  mélange (848×1264 -> 424×632) puis resize uniforme 384×576 ;
  palette commune (208 Marché noir + 48 sprite), sans dither.
- Fidélité indicative (§8) : sol 23,7 · roche 37,2 (seuil MD 35 :
  roche légèrement au-dessus, limite publiée).
- Connexions : Passage0 sud (160,552) -> village ; Passage1 nord
  (188,24) au seuil de sortie -> reverie_marche_noir ; marqueurs
  entrance (184,528, dir. nord) / retour (212,40, dir. sud).
- Vérifs : BFS sud→nord 67 cases ; rendu moteur diff max 0 ;
  2053 tuiles uniques. **Non testé en jeu.**
- Builder : `construire_carte_magenta_v4.py` ; candidat : `carte_v4/`.
- L'approche « grotte isolée sur magenta » (v3) est abandonnée.

## v5 — recommencée propre : droite régulière, chemin dégagé
Sur demande (« encore brouillon… défauts de dimension… des trucs qui
gâchent le chemin… recommence ») :
- Génération v6 (`bruts/carte_tunnel_magenta_brute_v6.png`) avec une
  planche **texture seule** en référence (sol + roche du Marché noir,
  sans forme à copier) : couloir **vertical droit, largeur constante,
  sol entièrement vide**, bandes rocheuses régulières parallèles,
  magenta pur dehors. (La génération v5 intermédiaire, en S avec
  racines, est rejetée et non commitée.)
- Même chaîne MD que v4 (key §3, classify §5, down_class §6, palette
  commune) + **régularisation de la silhouette** : centre et largeur
  lissés par rangée, largeur bridée à ±8 % de la médiane (intersection
  avec les pixels d'origine uniquement).
- Fidélité indicative : sol 10,4 · roche 17,8 — les deux sous le seuil 35.
- Connexions : Passage0 sud (160,552) ; Passage1 nord (160,16) sur
  l'ouverture sombre de sortie ; marqueurs entrance (184,528) /
  retour (184,32). BFS sud→nord 68 cases ; rendu moteur diff max 0 ;
  2880 tuiles uniques. **Non testé en jeu.**
- Builder : `construire_carte_magenta_v5.py` ; candidat : `carte_v5/`.

## v6 — bords fins en vue 3/4 PMD, entrée sud conservée
Sur demande : pas de profondeur de mur — en perspective 3/4 PMD, on ne
garde **que les bords** rocheux du couloir ; et l'**entrée sud reste
libre** jusqu'à la bordure basse de la map.
- Recomposition depuis la peinture v5 : sol (échantillon central du
  brut, répété en miroir) jusqu'à 14 px des bords latéraux, liseré
  rocheux de 14 px (échantillon de la bande rocheuse du brut) le long
  des deux côtés ; plus aucune bande de mur épaisse.
- La silhouette régulière v5 et l'entrée sud ouverte en bas sont
  conservées telles quelles ; le linteau rocheux + ouverture sombre de
  la sortie nord (24 px du haut) sont aussi conservés.
- Fidélité indicative : sol 4,4 · roche 10,9 (seuil MD 35).
- Connexions : Passage0 sud (160,552) ; Passage1 nord (160,24) ;
  marqueurs entrance (184,528) / retour (184,40). BFS sud→nord
  67 cases ; rendu moteur diff max 0 ; 1537 tuiles uniques.
  **Non testé en jeu.**
- Builder : `construire_carte_magenta_v6.py` ; candidat : `carte_v6/`.

## v7 — génération au prompt exact fourni, sol Marché noir, zéro relief aux entrées
- Brut `bruts/carte_tunnel_magenta_brute_v7.png` généré avec le prompt
  exact fourni par l'utilisateur (tunnel presque droit à courbe douce,
  magenta pur dehors, références lacets actuel + salle brute).
- Corrections appliquées à la construction :
  - **sans les petites pierres** : le sol est recomposé depuis le patch
    du vrai sol du Marché noir (salle brute jour, lignes 180–320 /
    cols 200–340), aucun caillou ni débris du brut ne subsiste ;
  - **même texture rocheuse** du Marché noir pour le liseré des bords
    (patch lignes 0–140 / cols 40–180), 14 px, pas de profondeur de mur ;
  - **aucun relief vers les entrées** : linteau nord et seuil sud
    supprimés, sol plat jusqu'aux bordures haute et basse ;
  - silhouette régularisée **étendue aux entrées** : largeur constante
    (±8 % de la médiane) jusqu'en bas, plus d'étranglement à l'entrée sud.
- Fidélité indicative : sol 0,9 · roche 22,7 (seuil MD 35).
- Connexions : Passage0 sud (160,552) ; Passage1 nord (172,0) ;
  marqueurs entrance (184,528) / retour (196,16). BFS sud→nord
  70 cases ; rendu moteur diff max 0 ; 1413 tuiles uniques.
  **Non testé en jeu.**
- Builder : `construire_carte_magenta_v7.py` ; candidat : `carte_v7/`.
