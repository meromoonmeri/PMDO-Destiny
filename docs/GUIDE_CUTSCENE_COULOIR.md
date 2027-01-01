# Guide — Cinématique du portail du couloir (cutscene)

Scène du ground **reverie_couloir**, calquée sur le patron Réverie de
Destiny : module de scène par ground (`destiny.souterrain_scene` pour le
Marché noir et le défilé) + bibliothèque partagée
`destiny.cinematique`. Tout le code moteur incertain est protégé par
`pcall` : la scène ne peut pas bloquer le jeu.

> État (1.0.1) : disposition réelle cuite et installée, preuve par
> rendu moteur (sol + portail : 0 à 31 px à ±1 LSB, 0 damier). Lua vérifié
> en syntaxe (lupa) et contrat aligné sur le patron Marché au pixel près
> (Init/Enter/Exit/Update, pcall partout). **Non testé en partie réelle** :
> les timings de la cinématique et l'animation du portail restent à
> valider en jeu, comme les autres intégrations Rêverie.

## 1. Fichiers

| Fichier | Rôle |
|---|---|
| `game/Data/Script/destiny/couloir_scene.lua` | Scène du couloir : cinématique du portail, PNJ, boucle d'ambiance. **C'est LE fichier à éditer pour la cutscene.** |
| `game/Data/Script/destiny/couloir_pnj_data.lua` | Définitions PNJ produites par la cuisson (positions, directions, textes). Réproduit à chaque cuisson. |
| `game/Data/Script/destiny/ground/reverie_couloir/init.lua` | Point d'entrée du ground (charge la scène + les PNJ). |
| `game/Data/Script/destiny/cinematique.lua` | Bibliothèque partagée (rien à éditer ici pour le couloir). |
| `artwork/reverie-marche-noir/version-integree-meublee-v1/couloir-integre/construire_couloir.py` | Cuisson : disposition éditeur → fichiers PMDO. |
| `game/Content/Object/PortailCouloir_{amb}.dir` | Planche du portail (16 frames) par ambiance. |
| `game/Content/Tile/reverie_couloir_{amb}.tile`, `game/Data/Ground/reverie_couloir_{amb}.rsground` | Banque + ground par ambiance (AssetName commun `reverie_couloir`). |

## 2. Déroulement de la cinématique (première arrivée)

1. Le héros marche vers le nord ; quand il entre dans la zone seuil
   (`M.SEUIL` : `y <= 172` et `|x - 192| <= 56`, testé chaque tick dans
   `Update`), la cinématique démarre — **une seule fois par sauvegarde**
   (`SV.Destiny.PortailCouloirOuvert == 'oui'` ensuite ; à l'entrée
   suivante, le portail est rouvert immédiatement dans `Init`).
2. `CutsceneMode(true)`, Pilotage automatique du partenaire coupé, caméra sur le portail
   (`GAME:MoveCamera(192, 110)`), fondu entrant 20 frames, attente 30.
3. Rotations **désynchronisées** (`TournerGroupe`, délais 0/6/12 frames,
   vitesse 5) : héros et partenaire face au portail (Up), gardes face
   aux héros (Down). Les « gardes » sont les **2 PNJ de la disposition
   les plus proches de l'arche** (tri par distance aux positions de
   `couloir_pnj_data.lua`).
4. Dialogues (portraits PMDO, `cinematique.Dire`, \n = retour ligne) :
   garde → garde2 (si présent) → garde (ouverture) → partenaire
   (émote `sweatdrop` avant) → héros. Chaque réplique est suivie d'une
   respiration de 10 à 20 frames (`cinematique.Respirer`).
5. Le portail **tremble** (position ±4 px, 3 × 6 frames, comme la grille
   du Marché), respiration 10, puis **ouverture** : `Passable = true`,
   `CurrentAnim/ObjectAnim.EndFrame = 15`, `CharSetAnim('Open')` en
   `pcall` (même patron que `ouvrir_grille`). Attente 30 frames.
6. Les gardes reculent de 24 px (première direction libre parmi
   gauche/droite/bas, test `ligne_libre`), respiration 20, émote
   `happy` du partenaire, 14 frames.
