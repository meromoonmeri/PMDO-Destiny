# Éditeur complet — Marché noir (mobilier + PMU + Pokémon)

Extension de l'éditeur de placement validé
(`version-validee-ambiances-vides/editeur/`, **inchangé**), construite par
`construire_editeur_complet.py` depuis ce même dossier-source. Ouvrir
`index.html` via un serveur statique local (ex. `python3 -m http.server`),
sur la map validée 672 × 448 (grille 8 px, 4 ambiances).

## Catalogue (1158 pièces plaçables)

| Section | Pièces | Source |
|---|---|---|
| Marché noir — PMDO Destiny 0.9.9 | 26 | `assets/mobilier/marche-noir/` (copiés de l'éditeur validé) + 4 braseros complets produits (socle assorti, ombre, lumière) + 4 braseros animés à flamme de base + leur bassin de lumière (voir ci-dessous) |
| Réverie — Café Métano | 20 | `assets/mobilier/reverie/` (copiés) |
| Réverie — Café Métano (Under/Fringe) | 7 | Banques `Town_Town_Cafe_Objects_Under/Fringe.png` du dossier source Réverie, segmentées et dédupliquées (cache `assets/sources-reverie/`) |
| Réverie — Réverie Town (banques Destiny) | 386 | Tous les objets des banques `Reverie_Town_*Objects*` / `Reverie_Cafe_*` / maisons `*_Home_Objects` de `game/Content/Tile/`, extraits par segmentation comme le dojo de Ledian (Under = sol, Over/Fringe/Rideau = premier plan) |
| Marché noir — ancien sol (extrait) | 1 | Ancien tapis central ovale à tête de mort + ses 2 tables et 6 tabourets, extrait du calque Sol de l'ancien ground `reverie_marche_noir.rsground` (une seule pièce, 257 × 126, sans collision) |
| Marché noir — tapis assortis aux stands | 3 | Recolorisations simples du tapis vert 96×40 Réverie (`reverie_town_06`, taille native) aux couleurs des stands (voir ci-dessous) |
| Dojo de Ledian — objets des banques | 20 | Objets extraits des banques de tuiles `Ledian_Dojo_*.tile` par segmentation (voir ci-dessous) |
| PMU — Guilde nommé (Imm_pmu) | 33 | Objets décoratifs nommés de l'atelier Guilde |
| PMU — Mobilier (Mob) | 128 | Banques PMU Destiny (sources originales) |
| PMU — Comptoirs (Cpt) | 41 | Banques PMU Destiny |
| PMU — Décoratifs A (DecA) | 80 | Banques PMU Destiny |
| PMU — Décoratifs B (DecB) | 62 | Banques PMU Destiny |
| PMU — Variantes Destiny | 10 | Variantes nommées de la Guilde Destiny (trône, orgue, comptoirs de services…) |
| PMU — Autres objets .dir | 2 | Objets Guilde isolés |
| Reverie Town — décorations des grounds | 20 | Objets `.dir` réellement référencés par les `Decorations` des grounds de la ville (voir section dédiée) |
| Destiny — mobilier Guilde (hors PMU) | 196 | Autres `.dir` `Guilde_*` de `game/Content/Object/` |
| Destiny — objets Quiz | 44 | `.dir` `Quiz_*` (auras, étoiles, rubans…) |
| Destiny — effets et décors animés (.dir) | 65 | Reste des `.dir` Destiny (lumières DN1, Étang, Anima, Diary, feu de camp…) |
| Pokémon — PNJ du Marché noir | 12 espèces | Sprites de face des PNJ du marché (voir ci-dessous) |

Les 356 pièces PMU sont les **objets indépendants** du dépôt
(`game/Content/Object/Guilde_PMU_*.dir` et `Guilde_Imm_pmu_*.dir`), décodés en
PNG détourés (recadrés au contenu, désignation prémultipliée inversée) — ce ne
sont **pas** les feuilles de tuiles 8 px des banques `.tile`. Les noms affichés
viennent du manifeste de la banque PMU Destiny, de
`Inventaire-sources-PMU.json` (noms atelier FR) et de `Modeles.txt`
(étiquettes des gabarits Mob/Cpt/DecA/DecB).

## Reverie Town et autres objets Destiny

Les grounds de Réverie Town faits maison (carrefour, auberge, poste, maisons,
pont, rive, lacets…) ne référencent **aucun** objet `.dir` : tout leur décor
est cuit dans les banques de tuiles `Destiny_Reverie_*.tile`. Les seuls objets
`.dir` réellement utilisés par la ville sont des **décorations animées**
(`Decorations`/`AnimIndex` des grounds), relevées exhaustivement par le
constructeur :

- **Capitale** (`payload/WaterfallVillageCapital.rsground.gz`, la carte
  Waterfall Village native intégrée) : `Flowers_Town_1`, `Flowers_Tropical_1`,
  `Flowers_Tropical_2` (de `base/Content/Object/`) et `Grassy_Bag`
  (de `game/Content/Object/`).
- **Route des falaises** (`cliffdaytest` × 4 ambiances) : les ciels/nuages
  `CLIFF_*` de `game/Content/BG/` (16 pièces ; `CLIFF_PICHU_NUIT_ASTRES` est
  **entièrement transparent à la source** — aucun pixel, donc aucune pièce).

Ces 20 décorations sont plaçables sans collision (ce sont des overlays de
sol/ciel). Les ~170 autres `.dir` de `game/Content/BG/` (ciels de la Guilde,
du promontoire, DN1, écrans Kingambit…) servent à d'autres cartes et ne sont
**pas** inclus ici ; ils peuvent l'être sur demande.

Le constructeur ajoute aussi **tous les autres `.dir` de
`game/Content/Object/`** hors banques PMU (305 pièces, sections « Destiny —
mobilier Guilde (hors PMU) », « Destiny — objets Quiz », « Destiny — effets
et décors animés (.dir) »). Les planches multi-frames (98 objets animés :
lumières DN1, auras Quiz, ombres de falaises…) sont réduites à leur **1ʳᵉ
frame**. Les effets (lumière, glow, ondes, rayons, ombres, auras, ciels,
nuages…) et les décors muraux (fenêtres, tentures…) sont sans collision ;
les autres pièces ont une bande basse proposée comme les PMU.

### Dojo de Ledian — objets extraits des banques de tuiles (20)

Le dojo de Ledian n'a **aucun `.dir`** : ses objets sont dessinés directement
dans les banques de tuiles `game/Content/Tile/Ledian_Dojo_{Objects,Objects_Over,Objects_Under,Animated}.tile`,
utilisées par le ground `game/Data/Ground/ledian_dojo.rsground`. Les objets
sont donc extraits en reconstruisant la planche de la 1re frame de chaque
banque, puis en segmentant les composantes connexes (alpha > 0 dilaté de
1 px), en dédupliquant au pixel exact et en écartant les éclats (étincelles
des braseros, < 100 px dilatés). Catalogue :

- **Banque Objects (10 pièces, mode `objet`, collision basse par défaut)** :
  piliers latéraux (32×59), coffre à provisions avec baies (37×35), rochers,
  mousses, grelots dorés, bûches (23×31), caillou — et le **tapis rouge plat
  (56×40)** posé au sol, détecté et classé `mode: sol` (calque `sol`, sans
  collision) plutôt que bloc.
- **Banque Objects_Over (3 pièces, mode `panneau`, calque `premier_plan`)** :
  **l'échelle en bambou (24×120)** — entité complète de la banque (la seule
  copie partielle connue, 24×72, est dans
  `experiments/reverie-etudes-0.4.12/reseau-ledian-calques.zip`,
  `materiaux/echelle_native.png`), une mousse (16×14) et un caillou (10×9).
  Sans collision (objet décoratif en hauteur).
