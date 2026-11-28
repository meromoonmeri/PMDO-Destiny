# Destiny 0.8.0 — tranche expérimentale Téra Explosion

Ceci est du travail de développement, **pas la version 0.8.0 publiée ni un mod installable**. Aucune modification de production ne résulte de ce répertoire. Les autres chantiers (capacités Z et de base, guilde, Méga) restent à intégrer et à tester.

## Ce qui a été réalisé

Une fiche Téra Explosion désactivée, 57 banques issues du prototype validé et un nouveau script choisissent, par action, l'élément et les animations à partir des champs `LTBL(pokemon).Tera080Actif` et `Tera080Type`. Sans état actif, le type est Normal. Une valeur inconnue, dont Stellaire, retombe sur Normal : Stellaire n'a pas de mécanique native implémentée. Les sprites Pokémon ne sont pas recolorés. Les variantes visuelles sont dérivées des trois sources générées, pas 19 dessins distincts.

## Essai de combat isolé

Dans la copie de test, `test-dynamique.lua` a chargé manuellement le module et défini les champs d'état, puis utilisé `ProcessUseSkill` six fois : inactif/Feu, actif/Feu, actif/Eau, actif/Spectre, actif/Stellaire, inactif/Eau. Six ennemis à portée ont été blessés à chaque fois ; ennemi hors portée, allié et lanceur sont restés indemnes. Le banc vérifie que l'élément et l'index de charge de la fiche globale restent Normal après chaque action. Le journal est dans `resultat-banc.txt`. L'essai ne démontre pas les 18 éléments individuellement, les immunités, tous terrains, la sélection physique/spéciale ni toutes les situations multijoueur. La portée est de 4 cases, pas toute la salle. Précision expérimentale : `HitRate=-1`.

Le premier essai a révélé que le moteur partage `AnimData` lors du clonage ; il polluait la charge dans la fiche en cache. Le script remplace maintenant ces données par des copies avant modification ; le banc corrigé a réussi. Les fichiers de la copie isolée et sa sauvegarde ont ensuite été restaurés. L'essai précédent est conservé dans `resultat-avant-correction.txt`.

## Vérifications automatiques

`python verifier.py` (Pillow requis) vérifie 57 banques et la structure de la fiche ; il ne lance pas le jeu. Le workflow GitHub préparé ne teste que cette tranche statique. Il n'a pas été exécuté sur GitHub.

## Non terminé

Il manque une commande joueur d'activation, équipement/obtention, état et restauration sur fin d'effet/étage/KO/chargement, la transformation et les couronnes persistantes, l'intégration avec la Méga, la prise en compte des statistiques physique/spécial, l'intégration de tous les chantiers et le build Windows. Le module est chargé uniquement par le banc ; une intégration réelle devra le raccorder explicitement au chargement des scripts du jeu et tester le cycle de vie. Ne pas copier directement ces fichiers en production ni activer la fiche avant ces travaux.
