# Vérifications complémentaires de la 0.8.1

Les essais ci-dessous ont été effectués sur une **copie Linux isolée**, avec une équipe créée et équipée par script avant le début du donjon (ou préparée en donjon pour les tests de transitions). L'interaction avec les escaliers, les menus, la suspension et la reprise a été faite au clavier. Ils ne remplacent pas une partie naturelle complète ni un essai du binaire Windows publié.

Le banc utilise les données 0.8.1 installées en couches sur une copie de test et un moteur reconstruit localement avec les modifications Z ; PMDC a aussi été recompilé pour éliminer l'incompatibilité `Character.CanSeeLoc` constatée auparavant. Son code source local porte le numéro 0.8.13 ; pour les essais de reprise, sa version d'assemblage a été réglée à 0.8.12 pour correspondre à la version du build publié. Une première tentative avec l'assemblage local non versionné (0.0.0.0) ne pouvait pas relire sa propre sauvegarde ; elle est **invalidée comme essai produit**, et ne démontre pas un défaut de la préversion Windows. Les sauvegardes et les fichiers de la copie ont été restaurés après les essais.

## Changement d'étage par escalier

Sur la carte de test Ambush Forest, un banc a préparé Dracaufeu, utilisé une Z Feu et activé un talisman Téra ; il a ensuite placé le personnage à côté d'un escalier existant. Un pas et la confirmation du menu natif ont fait passer de l'étage 0 à l'étage 1. À l'arrivée, les traces indiquent `Z=true` et `Tera=nil` : la limite Z persiste dans le segment et l'état Téra a été retiré. La carte conservait ses équipes et ennemis ; aucune exception n'est consignée dans ce parcours. Le déplacement jusqu'à l'escalier avait été raccourci par le banc, donc ce n'est pas un parcours naturel intégral.

Preuves : `preuves-081/preuve-transition-081.log`, `transition-marche2.png`, `transition-apres.png`, banc `banc-transition-081.lua`.

## Sortie naturelle du segment

Le banc a placé l'équipe directement au dernier étage (indice 19) et préparé Z et Téra comme ci-dessus. Le joueur a marché sur l'escalier existant et confirmé. Le journal montre `ExitSegment ... Cleared`, puis `AVANT reset Z=true` et `APRES reset Z=false`, avant le chargement de la carte suivante. Les deux messages de contrôle ont été ajoutés temporairement autour du callback sans changer son opération. Le parcours des 19 étages précédents n'a pas été joué.

Preuves : `preuves-081/preuve-segment-081.log`, `segment-escalier.png`.

## Suspension et reprise après Z

Dracaufeu équipé du cristal Feu et de Lance-Flammes a été créé **avant** l'entrée en donjon. La Z a été choisie dans le vrai menu de capacité, puis le joueur a utilisé `Rest > Quicksave` et `Continue`. À la reprise, la trace indique `Z=true`, `PP=7` et `cristal=held_z_fire` ; le menu montre 7/8 PP et ne propose plus la commande Z. Aucune erreur de replay n'est consignée dans ce scénario. L'essai ne teste qu'une Z, sans combat contre une cible.

Preuves : `preuves-081/preuve-reprise-081.log`, `reprise-version-verifiee.png`, `banc-reprise-081.lua`.

## Suspension et reprise pendant Téra

Dracaufeu tenant le talisman Eau a été créé avant le donjon. Le joueur a sélectionné `Use` dans le menu de l'objet tenu, suspendu puis repris. La trace après reprise indique `actif=true`, `type=water` et `objet=held_tera_water` ; le journal en jeu avant suspension indique que le personnage s'est téracristallisé. Ce scénario ne démontre pas la sauvegarde de tous les types ni les cas KO/changement d'équipe.

Preuves : `preuves-081/preuve-reprise-tera-081.log`, `reprise-tera-message.png`, `reprise-tera-chargee2.png`, `banc-reprise-tera-081.lua`.

## Restant

Source atteinte par un parcours naturel, KO, retrait/changement d'objet et d'équipe, interruption, autres sauvegardes et replays, intégralité des 35 actions Z, et captures du build intégré dans les huit directions de toutes les capacités. La compilation d'archives déjà publiée ne satisfait pas ce dernier critère.