- **Banque Objects_Under (3 pièces uniques, mode `sol`)** : rochers et
  mousses très plats posés sous les personnages (29×45, 16×13, 13×11).
- **Banque Animated (4 pièces, mode `overlay`, calque `premier_plan`)** :
  les 4 braseros entiers de la 1re frame (29-32 px de large, 45-57 px de
  haut), état cadre 0 figé — les étincelles détachées (< 100 px) écartées.

Toutes les pièces portent en provenance la banque d'origine et le ground
`ledian_dojo.rsground` dans leur champ `note`. Attention : ces objets sont
des extractions de banques de tuiles, pas des `.dir` natifs — leurs
tailles sont celles des planches reconstruites (pixels natifs de la banque).

### Tapis assortis aux stands

Le **tapis vert 96 × 40** (Réverie, `reverie_town_06`) existe en
**3 recolorisations** aux couleurs dominantes des stands — violet Ectoplasma,
bleu Corboss, doré Mimikyu — par simple rotation de teinte à taille native
(même image, aucun élargissement ; le motif et la frange sont préservés).
Poser la variante assortie devant le stand correspondant ; le tapis vert
d'origine reste au catalogue (section Réverie). Sans collision
(`mode: "sol"`), donc toujours sous les meubles via les calques logiques.

### Dojo Kingambit — portail et source animés (2)

