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
