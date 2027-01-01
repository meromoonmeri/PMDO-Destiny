# Note exhaustive — prochaine mise à jour 1.0.3

*2027-01-01 — branche `destiny-avancement-beta`, HEAD `48a61a4e` (fond bleu corrigé).*
*Cette note fait foi pour la 1.0.3 : elle intègre le bilan précédent (`BILAN_v1.0.3.md`) **et tous les systèmes
mentionnés le 2027-01-01 qui n'y figuraient pas** : émoticônes du Marché noir, Méga-Gemmes, animations des
marchands, PNJ, retranscription ingame de l'aperçu (walls, cutscenes, dialogues, disposition par nuit),
remplacement des anciennes maps par les nouvelles, nouvelle cinématique d'arrivée qualité de référence dans le
couloir (les Crocodib'e), **10 variantes de dialogues par PNJ**, missions et système de primes.*

---

## 0. Principes directeurs (accord utilisateur)

1. **L'aperçu fait foi, le jeu retranscrit.** Tout ce qui est disposé dans les éditeurs (immobilier/meubles,
   PNJ, collisions/walls, peinture de murs, calques ↑/↓, ambiances, dispositions par nuit) est **retranscrit
   ingame** : maps PMDO (`.rsground` multi-couches), scripts de scènes (cutscenes, dialogues), données
   exportées (`*.placements.lua`, dispositions JSON, `*_pnj_data.lua`). Aucun écart silencieux entre l'aperçu
   validé et le jeu : tout écart doit être listé et validé.
2. **Les nouvelles maps remplacent les anciennes.** Chaque map retravaillée (Kingambit, couloir, marché noir,
   guilde) **remplace** sa version précédente dans le dépôt et dans le jeu — pas de doublon livré. L'ancien
   reste dans l'historique git (et les `.bak` de travail existants, ex. `couloir_scene.lua.avant-*.bak`), mais
   le runtime ne charge que la nouvelle. La sélection 8130 est mise à jour dans le même mouvement (le fichier
   `selection_a_retirer.json`, untracked, matérialise les retraits à traiter).
3. **qualité de référence comme barre de finition** : timing des cinématiques, émoticônes synchronisées, sons
   natifs, pixels nets (8 px/case, jamais de flou), fond bleu prévu pour la guilde.
4. **Sources de vérité dans le code, pas à la main** : dialogues générés (`tools/generer_dialogues_pnj.py` →
   `dialogues_pnj_data.lua`, « NE PAS ÉDITER À LA MAIN »), prix/stocks dans `boutiques_marche_noir.lua`,
   dispositions PNJ exportées des éditeurs (`marche_pnj_data.lua`, `couloir_pnj_data.lua`).

---

## 1. Marché noir — les trois comptoirs (existant à retranscrire et finaliser)

Monnaie unique : **Black Tickets, jamais de Poké** (`destiny.black_ticket`). Les Black Tickets se gagnent aux
missions capture/vol du tableau du Marché noir (`missions_marche_noir.lua`). Prix marqués « à tuner » dans le
code : la 1.0.3 les fige après test d'économie.

### 1.1 Corboss — Méga-Gemmes (voir aussi §3)
48 fiches `mega_*` (abomasite → venusaurite, charizardite/mewtwonite X+Y incluses). **Stock tournant chaque
jour** (`VERSION_STOCK = 1`). Prix : **20 BT** la commune, **40 BT** les rares — rares = `mega_delta_meteorite`,
`mega_diancite`, `mega_charizardite_x/y`, `mega_mewtwonite_x/y` (6). Séquence validée workspace **v1.2**
(`runtime/corboss_ouverture`, applaudissements en sons natifs) rejouée après paiement.

### 1.2 Ectoplasma — Cristaux Z & CT sur mesure
Cristaux Z par type (18 types, `held_z_*`) à **18 BT**, signatures à **35 BT** (catastropika, extreme evoboost,
guardian of alola, lets snuggle forever, light that burns the sky…), CT sur mesure à **12 BT**. Stock tournant
chaque jour. Séquence validée **v2** (`runtime/ectoplasma_entree` : phase obscure dans l'ombre, sons Spectre
natifs) rejouée après paiement.