L'animation d'eau du dojo se trouve dans le ground
`game/Data/Ground/dojo_kingambit_sanctuaire.rsground` (couche « Portail et
source », banque `Destiny_dojo_kingambit_sanctuaire.tile`) : les clusters de
cellules multi-frames (5 frames, `FrameLength` 9 ticks = 150 ms) sont rendus
frame par frame et assemblés en **APNG** — l'éditeur les affiche en `<img>`,
l'animation est donc native (aperçu, palette, pose) et les variantes
d'ambiance sont teintées frame par frame.

- **Source d'eau du dojo Kingambit (animée, 48 × 88)** : le bec en bambou
  versant un filet d'eau ondulant dans un bassin de roche — les 5 frames
  attendues (ondulation du filet).
- **Portail du dojo Kingambit (animé, 72 × 96)** : la colonne lumineuse
  verte de la même couche.

Mode `overlay` (calque `premier_plan`), sans collision.


### Réverie complet — Réverie Town, Café Under/Fringe (393 pièces)

En plus des 20 pièces du Café Métano de l'éditeur validé, la liste inclut
maintenant **tous les objets Réverie Town / Réverie** plaçables pour les
comptoirs et le mobilier :

- **Café Métano (Under/Fringe)** : les banques `Town_Town_Cafe_Objects_Under.png`
  (dessus de table, calque `sol` — 6 variantes dédupliquées) et
  `Town_Town_Cafe_Objects_Fringe.png` (frange de toit, `premier_plan` —
  1 pièce) du dossier source Réverie (`cafe_multietage_v1/references/`,
  dépôt projet-creation-pmdo ; caches commitées dans
  `assets/sources-reverie/`, repli téléchargement public sans token).
- **Réverie Town (banques Destiny)** : les objets cuits dans les banques
  `.tile` converties de Destiny (`Reverie_Town_Objects`,
  `_Objects_Under`, `_Objects_Over`, `_Fringe`, `Reverie_Cafe_Inn_Objects`,
  `Reverie_Cafe_Dojo`, `Reverie_Cafe_Kiosque`, `Reverie_Cafe_Qulbuto_Stand`,
  `Reverie_Cafe_Rideau` et les six maisons `Reverie_Town_*_Home_Objects`),
  extraits par segmentation en composantes connexes + déduplication au pixel
  (même méthode que le dojo de Ledian) : **386 pièces uniques**. Under est
  en calque `sol`, Over/Fringe/Rideau en `premier_plan`, le reste en objets
  avec collision au sol proposée. Sont exclus : les sols (`Base`/`Floor`),
  les planches complètes non découpables (`Reverie_Town_Cafe`,
  `Reverie_Cafe_Salle/Accueil/Etage` : une seule composante = la feuille
  entière) et `Reverie_Town_Cafe_Objects`, doublon en tuiles des 20 pièces
  nommées du Café Métano déjà au catalogue.

### Braseros complets — socle assorti au sol, ombre Ledian, lumière 0.9.8 (4)

Les 4 braseros nus du catalogue gagnent une version
`brasero_<haut|bas>_<gauche|droit>_complet` (~103 × 76 px) où sont cuits,
dans la pièce unique (sprite par-dessus) :

- la **lueur chaude de la v0.9.8** (`tools/refine_marche_noir_braseros.py` :
  aplats de 4 px, anneaux alpha 27/20/13/7 autour du pied central, hors
  empreinte du sprite) et l'adoucissement des hautes lumières de flamme ;
- le **socle de pierre recoloré assorti au sol** : les facettes de la 0.9.8
  étaient gris foncé ; elles sont ici dérivées de la teinte médiane du sable
  de la map validée (échantillonnée aux facteurs 0,57–0,90) ;
- les **ombres de contact courtes sous chaque pied**, façon dojo de Ledian
  (le trépied repose sur un support, pas sur une ombre isolée) + ombre de pose.

**Braseros animés — flamme de base qui bouge + lumière de la map de référence** :
`brasero_…_skytemple` (ids historiques conservés) — bol et tripode d'origine
de l'éditeur validé, **flamme animée des braseros de base** : les 4 poses
**échantillonnées aux pixels natifs dans les APNG runtime de la v0.9.8**
(cache `assets/sources-098/`, nuit/crépuscule extraits par différence au fond
statique avec filtrage des pixels mélangés aux bords ; jour/aube dérivés par
gains inverses), nettoyées de leurs étincelles détachées (composantes de
4 à 24 px loin du corps de flamme) puis GIF **boucle aller-retour 6 poses
× 150 ms** (tri par aire croissante puis retour, désynchronisée par
brasero, `disposal=2` par pose) — l'ancien ordre 4 × 50 ms gonflait en
continu puis repartait brutalement à chaque boucle de 200 ms, avec des
étincelles qui sautaient de position : impression d'animation collée sur
le bol statique. **Aucun socle** : le tripode pose à même le sol (minuscules ombres sous
les pointes des pieds) — seules les dalles, pièce séparée, restent dessous.

