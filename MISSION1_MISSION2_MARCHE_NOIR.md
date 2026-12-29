# Missions 1 à 3 — Marché noir (base tag v0.9.8)

Branche : `mission1-mission2-marche-noir` (depuis le tag `v0.9.8`, commit `8dd052d`).
Ne pas fusionner dans `main` sans test en jeu (voir « Non testé en jeu »).

## Mission 1 — collisions ignorées (commit « Mission 1 »)

Cause racine, côté moteur v0.9.8 : `GroundMap.findWalls` retrouve les murs par
leur `Tags`, mais `AABB.Hit.Resolve` ne résout le heurt que contre
`GroundWall.Bounds`. Or les cellules des grounds du réseau souterrain ne
serialisaient que `{'Tags': …}` : `Bounds` désérialisé à `(0,0,0,0)`, donc
aucune collision aux bons endroits, alors que les contrôles statiques sur les
`Tags` passaient au vert. `GroundMap.OnDeserialized` ne recalcule jamais ces
rectangles.

- `tools/fix_obstacles_bounds.py` (nouveau, reproductible) pose
  `Bounds = {X: 8·gx, Y: 8·gy, Width: 8, Height: 8}` sur chaque cellule des
  grounds concernés, ne touche jamais aux `Tags`, refuse les fichiers dont le
  format ne se réécrit pas à l'identique. Appliqué à `reverie_marche_noir`
  (4704 cellules), `reverie_defile` (2352), `reverie_lacets` (2400) :
  relecture = seuls des `Bounds` ajoutés.
- Braseros du bas bloqués : cellules `(31–34, 42)` et `(50–52, 42)` (pieds des
  trépieds, centres x266/x412). Avant : `Tags=0`, on traversait les jambes par
  le nord.
- `equipe_scene.Suivre(acteur, joueur, restaurer_collision)` : 3e argument
  optionnel ; sans lui, comportement habituel inchangé (suiveur fantôme).
  `souterrain_scene.Init` repasse le héros solide à chaque entrée (filet
  sauvegarde/chargement).
- `reverie_marche_noir/init.lua` : le wrapper `Enter` n'arme plus
  `CutsceneMode(true)` avant `premiere_arrivee` (un `true` posé là restait
  actif si la cinématique sortait tôt : héros/partenaire absents, `SV` nil).
  Un seul `true` (dans `premiere_arrivee`, après ses gardes) et un seul
  `false` (restauration inconditionnelle après le `pcall`).

Écart avec le premier rapport Mission 1 : il annonçait aussi un
`Suivre(partenaire, hero, true)` avec héros+partenaire repassés solides et des
assertions Bounds dans le test. L'arbre livré ne contient pas cette variante :
le partenaire reste suiveur fantôme après la cinématique, conformément à la
décision « comme d'habitude » de l'auteur. Les assertions Bounds ont été
ajoutées au test en Mission 2 (voir ci-dessous).

Non corrigé ici, volontairement : les `pont_reverie_*` présentent le même
défaut (5120 cellules `Tags` seuls ×4) mais leur format JSON n'est pas stable
en aller-retour compact ; ils demandent leur propre migration avant
réparation. Le défaut est documenté, pas maquillé.

## Mission 2 — 4 grounds indépendants (commit « Mission 2 »)

