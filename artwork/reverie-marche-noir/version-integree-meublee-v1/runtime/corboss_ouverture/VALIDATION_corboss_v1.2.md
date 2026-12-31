# Validation — Animation Corboss ouverture de boîte (2026-12-31)

**Décision de l'utilisateur : VALIDÉE (v1.2, avec son).** « Parfait, j'adore. »

## Version de référence
- Script : `creer_animation_corboss_ouverture_v1.py` (v1.2)
- Aperçus : `apercu_corboss_ouverture_v1.gif` (muet) + `.mp4` **avec son**
- Planche : `planche_corboss_ouverture_v1.png` · Manifeste : `manifeste_corboss_ouverture_v1.json`
- Audio : `audio_corboss.wav` (mix des sons natifs PMDO)

## Séquence
1. Extinction progressive des lumières (clic `DUN_Switcher` en fin d'extinction).
2. Projecteurs Encore (`Encore_Spotlight_Front/Base`) qui s'allument
   successivement et balayent en diagonale en se croisant au-dessus de la scène.
   **Pas de pastilles-source visibles** (retirées en v1.2).
3. Corboss dos tourné : il prépare quelque chose dans le mystère
   (petites étincelles basses retravaillées près de sa griffe).
4. Retournement lent face au joueur, faisceaux convergents sur lui
   (`DUN_Encore_2`).
5. Flash blanc puissant + applaudissements (`DUN_Encore`).

## Reste à faire (intégration jeu)
Brancher dans le script du Marché noir : à la confirmation d'ouverture
d'une boîte auprès de Corboss, jouer la séquence (assombrissement de
l'écran + faisceaux natifs + sons). Aucun commit effectué à ce jour.
