# Destiny 0.8.0 — intégration en cours

## Base

La branche de développement descend de `wip/reverie-integration-kingambit-cafe` au commit de la 0.7.8. Ce document est un état d'avancement, pas une déclaration que toutes les nouveautés de la 0.8.0 sont terminées.

## Capacités intégrées à la base du jeu

- **Lame en Peine :** fiche activée, index mis à jour, banques V6 calibrées, script d'effet chargé par les événements de combat. Dégâts Feu physiques puissance 90, soin égal à la moitié des dégâts. La fiche d'espèce de Malvalame déclare l'apprentissage au niveau 48.
- **Canon Blindé :** fiche activée, index mis à jour, rayon V2 corrigé et effet d'impact. Attaque Feu spéciale puissance 120, zone en bande sur 3 cases, baisse de la Défense et de la Défense Spéciale du lanceur. L'adaptation conserve la brûlure expérimentale à 100 % (sous réserve des règles du moteur), non canonique. La fiche Carmadura déclare l'apprentissage au niveau 62.

Ces déclarations d'apprentissage n'ont pas encore été vérifiées par une partie naturelle. Les positions de la charge de Lame en Peine sont calibrées pour Malvalame et peuvent ne pas convenir à d'autres sprites ou poses.

## Vérification

Les fichiers de gameplay destinés à la branche ont été installés temporairement dans une copie isolée et exécutés par `ProcessUseSkill`. Lame en Peine a réussi huit directions, avec dégâts, ennemi témoin latéral, charges et soin vérifiés. Canon Blindé a réussi huit directions, trois cibles et deux témoins, charges et baisse des défenses, ainsi qu'une collision contre un mur avec témoin derrière. Les journaux sont dans `docs/preuves-080/`. La copie de test et ses sauvegardes ont été restaurées ensuite.

Ces bancs ne couvrent pas toutes les immunités, les interruptions, les murs diagonaux, la progression ou les sauvegardes en jeu. Un test CI contrôle la cohérence des fiches, index, scripts, ressources et déclarations d'apprentissage, pas le moteur complet.

## Premier lot de 26 animations de capacités de base

Les fiches suivantes utilisent leurs nouveaux effets, sans changer leurs règles de combat ni leur disponibilité d'origine : Allègement, Ampleur, Bélier, Blabla Dodo, Camouflage, Charge, Chatouille, Chgt Vitesse, Copie-Type, Corps Perdu, Cotogarde, Coup d’Boule, Crève-Cœur, Danse Folle, Évo-Dynamo, Force Cachée, Frappe Atlas, Interversion, Lumi-Éclat, Lutte, Mimi-Queue, Picpic, Plaquage, Plumo-Queue, Projection et Spatio-Rift. Les émetteurs, sons et délais visuels sont remplacés ; ils peuvent modifier le rythme apparent. Les fiches natives restent la source des mécaniques. Le manifeste `integration-080-lot-visuel.json` détaille les banques et champs modifiés.

Chaque prototype retenu possède un journal antérieur de banc isolé terminant par FIN OK ; ces essais ne sont pas une nouvelle validation exhaustive du lot assemblé. La fiche intégrée de Spatio-Rift a été retestée dans les huit directions : deux cibles et l’immunité Fée, charges et témoins, FIN OK (`preuves-080/resultat-spatio.txt`). Les autres animations n'ont pas été retestées ensemble dans une partie complète. Le test CI compare l'empreinte des parties non visuelles à la fiche d'origine et vérifie les banques ; ce n'est pas un test d'exécution du jeu.

Les limites déjà documentées demeurent, notamment le comportement natif de Corps Perdu face à un Pokémon Spectre observé dans le banc, les effets visuels pouvant déborder sur les murs, ainsi que les grandes textures de Lumi-Éclat dont les performances restent à vérifier. Aucun changement de mécanique n'a été fait pour masquer ces problèmes.

## Lot complémentaire : capacités de base

