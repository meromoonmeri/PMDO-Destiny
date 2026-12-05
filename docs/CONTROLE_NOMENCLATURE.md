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
5. **Entrées externes de constructeurs** : certains scripts historiques attendent des fichiers sous `/tmp/Halcyon`, `/tmp/hal_tpl.npz`, `ia_bruts` ou des noms de PNG externes conservés comme localisateurs. Ces entrées ne sont pas présentes dans ce dépôt et ne sont ni téléchargées implicitement pour produire de l’art ni remplacées par des chemins imaginaires. Leurs noms ne sont pas des sorties runtime de Destiny.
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