### 1.3 Mimiqui — caisses mystère & boîtes scellées
Caisse mystère du stand à **15 BT** : la **séquence validée v25** (`runtime/mimiqui_boite_mystere`) est rejouée
après paiement. Ouverture des **boîtes scellées** rapportées des donjons : **8 BT**.

### 1.4 Animations des marchands (chaque marchand)
État actuel, à conserver et compléter en 1.0.3 :
- **Idle de base** exporté de l'éditeur Marché noir (`marche_pnj_data.lua` : `anim = "Idle"`, `emote`, `dir`
  par entité — Corboss dir 0, Gloupti dir 6, Farfuret dir 4, Scorvol dir 2…).
- **Séquence d'achat par marchand** : après paiement, `animation_marchand(personnage, cle)` rejoue la séquence
  validée propre au marchand (Mimiqui v25 boîte, Corboss v1.2 ouverture+applaudissements, Ectoplasma v2
  entrée obscure), le tout sous `pcall` (un échec de séquence ne bloque jamais la vente).
- **Émoticônes** pendant l'échange (§2) : `exclaim` à l'approche/annonce, `happy` à la vente conclue.

Travaux 1.0.3 : idle **distincts et vivants** par marchand (respiration, léger balancement, clignement —
alternance de frames de l'éditeur plutôt qu'un sprite figé), regard qui suit le joueur à courte distance
(changement de direction exporté), geste d'accueil à l'entrée dans le rayon, séquence d'achat vérifiée
frame par frame en jeu (durée, sons natifs, retour propre à l'idle), aucun marchand ne reste figé sprite
unique pendant une vente.

---

## 2. Émoticônes du Marché noir (et du couloir)

Mécanisme éprouvé : `GROUND:CharSetEmote(acteur, nom, 1)` toujours sous `pcall` (`boutiques_marche_noir.lua`
fonction `emote()` ; `couloir_scene.lua`/`souterrain_scene.lua` idem). Lexique réellement utilisé dans les
données : **`exclaim`, `happy`, `question`, `sweating`** (+ emote par défaut exportée de l'éditeur, vide par
défaut dans `marche_pnj_data.lua`).

Règles 1.0.3 (à documenter dans le générateur de dialogues, source unique) :
- **Un sens par émoticône, jamais au hasard** : `exclaim` = alerte/première rencontre/interception ;
  `question` = hésitation, offre douteuse, interrogation ; `happy` = vente conclue, bonne surprise,
  complicité ; `sweating` = gêne, panique douce, embarras (déjà : Lanssorien endormi réveillé, Duskull vu).
- **Synchronisation texte ↔ émoticône** : le format cutscene `{ "exclaim", "texte…" }` impose l'émoticône de
  la réplique ; les dialogues libres gardent l'émoticône du contexte (accueil = `exclaim` première fois).
- **Cohérence par personnage** : chaque PNJ a ses réflexes (Crocorible `exclaim` d'autorité, Escroco
  `question` qui croque, Gloupti `happy` gourmand…) — tableau PNJ × émoticônes dans le générateur.
- **Test visuel obligatoire** de chaque émoticône en jeu (taille, durée, superposition avec le cadre de
  dialogue) avant release ; émoticône inconnue du moteur = échec silencieux accepté mais signalé en test.

---

## 3. Méga-Gemmes (Méga Stone) — système complet

- **Catalogue figé** : les 48 fiches du projet (`MEGAS` dans `boutiques_marche_noir.lua`), dont 6 rares (§1.1).
- **Économie** : achat en Black Tickets uniquement (20 / 40 BT), gagnés aux missions capture/vol du tableau du
  marché — **boucle fermée** missions → BT → méga-gemmes, aucun Poké n'entre dans la boucle.
- **Stock tournant quotidien** : rotation journalière des fiches proposées (mécanisme `VERSION_STOCK` à
  versionner à chaque refonte du stock), rares en rotation plus lente (à tuner en 1.0.3 avec la cadence BT).
- **Présentation en jeu** : le dialogue de Corboss annonce prix et rareté ; une méga rare doit être
  signalée comme telle (texte + émoticône `happy` de Corboss) ; achat → séquence v1.2 → item au sac.
- **Validation 1.0.3** : les 48 fiches existent en jeu (icônes `docs/ICONES_OBJETS_REVERIE.md`), prix
  affichés = prix débitées, stock du lendemain différent, pas de doublon rare deux jours de suite (si tuné).

---

## 4. PNJ — effectif, animations et présence

**Marché noir** (données éditeur `marche_pnj_data.lua`, dialogues `dialogues_pnj_data.lua`) : Cornebre,
Gloupti, Farfuret, Roublenard, Scorvol, Tenefix, Ectoplasma (marchand), Corboss (marchand), Mimiqui
(marchand), CornebreGuet, Fouinar, Cradopaud, Miaouss, koffing/gastly/spiritomb/weezing/zubat/skuntank/
dusclops/duskull/ekans… chacun avec espèce, `anim` (Idle + séquences), `emote`, `dir` exportés de l'éditeur.

**Couloir Rêverie** (`couloir_pnj_data.lua`, `couloir_scene.lua`) : Mascaïman (à la grille), **Crocorible**
(krookodile, chef de poste), **Escroco** et **Escroco 2** (krokorok, gardes du couloir), Baggaïd (scrafty),
Lanssorien endormi (dragapult), sandile (le jeune, « Escroco (jeune) » la nuit 7).

**Animations PNJ (1.0.3)** : idle vivant par espèce (boucle éditeur), direction **exportée** depuis l'éditeur
(ne pas réaligner à la main), promeneur(s) en patrouille (§6), dormeur qui ronfle (Lanssorien : idle
particulier + réveil en cutscene), gardes qui se tournent vers le joueur à l'approche (rayon d'échange des
dialogues croisés, ex. `couloir_crocorible_escroco` rayon 64).

