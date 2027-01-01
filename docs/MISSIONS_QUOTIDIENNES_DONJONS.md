# Missions quotidiennes des donjons — Reverie Town (officiel) & Marché noir

Même système de tableaux qu'avant, mais **chaque jour de nouvelles offres**
(3 par tableau, générées de façon déterministe à partir du jour en ville :
même jour = mêmes offres, aucun hasard à la réclamation). Types pompés sur
les postes d'**Explorers of Sky** (Skytemple) : sauvetage, livraison,
prime/arrestation, exploration, capture, vol, missions spéciales — et même
des **contrats-pièges** au Marché noir.

## Fichiers

| Fichier | Rôle |
|---|---|
| `missions_quotidiennes.lua` | cœur : génération quotidienne, état, preuves, récompenses, points/rangs, migration ancien système |
| `interface_tableau.lua` | panneau + fiche génériques (Haut/Bas pour choisir, Confirmer = fiche/accepter/réclamer) |
| `missions_reverie.lua` | façade officiel : Pokédollars, bonus objets, points + rang, dialogues de montée de rang |
| `missions_marche_noir.lua` | façade Marché noir : Black Tickets, dialogues de piège/contrat |
| `interface_tableau_marche_noir.lua` | shim de compatibilité |
| `services/missions/init.lua` | journalise l'étage max atteint par donjon (`SV.Destiny.EtagesMax`) — best-effort protégé |
| `souterrain_scene.lua` | objets d'interaction : 2 tableaux MN existants + tableau officiel (défilé, près des gardes) |

## Types et preuves (vérifiées au tableau, par instantanés)

| Type | Tableau | Objectif | Preuve |
|---|---|---|---|
| Sauvetage | Reverie | retrouver un Pokémon en donjon | espèce recrutée (équipe/assemblée) |
| Livraison | Reverie | retrouver un objet pour un client | objet en plus dans le sac |
| Prime | Reverie | vaincre une espèce cible en donjon | compteur de combat (expérience rapportée ≥ seuil) **ou** cible recrutée |
| Exploration | Reverie | atteindre l'étage N d'un donjon | étage journalisé par le service (repli : compteur de combat ×1,5) |
| Mission spéciale | Reverie | 2 objectifs (recruter + rapporter) | les deux changements |
| Capture | Marché noir | recruter l'espèce cible | équipe/assemblée |
| Vol | Marché noir | rapporter l'objet cible | sac |
| Prime noire | Marché noir | comme Prime, payée en BT | compteur / recrutement |
| Contrat anonyme | Marché noir | 2 objectifs, 40 BT annoncés | les deux changements — **mais certains sont des pièges** |

**Pièges** : décidés à l'avance (jour + emplacement, imprimés dans la
mission). Piège = 5 BT + un **Gummi Rouge maudit** (`GivePlayerItem(..., true)`)
et le partenaire commente. Honnête = les 40 BT annoncés.

## Points et rangs d'explorateur (Reverie uniquement)

Points EoS : E 10 · D 15 · C 25 · B 40 · A 70 · S 120.
Rangs Destiny : Normal → **Bronze 100** (Baie Leppa ×2) → **Argent 300**
(Gummi Bleu ×2) → **Or 700** (Orbe Scanner) → **Diamant 1 300**
(Graine Revivante) → **Super 2 100** (Remède total) → **Ultra 3 200**
(Orbe Évasion) → **Hyper 4 600** (CT Vol) → **Master 6 500**
(Graine Revivante ×2) → **Grand Maître 9 000** (Orbe Lumineuse ×2).
Le badge et les points s'affichent en tête du tableau officiel ; la montée
de rang est annoncée par le partenaire. Le Marché noir ne donne aucun point.

Donjons cités : **Bois Perdu** (7 étages), **Falaises du Nord**,
**Grotte de la Cascade**. Une mission active à la fois par tableau ; elles
ne périment pas (les offres, elles, changent chaque jour).

## Placement v1 & limites connues

- Marché noir : les 2 meubles existants (sud-est émeraude, sud-ouest
  lierre) ouvrent le nouveau tableau.
- Reverie : objet d'interaction à la porte du défilé (près des gardes,
  rect 240,92). Pour le poser sur la place de Reverie Town : placer le
  meuble « tableau » dans la carte `reverie_centre` et ajouter l'objet
  d'action équivalent dans le script de cette carte (le crochet
  `destiny.missions_reverie.OuvrirTableau()` est prêt).
- Le badge dans le **menu principal** n'est pas exposé par l'API Lua du
  moteur : il est visible au tableau officiel (+ dialogues). À brancher
  si un hook de menu apparaît.
- Le compteur de prime est un **différentiel d'expérience d'équipe**
  (le moteur n'expose pas d'événement « ennemi vaincu » aux scripts de
  terrain) ; le recrutement de la cible vaut preuve directe.

## Affichage (modèle de la guilde de référence)

Repris de la référence externe (`Data/Script/mission_gen.lua`) : BoardMenu
(liste) et JobMenu (fiche), menus natifs PMDO ScriptableMenu + MenuCursor,
aucune modification de l'UI du moteur. Positions/glyphes/couleurs identiques :
titre + page `(1/1)`, pied `Acceptées : X/1`, ligne = glyphe papier
(`\uE10E`, fermée = disponible) / lettre ouverte (`\uE10F`, prise) / coche (`\uE10A`) ; le papier (`\uE110`) reste reserve aux news/gazettes/tracts, titre, lieu
(nom de zone colore du moteur, etage cyan `[color=#00FFFF]B3[color]F`),
difficulte coloree a droite (table de la guilde de référence E #F8F8F8, D #F8C8C8, C #40F840,
B #F8C060, A #00F8F8, S #F80000), ligne prise en rouge. Fiche
« Résumé de la mission » : phrase du client, Client (cyan) / Objectif /
Lieu / Difficulté `lettre (points)` / Récompense (montant cyan + glyphe
piece `\uE024`, bonus mystère « + ? »). Le badge/rang Destiny s'affiche
dans le menu de choix avant le tableau officiel.
Reste propre a Destiny : preuves par instantanes au tableau et 1 mission
active par tableau (guilde de référence : validation dans les donjons via les missions
COMMON du moteur, jusqu'a 8 missions prises, recompenses chez un PNJ).

## IDs des donjons (confirmés dans le code)

`missions_quotidiennes.lua` (`DONJONS`, en tête de fichier) référence trois
donjons PMDO : `lost_wood` (Bois Perdu, 7 étages), `falaises` (Falaises du
Nord, 9 étages), `grotte_cascade` (Grotte de la Cascade, 5 étages). Les
données des donjons vivent dans la base PMDO (absentes de ce dépôt Destiny) :
la confirmation des noms et étages affichés en jeu reste à faire en PMDO Dev
(§14 de la note 1.0.3).

## Tests

- Simulation lupa (stubs moteur) : 27 checks — migration, variété des 9
  types sur 14 jours, preuves (équipe/sac/compteur/étage/double),
  montée Bronze à 100 pts, contrat piège (5 BT + maudit) vs honnête (40 BT).
- À valider en PMDO Dev : acceptation/réclamation aux deux tableaux,
  navigation Haut/Bas de la fiche, dialogue de montée de rang, sac plein.
