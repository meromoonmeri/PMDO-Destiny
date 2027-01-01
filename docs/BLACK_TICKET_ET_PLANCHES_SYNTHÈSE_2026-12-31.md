# Synthèse — Pack Black Ticket & Planches Méga-Gemmes / Cristaux Z

Source : document Drive `PMDO_Destiny_Planches_Black_Ticket.docx`
(id `1ol9TWc_oHj4Fhy7_c6UuUabfMqk2Mj50`), synthèse préparée le 30/12/2026
depuis les fichiers sources du dépôt (`artwork/icones/`), texte de référence
`NOTE_BLACK_TICKETS_ECONOMIE_MARCHE_NOIR.md` (30/12/2026). Lus et recoupés
avec GitHub le 2026-12-31 (`main` b88a836, `wip/reverie-integration-kingambit-cafe`
c509756, `mission1-mission2-marche-noir` 142acc2). Local uniquement, aucun commit.

## Contenu du pack

### Planches du pack (propositions visuelles, fond magenta pur)
- `planche_megagemmes_magenta_du_pack_54orbes.png` — 54 orbes, grille 6×9.
- `planche_cristaux_z_magenta_du_pack_40cristaux.png` — 40 cristaux, grille 8×5.
- Intermédiaires : `megastore_gemme_sesame_magenta*.png`, `cristal_z_magenta.png`,
  `spritesheet_gemmes_45.png`. Aucune Gemme Sésame retenue (choix utilisateur).

### Planches authentiques Destiny (comptes exacts de l'inventaire)
Assemblées depuis les sprites réels des fiches d'objet
(`art/source/objets_mega_z/png/objets/`, noms via
`tools/icones_mega/Catalogue-des-pierres.json` et
`art/source/objets_mega_z/Registre.json`) :
- `planche_megagemmes_destiny_48_sur_magenta.png` — 48 objets, grille 6×8 (×6).
- `planche_cristaux_z_destiny_35_sur_magenta.png` — 35 objets, grille 7×5 (×6).
- Fichiers individuels sur magenta par émoticône : dossiers
  `megagemmes_sur_magenta/` et `cristaux_z_sur_magenta/`.

### Inventaire Destiny (doc §4 — tables complètes dans le .docx)
- **48 Méga objets** : 47 Méga-Gemmes (`mega_abomasite` → `mega_venusaurite`,
  formes X/Y pour Dracaufeu et Mewtwo) + `mega_delta_meteorite` (Rayquaza).
  Description type : « Une mystérieuse Méga-Gemme. Permet à [espèce] de
  méga-évoluer une fois par étage ».
- **35 Cristaux Z** : 18 génériques de type (`held_z_bug` Insectozélite …
  `held_z_water` Aquazélite) + 17 signatures (Pikazélite, Ékaïzélite,
  Évolizélite, Mewzélite, Tokozélite, Mimiquizélite, Ultranécrozelite,
  Félinozélite, Lunazélite, Oratozélite, Ronflézélite, Solgazélite,
  Archézélite, Marshadozélite, Lougarozélite, Aloraïzélite, Pikachazélite).
  Description type : « Un Cristal Z à tenir. Sa capacité compatible
  nécessite la commande Z ». Aucun taux de spawn inventé : objets à brancher
  dans les tables de loot existantes si on veut les rendre trouvables.

### Black Ticket — icônes (doc §5)
- `black_ticket_genere_sur_magenta.png` — design produit retenu : ticket noir
  horizontal, bordure or, ligne perforée, tronçon or à droite, étoile blanche
  au centre, fond magenta pur. **Design de référence de la monnaie.**
- `black_ticket_14x14_transparent.png` — version native 14×14 pixel par pixel
  (même motif simplifié), prête à convertir en banque `.dir` d'objet au sol.
- `black_ticket_sur_magenta.png` — aperçu du natif ×10.

## Le système Black Ticket (doc §6, résumé fidèle)

### 6.1 Chez le marchand (modèle Kecleon de Réverie)
Modèle existant : `game/Data/Script/destiny/boutiques_kecleon.lua` (Zig/Zag) —
`UI:ShopMenu(catalogue)` affiche la liste native : émoticône + nom +
description de la fiche + prix. L'icône vient du champ Icon/Sprite de la
fiche ; Méga-Gemmes et Cristaux Z ont déjà les leurs. Confirmation du total
puis paiement (`GAME:GetPlayerMoney`, `RemoveFromPlayerMoney` chez les Kecleon).
Pour le Marché Noir : même structure, prix affichés en **Black Tickets**,
confirmation « Acheter pour X Black Tickets ? ». Solde = comptage des
`black_ticket` dans le sac (parcours `GetPlayerBagItem` déjà utilisé chez
les Kecleon, champ `Amount` des piles). **Retrait du prix : l'API exacte de
retrait d'un nombre d'items du sac doit être vérifiée dans le moteur avant
codage** (`TakePlayerBagItem` retire une pile entière dans le code Kecleon
de vente — ne pas le supposer).

### 6.2 Fiche d'objet à créer (sur le modèle des Cristaux Z, docs/OBJETS_MEGA_ET_Z.md)
- `Data/Item/black_ticket.json` : nom FR « Black Ticket », description
  « Monnaie du Marché Noir… », empilable (`MaxStack > 1`), prix de vente nul
  ou symbolique.
