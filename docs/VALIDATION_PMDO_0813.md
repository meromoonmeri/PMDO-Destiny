# Candidat Destiny 0.8.3 — migration PMDO 0.8.13

État de préparation au 5 décembre 2026. **Un candidat compilé n’est pas une release jouée et certifiée.** Aucun statut distant de fusion ou de publication n’est attesté par ce seul fichier.

## Origine et conservation

Référence Destiny avant migration : `49cd193d14c9f56041ed2638d1005db407f8ef38`.

| Composant | Référence PMDO 0.8.13 |
|---|---|
| PMDODump | `da4cbfed32107391f5efdc3bb0bc8b17009b39fa` (tag v0.8.13) |
| PMDC | `c704ff453942d4223fc79847a8fa4739e30c2885` |
| RogueEssence | `39a66d458f0a29a068586db2a9ecfa567d108549` |
| DumpAsset | `d71f140996dbfe4a916b0cc0f7b7d0ef476715fb` |

Les références FNA, NLua et RogueElements n’ont pas changé dans les arbres amont comparés. Les composants sont matérialisés dans ce dépôt, sans nouveaux sous-modules ou LFS.

- 6 195 chemins amont comparés : 31 moteur et 6 164 ressources/données.
- 93 divergences locales examinées par fusion à trois versions.
- Trois conflits initiaux : deux occurrences du libellé français « Téra Explosion » conservées dans la fiche et l’index ; neuf filtres RESX dont clés et valeurs sont identiques, avec conservation des commentaires locaux plus précis.
- Contrôle supplémentaire de **129 surcharges Quest/base** : fusion des données et conteneurs graphiques, puis reconstruction des index profonds Chara/Portrait.
- Les index JSON de Quest sont partiels : conservation de leurs clés propres, sans confondre absence d’une surcharge avec suppression d’une entrée de base.
- Kecleon : conservation explicite des deux blobs graphiques locaux en conflit (racine et skin 0/1), plutôt qu’écrasement de ses poses par l’amont. Les nouvelles versions amont restent dans `base/`. Ces deux surcharges ne sont donc pas prétendues identiques au stock PMDO 0.8.13.
- Raccord KO particulier Destiny conservé dans Universal ; identifiants Namespace et UUID de la Quest inchangés.
- Aucun retrait de carte, dialogue, fonction ou crédit pour modifier artificiellement la provenance du projet.

## Corrections et prévention des erreurs

Le point d’entrée `test_visite_ville.lua` était décalé par rapport aux fixtures actuelles : il délègue désormais aux tests de visite des marchands et des boutiques avec remise en état de l’environnement de test. Aucun dialogue ni script de jeu n’a été modifié pour faire passer ce contrôle.

La mise à jour du socle a révélé un décalage du portrait Falinks conservé dans la Quest. Le **test a échoué avant raccordement**, puis le conteneur a été fusionné par nœuds pour reprendre les éléments amont inchangés localement et préserver l’escouade/les formes locales. Le test Falinks lui-même n’a pas été affaibli.

Le lanceur complet `tools/run_full_validation.py` prépare le payload, exécute les tests séquentiellement et conserve les journaux. Trois fixtures Lua sont couvertes par leurs enveloppes Python, pas comptées à tort comme trois échecs autonomes.

Le futur paquet copie les crédits, les notices d’auteur, les limites de provenance et les références du moteur. L’introduction de CREDITS ne prétend plus que toutes les autorisations sont déjà vérifiées alors que ses propres sections contiennent des réserves ouvertes. Les crédits détaillés restent conservés.

## Résultats disponibles

- Référence 0.8.12 : 114 contrôles sur 114 réussis ; 19 849 vérifications de syntaxe/format réussies après recontrôle des shebangs Lua et d’un JSON à virgule finale ; compilation croisée win-x64 réussie, 0 erreur et 46 avertissements.
- Candidat 0.8.13 : **19 924 vérifications de syntaxe/format réussies**, après recontrôle natif d’une première ligne Lua `#`. Sources inchangées pour ce recontrôle.
- Candidat moteur 0.8.13 : compilation croisée Release win-x64 réussie, **0 erreur et 43 avertissements**.
- Première suite après migration du socle, avant raccordement des surcharges : **113/114 réussis**, échec Falinks consigné puis corrigé par raccordement des ressources.
- Suite après raccordement : **114/114 réussis** ; après ajout du test du constructeur, **115/115 réussis**, 0 échec, 0 expiration, aucun signal d’erreur masqué par un code de sortie zéro. Exécution avec le lanceur portable livré dans le candidat.
- Compilation native Linux réussie (0 erreur, 4 avertissements). Première tentative de fusion interrompue ; **nouvelle fusion complète réussie en 52,6 s avec mémoire bornée**, détaillée ci-dessous. Ce n’est pas une partie graphique validée.

