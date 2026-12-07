# Destiny — auteur du projet et lecture technique

## Auteur du projet

**Kaori est le pseudonyme de l’auteur qui porte Destiny.** Kaori déclare que son travail créatif est une création humaine. Cette attribution et cette déclaration ont été confirmées par l’auteur le 5 décembre 2026 ; la présente notice les rapporte, sans se présenter comme une certification externe.

Le projet doit être lu en distinguant le travail de son auteur, les composants du moteur, les ressources tierces et les opérations techniques utilisées pour réaliser, convertir ou intégrer des contenus. Un nom de compte d’exécution ou un en-tête de fichier ne remplace pas cette attribution.

Les crédits du projet figurent dans [CREDITS.md](../CREDITS.md). En particulier, **Kaori / PMU** est un crédit partagé pour le mobilier concerné.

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

## Lecture des fichiers techniques

Un fichier produit par un éditeur ou exporté par un script décrit une opération technique ; son en-tête ne détermine pas l’auteur de son contenu. Les références techniques et les licences des ressources et composants sont conservées dans leurs notices respectives.
