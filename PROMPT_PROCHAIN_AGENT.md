# Prompt / consignes — prochain agent (collisions des cartes + cutscenes)

Branche de travail : `fix/collisions-cartes-rive-marche` (dépôt PMDO-Destiny). **État git (2026-12-27)** : commits `3f107036`/`6c23013b` + commit de mise à jour de ce prompt (« Marché noir : cinématique d'entrée retravaillée de zéro (v14) + consignes collisions/cutscenes », 42 chemins cumulés vérifiés par diff sur `fix/collisions-cartes-rive-marche`), **pushés via token GitHub le 2026-12-27**. Bundle portable de secours : `PMDO-Destiny_commit_3f10703.bundle` (dossier `etang_video/` du workspace) → dans un clone local : `git fetch <bundle> fix/collisions-cartes-rive-marche` puis `git push origin fix/collisions-cartes-rive-marche`. Astuce plomberie si le clone est aussi sparse+partiel : `build_tree_commit.py` (même dossier) construit arbre/commit sans fetch ni scan du worktree.
Ne pas toucher à la release 0.9.7 publiée sans demande explicite de l'utilisateur.
Tout le travail de capture/aperçu est **local** (runtime dans `/home/user/build/runtime-0.9.4/PMDO-Destiny`, vidéos dans `/home/user/etang_video`, aperçu unique `/home/user/apercu_v8_097` port 8006) : ne jamais committer le runtime, les vidéos, `/tmp` ni les marqueurs harnais.

## 1. Priorité immédiate — collisions logiques des tuiles (à checker par layer)

Cartes concernées en premier : `reverie_marche_noir`, `etangdudoyen_jour|aube|crepuscule|nuit` (et par extension `reverie_defile`, `reverie_lacets`, rives/promontoire si le même défaut y est vu).

Constat utilisateur : **les collisions ne sont pas les bonnes**. Les objets-tuiles n'ont pas de collision logique cohérente avec le visuel. À faire, carte par carte :

1. Lire le `.rsground` (JSON) : layers `Sol`, `Eau`, `Premier plan`, champ `obstacles` (`Tags` 1 = bloqué, `Bounds` 8×8 par case, grille en `[x][y]`).
2. Pour chaque case, la collision doit suivre ce qui se voit :
   - **Bloqué (Tags=1)** : murs, falaises/rochers, troncs/piliers, comptoirs/étals/tables, caisses/barils pleins, braseros (pied), eau de l'étang hors pierres, tout décor du **Premier plan** qui se traverse visuellement mal (comptoir, auvent bas), personnages-objets fixes des marchands.
   - **Libre (Tags=0)** : sol, tapis, chemins, pierres traversables de l'étang, avant-comptoir côté client, couloirs réellement marchables.
   - Incohérences à traquer : tuile visuelle solide mais Tags=0 (« on traverse le comptoir »), tuile au sol mais Tags=1 invisible (« mur invisible », ex. ancienne pile retirée), collision décalée d'une case par rapport au sprite, décor de Premier plan sans collision alors qu'il cache/est censé bloquer.
3. Vérifier les **boîtes 16×16** des acteurs (héros, partenaire, PNJ, marchands) : elles ne doivent ni commencer dans une case bloquée, ni fermer un couloir nécessaire, ni empêcher le dialogue (le marchand doit rester joignable : le joueur au sud du comptoir, boîte avancée d'1 px vers l'avant, doit toucher la boîte du marchand).
4. Vérifier le **raccord complet** entrée → retour en BFS 8 px (modèle de `tools/tests/test_marche_noir.py::free`) avec les boîtes des `MapChars` comme obstacles. Si un PNJ bloque un passage, le déplacer de quelques cases libres (jamais dans une case bloquée) plutôt que de retirer sa collision au hasard.
5. **Problème visuel confirmé (screenshot utilisateur)** : sur le marché noir, Ectoplasma en (128,160) derrière son comptoir n'est plus que deux yeux et des pieds sous la bande du comptoir (Premier plan rows 19–20). Corriger **sans le déplacer pendant les cinématiques** : soit le placer juste devant la face avant du comptoir (box collée à la face avant, sprite entier visible), soit ajuster la position/layer pour que tête et buste dépassent proprement du comptoir. Mettre à jour `tools/tests/test_marche_noir.py` en conséquence (position attendue, contact dialogue, cases du marchand) et re-vérifier le BFS.
6. Ne **jamais** « réparer » un trajet en ajoutant/retirant une collision sur un Pokémon : en cutscene, les positions scriptées doivent rester celles prévues. On corrige la carte (Tags/positions), pas les boîtes des acteurs en scène. Partenaire suiveur = non-bloquant (`CollisionDisabled=true` après `Suivre`, comportement validé) ; héros = collisions réactivées à l'entrée de carte (`hero.CollisionDisabled=false` dans `Init`).

## 2. Cutscenes Étang + marché noir — appliquer le guide Réverie

Références à relire avant de toucher au moindre staging :
- Guide : `/home/user/cine_guide/guide_paras.txt` (copie de `/home/user/google_drive/Cutscene Scripting Guide`).
- Scènes validées du projet à imiter : `game/Data/Script/destiny/etangdudoyen_scene.lua` (première visite), `guilde_cliff_scene.lua` (enrôlement), helpers `cinematique.lua` (`Dire`, `TournerGroupe`, `RegarderGroupe`, `Emote`, `Respirer`).

Standards à appliquer partout (les deux cutscenes) :
- **Caméra** : acteurs principaux au centre ou juste au-dessus de la boîte de dialogue ; panoramiques **horizontale d'abord, puis verticale**, vitesse constante 1–2 px/frame, aucune dérive sur l'autre axe ; attention au clamp caméra aux bords de carte (EdgeView Clamp) — déplacer les acteurs dans le cadre plutôt que forcer la caméra.
- **Déplacements** : vitesse standard 1 px/frame (1,5 énergique, 0,5 fatigué) ; chemins en **8 directions**, points alignés par pas de 8 px (les diagonales involontaires = coordonnées désalignées, à proscrire) ; espacements de 24–32 px entre acteurs (8/4 pour les ajustements fins) ; alignement vérifié à l'ombre ; **jamais de collision entre acteurs** en file indienne (délais de départ en cascade).
- **Rotations** : vitesse 4 par défaut (5 lent/solennel, 3 ou 6 vif), jamais instantanées sauf EntTurn de raccord invisible.
- **Désynchronisation** : réactions décalées de **2 à 10 frames, jamais un multiple de 4** quand la rotation coûte 4 frames/pas — en pratique **6 frames** partout dans ce projet. Le partenaire (énergique) réagit avant le héros (sobre, moins fort : *notice* puis *exclaim* sans son, sweatdrop…). Foule : vagues espacées, pas de métronome.
- **Gestuelle** : chaque action a une raison (regarder = se tourner, hésiter = détour 45° + pause, montrer = se tourner vers l'objet désigné) ; éviter le statique bavard ; fonds vivants = Idle tant qu'ils ne sont pas dans l'échange, puis `None`/gestes quand ils sont concernés ; ne pas sur-animer non plus (pas un geste après chaque réplique).
- **Respirations** : 10 frames (réaction vive) à 30 frames (moment grave) entre actions/répliques ; 75 frames seulement pour laisser découvrir l'ouverture. **Interdit** de gonfler la durée avec des waits de 100+ frames : si une scène doit durer, on ajoute des beats (arrêts, gestes, dialogues), pas des pauses vides.
- **Émotes/SFX** : intensité graduée (*notice* < *exclaim* < *shock*) ; un seul SFX par réaction de groupe, porté par la première émotée ; *happy/glowing/notice* souvent sans son ; visages opposés dans un face-à-face (portrait standard à gauche, `droite` à droite avec `reverse`).
- **Idles de cutscene** : `CutsceneMode(true)` met les non-volants en None ; les figurants d'arrière-plan gardent leur Idle jusqu'à être concernés. Attention aux espèces flottantes (Ectoplasma) : ne pas leur forcer un Idle qui les ferait sortir de leur poste/décor.

Spécifique **marché noir** (`souterrain_scene.lua`, `cinematic_marche`, v14/v15 déjà en place) :
- Hôte = **Cornebre existant (251,208)**, jamais un doublon créé en scène. Il se tourne, descend par la rangée libre **y208** (au nord de la table de Gloupti) puis **y216**, accueille, visite en file indienne, regagne son poste. Aucun téléport pendant l'action, aucun `CollisionDisabled` touché.
- **Ectoplasma reste à son comptoir** (un émote quand Cornebre le désigne) — mais doit être **visible** (voir §1.5).
- Garder les gardes-fous du test : pas de `TeleportTo`/`CreateCharacter`/`CollisionDisabled`/`ligne_libre`/`attendre_a` dans la cinématique, pauses ≤ 30.

Spécifique **Étang** (`etangdudoyen_scene.lua`) :
- **Aucune ombre d'arbre ajoutée** : les disques v8/v9 ont été retirés sur ordre de l'utilisateur ; ne pas les réintroduire (banques `Etang_Ombre_Arbre*` supprimées).
- Conserver : gardes face aux héros pendant les échanges, Mélotic centrée dans l'écume devant la plateforme, Dracoloss en `'Walk'` (pas `'Fly'` = planeur), file indienne sur les pierres (2 tuiles de large), caméra qui suit sans jitter.

## 3. Validation obligatoire avant de livrer

1. Lua : `load()` du fichier modifié via lupa (le module doit répondre « OK »).
2. Tests : `python3 -m pytest tools/tests/test_marche_noir.py -q` (+ tests Étang encore présents) ; tout nouveau comportement doit avoir son assertion (positions, collisions, interdits de staging).
3. Capture moteur : `python3 /home/user/etang_video/record_v22.py jour|nuit|aube|crepuscule|marche`
   - **Vider** `/tmp/capture_<mode>` **et** `capture_<mode>/scrot` avant chaque capture (le recorder copie sans vider).
   - Avant une capture Étang, remettre le harnais runtime (`.../ground/personality_test/init.lua`, runtime uniquement) sur `etangdudoyen_nuit` ; le recorder bascule ensuite vers la cible.
   - Ne jamais committer le marqueur `[HARNAIS VIDEO] ... termine` : il n'existe que dans le runtime de capture (à réinjecter après chaque copie du script repo → runtime).
   - Attendre le marqueur de fin (`terminee=True`), puis contrôler par planche **et** frames pleine taille : alignements à l'ombre, aucun acteur dans un étal, Ectoplasma visible à son comptoir, aucun fantôme d'ombre d'arbre.
4. Encodage : `encode_v8.py` en flux uniquement (jamais l'ancien encodeur PNG temporaires, jamais pendant une capture). Durée = frames gardées / fps choisi lisse (~10–13 fps) ; ne pas forcer une durée ronde au prix d'un diaporama.
5. Aperçu : **un seul dossier** `/home/user/apercu_v8_097` (port 8006) ; mettre à jour vidéo + poster + texte ensemble. Ne pas recréer d'anciens aperçus.
6. Git : committer uniquement les fichiers du projet (jamais `git add -A` aveugle : dépôt en **sparse-checkout + partial clone blob:none**, les fichiers non matérialisés apparaissent comme supprimés — fantômes à exclure). Pusher seulement sur demande explicite de l'utilisateur.

## 4. Passage du 27/12/2026 (2e passage) — fait et reste à décider

Fait sur `fix/collisions-cartes-rive-marche` (HEAD de départ `00148c23`, les 2 commits au-delà des `3f107036`/`6c23013b` communiqués ne touchent qu'1 ligne de ce prompt ; cumul vs tag v0.9.7 toujours 42 chemins, tag intact) :

- **§1.5 marchands du marché noir corrigé** : Ectoplasma, Corboss et Mimiqui avaient même défaut (mesuré sur les `.chara` : contenu dessiné dans la bande du comptoir en Premier plan, seuls les pieds dépassaient). Boîtes allongées vers le nord (Collider 16×48, positions 128,128 / 328,104 / 536,128), bas de boîte inchangé sur la face avant (dialogue et BFS inchangés, empreinte dans les cases déjà solides). `init.lua`, `test_marche_noir.py` mis à jour ; composites moteur (sol → sprite → Premier plan) vérifiés visuellement.
- **Test runtime réparé** : `test_marche_noir_runtime.lua` attendait `CollisionDisabled=false` pour le compagnon (régression du commit v14) alors que le comportement validé et le test Python exigent `true` — HEAD était en échec sur `test_marche_noir.py`, il repasse au vert avec lupa installé.
- Audit collisions par layer (rendu moteur + masques, `Tags` par tuile) : marché noir cohérent (les cases Premier plan libres opaques sont les flammes des braseros, pieds bloqués) ; Étang cohérent sur les 4 ambiances (grilles identiques, pierres libres, eau/falaises bloquées, raccord entrée→pierre centrale OK) ; défilé OK en BFS avec PNJ ; rive est : la bande d'herbe au nord du sentier du promontoire est bloquée (mur invisible potentiel, non touché sans capture).
- Capture moteur non rejouée ce passage : runtime local absent du nouveau sandbox (`/home/user/build/runtime-0.9.4` non présent), validation par composites de rendu moteur + tests statiques/ruines Lua uniquement.

À décider par l'utilisateur avant tout chantier :

- **Cinématique d'arrivée de l'Étang absente de la branche** : le commit v14 a supprimé `JouerPremiereVisite`/`PeuplementDoyen`/`DialogueDoyen` (687 lignes) de `etangdudoyen_scene.lua` en plus des ombres d'arbres ; le §2 ci-dessus (« conserver gardes/Mélotic/Dracoloss… ») suppose cette scène présente. Faut-il restaurer la version du tag v0.9.7 (sans les banques d'ombres d'arbres) ou assumer sa suppression ?
- Lacets : Seviper ferme le passage à son spawn (152,56) tant qu'il patrouille ; le test des allées exclut volontairement les boîtes PNJ mobiles. Déplacer son spawn/route si le blocage est ressenti en jeu.
- Rive est : bande d'herbe nord bloquée et 2 cellules isolées bloquées dans les lacets — à confirmer en jeu avant correction.