`reverie_marche_noir` (4 calques d'ambiance commutés par script) devient le
repli de compatibilité. Les cartes jouées sont désormais
`reverie_marche_noir_aube`, `_jour`, `_crepuscule`, `_nuit` (même principe que
`pont_reverie_*`), un calque visible chacune :

- `tools/install_marche_noir_4_grounds.py` (nouveau) dérive les 4 fichiers du
  ground historique : mêmes tuiles (banque `Destiny_reverie_marche_noir`
  inchangée), obstacles/Bounds, entités, passages et marqueurs identiques —
  vérifié par égalité profonde et par rendu pixel (frames 0 et animée)
  contre les previews sources des 4 ambiances.
- Logique commune dans `destiny/marche_noir_scene.lua` (`make(moment)`) :
  dialogues, cinématique `premiere_arrivee`, passages et actualités inchangés
  (texte repris mot pour mot de l'ancien script). Sur une variante, seul
  l'effet moteur `SetDestinyAmbiance` est appliqué ; sur le legacy, la
  commutation des 4 calques est conservée telle quelle.
- Migration d'ambiance sur le patron de `falaise_promontoire_*` :
  `SV.Destiny.PassageMarcheNoir {carte, x, y, dir}` + `EnterGroundMap` vers la
  variante du moment, position exacte restaurée à l'arrivée (partenaire
  replacé sur une case libre voisine). Déclencheurs : `Enter`/`GameLoad`
  (sauvegardes legacy incluses), `Update` si un `MomentScenario` change.
  Garde Dev : en accès direct sans scénario
  (`meteo.AccesDirectDevSansScenario`), pas de redirection — le legacy reste
  autonome dans l'éditeur.
- Routage : `souterrain_scene.go()` (destination marché) vise
  `meteo_reverie.CarteMarcheNoir()` ; pendant l'intro en cours, la variante
  crépuscule est forcée (comportement d'origine). Première arrivée :
  marqueur `arrivee_sud` inchangé.
- Zone : les 4 variantes sont ajoutées **en fin** de `GroundMaps` de
  `reverie.json` (reverie_marche_noir conserve l'index 17) ; `index.idx`
  est resynchronisé à l'identique. Les anciennes sauvegardes sur
  `reverie_marche_noir` entrent sur le legacy puis migrent vers la variante
  du moment, position conservée.

## Validation faite (fichiers, hors jeu)

- `tools/tests/test_marche_noir.py` : **vert** — rendus des 4 ambiances
  (legacy + 4 variantes, frames 0/animée) identiques aux previews,
  obstacles/Bounds des 7 cellules de braseros + empreintes, BFS
  entrée→retour et accès marchands/Crocorible, égalité profonde
  variantes/legacy, zone/index, scripts et gardes `CutsceneMode`.
- `tools/install_marche_noir_4_grounds.py` : génération + relecture OK.
- `tools/fix_obstacles_bounds.py --check` : 0 cellule sans Bounds sur les
  7 grounds (réseau + 4 variantes).
- Lua (lupa) : syntaxe des scripts touchés OK ; harnais mocké du module
  partagé : 18 vérifications (redirections legacy/variantes, restauration de
  position exacte héros+partenaire, garde Dev, forçage crépuscule pendant
  l'intro, `CutsceneMode` true→false, migration `Update` sur
  `MomentScenario`, `GameLoad`).
- `tools/validate.py` : exécuté sur l'arbre partiel de travail — aucune
  erreur nouvelle sur les fichiers touchés (les erreurs restantes sont des
  fichiers absents de l'arbre partiel). **À relancer sur le dépôt complet
  avant merge.**

## Non testé en jeu (à faire dans PMDO Dev)

- Héros **et** partenaire contre chaque mur/comptoir/brasero, dans les
  4 ambiances, avant/après la cinématique de première arrivée.
- Sauvegarde/chargement sur chaque variante **et** sur l'ancien
  `reverie_marche_noir` (migration + position), après cinématique.
- Couloirs du Défilé/des Lacets avec le partenaire redevenu suiveur au marché.
- Changement de moment (`MomentScenario`) pendant la visite du marché.
- Ponts `pont_reverie_*` : toujours sans Bounds (migration séparée requise).

## Mission 3 — stands indépendants, marchands sur tapis derrière le comptoir

Sur le modèle des comptoirs Kecleon de Réverie Town et des objets PMU du
dépôt (correction de l'auteur : les marchands sont sur un tapis derrière le
stand, le joueur interagit en venant devant) :

- Les bustes peints dans les tuiles et les comptoirs d'origine sont retirés
  du fond : chaque rectangle de stand (`tools/install_marche_noir_stands_m3.py`,
  reproductible et idempotent) est reconstruit en miroir depuis les bandes
  de grotte opaques voisines, ligne par ligne. Les tuiles hors rectangles
  sont inchangées ; les obstacles ne sont pas modifiés.
- Par marchand (Ectoplasma, Corboss, Mimikyu), 3 objets indépendants,
  déplaçables dans l'éditeur :
  * tapis à emblème PMU (`Guilde_Imm_tapis_embleme_*`, déjà au dépôt) ;
  * buste frontal en objet `Destiny_Marche_Buste_*` (nouveaux `.dir`
    emballés depuis les PNG fournis par l'auteur, format projet vérifié) ;
  * comptoir PMU `Guilde_PMU_Cpt_*` (déjà au dépôt), tactile : le toucher
    depuis le sud déclenche le dialogue du marchand
    (`brancher_comptoir` dans `destiny/marche_noir_scene.lua`).
- Les MapChars des marchands sont repositionnés derrière leur buste :
  masqués par le sprite du buste, ils restent les acteurs des dialogues
  (portrait par espèce) et de la cinématique d'arrivée.
- Même traitement sur les 5 grounds (legacy + 4 variantes) ; les objets
  sont statiques, l'ambiance reste portée par les tuiles et l'effet moteur.

Validation fichiers : aperçus composites jour/nuit relus visuellement
(marchands sur tapis, comptoirs devant, fond sans trou) ;
`tools/tests/test_marche_noir.py` vert (rendus masquant les rectangles
reconstruits, obstacles inchangés, objets et format `.dir` vérifiés) ;
harnais Lua mocké 20/20 (dont toucher de comptoir → dialogue).
**À tester en jeu** : le rendu réel des objets (ancrage/DrawOffset,
ordre de dessin buste/comptoir, masquage des marchands), l'interaction
au toucher du comptoir, et la cinématique de première arrivée face aux
nouveaux stands. Le remplissage miroir du fond est une reconstruction
v1 à polir dans l'éditeur si besoin. Braseros, tables et la table de
Roublenard restent en tuiles (phase suivante).

Missions 4 (pixels parasites) et 5 (cinématique) non entamées par cette branche.
