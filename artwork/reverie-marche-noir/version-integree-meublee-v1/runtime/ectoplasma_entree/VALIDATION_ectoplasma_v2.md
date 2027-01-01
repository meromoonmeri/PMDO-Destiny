# Validation — Animation Ectoplasma v2 (hide + phase obscure)

Statut : **VALIDÉE par l'utilisateur le 2026-12-31** (« parfait je valide »).
Référence courante pour l'animation d'Ectoplasma au Marché noir ; remplace la v1.

## Contenu validé
- Ectoplasma rentre **devant** l'entrée noire de son stand (placement éditeur 8124 :
  stand (88,56), Ectoplasma (136,136)), puis se cache en mode **« hide »** façon
  Voltorbe de la ville de base PMDO : flaque d'ombre native `Shadow_Sneak_Shadow`
  sous les pieds, tassement/enfoncement dans l'ombre, fumée inversée native
  `Shadow_Force_Smoke_Reverse` qui se contracte — disparition entièrement invisible.
- **Phase obscure** en textures de capacités Spectre existantes : portail
  `Dark_Void_Front`, orbes `Shadow_Ball`, fantômes `Curse`, fumées
  `Smoke_Purple`/`Smoke_Black`, anneaux d'énergie au sol ; scène assombrie.
- Ressortie inverse du hide (émergence depuis la flaque d'ombre devant l'entrée),
  de face, retour à sa place.

## Fichiers (runtime/ectoplasma_entree/)
- `apercu_ectoplasma_entree_v2.mp4` — MP4 avec son natif synchronisé (présenté)
- `apercu_ectoplasma_entree_v2.gif` — 32 frames, 3685 ms
- `planche_ectoplasma_entree_v2.png`, `manifeste_ectoplasma_entree_v2.json`
- `audio_ectoplasma_v2.wav`
- `creer_animation_ectoplasma_entree_v2.py` — script de génération
- `frames_v2/` — frames natives

Sons : DUN_Shadow_Sneak (entrée + émergence), DUN_Shadow_Force (hide),
DUN_Curse / DUN_Nightmare / DUN_Dark_Pulse (phase obscure).

Reste éventuel : intégration au script du Marché noir (non faite, comme pour
Mimikyu v20 et Corboss v1.2). Aucune installation dans le jeu à ce stade.
