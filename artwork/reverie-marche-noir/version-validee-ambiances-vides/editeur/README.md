# Editeur - Marche noir : placer le mobilier

Ouvrir `index.html` via le serveur local lance (`python3 -m http.server 8123 --bind 0.0.0.0` dans ce dossier), ou directement dans un navigateur (les assets sont relatifs, gardez l'arborescence).

## Sources (sans token, depots publics)
- Marche noir : **PMDO-Destiny, branche release/0.9.9**, `artwork/reverie-marche-noir/elements/` (16 elements detoures) + `positions.json` (layout d'origine pre-charge dans l'editeur). Ce sont des guides : bas et coins incomplets possibles.
- Réverie : **Cafe Réverie** (Reveriedude/Réverie, commit da6c2130..., via meromoonmeri/projet-creation-pmdo, `source/cafe_multietage_v1/references/`) : banques natives `Town_Town_Cafe_Objects.png` et `_Objects_Over.png` decoupees en 20 pieces (composantes connexes alpha, pixels natifs inchanges). Les banques Under (dessus de table) et Fringe ne sont pas incluses ; les planches SpindaCafe sont des rendus complets, non decoupees.

## Usage
- Cliquez un meuble dans la palette, puis cliquez la map pour le poser (ghost = apercu, magnetisme grille 8 px reglable). Glisser-deposer depuis la palette aussi possible.
- Glissez les meubles poses pour les deplacer ; fleches = pas de 8 px (Maj = 1 px), Suppr = retirer, Ctrl+D = dupliquer, double-clic = retourner.
- Ambiance (jour/aube/crepuscule/nuit) change la map isolee 672x448 et teinte approximatively les meubles dans l'editeur.
- Les placements sont sauvegardes dans le navigateur (localStorage) ; aucun envoi reseau.

## Exports
- `placements_marche_noir.json` : liste ordonnee par z, coordonnees natives coin haut-gauche (x,y en px sur 672x448, grille 8 px), taille, retournement, fichier source et section (Marche noir / Réverie).
- `marche_noir_<ambiance>_meuble.png` : composition 672x448 map + meubles (filtre d'ambiance applique aux meubles de facon approximative).

## Limites
- Non teste en jeu. L'integration PMDO (statiques/animés, collisions, scripts PNJ) reste a faire a partir du JSON exporte.
- Les meubles Réverie sont des pixels natifs du cafe Réverie : leur style lumineux (bois clair) peut trancher avec la roche sombre du Marche noir ; a vous de doser.
