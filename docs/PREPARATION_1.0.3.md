# Préparation 1.0.3 — lancement beta (branche `destiny-avancement-beta`)

Date : 2027-01-01. Note exhaustive de référence : `docs/NOTE_EXHAUSTIVE_1.0.3.md`
(copie de `apercus_1.0.2/NOTE_EXHAUSTIVE_1.0.3.md`, annexe mise à jour).
Tag `v1.0.3` annoté **beta** sur le commit de lancement : la branche est la beta
continue du projet ; les validations en jeu (§14 de la note) restent à cocher
en PMDO Dev avant tout passage en « finale ».

## Vérifications automatiques faites au lancement (OK)

- **Rendus moteur (pipeline RogueEssence)** : couloir ×4 phases + Marché noir ×4
  phases = **0 case orpheline** partout (`render_ground_moteur.py`, relancé ce jour).
- **Planches Marché noir** : remplacées par le runtime validé (`56f8d5bc`,
  5000 → 6474–6640 cases) ; sans quoi le moteur affichait 1306–1455 cases en damier.
- **Couloir** : les 4 maps du jeu sont **identiques octet pour octet** au runtime
  validé ; couches du Marché du jeu identiques au runtime cellule pour cellule,
  obstacles (84) restaurés avec bounds.
- **Portail du couloir en moteur** : entité `PortailCouloir_jour` dans la map
  (fermé : `EndFrame=0`, `Passable=false`), `.dir` ×4 phases présents, script
  `couloir_scene.lua` (tremblement → `EndFrame=15` + `Passable` + sauvegarde
  `SV.Destiny.PortailCouloirOuvert`). Planche de preuve :
  `apercus_1.0.2/preuve_ingame_marche_couloir.png`.
- **Syntaxe Lua** : 20 scripts `game/Data/Script/destiny/` (racine + grounds),
  **0 erreur** (chargement `load` via lupa).
- **Éditeurs** : 8124 / 8126 / 8127 / 8130 / 8135 répondent (200 ; 8126 = 302).
  Screenshot 8124 : disposition restaurée, **109 objets**, PNJ et les 3 marchands
  placés (`apercus_1.0.2/screenshot_editeur_8124_marche_noir_jour.png`).
- **Guilde** : fond bleu partout (`48a61a4e`), porte FV échelle de la guilde de référence
  (`a682d7b1`), échelle BOX+palette (`7b55add3`), bureau du maître pristine.

## Contenu 1.0.3 (détail dans la note exhaustive)

§1 les 3 comptoirs (Corboss Méga-Gemmes 48 fiches 20/40 BT ; Ectoplasma Z 18/35
+ CT 12 BT ; Mimiqui caisse 15 / boîte 8 BT) et leurs animations validées ;
§2 émoticônes (`CharSetEmote`, lexique `exclaim/happy/question/sweating`) ;
§3 Méga-Gemmes, boucle Black Tickets fermée ; §4 PNJ marché + couloir ;
§5 dialogues générés (cible 10 variantes/PNJ) ; §6 disposition par nuit (7 nuits) ;
§7 cinématique d'arrivée couloir → Marché noir (Crocodib'e, grille qui se lève) ;
§8 retranscription ingame fidèle de l'aperçu (walls, cutscenes, dialogues, nuits) ;
§9 missions guilde + marché ; §10 primes (remise au comptoir uniquement) ;
§11 guilde Final Version consolidée ; §12 animations ; §13 nouvelles maps :
elles remplacent les anciennes (aucun doublon livré).

## État §14 au 2027-01-01 (après le lancement)

Code + tests automatiques faits (reste la validation visuelle en PMDO Dev,
que seul le jeu peut donner) :

- ✅ **Dialogues 10 variantes/PNJ** (`6ff68e81`) : variante mission/prime
  générée et branchée dans `Choisir` (priorité contextes > mission >
  nuit > jour > répétition, lecture de l'état des tableaux en SV).
  31 entités + 22 espèces = 10 variantes chacun (530 répliques) ;
  harnais Lua : sans prime → jour, prime sur le PNJ → mission (`exclaim`),
  autre PNJ → inchangé, prime terminée → plus de mission.
- ✅ **Cinématique d'arrivée §7** (`118a663d`) : interception Crocorible
  `exclaim` (« portail veille »), échange croisé des gardes intégré
  (données `SCENES_COULOIR`), les deux gardes s'écartent, Mascaïman
  laisse passer, état grille restauré proprement en cas d'échec.
- ✅ **Comptoirs** (audit code) : 48 fiches Méga-Gemmes distinctes,
  `VERSION_STOCK = 1`, séquences des 3 marchands rejouées après paiement
  (`pcall(animation_marchand, ...)` → dispatch par marchand),
  ouverture depuis `souterrain_scene` après le dialogue.
- ✅ **Grille de l'accueil** (`d589d4db`) : entité runtime + zone +
  bouton (`.dir` levier créé) devant l'escalier nord, ouverture
  persistée et réappliquée à chaque entrée/chargement.
- ✅ **Tapis emblème** : 8 `.dir` présents dans `Content/Object`.
- ✅ **Sélection 8130 revalidée** : les 4 phasées du Marché noir sortent
  de la liste de retrait (ce sont les maps actuelles, réparées et
  rendues à 0 case orpheline) ; la mono `reverie_marche_noir` (ancienne
  disposition, calques très différents) reste au retrait. 9 stems au
  total, fichier commité. Les choix rive_est/rvt2/clairière du 31/12
  sont conservés en attendant la confirmation des zones en jeu.
- ✅ **IDs donjons** documentés (`docs/MISSIONS_QUOTIDIENNES_DONJONS.md`) :
  `lost_wood`, `falaises`, `grotte_cascade` — données dans la base PMDO,
  confirmation des étages/noms FR en jeu.

Reste proprement PMDO Dev (rien n'est « fait » tant que ce n'est pas joué) :

- [ ] Jouer la cinématique d'arrivée refaite (une fois, grille jamais coincée).
- [ ] Comptoirs en jeu : achats BT, stocks, prix affichés = débités,
      séquences et émoticônes synchronisées à l'écran.
- [ ] Dialogues : variante mission visible quand une prime vise le PNJ ;
      7 nuits jouées conformes aux données.
- [ ] Grille accueil en jeu : visuel sur l'arche, bouton, verrouillage
      effectif de l'escalier tant qu'elle est baissée.
- [ ] Tapis, torches/ombres/lianes, porte du bureau en jeu (les maps FV
      arriveront ingame via les exports 8127 qui remplaceront les actuelles).
- [ ] Musique de remise : **bloqueur asset** — `Content/Music` ne contient
      que `Shady Shop.ogg` dans ce dépôt ; le jingle reste un appel en
      `pcall` silencieux tant qu'un SE de victoire de la base PMDO n'est
      pas confirmé en jeu.
- [ ] P1 : résiduel speckles composites 186 px → cible < 50 px ; `film.webm`.
