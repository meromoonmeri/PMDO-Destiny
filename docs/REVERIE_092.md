# Pokémon Mystery Dungeon: Destiny 0.9.2 — Réverie : Marché noir et fleurs

**Type prévu : préversion publique Windows x64**

**Base :** version 0.9.1

**Moteur :** PMDO 0.8.14

## Nouveautés et corrections

- Marché noir : correction des ombres sud-est et sud-ouest et remplacement de 64 cellules du tapis central par les tuiles nettes de l’atlas.
- Marché noir : repositionnement des étals/personnages concernés, correction de leur alignement et contrôle des collisions et du passage entre les deux sorties.
- Extérieurs de Réverie : ajout de fleurs animées au Carrefour des falaises et au Sentier boisé, sur un calque dédié; les tests statiques confirment que le terrain de base, les entités et les collisions sont préservés.
- Défilé des sources et Lacets : musique réglée sur `Shady Shop.ogg`, comme au Marché noir.

## Installation

Sauvegardez vos parties et fermez le jeu avant toute installation. Utilisez le ZIP de mise à jour uniquement depuis la version indiquée dans son nom; sinon, installez l’archive Windows complète dans un nouveau dossier. Vérifiez l’archive avec le fichier SHA-256 fourni.

## Validation et publication

Les tests statiques ciblés du Marché noir et des fleurs extérieures passent; les références OGG des deux couloirs ont également été vérifiées. Ces contrôles ne remplacent pas un parcours de jeu. La construction Windows x64, son smoke test et la validation en partie ne sont pas encore réalisés pour cette version. Avant publication, la CI Windows doit réussir et les autorisations de redistribution applicables doivent être confirmées.
