# Polish Marché noir — murs refaits + cinématique de déplacement

État : **local uniquement**, aucun commit, aucun push, aucune release. La
1.0.1 publiée (`c509756`) reste intacte ; l'éditeur du Marché noir tourne
sur le port 8124 (`python3 servir_editeur_8124.py 8124` depuis
`artwork/reverie-marche-noir/version-integree-meublee-v1/editeur-complet/`).

Retour de test en jeu à l'origine de ce lot : « on peut traverser des
éléments du layer » et « je veux refaire les wall », plus « refaire la
cinématique au niveau des déplacements », puis « le layer 1er plan il est
traversable ingame et pas cohérent en moteur ».

Disposition de travail : celle sauvegardée depuis l'éditeur à 18:05
(`disposition_validee_8124.json`, **49 items** : 46 meubles + 3 Pokémon,
7 `sol`, 34 `objets`, 8 `premier_plan`, 221 `murs_peints` et 45
`collisions_libres`). Aucune position de cette disposition n'est écrasée :
`charger_pieces()` lit désormais le champ `layer` de l'export (calques
forcés compris) et ignore les 4 pièces `lumiere_brasero_skytemple` en
fondu écran, déjà représentées par le calque « Lumières ».

## 1. Diagnostic

La grille d'obstacles installée en 1.0.1 venait de la géométrie validée
v1.0.0 (`artwork/.../collisions_marche_noir_8124.json` + 3 surcharges :
couloir sud libéré, ancien accès ouest scellé). Elle ne connaissait pas les
39 pièces décor de la disposition v3 (42 items, 13 PNJ) : **32 pièces**
avaient des cellules libres sous leur empreinte de collision — dont les 3
stands (41 + 26 + 16 cellules), les 4 braseros, les caisses, lits, tas de
nourriture et mobiliers PMU.

## 2. Murs refaits

`artwork/.../editeur-complet/refaire_murs_8124.py` reconstruit la couche de
murs et écrit `murs_refaits_8124.json` :

- base = grille validée (rochers/alpha + sol lisse + flood-fill, couloir sud
  libéré, ouest scellé) ;
- **+ empreintes `col` des 27 pièces solides du calque objets** (layer 1) ;
- **+ empreintes rectangulaires des 4 pièces `premier_plan`** (2 ids :
  `town_objects_over_03` ×3, `town_objects_over_11`) : ce calque est
  dessiné après les personnages, il doit être solide ;
- restent libres : tapis/dalles (sol), halos cuits (`Lumières`), panneaux
  muraux sans `col`, et les boîtes des 13 PNJ ;
- **230 cellules ajoutées** (dont 9 du premier plan), 3075/4704 bloquées,
  48 rectangles fusionnés (`collisions_libres`), 230 `murs_peints`
  pré-chargés dans l'éditeur.

Positions de la disposition utilisateur **inchangées** ; `snap8` et
`ci.tint` toujours proscrits. Le calque de murs est visible dans l'éditeur
quand « Collisions » est coché, et reste éditable avec les boutons
« Peindre les murs » / « Effacer les murs » / « Rectangle de murs » ;
« Layout d'origine » le restaure. localStorage porté à `v7` pour ignorer
les anciens états sans murs.

`construire_marche_v3.py` cuit `grille_finale` dans les 4 `.rsground`
d'ambiance + le ground par défaut. Le rendu, lui, est inchangé :

- 4 ambiances × 6 frames : 0 orphelin, 0 px d'écart au modèle éditeur,
  0 damier ;
- jour frame 0 = `runtime/apercu_modele_editeur_v3_jour.png` : **0 px** ;
- BFS boîte 16×16 : entrée sud → sortie sud (`Passage0`) atteignable,
  **13 PNJ joignables**, aucun PNJ hors marchand sur case bloquée.

## 3. Calque « Premier plan » cohérent en moteur

Constat : le recuit v3 mettait **tous les objets** (layer 1 + layer 2) dans
le calque « Premier plan » `Layer = 4`. Or dans PMDO seul `Layer = 4`
(`DrawLayer.Front`, calque Fringe des maps vanilla) est dessiné **après** les
personnages ; les calques ordinaires (`Layer = 0`, `Under`) passent avant.
Résultat en jeu : les stands/brasiers/meubles passaient devant le héros et
on les traversait visuellement, et le calque ne correspondait pas aux trois
calques logiques de l'éditeur (`sol` / `objets` / `premier_plan`).

`construire_marche_v3.py` cuit désormais **5 calques** :

| Calque | Layer PMDO | Contenu |
|---|---|---|
| `Sol` | 0 (Under) | fond + tapis/dalles |
| `Eau` | 0 | calque Eau natif, 5 frames |
| `Objets` | 0 (Under) | 31 pièces du calque objets, 6 frames (brasiers) |
| `Premier plan` | 4 (Front) | **uniquement** les 4 pièces over, statique |
| `Lumières` | 5 (Top) | 4 halos en fondu écran, 6 frames (les 4 pièces
  `lumiere_*` de la disposition ne sont PAS recuites en tuiles) |

L'ordre de composition reste exactement celui de l'éditeur
(`(layerOf, y+h, z)`) : avec la disposition 49 items, le rendu moteur =
pile de l'éditeur à **0 px** sur les 4 ambiances × 6 frames. La grille de
murs bloque aussi les 9 cellules libres du premier plan, donc plus aucun
élément du calque n'est traversable.

## 4. Cinématique de déplacements (marché)

Les nouvelles murs bloquaient 9 segments des 9 routes de
`cinematic_marche` (`game/Data/Script/destiny/souterrain_scene.lua`).
Chorégraphie réécrite sans aucune diagonale à travers un objet :

- trois couloirs est (x=480 guide, 488 héros, 496 partenaire), trois
  couloirs ouest (152/160/176), trois places nord (336/320/304) ;
- bande nord y=200 (seule lane continue de x=104 à x=576) pour les
  traversées est↔ouest, départs décalés 0/6/12 frames dans `visite()` :
  le guide ouvre la marche, le héros suit, le partenaire ferme ;
- mêmes 3 visites (Mimiqui est, Ectoplasma ouest, Corboss nord), mêmes
  dialogues, mêmes caméras, mêmes points d'arrivée face aux comptoirs ;
- 9 routes, **0 segment bloqué** au contrôle `seg_libre` (boîte 16×16
  échantillonnée tous les 4 px) ; aucun `TeleportTo`, aucun guide
  téléporté, pauses `Respirer` ≤ 30 frames.

Preuve avec plan personnage simulé :
`artwork/.../runtime/preuve_calque_premier_plan_moteur.png`.

Le contrat `tools/tests/test_marche_noir.py` vérifie désormais la couche de
murs, l'absence de toute empreinte solide restée traversable, et les routes
libres ; `test_marche_8124_installe` et `test_chaine_scene_100` passent.

## 5. Régénérer

```bash
cd artwork/reverie-marche-noir/version-integree-meublee-v1/editeur-complet
python3 refaire_murs_8124.py        # murs_refaits_8124.json
cd ..
python3 construire_marche_v3.py     # réinstalle tuiles + 5 grounds
cd ../../..
python3 -c "import sys;sys.path.insert(0,'tools/tests');import test_marche_noir as t;t.test_marche_8124_installe();t.test_chaine_scene_100()"
```

Preuves images : `artwork/.../runtime/preuve_jonction_brasero_moteur.png`
(jonction flamme/bol, défaut aperçu = moteur corrigé) et
`artwork/.../runtime/preuve_murs_choregraphie.png` (murs + routes) et
`artwork/.../runtime/preuve_calque_premier_plan_moteur.png` (ordre de
dessin avant/après).

Reste à faire avant publication : essai en partie réelle des déplacements
de la cinématique et des murs, puis choix du niveau de version (commit WIP
ou 1.0.2) par l'auteur.

## 6. Aperçu : images absentes (variantes d'ambiance)