---

## 5. Dialogues — 10 variantes par PNJ

**Existant (généré, pas à la main).** `tools/generer_dialogues_pnj.py` produit `dialogues_pnj_data.lua` :
par PNJ — `accueil` (1re rencontre + mini-cinémique `cutscene {émoticône, texte}`), `jour` (3 variantes),
`nuit` (2 variantes), `repetition` (2 variantes). Compteurs **persistés** (`SV.Destiny.Dialogues`) : pas de
répétition immédiate, la répétition ne sort qu'après échange. Nuit du marché = `JourneeVille % 7 + 1`.

**Cible 1.0.3 : 10 variantes par PNJ.** Ajouter la **variante mission/prime** (le PNJ réagit quand le joueur
porte une mission ou une prime qui le concerne — cible vue, prime active sur lui, BT fraîchement gagnés),
ce qui porte chaque PNJ à : accueil (1) + cutscene (1) + jour (3) + nuit (2) + répétition (2) + mission (1)
= **10**. Règles : rotation sans répétition immédiate (compteurs), priorité mission > nuit > jour >
répétition quand elle s'applique, émoticône synchronisée sur la cutscene, textes éditables **uniquement
dans le générateur** (ENTITES/ESPECES/NUITS), régénération + tests (aucun PNJ < 10 variantes, aucune
répétition en 20 échanges simulés, nuit 1..7 couverte).

Dialogues croisés de couloir existants à conserver/intégrer : `couloir_crocorible_escroco` (2 versions
complètes des gardes qui se chambrent sur les baskets, rayon 64).

---

## 6. Disposition par nuit (7 nuits, retranscription ingame fidèle)

Données : `dialogues.NUITS[1..7]` dans `dialogues_pnj_data.lua`. Par nuit : **absents** (3 PNJ retirés),
**visiteurs** (3–4, apparition aux points d'entrée sud du marché), **déplacements** (4 PNJ repositionnés aux
coordonnées données), **promeneur** (1 PNJ en patrouille sur boucle de points, ex. Farfuret nuit 7 :
`(264,376) → (340,340) → (440,352) → (340,384)`). Nuances 1.0.3 : la disposition jouée en jeu doit être
**exactement** celle des données (positions au pixel près, visiteurs spawnés aux entrées sud, absents
retirés proprement sans trous), testée nuit par nuit (7 grilles de validation), et les variantes de nuit
des PNJ présents priment sur les variantes de jour.

---

## 7. Nouvelle cinématique d'arrivée — couloir Rêverie → Marché noir (qualité de référence)