La **lumière est une pièce séparée** `lumiere_brasero_skytemple`
(150 × 84) : **même rendu que sur la map de référence (`image-5.png`)** —
profil **mesuré** sur cette map (gain du sol autour des braseros : pic
d'alpha écran ~0,27 au centre, épaules 0,25 à r=0,5 / 0,17 à r=0,7 / 0,085 à
r=0,9, extinction vers r=1,4 sur ellipse 54 × 30 ; couleur ~(255,185,105)
en fondu écran) — très loin de l'ancien bassin EoS (pic 125) jugé trop fort
et rejeté. Intensité par ambiance (jour 0,38 → nuit 1,0), **lumière stable** dans l'aperçu éditeur (aucune pulsation CSS : l'ancien
frémissement .6s à paliers, désynchronisé de la flamme, rendait le bassin
« collé » par-dessus le sol). **Tout brasero posé reçoit automatiquement sa lumière** : à chaque
chargement, l'éditeur ajoute/recentre le bassin sur chaque brasero du
layout enregistré dans le navigateur (migration `migrateLights`, qui
réaligne aussi les braseros des layouts EoS/0.9.8 de 16 px), et chaque
nouvelle pose/duplication d'un brasero ajoute aussitôt son bassin — les
braseros de la map émettent donc toujours leur lumière (déplacer le
brasero et son bassin ensemble). La **silhouette du brasero et de la
grande flamme de base est masquée** dans le bassin (tripode sombre,
flamme vive non lavée), et le cœur jaune/blanc de l'ancienne flamme du
sprite est entièrement retiré (seuil R>180). À placer centrée sur le
brasero ; pré-placée avec chaque brasero dans le layout.

Ce sont ces variantes **animées à flamme de base** qui sont **pré-placées**
dans le layout aux places de la 0.9.8 (centres x 260/414 en haut, 266/412
en bas) ; les braseros statiques (nus ou complets) restent au catalogue mais sont **retirés des layouts enregistrés au chargement** : seuls les braseros animés restent placés sur la map. Ils se
déplacent, se retournent et se dupliquent comme n'importe quelle pièce.
Aperçus : `apercu_braseros_base_{jour,crepuscule,nuit}.png` (+ zooms),
`apercu_lumiere_reference_map.gif` (nuit, flammes animées — artefact d'aperçu figé à l'ancienne cadence 50 ms, non réproduit).

### Dalles de pierre sous les braseros — assorties au sol + jaune (47 × 33)

L'**anneau de petites dalles de pierre** 47 × 33 des banques Réverie Town
(`town_objects_under_25`, calque sol, et son doublon exact
`town_objects_38`, banque Objects) — celui placé sous les braseros dans
l'éditeur 8124 — est **recoloré assorti au sol** : les deux seuls plats de
la pièce (dessus (200,168,136), bord (192,152,96)) deviennent des dérivés
de la médiane du sable de la map validée (×1,38 dessus, ×1,02 bord, même
méthode que le socle des braseros complets). **Ids inchangés** : les
anneaux déjà placés dans le navigateur se recolorent tout seuls au
rechargement, sans toucher au layout sauvegardé côté navigateur.

La **même pièce en jaune** (`dalle_pierre_jaune`, dessus (238,204,92),
bord (198,160,58)) est ajoutée au catalogue (section Marché noir, calque
sol, sans collision) pour placer des anneaux jaunes.

Les 4 anneaux assortis sont **pré-placés en calque sol sous les braseros**
du layout par défaut (centrés sur le pied central : x 237/391 en haut,
243/389 en bas ; y 155/320), avec leur bassin de lumière par-dessus —
layout pré-chargé : **37 objets**.

### Disposition validée 8124 — sauvegarde serveur

La map validée est celle servie sur le **port 8124** (`index.html` +
`catalogue.json` de ce dossier). Le layout par défaut figé est aussi
sauvegardé dans `disposition_validee_8124.json`. Pour figer la disposition
**exacte vue dans le navigateur** (le layout du navigateur vit en
`localStorage`, inaccessible depuis le serveur) : bouton
**« Sauvegarder la disposition (serveur 8124) »** — l'éditeur POSTe son
JSON d'export sur `api/disposition` et le serveur (`servir_editeur_8124.py`,
qui remplace `python3 -m http.server 8124`) l'écrit tel quel dans
`disposition_validee_8124.json`. Repli sans le serveur dédié : bouton
« Exporter JSON » puis joindre `placements_marche_noir.json`.

