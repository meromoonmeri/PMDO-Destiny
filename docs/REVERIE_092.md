# Pokémon Mystery Dungeon: Destiny 0.9.2 — Réverie : Marché noir et fleurs

**Type : préversion publique Windows x64**

**Base :** version 0.9.1

**Moteur :** PMDO 0.8.14

## Nouveautés et corrections

- Marché noir : correction des ombres sud-est et sud-ouest et remplacement de 64 cellules du tapis central par les tuiles nettes de l’atlas.
- Marché noir : repositionnement des étals/personnages concernés, correction de leur alignement et contrôle des collisions et du passage entre les deux sorties.
- Extérieurs de Réverie : ajout de fleurs animées au Carrefour des falaises et au Sentier boisé, sur un calque dédié; les tests statiques confirment que le terrain de base, les entités et les collisions sont préservés.
- Défilé des sources et Lacets : musique réglée sur `Shady Shop.ogg`, comme au Marché noir.

## Installation

Sauvegardez vos parties et fermez le jeu avant toute installation. Utilisez le ZIP de mise à jour uniquement depuis la version indiquée dans son nom; sinon, installez l’archive Windows complète dans un nouveau dossier. Vérifiez l’archive avec le fichier SHA-256 fourni.

## Validation

- La suite de vérifications Windows de la CI a réussi.
- L’archive Windows x64 a été construite et le smoke test du jeu autonome a réussi.
- Les tests statiques ciblés du Marché noir et des fleurs extérieures passent; les références OGG des deux couloirs ont également été vérifiées.
- Le responsable du projet a confirmé la validation de gameplay et les autorisations de redistribution applicables.

La préversion v0.9.2 est publiée avec une archive Windows complète et une mise à jour depuis la v0.9.1.

CI : https://github.com/meromoonmeri/PMDO-Destiny/actions/runs/51416886058

SHA-256 (complète) : f81f011364703e0ba56bdd6e6a3d8aecb2072db4fa352bcc9fd0259392873b20

Mise à jour seule (0.9.1 -> 0.9.2) : `PMDO-Destiny-Update-0.9.1-to-0.9.2.zip`

SHA-256 (mise à jour) : a67a4dccce268a05ab4dc372b79624ae7f93f37328151322d344dd18651dccc2
