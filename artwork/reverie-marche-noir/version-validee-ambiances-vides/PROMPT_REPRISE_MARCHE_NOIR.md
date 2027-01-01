# Prompt de reprise — Marché noir (prochain agent)

Copier-coller le bloc ci-dessous à l’agent qui reprend le Marché noir.
Ne contient aucun token : ne jamais en écrire dans les fichiers, commits ou réponses.

```text
REPRISE : intégrer l’immobilier du Marché noir sur les maps validées (PMDO Destiny)

## Branche et dossier de travail
- Dépôt : https://github.com/meromoonmeri/PMDO-Destiny
- Branche de travail : wip/reverie-integration-kingambit-cafe
  (dernier commit connu : c192e84 « Marché noir : maps 4 ambiances validées finales
  (vides, sans immobilier) + éditeur de placement » — vérifie le tip distant avant de partir)
- Base jeu : branche release/0.9.9, release v0.9.9 :
  https://github.com/meromoonmeri/PMDO-Destiny/releases/tag/v0.9.9
- Méthode projet-création (à lire) : https://github.com/meromoonmeri/projet-creation-pmdo
  GUIDE_CREATION_DE_MAP.md, METHODE_MAGENTA_ET_GENERATEUR.md, AGENTS.md, REPRISE_MAPS.md

## Maps VALIDÉES FINALES (ne pas régénérer la géométrie)
Dossier : artwork/reverie-marche-noir/version-validee-ambiances-vides/
- NOTE_VERSION_VALIDEE_FINALE.md  → lis-la en premier, c’est la référence.
- ambiances/reverie_marche_noir_jour.png        (672×448, isolée, VIDE, vitre blanche)
- ambiances/reverie_marche_noir_aube.png        (672×448, isolée, VIDE, vitre rose)
- ambiances/reverie_marche_noir_crepuscule.png  (672×448, isolée, VIDE, vitre orange)
- ambiances/reverie_marche_noir_nuit.png        (672×448, isolée, VIDE, vitre bleu nuit)
  → 4 géométries strictement identiques, grille 8 px (84×56), sol lisse sans petits cailloux,
    texture rocheuse de référence, layout : fenêtre nord-centre, 2 chutes+bassins au nord,
    passage ouest, entrée sud.
- ambiances/reverie_marche_noir_<ambiance>_eau-animee.png : eau animée APNG 5×180 ms.
- ambiances/calque_eau_anime.png : calque eau seul animé (transparent hors eau).
- source/marche-noir-redu_pack.png : master produit ; source/appliquer_ambiances_eau.py :
  détourage magenta + filtres d’ambiance + animation d’eau (paramètres en tête de script).

## Éditeur de placement (l’immobilier se place là, pas à la main dans le code)
Dossier : artwork/reverie-marche-noir/version-validee-ambiances-vides/editeur/
- Lancer : python3 -m http.server 8123 --bind 0.0.0.0  (depuis ce dossier), ouvrir index.html.
- Palette : 16 pièces Marché noir (elements/ du dépôt, layout d’origine pré-chargé)
  + 20 pièces Réverie Café Métano (découpées des banques natives, pixels inchangés).
- Export attendu de l’auteur : placements_marche_noir.json
  (coordonnées natives coin haut-gauche, grille 8 px, z, retournement, fichier source).
  → Demande ce JSON à l’auteur s’il n’est pas dans le dépôt. À défaut, repars du layout
    pré-chargé de l’éditeur (positions.json) et signale-le.

## Ta mission
1. Intégrer le mobilier du JSON comme objets indépendants AVEC collisions :
   stands, comptoirs, chaque caisse, tables, tabourets, braseros.
   Garde les 4 ambiances synchronisées (mêmes positions/collisions partout).
2. Eau animée sur son propre calque (APNG calque_eau_anime ou animation moteur),
   même silhouette que les bassins validés.
3. Garde les noms des PNJ, les passages et les scripts existants
   (game/Data/Script/destiny/ground/reverie_marche_noir*/).
4. Recalcule les trajets de la cinématique (destiny/chemin.lua) sur la grille finale :
   corrige arrêts bloqués/superposés, vérifie que chaque PNJ reste accessible pour lui parler.
5. Sortie dans un NOUVEAU dossier, sans écraser l’ancienne version ni les grounds runtime
   existants tant que l’intégration n’est pas validée en jeu.
6. Avant intégration : aperçu côte à côte (ancienne map / nouvelle map meublée / référence sol).
   Lance les tests sans les affaiblir. Teste en jeu si possible, sinon écris « non testé en jeu ».

## Méthode (rappel projet-création)
- Références au outil de production du projets ; si tu n’en as pas, dis-le : ne simule pas le rendu en code.
- Sol complet séparément, puis décor sur magenta ; mobilier sur planches magenta.
- Détourage par rapport de canaux avec frange antialiasée ; réduction à facteur uniforme,
  par classe, palette commune sans dither ; sortie native 8 px sans rééchantillonnage flou.
- Calques séparés : sol, eau, roche, tapis, ombres, premier plan.
- Le rendu produit brut n’est jamais livré tel quel.

## Sécurité
- N’écris aucun token/secret dans les fichiers, commits ou réponses.
- Push uniquement sur wip/reverie-integration-kingambit-cafe, après validation ;
  demande les credentials à l’auteur par le canal prévu, ne les colle pas dans le dépôt.

## Livrable de ta reprise
- Commit sur la branche WIP avec : maps meublées intégrées (4 ambiances),
  le JSON de placements utilisé, une courte note de ce qui a été testé (ou « non testé en jeu »),
  et les écarts restants (collisions, chemins, palette native).
```

## Références citées par ce prompt

- Maps validées + note : `artwork/reverie-marche-noir/version-validee-ambiances-vides/`
- Anciens éléments détourés du Marché noir : `artwork/reverie-marche-noir/elements/`
  (+ `positions.json`, layout d’origine pré-chargé dans l’éditeur)
- Sources runtime d’origine : `artwork/reverie-marche-noir/runtime-map-source/jour.png` (+ aube/crépuscule/nuit)
- Grounds runtime actuels (à ne pas écraser avant validation) :
  `game/Data/Ground/reverie_marche_noir*.rsground`, tuile `game/Content/Tile/Destiny_reverie_marche_noir.tile`
- Scripts de la map : `game/Data/Script/destiny/ground/reverie_marche_noir*/init.lua`
- Réverie Café Métano : banques natives `Town_Town_Cafe_Objects*` (Réverie commit `da6c2130…`),
  références conservées dans `projet-creation-pmdo/source/cafe_multietage_v1/references/`
- Méthode : `projet-creation-pmdo` — `GUIDE_CREATION_DE_MAP.md`,
  `METHODE_MAGENTA_ET_GENERATEUR.md`, `AGENTS.md`, `REPRISE_MAPS.md`