## Échelle des pièces (cohérence avec la map)

Toutes les pièces sont en **pixels natifs** du jeu, sauf celles dont la
surface dépassait celle d'un stand du marché (123 × 85 px ≈ 10 455 px, la
référence d'échelle de la map) : elles sont réduites par **×0,5 répétés au
plus proche voisin** (pixels nets) jusqu'à ≤ 11 000 px de surface, et leur
taille native est conservée dans le champ `note` du catalogue. Pour les
banques PMU, il s'agit des 10 « coins de pièce » (vignettes multi-objets :
rideaux de scène, intérieur complet, coin de chambre…) :

| Pièce | Native | Réduite |
|---|---|---|
| Mob_084 (rideaux de scène) | 194 × 94 | 97 × 47 |
| Mob_102 (coin de chambre et bureau) | 190 × 73 | 95 × 37 |
| Cpt_163 (banque de pierres) | 194 × 67 | 97 × 34 |
| Mob_046 (comptoirs bas et vaisselle) | 130 × 141 | 65 × 70 |
| Cpt_152 (bac de verdure et pièces de sol) | 122 × 131 | 61 × 66 |
| DecA_239 (coin de repas et banquettes) | 102 × 124 | 51 × 62 |
| Cpt_155 (mur de briques sur soubassement) | 98 × 123 | 49 × 62 |
| Cpt_139 (comptoir à antennes et frise) | 106 × 110 | 53 × 55 |
| Mob_022 (étal de literie et denrées) | 162 × 85 | 81 × 42 |
| DecB_251 (perchoir en bois doré) | 128 × 98 | 64 × 49 |

L'ancien tapis central (257 × 126) est conservé à sa **taille native** : c'est
un tapis de sol extrait de l'ancien ground de cette même map, et ses tables
internes (~50 px) sont déjà à l'échelle des autres tables. La table de banquet
PMU (163 × 45) reste native aussi : longue mais basse, c'est du mobilier.

## Calques logiques (ordre d'empilement)

L'ordre d'affichage ne suit plus l'ordre de pose mais des **calques
logiques**, pour qu'un tapis posé en dernier ne passe jamais devant un stand :

- **Calque `sol`** (sous tout) : tapis et paillassons (champ `mode: "sol"` ou
  nom), et les fonds de `game/Content/BG/` (ciels/nuages des falaises).
- **Calque `objets`** (défaut) : meubles, Pokémon et décorations de sol,
  **triés par profondeur** — l'objet dont le bas est le plus bas à l'écran
  passe devant (un marchand reste ainsi derrière son comptoir, placé plus
  haut).
- **Calque `premier_plan`** (au-dessus) : bandeaux Réverie « over » et
  effets/lumières (`mode: "overlay"`).

Les boutons **Calque ↑ / Calque ↓** forcent le calque d'un objet (sauvegardé
en `extra.layer` ; revenir au calque automatique restaure le défaut). Le PNG
exporté suit le même ordre, et le JSON exporté contient le champ **`layer`**
(`sol`/`objets`/`premier_plan`) par objet, dans l'ordre de dessin.

## Eau animée, teintes d'ambiance, pose par-dessus

