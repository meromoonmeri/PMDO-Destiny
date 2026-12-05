# Contrôle de nomenclature des ressources et ateliers Destiny

## Périmètre

Ce contrôle porte sur les noms techniques superflus et les libellés de catalogue : chemins d’atelier, identifiants de mobilier, sélecteurs DOM, familles d’inventaire, clés de métadonnées, sources d’assemblage et copies dans les kits distribués. Il ne constitue pas une certification d’origine sans génération d’images ni une validation artistique de chaque ressource.

Les ressources graphiques et banques compilées ne sont pas reconstruites pour un renommage. Les assembleurs HTML peuvent être éprouvés dans une copie isolée ; les identifiants et données d’image doivent rester identiques. Aucun outil de génération d’images ni constructeur de banques n’est nécessaire à ces tests.

## Nomenclature active

- Atelier : `experiments/ateliers-destiny-2026/`.
- Mobilier : `mobilier-*`, `mobilier-etude-*`, modèles `etude-*`.
- Catalogue : `mobilier`, `mobilier-etudes`, champ de variante `traitement`.
- Métadonnées : `source_modele`, `source_etude`, `source_carte`, `modele_source`.
- Inventaire PMU : famille `Variante`, indicateurs `variante_existante` et `origine_variante_existante` ; chemins `Variante_01_…`.
- Format d’index mobilier : `destiny-mobilier-rgba-1x-v1`.
- Le format de plan `destiny-guilde-mobilier-v1` est conservé : les coordonnées et les identités de partie ne changent pas.

Les noms neutres de catégories ne changent pas les faits de provenance. Le code de source `Etude_Destiny` remplace un ancien code de catégorie dans le manifeste PMU et son producteur ; cela ne prouve pas que la ressource a été dessinée humainement.

## Exceptions nécessaires et explicites

1. **Comportements PMDO** : `Data/AI`, scripts d’intelligence comportementale, appels `AI:…`, classes moteur et `arena_trap` restent natifs. « Arena » dans le sens d’arène de combat n’est pas une marque de plateforme à effacer.
2. **Anciens plans** : les préfixes `halcyon-` et `halcyon-ia-`, ainsi que les anciennes clés localStorage, restent dans les lecteurs hérités. Ils sont traduits à l’import. L’ancienne sauvegarde n’est pas effacée ; une entrée illisible ne doit pas écraser une sauvegarde valide.
3. **Provenance factuelle** : les URL de dépôts, révisions, localisateurs bruts, prompts et descriptions du procédé de fabrication sont conservés. Les branches historiques citées sont des références documentaires, pas des noms actifs de cette branche de travail.
4. **Historique protégé** : patches, bundles, sauvegardes et traces de preuve ne sont pas réécrits. Certains restent sous l’ancien chemin d’atelier ; les liens documentaires sont adaptés à cette conservation.
5. **Entrées externes de constructeurs** : les deux constructeurs PMU acceptent désormais des chemins explicites (`--repo`, entrées et sortie) et `--check-inputs` pour contrôler leur présence sans génération. Les valeurs historiques `/tmp/Halcyon`, `/tmp/hal_tpl.npz` et les noms externes restent des localisateurs par défaut ; `ia_bruts` reste un repli en lecture si `variantes_brutes` est absent. Aucun de ces noms ne devient une sortie runtime. Les entrées ne sont pas téléchargées implicitement et les ressources graphiques ne sont pas reconstruites pour ce contrôle.
6. **Terme informatique générique** : `generated` pour une sortie calculée, un horodatage ou un artefact de compilation n’est pas, à lui seul, un marqueur de génération d’images assistée.

L’attribution déclarée par le propriétaire pour les ressources corrigées est **Kaori / PMU**, selon `PROVENANCE_RESSOURCES.md`. Les licences et crédits moteur, bibliothèques, musique et autres tiers non concernés ne sont pas réattribués.

## Vérifications sans effet de génération

