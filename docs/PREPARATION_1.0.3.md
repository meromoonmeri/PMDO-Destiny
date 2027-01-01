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
- **Guilde** : fond bleu partout (`48a61a4e`), porte FV échelle Halcyon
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

## Reste à faire / valider en PMDO Dev (§14 de la note — NON coché)

Rien de ce qui suit n'est « fait » tant qu'il n'est pas joué en PMDO Dev :

- [ ] Tableaux guilde + cinématiques de remise (missions et primes), icônes.
- [ ] **Variante mission/prime des dialogues à générer** : actuel = 9/PNJ
  (accueil 1 + cutscene 1 + jour 3 + nuit 2 + répétition 2 ; 53 entités vérifiées,
  `mission` = 0). Cible note §5 : +1 = 10, avec prédicat « prime active » à ajouter
  au générateur (`tools/generer_dialogues_pnj.py`, `contexte_ok` actuel :
  `a_parle_a`, `a_vu_scene`, `partenaire`, `premiere_nuit`) puis régénération.
- [ ] Cinématique d'arrivée §7 : l'existant (défilé Mascaïman/Crocorible/Escroco +
  portail couloir) est en jeu et scripté ; la refonte « qualité Halcyon » complète
  (interception, caméra, première vue du marché selon la nuit) reste à jouer/valider.
- [ ] Comptoirs en jeu : achats BT, stocks quotidiens, séquences marchands, prix
  affichés = débités ; émoticônes synchronisées ; 7 nuits jouées.
- [ ] Tapis emblème `.dir`, torches/ombres/dalles, lianes de nuit en jeu.
- [ ] **Grille de l'accueil** : entité + bouton à créer (aucun asset bouton existant ;
  le lot expérimental antérieur a été reverté — ne pas le réintroduire sans validation).
- [ ] Porte du bureau en jeu (ouverte FV Halcyon ; animée = P1).
- [ ] IDs donjons FR à confirmer (`lost_wood`, `falaises`, `grotte_cascade`).
- [ ] Jingle de remise : Halcyon n'a que `Shady Shop.ogg` (appel actuel en `pcall`).
- [ ] **Sélection 8130 à revalider** : `tools/editeur_maps_destiny/selection_a_retirer.json`
  (31/12, non commité, laissé tel quel) contient les `reverie_marche_noir_*` phasées
  réparées le 01/01 — **ne pas l'appliquer sans relecture dans l'éditeur 8130**.
- [ ] P1 : résiduel speckles composites 186 px → cible < 50 px ; `film.webm` réenregistré.
