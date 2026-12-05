# Destiny — origine humaine, assistance et tiers : état des preuves

**Examen du 5 décembre 2026.** Référence initiale publiée : `49cd193d14c9f56041ed2638d1005db407f8ef38`. Les résultats techniques d’une migration ou d’un build ne changent pas la provenance historique des créations.

## Conclusion à ne pas déformer

**Kaori déclare être l’auteur humain de son travail créatif pour Destiny.** Cette déclaration est conservée. L’examen ne démontre pas que ses créations auraient une origine IA, et les étiquettes de génération technique ne permettent pas de l’affirmer.

Il ne démontre pas non plus une fabrication intégralement manuelle de chaque contenu du dépôt. Le dépôt distribue un moteur, une base de données et des ressources de tiers, des créations attribuées au projet, des transformations déterministes, des études et des contenus dont le procédé précis reste à documenter. **Aucun pourcentage humain/IA ni certificat d’authenticité globale n’est délivré.**

## Ce que les différentes preuves établissent

| Type de pièce | Ce qu’elle permet d’établir | Ce qu’elle ne prouve pas seule |
|---|---|---|
| Déclaration de Kaori dans la conversation | Pseudonyme et revendication d’auteur, décisions demandées pour cette opération | Exécution historique manuelle de chaque pixel, réplique ou ligne de code |
| CREDITS et notices du dépôt | Attributions et procédés déclarés, tiers à préserver, réserves explicites | Vérification externe de toutes les déclarations ou de toutes les licences |
| Hash et identifiant de blob identiques à un amont | Correspondance exacte avec une version de ce composant | Identité d’un dessinateur ou absence d’assistance dans la création initiale de cet amont |
| Cartes natives, code, données et source ORA multicalque | Contenu éditable et organisation de travail examinables | Auteur de chaque modification, ni preuve que tous les éléments importés ont été dessinés à la main |
| Historique Git et vrais diffs | États publiés, ordre des modifications et métadonnées déclarées | Horodatage indépendant de fabrication, identité civile, attribution intellectuelle par le seul compte d’exécution |
| Reproduction exacte d’une conversion | Opération technique reproductible et relation entrée/sortie | Paternité de l’idée ou des entrées |
| Intervention de cette session | Collecte, rédaction, tests, correction de harnais et fusion logicielle avec assistance | Conception rétroactive des scènes, cartes et dessins antérieurs par cet agent |

## Registre couvrant tous les fichiers de la référence initiale

`REGISTRE_ORIGINE_PAR_FICHIER.csv` couvre **26 583 chemins** avec leur identifiant de blob, le constat possible et sa limite. Les catégories sont des constats documentaires, pas des jugements binaires humain/IA.

Exemples de comparaisons exactes : 10 289 fichiers du socle correspondent à la référence DumpAsset 0.8.12 utilisée pour le rapprochement ; 1 128 fichiers du moteur correspondent directement aux arbres de sources épinglées examinés. Des dépendances imbriquées ont leurs propres références. Les fichiers différents ne deviennent pas automatiquement des créations personnelles ou des ressources IA : ils doivent être lus comme des adaptations ou ajouts à attribuer.

Ces nombres concernent **la référence avant migration**, pas une mesure d’auteurs humains ni le nombre de fichiers livrés dans un futur exécutable. Les imports PMDO 0.8.13 ont leur propre matrice de provenance dans `preuves/migration-0813/`.

## Contributions et limites concrètes