- **Après Vous** agit sur toute l'équipe du lanceur sur l'étage, invité compris ; autres équipes et ennemis ne sont pas ciblés. Son index et sa description correspondent à ce nouveau fonctionnement. Les huit directions, le jeu en solo, les membres éloignés, les témoins et le plafond de vitesse ont été retestés en copie isolée (`preuves-080/resultat-apres-vous.txt`).
- **Ère Glaciaire V8** utilise son animation circulaire et conserve la zone carrée de portée 4, ralentissement et chance de gel. Huit directions, témoins et diminution de vitesse retestés (`resultat-glaciate.txt`).
- **Maléfice Sylvain V3** blesse et immobilise les ennemis autour du lanceur et ajoute le type Plante. Huit directions, dégâts, statuts et témoins retestés (`resultat-sylvain.txt`). Les probabilités, immunités et toutes les conditions d'interruption ne sont pas établies par ce banc.
- **Hâte V2** utilise ses rémanences du sprite, sans changer les règles de vitesse ; huit directions et plafond de vitesse retestés (`resultat-hate.txt`). La pose du reflet n'est pas validée pour toutes les espèces.
- **Chute Libre, Copie et Encornebois** reprennent leurs effets de banc sans changer les mécaniques. Les tests antérieurs se sont terminés par FIN OK ; ils ne remplacent pas une partie naturelle avec l'ensemble des modifications.

Ces bancs utilisaient une copie isolée restaurée après chaque essai. Les fiches et l'index sont également vérifiés structurellement en CI ; la CI ne reproduit pas ces combats.

## Reste à réaliser

La téracristallisation, l'ensemble des capacités Z et des autres capacités de base, ainsi que les autres travaux de guilde et de Méga restent à intégrer et tester avant de présenter une 0.8.0 comme mise à jour complète. Les prototypes archivés ne sont pas automatiquement jouables. Aucun projet de supprimer ou remplacer les sauvegardes du joueur.

## Draco-Queue, Frappe Psy et Hurle-Temps

Draco-Queue reprend le sprite Drakkarmin V4 et son action avec repli Swing, Frappe Psy ses sphères V2 et Hurle-Temps sa pose et son rayon V3. Les journaux des bancs disponibles sont dans `preuves-080/`. Draco-Queue a été exécutée avec Pikachu dans les huit directions ; ce test ne valide pas visuellement le repli. Frappe Psy et Hurle-Temps ont aussi été retestés séparément avec les fiches et le script intégrés exacts : huit directions et FIN OK (`frappe-psy-integree.txt`, `hurle-temps-integre.txt`). Ils n'ont pas été testés ensemble dans une partie complète.

Hurle-Temps détruit les murs et utilise une portée calculée sur la carte ; son traitement des cases risque de déclencher des pièges à distance, et sa texture large peut poser des problèmes sur certaines machines. Le dessin de Frappe Psy précède la résolution de la touche, même en cas d'esquive ou d'immunité. Les poses dédiées sont calibrées sur les formes normales respectives.

## Rendu de Psycho-Pulvérisation EX

Le moteur inclut désormais le rendu de pli local réalisé pour Psycho-Pulvérisation EX, appelé après le dessin du donjon ; les effets expirent et sont écartés en cas de changement de carte. Ce raccordement technique ne rend pas encore la capacité Z accessible au joueur. Le code du rendu a été compilé isolément contre les bibliothèques du moteur ; le moteur complet et l'activation via une capacité Z doivent encore être vérifiés dans le build de la branche. Le rendu prélève de petits rectangles de l'image du jeu : ses performances sur d'autres machines et ses éventuels recouvrements avec l'interface restent à mesurer.

## Téra Explosion

La fiche, son index, le module et les 57 banques de charge, pluie et impact sont raccordés aux données du jeu. La capacité et l'index restent désactivés : la commande de téracristallisation, la distribution des objets et l'accès du joueur à la capacité ne sont pas encore en place. Sans état Téra actif, l'attaque reste de type Normal ; les 18 types existants sont pris en charge en sélection dynamique. Stellaire reste visuel uniquement car il n'existe pas dans les éléments du moteur. Hors Téra, elle reste spéciale ; en Téra, sa catégorie suit la plus forte des deux attaques en tenant compte des paliers standards. Les modificateurs indirects des talents et objets ne sont pas encore pris en compte dans ce choix.