```bash
PYTHONDONTWRITEBYTECODE=1 python tools/tests/test_nomenclature_ressources.py
PYTHONDONTWRITEBYTECODE=1 python tools/tests/test_nomenclature_ateliers.py
```

Le premier contrôle vérifie notamment les 121 banques du manifeste d’intégrité. Le second couvre les identifiants des quatre catalogues, la correspondance des familles PMU et de leur lecteur, les chemins CSV à l’intérieur du kit et les garde-fous de remplacement des fragments.

Les remplacements de fragments des assembleurs exigent un ancrage unique. Leur repli tolère les guillemets et espaces JavaScript, mais refuse un ancrage absent ou ambigu. Les lecteurs hérités sont partagés dans `Mobilier-Guilde/Sources/Fragments.py` : ne pas les recopier ou les remplacer par une substitution globale.

Les tests de nomenclature ne prouvent pas la disponibilité d’une capacité, l’accessibilité d’une salle ni le comportement du jeu. Les vérifications en moteur et la revue artistique restent des activités distinctes.

## Compatibilité du kit huit sens et limites de contrôle

Dans le kit huit sens, 520 anciens identifiants deviennent des alias uniques des identifiants canoniques ; codes d’objet, huit poses, pivots, miroirs, images et ordre restent inchangés. Le format des plans ne change pas. La sélection héritée est résolue comme les objets posés. Avant une migration automatique, le texte brut localStorage est sauvegardé sous une clé de secours distincte ; un refus de stockage ou une donnée illisible bloque l’écrasement automatique.

Les lecteurs de planches acceptent `mobilier` et l’ancienne clé `halcyon`. Le cache de prélèvement historique reste lisible. Les manifestes de génération et les URL/révisions restent factuels et conservés. Les 45 patches/bundles historiques ne sont ni déplacés ni supprimés ; les doublons présumés ne constituent pas une preuve d’inutilité.

La copie isolée a fait l’objet de tests automatisés avant/après chaque lot. L’échec préexistant de comparaison de pixels de `test_dojo_kingambit_troupes` est conservé dans les preuves de référence à 27/28. Après demande explicite de 28/28, le test a été adapté aux remplacements déjà publiés dans les packs Spawns/Méga et Cyclones : voir le contrat ci-dessous. Aucune image n’a été modifiée pour le faire passer. Les essais en moteur et le chargement de sauvegardes de jeu représentatives ne sont pas réalisés dans ce contrôle. Aucun commit, push ou intégration n’est implicite.

## Contrat des entrées du dojo actualisé après demande de 28/28

Le test initial comparait toutes les banques au dessinateur du premier socle (cellules 112 × 112, alpha binaire). Or les packs Spawns/Méga et Cyclones publiés avant ce nettoyage avaient déjà remplacé certains calques : autres dimensions, 24 poses pour les cyclones et alpha partiel, avec prémultiplication native documentée. Ce contrat initial ne décrivait donc plus toutes les ressources actives.

Le test contrôle désormais 37 banques de particules et quatre écrans, soit 698 poses. Il exige l’identité binaire de 38 banques avec les deux archives publiées, dont les SHA-256 sont épinglés indépendamment des fichiers runtime, et vérifie leur concordance avec les planches PNG (conversion d’alpha native pour Cyclones). Les 12 calques non remplacés et le départ Psy restent reconstruits exactement en mémoire. Aucun appel au producteur n’écrit d’image ou de banque. Le dernier état vide, la diversité des poses, l’absence de magenta, les 18 sons et les assertions Lua sont maintenus. Les altérations RGBA/alpha, de géométrie et de longueur sont rejetées dans des cas négatifs en mémoire.

Les quatre écrans et les 18 sons absents de la copie partielle de test ont été matérialisés depuis les archives ou la révision publiée `fa6834ce`, avec vérification de leurs OID Git exacts ; il ne s’agit ni de nouvelles ressources ni d’une modification sonore/graphique. Les anciennes preuves à 27/28 ne sont pas réécrites. Ce succès ciblé ne remplace pas les essais en moteur ou sur sauvegardes réelles.