- **Eau = calque séparé, animation native de l'ancienne map** : avant tout
  placement, l'eau statique des maps validées est **retirée du fond via un
  masque** (bleu franc **dilaté de 3 px** — il emporte aussi contours
  sombres et reflets — comblé par diffusion des pixels de roche voisins :
  `assets/maps/reverie_marche_noir_<ambiance>_sans-eau.png`, 0 px bleu
  résiduel dans le masque, vérifié ×4 ambiances). L'animation des bassins
  est ensuite celle du **calque Eau natif de l'ancienne map du Marché noir**
  (ground `reverie_marche_noir`, banque `Destiny_reverie_marche_noir` :
  **5 frames × 150 ms**, rendu cellule par cellule comme le moteur, aucun
  rééchantillonnage). Vérifié par hash : ces frames sont **identiques au
  pixel près entre les tags v0.9.6, v0.9.7 et HEAD**, et leurs cellules
  (x27–34 / x52–59) tombent exactement sur nos deux bassins. Pour les
  **4 ambiances de l'éditeur complet**, le fond de map affiché est le fond
  sans eau, et les bassins animés sont **dans la map** via leur calque
  séparé GIF (`assets/maps/calque_eau_<ambiance>.gif`, entre `sol` et
  `objets` ; l'APNG ne s'anime pas dans tous les navigateurs de l'aperçu
  serveur, le GIF si). Le même calque existe en APNG
  (`calque_eau_<ambiance>.png`, runtime) et cuit dans le fond animé
  (`reverie_marche_noir_<ambiance>_eau-animee.png`) ; le JSON décrit le
  calque (`map.eau`, boîtes px des deux bassins). Teinte = gains
  canoniques appliqués au calque seul. Vérifié : canaux alpha identiques
  à ceux de l'ancien calque Eau frame par frame, composite GIF ==
  composite APNG (diff 0,0 sur les pixels d'eau). Aperçus animés : map complète
  (`version-integree-meublee-v1/apercu_map_complete_animee.png`) et zoom
  des bassins (`apercu_bassins_ancienne_eau.png`). (Les
  générations précédentes — APNG fond complet, banques procédurales,
  échantillonnage Kingambit et essais produits — sont supprimées par le
  builder ; la pièce catalogue `kingambit_dojo_source_eau` reste un meuble
  plaçable ordinaire.)
- **Teintes canoniques** : les filtres CSS approximatifs d'origine sont
  désactivés. Chaque pièce existe en variantes pré-teintées
  `assets/amb/<ambiance>/…`, calculées avec les multiplicateurs RVB
  canoniques de `appliquer_ambiances_eau.py` (alpha > 0 uniquement) :
  jour ×(1.05, 1.02, 0.98), aube ×(1.07, 0.89, 0.96),
  crépuscule ×(1.10, 0.85, 0.69), nuit ×(0.52, 0.62, 0.94) — les mêmes que
  ceux de l'intégration v1. Aperçu, fantôme de pose et export PNG utilisent
  la variante de l'ambiance courante ; les vignettes de palette gardent les
  originaux non teintés.
- **Pose par-dessus** : avec une pièce armée, cliquer (ou déposer) sur un
  objet déjà posé place la nouvelle pièce **par-dessus** (calque
  `premier_plan` forcé, exporté en `layer`) au lieu de déplacer l'objet
  cliqué — le déplacement des objets est suspendu pendant la pose. Un clic
  sur le sol nu garde le calque automatique de la pièce.

## Collisions affichées et exportées

Cases à cocher / rectangles sur la map (et sur le PNG exporté) :

- **Rouge** : collision au sol d'un meuble. Pour le mobilier Marché noir :
  stand = bande basse 16 px, caisse/comptoir = boîte complète (règle v1).
  Pour les PMU : rectangle proposé automatiquement dans la bande basse du
  sprite (241 pièces) ; **aucune collision** pour les tapis, panneaux, drapeaux
  et décors muraux (115 pièces). *Proposition indicative : tout rectangle PMU
  est à valider/ajuster à l'intégration (BFS + test en jeu).*
- **Cyan** : collision du Pokémon (16 × 16 px ; marchands Ectoplasma, Corboss,
  Mimiqui : 16 × 48 px, comme dans le `.rsground`).
- **Jaune en tirets pendant le tracé** : aperçu du rectangle en cours.
- **Rouge en tirets** : collision **libre** posée sur la map.

**Placer les collisions** (boutons de la barre d'outils, grille 8 px si le
magnétisme est actif, Échap annule) :

- **« Placer une collision libre »** : glissez un rectangle sur la map pour
  poser une zone bloquée autonome (rocher, mur…). Elle se déplace au glisser,
  se sélectionne au clic, `Suppr` la retire ; changement de layout/tout
  effacer les efface aussi.
- **« Tracer la collision de l’objet »** : sélectionnez un objet posé, puis
  glissez le rectangle de *sa* collision sur la map (stockée en
  `extra.col`, repère local de l'objet, retournement géré) — remplace la
  collision proposée à l'affichage comme à l'export.
- **« Collision auto »** : restaure la collision proposée de l'objet
  sélectionné (efface le tracé).

Les collisions libres sont sauvegardées avec le layout (`localStorage`) et
exportées en **`collisions_libres`** dans le JSON ; elles sont aussi
dessinées en tirets rouges sur le PNG exporté (quand « Collisions » est
coché). Limite actuelles : pas de redimensionnement aux poignées (retracer
remplace), pas de déplacement des libres aux flèches (glisser uniquement).

L'export `placements_marche_noir.json` (même format qu'avant, enrichi) donne
pour chaque objet : `x`, `y` (coin haut-gauche, grille 8 px), `retourne`, `z`,
`fichier`, `largeur`/`hauteur`, **`type`** (`meuble`/`pokemon`), **`collision`**
(rectangle monde en px, ou `null`) ; pour les Pokémon : **`espece`** (slug),
**`dex`** (n° Pokédex), **`collider`** (16 × 16 ou 16 × 48), **`npc`** (nom du
PNJ si la pièce vient du pré-chargement). Le champ racine **`collisions_libres`**
liste les rectangles libres tracés sur la map (`x`, `y`, `largeur`, `hauteur`
en px monde).

## Pokémon PNJ pré-placés

Les 13 PNJ du marché sont pré-placés à leur position v1 (alignés pied sur leur
case d'origine, marchands insérés juste avant leur comptoir dans l'ordre z),
avec des sprites de **face** extraits de leur `.chara` (pose Idle, direction
avant, 1ʳᵉ frame, recadrée) : Cornèbre, Gloupti, Farfuret, Roublenard, Scorvol,
Ténéfix, Ectoplasma, Corboss, Mimiqui, Cornèbre (guetteur), Fouinar, Cradopaud,
Miaouss. L'espèce de chaque PNJ est celle du `.rsground`
(`Data.BaseForm.Species`) — p. ex. Corboss = Corboss (`honchkrow`, n° 430).
Les sprites sont tous en pose de face dans l'éditeur : **la direction définitive
de chaque PNJ se règle à l'intégration** (`.rsground`/scripts), pas ici.

## Recherche, sauvegarde, compatibilité

- Champ de recherche en tête de palette (nom, id, espèce, n° de gabarit :
  « mob 012 », « tapis », « gengar »…).
- Sauvegarde automatique dans `localStorage` clé **`marcheNoirEditorV2Complet`** ;
  l'ancienne clé `marcheNoirEditorV1` est aussi **écrite** (même contenu) et
  **lue en repli** : un placement fait dans l'ancien éditeur est repris tel quel,
  et un placement fait ici reste lisible par l'ancien éditeur (qui ignore les
  champs ajoutés `collision`/`npc` à l'export).
- Décor palette chargé en paresseux (405 vignettes) ; la pose par clic/drag,
  `Flip`, `Dup`, `Calque ↑/↓` (voir ci-dessus), `Suppr.`, `Zap` (ambiance) et les exports
  JSON/PNG de l'éditeur validé sont inchangés.

## Reconstruction

```bash
python3 construire_editeur_complet.py   # depuis ce dossier obligatoirement
```

Le script relit l'éditeur validé et les sources du dépôt (`git cat-file`),
régénère `assets/mobilier/pmu/`, `assets/mobilier/ancien/`,
`assets/mobilier/reverie-town/`, `assets/mobilier/destiny-autres/`,
`assets/pokemon/`, les maps APNG à eau animée et les variantes teintées
`assets/amb/<ambiance>/…`, puis `catalogue.json` et `index.html`. Ne pas l'exécuter depuis
un autre emplacement du dossier (racine du dépôt déduite du chemin du script).

**Non testé en jeu** (l'éditeur est un outil de placement ; l'intégration des
nouveaux placements — collisions PMU, directions PNJ, braseros — restera à
valider en jeu comme en v1).


## Layout restauré (2026-12-30)

Le placement utilisateur de l'éditeur (40 pièces, ambiance crépuscule) avait été perdu au rechargement : il ne vivait qu'en `localStorage`, et `migrateLights()` retirait en outre les brasiers statiques au chargement. Il a été reconstruit pixel par pixel depuis la capture `uploads/image-14.png` (comparaison aux sprites crépuscule du catalogue, exactitude ~100 % hors lignes de grille) et est désormais le `DEFAULT_LAYOUT` de `index.html` (40 pièces ; les 4 bassins de lumière sont rajoutés automatiquement au chargement, comme dans la session d'origine). Fichiers : `disposition_restauree_2026-12-30.json` (format `DEFAULT_LAYOUT`, prime au rebuild via `build_layout()`), `disposition_validee_8124.json` (même disposition, schéma validé), `layout_restaure_2026-12-30.png` (composite crépuscule de contrôle). Le `localStorage` est versionné (`v:3`) : les anciens placements enregistrés sont ignorés pour recharger ce layout. `migrateLights()` ne retire plus les brasiers statiques. Lumière : sur un brasero animé `*_skytemple`, le bassin pulse en phase avec la flamme (CSS `lumiereSync`, cycle 6×150 ms déphasé par brasero comme les GIF) ; sur un brasero statique, bassin stable.


## Mise à jour — brasiers animés, tapis et comptoirs (2026-12-30)

À la demande de l'utilisateur : les 4 brasiers statiques du layout restauré sont remplacés par les versions animées `*_skytemple` (boucle aller-retour 6 poses × 150 ms), alignées sur les mêmes bols ; les tapis assortis `tapis_assorti_*_reverievert` et les comptoirs `*_comptoir` sont ajoutés devant les trois stands (positions relatives du layout d'origine, tapis centrés sur les stands). Le layout passe à 46 pièces et le `localStorage` à `v:4` (les placements v3 enregistrés sont ignorés). Composites de contrôle : `layout_restaure_v2_crepuscule.png`, `layout_restaure_v2_nuit.png`.


## Correction — bandes des stands (2026-12-30)

L'utilisateur précise que dans sa version, les stands n'ont pas leurs comptoirs classiques : à la base de chaque stand se trouve une **bande tissée** (les « tapis » de la capture), identifiée par comparaison pixel-par-pixel comme `town_objects_over_03` (80×16, même fichier que `town_cafe_inn_12`), présente en trois exemplaires alignés à y=160 devant les trois stands. Les comptoirs classiques `*_comptoir` et tapis verts `tapis_assorti_*` ajoutés précédemment sont retirés (46 → 42 pièces, `localStorage` v5). Composite de contrôle : `layout_restaure_v3_crepuscule.png`.


## Peinture de murs façon mode dev (2026-12-30) — la map du jeu n'est plus jamais retouchée

À la demande de l'utilisateur : **aucun outil ne modifie plus `game/Data/Ground/reverie_marche_noir.rsground`** (le précédent script de synchronisation a été supprimé et le fichier restauré à l'identique, md5 vérifié — la map validée par l'utilisateur est celle de l'éditeur). À la place, l'éditeur gagne une peinture de murs ergonomique façon mode dev : boutons **« Peindre les murs »** / **« Effacer les murs »**, glisser sur la map pour peindre/effacer des cellules de 8 px (clic droit ou Maj = effacer en peignant, Échap pour quitter), rendu sur canvas dédié. Les murs sont sauvegardés dans le `localStorage` (v6, les v5 restent acceptés) et exportés dans le JSON : `murs_peints` (liste de cellules) + rectangles fusionnés ajoutés à `collisions_libres`. Les anciens outils (collision libre rectangulaire, collision tracée par objet, collision auto) restent disponibles.


