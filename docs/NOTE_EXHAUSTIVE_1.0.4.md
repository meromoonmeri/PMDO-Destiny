# Note exhaustive — mise à jour 1.0.4

Date : 2027-01-01. Base : `v1.0.3` (tag `fcaba27e`), branche
`destiny-avancement-beta`. Cette note couvre tout ce qui a changé
depuis la 1.0.3 ; le reste du contenu 1.0.3 est dans
`docs/NOTE_EXHAUSTIVE_1.0.3.md`.

## Contenu de la 1.0.4

### Voix des PNJ (réécriture complète, registre familier/goofy)
- `d37f8410` : les 31 entités nommées + 22 espèces visiteuses du
  générateur réécrites avec une personnalité/obsession propre par
  Pokémon (Bastos le chef qui croque les baskets, Morgane la
  comploteuse, Gaston qui goûte tout…), lignes mission/prime,
  scènes de connexion et scènes du couloir. Fin des phrases
  « poétiques » d'adulte.
- `3441dffd` : cinématiques en dur (défilé d'arrivée §7, visite des
  trois marchands, portail du couloir, grille d'accueil) dans la
  même voix ; gestuelle alignée sur le guide cutscene
  (sweatdrop avant les répliques nerveuses, exclaim sonné au STOP,
  sweating quand Escroco se dégonfle).

### Interactions à la manière de la guilde de référence (`9b81a466`, audit dans `docs/AUDIT_INTERACTIONS_PNJ.md`)
- Parler à un PNJ : il se retourne vers le héros ; le partenaire
  regarde l'interlocuteur (marché, défilé, couloir).
- Marchands : face au joueur à l'ouverture ; les animations
  d'après-achat se terminent face au héros.
- Scènes de groupe du marché (12) : les deux PNJ remarquent le
  héros et son partenaire, les saluent par une intro dédiée
  (« Deux ptits ! Je note tout : costumes, baskets, tout ! »),
  puis discutent face à face.
- Discussions aux tableaux de quêtes/primes (2) : tous les membres
  se retournent, le plus proche salue les visiteurs, la discussion
  se joue face à eux.
- **Prénoms** : les 54 entrées (32 entités + 22 espèces) ont un
  prénom fixe coloré de la couleur du type principal de l'espèce,
  introduit dans l'accueil (« Moi, c’est [color=#705746]Morgane[color]… ») ;
  les visiteurs de nuit prennent leur prénom comme surnom.
  **Lino** (Mascaïman) complète les gardes du défilé avec une fiche
  complète.
- **Rêverie Town** : le lieu est nommé et coloré en or dans les
  dialogues (`[color=#F8C060]Rêverie Town[color]`).

### Marchands qui viennent au comptoir (commit de lancement)
- `boutiques.Ouvrir` : le marchand avance pas à pas vers le joueur
  (max 48 px), s'arrêtant sur la première case bloquée via
  `map:GetObstacle` — il vient jusqu'à son comptoir sans jamais le
  traverser, de quelque côté qu'on l'aborde (avant : simple
  glissement horizontal le long du stand). Retour à sa place à la
  fermeture.

### Braseros de la falaise de guilde (commit de lancement)
- `tools/poser_braseros_guilde_cliff.py` : deux braseros posés de part
  et d'autre de la PorteGuilde sur `guilde_cliff` (4 phases). Flammes
  et coupe copiées du calque « Premier plan » du Marché noir ; lumière
  de nuit alignée sur celle du Marché (éclaircissement radial chaud du
  calque Floor, multiplicateurs mesurés sur le composite du Marché par
  phase — le calque « Lumières » du Marché, fait pour son sol de grotte,
  n'est pas copié tel quel). Emprise des coupes bloquée au sol.

### Documentation
- `4418c4d1` : état réel du §14 dans `PREPARATION_1.0.3.md`,
  sélection 8130 revalidée, IDs des donjons documentés.
- `docs/AUDIT_INTERACTIONS_PNJ.md` : audit de référence vs Rêverie.

## Audit de lancement 1.0.4
- Lua : 21 scripts Destiny, 0 erreur de syntaxe.
- Générateur : 540 répliques (54 entrées × 10), harnais mission OK.
- Maps inchangées depuis l'audit 1.0.3 (renders 0 orpheline ×8),
  sauf `guilde_cliff` ×4 phases (braseros ci-dessus, renders
  re-vérifiés 0 orpheline après pose).
- Éditeurs : 8124/8127/8130/8135 HTTP 200, 8126 redirection (302).

## Reste à valider en PMDO Dev (non coché)
Hérité du §14 de la 1.0.3 (`docs/PREPARATION_1.0.3.md`) + nouveautés :
- Approche des marchands jusqu'au comptoir selon les collisions
  réelles des stands ; retournement du héros pendant les scènes.
- Intros de scènes et de tableaux vues en jeu ; prénoms colorés
  affichés dans les boîtes de dialogue.
- Cinématique d'arrivée §7, variantes mission/prime en conditions
  réelles, grille d'accueil de la guilde (visuel).
- P1 : speckles composites 186 px → cible < 50 px ; `film.webm` à
  réenregistrer ; musique de remise toujours bloquée (seul
  `Shady Shop.ogg` dans le dépôt, appel en `pcall` silencieux).