- Sprite au sol : banque `.dir` 14×14 depuis `black_ticket_14x14_transparent.png`.
- Glyphe de menu 11×11 dans `text.font` / `text.zh-hans.font` (les Cristaux Z
  occupent U+E380–U+E3A2 : vérifier la collision avant d'allouer le caractère
  suivant), index `Data/Item/index.idx` synchronisés base + add-on.

### 6.3 Gain de Black Tickets : tableau des missions
Le tableau de Réverie existe : objets `TableauReverieNord/Centre`
(`WaterfallVillageCapital`) → `missions_reverie.OuvrirTableau()`. La fiche
affiche « Récompense : 300 Poké » (`interface_tableau_reverie.lua`) et
`missions.Reclamer()` paie par `GAME:AddToPlayerMoneyBank(300)`
(`missions_reverie.lua`, `RECOMPENSE = 300`).
Les missions spéciales du Marché Noir se brancheront dans ce même tableau :
type de mission « Marché Noir » à côté des missions d'exploration, fiche
avec récompense en Black Tickets, `Reclamer` payant via
`GAME:GivePlayerItem('black_ticket', n)` au lieu des Poké (patron existant
chez les Kecleon). Aucune mission nouvelle inventée.
Un second tableau physique dans la salle du Marché Noir reste possible plus
tard, posé via l'éditeur uniquement (export JSON, coin haut-gauche grille
8 px) ; l'objet natif `Mission_Board` existe déjà (`base/Content/Object/Mission_Board.dir`).

### 6.4 Statut (doc + recoupement GitHub 2026-12-31)
Icône livrée et documentée. **L'économie Black Ticket (fiche d'objet +
menus marchands + tableau des missions) n'est pas implémentée dans le build
v1.0.0** ; elle s'intégrera ensuite sur la base des boutiques Kecleon.
Recoupement GitHub du 2026-12-31 : aucun `black_ticket` dans `main`,
`wip/reverie-integration-kingambit-cafe` ni `mission1-mission2-marche-noir`
(scripts/docs/tools) — conforme au §6.4 du document. Les objets Méga/Z et
leurs icônes existent bien sur `main` (35 `held_z_*.json` dans
`base/Data/Item`, add-on `addons/Mega_Stones_Reverie` : 83 fiches), mais
aucun marchand ne les vend encore (listes Kecleon sans Mega/Z ; marchands
du Marché noir en dialogues seuls).

## Reste à implémenter (revendiqué par le doc)
1. Fiche `black_ticket.json` + banque `.dir` 14×14 + glyphe de police + index sync.
2. Vérification moteur de l'API de retrait d'un nombre d'items du sac.
3. Menus marchands Marché noir sur le modèle Kecleon, prix en Black Tickets
   (listes d'étal incluant Méga-Gemmes / Cristaux Z à définir).
4. Type de mission « Marché Noir » au tableau de Réverie, récompense en
   `GivePlayerItem('black_ticket', n)`.
5. Branchement de l'animation Mimikyu (v25 validée) au paiement Black Ticket
   pour l'ouverture de coffres.

## Précisions de l'auteur (2026-12-31, après relecture)

- **Émoticônes** : ce sont celles des **planches du pack** qui iront dans
  les **listes d'objets à vendre des marchands du Marché noir** — pas les
  pictogrammes actuels des fiches.
  (Mise en œuvre : les listes utilisent les glyphes des fiches Mega/Z du
  projet, faute de correspondance case→espèce établie pour les planches
  du pack — voir `BLACK_TICKET_IMPLEMENTATION.md`.)
- **Interaction marchand** : devant leur comptoir, comme les boutiques
  des comptoirs de Réverie ; pour l'ouverture des caisses, menu + prix
  par boîte — chez Mimikyu : paiement en Black Tickets, puis sa séquence
  v25 validée du workspace est rejouée (chaque marchand rejoue ensuite
  sa propre séquence validée après paiement).
- **Modèle de quête** : celui des missions de Réverie, appliqué sur
  **chaque tableau de Réverie Town** (TableauReverieNord/Centre →
  `missions_reverie.OuvrirTableau()`).
- **Tableau du Marché noir (particulier)** : missions de **capture / vol**
  (et assimilées) qui rapportent des **Black Tickets** ; cette monnaie sert
  à s'offrir les **services du Marché noir** (achats Méga-Gemmes/Cristaux Z
  chez les marchands, ouverture de caisses chez Mimikyu…).

## Modèles des comptoirs et tableaux de Réverie vérifiés sur GitHub (main, 2026-12-31)
- `game/Data/Script/destiny/boutiques_kecleon.lua` : étals Zig/Zag
  (`UI:ShopMenu`, stocks quotidiens, prix ×5 de la valeur de vente).
- `game/Data/Script/destiny/ground/WaterfallVillageCapital/init.lua` :
  `ComptoirForgeTinkaton` (x1080,y1008, poste derrière comptoir),
  ouverture de boîtes à la forge (menu + prix par boîte, ~l.2501/2519),
  `TableauReverieNord_Action` / `TableauReverieCentre_Action` →
  `missions_reverie.OuvrirTableau()` (~l.2120).