## Rectangle de murs (2026-12-30)

Complément façon mode dev à la peinture de murs : boutons **« Rectangle de murs »** / **« Effacer un rectangle »** — glisser pour tracer un rectangle (aperçu rouge, orange en effacement), relâcher pour remplir/effacer toutes les cellules de 8 px du rectangle (clic droit ou Maj pendant le tracé = effacer). Même stockage/export que la peinture cellule par cellule (`murs_peints` + rectangles fusionnés dans `collisions_libres`), toujours sans toucher au `.rsground` du jeu.


## Intégration jeu 2026-12-30 — grille sud, cinématique immobile, collisions

- **Grille du couloir sud retirée** dans `game/Data/Ground/reverie_marche_noir.rsground` : la grille claire au sol du couloir vers le sud (cellules Sol x36–47, y46–55) est remplacée par du sol normal raccordé aux bords voisins (synthèse : tuiles donneuses du sol brun des lignes 36–44, choisies par continuité des bords). Sauvegarde : `../reverie_marche_noir.rsground.avant-grille-2026-12-30`. Ni les obstacles ni les passages ne sont touchés par ce retrait.
- **Cinématique de première visite retravaillée** (guide Réverie / esprit Réverie PMDO) dans `game/Data/Script/destiny/souterrain_scene.lua` (`cinematic_marche`) : le héros et son partenaire **ne se déplacent plus** — ils restent à l’entrée, seuls Cornebre (qui descend de son poste et guide la visite), les figurants (émotes désynchronisées de 6 frames) et la caméra (panoramiques horizontale puis verticale, pauses de 12–24 frames) font vivre la scène.
- **Dialogues réécrits en langage familier et enfantin** (esprit Pokémon Donjon Mystère) : interactions des 13 PNJ dans `game/Data/Script/destiny/ground/reverie_marche_noir/init.lua` et répliques de la cinématique, phrases courtes et orales.
- **Collisions peintes dans l’éditeur → jeu** : le script `tools/integrer_collisions_marche_noir.py` applique `murs_peints` + rectangles de `collisions_libres` (+ collisions tracées `extra.col`) du fichier serveur `disposition_validee_8124.json` sur la grille d’obstacles du `.rsground`, en laissant **libre l’espace des PNJ** (cellules de leur `serializationLoc`) et en vérifiant l’accessibilité (entrée → chaque PNJ et passages). Dry-run par défaut ; `--apply` pour écrire (sauvegarde horodatée dans `artwork/.../runtime/`). **Prérequis** : cliquer « Sauvegarder la disposition (serveur) » dans l’éditeur après avoir peint les murs, sinon le fichier serveur ne les contient pas.