| Objet | Attribution ou procédé documenté | Niveau de conclusion disponible |
|---|---|---|
| Layouts de cartes importées | CREDITS attribue à meromoonmeri un lot de 228 cartes au sol et une carte de donjon ; Kaori revendique son travail humain | Attribution interne et déclaration d’auteur. Cartes natives et versions examinables ; pas attestation de dessin original de tous leurs pixels |
| Mobilier de guilde | Crédit partagé **Kaori / PMU** ; 49 modèles et 490 variantes dans l’index | Attribution partagée, pas réattribution de PMU à Kaori. Silhouette, palette, détourage et génération des variantes doivent rester séparés |
| Études de mobilier | Notice d’étude et sorties indexées ; interprétation générée signalée pour le coffre trois-quarts | Procédé déclaré à son périmètre ; ne pas l’étendre à toutes les silhouettes ou revendiquer chaque variante comme un nouveau dessin manuel |
| Grand Large et géographie | 8 ensembles, 50 lieux nommés, catégories, positions et descriptions ; Carnet.py produit un catalogue | Objets de conception précis ; le programme de catalogue n’attribue pas les noms et décisions à l’outil. Auteur personnel à recouper avec Kaori |
| Méga-Sucreine | Forme WIP non jouable et non intégrée, références et six vues provisoires ; crédits SpriteCollab | Ne pas présenter comme sprite final, équilibrage original terminé ou intégration achevée. Référence baronessfaron / PMDCollab_1 distincte de l’intention artistique Destiny |
| Retouche de Sucreine | retoucher.py réalise une recoloration NumPy/Pillow | Transformation automatique identifiable ; le répertoire Retouche-manuelle ne prouve pas un travail pixel par pixel. Auteur des choix et des entrées distinct de l’exécution |
| Pensées du prologue | Quatre pensées et chorégraphie réellement présentes dans reveil_nuit ; façade ZRV2 déléguée | Texte et mise en scène localisés ; les comptes de correctifs ne déterminent pas qui a imaginé ou écrit chaque élément |
| 18 plans Kingambit | Plans.json → Lua : reproduction indépendante de **6 088 octets** | Sérialisation déterministe établie. L’en-tête généré n’est pas la preuve que les textes d’entrée ont été conçus par IA |
| Lost Wood | Notices : trois matières/guide visuels générés à la demande ; 47 masques calculés ; eau préexistante | Distinguer matière visuelle, algorithme de raccord, composition, détails ajoutés et scénario. La notice ne permet pas de certifier un dessin intégralement manuel ni d’identifier un modèle précis pour toutes les étapes |
| Systèmes de gameplay | Solo/duo, retours et règles Z localisables dans les scripts, fiches et vrais diffs | Adaptations et choix examinables ; source Pokémon/PMDO, décisions de Kaori et programmation assistée à distinguer |
| Source multicalque de l’étang | OpenRaster **768 × 576, neuf couches** inspectées | Preuve d’un fichier éditable structuré, pas preuve suffisante de l’auteur de chaque couche ou de l’origine des éléments qu’elle contient |
| Documentation et mise à jour présentes | Deux documents publiés sous 49cd193 ; scripts d’audit, correction du harnais et migration préparés avec l’agent | Assistance connue explicitement déclarée, sans attribution abusive des œuvres antérieures à l’agent |

Les sources natives `.rsground`, `.rsmap`, données et scripts constituent aussi des fichiers de travail. L’unique ORA détecté ne doit pas être présenté comme l’unique source éditable du projet. Les archives ZIP contrôlées n’ont pas révélé d’autres entrées portant les extensions graphiques multicalques recherchées ; cela ne transforme pas leurs données natives en sources inexistantes.

## Documents à ne pas prendre pour des preuves contraires

- « Generated », « autogenerated », scripts Python, moteurs et fichiers sérialisés existent aussi dans Halcyon et PMDO : ce ne sont pas des marqueurs suffisants d’IA générative.
- « Manuel », un nom de répertoire, une signature de compte ou une esthétique pixel art ne suffisent pas non plus à certifier une fabrication intégralement manuelle.
- Une absence de preuve personnelle dans cette collecte n’est pas une preuve de non-création par Kaori.
- Les 3 022 mentions lexicales collectées sont seulement des pistes de lecture ; aucune détection d’IA par mots-clés n’est revendiquée.
- Les éléments provenant de ressources Pokémon/PMDO ou d’autres artistes ne deviennent pas des créations intégralement personnelles par changement de nom.

## Réserves de redistribution déjà présentes dans les crédits

L’examen a relevé des **réserves explicites** dans CREDITS, notamment l’accord de Palika à confirmer pour certaines ressources, des attributions Ice Peak à compléter avant redistribution, une origine de fonds glacier à confirmer, des ressources issues d’une ROM privée et des œuvres commerciales pour lesquelles l’autorisation publique n’est pas établie dans les pièces examinées.

Ce constat **n’est pas un jugement juridique** ni l’affirmation qu’aucun accord n’existe hors du dépôt. Il signifie qu’on ne peut pas cocher « toutes les autorisations vérifiées » sur la seule base de ces pièces. Aucune réserve ni crédit n’a été effacé pour rendre le projet artificiellement entièrement humain ou entièrement libre de droits. Une release publique dite entièrement régularisée nécessite de résoudre ces points ou d’en délimiter précisément le périmètre avec les pièces pertinentes.

## Bilan d’authenticité

Le dossier permet de présenter un projet porté par un auteur humain déclaré, de montrer ses objets de travail, d’identifier des tiers et certaines transformations, et de poser des questions précises là où la répartition des rôles manque encore.

**Il ne permet pas de certifier que tout le dépôt est entièrement humain, entièrement manuel, entièrement personnel ou sans assistance.** Cette limite ne réfute pas l’auteur et ne doit pas être transformée en accusation d’origine IA. La mise à jour technique n’y change rien : elle ajoute une chaîne d’intégration reproductible et documentée, pas une provenance fabriquée.
