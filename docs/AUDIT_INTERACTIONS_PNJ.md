# Audit interactions PNJ — Marché noir, couloir & Rêverie Town

Date : 2027-01-01. Référence : comportements des PNJ/marchands de la
guilde de référence (scripts ground PMDO + `docs/GUIDE_CUTSCENE_COULOIR.md`),
comparés à nos scripts Destiny (`souterrain_scene.lua`,
`couloir_scene.lua`, `boutiques_marche_noir.lua`,
`ground/reverie_marche_noir`, `ground/reverie_defile`,
`ground/reverie_couloir`, `ground/guilde_destiny_*`).

## Comportements de référence (guilde de référence)

1. **Parler à un PNJ** : le PNJ se retourne vers le héros
   (`GROUND:CharTurnToCharAnimated`) avant sa réplique ; le partenaire
   regarde aussi l'interlocuteur.
2. **Marchand au comptoir** : il fait face au client selon l'endroit où
   le joueur se place devant le comptoir.
3. **PNJ en discussion de groupe** : à l'approche du héros (et de son
   partenaire), ils interrompent leur conversation, se retournent vers
   les visiteurs, expriment leur intention (salut, remarque sur les
   ptits) puis discutent. Si le joueur parle à l'un d'eux pendant un
   échange, l'autre se retourne aussi vers le héros.
4. **Noms dans les boîtes de dialogue** : les noms de lieux et les
   prénoms de PNJ sont colorés (`[color=#RRGGBB]...[color]`, palette
   des types dans `destiny/cinematique.lua` `NomColore`).

## État avant correction (Rêverie)

| Comportement | Marché/défilé | Couloir | Marchands |
|---|---|---|---|
| PNJ se retourne vers le héros en parlant | ✗ (seul le partenaire de scène interrompu se retournait) | ✗ | ✗ (face fixe) |
| Partenaire regarde l'interlocuteur | ✗ | ✗ | ✗ |
| Marchand suit le joueur le long du comptoir | — | — | ✗ |
| Scène de groupe : les PNJ remarquent héros+partenaire | partiel (seul `b` se tournait ; aucun salut) | n/a | n/a |
| Discussion aux tableaux : salut aux visiteurs | ✗ (le plus proche se tournait, sans mot) | — | — |
| Prénoms des PNJ | aucun (noms d'espèces seuls) | aucun | aucun |
| Rêverie Town comme lieu nommé/coloré en dialogue | « Rêverie » nu, sans couleur | — | — |

Autres constats : **Mascaïman** (garde du défilé) n'avait aucune entrée
dans le générateur de dialogues (repli texte seul) ; les lignes de
repli des `defs` du Marché et du défilé dataient de l'ancienne voix ;
les annonces des trois boutiques n'avaient pas eu la passe voix.

## Corrigé (commit voix 3)

- **Parler** (`souterrain_scene.jouer_dialogue`, `couloir_scene.jouer_dialogue`) :
  le locuteur se retourne vers le héros, le partenaire (Teammate1) se
  retourne vers le locuteur. L'interruption de scène existante est
  conservée (le PNJ partenaire se retourne aussi).
- **Marchands** (`boutiques.Ouvrir(personnage, cle, map)`) : à
  l'ouverture, le marchand se retourne vers le héros, le partenaire le
  regarde, et le marchand glisse horizontalement le long du comptoir
  (max ±32 px, uniquement si la rangée derrière le comptoir est libre
  via `map:GetObstacle`) pour faire face au joueur ; retour à sa place
  à la fermeture. Les animations d'après-achat finissent face au héros
  au lieu d'un `Down` fixe.
- **Scènes du marché** (12) : les deux PNJ et le héros se retournent
  l'un vers l'autre, le partenaire regarde, une **intro** dédiée par
  scène salue les ptits (« Deux ptits ! Je note tout : costumes,
  baskets, tout ! »), puis les locuteurs se font face pendant l'échange.
- **Discussions aux tableaux** (2) : tous les membres se retournent,
  le plus proche salue les visiteurs (intro), la discussion se joue
  face au héros.
- **Prénoms** : les 54 entrées (32 entités nommées + 22 espèces
  visiteuses) ont un prénom fixe et une couleur de type principal,
  introduits dans l'accueil (« Moi, c’est [color=#705746]Morgane[color]… »).
  Mascaïman a maintenant une entrée complète (prénom **Lino**). Les
  visiteurs de la nuit prennent leur prénom comme surnom à
  l'apparition (`Nickname`). Champ `prenom`/`couleur` émis dans
  `dialogues_pnj_data.lua`.
- **Rêverie Town** : les mentions du lieu dans les dialogues sont
  écrites `[color=#F8C060]Rêverie Town[color]` (accueil Mimiqui,
  ligne d'Arbok, scène Roublenard/Miaouss, répliques du partenaire).
- **Replis** : lignes `defs` du Marché/défilé et annonces des boutiques
  réécrites en voix goofy avec prénoms colorés.

## Reste à valider en PMDO Dev

- Glissement des marchands le long des comptoirs (collisions réelles
  des stands selon la disposition éditée).
- Retournement du héros pendant les scènes (interaction avec l'input
  joueur ; les `pcall` protègent en cas de refus moteur).
- Le nom affiché dans la boîte de dialogue reste le nom de la
  MapChar (nom d'espèce pour les PNJ placés par l'éditeur) : les
  prénoms sont visibles dans les textes d'accueil, les données et le
  document `DIALOGUES_PNJ_MARCHE_COULOIR.md`. Les surnoms du héros et
  du partenaire restent blancs (choix du joueur), comme prévu par
  `NomColore`.
