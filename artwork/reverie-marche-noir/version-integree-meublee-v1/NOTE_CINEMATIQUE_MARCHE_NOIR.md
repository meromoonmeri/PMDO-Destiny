# Cinématique « Le Marché Noir » — note d'implémentation

Branche `wip/reverie-integration-kingambit-cafe`, sur le lot 1.0.0 (`57732d9e`).
**Non testée en jeu** : aucun binaire PMDO dans le sandbox de développement
(pas de `.exe`/dotnet), donc **aucune capture vidéo réelle n'a pu être
produite ici** — les seuls visuels sont des rendus statiques hors moteur
(aperçu de levée de grille ci-dessous). La capture avec son devra se faire
sur une machine avec PMDO (scripts `filmer_*.py` de l'atelier ou OBS).

## Ce qui est implémenté

### Défilé (`reverie_defile`) — scénes 1-2
- La grille bakée (sprite natif 88x80 ancré en **(148,16)**, retrouvé par
  template-match exact sur le rendu) est retirée du calque 1 et remplacée
  par un `GroundObject` animé **`GrilleMarche`** (asset
  `game/Content/Object/Destiny_GrilleMarche.dir`, 16 frames, levée 84 px,
  frame 0 identique au bake, frame 15 transparente).
- Grille fermée : obstacles bloqués (gx19-28, gy4-10) + objet non passant.
  Déclencheur `ZoneGrille` (160,120,80x40) à la première arrivée.
- Scène 1 : règles de Crocorible (partenaire/héros aux marques libres
  (184,136)/(160,152), regards désynchronisés 0/6/12 frames).
- Scène 2 : tremblement `ScreenMover(1,3,18)` puis `ScreenMover(0,4,75)`
  avec **`EVT_CH02_Guild_Gate_Open`** (porte de guilde PMD du projet, 1,70 s),
  `ObjectSetAnim(grille, 5, 0..15)` (~1,3 s), flag
  `SV.Destiny.MarcheNoirGrilleOuverte` → frame 15 par défaut, objet passant,
  obstacles retirés (`map:SetObstacle`). Crocorible s'écarte vers (144,104),
  le héros passe, le partenaire hésite puis suit ; `Passage1` lance le fondu.
- Aux entrées suivantes dans le défilé, `Init` réapplique l'état ouvert
  (grille visible ouverte, passage libre) tant que le flag est posé.

### Marché (`reverie_marche_noir`) — scénes 3-7
- **Entrée par le sud uniquement** : `Passage0` déplacé en (320,416,32,32),
  marqueur `entrance` en (328,384) face au nord ; couloir sud
  (gx40-43, gy50-55) libéré en collisions et peint au sol ; ancien couloir
  ouest scellé (roche + obstacles).
- À la première entrée (`MarcheNoirPremiereVisite`), Crocorible est créé
  temporairement (`CreateCharacterFromCharData`, 336,360) et guide la
  visite en file indienne (délais 0/6/12) : Mimiqui (488,216) → Ectoplasma
  (160,216) → Corboss (320,208), trajets vérifiés libres segment par segment.
  Musique de carte déjà définie : `Shady Shop.ogg`.
- Fin : bilan + rappel de la règle n°1, guide retiré (`RemoveCharacter`),
  partenaire rendu au suivi, caméra et mode cinématique restaurés, flag
  `MarcheNoirPremiereVisite='terminee'` (cinématique une seule fois).

Assets utilisés : uniquement ceux du projet (sprite de grille v19, sons
`base/Content/Sound/Battle`, musique de carte existante). Principes du guide
de cinématique appliqués via l'audit local du projet (désynchronisation,
respirations de 12-24 frames, panoramiques à vitesse constante, gestes
d'arrière-plan) — le Google Doc du guide renvoyait HTTP 500 lors de la
tentative de lecture dans ce sandbox.

## Vérifications statiques (faites)
- `pytest tools/tests` : **4 passed** (cartes : diffs bornés obstacle/tuile
  vs 1.0.0, BFS fermée/ouverte, rendus moteur recomposés, `.dir` relu et
  comparé au sprite ; scène : segments Lua libres, contrat runtime Lua).
- Aperçu de levée : `cinematique_grille_apercu_v2.png` (frames 0/5/10/15
  compositées sur rendu sans calque grille).
- Durées des candidats sonores mesurées (parser Ogg) : choix ci-dessus.

## Reste à valider en jeu (sur machine PMDO)
1. Durée totale proche de 5 min au rythme de lecture normal.
2. Levée de grille visible/sonore, grille ouverte persistante au retour.
3. Non-rejeu de la cinématique (flags), marchands joignables ensuite.
4. Caméra (192,120) du défilé et (336,328→480,210…) du marché.
5. Spawn temporaire de Crocorible dans le marché et son retrait final.
