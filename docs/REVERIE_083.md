# Destiny 0.8.3 — candidat de validation PMDO 0.8.13

Ce document décrit le candidat ; sa présence ne signifie pas qu’une release a été publiée.

- Migration PMDO 0.8.12 vers 0.8.13 avec les modifications Destiny préservées par fusion à trois versions.
- Raccordement des surcharges Quest, dont Falinks, et conservation explicite des poses locales Kecleon en conflit.
- Aucun retrait de carte, scénario, fonction ou crédit pour modifier artificiellement la provenance.
- Crédits et limites de provenance inclus dans le paquet ; références du moteur épinglées.
- Suite Linux complète 116/116 réussie ; compilations Release win-x64 et Linux réussies. Le premier passage de validation Windows a révélé quatre problèmes d’outillage/portabilité, corrigés et en attente du nouveau passage Windows.
- Fusion native complète réussie, 98 grounds Quest présents ; contrôle des ressources, scripts, index et départ.
- Le budget mémoire est isolé au helper de build ; le lanceur du jeu n’est pas contraint par cette modification.

## Limites avant publication

Le lancement Windows et une partie graphique complète ne sont pas encore validés au stade de ce commit candidat. Le test natif des catalogues produit trois sorties, mais le quatrième dépasse la durée allouée : ce contrôle global reste incomplet. Les réserves de redistribution de CREDITS restent à résoudre par des pièces pertinentes, sans suppression de crédits ni réattribution.

La publication doit être subordonnée au résultat du build du SHA exact de main, au contrôle du paquet, aux essais requis et à la confirmation explicite des autorisations. Voir VALIDATION_PMDO_0813.md et PREUVES_ORIGINE_HUMAINE.md.