Banc réalisé avec les fichiers exacts du jeu assemblé : 21 actions (18 types, deux essais inactifs et repli Stellaire), six ennemis, un ennemi hors zone et un allié témoins ; le cache partagé de la fiche et de l'animation est resté intact. FIN OK, voir `preuves-080/tera-explosion-integree-21-actions.txt`. L'état actif était fourni par le banc : cet essai ne valide pas une commande de joueur ni les immunités et tous les terrains.

## Fichiers des capacités Z

Les 35 fiches, 84 banques et fonctions de combat disponibles sont installées dans la base avec leurs index synchronisés. Les 33 fonctions nommées par les fiches se chargent dans le moteur (`preuves-080/z-chargement.txt`), sans que ce contrôle ne teste leur exécution. Les 35 fiches et résumés restent désactivés : le système de choix, les cristaux, les restrictions et l'utilisation en partie ne sont pas encore implémentés. Ces fichiers installés ne constituent donc pas des capacités Z jouables.

Pour trois capacités Z, le moteur filtre désormais les événements directs du talent de la cible pendant la touche, sans modifier le drapeau permanent du Pokémon. Ce raccordement n'a pas encore été retesté en combat ; les talents non contournables, les événements indirects et les interruptions restent à vérifier. Le pli spatial, les dépendances de banc de Patati-Patattrape et les fonctions à état partagé doivent encore être validés ou corrigés avant activation. Les effets visuels ont déjà été validés par l'utilisateur et n'ont pas besoin d'une nouvelle approbation.

## Isolation des actions Z

Dracacophonie lit désormais les PV réellement perdus dans le contexte propre à chaque action, au lieu d'une variable Lua globale. En banc dans le moteur Linux 0.8.12, deux contextes indépendants, une action sans cible et une action avec dégâts et cinq bonus ont réussi (`preuves-080/z-contexte-dradacophonie-trou-noir.txt`). La fiche reste désactivée, donc ce test ne démontre pas l'accès joueur.

La destruction différée de Trou Noir vérifie que la carte active est toujours la carte d'origine. Un mur standard a été détruit sur la même carte dans le moteur ; le changement de carte pendant l'attente n'a pas encore été reproduit. Patati ne modifie plus le statut `none` et utilise un masquage temporaire purement visuel, borné et non sérialisé ; les PV perdus sont propres au contexte de la touche.

## Méga à la Source

Le menu de la Source appelle la séquence Éclipse-Prisme V2 avant de promouvoir le Pokémon choisi. Un acteur temporaire représente le membre sélectionné sans changer le chef ; le son Mega Stones et sa licence sont inclus. Un banc du moteur Linux a vérifié Dracaufeu non-leader, retour à la forme initiale, Dracaufeu leader et refus si le QI est insuffisant (`preuves-080/mega-source-080.txt`). Il ne couvre pas les autres espèces ni l'interaction complète du menu en partie naturelle. La séquence est une reconstitution V2 des ressources disponibles, pas les scripts originaux de la variante 04 perdus.

## Patati-Patattrape

Le banc `patati-masquage-et-combat.txt` a vérifié l'expiration automatique du masquage, la réapparition des deux personnages sans ajouter le statut `none` et une attaque complète avec dégâts et tirage de l'effet secondaire. Il emploie un moteur Linux recompilé à partir d'une variante locale de RogueEssence 0.8.12 avec le même raccord de masquage ; le build de la branche entière reste à vérifier. Le tirage rare KO ne s'est pas déclenché dans cet essai et l'interruption réelle de la coroutine n'a pas été reproduite. La fiche Z reste désactivée en attendant l'accès joueur.

Banc catégorie Téra : égalité et état inactif spéciaux, attaque supérieure physique, attaque spéciale supérieure spéciale, inversion par les deux paliers, puis deux actions réelles avec dégâts et fiche en cache inchangée (`preuves-080/tera-categorie-physique-speciale.txt`). L'état Téra a été forcé par le banc, pas activé par une commande joueur.

Talismans Téra : 19 fiches, index et icônes V2 assemblés et contrôlés. Banc moteur : chargement des index et icônes, équipement des 19, changement manuel des 18 types pris en charge ; Stellaire non pris en charge. Les fiches restent désactivées : accès joueur, activation, consommation et cycle de sortie non implémentés. Preuve `preuves-080/talismans-tera-v2.txt`.

