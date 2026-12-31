# Éditeur des salles internes — Destiny

Éditeur de placement pour les **salles intérieures** synchronisées depuis
les maps Kingambit (`tools/editeur_maps_destiny/maps_kingambit.json`),
sur le même modèle que l’éditeur du Marché noir (port 8124) et celui du
couloir (port 8126) : même catalogue de pièces (4580 entrées — dont les 135 ombres de la banque d'immobilier guilde Destiny, récupérées le 2026-12-31 — servi depuis
`editeur-complet/catalogue.json` sans copie), magnétisme 8 px, grille,
collisions (auto, libres, murs peints), directions PNJ, sauvegarde serveur.

## Lancement

```bash
cd tools/editeur_salles_internes
python3 servir_salles_internes.py            # port 8127
# ou : python3 servir_salles_internes.py 8128
```

Puis ouvrir `http://localhost:8127/` (Ctrl+F5 si une ancienne page est en
cache — le serveur envoie `Cache-Control: no-store` comme les autres
éditeurs).

## Salles incluses (36)

| Groupe | Salles |
|---|---|
| Guilde Destiny | `guilde_destiny_*` (accueil, bureau du maître, carrefour, chambre du héros, couloirs est/ouest, cuisine, dortoirs nord/sud 1-2, grand salon, **missions**, réfectoire, réserve) |
| Guilde — rooms natives | `guild_heros_room`, `guild_storage_room` |
| Réverie — maisons & services | `reverie_*_home` (electric/fire/grass/normal/rock/water), `reverie_inn`, `reverie_post_office`, `reverie_hutte_aquatique` |
| Café Spinda | `caféspindaaccueil`, `spindacaféétage1`, `spindacaféétage1salle2` |
| Dojos | `ledian_dojo`, `dojo_ossatueur`, `dojo_kingambit`, `dojo_kingambit_arene`, `dojo_kingambit_reliques`, `dojo_kingambit_sanctuaire` |
| Maison d'équipe | `maison_equipe_falaise` |

Exclues à dessein : `reverie_marche_noir*` (éditeur 8124),
`reverie_couloir_*` (éditeur 8126) et les extérieurs/ambiances.

## Fonctionnement

- **Fond** : la vignette 512 px de la map (`/thumbs/<stem>.png`, dossier
  `tools/editeur_maps_destiny/thumbs`). Les coordonnées internes sont les
  **pixels natifs** de la map (grille × 8 px, cellule PMDO) ; l’affichage convertit.
  Si un rendu pleine résolution est déposé dans `renders/<stem>.png`
  (à côté du serveur), il est utilisé automatiquement à la place.
- **Placer** : clique une pièce du catalogue pour l’armer (fantôme qui
  suit la souris), clique la salle pour poser — pièce centrée, magnétisme
  8 px si coché. `Maj` + clic = poser plusieurs. Cliquer une pièce déjà
  posée avec une pièce armée pose la nouvelle pièce par-dessus.
- **Déplacer** : glisser une pièce. **Panneau Sélection** : retourner,
  dupliquer, échelle, calque ↑/↓ (`sol` / `objet` / `premier_plan`),
  pavé 8 directions + nom d’entité pour les Pokémon, supprimer
  (`Suppr`).
- **Collisions** : bande basse auto pour les meubles (aucune pour
  tapis/lumières/décors), empreinte 16×16 au pied pour les Pokémon ;
  « Placer une collision libre » trace un rectangle ; « Peindre les
  murs » peint/efface des cellules de 8 px (fusionnées en rectangles
  dans `collisions_libres`, source `murs_peints`).
- **Sauvegarde serveur** (bouton orange, `Ctrl+S`) :
  `POST /api/disposition-salle` écrit `plans/<stem>.json` (plan complet,
  prioritaire au chargement) et `plans/<stem>.placements.lua` (table Lua
  des placements, prête pour un script de salle). Repli navigateur :
  `localStorage` par salle + téléchargement JSON si le serveur est
  injoignable. **Aucun `.rsground` n’est modifié**, comme pour le
  Marché noir : le plan JSON est la source de vérité, la synchronisation
  vers la map se fait ensuite dans le build du jeu.
- **Exports** : JSON (`disposition_<stem>.json`) et PNG (fond + pièces +
  collisions en tirets si elles sont affichées).

Le répertoire `plans/` est créé au premier lancement ; les plans
sauvegardés y vivent par salle (`<stem>.json` + `<stem>.placements.lua`),
avec date de sauvegarde relue à l’ouverture (`● plan serveur` dans le
sélecteur).