**Existant à retravailler.** Le défilé d'arrivée actuel (`ground/reverie_defile/init.lua`) place Mascaïman,
Crocorible et Escroco devant la grille (x160/184/208, y104) avec leurs répliques d'accueil, grille qui se
lève pour laisser passer. Le guide de référence est `docs/GUIDE_CUTSCENE_COULOIR.md` (+ audit
`docs/AUDIT_CINEMATIQUE_REVERIE_054.md`). Les gardes sont **les Crocodib'e** : Crocorible (krookodile, chef)
et ses Escroco (krokorok) + le jeune sandile.

**Refonte 1.0.3, niveau de finition de référence** (mêmes standards que la cinématique de remise guilde) :
1. **Approche** : le joueur débouche dans le couloir, le portail du couloir s'anime derrière lui (`.dir`
   16 frames, §12) ; la grille du marché est baissée, les braseros éclairent le passage.
2. **Interception des Crocodib'e** : Crocorible `exclaim` (« Halte ! …Ah non, c'est toi. Le portail veille.
   Moi aussi. Circulation, les ptits. »), Escroco qui menace de croquer les baskets (variante cutscene
   existante), échange croisé des deux gardes (version `couloir_crocorible_escroco` intégrée à la scène) —
   comique de poste gardé, **une seule fois** (marqueur persistant : ensuite simples dialogues §5).
3. **Levée de la grille** : animation synchronisée (16 frames, patron grille du marché/appel de la scène),
   les gardes s'écartent, Mascaïman laisse passer (« La grille se lève. Passe. »).
4. **Première vue du marché** : la scène s'ouvre sur le marché noir disposé selon la nuit en cours (§6),
   torches/ombres actives, Cornebre guetteur en repère visuel ; le joueur reprend la main.