Retour de test : « dans l'aperçu j'ai des images qui s'affichent pas ».
Logs du serveur 8124 : `GET /assets/amb/jour/mobilier/pmdo-objets/pmdo_objet_statue_guild.png`
en 404 répété. Cause : `srcAmb()` réécrit systématiquement `assets/` en
`assets/amb/<ambiance>/`, mais le catalogue a été enrichi (banques
`pmu-complet`, `pmdo-objets`, sprites animés, directions Pokémon) **après**
la dernière passe de `ecrire_variantes_ambiance()` : 3242 entrées n'ont
aucune variante pré-teintée, donc tout objet posé depuis ces banques
restait invisible sur la map (les vignettes de la palette, elles, lisent la
base et s'affichaient).

Correctif dans `servir_editeur_8124.py` : sur `GET /assets/amb/<amb>/...`,
si la variante manque, `generer_variantes()` cuit les **4 ambiances** depuis
la base avec `_teinte_array()` (gains canoniques, arrondi `rint`, pixels
alpha>0 uniquement), frame par frame pour les GIF/APNG animés — à la
demande, sans réécrire les variantes existantes ni les pièces `_skytemple`
(flammes/lumières émissives non teintées). Les fichiers écrits sont donc
ceux que `construire_marche_v3.py` lira au recuit : éditeur ↔ moteur reste
au pixel près, aucun filtre CSS approximatif. Repli défensif ajouté dans
`index.html` **et** `construire_editeur_complet.py` : `onerror` sur les
`<img>` posés retombe sur `d.src` si une variante reste introuvable.

Vérifié : statue de guilde 200 sur les 4 ambiances, écart 0 px aux gains
canoniques, alpha identique ; brasero animé 6 frames × 150 ms conservé,
écart 0 sur les pixels opaques communs ; `node --check` 0, `py_compile OK`,
aucun 404 restant sur les URLs de l'aperçu. Serveur 8124 redémarré.

## 7. Aperçu : toutes les collisions retirées, seuls les walls restent

« retire toute les collision laisse que les wall » (précision : « je te
parle des collision de l'apercu marché noir »). Le patch est centralisé
dans `patch_apercu_sans_collisions.py` (appliqué à `index.html`, ré-appliqué
en fin de `build_html()` du générateur) :

- plus aucun rectangle rouge/cyan dessiné sur les objets ni sur les
  collisions libres ; la case (ex-« Collisions ») s'appelle désormais
  **« Murs (walls) »** et ne pilote plus que le calque `wallCanvas` ;
- les 3 boutons « Placer une collision libre » / « Tracer la collision de
  l'objet » / « Collision auto » sont masqués (handlers conservés pour ne
  pas casser le JS) ;
- `exportPayload()` : `collision: null`, `collider: null`,
  `collisions_libres: []`, **`murs_peints` conservés** ; `saveLS`/`loadLS`
  n'écrivent ni ne relient plus `collisionsLibres` (un ancien localStorage
  v7 ne peut pas réintroduire les collisions) ;
- export PNG : uniquement l'aplat rouge des murs ;
- `murs_refaits_8124.json` : `collisions_libres: []`, rectangles passés en
  `rectangles_indicatifs` ; `refaire_murs_8124.py` ne dérive plus que depuis
  `murs_peints` + empreintes d'objets/premier plan. La grille du moteur
  installé reste à **3075/4704** (aucune tuile recuite).

`disposition_validee_8124.json` nettoyée sur place (positions, calques et
3010 murs peints intacts) : 182 collisions libres retirées, 38 champs
`collision`/`collider` mis à `null`. Serveur 8124 : la réponse du POST
renvoie maintenant `murs_peints` (et `collisions_libres: 0`).

## 8. PNJ : choisir animation / emote / direction, reporté dans le moteur

« je veux pareil la possibilité de choisir l'animation emote des entité pnj
direction que je place / les marchand sont en iddle derriere leurs comptoir ».
Décisions (ask_user) : **direction + animation**, **marchands gardés en idle
de face** derrière leur comptoir (aucun sprite animé pour
gengar/honchkrow/mimikyu), et **report dans le moteur**.

`patch_pnj_selecteurs.py` (appliqué à `index.html`, ré-appliqué par
`build_html()`) ajoute une barre **« PNJ »** visible quand un Pokémon posé
est sélectionné :

- **Animation** : les entrées du catalogue de la même espèce (`Idle` 8
  directions pour sandile/krokorok/krookodile/weavile/scizor/zangoose,
  `Sleep` pour le Lanssorien, sinon « Pose fixe (idle de face) ») ;
