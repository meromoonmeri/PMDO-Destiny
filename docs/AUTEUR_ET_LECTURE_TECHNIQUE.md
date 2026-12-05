# Destiny — auteur du projet et lecture technique

## Auteur du projet

**Kaori est le pseudonyme de l’auteur qui porte Destiny.** Kaori déclare que son travail créatif est une création humaine. Cette attribution et cette déclaration ont été confirmées par l’auteur le 5 décembre 2026 ; la présente notice les rapporte, sans se présenter comme une certification externe.

Le projet doit être lu en distinguant le travail de son auteur, les composants du moteur, les ressources tierces et les opérations techniques utilisées pour réaliser, convertir ou intégrer des contenus. Un nom de compte d’exécution ou un en-tête de fichier ne remplace pas cette attribution.

Les crédits précis restent dans [CREDITS.md](../CREDITS.md) et les notices de ressources. En particulier, **Kaori / PMU** est un crédit partagé pour le mobilier concerné : PMU ne doit pas être assimilé à Kaori, et le travail d’autres contributeurs n’est pas réattribué par cette notice.

## Lire le contenu avant les étiquettes techniques

Quelques points d’entrée concrets pour examiner le travail de Destiny :

| Contenu | Sources et code à lire | Ce qui est représenté |
|---|---|---|
| Prologue et retrouvailles | `game/Data/Script/destiny/ground/reveil_nuit/init.lua` | Pensées du héros, dialogues, placement, caméra et rythme de la scène |
| Carte du réveil nocturne | `game/Data/Script/destiny/ground/zrv2_zone_reveil_nuit/init.lua` | Point d’entrée vers le module de scène commun, pas une scène vide |
| Finales Kingambit | `tools/cinematiques_kingambit/Plans.json` et `game/Data/Script/destiny/dojo_kingambit_cinematiques.lua` | Plans, répliques, signaux, ordre des actions et orchestration |
| Actions communes de cinématique | `game/Data/Script/destiny/cinematique.lua` | Placement des portraits, rotations, synchronisation et pauses réutilisables |
| Parcours Lost Wood | `docs/LOST_WOOD_DTEF_ET_SCENARIO.md` et `game/Data/Script/destiny/zone/lost_wood/init.lua` | Aller solo, retrouvailles, retour en duo et transitions |
| Géographie du Grand Large | `docs/atelier-destiny/Guilde/Carte-Miracle-Destiny-4-Grand-Large/Sources/Extension-EoS/Lieux.json` | Noms, descriptions et positions de 50 lieux |
| Mobilier | `docs/atelier-destiny/Guilde/Mobilier-Guilde/Index.json` et sa notice | Modèles, palettes, variantes et sources conservées avec crédit Kaori / PMU |

Ces repères localisent le contenu du projet. Ils ne donnent pas à son auteur les droits sur les composants ou ressources préexistants et ne signifient pas que tous les prototypes sont jouables.

## Organisation des fichiers

```text
engine/                         moteur et dépendances matérialisés
base/                           données et ressources PMDO de base
 game/                          contenu du jeu Destiny
   Mod.xml                      déclaration de la quest
   Data/Script/destiny/
     ground/<carte>/init.lua     callbacks et points d’entrée de carte
     cinematique.lua            fonctions communes de mise en scène
     dojo_kingambit_*.lua        modules spécialisés
 tools/cinematiques_kingambit/
   Plans.json                   données des plans
   generer.py                   production des sorties techniques
 art/                           ressources artistiques et essais
 docs/                          conception, intégration et documentation
```

Voir aussi [ARCHITECTURE.md](ARCHITECTURE.md). Cette organisation sépare les responsabilités ; les préfixes, noms de modules et identifiants restent ceux attendus par le jeu. Il n’est pas nécessaire de les changer pour copier la présentation d’un autre projet PMDO.

## « Généré » : préciser l’opération

Un fichier peut être produit par un éditeur, sérialisé depuis des données ou exporté par un script. **Ce fait ne suffit pas à conclure que ses idées, ses dialogues ou ses sources ont été créés par une IA.**

Exemple vérifiable : `tools/cinematiques_kingambit/generer.py` lit `Plans.json` et recopie les champs `chef`, `titre`, `noir`, `replique`, `ordre` et `sons` dans `dojo_kingambit_plans.lua`. L’en-tête « Généré par… » décrit cette production du fichier Lua ; il ne détermine pas l’auteur des plans d’entrée. Le même programme réalise également des opérations graphiques, à distinguer de cette sérialisation textuelle.

Il faut donc séparer :

- la conception et le choix d’une scène ;
- l’écriture ou la réalisation de ses éléments ;
- la conversion des données vers le format chargé ;
- l’exécution d’un outil, l’intégration et les corrections techniques.

Lorsqu’une notice identifie réellement une ressource générée par IA, cette information reste applicable à **cette ressource et cette opération**. Elle ne s’étend pas automatiquement à la scène, à toutes ses sources ou à l’ensemble de Destiny. Réciproquement, une attribution humaine du projet n’efface pas les apports tiers ou l’assistance effectivement documentée.

## Examen du dépôt

Pour comprendre une contribution, suivre la chaîne source → module → carte ou événement, puis consulter les versions et les crédits à leur périmètre exact. Le compte qui publie un commit ou exécute un export n’est pas, à lui seul, la preuve de l’auteur intellectuel du contenu transporté.

Cette notice a été rédigée avec une assistance documentaire pour clarifier l’attribution et le fonctionnement des fichiers. Elle ne réécrit ni les sources, ni les crédits spécifiques, ni l’historique de développement.