Règles Z : table de 18 génériques et 17 signatures, avec types, capacités de base, espèces et formes ; conditions PP et scellement. Banc moteur sur les 35 règles et des slots réels, preuve `preuves-080/regles-z-35-compatibilites.txt`. Les 35 cristaux sont désormais des objets équipables désactivés : cette table ne donne pas encore accès aux capacités. Pikachu à Casquette n'existant pas dans les données, sa signature reste refusée. Les formes autorisées sont conservatrices et devront suivre les données complètes du jeu.

Cristaux Z : 35 fiches et index, noms français et anglais ; sprites de minerais natifs (cinq couleurs réutilisées). Banc moteur : chargement et équipement des 35, lecture de la compatibilité électrique et déséquipement. Preuve `preuves-080/cristaux-z-equipement-35.txt`. Objets désactivés, sans acquisition ni commande Z ; aucun combat Z n'a été déclenché par ce banc.

Branche de travail choisie : `wip/reverie-integration-kingambit-cafe`. Les travaux 0.8.0 ont été apportés par avance rapide depuis `wip/destiny-0.8.0` : l'historique de Kingambit et la 0.7.8 sont conservés. Tous les travaux ultérieurs et la vérification de publication ciblent cette branche.

État Téra : les fonctions `activer` et `desactiver` contrôlent le talisman, appliquent le type et restaurent les deux types précédents ; si un autre effet a changé le type entre-temps, il est conservé. Banc réel : les 18 types, refus des doubles activations, Stellaire refusé et Téra Explosion Feu infligeant des dégâts ; `preuves-080/tera-etat-activation-restauration.txt`. Activation par script seulement : menu, durée, animation couronne, fin d'étage/donjon, KO, retrait de l'équipement et sauvegarde/reprise ne sont pas raccordés ou validés.

## Travail postérieur à la 0.8.0 : accès Téra

À la Source, choix d'un talisman et apprentissage de Téra Explosion ; en donjon, équiper et utiliser le talisman active la Téra pour l'étage. Les 18 types standards sont activés ; Stellaire reste indisponible. Banc moteur : utilisation réelle du talisman Feu, réutilisation refusée, objet conservé, callback de sortie et restauration par OnRemove (`preuves-081/tera-objet-joueur.txt`). La navigation complète du menu Source, la progression naturelle, les KO, changements d'équipe et sauvegardes en cours d'étage restent à tester. Les capacités Z et la vidéo ne sont pas couvertes par ce changement.

## Accès joueur aux capacités Z (branche WIP 0.8.1)

La Source fournit les 35 cristaux Z ; équiper le cristal, ouvrir la liste des capacités, sélectionner une capacité compatible puis « Utiliser capacité Z ». Une Z par équipe et par segment de donjon ; la capacité de base perd un PP et reste apprise. Les mouvements Z ne sont pas des capacités à apprendre directement. Les 18 Z génériques acceptent les capacités offensives du même type, et reprennent leur catégorie ; les signatures exigent le cristal, l'espèce/forme et la capacité de base correspondants. Les bonus Z des capacités de statut ne sont pas implémentés. Les puissances des fiches sont fixes et ne reproduisent pas forcément les paliers canoniques.

Pikachu à Casquette n'existe pas dans les données : Giga-Tonnerre est accessible à Pikachu ordinaire avec la Pikazélite correspondante, adaptation explicite non canonique. Les conditions et animations de certaines signatures, dont les interactions de talents, restent incomplètement testées. Le moteur et les fiches ont été testés en banc : une Z Feu et Giga-Tonnerre, dégâts et PP ; menu natif Z et refus de réutilisation ; Source : obtention d'un cristal, d'un talisman et apprentissage de Téra Explosion. Les 35 actions, transitions naturelles de segments, KO, replays et sauvegardes/reprises n'ont pas été vérifiés exhaustivement. Le runtime local de banc utilise une DLL PMDC précompilée avec compatibilité imparfaite ; ne pas interpréter ces tests comme validation complète du build Windows. Les preuves et bancs sont dans `docs/preuves-081/` et `tools/bancs-081/`.
