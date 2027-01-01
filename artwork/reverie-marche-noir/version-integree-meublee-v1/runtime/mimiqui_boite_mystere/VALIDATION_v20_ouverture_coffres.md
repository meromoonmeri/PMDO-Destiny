# Validation — Animation Mimikyu v20 (2026-12-31)

**Décision de l'utilisateur : la v20 est VALIDÉE.** C'est l'animation que
Mimikyu jouera quand on lui a payé (avec un **Black Ticket**) pour ouvrir
des coffres au Marché noir.

## Version de référence (à intégrer au jeu)
- Script : `creer_animation_mimiqui_v20.py` (v20.1, dessin programme natif)
- Aperçu : `apercu_mimiqui_v20.gif` / `.mp4` (22 frames, 2485 ms)
- Frames : `frames_v20/` · Planche : `planche_mimiqui_v20.png`
- Manifeste : `manifeste_v20.json`

## Séquence v20
1. De face, étoiles losange jaunes sur les yeux (scintillement).
2. Retournement dos au client.
3. **POUF !** Disparition sur le côté droit façon ninja en une frame,
   image rémanente horizontale (fantômes dos qui s'estompent) + lignes de vitesse.
4. **Amas de fumée façon Câlinerie** à sa place (gros nuage blanc-crème,
   bouffées Smoke_White natives teintées crème) qui éclate puis se dissipe.
5. Retour de face **dans l'autre sens** : réapparaît par la droite, fonce
   vers la gauche jusqu'à sa place, atterrit dans la fumée restante.
6. Les étoiles reviennent sur les yeux, calme final.

## Variantes écartées
- **v21** (étoiles façon Câlinerie + satellites, centres +2 px plus bas) :
  non retenue — la v20 reste la référence malgré ce raffinement.
- v16/v17 (griffes d'ombre) : abandonnées pour cette scène « coffres »
  (la capacité Griffes reste un chantier séparé).

## Reste à faire (intégration jeu, plus tard)
Brancher la séquence dans le script du Marché noir
(`game/Data/Script/destiny/ground/reverie_marche_noir/init.lua`) :
au moment où le joueur paie avec un Black Ticket pour ouvrir un coffre,
Mimikyu joue l'animation v20 (retournement, disparition latérale +
amas façon Câlinerie, retour de face). Aucun commit effectué à ce jour.


## Capacité Griffes (séparé) — REJETÉE le 2026-12-31
La capacité v3 installée (`Griffes_Mimikyu.dir`, tentacules pixel-art
dessinés par programme) est **rejetée par l'utilisateur** : les griffes
ne sont pas assez qualitatives. Si la capacité est reprise un jour, ce
sera sur le design main-griffe de référence de la scène v17
(`griffe_main_reference_detouree.png`, image-45), pas sur les tentacules v3.