5. **Finition** : émoticônes sur chaque réplique clé, sons natifs des séquences, aucun texte sans mise en
   scène, durée cible courte (skippable proprement si le moteur le permet, sans casser l'état de la grille),
   rejouable proprement après échec/chargement (état grille restauré).

Critère de validation : la cinématique se joue **une fois**, en entier, sans sprite figé ni grille coincée,
et l'arrivée suivante tombe directement sur la disposition de nuit correcte.

---

## 8. Retranscription ingame de l'aperçu — walls, cutscenes, dialogues

Accord explicite : **ce qui est disposé dans les éditeurs est retranscrit en jeu**, système par système.

- **Immobilier & meubles** : les objets plaçables (catalogue 8135/8127, immobilier de référence/PMU, tapis
  emblème…) deviennent des objets des maps PMDO sur les bons calques (Objects / Objects_Over), aux positions
  validées (snap 8 px), sans réalignement manuel.
- **Walls & collisions** : la peinture de murs des éditeurs (`sol_modifie` / `murs_peints`, collisions
  affichables) devient les **obstacles** du moteur (couches Walls/obstacles des `.rsground`) ; les seuils et
  passages (gates) correspondent aux zones de transition réelles. Test : parcours complet de chaque map sans
  traversée de mur ni blocage parasite.
- **Cutscenes** : les scènes écrites en aperçu (arrivée marché §7, remise guilde §10, dialogues croisés)
  sont portées dans les scripts de scènes ground (`couloir_scene.lua`, `souterrain_scene.lua`,
  `guilde_destiny_missions/init.lua`) avec les mêmes acteurs, positions, émoticônes et textes.
- **Dialogues** : générés (§5), jamais retapés dans les scènes ; les scènes ne font que lire les données.
- **Disposition par nuit** : §6, retranscrite telle quelle (absents/visiteurs/déplacements/promeneur).
- **Ambiances** : les 4 phases (jour/aube/crépuscule/nuit) des éditeurs correspondent aux fonds de nuit
  (`balade_nuit.fonds`) et aux calques teintés des maps ; la guilde est servie sur **fond bleu** partout
  (correction `48a61a4e` : le fond brun opaque peint dans les bases est rendu transparent).

---

## 9. Missions — guilde et Marché noir

- **Guilde (tableau des missions)** : offres quotidiennes par cycle, points **E10/D15/C25/B40/A70/S120**,
  seuils EXP E150/D250/C400/B650/A1000/S1500, rangs Normal 0 → Grand Maître 9000. Remise **au comptoir
  uniquement** (cinématique : commanditaire + sauvé/cible arrêtée présents, récompense + bonus +
  points/rang, nettoyage des temporaires) — **jamais payée au tableau**, fenêtre 256×176, icônes
  `\uE10E`/`\uE10F`/`\uE10A`/`\uE024`. 477 répliques de cinématique.
- **Marché noir** : missions **capture / vol** au tableau du marché (`missions_marche_noir.lua`) qui paient
  en **Black Tickets** — carburant exclusif des trois comptoirs (§1). Boucle complète : missions marché →
  BT → méga-gemmes/cristaux Z/CT/caisses.
- **Donjons** : `lost_wood` Bois Perdu (7), `falaises` Falaises du Nord (9), `grotte_cascade` Grotte de la
  Cascade (5) — **IDs à confirmer en jeu** (validation PMDO Dev, §13).

---

## 10. Système de primes (guilde)

Façade `missions_primes.lua` (moteur partagé `missions_quotidiennes.lua`, tableau `primes_guilde` sérialisé
séparément) — modèle **Outlaw Notice Board de la guilde de référence**, deuxième tableau de la salle des missions :
- Récompense : **Pokédollars + points d'explorateur** (les deux tableaux partagent points et rang).
- **Prime** : vaincre la cible en donjon (compteur de combat) **ou** la recruter.
- **Arrestation** : même preuve, compteur au maximum — **la plus grosse prime de la guilde**.
- **Remise au comptoir, jamais au tableau** : à la réussite, le commanditaire et le fugitif sont présents
  pour la remise officielle (même cinématique que les missions).
- Menu du tableau : badge + points affichés (« Badge Or — 742 pts »), règles lisibles en jeu (jour, preuve,
  lieu de remise).
- 1.0.3 : variante de dialogue « mission/prime » des PNJ concernés (§5), primes liées à la disposition de
  nuit quand la cible fréquente le marché, équilibrage Poké/points vs BT du marché (deux économies
  séparées à ne pas fusionner).

---

## 11. Guilde Final Version — état consolidé (rappel exhaustif)

- **15 salles** à l'échelle de la guilde de référence (BOX + palette dilatée, `368` images ; tailles §Bilan), **fond bleu**
  prévu partout depuis `48a61a4e` (fond brun opaque retiré par inondation, bases transparentes autour des
  salles, les 4 ambiances s'affichent donc correctement), fenêtres corrigées, nettoyage pixels (résidu
  **186 px** — cible < 50 px en 1.0.3).
- **Porte du bureau** : patch d'origine Final Version ouvert, réduit à l'échelle de la guilde de référence (`a682d7b1`,
  ouverture **32 px** mesurée = gate `[192,104,32,8]`), objet sur son layer, fermée = base d'origine ;
  bureau du maître **restauré pristine, intouché**.
- **Grille accueil** animée 16 frames (verrouille EscalierNord/Sud tant que non levée) — en 1.0.3 : entité
  en jeu (sprite + bouton/levier à créer, aucun asset bouton existant ; patron `souterrain_scene.lua`).
- **Escalier des missions** restauré aspect 0.9.9 (obscurité retirée, cet escalier précis uniquement).
- **Tapis emblème œuf ailé** : 8 couleurs en `.dir` 176×96 (Noirmarche, Rubis, Saphir, Émeraude,
  Améthyste, Topaze, Ardoise, Turquoise), plaçables en 8127/8135, à poser en jeu en 1.0.3.
- **Banque 8135** : 1355 objets (la guilde de référence 490, pmucomplet 327, pnj 120…).

---

## 12. Animations — inventaire complet des systèmes

| Système | État | Détail |
|---|---|---|
| Portail couloir→Marché noir | ✅ `.dir` 16×96×96 | 0–7 fermé (grille à barreaux, arche de pierres, lierre), 8–15 ouvert rabattu ; par phase |
| Grille modèle marché | ✅ `.dir` 88×80×16 | 0 fermée → 15 ouverte (alpha 0) — patron des grilles coulissantes |
| Grille accueil (guilde 8135) | ✅ 16 frames easing | `positions [0,1,3,6,10,15,21,27,34,41,48,54,59,63,65,66]`, 15 ips, verrouillage |
| Séquences marchands | ✅ validées workspace | Mimiqui v25, Corboss v1.2, Ectoplasma v2 — rejouées après paiement (§1.4) |
| Idle PNJ (marché/couloir) | ✅ exportés éditeur | `anim/emote/dir` par entité ; idle vivant distinct par marchand = 1.0.3 |
| Émoticônes | ✅ `CharSetEmote` | lexique exclaim/happy/question/sweating synchronisé (§2) |
| Torches/braseros/ombres | ⚠️ à revalider en jeu | halos chauds, rendu nuit, ombres d'objets, dalles |
| Lianes (guilde nuit) | ✅ données | points lumineux `illuminate()`, halos d'origine ; effet bourgeons **retiré** (ne pas réintroduire) |
| Porte du bureau (guilde) | ⚠️ statique 2 états | ouverte patch FV / fermée base ; animation `.dir` 16 frames = 1.0.3 (patron portail) |
| Film d'aperçu `film.webm` | ⚠️ anciennes tailles | à réenregistrer aux échelles de la guilde de référence (1.0.3) |
| Ambiances 4 phases | ✅ | LUT teintes + fonds bleu nuit par salle (`balade_nuit.fonds`) |

---

## 13. Nouvelles maps remplacent les anciennes — règle et procédure

1. Toute map retravaillée (éditeurs 8124/8126/8127/8130/8135) **remplace** la précédente : même nom de
   fichier en jeu, aucun `_v2` livré, l'ancienne ne survit que dans git.
2. La **sélection 8130** (115 maps Kingambit, `maps_kingambit.json`) est la liste de vérité des maps livrées :
   maps remplacées retirées de la sélection (`selection_a_retirer.json` à traiter et commiter), nouvelles
   ajoutées avec leurs métadonnées.
3. Avant chaque release : audit complet des maps livrées (rendu moteur `render_ground_moteur.py` — ni
   GroundObjects ni MapChars : composites manuels + éditeurs + PMDO Dev requis), collisions/walls cohérentes
   avec l'aperçu (§8), dispositions PNJ/nuit à jour.
4. Les `.bak` de travail (`*.avant-*.bak`) restent hors runtime ; le dépôt ne contient qu'une version
   active par map.

---

## 14. Validations PMDO Dev — checklist 1.0.3 (rien n'est « fait » tant que ce n'est pas coché en jeu)

- [ ] Tableaux guilde (missions + primes) : rendu, interactions, icônes `\uE10E/\uE10F/\uE10A/\uE024`.
- [ ] Cinématique de remise au comptoir (missions **et** primes : prime vaincue/recrutée, arrestation compteur max).
- [ ] **Nouvelle cinématique d'arrivée** (§7) : interception Crocorible/Escroco, levée de grille, première vue du marché — une fois, complète, rejouable proprement.
- [ ] Trois comptoirs : achats BT (méga-gemmes 20/40, Z 18/35, CT 12, caisse 15, boîte 8), stocks quotidiens, séquences marchands rejouées, prix affichés = débités.
- [ ] Émoticônes : chaque émoticône du lexique visible et synchronisée (§2).
- [ ] Dialogues : 10 variantes/PNJ échantillonnés, aucune répétition immédiate, variante mission quand prime active.
- [ ] Disposition par nuit : 7 nuits jouées (absents/visiteurs/déplacements/promeneur conformes aux données).
- [ ] Primes : les deux preuves (combat/recrutement) + arrestation, remise au comptoir uniquement.
- [ ] Tapis emblème `.dir` en jeu (8 couleurs, calques, collisions nulles).
- [ ] Torches/ombres/dalles (marché + guilde), lianes de nuit.
- [ ] Grille accueil en jeu : entité + bouton, verrouillage des escaliers tant que baissée.
- [ ] Porte du bureau en jeu (ouverte FV de la guilde de référence, puis animée si P1) ; bureau du maître inchangé.
- [ ] IDs donjons FR confirmés (`lost_wood`, `falaises`, `grotte_cascade`) et reportés dans `docs/MISSIONS_QUOTIDIENNES_DONJONS.md`.
- [ ] Musique : jingle de remise valide branché (la guilde de référence n'a que `Shady Shop.ogg` ; l'appel actuel est en `pcall`).
- [ ] Ctrl+F5 des éditeurs 8124/8127/8135 ; sélection maps 8130 à jour (anciennes maps remplacées retirées).

---

## 15. Plan 1.0.3 priorisé + critères d'acceptation

**P0 — Retranscription ingame (rien ne reste « aperçu seulement »).**
Maps remplacées par leurs nouvelles versions (§13) avec walls/collisions (§8) ; les 3 comptoirs + stocks +
séquences joués en jeu ; grille accueil entité+bouton ; porte du bureau objet en map ; tapis posés ;
dispositions par nuit fidèles ; dialogues 10 variantes générés et branchés ; cinématique d'arrivée refaite
(§7) ; primes complètes (§10). *Acceptation : §14 entièrement coché en PMDO Dev.*

**P1 — Animations finalisées.**
Idle vivants et distincts des 3 marchands ; porte du bureau animée (`.dir` 16 frames type portail :
fermée base d'origine → ouverte patch FV, sens rabattu lisible) ; torches animées + ombres dynamiques
vérifiées en jeu ; idle PNJ 8 directions confirmés ; `film.webm` réenregistré aux échelles de la guilde de référence.
*Acceptation : aucune animation « sprite figé » restante sur les systèmes du tableau §12.*

**P1 — Qualité pixel.**
Résiduel speckles composites 186 px → < 50 px (audit par couche) ; passe visuelle ×4 des 15 salles fond
bleu (planche de référence) ; économie BT/prix figée (les « à tuner » du code deviennent des valeurs
définitives documentées).

**P2 — Éditeurs & doc.**
Sélection 8130 finalisée ; export peinture de murs/calques vérifié de bout en bout (éditeur → map jouable) ;
IDs donjons reportés en doc ; cette note cochée section par section devient la note de release 1.0.3.

---

## Annexe — sources et preuves (tout est dans le dépôt/workspace)

- Boutiques/prix/stocks/séquences : `game/Data/Script/destiny/boutiques_marche_noir.lua` (Corboss 48 méga-gemmes
  20/40 BT, Ectoplasma Z 18/35 + CT 12, Mimiqui caisse 15 / boîte 8 ; séquences v25/v1.2/v2).
- Dialogues & nuits : `dialogues_pnj_data.lua` (généré par `tools/generer_dialogues_pnj.py` ; `NUITS[1..7]`
  absents/visiteurs/déplacements/promeneur) ; `docs/DIALOGUES_PNJ_MARCHE_COULOIR.md`.
- Couloir & arrivée : `couloir_pnj_data.lua`, `couloir_scene.lua`, `ground/reverie_defile/init.lua`
  (Mascaïman/Crocorible/Escroco à la grille), `docs/GUIDE_CUTSCENE_COULOIR.md`, `docs/AUDIT_CINEMATIQUE_REVERIE_054.md`.
- Primes : `missions_primes.lua` (façade primes guilde, modèle Outlaw de la guilde de référence, remise au comptoir).
- Missions : `missions_quotidiennes.lua`, `missions_marche_noir.lua`, `interface_tableau*.lua`,
  `docs/MISSIONS_QUOTIDIENNES_DONJONS.md`, `docs/INTEGRATION_STARTERS_MEGA.md`, `docs/ICONES_OBJETS_REVERIE.md`.
- Guilde FV : HEAD `48a61a4e` (fond bleu), `a682d7b1` (porte FV de la guilde de référence), échelle `7b55add3` ;
  `56f8d5bc` planches Marché noir runtime (rendus moteur 8/8 maps, 0 case orpheline — planche
  `apercus_1.0.2/preuve_ingame_marche_couloir.png`, screenshot éditeur 8124
  `apercus_1.0.2/screenshot_editeur_8124_marche_noir_jour.png`). · planches
  `apercus_1.0.2/` (`salles_fond_bleu_15.png`, `variantes_porte_grille.png`, `portes_bureau_*`, `BILAN_v1.0.3.md`).
- Éditeurs : 8135 (Final Version, parité marché noir + ambiances/grille 8 px) · 8127 salles internes (36,
  catalogue 4798) · 8124 marché noir (référence) · 8126 couloir · 8130 maps (115). Échelle : 8 px/case.