7. Nettoyage : `SV.Destiny.PortailCouloirOuvert = 'oui'`, speaker reset,
   partenaire rappelé (`equipe_scene.Suivre`), caméra réinitialisée,
   `CutsceneMode(false)`. Si une erreur survient (pcall), le message
   `[Destiny] portail couloir : ...` est imprimé et le contrôle est
   rendu — le portail peut alors rester fermé jusqu'à la prochaine
   entrée (le drapeau SV n'est posé qu'en cas de succès complet).

## 3. Paramètres éditables (en tête de `couloir_scene.lua`)

| Paramètre | Effet | Défaut |
|---|---|---|
| `M.PORTAIL.x / y` | Ancrage caméra/gardes de l'arche | 192, 132 |
| `M.PORTAIL.cam_y` | Hauteur de caméra pendant la scène | 110 |
| `M.SEUIL.y_max` | Declenchement si héros `y <= y_max` | 172 |
| `M.SEUIL.x_half` | Demi-largeur de la zone seuil | 56 |
| `M.DIALOGUES_PORTAIL.*` | Les 5 répliques de la cinématique | voir fichier |
| `M.DIALOGUES_PNJ.default` | Dialogue PNJ si data absente | générique |
| `REACTIONS` | Émotes d'ambiance des PNJ (cycle 540 ticks) | question/exclaim/… |

Timings fins (frames @60 fps) : `WaitFrames(30)` après le fondu,
délais de rotation 0/6/12, respirations 10–20, tremblement 3×6,
attente post-ouverture 30. Repères projet : 20 frames = respiration
standard après dialogue, 10 = réaction vive, 30 = moment grave.

## 4. PNJ interactifs

Chaque Pokémon placé dans l'éditeur couloir devient un vrai personnage
PMDO (`MapChars` du rsground) : espèce = slug de l'entrée catalogue
(`lanssorien_sleep` → `dragapult`), direction de départ = pavé
directionnel de l'éditeur (`pdir`, exporté en `serializationDir`),
position = centre éditeur snap8 − 8. Au clic : dialogue générique par
espèce (`DIALOGUES_ESPECE` dans `construire_couloir.py`, écrit dans
`couloir_pnj_data.lua`) via le hook `<EntName>_Action`, même patron que
le Marché noir. `EntName` doit être unique : doublon d'espèce →
suffixe ` 2`, ` 3`, … (les hooks suivent le nom produit).
Note : le Lanssorien « endormi » de l'éditeur devient un Dragapult
ordinaire en jeu (animation Idle du moteur) ; son texte de clic garde
le ton somnolent.

## 5. Le portail (objet runtime)

- Planche `PortailCouloir_{amb}.dir` : 16 frames 96×96 — frames 0–7
  fermé, 8–15 ouvert (bascule **brutale**, celle validée dans
  l'éditeur ; pas d'intermédiaire repeint). Une planche par ambiance,
  cuite avec le modèle d'affichage fidèle de l'éditeur (pile
  prémultipliée base→portail→objets, fondu `#tint`, filtre CSS du
  groupe) : les tuiles du portail sont résolues sur la pile complète
  pour reproduire l'aperçu éditeur au pixel près une fois dessinées
  par-dessus le sol.
- Dans le rsground, l'objet `PortailCouloir` (modèle `GrilleMarche` du
  défilé) : `ObjectAnim.EndFrame = 0` au départ (fermé figé),
  `FrameTime = 4`, collider `(144, 44, 96, 88)`, `Passable = false`.
  À l'ouverture : `EndFrame = 15` + `Passable = true`.
- Le rectangle du portail est **volontairement libre** dans la grille
  d'obstacles : c'est ce collider d'objet qui bloque tant que le
  portail est fermé.