## Ce que ces vérifications ne certifient pas

Les 392 commits en avance ont fait l’objet d’un inventaire structurel complet des chemins et objets. Les contrôles de code, formats, cartes et contrats sont complémentaires. Ce travail ne doit pas être décrit comme 392 revues manuelles exhaustives, une preuve d’absence totale de bogue ou une partie intégrale sur Windows.

Le 114/114 initial ne doit pas être attribué au candidat 0.8.13 avant sa réexécution. Une compilation Linux vers win-x64 ne doit pas être décrite comme un lancement Windows réussi.

Les réserves d’autorisations de redistribution présentes dans CREDITS restent ouvertes sans pièce complémentaire. Le workflow demande une confirmation explicite avant publication et, pour la voie générale, un build réussi du SHA exact de `main`. Il ne produit pas une attestation juridique automatique.

La provenance humaine est traitée séparément dans [PREUVES_ORIGINE_HUMAINE.md](PREUVES_ORIGINE_HUMAINE.md). Ni les tests ni la migration ne certifient une fabrication intégralement manuelle.

## Reprise des contrôles — fusion native aboutie

Une nouvelle exécution du même moteur, avec le tas .NET du seul helper borné à 768 Mio, **a terminé la fusion native en 52,6 s**, code 0, pic RSS mesuré 762,9 Mio, message final de réussite présent et les 98 cartes Quest produites. La première tentative interrompue reste conservée comme telle. Aucun code de jeu n’a été changé pour obtenir cette fusion.

La limite est maintenant isolée au processus de construction dans `tools/build_windows.py`, configurable par l’environnement, avec expiration de sécurité. Elle n’est pas inscrite dans le lanceur du jeu. Un test de non-régression dédié vérifie cette séparation. **La suite réexécutée avec ce nouveau test réussit 115/115**, sans échec, expiration ou signal d’erreur masqué.

Les hashes de 3 836 fichiers de contenu, 156 scripts Lua, 98 grounds et 27 cartes de donjon ont été contrôlés sur la vraie sortie. Les index profonds ont été rapprochés des vrais conteneurs. La seule différence de sérialisation des grounds Quest est `NightCharacterFilter=false` explicité dans guild_path : valeur booléenne par défaut, aucun champ existant perdu ou changé. Le départ, le namespace destiny et les index universels Misc ont été vérifiés.

Un contrôle d’initialisation du standalone via le moteur a produit les catalogues Moves, Items et Abilities, sans exception relevée. Le quatrième catalogue Encounters n’a pas terminé dans les 480 s allouées : **ce contrôle global reste NON VALIDÉ**, et n’est pas converti en succès du seul fait que trois sorties existent. Le parcours graphique Windows reste à effectuer.

La CI candidate prévoit en plus un lancement réel du PE Windows avec `-help` après packaging, et n’envoie le ZIP que si cette étape réussit. Ce smoke test charge le runtime natif mais ne remplace pas une partie jouée. Les preuves sont envoyées après ce contrôle, y compris en cas d’échec.

## Premier passage CI Windows et correctifs de portabilité

Le run 47558544546 du commit 83de59f a terminé les 115 contrôles : **111 réussis, 4 échoués**, sans expiration. Deux imports manquaient de NumPy, l’exception de taille des fichiers dérivés comparait un chemin Windows à des chaînes POSIX, et le nouveau contrôle du helper a détecté une normalisation incohérente de la casse des variables d’environnement Windows. Le packaging n’a pas été lancé après cet échec de suite.

Corrections : dépendances de validation explicites et épinglées dans `tools/requirements-validation.txt` ; comparaison `as_posix()` limitée aux deux fichiers produits déjà exemptés ; respect de l’insensibilité à la casse de l’environnement Windows sans double clé. La limite GitHub de 100 Mio n’est pas changée, aucune exemption générique n’est ajoutée, aucune ressource de jeu n’est retirée. Un nouveau test couvre les chemins Windows et POSIX et les refus hors des deux exceptions. Le test du helper reproduit désormais les noms de variable en majuscules pour détecter localement ce cas Windows.

Après correction : **116/116 contrôles réussis sous Linux**, zéro échec/expiration/signal masqué. Le second passage Windows est nécessaire pour conclure sur cette plateforme. Les premières erreurs et les artefacts de preuve sont conservés.
