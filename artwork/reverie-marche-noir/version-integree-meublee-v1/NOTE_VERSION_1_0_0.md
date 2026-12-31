# Version 1.0.0 — réseau court + salle 8124 (commit local, non poussé)

> **Non testé en jeu.** Aucun binaire PMDO n'est disponible ici : tous les
> contrôles ci-dessous sont statiques (rendu moteur rejoué par
> `tools/render_ground_moteur.py`, BFS, contacts de dialogue, contrat Lua).

## Composition installée

Chaîne de la scène (`game/Data/Script/destiny/souterrain_scene.lua`) :
village ↔ **défilé v19** ↔ **Marché noir 8124**. Les lacets sont retirés
(fichiers, `Passage1` sud de la salle, marqueur `retour` de la salle et
branche `dest==4`/promontoire de la scène).

### Défilé — chemin sud→nord v19 + grille + bodyguards

- Sol et grille réproduite exactement comme la v19 validée (« tel quel » +
  ombre derrière la grille) : `carte_v19/` inchangée, obstacles inchangés.
  Dérivation reproductible des gardes :
  `reseau-souterrain-v1/preparer_defile_v19_bodyguards_100.py` →
  `carte_v19_bodyguards/` (ground, planche identique à la v19, `init.lua`,
  aperçus). Le runtime installé est ce candidat au bit près.
- Bodyguards **devant la grille** (bord bas y=96), face au joueur qui arrive
  du sud, sur des cases libres du couloir :

  | PNJ | Espèce | Position | Direction |
  |---|---|---|---|
  | Mascaïman | `sandile` | (160,104) | 7 (bas-droite) |
  | Crocorible | `krookodile` | (184,104) | 0 (bas) |
  | Escroco | `krokorok` | (208,104) | 1 (bas-gauche) |

- BFS boîte 16×16 entrée sud → `Passage1` avec les boîtes des gardes comme
  blocs : OK (on contourne les gardes par les côtés). Spawn `retour` libre.
- **La levée de la grille reste non branchée** (limite connue de la v19) :
  le déclencheur `Passage1` est derrière la grille visuelle.

### Salle — disposition validée de l'éditeur complet 8124

- Source : `editeur-complet/disposition_validee_8124.json` (37 items) prise
  telle quelle par `construire_integration_8124.py` : 24 pièces cuites
  (stands/caisses/comptoirs, 4 dalles, 4 brasiers animés au premier plan,
  4 bassins de lumière cuits en screen) + 13 PNJ repositionnés (marchands
  réalignés derrière leurs comptoirs, Miaouss (496,232) forcé).
- Ambiance installée par défaut : **jour** (`Destiny_reverie_marche_noir_jour`
  renommée au nom runtime `Destiny_reverie_marche_noir`, 5 099 tuiles uniques).
  Aube/crépuscule/nuit restent des candidats complets dans `runtime_8124/`
  (le branchement météo/zone reste à faire, comme pour la v1).
- Collisions : 2 835/4 704 cellules bloquées (`collisions_marche_noir_8124.json`),
  identiques dans les 4 ambiances candidates et le runtime installé.
- adaptation d'installation (documentée dans le `Comment` du ground) :
  `Passage1` sud et marqueur `retour` retirés avec les lacets.

## Vérifications (statiques)

```sh
python3 artwork/.../version-integree-meublee-v1/verifier_integration_8124.py
# OK : placements 24 == disposition (37 items), collisions, BFS entrée->retour
# candidat, 13 PNJ joignables, segments de cinématique libres (Cornebre
# regagne (256,200)), rendu candidat == maps meublées, brasiers animés.

python3 tools/tests/test_marche_noir.py
python3 tools/tests/test_marche_noir_integration.py
python3 -m pytest tools/tests/test_marche_noir.py tools/tests/test_marche_noir_integration.py -q
# 4 passed — nouveau contrat 1.0.0 : défilé v19 == candidat bodyguards,
# obstacles v19 inchangés, salle == grille 8124 + map meublée jour,
# chaîne courte sans lacets, contrat Lua (executer_lua).
```

L'ancien `tools/tests/test_marche_noir.py` a été **remplacé** par ce contrat
1.0.0 (mêmes familles de contrôles, attentes migrées vers la disposition
8124 ; aucun seuil n'a été relâché).

## Reste à faire avant un push réel

1. **Essai en jeu** : entrée du défilé depuis le village, dialogue des trois
   bodyguards, passage de la grille, entrée ouest du marché, cinématique de
   première visite, dialogue des 3 marchands, retour par l'ouest.
2. Lever la grille au déclencheur (animation non branchée en v19).
3. Branchement des 4 ambiances du marché (météo/zone) si la 1.0.0 doit les
   servir en jeu ; sinon l'ambiance jour installée suffit.
4. En checkout complet seulement : régénérer `game/Content/Tile/index.idx`
   (`tools/build_tile_index.py`) — il n'est pas versionné et ne doit pas être
   produit depuis ce checkout partiel.
