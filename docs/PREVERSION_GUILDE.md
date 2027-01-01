# PMDO Destiny 0.8.7 — Préversion des intérieurs de la Guilde

**Version :** 0.8.7 (préversion)  
**Canal :** préversion de test Windows x64  
**Périmètre :** mise à jour des 15 salles intérieures de la Grande Guilde Destiny  
**Distribution :** archive complète autonome produite par le workflow GitHub Actions « Build Windows »; ce n’est pas un patch incrémental ni un installateur.

## Changements

- Mise à jour des cartes jouables de la Guilde : accueil, salle des missions, grand salon, bureau du Maître, carrefour, réfectoire, cuisine, réserve, couloirs est et ouest, quatre dortoirs et chambre des héros.
- Intégration des retouches visuelles des salles dans leurs cartes de jeu, avec les banques de tuiles correspondantes.
- Ajout de la fontaine animée du couloir est et de ses vérifications de collision.
- Mise à jour du bureau du Maître (fenêtre centrale, bibliothèques et végétation) et de la cuisine (architecture et décor).
- Ajout des fenêtres de cuisine adaptées aux ambiances Aube, Jour, Crépuscule et Nuit.
- Conservation du réseau de passages et des marqueurs de déplacement de la zone dédiée `guilde_destiny_interieur`.

## Installation de la préversion Windows

1. Télécharger l’artefact **PMDO-Destiny-0.8.7-Windows-x64** depuis le run GitHub Actions correspondant à cette préversion.
2. Extraire toute l’archive dans un nouveau dossier accessible en écriture; ne pas mélanger les fichiers avec une ancienne installation.
3. Lancer `JOUER_A_DESTINY.bat`.
4. Conserver une copie de sauvegarde des données de jeu existantes avant tout essai.

L’archive est une version autonome complète; il n’est pas nécessaire d’installer PMDO séparément. Elle est destinée à Windows x64.

## Limites de cette préversion

- Il s’agit d’une préversion, pas d’une version stable ni d’une publication de release.
- Les contrôles automatiques et le smoke test de l’exécutable attestent le résultat du build; ils ne remplacent pas une partie complète vérifiée manuellement.
- Les placements enregistrés uniquement dans le `localStorage` de l’aperçu navigateur ne sont pas exportés automatiquement. Cette préversion contient les cartes et ressources du jeu intégrées au dépôt.
- Les crédits et notices du projet restent dans l’archive du jeu.