- Si l'animation `'Open'` n'est pas reconnue en jeu (anim non définie
  dans les données de l'objet), le passage s'ouvre quand même
  (`Passable`) mais le visuel reste fermé : définir alors une séquence
  `Open` (frames 0–15) dans les données d'animation de l'objet, ou
  peindre des frames intermédiaires fermé→ouvert dans la planche.

## 6. Sorties (PassageNord / PassageSud)

Le ground contient deux passages (`triggerType 2`, comme `Passage0` du
Marché) : **PassageNord** dans l'arche (accessible seulement portail
ouvert) et **PassageSud** en bas du couloir. Destinations désormais
branchées dans la scène (`PassageNord_Touch` / `PassageSud_Touch` de
`couloir_scene.lua`, même patron que `Passage0` du Marché) :
Nord → `reverie_marche_noir` dans la variante d'ambiance courante
(`meteo_reverie.CarteMarcheNoir()`, marqueur `entrance`) ;
Sud → `reverie_centre` (zone `town02_waterfallvillage`, marqueur
`entrance`, même destination que la sortie sud du défilé).
L'ambiance du couloir elle-même se resynchronise comme celle du Marché
et de l'étang (`CarteCouloir()` + passage mémorisé dans
`SV.Destiny.PassageAmbianceCouloir`). Reste à brancher l'**entrée**
dans le couloir depuis le flux de jeu : le dialogue d'Ophélie mène
toujours au défilé (connexion des maps à décider).

## 7. Cuisson (regénérer les fichiers PMDO)

```bash
# 1) Dans l'éditeur couloir (port 8126) : bouton « Sauvegarder (serveur) »
#    -> disposition_couloir.json à côté de l'éditeur.
cd artwork/reverie-marche-noir/version-integree-meublee-v1/couloir-integre
python3 construire_couloir.py             # staging runtime/ + aperçus
python3 construire_couloir.py --install    # + copie dans game/ (PMDO)
```

Relire `apercu_collisions_couloir.png` après chaque cuisson : rouge =
bloqué, cyan = PNJ, jaune = portail, vert = spawn. Règles de
collision : base opaque → cellules lisses (std luminance < 26,
moyenne ≥ 70) atteignables depuis le spawn (flood-fill), axe central
et bande sud forcés libres (surcharges documentées, comme le couloir
ouest du Marché) ; empreintes des pièces (rect `col` du catalogue
s'il existe, sinon alpha bas du sprite ; tapis et modes
sol/panneau/overlay ne bloquent pas) ; boîtes 16×16 des PNJ.
Brasiers GIF : frames cuites synchronisées par les offsets de
l'éditeur (`haut_gauche` 0, `haut_droit` 2, `bas_droit` 3,
`bas_gauche` 4), `FrameLength` 9 ticks (150 ms, durée des GIF).
Fond de base : `base_sans_portail_pmdo_adapt256.png` (peinture 768
réduite en moyenne 2×2 puis postérisée en 256 couleurs — aplats nets
anti-flou, validé par l'auteur) ; couches portail en pack NET
(nearest-neighbor, pixels sources exacts). Calque unique « Sol »
fidèle à l'ordre de l'éditeur (pas de bande premier plan).

## 8. Dépannage

- **La cinématique ne se lance jamais** : le héros n'entre pas dans la
  zone seuil (vérifier `M.SEUIL` vs la géométrie réelle : le seuil doit
  être devant l'arche, au sud) ; ou `SV.Destiny.PortailCouloirOuvert`
  déjà à `'oui'` sur la sauvegarde de test (nouvelle partie / effacer
  le drapeau pour rejouer la scène).
- **Le portail reste visuellement fermé mais on passe** : séquence
  `Open` absente des données d'animation de l'objet (voir §5).
- **Un PNJ de l'éditeur est absent en jeu** : vérifier
  `couloir_pnj_data.lua` (réproduit à la cuisson) et l'espèce (slug
  catalogue → espèce PMDO ; cas particulier `lanssorien_sleep`).
- **Le héros traverse un meuble** : empreinte trop faible — forcer un
  rect `col` dans l'entrée catalogue du mobilier, ou ajuster la règle
  dans `empreintes()` de `construire_couloir.py`, puis recuire.
- **Le héros est bloqué avant le portail malgré l'ouverture** :
  vérifier que le rectangle du portail n'a pas été bloqué dans la
  grille (surcharge d'une pièce placée sur l'arche, par ex.).
