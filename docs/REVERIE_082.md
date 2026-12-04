# Pokémon Mystery Dungeon: Destiny 0.8.2 — préversion expérimentale

Cette préversion est issue de la branche `wip/reverie-integration-kingambit-cafe`. **Sauvegardez votre dossier `SAVE` avant toute installation ou mise à jour.** Les mécaniques ci-dessous sont nouvelles et n'ont pas encore été testées exhaustivement en partie complète.

## Capacités Z : huit nouvelles signatures

Huit capacités Z exclusives rejoignent les 35 de la 0.8.1. Les cristaux s'obtiennent à la Source (« Cristaux Z »), comme les autres :

| Capacité Z | Pokémon (formes) | Capacité de base | Cristal |
|---|---|---|---|
| Fracture du Monde Distorsion | Giratina (Alternative, Originelle) | Revenant | `held_z_distortion_world_rupture` |
| Annihilation Ordre-Z | Zygarde (toutes formes) | Force Chtonienne | `held_z_z_order_annihilation` |
| Brasier Vérité Absolue | Reshiram | Flamme Bleue | `held_z_absolute_truth_blaze` |
| Fulgurance Idéal Suprême | Zekrom | Charge Foudre | `held_z_supreme_ideal_thunderstrike` |
| Cataclysme Continent Originel | Groudon (normal, Primo) | Lame Pangéenne | `held_z_primal_continent_cataclysm` |
| Déluge Océan Originel | Kyogre (normal, Primo) | Onde Originelle | `held_z_primal_ocean_deluge` |
| Ascension Céleste Ultime | Rayquaza (normal, Méga) | Draco Ascension | `held_z_ultimate_sky_ascension` |
| Rayon de la Mort | Yveltal | Mort-Ailes | `held_z_oblivion_death_ray` (Yveltazélite) |

Le **Rayon de la Mort** peut pétrifier les ennemis touchés (nouveau statut **Statue**) : un Pokémon pétrifié ne peut ni agir ni récupérer de PV, et le moindre coup le brise. Il se libère au bout de quelques tours. Son sprite devient une statue de pierre fissurée, rendue par le moteur.

Les animations de plusieurs capacités Z existantes ont été refaites : Super Tourbillon Abyssal, Fulguro-Lance Gigavolt, Pyro-Explosion Cataclysmique, Pétalexplosion Éblouissante, Impact Choupinova, Colère du Gardien d'Alola, Fauche-Âme des Sept Étoiles, Hélio-Choc Dévastateur, Rayons Séléno-Explosifs et Apocalypsis Luminis.

## Méga-évolutions

- **Méga-Raichu X** : Électrik pur, talent Créa-Élec ; Attaque 135, Défense 95, Défense Spéciale 95.
- **Méga-Raichu Y** : Électrik pur, talent Annule Garde ; Attaque Spéciale 160, Attaque 100, Vitesse 130.
- **Méga-Mélodelfe** : nouvelle méga-évolution disponible à la Source. **Ses sprites et portraits dédiés ne sont pas inclus dans cette version** : le jeu affiche ceux de Mélodelfe en attendant. Les sprites dédiés de Méga-Raichu X et Y ne sont pas inclus non plus.

## Téracristallisation

- Chaque Pokémon téracristallisé porte désormais sa propre couronne et son propre scintillement, au lieu d'un effet commun.
- Correction : l'état Téra est bien nettoyé quand le Pokémon est mis K.O.

## État des tests et limites

- Les huit nouvelles capacités Z ont été vérifiées sur des bancs de test locaux (animations, dégâts, pétrification pour le Rayon de la Mort), pas encore dans une partie complète. Les huit directions n'ont pas toutes été vérifiées pour chaque capacité.
- Méga-Raichu X/Y et Méga-Mélodelfe ont été testés en combat sur un banc local (transformation et attaque).
- Les bancs locaux utilisaient un runtime Linux ; ils ne garantissent pas tous les comportements du build Windows.
- Les limites de la 0.8.1 restent applicables : [notes 0.8.1](https://github.com/meromoonmeri/PMDO-Destiny/blob/wip/reverie-integration-kingambit-cafe/docs/REVERIE_081.md).