- **Direction** : pavé 8 directions (`DIR_LABELS`, même convention que
  l'éditeur couloir), avec miroir pour les directions de gauche du `Sleep` ;
- **Emote** : `Aucune`, `question`, `exclaim`, `happy`, `sweating`,
  `notice`, `eating` (noms utilisés par les scripts du mod).

Les choix vivent dans `extra` (`panim`, `pdir`, `pemote`) : pas de
changement de version localStorage, `saveLS`/`loadLS` les transportent
tels quels. `pnjImgSrc()` charge la variante d'ambiance du sprite choisi
(le serveur la cuit à la demande, §6). Export : `animation`, `direction`,
`direction_nom`, `emote`, `fichier_sprite`. Les 3 marchands restent en pose
fixe : sélecteurs d'animation/direction désactivés.

**Recuit moteur** : `appliquer_pnj_marche.py` relit la disposition après
chaque `POST /api/disposition`, associe chaque PNJ à un `MapChar` des
5 grounds Marché noir (`npc` > espèce unique > position), écrit
`Direction`/`serializationDir` (direction conservée si le champ est absent
: aucune régression sur le contrat 1.0.1) et génère
`game/Data/Script/destiny/marche_pnj_data.lua`. `souterrain_scene.lua`
applique ces données dans `m.Init` sur la carte `k==2` via
`GROUND:CharSetAnim(..., true)` et `GROUND:CharSetEmote(..., 1)`.

Vérifié : `node --check` 0, `py_compile OK`, syntaxe Lua (Lupa) OK,
helpers PNJ testés (marchand = pose fixe, Idle dir 6, Sleep gauche =
miroir −1), POST réel → `{"ok": true, "count": 56, "collisions_libres": 0,
"murs_peints": 3010, "pnj": true}`, disposition identique après POST,
5 grounds réécrits à l'octet près (direction conservée).
`test_chaine_scene_100` PASS ; `test_marche_8124_installe` signale
`traversable : ledian_dojo_objet_03` : la disposition courante (56 objets,
3010 murs peints) n'est pas encore recuite dans la grille du moteur, qui
reste volontairement sur le contrat 3075/4704 de la 1.0.1.

## 9. Option « + PNJ (entité) » : ajouter un Pokémon avec animation & direction

« je peux avoir une option pr rajouter un pokemon pnj animation & direction ? »
→ au-delà de la barre du §8 (qui règle un Pokémon **déjà posé**), l'aperçu
peut maintenant **créer une vraie entité PNJ du moteur** au moment du
placement.

`patch_ajout_pnj.py` (appliqué à `index.html`, ré-appliqué en fin de
`build_html()` après `patch_apercu_sans_collisions` et
`patch_pnj_selecteurs`) ajoute :

- un bouton **« + PNJ (entité) »** dans la barre d'outils ;
- un panneau `#pnjNewBar` avec **Espèce** (les 19 Pokémon du catalogue,
  annotés « animé » / « pose fixe »), **Animation** (`Idle`, `Sleep`,
  `Pose fixe (idle de face)`), **Direction** (8 `DIR_LABELS`), **Emote**
  et **Nom d'entité** (unique, utilisé par `CH(nom)` côté Lua) ;
- `ajouterPnj()` place le sprite au centre, le sélectionne (la barre du §8
  prend le relais pour retoucher animation/direction/emote), et marque
  l'item `extra.entite = true` avec `panim`/`pdir`/`pemote`.

Les espèces à pose fixe (dont les 3 marchands) n'ont ni animation ni
direction : le panneau les désactive, conformément à la décision
`idle_face`. Les espèces animées proposent Idle/Sleep et les 8 directions ;
l'aperçu montre le sprite de la direction (miroir à gauche en Sleep), le
moteur joue l'animation PMDO correspondante.

**Création de l'entité** : `appliquer_pnj_marche.py` repère les items
`entite: true` sans `MapChar` correspondant et les **ajoute** aux 5 grounds
en clonant un `MapChar` existant (sérialisation PMDO complète : aucune clé
inventée), puis ne modifie que `EntName`, `Data.BaseForm.Species`,
`serializationLoc`, `Direction`/`serializationDir` et `Collider`. Les 13
entités de la 1.0.1 restent intactes. `marche_pnj_data.lua` gagne une
entrée `{ ent, anim = "Idle"/"Sleep", emote, dir }` lue par le hook
`souterrain_scene.lua` (`GROUND:CharSetAnim` / `GROUND:CharSetEmote`).
Le tout se déclenche au **« Sauvegarder la disposition »** (POST
`/api/disposition`) ; aucun recuit de tuiles, aucune publication.

Vérifié : `py_compile OK`, `node --check` 0, panneau + helpers testés en
Node (19 espèces, Idle/Sleep/Pose fixe, ajout `sleep` dir 6 `happy`,
bascule `idle` dir 2) ; test d'intégration avec un PNJ fictif
`EscrocoTest` → 14 `MapChars` sur les 5 grounds, direction 6, espèce
`krokorok`, Lua 4 entrées chargé par Lupa, 13 entités 1.0.1 identiques,
puis **restauration complète** (56 items, 3010 murs, 13 PNJ, Lua 3
entrées). POST réel inchangé → `{"ok": true, "count": 56,
"collisions_libres": 0, "murs_peints": 3010, "pnj": true}`, hashes
disposition/ground identiques, `index.html` servi avec
`id="btnPnjNew"` / `id="pnjNewBar"` / `function ajouterPnj`.

## 10. Les 13 PNJ animés + directions plaçables (remplace `idle_face`)

« tout les pnj du marché noir doit etre animée et je peux placer leurs
directions stp ». Décisions (ask_user) : **`treize_aperçu`** (les 13 entités
moteur deviennent des sprites sélectionnables dans l'aperçu) et
**`idle_tous`** (Idle joué par le moteur pour les 13, Sleep / Pose fixe
restent choisibles au cas par cas). La consigne précédente `idle_face`
(marchands figés de face) est donc **levée** : les 3 marchands sont animés
eux aussi, toujours derrière leur comptoir.

**Sprites officiels, pixels nets** : `animer_tous_pnj_8124.py` cuit les
`Idle-Anim.png` officiels SpriteCollab des 12 espèces qui n'avaient qu'une
pose PNG (murkrow, gulpin, sneasel, thievul, gliscor, sableye, gengar,
honchkrow, mimikyu, furret, croagunk, meowth). 8 rangées = 8 directions,
colonnes = frames, durées `AnimData.xml` (1/60 s → ms, plancher 20 ms) :
**96 GIFs** `assets/pokemon/<espece>_idle_<dir>.gif`, tailles natives
(32×32 à 48×56), aucun redimensionnement/flou/du projet. Avec les 6 espèces déjà
animées et le Lanssorien Sleep, les **19 espèces du catalogue** ont `dirs`.
`catalogue.json` et le `CATALOG` inline de `index.html` portent `anim`,
`dirs` et `pose` (PNG d'origine, conservé pour « Pose fixe ») ; le serveur
cuit les 4 variantes d'ambiance à la demande (200 OK vérifié).

**13 PNJ dans l'aperçu** : `PNJ_MOTEUR` liste les 13 `MapChars` (nom,
espèce, dex, direction, position calculée depuis
`collisions_marche_noir_8124.json`). `migrerPnjMoteur()` les ajoute de façon
**additive** à l'ancien localStorage v7 (`marcheNoirPnj13`, une seule fois) :
aucun placement utilisateur écrasé. `DEFAULT_LAYOUT` et
`disposition_restauree_2026-12-30.json` (source du générateur) portent les
13 également. `disposition_validee_8124.json` passe de 56 à **66 items**
(10 PNJ ajoutés) ; pour les 3 marchands, le sprite animé remplace la pose
PNG avec **ancre bas-centre conservée** (`x += (w_old-w_new)/2`,
`y += h_old-h_new`). 3010 murs, 0 collisions libres et les calques restent
intacts. Chaque PNJ exporte `animation`, `direction`, `direction_nom`,
`emote`, `fichier_sprite`, `entite`.

`patch_pnj_tous_animes.py` rend la taille du sprite choisie fidèle au rendu
(`pnjSpriteDef`), corrige le miroir Sleep (réservé au sprite Sleep du
Lanssorien, pas aux Idle 8 directions) et applique le même choix au PNG
exporté. La barre PNJ du §8 et l'option « + PNJ » du §9 fonctionnent donc
pour **toutes** les espèces : animation, 8 directions, emote.

**Moteur** : `appliquer_pnj_marche.py` génère une entrée Lua par `MapChar`
(13) avec **Idle par défaut**, surchargée par les choix de l'éditeur ; les
directions sont écrites dans `Direction`/`serializationDir` des 5 grounds.
`marche_pnj_data.lua` : 13 entrées `Idle`, hook `souterrain_scene.lua`
`k==2` inchangé.

Vérifié : `py_compile OK`, `node --check` 0, Lua/Lupa OK (13 `Idle`),
harness Node (13 PNJ Idle × 8 directions, bascule Sleep/Pose, panneau
19 espèces,direction désactivée en Pose fixe), 8 URLs GIF/variantes 200,
POST réel → `{"ok": true, "count": 66, "collisions_libres": 0,
"murs_peints": 3010, "pnj": true}`, hash disposition stable. Test de
placement de direction : `Cornebre` dir 5 + `Miaouss` Sleep/emote
`question` → Lua et les 5 grounds mis à jour, puis restauration complète.
Aucune publication, aucun recuit de tuiles, 13 `MapChars` (les 13
entités de la 1.0.1) conservés.

## 11. Anti-doublon des PNJ (retour « pourquoi ils sont tous dupliqués ? »)

Cause : `migrerPnjMoteur()` (§10) est **additive** et pilotée par un drapeau
localStorage (`marcheNoirPnj13`). Si ce drapeau est perdu/inexistant alors
que le navigateur possède déjà les 13 sprites, la migration repose une
seconde copie de chaque PNJ → 26 sprites. Les fichiers, eux, n'ont jamais
eu de doublons (`DEFAULT_LAYOUT` 52, `PNJ_MOTEUR` 13 uniques, dispo 66
items / 13 PNJ uniques, 13 `MapChars`).

Correctifs :
- `patch_dedupe_pnj.py` : `deduireDoublonsPnj()` tourne à **chaque
  chargement** (et avant « + PNJ »), garde une seule entité par `extra.npc`
  (le premier = placement utilisateur conservé), complète `panim`/`pdir`/
  `entite`, retire les copies et réécrit le localStorage ;
- migration durcie (`items.some(...)` en plus du Set) ;
- `appliquer_pnj_marche.py` : ignore les noms d'entité déjà vus et refuse
  de créer un `MapChar` dont le nom existe déjà → un POST avec doublons ne
  peut pas dupliquer les PNJ dans le moteur.

Vérifié : harness Node 69 objets / 26 PNJ → 56 objets / 13 PNJ uniques,
43 meubles conservés, 2e passage stable ; 13 PNJ + 5 doublons → 13
associations, 0 nouvelle entité ; `node --check` 0, `py_compile OK`,
POST réel `count=66`, 13 `MapChars` uniques. Recharger l'aperçu (8124)
suffit : le message « doublons de PNJ retirés » s'affiche s'il y en avait.

## 12. « Ils se multiplient dans l'aperçu » : disposal des GIF d'ambiance

Capture `uploads/image-27.png` (ambiance **nuit**, zoom sur un PNJ) : le
sprite semble formé de plusieurs poses superposées. Diagnostic : les
**variantes d'ambiance GIF** cuites par `servir_editeur_8124.py` /
`ecrire_variantes_ambiance()` étaient sauvegardées **sans `disposal`** →
`disposal=0` (« ne pas effacer »). Transparence 255 correcte, mais chaque
frame se dessinait PAR-DESSUS la précédente : les poses s'accumulaient,
d'où l'impression de PNJ dupliqués/multipliés (et non des items en double —
§11 reste valable pour le localStorage). Les GIF de base
`assets/pokemon/*_idle_*.gif` et ceux des braseros skytemple avaient déjà
`disposal=2` : seules les variantes `assets/amb/*` étaient fautives.

Correctif : `disposal=2` ajouté aux deux fonctions de cuisson ; les
**68 GIF `assets/amb`** existants corrigés chirurgicalement (octet
`packed` des Graphic Control Extensions : `(packed & ~0x1c)|0x08`, aucune
teinte ni durée modifiée) ; serveur 8124 redémarré
(`diteur-march-noir-0842aa0f`, PID 196733) pour charger le code corrigé.

Vérifié : 84/84 GIF `assets/amb` en `disposal=2`, GCE des GIF servis sur le
réseau `[2,2,2,2,2,2,2]`, nouvelle variante cuite à la demande également
en `disposal=2`, rendu « navigateur » frame par frame = **une seule pose**
(`runtime/preuve_gif_disposal_pnj.png` : avant accumulation / après net),
`py_compile OK`, POST `count=66`, 13 `MapChars`. Recharger l'aperçu suffit
(le serveur envoie `Cache-Control: no-store`).

## 13. Restauration du placement validé (PNJ déplacés par inadvertance)

« j'ai positionner les pnj n'importe comment car je selectionne les lumiere
et les brassero par inadvertance repositionne tout correctement stp les pnj
sur leurs chaise etc ». Le placement accidentel vivait dans le
**localStorage du navigateur** (le fichier
`disposition_validee_8124.json` était déjà sain : 66 items, 3010 murs).

`layout_valide_8124.json` fige la référence : les 66 objets de la
disposition validée dans leur ordre de dessin, les extras PNJ
(`npc`/`panim`/`pdir`/`pemote`/`entite`), les 3 calques forcés
(`ledian_dojo_objet_03` ×2, `ledian_dojo_objet_08`) et les 3010 murs
peints. `patch_layout_valide_8124.py` :
- remplace `DEFAULT_LAYOUT` (66) et `DEFAULT_WALLS` (3010) ;
- passe le localStorage en **v8** : l'ancien état v7 (placement accidentel)
  est ignoré au rechargement, **l'ambiance choisie est conservée** ;
- renomme le bouton « Layout d'origine » en
  **« Restaurer le placement validé »** (même action, message explicite).

Positions : les **10 PNJ d'ambiance** reviennent aux `serializationLoc`
des `MapChars` (`PNJ_MOTEUR`), donc sur/derrière leurs chaises autour du
tapis central ; les **3 marchands** gardent leur place utilisateur derrière
leur comptoir (ancre bas-centre conservée) ; les **4 braseros skytemple**
(160,96)/(353,96)/(153,314)/(387,280) et leurs **4 lumières**
(168,120)/(360,120)/(158,336)/(392,301) reviennent à la référence.
`disposition_restauree_2026-12-30.json` (source du générateur) aligné sur
le même layout ; 6 patches idempotents.

Vérifié : harness navigateur (ancien v7 « nuit » + placement cassé) →
`loadLS()` false, ambiance `nuit` conservée, 66 items / 13 PNJ / 3010 murs,
3 calques forcés, lumières et braseros aux positions de référence ;
`node --check` 0, `py_compile OK`, POST `count=66`.
Preuve visuelle : `runtime/preuve_placement_valide_8124.png`.

## 14. Mode PNJ : déplacement ergonomique

« trouve un moyen de deplacer les pnj sur la map plus ergonomique quand je
clique sur le pnj sa me fait selectionner des element a coté ». Cause :
les `.placed` se chevauchent et le `z-index` de l'ordre de dessin fait
qu'un meuble, une lumière ou un brasero plus haut dans la pile intercepte
le `pointerdown` destiné au petit sprite du PNJ.

`patch_mode_pnj.py` ajoute un bouton **« 🎯 Mode PNJ »** :
- `.modePnj .placed:not(.pnjItem)` → `pointer-events:none` + opacité .35 ;
  `.pnjItem` → `z-index:9000 !important`, contour cyan, curseur `move` ;
- **clic à proximité** (tolérance 12 px monde, `pnjProche()`) et
  **clic-glisser direct** (`pointerdown` sur le stage → `startDrag` du PNJ
  trouvé) : plus besoin de viser le sprite au pixel ;
- **liste des 13 PNJ** (`#pnjListBar`, boutons nominatifs avec position et
  direction en infobulle) pour sélectionner sans passer par la map ;
- flèches clavier déjà existantes (8 px, Maj = 1 px) ; **Échap** quitte ;
- l'aplat rouge des murs est masqué à l'entrée et restauré à la sortie
  (`modePnjCollChk`).

Hors mode PNJ, **aucun changement** de `z-index`, d'opacité ni d'ordre de
dessin : l'égalité éditeur ↔ moteur reste intacte. Générateur synchronisé
(7 patches idempotents).

Vérifié : `node --check` 0, `py_compile OK`, harness navigateur (66 items,
13 boutons, clic dans/à 11 px/loin, clic-glisser à proximité, bouton de
liste, masquage/restauration des murs, sortie du mode), POST `count=66`.

## 15. (REMPLACÉ PAR §16) Premier essai d’emblème : tête Marowak « humaine »

« j'ai sauvegarder la disposition tu peux modifier l'embleme du tapis rouge
central je veux une tete motif marowak que la tete de mort fasse "humain" ».
**Aucune disposition, aucun PNJ, aucun mur, aucun calque de premier plan
touchés** : `disposition_validee_8124.json` garde son mtime
`2026-12-30 19:57:26`, 66 items, 3010 `murs_peints`, 0 collisions libres,
13 PNJ `idle`, ambiance `aube` (sha `3338cd14d270`).

`embleme_marowak_8124.py` remplace le crâne + tibias croisés de
`assets/mobilier/ancien/ancien_tapis_central.png` (257×126, posé en
(216,184)) dans la zone `ZONE=(92,28,167,94)` :
- motif dessiné à la main en **pixel art net**, grille 25×22 cases de 3×3 px,
  palette du tapis (`L/H/S/O/D`) : crâne allongé aux proportions humaines,
  arcades sourcilières, orbites ovales, arête du nez, mâchoire à dents,
  pommettes et reflet frontal, deux pointes d'os + arcs latéraux façon
  Marowak (contours fins `D`, jamais de dégradé ni de flou) ;
- restauration du fond par **échantillon intérieur sans couture**
  (`arr[40:80,75:95]`) : aucun raccord visible dans le tapis rouge ;
- backup `ancien_tapis_central.png.avant-marowak.bak` ;
- 4 variantes `assets/amb/{jour,aube,crepuscule,nuit}/...` recuites avec les
  gains canoniques (`teinte()`), identiques à la base teintée ;
- **recuit moteur** du calque `Sol` des 5 banques `.tile` :
  90 cellules 8×8 couvrant la zone (bords partiels inclus, décalage source
  négatif/rognage), 89 cellules modifiées + 1 nouvelle cellule par banque
  (2 pour `..._jour.tile`, partagée par 2 grounds). Les cellules partagées
  `TexLoc=(52,31)` sont scindées : seule la ligne
  `/Object/Layers/0/Tiles/43/29/.../TexLoc/X` change dans chaque
  `.rsground`.

Vérifié :
- `render_layer(Sol)` de chaque ground cadré `(308,212,75,66)` **identique
  au pixel** au `crop(ZONE)` de la variante d'ambiance correspondante
  (`diff 0.0`, 5/5) ;
- rendu complet des 5 calques des 5 grounds : seules différences sur le
  calque `Sol`, bbox `(308,212)-(382,277)`, **0 pixel hors zone** ; les
  calques Eau / Objets / Premier plan / Lumières sont identiques ;
- variantes d'ambiance = `teinte(base)` (4/4), bak présent,
  `curl 8124` : tapis base et variante `aube` 200 et identiques au disque,
  `index.html` 200 avec `btnModePnj` ;
- 5 grounds : 13 `MapChars`, 4704 obstacles, unique différence TexLoc ;
  aucune publication, `v1.0.1` intacte.

Preuve visuelle : `runtime/preuve_embleme_marowak_8124.png` (avant / après /
calque `Sol` du moteur).

## 16. (REMPLACÉ PAR §17) Reprise : tapis CIRCULAIRE + crâne Marowak 3/4

« regarde son crane recommence stp le tapis doit etre cerculaire de la meme
couleur de rouge et doit avoir son embleme au centre stp » avec
`uploads/image-28.png` (Marowak d'Alola, crâne osseux vu de 3/4). Le §15
(emblème dessiné à la grille, ovale conservé) est **remplacé** : le crâne ne
ressemblait pas assez à la référence et le tapis restait ovale.

Choix demandés et actés via `ask_user` : **`rond_sieges`** (tapis rond, 2
fauteuils + 6 petits disques conservés autour) et **`trois_quarts`** (crâne
de 3/4 comme l'image, pas de face).

`tapis_rond_marowak_8124.py` repart de
`ancien_tapis_central.png.avant-marowak.bak` (ovale d'origine) :
- **cercle** centré `(128,63)` rayon 52 dans le même canevas 257×126 posé en
  `(216,184)` → aucune disposition ni placement modifié ; champ rouge
  reconstruit avec l'échantillon intérieur `arr[40:80,75:95]` (le MÊME rouge,
  sans couture), bordure nette 2 px sombre / 1 px brun, pointillés dorés et
  8 losanges, palette `D/O/S/L/H` du tapis ;
- **emblème au centre** : crâne 3/4 tracé depuis la référence fournie
  (masque polygonal du crâne, réduction BOX 56×60, **quantification dure** en
  5 tons de la palette du tapis), conservé dans
  `assets/mobilier/ancien/marowak_crane_emblem.png` : deux pointes, zigzag
  sombre sur l'œil, œil en fente, long museau, ligne de mâchoire, pommette.
  Aucun flou, aucun dégradé, aucun sprite officiel importé, aucune génération du projet ;
- **mobilier conservé** : 2 fauteuils + 6 disques découpés dans l'ancien
  ovale par masques géométriques, puis débarrassés du champ rouge, des points
  de broderie de l'ancienne bordure (`DASH`) et des éclats isolés (composantes
  < 50 px, ébarbage voisinage) ; ils restent autour du cercle ;
- 4 variantes `assets/amb/...` = `teinte(base, GAINS)` (4/4 identiques) ;
- **recuit moteur** depuis `composer()` de `construire_marche_v3.py` : le
  calque `Sol` des 5 `.rsground`/`.tile` est recuit sur tout le rectangle du
  tapis (528 cellules 8×8 par ground, 2640 au total) avec les cellules
  partagées scindées (1062 nouvelles cellules, dont 1056 sur la banque
  `..._jour.tile` partagée par 2 grounds). Seules les lignes
  `/Object/Layers/0/Tiles/.../TexLoc/X` changent dans les grounds.

Vérifié :
- `render_layer(Sol)` cadré `(216,184)-(473,310)` == `composer(amb)` == fond
  `_sans-eau <amb>` + variante teintée : **diff 0.0 / 5 banques, 4 ambiances** ;
- les 4 autres calques (Eau, Objets, Premier plan, Lumières) sont identiques
  à l'état d'avant, et les changements du `Sol` sont confinés au rectangle
  `(216,184)-(472,309)` (**0 pixel hors rectangle**) ;
- cellules `Sol` du rectangle : 0 erreur, banques 6336→7392 (jour),
  6424→6426 / 6472→6474 / 6492→6494 ; 13 `MapChars`, 4704 obstacles ;
- disposition utilisateur : mtime `2026-12-30 19:57:26`, sha `3338cd14d270`,
  66 items / 3010 murs / 0 collision / 13 PNJ `idle` / ambiance `aube` ;
- `curl 8124` : tapis base + variante `aube` 200 et identiques au disque,
  `index.html` 200 ; `HEAD c509756`, aucune publication ni commit ;
- sauvegardes de l'état pré-emblèmes conservées dans
  `editeur-complet/.sauvegardes_marowak/{tile,ground}/`.

Réserve honnête : hors rectangle du tapis, le `Sol` moteur garde les petits
écarts **préexistants** de la cuisson v3 (bande des 3 `tapis_assorti_*` vers
`y=128..175`, la disposition étant passée de 49 à 66 objets après la cuisson).
Ils ne sont pas modifiés ici (pas de recuit global, pas de publication).

Preuve : `runtime/preuve_tapis_rond_marowak_8124.png` (référence / aperçu
éditeur / calque `Sol` moteur).

## 17. (REMPLACÉ PAR §18) Jolly Roger Marowak — 3 propositions, tapis à la taille d'origine

« faut que ce soit comme un jolie roger une skelebon logo a l'efigi de ce
pokemon et faut que le tapis soit la meme taille que l'ancien stp », puis
(choix `ask_user`) : « utilise ton generateur stp regarde les tapîs de
guild reverie au centre c un tropius nous ca doit etre un marowak » et
« propose les 3 version ». Le §16 (tapis rond) est remplacé : le tapis
avait rétréci, et l'emblème n'était pas un Jolly Roger.

`jolly_marowak_8124.py` (le générateur, pas de génération d'image du projet) repart
du backup `ancien_tapis_central.png.avant-marowak.bak` : **ovale 257×126
exact**, même rouge (`arr[40:80,75:95]`), même bordure, mêmes 2 fauteuils
et 6 disques cuits dedans, posé en `(216,184)`. Seule la zone de l'ancien
crâne + tibias `ZONE=(92,28,167,94)` est nettoyée puis remplacée par un
emblème doré centré, comme les tapis de guilde Réverie portent leur
emblème au centre (Tropius → ici Marowak). Grille 25×22 cellules 3×3,
palette `L/H/S/O/D` du tapis (+ 3 tons verts nets pour les flammes de C),
aucun flou ni dégradé.

3 propositions (fichiers `runtime/propositions_jolly_marowak/` et planche
`runtime/propositions_jolly_marowak.png`) :
- **A `os_croises`** : crâne Marowak 3/4 tracé de `image-28.png` (56×60 →
  48×52) + deux os croisés à molettes dorées ;
- **B `face_os`** : crâne de face humanoïde (orbites ovales, arcade, nez,
  mâchoire à dents, 2 pointes), **zigzag sombre de Marowak sur l'œil
  gauche** + os croisés : le plus « Jolly Roger » classique ;
- **C `os_massue`** : crâne 3/4 + os-massue diagonal + petites flammes
  vertes d'Alola aux deux extrémités.

`--version A|B|C` installe la version choisie : `ecrire_assets()` (tapis +
4 variantes teintées) puis restauration des banques/grounds depuis
`.sauvegardes_marowak/` et `recuire_moteur()` de §16 (`composer()` de
`construire_marche_v3`, 528 cellules `Sol` par ground / 2640 au total,
1062 cellules partagées scindées). Le fichier
`editeur-complet/.version_jolly_marowak` mémorise la version. **A est
installée par défaut** (cohérent avec le choix `trois_quarts` précédent) ;
`python3 jolly_marowak_8124.py --version B` (ou C) bascule en une commande.

Vérifié (version A) : `Sol` cadré `(216,184)-(473,310)` == `composer(amb)`
== fond `_sans-eau <amb>` + variante teintée, **diff 0.0** sur 5 banques /
4 ambiances ; les 4 autres calques identiques et 0 pixel changé hors
rectangle ; grounds : seules 528/528/2/2/2 lignes `TexLoc/X`, 13
`MapChars`, 4704 obstacles ; variantes = `teinte(base)` (4/4) ;
disposition `19:57:26`, sha `3338cd14d270`, 66/3010/0/13/`aube` ;
`curl 8124` tapis et variante `aube` 200 et identiques au disque ;
`HEAD c509756`, aucune publication ni commit. Réserve inchangée : hors
rectangle, petits écarts préexistants de la cuisson v3 (bande
`tapis_assorti_*`, `y=128..175`).

Preuves : `runtime/propositions_jolly_marowak.png` (3 versions),
`runtime/preuve_jolly_marowak_A.png` (A : éditeur ↔ moteur).

## 18. Générateur d'image : référence salle des missions, version C installée

Correction explicite : « non mai utilise ton generateur d'image regarde la
référence du tapis de la salle des mission de la guilde d'reverie ». Le §17
(script Python de pixel art, référence `Guilde_Imm_tapis_embleme_rubis.png`)
est écarté : la source doit être l'outil de **génération d'image** et le
tapis de la **salle des missions** (candidat
`assets/mobilier/destiny-autres/Guilde_Imm_tapis_quetes_sans_oeuf.png` :
champ vert, bordure ornementale, emblème doré centré « croix dans un
losange + 4 petits carrés d'or » ; zoom `/tmp/guilde_quetes_zoom.png`).
Le Tropius cité par l'utilisateur n'est pas visible sur ce zoom : aucun
Tropius n'est affirmé.

1re fournée (`runtime/genere_ia_jolly/`, 832×1265) : 3 visuels ovales
verticaux avec mobilier. Retour : « genere sans la table et la chaise stp
la seconde génération a le bon embleme mais faut un outline noir pas jaune
stp ». La 2e (`B_face_os.png`, crâne de FACE à 2 pointes + zigzag sombre
sur l'œil gauche + os croisés) est donc la bonne forme d'emblème, avec
**contour NOIR** au lieu du liseré jaune/or.

2e fournée (`v2_A/B/C_emblemes_seul.png`, 1456×720 paysage 2:1) : 3
propositions **sans aucun mobilier**, emblème B au centre, contour noir,
bordures/ornementations variées (A bordure or ; B anneau interne + 4 pointes
d'or ; C double bordure + emblème compact). Planche
`runtime/propositions_jolly_marowak_IA_v2.png`. Choix `ask_user` :
**« version C stp »** et **« Les retirer aussi »** : les 2 fauteuils et les
6 disques cuits dans l'ancien ovale ne sont PAS conservés dans la version
installée (contrat §16/§17 « 2 fauteuils + 6 disques conservés » levé
explicitement par l'utilisateur).

`jolly_marowak_ia_v2.py` : réduction LANCZOS du visuel **produit**
`v2_C_emblemes_seul.png` vers 257×126 puis **quantification dure** sur
6 couleurs : rouge d'origine `(110,34,37)`, 3 tons d'or/os
`(243,214,151)/(219,178,115)/(162,99,55)`, **noir de contour** `(24,18,20)`,
brun du zigzag/bordure `(80,48,32)`. Le damier/blanc du fond devient
`alpha=0` (masque binaire) : aucun flou, aucun dégradé, aucune
semi-transparence, pixel art net. `ecrire_assets()` (tapis + 4 variantes
`teinte()`) puis `recuire_moteur()` de §16, **sans restauration des
banques** (les cellules déjà scindées au §17 restent en place).

Résultats : 2640 cellules `Sol` recuites / 5 grounds, **0 cellule
scindée** ; banques `_jour 7392`/`_aube 6426`/`_crepuscule 6474`/
`_nuit 6494` ; `Sol` cadré `(216,184)-(473,310)` == `composer(amb)`,
**diff 0.0** 5/5 (éditeur ↔ moteur) ; variantes = `teinte(base)` ;
disposition intacte sha `3338cd14d270`, mtime `2026-12-30 19:57:26`,
66/3010/0/13/`aube` ; `curl 8124` tapis 200 / 5260 octets, variante
`aube` 200 / 5402 octets, `index` 200, tapis servi == asset ;
`HEAD c509756`, aucun commit, push ni publication.

`.version_jolly_marowak` = `IA_v2_C`. Preuves :
`runtime/genere_ia_jolly/` (sorties du générateur, 3 + 3),
`runtime/genere_ia_jolly/v2_C_installe_257.png` (asset quantifié),
`runtime/propositions_jolly_marowak_IA_v2.png` (3 versions),
`runtime/preuve_jolly_marowak_IA_v2_C.png` (éditeur ↔ moteur + asset).

## 19. Reprise du crâne Marowak : étoile sur le front, sans flammes

Nouvelle référence `uploads/image-29.png` (crâne Marowak de face, flammes
turquoise) : « pour la référence de marowak regenere sans les flamme stp ».
3 visuels `runtime/genere_ia_jolly/v3_Marowak_{A,B,C}.png` (générateur
d'image, paysage 2:1, aucun mobilier, **aucune flamme/teal/vert**, contour
noir, ovale rouge + bordure or). Retour : « la premiere proposition est bien
mais la marque est pas la bonne recommence stp! » + `uploads/image-30.png`
(Jolly Roger Marowak avec **étoile sombre à 5 branches sur le front**, et
flammes vertes). La marque attendue est donc l'étoile, pas le zigzag/flèche
des v3.

`v4_Marowak_etoile.png` : reprise de la proposition A (crâne symétrique de
face, 2 pointes, orbites angulaires, long museau, os croisés) avec l'étoile
noire centrée sur le front, toujours **sans flammes**, sans mobilier,
contour noir, même ovale 257×126. Installée via
`python3 jolly_marowak_ia_v2.py <visuel.png> --tag <tag>` (le script accepte
maintenant `--source`/`--tag`) : même quantification dure 6 couleurs,
`ecrire_assets()`, `recuire_moteur()`.

`IA_v4_etoile` : 2640 cellules `Sol` / 5 grounds, 0 scindée, banques
inchangees (7392/6426/6474/6494), `diff 0.0` éditeur ↔ moteur 5/5,
disposition sha `3338cd14d270` intacte, `HEAD c509756`, aucune publication.
`.version_jolly_marowak` = `IA_v4_etoile`. Preuves :
`runtime/genere_ia_jolly/IA_v4_etoile_installe_257.png`,
`runtime/preuve_jolly_marowak_IA_v4_etoile.png`.

En attente (demande du même échange) : « récupére les table de café en
colorie marron foncé avec la nape aussi et les chaise assortie » — source
exacte des sprites à confirmer (catalogue PMU/`reverie`/ZIP guilde du
Drive), aucune disposition modifiée pour ce point.

## 20. Tapis NOIR + emblème skull Marowak BLANC, sans ombre ni relief

« pour l'embleme retire les ombre c un tapis on doit pas avoir l'impression
que la tete de marowak du jolie roger soit en relief et fait une version
tapis noir et l'embleme skull marowak en blanc stp ». L'emblème doit être
**PLAT** (brodé/imprimé sur tissu) : aucune ombre, aucun biseau, aucun ton
intermédiaire de modelé.

`v5_tapis_noir_emblème_blanc.png` (outil de production du projet, références
`uploads/image-30.png` pour l'étoile et `v4_Marowak_etoile.png`) : ovale
noir, fine bordure gris sombre, skull Marowak Jolly Roger **blanc pur**
(étoile noire sur le front, os croisés), pas de flammes, pas de mobilier,
pas de relief. `jolly_marowak_noir_blanc_8124.py` réduit en 257×126 puis
quantifie **durement sur 3 tons** : `(22,18,20)` noir, `(250,250,250)`
blanc, `(72,68,70)` gris de bordure ; le damier du fond est supprimé par
composante connexe touchant le bord (le blanc de l'emblème, entouré de
noir, reste opaque). Aucun dégradé / dither / antialiasing.

Installée : `ecrire_assets()` + `recuire_moteur()`, 2640 cellules `Sol` /
5 grounds, 0 scindée, banques 7392/6426/6474/6494, `diff 0.0` éditeur ↔
moteur 5/5, 3 couleurs exactement sur l'asset, disposition sha
`3338cd14d270` intacte, `curl 8124` 200/200/200 (tapis 2334 octets,
variante aube 2432), HEAD `c509756`, aucune publication.
`.version_jolly_marowak` = `IA_v5_noir_blanc`. Preuves :
`runtime/genere_ia_jolly/IA_v5_noir_blanc_installe_257.png`,
`runtime/preuve_jolly_marowak_IA_v5_noir_blanc.png`.

Réserve : les variantes d'ambiance appliquent `teinte()` comme à tout le
mobilier, donc le blanc devient très légèrement rosé à l'aube et chaud au
crépuscule (cohérent avec le rendu du reste de la map) ; l'asset de base
reste blanc pur.

Tables de café (demande « regarde dans les objet du café », choix
`catalogue_seul` = récupérer sans placer) : exploration des « objets du
café » — `Reverie_Cafe_Objects.tile` == `Town_Town_Cafe_Objects.tile`
(629 cellules, 432×320 : tables-rondins jaunes, comptoir, tapis vert),
`..._Under`/`..._Over`, `Reverie_Cafe_Inn_Objects.tile`, `SpindaCafe1/2.tile`,
`assets/mobilier/reverie-réverie/town_cafe_*.png` (25 sprites), catalogue
PMU (`Mob_085` noyer sombre, `Mob_086` nappée de blanc, `Mob_094` bureau +
chaise). Aucun ensemble « tables marron foncé + nappe + chaises assorties »
identifié formellement : à confirmer avec l'utilisateur avant tout ajout au
catalogue. Planches : `runtime/candidats_tables_cafe.png`,
`/tmp/town_cafe_zoom.png`, `/tmp/cafe_tiles/*_atlas.png`.

## 21. Nettoyage des éclats clairs + aperçu tables nappe rouge

« ta des pixel blanc sur le carpet dans le noir corrige et je veux voir
l'apercu des table avec nape rouge et chaise stp ».

**Correctif** : le gris de bordure/anneau interne du §20 produisait 810 px
gris (dont 43 éclats épars à `r=0.86..0.89` et 135 composantes) visibles
comme « pixels blancs » dans le champ noir. `jolly_marowak_noir_blanc_8124.py`
passe à **2 couleurs** : `(22,18,20)` noir, `(250,250,250)` blanc (étoile et
orbites sont désormais du noir du tapis) ; les 5 derniers éclats blancs du
bord (`r>0.5`) sont repoussés en noir. Résultat : **blanc hors emblème = 0**,
2 couleurs exactement, champ noir parfaitement uni, toujours plat (aucune
ombre/relief). Recuit : 2640 cellules `Sol` / 5 grounds, 0 scindée,
`diff 0.0` éditeur ↔ moteur 5/5, 4 variantes `teinte()`, disposition sha
`3338cd14d270` intacte, `curl 8124` tapis 200 / 1657 octets, HEAD `c509756`,
aucune publication. `.version_jolly_marowak` = `IA_v5_noir_blanc_net`.
Preuve : `runtime/preuve_jolly_marowak_IA_v5_noir_blanc_net.png` ;
asset `runtime/genere_ia_jolly/IA_v5_noir_blanc_net_installe_257.png`.

**Aperçu tables** (demandé, choix `catalogue_seul` : aucun placement, aucun
catalogue ni asset du jeu modifié) : `apercu_tables_cafe_8124.py` produit
`runtime/apercu_tables_cafe/apercu_table_nappe_rouge_chaise.png` (1600×1050)
et `table_nappe_rouge.png`. Table `Guilde_PMU_Mob_086` (nappe blanche)
teintée en **10 tons plats de rouge** par échange de palette pixel à pixel,
pieds marron foncé conservés ; chaise assortie `Mob_083` (velours rouge +
bois sombre) ; table marron foncé `Mob_085` ; mise en scène (table + 2
chaises) sur un crop réel du fond `_sans-eau` aube ; bandeau des objets du
café (`reverie_town_07`, `town_cafe_dojo_04`, `town_cafe_inn_12`,
`town_cafe_inn_11`). Aucun flou ni génération du projet sur ces sprites.

## 22. Récupération des tables de BASE du marché noir + bûches-chaises

Correction : « je te parlais des table de base du marché noir faut les
récupérer avec leurs petite buche la qui sont des chaise aussi ». Les
candidats du §21 (PMU/Café Métano) n'étaient pas la bonne source : il
s'agit de la section **« PMDO — Objets de base »** du catalogue, c'est-à-dire
les objets de base du marché noir :
`pmdo_objet_stump_table` (47×44), `..._indoors` (47×48),
`pmdo_objet_stump_chair` (14×15), `..._indoors` (14×16) = les **petites
bûches qui servent de chaises**, `pmdo_objet_logs_small` (23×22),
`..._large` (29×40), `..._stacked` (48×47).

`recuperer_objets_base_8124.py` :
- copie les 7 sprites nets (déjà transparents, aucune retouche ni flou) dans
  `runtime/objets_base_marche_noir/` + `manifeste.json` (ids, noms, tailles,
  `col`, section catalogue, chemins) ;
- cuit **28 variantes d'ambiance** (7 × jour/aube/crépuscule/nuit) dans
  `assets/amb/<amb>/mobilier/pmdo-objets/` avec les gains canoniques de
  `servir_editeur_8124.py` — `srcAmb()` ne dépend plus de la cuisson à la
  demande pour ces objets ;
- produit l'aperçu `apercu_tables_base_et_buches.png` (1600×1050) : les 7
  sprites ×5, mise en scène sur un crop réel du fond `_sans-eau` aube
  (1 table + 4 bûches-chaises + tas de bûches), et les 4 teintes d'ambiance.

Choix `catalogue_seul` respecté : **aucun objet placé**, `catalogue.json` et
le `CATALOG` de `index.html` inchangés (les 7 entrées y étaient déjà),
`disposition_validee_8124.json` sha `3338cd14d270` intacte, aucune banque
moteur recuite, `curl 8124` 200 sur base + variantes, HEAD `c509756`,
aucune publication.

## 23. Motifs PMD répétés + extrémité blanche et zigzag

« Tu vois les extremité de tapis des tapis pmd et les motif je veux la meme
chose ici les motif de l'image 2 partout sur le tapis et l'extremité de
l'image 1 dans blanc et zigzag etc » (`uploads/image-31.png` 23×75 =
extrémité, `uploads/image-32.png` 21×24 = motif). Reproduction **pixel à
pixel** des références, aucun outil de production du projet, aucun flou ni dégradé :

- image-32 : masque binaire des pixels bleu foncé = motif « château/créneaux »,
  tuilé en période 21×24 sur **tout le champ** en gris tissé `(95,92,95)`,
  sauf une ellipse nette `(rx=44, ry=36)` autour de l'emblème ;
- image-31 : frange claire rayée (x=0..9) -> rayures radiales blanches de
  3 px sur les 2 px extérieurs + liseré blanc à `d=3` ; méandre/zigzag
  sombre (x=10..22) -> projeté en blanc sur `d=4..10` selon l'abscisse
  curviligne de l'ovale (périmètre ≈ 630 px, `s % 75`) ;
- emblème Jolly Roger Marowak blanc reposé au centre par-dessus.

`motifs_tapis_pmd_8124.py` : `distance_transform_edt()` pour les bandes,
`ecrire_assets()` + `recuire_moteur()`. **3 tons plats** : noir `(22,18,20)`,
gris tissé, blanc `(250,250,250)` ; hors ovale remis en noir (aucun pixel
blanc dans la zone transparente). Tapis 257×126 en (216,184), ovale/alpha
d'origine, pas de mobilier, pas de flammes, pas d'ombre/relief.

`v6_motifs_pmd` : 2640 cellules `Sol` / 5 grounds, 0 scindée, banques
7392/6426/6474/6494, `diff 0.0` éditeur ↔ moteur 5/5, 4 variantes
`teinte()`, disposition sha `3338cd14d270` intacte, `curl 8124` tapis 200 /
5361 octets, `aube` 200 / 5905, `index` 200, HEAD `c509756`, aucune
publication. `.version_jolly_marowak` = `v6_motifs_pmd`.
Preuves : `runtime/genere_ia_jolly/v6_motifs_pmd_installe_257.png`,
`runtime/preuve_motifs_pmd_v6.png`.

## 24. Retour au tapis CIRCULAIRE + motifs fins

« non les motif sont trop gros regenere stp et c trop grosier etc » puis
« faut que ce soit proche de l'ancien tapis cerculaire et les motif et faut
que le cercle stp ». Le gabarit du §16 est repris : **cercle R=52** centré sur
(128,63) de l'asset 257×126 en (216,184) — donc un tapis rond, plus l'ovale
allongé — avec l'anneau intérieur pointillé et les 8 petites croix qui
rappellent l'ancien tapis circulaire.

Le outil de production du projet a servi une fois de repère de finesse
(`runtime/genere_ia_jolly/v7_motifs_fins.png`), l'installation reste
procédurale et pixel à pixel depuis `image-31`/`image-32` :
créneaux réduits 21×24 -> **7×8** avec gouttières noires (817 px gris),
frange 1 px / liseré 1 px / zigzag 1 px à période 12 le long du cercle,
anneau intérieur, emblème Jolly Roger blanc au centre, zone nette resserrée
(30×26). 3 tons plats `(22,18,20)`, `(76,74,76)`, `(250,250,250)` ; aucun
flou, dégradé, ombre, relief, mobilier ni flamme.

`v9_circulaire_motifs_fins` (`tapis_circulaire_motifs_fins_8124.py`) :
2640 cellules `Sol` / 5 grounds, 0 scindée, banques 7392/6426/6474/6494,
`diff 0.000` éditeur ↔ moteur 5/5, 4 variantes `teinte()`, `curl 8124` tapis
200 / 3005 octets, aube 200 / 3048, index 200 / 1790906. Disposition
`3338cd14d270` (66/3010) intacte, HEAD `c509756`, aucune publication.
Preuves : `runtime/genere_ia_jolly/v9_circulaire_motifs_fins_installe_257.png`,
`runtime/preuve_circulaire_motifs_fins_v9.png`.

## 25. Taille de l'ancien carpet, design fin conservé

« faut quee ce soit plus grand stp comme l'ancien carpet et parfait sinon »
→ `ask_user` « Comme l'ancien tapis ». Retour à **l'ovale complet 257×126**
(alpha de l'ancien carpet, 23889 px au lieu des 8497 du petit cercle v9),
soit ~2,8× la surface, sans rien changer d'autre :
créneaux fins 7×8 en gris, frange/liseré/zigzag blancs 1 px le long de
l'ovale (abscisse curviligne ≈ 630 px), **cercle intérieur** parfait R=50
pointillé + 8 croix, emblème Jolly Roger blanc au centre. 3 tons plats,
`out[~alpha]=NOIR`, aucun flou/ombre/relief/mobilier.

`v10_ancien_gabarit_motifs_fins` (`tapis_ancien_gabarit_motifs_fins_8124.py`) :
2640 cellules `Sol` / 5 grounds, 0 scindée, banques 7392/6426/6474/6494,
`diff 0.000` éditeur ↔ moteur 5/5, 4 variantes `teinte()`, `curl 8124` tapis
200 / 4186 octets, aube 200 / 4252, index 200 / 1790906. Disposition
`3338cd14d270` (66/3010) intacte, HEAD `c509756`, aucune publication.
Preuves : `runtime/genere_ia_jolly/v10_ancien_gabarit_motifs_fins_installe_257.png`,
`runtime/preuve_ancien_gabarit_v10.png`.

## 26. Broderie fermée, cercle complet, champ noir uni

« ya des endroit pas fermé par le brode en blanc et le premier cercle est pas
complet ta des petit trou et retire les petit motif de trace gris sur le noir
au final » (crop `uploads/image-33.png`, bord haut).

Cause des trous : l'ovale de l'ancien carpet est **rogné** en haut/bas de
l'asset ; `distance_transform_edt(alpha)` ne voyait pas ces bords et la
broderie s'interrompait. `tapis_broderie_fermee_8124.py` calcule l'EDT sur
l'alpha **paddé** d'1 px (`np.pad(alpha,1)` puis `...[1:-1,1:-1]`) : les
bords rognés deviennent de vrais contours, la broderie forme une boucle
fermée. Liseré continu 2 px + zigzag 1 px (plus de dents pointillées),
**anneau intérieur R=50 continu** (plus de pointillés ni de petits trous),
8 croix conservées, emblème Jolly Roger blanc plat au centre.

**Tous les motifs gris sont retirés** : champ noir uni, retour à 2 tons
`(22,18,20)` / `(250,250,250)` (20045 noirs / 3844 blancs dans l'alpha),
`out[~alpha]=NOIR`, aucun flou/ombre/relief/mobilier.

`v11_broderie_fermee` : 2640 cellules `Sol` / 5 grounds, 0 scindée, banques
7392/6426/6474/6494, `diff 0.000` éditeur ↔ moteur 5/5, 4 variantes
`teinte()`, `curl 8124` tapis 200 / 2982 octets, aube 200 / 2948, index 200 /
1790906. Disposition `3338cd14d270` (66/3010) intacte, HEAD `c509756`,
aucune publication. Preuves :
`runtime/genere_ia_jolly/v11_broderie_fermee_installe_257.png`,
`runtime/preuve_broderie_fermee_v11.png`.

## 27. Récupération des tables à nappe rouge + 3 chaises chacune

« tu vois les table de la derniere version du marché noir avec les nape rouge
et les trois chaise de chaque tu peux les récupérer stp ? »

Ce sont les meubles de l'**ancien carpet** du Marché noir conservé dans
`assets/mobilier/ancien/ancien_tapis_central.png.avant-marowak.bak` :
**2 tables nappées de rouge** et **3 tabourets/chaises rouges autour de
chacune** (6 chaises), soit 8 sprites. `recuperer_tables_nappe_rouge_8124.py`
reprend `decorations()` du §16 (retrait du champ rouge de l'ovale, points de
broderie, éclats), puis sépare les ombres qui se touchent par partition au
centre le plus proche (Voronoi normalisé) : découpe pixel à pixel, aucun flou
ni outil de production du projet.

Dimensions : tables 52×49 et 51×49 ; chaises 21×22 / 23×22 / 21×23 /
21×22 / 23×23 / 23×23. Section catalogue « Marché noir — ancien sol
(tables nappe rouge + 3 chaises) », `assets/mobilier/ancien-nappe-rouge/`,
`col` renseigné, `source_dir` = sauvegarde d'origine.

**`catalogue_seul`** : 8 entrées ajoutées à `catalogue.json` ET au
`const CATALOG` de `index.html` (4400 -> **4408**, insertion avant le `];`
final de la ligne, pas sur l'ancre `}];` qui tombe dans le dernier objet),
+ **32 variantes d'ambiance** (gains canoniques), manifeste et aperçu
1600×1050. **0 placement**, `disposition_validee_8124.json`
`3338cd14d270` (66/3010) intacte, banques moteur non recuites, tapis
`v11_broderie_fermee` inchangé, HEAD `c509756`, aucune publication.
`curl 8124` : table 200 / 3015, chaise 200 / 979, aube 200 / 3025,
nuit 200 / 1117, index 200 / 1795194.

Livrables : `runtime/tables_nappe_rouge_marche_noir/` (8 PNG,
`manifeste.json`, `apercu_tables_nappe_rouge_3_chaises.png`).

## 28. Nettoyage des 8 sprites (sans ombre ni résidus) + recherche des tuiles indépendantes

« tes proposition sont mauvaise juste tu peux nettoyer les sprite recuperer
sans l'ombre et [les] résidus de l'ancien tapis / ou retrouvé les tuile
independante du tapis ? »

Les 2 propositions `generate_image` sont **rejetées** (non installées) :
`genere_ia_jolly/table_nappe_rouge_propre_IA.png` et
`chaise_rouge_propre_IA.png` (redessin hors palette PMD, coussin vu de face).
`nettoyer_tables_nappe_rouge_8124.py` reprend uniquement les 8 PNG de §27 et
trie les couleurs de l'ancien carpet pixel à pixel :

* ombre portée bordeaux/marron sous chaque meuble, croissant sombre sous la
  table (repère : le liseré d'or horizontal est le vrai bas de la nappe,
  tout ce qui est dessous part) ;
* lignes 1 px de broderie/zigzag, éclats orangés, points bruns qui touchaient
  la découpe Voronoï (palette de la chaise la plus propre = 14 couleurs,
  cœur elliptique, éjection des spurs) ;
* RGB fantômes des pixels transparents ;
* **conservés** : nappe rouge + 2 galons or, frange rouge sous la nappe,
  liseré d'or du bas, côtés en bois, coussin rouge, cerclage or, corps de
  rondin ; micro-trous internes rebouchés au pixel gardé le plus proche.

Mêmes 8 IDs / mêmes dimensions ⇒ `catalogue.json` et `const CATALOG` restent
à **4408**, aucune modification. 32 variantes d'ambiance recalculées,
manifeste enrichi (`nettoyage`), backup des 8 bruts dans
`runtime/tables_nappe_rouge_marche_noir/avant-nettoyage/`, nouvel aperçu
`apercu_tables_nappe_rouge_nettoyees.png` (1600×1050). Alpha : tables
1233/1224 px, chaises 195 px (209 pour `d_droite`) ; 0 RGB fantôme ; `curl
8124` table 200/1342, chaise 200/544, aube 200/1324, nuit 200/516.

**Tuiles indépendantes : introuvables.** Recherche menée sur les 2594
`.tile` de HEAD (dont 283 banques candidates objets/mobilier/café/guilde/PMU
scannées cellule par cellule, signature « rouge nappe + galon or »), les
banques locales `runtime*/` et `avant-dispo`/`avant-v2`, les planches
`Destiny_Guilde_Immobilier_{Objets,Ombres}.png`, les atlas café/auberge
(`Reverie_Cafe_Objects`, `Reverie_Inn_Objects`, `Reverie_Town_Cafe_Objects`,
`ReverieGen_cafe`, `shady_shop`) et les `PMU_*/Decoratifs_*` : aucun sprite
isolé de ces tables/chaises. L'entrée de catalogue l'indique :
`source_dir = game/Data/Ground/reverie_marche_noir.rsground (calque Sol,
extrait)` — ces meubles n'existent que dans le **calque Sol composé** de
l'ancienne map (extrait 257×126 = `.avant-marowak.bak`) ; ses tuiles 8×8
(`Destiny_reverie_marche_noir*.tile` 5099/6572/6426 cellules) sont déjà
cuites **avec l'ombre et la broderie dedans**. La cutscene Drive confirme la
forme sans ombre (2 nappes rouges à galons or + 6 tabourets), d'où le choix
du nettoyage des sprites plutôt que d'une recuisson de tuiles.

`catalogue_seul` maintenu : 0 placement, `disposition_validee_8124.json`
`3338cd14d270` (66/3010) intacte, banques moteur non recuites, tapis
`v11_broderie_fermee` inchangé, HEAD `c509756`, aucune publication.

## 29. Correctif « la table le bas est rogné »

Le §28 coupait la table à la ligne du liseré d'or (`keep &= yy <= hem`) en
prenant ce liseré pour le bas du meuble. Faux : sous la nappe il y a un
**piètement en bois** (bande horizontale + support trapézoïdal qui descend
jusqu'à la ligne 46, + 2 points or sur le pied), visible dans
`ancien_tapis_central.png.avant-marowak.bak` et dans la cutscene ; seul le
croissant **bordeaux** autour est l'ombre portée.

`nettoyer_tables_nappe_rouge_8124.py` : suppression de la coupe horizontale,
le tri de couleurs (rouge/or/marron vs bordeaux ombre) suffit ; backup des
bruts préservé (`if not bak.exists()`), bruts restaurés dans le dossier
runtime avant relance. Chaises **inchangées** (195 px, 209 pour `d_droite`) ;
tables passent de 1233/1224 à **1343/1308** px, dimensions et IDs identiques,
ombre et résidus toujours absents, 32 variantes recalculées, aperçu et
manifeste mis à jour, docs/script corrigés.

`catalogue_seul` maintenu : catalogue 4408, 0 placement, disposition
`3338cd14d270` (66/3010) intacte, banques moteur non recuites, HEAD
`c509756`, aucune publication.

## 30. POV / dimensions des tables du Spinda Café + table peaufinée au générateur

« regarde la pov et les dimension d'une table de spinda café dans reverie town »
(fait suite à « utilise ton generateur d'image pour prendre la table et la
peaufiner ya des crop de pixel retiré etc »).

**Relevé de référence** (banques reconstruites cellule par cellule depuis HEAD
et les fichiers Drive) :
* `game/Content/Tile/Reverie_Cafe_Spinda2.tile` == `SpindaCafe2.tile`
  (835 cellules, atlas 560×320) : 2 tables à gobelets **43×43** aux tuiles
  `(194,190)` et `(243,239)` ;
* `Town_Town_Cafe_Objects.tile` == `Reverie_Cafe_Objects.tile`
  (629 cellules, atlas 432×320) : 5 tables rondes **45–46×44**, soit les
  entrées `reverie_town_07..12` du catalogue (`stump_table` 47×44) ;
* `SpindaCafe1.tile` = scène complète, `Reverie_Cafe_Accueil.tile` /
  `Reverie_Cafe_Salle.tile` = sols, `spinda_cafe_dojo.tile` = façades,
  `town_cafe_day.png` = extérieur : pas de sprite de table isolé.
* **POV** = 3/4 dessus, typique PMD : plateau elliptique aplati (~44×32,
  ratio ≈0,73), tranche avant / rebord épais ~8–10 px, 3 pieds courts
  dessous ; **pas** de vue de face carrée. Références sauvegardées :
  `runtime/genere_ia_jolly/reference_table_{spinda,réverie}_cafe_POV.png`.

**Générateur** : `generate_image` avec ces 2 références + la table nettoyée
§29, `offer_options` → **option 2 retenue**
`runtime/genere_ia_jolly/table_nappe_rouge_POV_spinda_IA.png` (2048×2048,
fond gris). `peaufiner_table_IA_8124.py` en extrait la grille logique 48×48
(échantillonnage au centre, k-means 10 tons → palette canonique de l'ancien
carpet, filtre de mode 3×3, rebouchage), répare la ligne brune parasite dans
la nappe et le damier de frange (rayures verticales nettes), puis installe un
sprite **46×44** (gabarit café, 10 couleurs, 1183 px, contour net 1 px,
piètement complet, aucune ombre ni résidu, aucun pixel rogné) pour les 2 IDs.

Mise à jour des 2 entrées dans `catalogue.json` **et** `const CATALOG`
(par accolade de même profondeur, pas le `}` de `col`) : `w=46`, `h=44`,
`col=(2,34,42,9)`, `source_dir`/`note` = générateur option 2 + ancien
carpet. Catalogue toujours **4408**. 32 variantes recalculées, 6 chaises
**inchangées**, backup des tables §29 dans `avant-peaufinage/`, manifeste
enrichi (`peaufinage`), aperçu
`apercu_tables_nappe_rouge_peaufinees.png` (1600×1050).

`catalogue_seul` maintenu : 0 placement, disposition `3338cd14d270`
(66/3010) intacte, banques moteur non recuites, tapis `v11_broderie_fermee`
inchangé, HEAD `c509756`, aucune publication.
