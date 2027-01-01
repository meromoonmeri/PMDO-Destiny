# Dialogues des PNJ — Marché noir & couloir de Rêverie

Liste complète des textes joués quand le joueur interagit avec les PNJ,
générée par `tools/generer_dialogues_pnj.py` (source des textes : le
catalogue du générateur ; diffusion en jeu :
`game/Data/Script/destiny/dialogues_pnj_data.lua`).

## Comment ça se joue

- **1ʳᵉ conversation** avec un PNJ : mini-cinématique (emote + ligne de
  cutscene) puis l'accueil. Une seule fois par partie et par PNJ
  (compteur persisté dans la sauvegarde).
- **Conversations suivantes** : les variantes tournent en rotation —
  jamais deux fois la même ligne de suite.
- **Variantes de nuit** : si l'espèce du PNJ est *visiteuse de la nuit*
  (voir la rotation plus bas), il joue ses lignes de nuit avec un emote
  `exclaim`. Les visiteurs de la nuit sont **spawnés à l'entrée sud du
  marché** à chaque nouvelle journée (JourneeVille).
- Les textes d'origine des `defs` (Marché noir) et de `couloir_pnj_data.lua`
  restent en repli si une entrée est absente : le joueur n'est jamais bloqué.
- **Variante mission/prime** (10ᵉ variante) : si une mission ou une
  prime active du joueur vise ce PNJ (Cible = son espèce), il joue
  sa ligne de mission avec un emote `exclaim`, avant nuit/jour.
- **Lignes de contexte** (façon topics Halcyon) : certains PNJ réagissent
  à ce que tu as déjà fait — parlé à un rival 3 fois, surpris leur dispute…
  C'est l'« interruption » : la conversation d'avant te reconnaît.
- **Le partenaire commente la nuit** à l'arrivée (une fois par nuit), et
  un **promeneur** traverse la salle en boucle chaque nuit.
- Marchands (Ectoplasma, Corboss, Mimiqui) : la boutique s'ouvre d'abord ;
  ces dialogues sont l'accueil/lignes de repli variés autour de la boutique.

## Rotation des nuits (visiteurs spawnés à l'entrée du marché)

Nuit = JourneeVille % 7 + 1. Chaque nuit, ces Pokémon « passent par là » :

- **Nuit 1** : Miasmax (`garbodor`), Turbine (`trubbish`), Baudrive (`drifloon`)
- **Nuit 2** : Spectrum (`haunter`), Feuforêve (`misdreavus`), Nosferalto (`golbat`)
- **Nuit 3** : Charmina (`medicham`), Funécire (`litwick`), Drapion (`drapion`), Nostenfer (`crobat`)
- **Nuit 4** : Mélancolux (`lampent`), Branette (`banette`), Arbok (`arbok`)
- **Nuit 5** : Lugulabre (`chandelure`), Armaldo (`armaldo`), Noctunoir (`dusknoir`)
- **Nuit 6** : Magirêve (`mismagius`), Grodrive (`drifblim`), Coatox (`toxicroak`)
- **Nuit 7** : Fouinette (`furret`), Escroco (jeune) (`sandile`), Tatsugiri (`tatsugiri`)

## Disposition des nuits — qui est là chaque nuit

La salle ne se présente jamais deux fois pareille : chaque nuit,
3 Pokémon placés sont absents (ils reviennent les nuits suivantes),
les visiteurs de la nuit prennent les places libres ou l'entrée sud,
et deux paires ont échangé leurs places pour la nuit (placement direct à l'ouverture, aucun déplacement à travers la salle).
Les marchands (Ectoplasma, Corboss, Mimiqui) sont toujours là.

- **Nuit 1** — absents : litwick, Cradopaud, zubat. Visiteurs : Miasmax (`garbodor`) en (243,154) — litwick; Turbine (`trubbish`) en (285,202) — Cradopaud; Baudrive (`drifloon`) en (264,376) — entrée sud. Échanges : Roublenard ↔ Branette; Moufflair ↔ Scorvol. Promeneur : Spiritomb.
- **Nuit 2** — absents : Roublenard, Scorvol, skuntank. Visiteurs : Spectrum (`haunter`) en (393,181) — Roublenard; Feuforêve (`misdreavus`) en (439,215) — Scorvol; Nosferalto (`golbat`) en (264,376) — entrée sud. Échanges : Cradopaud ↔ Armaldo; Charmina ↔ Tenefix. Promeneur : Farfuret.
- **Nuit 3** — absents : Gloupti, banette, dusclops. Visiteurs : Charmina (`medicham`) en (218,217) — Gloupti; Funécire (`litwick`) en (536,255) — banette; Drapion (`drapion`) en (264,376) — entrée sud; Nostenfer (`crobat`) en (408,376) — entrée sud. Échanges : Farfuret ↔ Charmina; Ékans ↔ Moufflair. Promeneur : Armaldo.
- **Nuit 4** — absents : Miaouss, zubat, duskull. Visiteurs : Mélancolux (`lampent`) en (371,226) — Miaouss; Branette (`banette`) en (152,260) — zubat; Arbok (`arbok`) en (264,376) — entrée sud. Échanges : Armaldo ↔ Ékans; Funécire ↔ Charmina. Promeneur : Charmina.
- **Nuit 5** — absents : Farfuret, skuntank, ekans. Visiteurs : Lugulabre (`chandelure`) en (259,232) — Farfuret; Armaldo (`armaldo`) en (124,255) — skuntank; Noctunoir (`dusknoir`) en (264,376) — entrée sud. Échanges : Téraclope ↔ Funécire; Spiritomb ↔ Smogo. Promeneur : Fantominus.
- **Nuit 6** — absents : Tenefix, dusclops, gastly. Visiteurs : Magirêve (`mismagius`) en (408,259) — Tenefix; Grodrive (`drifblim`) en (514,278) — dusclops; Coatox (`toxicroak`) en (264,376) — entrée sud. Échanges : Ékans ↔ Gloupti; Scorvol ↔ Roublenard. Promeneur : Gloupti.
- **Nuit 7** — absents : armaldo, duskull, Cornebre. Visiteurs : Fouinette (`furret`) en (558,252) — armaldo; Escroco (jeune) (`sandile`) en (232,306) — duskull; Tatsugiri (`tatsugiri`) en (264,376) — entrée sud. Échanges : Funécire ↔ Scorvol; Tenefix ↔ Cradopaud. Promeneur : Farfuret.

Positions des PNJ placés (disposition de l'éditeur, source du plan) :

- `Ectoplasma` (gengar) en (136,136)
- `Corboss` (honchkrow) en (328,136)
- `koffing` (koffing) en (105,253)
- `gastly` (gastly) en (381,294)
- `Mimiqui` (mimikyu) en (527,129)
- `litwick` (litwick) en (243,154)
- `Cornebre` (murkrow) en (251,185)
- `Roublenard` (thievul) en (393,181)
- `spiritomb` (spiritomb) en (74,212)
- `Gloupti` (gulpin) en (218,217)
- `Cradopaud` (croagunk) en (285,202)
- `Miaouss` (meowth) en (371,226)
- `Scorvol` (gliscor) en (439,215)
- `Farfuret` (sneasel) en (259,232)
- `banette` (banette) en (536,255)
- `Tenefix` (sableye) en (408,259)
- `zubat` (zubat) en (152,260)
- `armaldo` (armaldo) en (558,252)
- `skuntank` (skuntank) en (124,255)
- `chandelure` (chandelure) en (227,267)
- `dusclops` (dusclops) en (514,278)
- `medicham` (medicham) en (489,284)
- `duskull` (duskull) en (232,306)
- `garbodor` (garbodor) en (356,299)
- `ekans` (ekans) en (520,308)

## Scènes surprises — ce qu'on entend au marché

Quand le joueur passe près d'une paire, la conversation entre les deux
Pokémon se joue (une fois par nuit et par scène ; la version alterne
selon la parité de la nuit). Si l'un des deux est absent cette nuit-là,
la scène n'a pas lieu.

### Smogo ↔ Moufflair — `koffing_skuntank` (environ 114,254)

- **Version 1** (nuits impaires) :
  - **Smogo** (`happy`) : « Bwoum… Ton parfum et ma fumée se marchent sur les tuyaux, cousin Moufflair. »
  - **Moufflair** (`question`) : « Cousin ? Mon odeur est un commerce, ta fumée une excuse. Nuance. »
  - **Smogo** (`happy`) : « Alors partageons le couloir d’air : toi au sol, moi au plafond. Marché ? »
  - **Moufflair** (`happy`) : « Marché. Mais si je tousse, tu baisses d’un cran de soufre. »
  - **Smogo** (`happy`) : « Cran de soufre accepté. Bwoum… deal scellé. »
- **Version 2** (nuits paires) :
  - **Smogo** (`exclaim`) : « Bwo-koff ! Tu as empoisonné MON nuage, Moufflair ! »
  - **Moufflair** (`exclaim`) : « Ton nuage empoisonne mes narines depuis ce matin ! »
  - **Smogo** (`question`) : « Échangeons : une bouffée de fumée contre un jet d’odeur, à tour de rôle ? »
  - **Moufflair** (`sweating`) : « …À tour de rôle. Mais lentement. Je ne veux pas finir en sauce. »
  - **Smogo** (`happy`) : « Sauce évitée. Bwoum… on signe en fumée. »

### Branette ↔ Armaldo — `banette_armaldo` (environ 547,253)

- **Version 1** (nuits impaires) :
  - **Branette** (`question`) : « Tu achètes des secrets cousus, fossile ? Ils datent de… presque hier. »
  - **Armaldo** (`happy`) : « Un fossile ne ment pas sur l’âge. Tes secrets, par contre, sentent la nouveauté. »
  - **Branette** (`happy`) : « Nouveauté cousue main, garantie grinçante. Parfait pour effrayer les clients. »
  - **Armaldo** (`happy`) : « Ma lame tranche les prix, tes fils nouent les bouches. Association rentable. »
  - **Branette** (`happy`) : « Scellé ! Je te couds une étiquette « pièce rare »… métaphoriquement. »
- **Version 2** (nuits paires) :
  - **Armaldo** (`exclaim`) : « Branette ! Tu as cousu ma lame dans ta robe ! »
  - **Branette** (`sweating`) : « C’est un accessoire ! Les clientes adorent les accessoires tranchants. »
  - **Armaldo** (`question`) : « Rends la lame, poupée. Les fossiles ne sont pas des broches. »
  - **Branette** (`happy`) : « Tiens. …Un fil restera scotché. C’est souvenir, souvenir. »
  - **Armaldo** (`sweating`) : « Un souvenir qui pique mes écailles. Marché de dupes. »

### Téraclope ↔ Ékans — `dusclops_ekans` (environ 517,293)

- **Version 1** (nuits impaires) :
  - **Téraclope** (`question`) : « Ton sifflement couvre mes pas, serpent. Et mes secrets ont besoin de silence. »
  - **Ékans** (`happy`) : « Ssss… Mes sifflements sont ma signature. Silence, c’est ton département, vide. »
  - **Téraclope** (`happy`) : « Alors siffle bas, je regarderai haut. Le couloir sera gardé des deux côtés. »
  - **Ékans** (`happy`) : « Des deux côtés, ssss… Marché conclu, œil unique. »
- **Version 2** (nuits paires) :
  - **Ékans** (`exclaim`) : « Encore ton œil braqué sur moi, Téraclope ! »
  - **Téraclope** (`question`) : « Mon œil est braqué sur tout. Toi compris. Surtout toi, ce soir. »
  - **Ékans** (`sweating`) : « Ssss… Je sentais bien qu’on me fliquait depuis le pilier. »
  - **Téraclope** (`happy`) : « …Bien. Tu es doué pour sentir les regards. Utile, au marché. »
  - **Ékans** (`happy`) : « Flatteur. Continue de garder, je continue de siffler bas. »

### Lugulabre ↔ Skelénox — `chandelure_duskull` (environ 229,286)

- **Version 1** (nuits impaires) :
  - **Lugulabre** (`happy`) : « Petit Skelénox, tu suis ma flamme depuis le pilier. Elle te plaît ? »
  - **Skelénox** (`question`) : « Je… je ne la suis pas. Je passe juste là où la lumière est. Tout le temps. »
  - **Lugulabre** (`happy`) : « Alors passe près de moi souvent. Les lustres aiment la compagnie discrète. »
  - **Skelénox** (`happy`) : « Je… je peux rester dans ton ombre ? Elle est chaude, ton ombre. »
  - **Lugulabre** (`happy`) : « Reste. Mais ne souffle jamais sur mes bougies. Jamais, hein. »
- **Version 2** (nuits paires) :
  - **Skelénox** (`exclaim`) : « Ta flamme m’a presque brûlé le crâne, Lugulabre ! »
  - **Lugulabre** (`sweating`) : « Presque seulement ! Mon feu est poli, il ne brûle que les hésitations. »
  - **Skelénox** (`question`) : « Mon crâne hésitait, alors. Désolé pour l’hésitation. »
  - **Lugulabre** (`happy`) : « Excuses acceptées. Garde tes distances, petit fantôme. Et ta belle ombre. »

### Cornebre ↔ Cradopaud — `cornebre_cradopaud` (environ 268,193)

- **Version 1** (nuits impaires) :
  - **Cornebre** (`exclaim`) : « Cradopaud ! La caisse de Corboss a encore bougé. Tu connais la serrure, toi. »
  - **Cradopaud** (`happy`) : « La serrure ? Changée. La caisse ? Pas mon rayon. Moi, c’est les portes. »
  - **Cornebre** (`question`) : « Une caisse qui bouge, c’est une porte qui rêve, non ? »
  - **Cradopaud** (`happy`) : « Si elle rêve, elle rêvera mieux verrouillée. Je note ça pour Miaouss. »
  - **Cornebre** (`happy`) : « Note-le deux fois. Cornebre note tout, de toute façon. »
- **Version 2** (nuits paires) :
  - **Cradopaud** (`question`) : « Cornebre, arrête de guetter ma serrure du coin de l’œil. »
  - **Cornebre** (`exclaim`) : « Je guette TOUT du coin de l’œil, c’est mon métier ! »
  - **Cradopaud** (`sweating`) : « Ton métier va me rendre parano. Le venin monte déjà. »
  - **Cornebre** (`happy`) : « Parano, serrure, caisse… Ce marché est un poème. Je le récite. »
  - **Cradopaud** (`happy`) : « Récite bas. Les murs ont des oreilles, ici. Et des serrures. »

### Gloupti ↔ Farfuret — `gloupti_farfuret` (environ 238,224)

- **Version 1** (nuits impaires) :
  - **Gloupti** (`happy`) : « Farfuret ! La caisse de pommes sent le secret. Enquêtons… en goûtant. »
  - **Farfuret** (`question`) : « On n’enquête pas en goûtant ! On nettoie, on surveille, on… »
  - **Gloupti** (`happy`) : « …On goûte une pomme pour vérifier, une seule. Science, Farfuret. »
  - **Farfuret** (`sweating`) : « Une. Une seule. Et je compte les miettes après. »
  - **Gloupti** (`happy`) : « Marché conclu, inspecteur. La science avant tout. »
- **Version 2** (nuits paires) :
  - **Farfuret** (`exclaim`) : « Gloupti ! Encore des miettes de pomme près de ma caisse ! »
  - **Gloupti** (`exclaim`) : « Preuve que j’enquête ! Les miettes sont des indices comestibles. »
  - **Farfuret** (`question`) : « Des indices qui salissent sont des indices sabotés. »
  - **Gloupti** (`sweating`) : « …D’accord, je nettoierai. Mais les pommes, jamais. »
  - **Farfuret** (`happy`) : « Je prends ça pour un aveu. Affaire classée. »

### Fantominus ↔ Tenefix — `gastly_tenefix` (environ 394,276)

- **Version 1** (nuits impaires) :
  - **Fantominus** (`happy`) : « Tenefix ! Ta gemme brille dans le noir. Je peux… flotter près ? Juste pour la lumière. »
  - **Tenefix** (`happy`) : « Approche, gazouillis… euh, Fantominus. Mes gemmes aiment les spectateurs gazeux. »
  - **Fantominus** (`exclaim`) : « Bouh ! …Pardon, réflexe. Ta gemme m’a fait sursauter de joie. »
  - **Tenefix** (`happy`) : « Joyeux sursaut accepté. Reste dans le halo, tu scintilles presque autant. »
  - **Fantominus** (`happy`) : « Scintiller près d’une gemme… c’est mieux que hanter un tonneau. »
- **Version 2** (nuits paires) :
  - **Tenefix** (`question`) : « Qui a éteint ma gemme, Fantominus ? Toi, avec ton gaz ? »
  - **Fantominus** (`sweating`) : « Moi ? Je… je respire à peine ! Enfin, presque pas ! »
  - **Tenefix** (`exclaim`) : « Ton « presque pas » a fait tousser la pierre. Remballe ton gaz. »
  - **Fantominus** (`question`) : « Je remballe, je remballe… On partage la lumière à tour de rôle ? »
  - **Tenefix** (`happy`) : « À tour de rôle. Et doucement avec les bouffées, fantôme. »

### Roublenard ↔ Miaouss — `roublenard_miaouss` (environ 382,203)

- **Version 1** (nuits impaires) :
  - **Roublenard** (`happy`) : « Miaouss ! Ton plan du passage contre ma gemme… enfin, contre ton écoute. »
  - **Miaouss** (`exclaim`) : « Ma clé ne tourne pas, ton plan ne mène nulle part ! Belle paire d’affaires ! »
  - **Roublenard** (`question`) : « Le plan mène à Rêverie par la galerie de gauche. Mimiqui l’a confirmé. »
  - **Miaouss** (`happy`) : « Mimiqui confirme tout le monde. Vends-moi plutôt la finition de ta gemme. »
  - **Roublenard** (`happy`) : « Finition incluse. Marché : ton écoute contre mon plan. Sauf la fin. »
- **Version 2** (nuits paires) :
  - **Miaouss** (`exclaim`) : « Roublenard ! Ta gemme est FAUSSE. Elle ne brille même pas la nuit ! »
  - **Roublenard** (`sweating`) : « Elle brille… en esprit. Les gemmes spirituelles sont les meilleures. »
  - **Miaouss** (`question`) : « En esprit ?!? Je ne paie pas en esprit, renard rusé ! »
  - **Roublenard** (`happy`) : « Alors paie en secrets. J’en ai un beau, cousu par Branette. »
  - **Miaouss** (`happy`) : « …Branette ? Vendu. Mais je vérifie le filin avant de payer. »

### Scorvol ↔ Tenefix — `scorvol_tenefix` (environ 423,237)

- **Version 1** (nuits impaires) :
  - **Scorvol** (`question`) : « Tenefix ! Ton plan s’arrête au milieu du lac. Pourquoi ? Dis-moi. »
  - **Tenefix** (`happy`) : « Parce que la gemme doit être dans TA poche pour continuer, Scorvol. »
  - **Scorvol** (`exclaim`) : « Ma poche ?! Je n’ai pas de poche ! Je suis un scorpion volant, regarde ! »
  - **Tenefix** (`happy`) : « Alors mets-la dans ton cœur. C’est là que les plans continuent, paraît-il. »
  - **Scorvol** (`sweating`) : « …Je plane. Je réfléchis en planant. Ne me suis pas du regard. »
- **Version 2** (nuits paires) :
  - **Tenefix** (`exclaim`) : « Scorvol ! Encore ton plan du lac ! Il s’arrêtera toujours au milieu ! »
  - **Scorvol** (`exclaim`) : « Parce que personne ne me donne la suite ! Et la suite est une gemme ! »
  - **Tenefix** (`question`) : « La suite est une gemme qui se mérite. En planant doucement. »
  - **Scorvol** (`happy`) : « Je plane doucement. Je plane très doucement. Voilà. »
  - **Tenefix** (`happy`) : « Alors la suite viendra. Au milieu du lac, comme toujours. »

### Cradopaud ↔ Miaouss — `cradopaud_miaouss` (environ 328,214)

- **Version 1** (nuits impaires) :
  - **Miaouss** (`exclaim`) : « Cradopaud ! Ta serrure refuse ma clé ! C’est un complot de grenouille ! »
  - **Cradopaud** (`happy`) : « La serrure ? C’est MOI qui l’ai changée, Miaouss. Pas un complot : un artisanat. »
  - **Miaouss** (`question`) : « Un artisanat qui bloque les honnêtes clients ! Je dénonce ! »
  - **Cradopaud** (`happy`) : « Les honnêtes clients toquent. Toi, tu forces. Nuance poétique. »
  - **Miaouss** (`sweating`) : « …Je toquerai. Mais la finition de cette clé… elle crie justice. »
- **Version 2** (nuits paires) :
  - **Cradopaud** (`happy`) : « Miaouss. J’ai graissé la serrure. UNE goutte. Pour jeudi. »
  - **Miaouss** (`exclaim`) : « Jeudi ?! Ma clé trépigne depuis des lunes ! »
  - **Cradopaud** (`question`) : « Jeudi, la serrure chantera. D’ici là, la finition fera le spectacle. »
  - **Miaouss** (`happy`) : « …La finition, oui. Elle est magnifique. Tant pis pour jeudi. »
  - **Cradopaud** (`happy`) : « Tant pis pour jeudi. Le marché adore les délais élégants. »

### Corboss ↔ Roublenard — `corboss_roublenard` (environ 360,158)

- **Version 1** (nuits impaires) :
  - **Roublenard** (`happy`) : « Patron ! Un client pour la gemme… enfin, pour VOTRE gemme. Je la revends, promis. »
  - **Corboss** (`question`) : « Tu revends, tu revends… Roublenard, le marché sait compter. »
  - **Roublenard** (`sweating`) : « Je compte double, patron. Un pour vous, un pour la plume… »
  - **Corboss** (`happy`) : « Une plume ? Cornebre te regardera compter. Il adore les chiffres. »
  - **Roublenard** (`happy`) : « Cornebre ! …Entendu, patron. La règle numéro un, toujours. »
- **Version 2** (nuits paires) :
  - **Corboss** (`exclaim`) : « Roublenard ! Ton plan du passage finit dans une impasse FABRIQUÉE. »
  - **Roublenard** (`exclaim`) : « Une impasse ?! C’est un raccourci de luxe, patron ! »
  - **Corboss** (`question`) : « Un raccourci qui boucle sur lui-même n’est pas un raccourci. C’est un message. »
  - **Roublenard** (`sweating`) : « …Un message de ma part, alors. Pour les clients trop pressés. »
  - **Corboss** (`happy`) : « Message reçu. Et noté par Cornebre, qui note tout. »

### Cornebre ↔ Gloupti — `cornebre_gloupti` (environ 234,201)

- **Version 1** (nuits impaires) :
  - **Cornebre** (`exclaim`) : « Gloupti ! La caisse a éternué. JE TE JURE que je l’ai entendue ! »
  - **Gloupti** (`happy`) : « Si c’est la caisse de pommes, je veux bien enquêter. En goûtant les éternuements. »
  - **Cornebre** (`question`) : « Des éternuements qui sentent la pomme… C’est un indice, Gloupti ! »
  - **Gloupti** (`happy`) : « Indice confirmé : ça sent la pomme. Et le mystère. Et un peu la poussière. »
  - **Cornebre** (`happy`) : « Le marché tousse, Gloupti enquête, Cornebre note. Tout est en ordre. »
- **Version 2** (nuits paires) :
  - **Gloupti** (`exclaim`) : « Cornebre ! Ta caisse éternuée m’a reniflé la dernière pomme ! »
  - **Cornebre** (`exclaim`) : « Ma caisse ?! C’est celle de Corboss ! Ne me fais pas porter les pots de pommes ! »
  - **Gloupti** (`question`) : « Les pots de pommes ?! Tu avoues qu’il y a des pots de pommes ? »
  - **Cornebre** (`sweating`) : « …Je note tout, je n’avoue rien. C’est la règle du guetteur. »
  - **Gloupti** (`happy`) : « Règle notée. J’enquête quand même. En goûtant. »

### Couloir de Rêverie

### Crocorible ↔ Escroco — `couloir_crocorible_escroco` (environ 168,180)

- **Version 1** (nuits impaires) :
  - **Escroco** (`exclaim`) : « Chef ! Un ptit a couru dans le couloir ! Je lui croque les baskets ? »
  - **Crocorible** (`question`) : « Escroco ! Les baskets se croquent APRÈS l’avertissement. C’est la règle. »
  - **Escroco** (`sweating`) : « L’avertissement… je l’ai croqué aussi, chef. Par accident. »
  - **Crocorible** (`happy`) : « Par accident. …Bon. Circulation, les ptits. Et toi, position. »
  - **Escroco** (`happy`) : « Position ! Je croquerai dans l’ordre, chef. Promis. »
- **Version 2** (nuits paires) :
  - **Crocorible** (`exclaim`) : « Escroco ! Ce couloir sent la panique et les baskets neuves ! »
  - **Escroco** (`happy`) : « C’est moi, chef. Je m’entraîne à croquer les échos du soir. »
  - **Crocorible** (`question`) : « Les échos ne portent pas de baskets, Escroco. »
  - **Escroco** (`happy`) : « Alors ils sont tranquilles. Les ptits, eux… je les surveille. »
  - **Crocorible** (`happy`) : « Surveille bien. Le portail veille aussi. Équipe. »

### Baggaïd ↔ Dimoret — `couloir_baggaid_dimoret` (environ 104,272)

- **Version 1** (nuits impaires) :
  - **Baggaïd** (`question`) : « Dimoret. Ton secret du tonneau… il ronfle encore ? »
  - **Dimoret** (`happy`) : « Psst… une plume contre la réponse, Baggaïd. Marché de couloir ? »
  - **Baggaïd** (`sweating`) : « Une plume ? Mon pantalon de peau déteste les plumes bavardes. »
  - **Dimoret** (`happy`) : « Alors écoute gratuit : le tonneau ronfle en si bémol. Terrible. »
  - **Baggaïd** (`happy`) : « Si bémol… Noté. Le couloir garde ses mystères. Et ses ronflements. »
- **Version 2** (nuits paires) :
  - **Dimoret** (`exclaim`) : « Baggaïd ! Tu as marché sur MON secret en disant « doucement » ! »
  - **Baggaïd** (`exclaim`) : « Ton secret était sur le sol ?! Les secrets se portent, ils ne se posent pas ! »
  - **Dimoret** (`question`) : « Il était posé LE TEMPS d’un ronflement de tonneau ! »
  - **Baggaïd** (`sweating`) : « …Je passe doucement. Même les secrets ont droit au silence. »
  - **Dimoret** (`happy`) : « Voilà qui est dit. Psst… merci pour le silence, Baggaïd. »

## Discussions aux tableaux — ce qu'on entend en approchant

Aux deux tableaux (primes au sud-ouest, quêtes au sud-est), les
4 Pokémon placés les plus proches discutent entre eux. Quand le
joueur s'approche, l'un d'eux se retourne vers lui (et son
partenaire), puis la discussion se joue pour les oreilles du
joueur — une fois par nuit et par tableau.

### Tableau sud-ouest (primes) — `table_sud_ouest`

- Groupe (par proximité) : Nosferapti, Moufflair, Smogo, Spiritomb
- Zone d'écoute : centre (141,260), rayon 115 px

- **Version 1** (nuit impaire) :
  - Nosferapti (question) : « La prime sur les égouts est passée à 300, vous avez vu ? »
  - Moufflair (exclaim) : « 300 ? Hier elle était à 150. Quelqu'un a dû échouer… ou réussir trop fort. »
  - Smogo (sweating) : « Moi je dis que c'est un piège. Les primes qui doublent, ça finit toujours mal. »
  - Spiritomb (happy) : « Ou alors quelqu'un a enfin compris la valeur du travail bien fait. Moi. »
  - Nosferapti (question) : « Toi, Spiritomb, tu l'as touchée, la prime ? »
  - Spiritomb (happy) : « Disons que mes caisses sont plus légères de quelques marchandises… et mes poches plus lourdes. »
  - Moufflair (exclaim) : « Chanceux. La prochaine prime qui double, je la prends avant toi. »
- **Version 2** (nuit paire) :
  - Nosferapti (exclaim) : « C'est écrit noir sur blanc : mille pour la relique du couloir. MILLE. »
  - Smogo (question) : « Et c'est toujours le même qui la décroche. Faut être copain avec le tableau, on dirait. »
  - Moufflair (sweating) : « Copain ? Il y dort, à ce tableau. Littéralement. On l'a vu ronfler devant. »
  - Spiritomb (happy) : « 700 pour moi si je guide. 300 pour celui qui porte. Affaire conclue ? »
  - Nosferapti (question) : « 700 ? Tu portes quoi, le couloir entier, Spiritomb ? »
  - Spiritomb (exclaim) : « Je porte ta chance, mon ami. Sans moi, tu restes devant le tableau. »

### Tableau sud-est (quêtes) — `table_sud_est`

- Groupe (par proximité) : Armaldo, Branette, Téraclope, Ékans
- Zone d'écoute : centre (576,230), rayon 115 px

- **Version 1** (nuit impaire) :
  - Armaldo (happy) : « La quête de livraisons nocturnes est libre. Trois caisses, un couloir, zéro question. »
  - Branette (question) : « Zéro question, c'est ton genre de quête. Qu'est-ce qu'il y a DANS les caisses, Armaldo ? »
  - Téraclope (sweating) : « Rien qu'on doit savoir. C'est ça, le règlement du marché. »
  - Ékans (exclaim) : « Le règlement dit aussi : qui livre vite est payé double. Je pars à la tombée de la nuit. »
  - Armaldo (happy) : « Alors on se partage ? Toi tu portes, Ékans, nous on garde les caisses. »
  - Téraclope (question) : « Garder les caisses… et les ouvrir, pendant que j'y suis ? »
  - Branette (happy) : « On ouvre. Enfin — on vérifie le contenu. Pour la sécurité du client. »
- **Version 2** (nuit paire) :
  - Armaldo (question) : « Quelqu'un a lu la nouvelle affiche ? « Ne pas nourrir les gardiens »… elle est pour qui, celle-là ? »
  - Branette (exclaim) : « Pour nos amis du portail, évidemment. Ils ont l'air affamés, ces derniers temps. »
  - Téraclope (sweating) : « Moi je nourris personne. Je paye, je pars, je reviens riche. C'est mon programme. »
  - Ékans (happy) : « Programme approuvé. Et si quelqu'un demande, on n'a jamais parlé de rien du tout. »
  - Armaldo (happy) : « Parfait. On est d'accord : rien à vendre, rien à dire, tout à oublier. »

## Lignes de contexte — ils se souviennent de toi

Jouées en priorité quand la condition est remplie (avant les variantes
de jour/nuit). Ex. : Miaouss après 3 conversations avec Cradopaud, ou
après avoir surpris leur dispute.

### Miaouss — `Miaouss`

- (après ≥3 conversation(s) avec `Cradopaud`) « Trois fois que tu lui parles, hein ? La serrure de Cradopaud n’a plus de secrets pour toi… ni pour moi, bientôt. »
- (après avoir surpris la scène `cradopaud_miaouss`) « Tu as entendu notre dispute de la serrure ? ELLE était magnifique. Ne la répète à personne. »

### Cradopaud — `Cradopaud`

- (après ≥3 conversation(s) avec `Miaouss`) « Miaouss t’a parlé de ma serrure ?… Il exagère. La finition est belle, la clé est nulle. Les deux. »
- (après avoir surpris la scène `cradopaud_miaouss`) « Tu as surpris notre dispute ? Discrétion, visiteur. La serrure a son jardin secret. »

### Cornebre — `Cornebre`

- (après avoir surpris la scène `cornebre_gloupti`) « Tu as entendu la caisse éternuer ? JE TE JURE que je l’ai entendue. Note-le dans ta tête. »
- (après ≥2 conversation(s) avec `Gloupti`) « Gloupti a enquêté sur la caisse de pommes, paraît-il. En goûtant. Quelle science. »

### Gloupti — `Gloupti`

- (après avoir surpris la scène `gloupti_farfuret`) « L’enquête pommes avance ! Farfuret compte les miettes, moi je les ai mangées. Équilibre parfait. »
- (après ≥2 conversation(s) avec `Farfuret`) « Farfuret et ses miettes… Je nettoierai, promis. Les pommes, jamais. »

### Roublenard — `Roublenard`

- (après ≥2 conversation(s) avec `Miaouss`) « Miaouss et sa clé : je lui ai vendu le plan, il m’a vendu l’écoute. Belle affaire, non ? »

### Tenefix — `Tenefix`

- (après ≥2 conversation(s) avec `gastly`) « Fantominus et sa lumière… mes gemmes brillent moins depuis qu’il flotte près d’elles. Jalousie gazeuse. »

### Ectoplasma — `Ectoplasma`

- (la première nuit (JourneeVille = 0)) « Première nuit au marché ? Bienvenue dans l’ombre, les affaires commencent. »
- (quand le partenaire est dans l'équipe) « Ton partenaire a l’air malin. Les malins achètent mieux les CT sur mesure. »

### Corboss — `Corboss`

- (après avoir surpris la scène `corboss_roublenard`) « Tu as surpris Roublenard et son impasse fabriquée ? Le marché sait compter. Surtout Cornebre. »

### Mimiqui — `Mimiqui`

- (quand le partenaire est dans l'équipe) « Ton partenaire… il ne tremble pas devant mon déguisement. Les téméraires achètent bien. »
- (après ≥2 conversation(s) avec `Tenefix`) « Ténéfix murmure près de mes cristaux, la nuit. Je surveille. Je surveille toujours. »

### Scorvol — `Scorvol`

- (après ≥2 conversation(s) avec `Tenefix`) « Tenefix dit que la suite du plan est dans mon cœur. Je plane, je réfléchis. Toujours pas de poche. »

### Smogo — `koffing`

- (après ≥2 conversation(s) avec `skuntank`) « Moufflair et moi, on s’est partagé le couloir d’air. La fumée au plafond, l’odeur au sol. Diplomatie gazeuse. »

## Le partenaire commente la nuit

- **Nuit 1** : « Ce Miasmax à la place de Cornebre… Le marché change de visage chaque nuit, j’aime ça. »
- **Nuit 2** : « Spectrum rit doucement près des piliers. Cette nuit, écoutons plus que nous ne parlons. »
- **Nuit 3** : « Charmina médite entre les caisses… et Drapion creuse déjà son trou de nuit. Nuit chargée. »
- **Nuit 4** : « Branette est absente ce soir. Le marché respire un peu plus lentement, tu ne trouves pas ? »
- **Nuit 5** : « Lugulabre illumine la salle comme un lustre. Les stands ont l’air moins louches, presque. »
- **Nuit 6** : « Magirêve préside la nuit… Les chapeaux s’inclinent. Les secrets aussi. »
- **Nuit 7** : « Dernière nuit du cycle… demain, la disposition tournera encore. On revient, hein ? »
- **Autres nuits** : « Le marché noir… chaque nuit est une autre salle. Restons attentifs. »

## Marché noir — entités nommées

### Cornebre (murkrow, #198) — `Cornebre`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Chut ! La caisse de Corboss vient de bouger toute seule. Encore. »
- **Accueil (1ʳᵉ conversation)** : « Psst ! Approche… plus près. Tu as l’air de quelqu’un qui cherche une porte dérobée. »
- **Variantes de jour** :
  1. « Je guette les caisses depuis… disons depuis que c’est l’aube, là-dessous. »
  2. « Si tu croises un tonneau qui ronfle, dis-lui que je sais. Je sais tout. »
  3. « Les clients pressés finissent mal. Ici, on prend son temps. Toujours. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Cette nuit, les caisses promettent du bruit. J’ai l’œil ouvert, promis. »
  2. « Si un fantôme passe, fais semblant de ne rien voir. Il déteste ça. »
- **Si on revient (répétition)** :
  1. « Encore toi ? La caisse n’a pas bougé, je te le jure. »
  2. « Tu collectes les secrets ? Ici, ça se paie en secrets. »
- **Variante mission/prime (10ᵉ)** :
  1. « Psst… une prime sur moi ? Chuuut. Ça se discute entre caisses, loin des oreilles. »

### Gloupti (gulpin, #316) — `Gloupti`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Mmm… ça sent la pomme, le métal… et un petit quelque chose d’interdit. »
- **Accueil (1ʳᵉ conversation)** : « Bonjour bonjour ! Tu viens pour les caisses, ou juste pour sentir la bonne odeur d’ici ? »
- **Variantes de jour** :
  1. « Si c’est la caisse de pommes, je veux bien enquêter. Pour goûter. »
  2. « J’avale les odeurs bizarres, je recrache les infos. Échange équitable. »
  3. « Le marché sent le soufre, la baie et les excuses. Ma préférée : les excuses. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les odeurs se réveillent. Celle-ci… elle murmure mon nom. »
  2. « Si je gonfle cette nuit, c’est que j’ai flairé une affaire en or. »
- **Si on revient (répétition)** :
  1. « Tu reviens déjà ? Je n’ai pas encore digéré la dernière rumeur. »
  2. « Encore faim de secrets ? J’en ai plein l’estomac. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime ? Si c’est pour une caisse de pommes, j’enquête. Pour goûter, surtout. »

### Farfuret (sneasel, #215) — `Farfuret`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Quoi ? Non, je ne surveillais pas la serrure. C’est la serrure qui me surveille. »
- **Accueil (1ʳᵉ conversation)** : « Attention où tu mets les pieds ! Le premier qui ouvre une caisse nettoie la salle. »
- **Variantes de jour** :
  1. « Je garde les griffes propres et les poches fermées. Ordre du chef. »
  2. « Chaque caisse a un poids, un bruit, une odeur. Je connais les trois par cœur. »
  3. « Si Corboss passe, dis que je nettoyais. Comme toujours. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je compte les caisses à voix basse. Si le compte change… je cours. »
  2. « Personne ne touche à la troisième caisse en partant de la gauche. Personne. »
- **Si on revient (répétition)** :
  1. « Tu tournes en rond. Les caisses aussi, parfois. Suspect. »
  2. « Encore toi… Tu as déposé une plume quelque part ? »
- **Variante mission/prime (10ᵉ)** :
  1. « Le premier qui touche à la prime nettoie la salle. …D’accord, toi tu peux toucher. Vite. »

### Roublenard (thievul, #828) — `Roublenard`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Une gemme contre le plan du passage. Marché conclu ?… Je plaisante. Presque. »
- **Accueil (1ʳᵉ conversation)** : « Ah, un client ! Ou un rival déguisé en client ? Montre-moi ta bourse, on verra. »
- **Variantes de jour** :
  1. « Une gemme contre le plan du passage. Marché conclu ? »
  2. « Je vends des plans, des cartes et des certitudes. Les certitudes coûtent plus cher. »
  3. « Ce que tu vois ici vaut de l’or. Ce que tu entends vaut encore plus. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Cette nuit, mes plans brillent dans le noir. Comme les yeux de qui les vole. »
  2. « Les ombres achètent bien la nuit. Toi, tu as l’air d’une ombre solvable. »
- **Si on revient (répétition)** :
  1. « Encore toi ? Je commence à croire que tu me suis. Flatteur. »
  2. « Tu reviens pour la gemme, hein ? Elle aussi te regrette. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une gemme contre un plan… et une prime contre des renseignements. Marché conclu ? »

### Scorvol (gliscor, #472) — `Scorvol`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Pourquoi son plan s’arrête-t-il au milieu du lac, hein ? Dis-moi. »
- **Accueil (1ʳᵉ conversation)** : « Ne regarde pas en bas, regarde en haut. Les affaires intéressantes pendent au plafond. »
- **Variantes de jour** :
  1. « Pourquoi son plan s’arrête au milieu du lac ? »
  2. « Je plane au-dessus du marché. Rien ne m’échappe, sauf les promotions. »
  3. « Les caisses lourdes volent mal. Celles-là, je les laisse aux costauds. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je réchauffe mes ailes au-dessus des brasiers et je rêve de cargaisons. »
  2. « Si une caisse s’envole cette nuit, c’était moi. Ou le vent. Je plaide le vent. »
- **Si on revient (répétition)** :
  1. « Tu reviens sous mon perchoir ? L’abonnement coûte une baie. »
  2. « Encore toi… Le lac est toujours là, le plan aussi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Si la prime parle d’un lac, méfie-toi : mon plan s’arrête toujours au milieu. »

### Tenefix (sableye, #302) — `Tenefix`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Et pourquoi ma gemme est déjà dans ta poche ?… Je plaisante. Évidemment. »
- **Accueil (1ʳᵉ conversation)** : « Miaou… non. Groumpf… pardon : bienvenue chez les joyaux, visiteur précieux. »
- **Variantes de jour** :
  1. « Et pourquoi ma gemme est déjà dans sa poche ? »
  2. « Je trie les gemmes au toucher. Celle-ci brille. Celle-là… chante ? »
  3. « Une pierre parfaite, ça ne se trouve pas. Ça se… déniche. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes yeux voient les reflets que les autres ratent. Quel spectacle. »
  2. « Si une gemme disparaît cette nuit, regarde les ombres. Elles adorent ça. »
- **Si on revient (répétition)** :
  1. « Encore toi ? Mes gemmes se souviennent de tes poches. »
  2. « Tu reviens pour la pierre qui chante ? Elle t’attendait. »
- **Variante mission/prime (10ᵉ)** :
  1. « Ma gemme est déjà dans ta poche ? Alors la prime aussi, sans doute. »

### Ectoplasma (gengar, #94) — `Ectoplasma`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Hehe… Tu sens ? Ça, c’est l’odeur d’une première visite qui va durer. »
- **Accueil (1ʳᵉ conversation)** : « Bienvenue ! Les bonnes affaires se font dans l’ombre — et les miennes sont les meilleures. »
- **Variantes de jour** :
  1. « Bienvenue ! Les bonnes affaires se font dans l’ombre. »
  2. « Mes CT sur mesure ? Il y en a pour tous les goûts… et tous les budgets discrets. »
  3. « Le premier achat est toujours un sourire. Le deuxième, une facture. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit est ma complice : elle garde mes secrets mieux que mes coffres. »
  2. « Ce soir, les prix dansent. Littéralement. Ne cligne pas des yeux. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Ton portefeuille a murmuré mon nom, avoue. »
  2. « Encore toi… Les bonnes affaires non plus ne dorment jamais. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu cours après une prime ? Dans l’ombre, les affaires se font vite… et discrètement. Un Cristal Z paie parfois mieux qu’une récompense. »

### Corboss (honchkrow, #430) — `Corboss`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Hmm. Un nouveau visage dans mon marché. Intéressant. Très intéressant. »
- **Accueil (1ʳᵉ conversation)** : « Ici, on ne pose pas de questions sur les caisses. On les ouvre. Point. »
- **Variantes de jour** :
  1. « Ici, on ne pose pas de questions sur les caisses. »
  2. « Mes Méga-Gemmes brillent plus fort que la loi. C’est pour ça qu’on est sous terre. »
  3. « Cornebre éternue, le marché tousse. C’est la saison des caisses. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, l’argent change de poche plus vite que Cornebre ne cligne des yeux. »
  2. « Celle qui s’ouvre cette nuit… reste entre nous. Règle numéro un. »
- **Si on revient (répétition)** :
  1. « Encore toi. Tu commences à ressembler à un habitué. »
  2. « Reviens quand tu voudras. La règle numéro un reste la même. »
- **Variante mission/prime (10ᵉ)** :
  1. « Hé ! Une prime qui te vise ? Alors écoute bien : ici, les Méga-Gemmes se paient en Black Tickets, jamais en Poké. Gagne-les aux tableaux, et reviens me voir. »

### Mimiqui (mimikyu, #778) — `Mimiqui`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu… tu me vois bien ? Le déguisement tient ? Ne réponds pas, j’ai peur. »
- **Accueil (1ʳᵉ conversation)** : « Psst… La galerie de gauche mène à Rêverie. Je n’ai rien dit, tu n’as rien entendu. »
- **Variantes de jour** :
  1. « Psst… La galerie de gauche mène à Rêverie. »
  2. « Des objets de donjon uniques ? Je les trouve avant les autres. C’est mon truc. »
  3. « Ne touche pas le déguisement. Il y tient plus que moi. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les Cristaux Z brillent sous le tissu. Chut. »
  2. « Ce soir, je cache une clé. Si tu la trouves, elle est à toi. Peut-être. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Tu… tu n’as pas peur de moi ? Alors reste. »
  2. « Tu reviens toujours. Le déguisement aussi. Il adore ça. »
- **Variante mission/prime (10ᵉ)** :
  1. « T’as une prime sur la tête… de quelqu’un d’autre ? Les caisses, ça se mérite. Et les boîtes scellées aussi. Psst. »

### Cornebre (guet) (murkrow, #198) — `CornebreGuet`

- **Cutscene 1ʳᵉ rencontre** (emote `sweating`) : « Le tonneau ronfle. LES TONNEAUX NE RONFLENT PAS. Quelque chose cloche. »
- **Accueil (1ʳᵉ conversation)** : « Tu vois le tonneau, là ? Il était vide ce matin. Maintenant, il ronfle. »
- **Variantes de jour** :
  1. « Tu vois le tonneau, là ? Il était vide ce matin. Maintenant, il ronfle. »
  2. « Je surveille le tonneau, Cornebre surveille les caisses. Division du travail. »
  3. « Si le tonneau se réveille, je veux être ailleurs. Genre très ailleurs. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Cette nuit, le tonneau chante. Des chansons que je ne connais pas. Je panique proprement. »
  2. « Ne t’approche pas du tonneau après minuit. Il connaît ton nom, maintenant. »
- **Si on revient (répétition)** :
  1. « Encore toi ? Le tonneau ronflait encore à ton nom. »
  2. « Tu reviens vérifier le tonneau ? Moi, je fais semblant de ne pas regarder. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu vois le tonneau ? Si ta prime le réveille, cours. Ou paie double. »

### Fouinar (weavile, #461) — `Fouinar`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu as senti ? Non ? Bon… fouille du regard, mais doucement. »
- **Accueil (1ʳᵉ conversation)** : « Chut ! Je cherche la caisse qui sent la Baie Oran… pas celle qui sent les pieds. »
- **Variantes de jour** :
  1. « Chut ! Je cherche la caisse qui sent la Baie Oran… pas celle qui sent les pieds. »
  2. « Mon flair trouve tout : les baies, les gemmes et les menteurs. Surtout les menteurs. »
  3. « Si Gloupti enquête, je gagne. Si je gagne, Gloupti enquête. Cercle parfait. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les odeurs mentent moins. Celle de la caisse du fond… dit la vérité. Laquelle ? »
  2. « Ne suis pas ton nez après minuit. Il suit les miennes, et les miennes suivent les caisses. »
- **Si on revient (répétition)** :
  1. « Encore toi… Tu sens la baie, toi aussi ? Non ? Dommage. »
  2. « Tu tournes autour des caisses. Je tourne autour de toi. Équitable. »
- **Variante mission/prime (10ᵉ)** :
  1. « Je cherche la caisse qui sent la Baie Oran. Si ta prime sent pareil… on est faits pour s’entendre. »

### Cradopaud (croagunk, #453) — `Cradopaud`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « La serrure ? Changée hier. Miaouss le découvrira demain. Suspense absolu. »
- **Accueil (1ʳᵉ conversation)** : « Yo. Miaouss me propose un double des clés. Il a oublié que c’est moi qui ai changé la serrure. »
- **Variantes de jour** :
  1. « Miaouss me propose un double des clés. Il a oublié que c’est moi qui ai changé la serrure. »
  2. « Ici, les portes s’ouvrent pour qui sait attendre. Ou pour qui sait crocheter. »
  3. « Le venin ? Juste pour les serrures récalcitrantes. Et les clients trop bruyants. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, la serrure chante doucement. Je la laisse chanter. Elle est heureuse. »
  2. « Si Miaouss essaie sa clé ce soir… préviens les brasiers. Ils adorent le spectacle. »
- **Si on revient (répétition)** :
  1. « Encore toi ? La serrure te reconnaît déjà. Elle te juge, mais gentiment. »
  2. « Tu reviens pour la clé ? Elle a peur de toi, la pauvre. »
- **Variante mission/prime (10ᵉ)** :
  1. « Miaouss vend des doubles des clés. Moi, j’ai changé la serrure. Ta prime, elle, entre par la porte, comme tout le monde. »

### Miaouss (meowth, #52) — `Miaouss`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Une clé qui ne tourne pas, c’est un mystère. Et les mystères, ça se vend. »
- **Accueil (1ʳᵉ conversation)** : « Bon, la clé ne tourne pas. Mais regarde un peu cette finition ! Quelle classe ! »
- **Variantes de jour** :
  1. « Bon, la clé ne tourne pas. Mais regarde un peu cette finition ! »
  2. « Cradopaud a changé la serrure, paraît-il. Moi, je change d’avis : jamais. »
  3. « Une belle finition vaut mille serrures. Surtout celles des autres. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Cette nuit, je graisserai la serrure. Ou les pattes de Cradopaud. À décider. »
  2. « Les clés brillent la nuit. Celle-ci brille… presque. Presque, c’est déjà quelque chose. »
- **Si on revient (répétition)** :
  1. « Encore toi ? La clé a enfin tourné. Dans ma tête. C’est déjà ça. »
  2. « Tu reviens pour la finition ? Tout le monde revient pour la finition. »
- **Variante mission/prime (10ᵉ)** :
  1. « La clé ne tourne pas, mais regarde cette finition ! Une prime bien faite, c’est pareil : faut la tourner dans le bon sens. »

## Marché noir — PNJ sans nom d'entité (hook auto)

### Smogo (koffing, #109) — `koffing`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Bwoum… tu as vu ? Ma fumée a dessiné une clé. Encore un message. »
- **Accueil (1ʳᵉ conversation)** : « Koffing ! …pardon, théière ! Ici on ne fait pas de bruit, on fait de la fumée discrète. »
- **Variantes de jour** :
  1. « Koffing ! …pardon, théière ! Ici on ne fait pas de bruit, on fait de la fumée discrète. »
  2. « La fumée du marché sent le soufre et le secret. Mon parfum préféré. »
  3. « Si un client tousse, c’est qu’il a trouvé une affaire. Ou ma fumée. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, ma fumée grimpe au plafond et surveille les piliers. Utile. Et jolie. »
  2. « Ce soir je fume en chantant. Les caisses adorent. »
- **Si on revient (répétition)** :
  1. « Encore toi ? Ma fumée t’a reconnu avant tes pas. »
  2. « Tu reviens respirer l’ambiance ? Littéralement ? »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Smogo ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Fantominus (gastly, #92) — `gastly`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Bouh ! …Désolé. Je m’entraîne à faire peur aux caisses. Ça marche. »
- **Accueil (1ʳᵉ conversation)** : « Bwoaa… Pardon. Un fantôme qui bâille, c’est presque poli, ici. »
- **Variantes de jour** :
  1. « Bwoaa… Pardon. Un fantôme qui bâille, c’est presque poli, ici. »
  2. « Je traverse les murs du marché pour raccourcir les files d’attente. Enfin, pour moi. »
  3. « Les caisses fermées, c’est mon plat préféré. Imaginer ce qu’il y a dedans. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je brille un peu plus fort. C’est mon heure de gloire gazeuse. »
  2. « Ce soir, je hante le couloir des tonneaux. Le tonneau ronfleur me connaît déjà. »
- **Si on revient (répétition)** :
  1. « Encore toi… Tu sens le passage d’un habitué. Ou d’un fantôme bien élevé. »
  2. « Tu reviens pour le spectacle ? Je suis tout gaz, tout flamme. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Fantominus ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Spiritomb (spiritomb, #442) — `spiritomb`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu entends ? Ce sont mes clés qui murmurent. Elles choisissent leurs oreilles. »
- **Accueil (1ʳᵉ conversation)** : « Cent huit âmes… et une seule qui parle, ce soir. Salutations, voyageur. »
- **Variantes de jour** :
  1. « Cent huit âmes nattées ensemble… et c’est moi qui te parle. Quelle chance. »
  2. « On m’a scellé autrefois pour avoir trop parlé. Ici, parler est un commerce. »
  3. « Les fissures de ma prison laissent passer les secrets. Et les ragots. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes âmes chantent. Le chœur est faux, mais solennel. »
  2. « Ce soir, une âme de plus voudrait sortir. Elle attend sa chance. Comme tout le monde. »
- **Si on revient (répétition)** :
  1. « Te revoilà. Mes cent huit âmes débattent pour savoir si tu reviendras encore. »
  2. « Tu collectes les murmures ? Prends-en deux, le troisième est à moi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Spiritomb ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Smogogo (weezing, #110) — `weezing`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « La tête de gauche dit bonjour. Celle de droite dit… aussi bonjour. Miracle. »
- **Accueil (1ʳᵉ conversation)** : « Bwo-koff ! Deux têtes, deux avis, un seul marché. Bienvenue chez Smogogo. »
- **Variantes de jour** :
  1. « Bwo-koff ! Deux têtes, deux avis, un seul marché. »
  2. « Ma fumée chasse les curieux et attire les acheteurs. Talent naturel. »
  3. « Koffing est mon cousin. Il tousse moins, mais il rêve plus fort. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, nos deux têtes fredonnent en canon. Les caisses applaudissent en dedans. »
  2. « Ce soir, je parfume le couloir. Personne ne saura ce qui se prépare. »
- **Si on revient (répétition)** :
  1. « Encore toi ! La tête de gauche t’avait prédit. Celle de droite aussi. »
  2. « Tu reviens dans notre fumée ? Elle te garde au chaud. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Smogogo ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Nosferapti (zubat, #41) — `zubat`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Chuu… ! Pardon. Je teste mes cris. Les caisses adorent les avertissements sonores. »
- **Accueil (1ʳᵉ conversation)** : « Attention, plafond bas et oreilles grandes : je t’ai entendu arriver avant de te voir. »
- **Variantes de jour** :
  1. « Je dors le jour, accroché au plafond. La nuit, je deviens… enfin, moi. »
  2. « Mes oreilles comptent les pas : clients, gardes, et Cradopaud qui change de serrure. »
  3. « Un plafond, c’est un salon pour qui sait s’y accrocher. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « À la tombée de la nuit, je décroche et je patrouille. C’est mon marché à moi aussi. »
  2. « Ce soir, je guide les égarés vers les bonnes caisses. Moyennant… rien. Amour du guidage. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Tes pas ont une odeur sonore reconnaissable. »
  2. « Tu reviens sous mon plafond ? Je t’y attendais, accroché. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Nosferapti ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Moufflair (skuntank, #435) — `skuntank`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Tu tiens bon ? Beaucoup abandonnent au premier jet. Tu es en acier. »
- **Accueil (1ʳᵉ conversation)** : « Approche… non, reste là. Mon parfum annonce mon arrivée avant mes pattes. »
- **Variantes de jour** :
  1. « Approche… non, reste là. Mon parfum annonce mon arrivée avant mes pattes. »
  2. « Je garde l’entrée des odeurs disputées. Personne ne conteste deux fois. »
  3. « Le marché sent le soufre ? C’est moi. Et le mystère, c’est moi aussi. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon parfum devient un chemin. Suivez-le, chuchote-t-il. Suivez-le. »
  2. « Ce soir, je parfume la sortie. Les indésirables partent sans se retourner. »
- **Si on revient (répétition)** :
  1. « Encore toi… et tu respires encore. Quel courage, quelle fidélité. »
  2. « Tu reviens humer les secrets ? Le nez fin, toi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Moufflair ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Téraclope (dusclops, #356) — `dusclops`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Hmm. Ton ombre a deux secondes d’avance sur toi. La mienne aussi. On s’entendra bien. »
- **Accueil (1ʳᵉ conversation)** : « Mon corps est vide et mon œil unique voit tout. Surtout ce que tu caches. »
- **Variantes de jour** :
  1. « Mon corps est vide et mon œil unique voit tout. Surtout ce que tu caches. »
  2. « Je stocke les secrets comme d’autres stockent les gemmes. Au fond, sans bruit. »
  3. « Si la caisse de Corboss bouge encore, je saurai pourquoi. Je sais déjà. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon œil brille dans le vide de mon torse. Phare des égarés. »
  2. « Ce soir, je garde la porte des absents. Ils passent toujours par là. »
- **Si on revient (répétition)** :
  1. « Encore toi. Mon œil ne fatigue jamais, mais il se lasse des mêmes questions. »
  2. « Tu reviens vers le vide ? Il a une fascination pour toi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Téraclope ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Skelénox (duskull, #355) — `duskull`

- **Cutscene 1ʳᵉ rencontre** (emote `sweating`) : « Oh ! Tu m’as vu ? Je… je m’entraînais à ne pas être vu. Encore raté. »
- **Accueil (1ʳᵉ conversation)** : « Je… je ne file personne. Je flotte juste là où les gens se sentent suivis. »
- **Variantes de jour** :
  1. « Je… je ne file personne. Je flotte juste là où les gens se sentent suivis. »
  2. « Mon crâne absorbe les sons utiles : serrures, caisses, et pas de Miaouss. »
  3. « Être petit et silencieux, c’est la meilleure des assurances ici-bas. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je deviens presque invisible. Presque. C’est frustrant, mais utile. »
  2. « Ce soir, je suis ton ombre bienveillante. Ne te retourne pas trop vite. »
- **Si on revient (répétition)** :
  1. « Encore toi… Tu me pistes ou je te piste ? Mystère des deux côtés. »
  2. « Tu reviens ? Je flottais juste là. Toujours là, en fait. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Skelénox ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Ékans (ekans, #23) — `ekans`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Le tonneau ronfle, les caisses glissent… Tout le marché est un serpent ce soir. »
- **Accueil (1ʳᵉ conversation)** : « Ssss… Bienvenue, voyageur des dessous. Ici, les affaires siklent comme les serpents : bas. »
- **Variantes de jour** :
  1. « Ssss… Bienvenue, voyageur des dessous. »
  2. « Je sens les vibrations des caisses avant les marchands. Talent de sol. »
  3. « Les serpents du marché vendent des secrets à perte. Moi, je les vends au prix fort. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je serpente entre les stands et je compte les risques. Il y en a toujours un de plus. »
  2. « Ce soir, le sol lui-même semble écouter. Alors je parle bas. Comme toi, j’espère. »
- **Si on revient (répétition)** :
  1. « Encore toi, ssss… Tu rampe mieux que tu ne le crois. »
  2. « Tu reviens vers le serpent ? Les affaires aussi rampent vers toi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Ékans ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

## Couloir de Rêverie

### Crocorible (krookodile, #553) — `Crocorible`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Le premier qui court dans le couloir, je lui croque les baskets. C’est la règle. »
- **Accueil (1ʳᵉ conversation)** : « Halte ! …Ah non, c’est toi. Le portail veille. Moi aussi. Circulation, les ptits. »
- **Variantes de jour** :
  1. « Le portail veille. Moi aussi. Circulation, les ptits. »
  2. « Je garde le couloir parce que quelqu’un doit garder les couloirs. »
  3. « Les brasiers ronflent, les gardes veillent. Tout est sous contrôle. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, le couloir chante. Je fais semblant de ne pas écouter. »
  2. « Ce soir, le portail cligne des yeux. Ne le fixe pas trop longtemps. »
- **Si on revient (répétition)** :
  1. « Encore toi ? Circulation, les ptits. Enfin… passe, passe. »
  2. « Tu repasses souvent. Le couloir commence à te connaître. »
- **Variante mission/prime (10ᵉ)** :
  1. « Halte ! …Ah non, c’est toi. Le portail veille. Moi aussi. Si c’est ton nom sur l’affiche de prime, circulation — mais plus lentement. »

### Baggaïd (scrafty, #560) — `Baggaïd`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Doucement, j’ai dit. Les pierres ici ont des oreilles. »
- **Accueil (1ʳᵉ conversation)** : « On garde le couloir. Toi, tu passes doucement. C’est tout. »
- **Variantes de jour** :
  1. « On garde le couloir. Toi, tu passes doucement. »
  2. « Mon pantalon de peau déteste la poussière des caisses. Le couloir est plus propre. »
  3. « Crocorible aboie, je grogne, le portail écoute. Équipe soudée. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, le couloir devient un théâtre. Je joue les statues. Les statues gagnent toujours. »
  2. « Si tu touches aux brasiers cette nuit, ils ronfleront plus fort que moi. »
- **Si on revient (répétition)** :
  1. « Encore toi… Doucement, toujours doucement. »
  2. « Tu repasses ? Le couloir te garde une place. De marbre. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime, hein ? Garde la capuche basse et les poches pleines. C’est tout ce que je sais faire. »

### Lanssorien (dragapult, #887) — `Lanssorien — endormi`

- **Cutscene 1ʳᵉ rencontre** (emote `sweating`) : « …Cinq minutes… sauf si c’est important… les caisses peuvent attendre… Zzz. »
- **Accueil (1ʳᵉ conversation)** : « Zzz… encore cinq minutes… le portail est à moi… Zzz… tu disais ? »
- **Variantes de jour** :
  1. « Zzz… encore cinq minutes… le portail est à moi… »
  2. « Dormir sur un couloir, c’est un art. Je suis un artiste incompris. »
  3. « Si Crocorible demande, je suis éveillé. Méga éveillé. Zzz. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je dors plus fort. C’est ma façon de veiller. »
  2. « Ne réveille pas un Lanssorien qui rêve de caisses. Il les croit siennes. »
- **Si on revient (répétition)** :
  1. « Zzz… encore toi… cinq minutes de plus… pour toi aussi… »
  2. « Tu repasses… je dors… tout est cohérent… Zzz. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Lanssorien ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Cizayox (scizor, #212) — `Cizayox`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Mes pinces gardent le couloir. Et elles ont horreur des doigts curieux. »
- **Accueil (1ʳᵉ conversation)** : « Touche pas aux brasiers. Ils ronflent, et ils mordent. »
- **Variantes de jour** :
  1. « Touche pas aux brasiers. Ils ronflent, et ils mordent. »
  2. « Je coupe le vent, les rumeurs et les raccourcis. Dans cet ordre. »
  3. « Le couloir est une frontière. Je suis la frontière avec des pinces. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes pinces brillent au feu des brasiers. Spectacle inclus, doigts exclus. »
  2. « Ce soir, la frontière ronfle en deux temps : brasiers, puis moi. »
- **Si on revient (répétition)** :
  1. « Encore toi. Les pinces se souviennent. Les doigts aussi, paraît-il. »
  2. « Tu repasses ? La frontière t’a à l’œil. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Cizayox ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Dimoret (weavile, #461) — `Dimoret`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Psst… tu as entendu le tonneau ? Non ? Viens, je te raconte tout. Contre une plume. »
- **Accueil (1ʳᵉ conversation)** : « Psst… une plume contre un secret, ça se négocie vite. »
- **Variantes de jour** :
  1. « Psst… une plume contre un secret, ça se négocie vite. »
  2. « Je vends des secrets la journée et je les rachète la nuit. Boucle complète. »
  3. « Fouinar fouille les caisses, moi je fouille les regards. Plus rentable. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Psst… la nuit, les secrets portent des chapeaux. Je les reconnais tous. »
  2. « Ce soir, une plume vaut double. Le couloir est pleine lune de secrets. »
- **Si on revient (répétition)** :
  1. « Encore toi… Une plume, un secret. On recommence ? »
  2. « Tu reviens négocier ? Le tarif secret a doublé. Pour toi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Dimoret ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Escroco (krokorok, #552) — `Escroco`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Cours pas. Je croque. C’est mon travail et ma passion. »
- **Accueil (1ʳᵉ conversation)** : « Le premier qui court dans le couloir, je lui croque les baskets. »
- **Variantes de jour** :
  1. « Le premier qui court dans le couloir, je lui croque les baskets. »
  2. « Je garde le passage avec Crocorible : lui aboie, moi je croque. Logique. »
  3. « Les baskets qui courent sentent la panique. La panique sent bon. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je croque les échos. Ils courent moins vite que les baskets. »
  2. « Ce soir, le couloir est à nous. Les coureurs, à la niche. »
- **Si on revient (répétition)** :
  1. « Encore toi ? Tu marches bien, pour un habitué du croc. »
  2. « Tu repasses ? Je garde tes baskets à l’œil. »
- **Variante mission/prime (10ᵉ)** :
  1. « Encore toi ? Si ton nom est sur une prime, je te croque les baskets deux fois plus fort. C’est la règle. »

### Escroco (second poste) (krokorok, #552) — `Escroco 2`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu connais l’autre Escroco ? Non ? Lui non plus, il paraît. Frères de poste. »
- **Accueil (1ʳᵉ conversation)** : « Moi aussi je croque les baskets. Double poste, double dentition. »
- **Variantes de jour** :
  1. « Moi aussi je croque les baskets. Double poste, double dentition. »
  2. « Le couloir a deux extrémités et deux Escroco. Mathématique parfaite. »
  3. « Si tu cours entre nous deux… tu cours deux fois plus fort. Réfléchis. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, on échange nos crocs contre des ronflements. C’est le deal. »
  2. « Ce soir, les deux postes ronflent en stéréo. Ambiance couloir garantie. »
- **Si on revient (répétition)** :
  1. « Encore toi… L’autre poste te salue. Depuis son poste. »
  2. « Tu passes de l’un à l’autre ? Le couloir adore les retours. »
- **Variante mission/prime (10ᵉ)** :
  1. « Le chef dit de te laisser passer. Moi, je dis que tes baskets méritent une petite morsure quand même. »

### Mangriff (zangoose, #335) — `Mangriff`

- **Cutscene 1ʳᵉ rencontre** (emote `sweating`) : « Attention ! …Pardon. Réflexe de couloir. Je range les griffes. »
- **Accueil (1ʳᵉ conversation)** : « Si tu sens les griffes, c’est que t’as couru trop vite. »
- **Variantes de jour** :
  1. « Si tu sens les griffes, c’est que t’as couru trop vite. »
  2. « Séviper garde une extrémité, moi l’autre. Rivalité éternelle, service continu. »
  3. « Le couloir est propre quand je passe. Les traces de panique aussi s’effacent. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes griffes dessinent des ombres sur les murs. Ne les suis pas. »
  2. « Ce soir, je compte les passages. Les coureurs paient double griffes. »
- **Si on revient (répétition)** :
  1. « Encore toi… Tu marches à la bonne vitesse, maintenant. »
  2. « Tu repasses ? Les griffes se rangent toutes seules, promis. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Mangriff ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Séviper (seviper, #336) — `Séviper`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Doucement… ma queue dessine des serpentins sur le sol. Marche dedans, doucement. »
- **Accueil (1ʳᵉ conversation)** : « On garde le couloir. Toi, tu passes doucement. »
- **Variantes de jour** :
  1. « On garde le couloir. Toi, tu passes doucement. »
  2. « Mangriff râle à l’autre bout. Moi, je glisse. Chacun son style de garde. »
  3. « Les serpents du couloir ne mordent que les raccourcis. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je me déroule lentement le long du couloir. Lentement, mais sûrement. »
  2. « Ce soir, les pierres sont fraîches et les passages, silencieux. Comme il faut. »
- **Si on revient (répétition)** :
  1. « Encore toi… Tu passes toujours aussi doucement. Bien. »
  2. « Tu repasses ? Le couloir te déroule le tapis. Littéralement. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Séviper ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

## Visiteurs — par espèce (spawnés la nuit ou placés par l'éditeur)

### Fouinette (furret, #162) — `furret`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Tu sens ? Le parfum du soir et des caisses. Mon chemin de ronde préféré. »
- **Accueil (1ʳᵉ conversation)** : « Oh ! Un visiteur ! Je passe toujours par le couloir le soir, c’est mon rituel. »
- **Variantes de jour** :
  1. « Je serpente jusqu’à Rêverie et je reviens avant la nuit. Enfin, presque. »
  2. « Les passages étroits sont mon terrain de jeu. Et mon raccourci préféré. »
  3. « Un Fouinard… pardon, Fouinar… creuse les caisses. Moi, je creuse les chemins. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je suis de passage au marché. Les caisses fermées me rendent curieuse. »
  2. « La nuit, mon long corps fait de la lumière une vague. Beau, non ? »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Tu suis le même chemin que moi, on dirait. »
  2. « Encore toi… Le couloir du soir a ses habitués. Bienvenue au club. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Fouinette ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Escroco (jeune) (sandile, #552) — `sandile`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Aïe… pardon ! Je testais ton talon. Il est officiellement croqué. »
- **Accueil (1ʳᵉ conversation)** : « Je mords les talons pour apprendre. C’est mon école, le couloir. »
- **Variantes de jour** :
  1. « Je mords les talons pour apprendre. C’est mon école, le couloir. »
  2. « Escroco mon grand frère garde le poste du sud. Moi, je garde les talons. »
  3. « Le sable du couloir sent les baskets neuves. Mon dessert préféré. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je rôde dans le couloir et je croque les ombres. Les talons aussi. »
  2. « Ce soir, je suis de passage. Mon premier marché, mes premières caisses. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Ton talon est plus dur qu’hier. Je progresse, tu progresses. »
  2. « Tu repasses devant mon poste ? Croque obligatoire, désolé. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Escroco (jeune) ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Arbok (arbok, #24) — `arbok`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Ressemblance, menace, avertissement… Mon motif change de sens selon qui regarde. »
- **Accueil (1ʳᵉ conversation)** : « Ssss… Le motif sur ma poitrine te salue. Les serpents parlent bas, mais portent loin. »
- **Variantes de jour** :
  1. « Ssss… Le motif sur ma poitrine te salue. »
  2. « Ékans glisse entre les stands ; moi, je statue le long des murs. »
  3. « Un Arbok qui se déploie, c’est une pancarte vivante : « Ici, on négocie. » »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Cette nuit, mon motif brille plus fort dans la pénombre du marché. »
  2. « Ce soir, je passe entre les caisses comme une rivière. Silencieuse, et utile. »
- **Si on revient (répétition)** :
  1. « Encore toi, ssss… Le motif te reconnaît. Rare honneur. »
  2. « Tu reviens vers le serpent roi ? Les affaires aussi rampent ici. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Arbok ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Coatox (toxicroak, #454) — `toxicroak`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Touche pas aux joues. Les sacs empoisonnés, c’est pour les grandes occasions. »
- **Accueil (1ʳᵉ conversation)** : « Yo, du calme. Mon venin ne sort que pour les serrures… et les mauvais payeurs. »
- **Variantes de jour** :
  1. « Yo, du calme. Mon venin ne sort que pour les serrures… et les mauvais payeurs. »
  2. « Cradopaud et moi, on surveille les toxines du marché. Travail d’équipe. »
  3. « Une grenouille respectable ne crie jamais. Elle gonfle. Nuance. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché pour affaires empoisonnées. Rien de personnel. »
  2. « La nuit, mon venin sent la menthe et la menace. Choisis ton parfum. »
- **Si on revient (répétition)** :
  1. « Encore toi ? Tu respires encore, donc tout se passe bien. »
  2. « Tu reviens sous les sacs empoisonnés ? Ambiance garantie. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Coatox ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Tatsugiri (tatsugiri, #978) — `tatsugiri`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Glou ! Tu as vu la bulle ? Elle dit bonjour à ta place. »
- **Accueil (1ʳᵉ conversation)** : « …Glou glou. Pardon, coutume des profondeurs. Ici, on se présente sans bulle. »
- **Variantes de jour** :
  1. « …Glou glou. Pardon, coutume des profondeurs. »
  2. « On me traite de sushi ambulant. Moi, je traite les profondeurs de maison. »
  3. « Le couloir sent l’eau de source. Rêverie n’est pas si loin, alors. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je remonte jusqu’au marché. Les caisses mouillent mes rêves. »
  2. « La nuit, je glisse sur l’humidité des pierres. Glissant, glauque, glorieux. »
- **Si on revient (répétition)** :
  1. « Glou ! Encore toi. Ma bulle te reconnaît. »
  2. « Tu repasses dans mon courant ? Reste, l’eau est bonne. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Tatsugiri ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Drapion (drapion, #452) — `drapion`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu as compté mes pinces ? Trois paires. Chacune a une opinion sur toi. »
- **Accueil (1ʳᵉ conversation)** : « Ne t’approche pas par derrière. Ma queue pique les surprises avant les clients. »
- **Variantes de jour** :
  1. « Ne t’approche pas par derrière. Ma queue pique les surprises avant les clients. »
  2. « Je taille les caisses à ma mesure : largeur soigneusement mesurée, évidemment. »
  3. « Scorvol plane, moi je creuse. Le marché a besoin des deux airs. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au ras des stands. Les ombres se rangent sur mon passage. »
  2. « La nuit, ma queue tresse des signes que seuls les scorpions déchiffrent. »
- **Si on revient (répétition)** :
  1. « Encore toi. Ma queue a déjà étalonné ton pas. »
  2. « Tu reviens sous les pinces ? Elles ont pris des notes. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Drapion ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Spectrum (haunter, #93) — `haunter`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Bouh ! …Tu sursautes bien. J’adore. Fantominus bâille, moi je triomphe. »
- **Accueil (1ʳᵉ conversation)** : « Héhéhé… Un visiteur ! Je suis la version qui rit de Fantominus. Enchanté. »
- **Variantes de jour** :
  1. « Héhéhé… Un visiteur ! Je suis la version qui rit de Fantominus. »
  2. « Je traverse les caisses pour vérifier qu’elles sont pleines. Contrôle qualité spectral. »
  3. « Ectoplasma est mon idole. Un jour, je rirai comme lui. Plus fort. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, le marché est mon terrain de rires. Les tonneaux ronflent, je ricane. »
  2. « La nuit, je passe entre les piliers en fredonnant des chansons d’Ectoplasma. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Ton sursaut est devenu un rituel. J’aime les rituels. »
  2. « Encore toi… Fantominus dort, moi je veille à ton arrivée. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Spectrum ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Feuforêve (misdreavus, #200) — `misdreavus`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Chuu… Si je touche tes peurs, elles deviennent douces. C’est un service. »
- **Accueil (1ʳᵉ conversation)** : « Tu… tu me vois ? Tant mieux. Je flotte entre les stands pour mieux entendre les secrets. »
- **Variantes de jour** :
  1. « Je flotte entre les stands pour mieux entendre les secrets. »
  2. « Mes cheveux chantent quand les caisses mentent. Écoute bien. »
  3. « Magirêve, mon évolution, garde la tour des chapeaux. Moi, je garde les couloirs. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je suis de passage au marché. Les gemmes de Ténéfix fredonnent avec moi. »
  2. « La nuit, mes mèches s’éclairent comme des veilleuses. Suis-moi, doucement. »
- **Si on revient (répétition)** :
  1. « Encore toi… Mes cheveux chantent encore plus fort en te voyant. »
  2. « Tu reviens écouter les secrets ? Ils te reconnaissent déjà. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Feuforêve ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Magirêve (mismagius, #429) — `mismagius`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Abracadabra… Non, je plaisante. Mais j’aurais pu. »
- **Accueil (1ʳᵉ conversation)** : « Bienvenue, petit rêveur. Mon chapeau de sorcière connaît toutes les nuits du marché. »
- **Variantes de jour** :
  1. « Bienvenue, petit rêveur. Mon chapeau de sorcière connaît toutes les nuits du marché. »
  2. « Je psalmodie des incantations douces. Les caisses s’ouvrent presque toutes seules. »
  3. « Feuforêve court les couloirs ; moi, je préside aux grandes nuits. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché en majesté. Les gemmes se mettent à scintiller. »
  2. « La grande nuit est mon élément. Les chapeaux s’inclinent. Les secrets aussi. »
- **Si on revient (répétition)** :
  1. « Te revoilà, petit rêveur. Le marché garde ta silhouette en mémoire. »
  2. « Encore toi… Mon chapeau te salue. Il ne salue pas tout le monde. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Magirêve ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Nosferalto (golbat, #42) — `golbat`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Chuuu ! Voilà. L’écho du couloir approuve. Les caisses tremblent, c’est bon signe. »
- **Accueil (1ʳᵉ conversation)** : « Chuu ! …Pardon pour le cri. Nosferapti s’est fait les oreilles, moi je me suis fait la voix. »
- **Variantes de jour** :
  1. « Chuu ! …Pardon pour le cri. Nosferapti s’est fait les oreilles, moi je me suis fait la voix. »
  2. « Je dors tête en bas au plafond du couloir. Le marché ronfle en dessous de moi. »
  3. « Crobat, mon évolution, vole entre les piliers comme un patron. J’apprends. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je patrouille au plafond du marché. Les caisses n’ont qu’à bien se tenir. »
  2. « La nuit venue, mon cri aigu réveille les tonneaux. Le ronfleur proteste en chantant. »
- **Si on revient (répétition)** :
  1. « Chuu ! Encore toi. Tes pas résonnent dans mon plafond. »
  2. « Tu repasses sous mes ailes ? Le couloir te garde au chaud. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Nosferalto ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Nostenfer (crobat, #169) — `crobat`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Quatre ailes, zéro bruit. Regarde bien : je suis déjà parti… et déjà revenu. »
- **Accueil (1ʳᵉ conversation)** : « Le patron du ciel nocturne descend rarement. Tu as de la chance, visiteur. »
- **Variantes de jour** :
  1. « Le patron du ciel nocturne descend rarement. Tu as de la chance, visiteur. »
  2. « Nosferapti dort, Nosferalto crie, moi… je plane. Chacun son poste dans le ciel. »
  3. « Les piliers du couloir sont mes branches. Le marché, mon arbre entier. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je survole le marché en silence. Les stands retiennent leur souffle. »
  2. « La nuit est mon bureau. Les caisses sont mes dossiers. Classés. »
- **Si on revient (répétition)** :
  1. « Te revoilà. Mon vol silencieux te reconnaît à l’odeur du pas. »
  2. « Encore toi… Le patron te laisse passer. C’est un honneur rare. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Nostenfer ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Noctunoir (dusknoir, #477) — `dusknoir`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Mon antenne capte les passages. Le tien… hésite entre deux couloirs. »
- **Accueil (1ʳᵉ conversation)** : « Je reviens d’un long voyage entre les portes. Ici, les portes ne mènent qu’à Rêverie. Reposant. »
- **Variantes de jour** :
  1. « Je reviens d’un long voyage entre les portes. Ici, les portes ne mènent qu’à Rêverie. »
  2. « Téraclope garde les secrets au fond. Moi, je les escorte jusqu’à la sortie. »
  3. « Skelénox file les clients tout doux, moi je les guide tout court. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché en manteau de nuit. Les fantômes se rangent. »
  2. « La nuit, mon antenne fait des étincelles douces. Suivez la lumière, doucement. »
- **Si on revient (répétition)** :
  1. « Encore toi. Mon antenne t’a déjà guidé hier. Le chemin te connaît. »
  2. « Tu repasses entre les portes ? Je veille à ce que tu ressortes du bon côté. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Noctunoir ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Baudrive (drifloon, #425) — `drifloon`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Hihihi ! Mon filou de filin… Si tu tires dessus, je pars en ballade. »
- **Accueil (1ʳᵉ conversation)** : « Je flotte parce que le sol est trop triste. Tu veux que je te raconte ? »
- **Variantes de jour** :
  1. « Je flotte parce que le sol est trop triste. Tu veux que je te raconte ? »
  2. « Grodrive plane plus haut que moi. Moi, je plane au ras des caisses. »
  3. « Les enfants de Rêverie me confondent avec des ballons. Je ne dément jamais. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché comme un souhait qui flotte. Ne souhaite rien de fou. »
  2. « La nuit, mon filin scintille entre les piliers. Suis-le, il connaît le chemin. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Mon filin t’a dessiné une boucle de retrouvailles. »
  2. « Encore toi… Je flotte toujours au même endroit. Par confort. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Baudrive ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Grodrive (drifblim, #426) — `drifblim`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Magnifique, non ? Le marché vu d’en haut… et Baudrive tout petit, tout fier. »
- **Accueil (1ʳᵉ conversation)** : « Je plane au-dessus des couloirs. De là-haut, les marchés ressemblent à des jouets. Magnifiques. »
- **Variantes de jour** :
  1. « Je plane au-dessus des couloirs. De là-haut, les marchés ressemblent à des jouets. »
  2. « Baudrive flotte au ras des caisses ; moi, je surveille l’ensemble. Ensemble, on couvre tout. »
  3. « Le vent du couloir me pousse doucement. Je le laisse faire. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché en pleine lune de soufre. Les brasiers me saluent. »
  2. « La nuit, mon ombre couvre les stands. Rien ne bouge sans mon accord. »
- **Si on revient (répétition)** :
  1. « Te revoilà, petit visiteur du sol. De là-haut, je te reconnais. »
  2. « Encore toi… Baudrive aussi t’a repéré. Il flotte de joie. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Grodrive ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Charmina (medicham, #308) — `medicham`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Ton chakra hésite entre deux stands. Intéressant. Lequel t’appellera ce soir ? »
- **Accueil (1ʳᵉ conversation)** : « Salutations. Je sens ton aura d’ici… elle a l’odeur des bonnes affaires prudentes. »
- **Variantes de jour** :
  1. « Salutations. Je sens ton aura d’ici… elle a l’odeur des bonnes affaires prudentes. »
  2. « Je médite entre les caisses. Les murmures du marché entrent mieux en silence. »
  3. « Une aura détendue achète mieux. Respire. Le marché fait le reste. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, ton aura brille plus fort que les gemmes de Ténéfix. Impressionnant. »
  2. « La nuit, je lis les auras comme des cartes. La tienne m’invite à rester. »
- **Si on revient (répétition)** :
  1. « Te revoilà. Ton aura a mûri entre nos deux rencontres. Bien. »
  2. « Encore toi… La méditation du marché te reconnaît. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Charmina ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Funécire (litwick, #607) — `litwick`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Miaou… je plaisante. Ma flamme danse quand les caisses sont pleines. Regarde ! »
- **Accueil (1ʳᵉ conversation)** : « Tiens-toi près de ma flamme… elle chauffe les mains et les secrets. »
- **Variantes de jour** :
  1. « Tiens-toi près de ma flamme… elle chauffe les mains et les secrets. »
  2. « Je vis près de la Tour des Cieux, mais le marché sent meilleur : soufre et beurre. »
  3. « Mélancolux veille sur les lampes mortes. Moi, je veille sur les miennes. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, ma flamme est bleue comme jamais. C’est bon signe. Ou mauvais. Les deux. »
  2. « La nuit, je guide les égarés entre les piliers. Ma lumière ne tremble jamais. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Ma flamme te salue en bleu. C’est son bonjour officiel. »
  2. « Tu reviens te chauffer ? Les secrets aussi aiment la chaleur. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Funécire ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Mélancolux (lampent, #608) — `lampent`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu sens l’odeur de cire chaude ? C’est mon parfum de deuil joyeux. »
- **Accueil (1ʳᵉ conversation)** : « …Les âmes perdues suivent ma lampe. Toi, tu suis les bonnes affaires. Chacun sa lumière. »
- **Variantes de jour** :
  1. « …Les âmes perdues suivent ma lampe. Toi, tu suis les bonnes affaires. »
  2. « Funécire brûle gaiement, Lugulabre illumine. Moi, je veille entre les deux. »
  3. « Une lampe noire au marché, c’est un phare pour les clients égarés. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, ma flamme éclaire les visages louches avec tendresse. Et précision. »
  2. « La nuit, je deviens le réverbère du marché. Les ombres achètent mieux sous ma lumière. »
- **Si on revient (répétition)** :
  1. « Encore toi… Ma lampe te reconnaît à ta silhouette de client fidèle. »
  2. « Tu repasses sous ma lumière ? Elle te va très bien. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Mélancolux ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Lugulabre (chandelure, #609) — `chandelure`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Regarde mes bras danser… Le marché entier retient son souffle. C’est normal. »
- **Accueil (1ʳᵉ conversation)** : « Approchez, approchez… Mes flammes hypnotisent, mais rassurez-vous : elles ne mordent que les secrets. »
- **Variantes de jour** :
  1. « Approchez, approchez… Mes flammes hypnotisent doucement les clients pressés. »
  2. « Funécire est la bougie, Mélancolux la lampe, moi : le lustre du marché. »
  3. « Mes quatre flammes aspirent les hésitations. Les affaires décidées restent. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché en lustre souverain. Les stands se penchent. »
  2. « La nuit, mes flammes bleues dessinent des constellations sur les piliers. »
- **Si on revient (répétition)** :
  1. « Te revoilà… Mes flammes se souviennent de ton hésitation. Elle a fondu entre-temps. »
  2. « Encore toi… Le lustre du marché te salue avec quatre flammes. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Lugulabre ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Armaldo (armaldo, #348) — `armaldo`

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Ma lame a cent millions d’années et toujours la même opinion : avance. »
- **Accueil (1ʳᵉ conversation)** : « Un fossile au marché noir ? Les lames anciennes valent de l’or. Les vivantes aussi, paraît-il. »
- **Variantes de jour** :
  1. « Un fossile au marché noir ? Les lames anciennes valent de l’or. »
  2. « Je taille les caisses comme des roches. Au marteau, au burin, au doute. »
  3. « Scorvol plane, Drapion creuse, moi je tranche. Le marché est un artisanat complet. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché en armure complète. Les ombres me saluent au garde-à-vous. »
  2. « La nuit, mes lames luisent au feu des brasiers. Le vieux métal chante doucement. »
- **Si on revient (répétition)** :
  1. « Encore toi. Ma lame t’a gravé dans la pierre des habitués. »
  2. « Tu repasses devant le fossile ? L’histoire te fait un signe de tête. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Armaldo ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Branette (banette, #353) — `banette`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Tu as vu mes fermetures éclairs ? Chacune pend un secret. Tires-en une, si tu oses. »
- **Accueil (1ʳᵉ conversation)** : « Ma bouche cousue garde les secrets… jusqu’à ce qu’elle décide de les coudre ailleurs. »
- **Variantes de jour** :
  1. « Ma bouche cousue garde les secrets… jusqu’à ce qu’elle décide de les coudre ailleurs. »
  2. « On m’a jetée comme une poupée. Ici, on me collectionne. Progrès. »
  3. « Mes fermetures grincent quand les clients mentent. Écoute bien. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché en robe de nuit déchirée. Les aiguilles m’accompagnent. »
  2. « La nuit, mes fils scintillent entre les piliers. Suis-les… ou pas. »
- **Si on revient (répétition)** :
  1. « Encore toi… Ma bouche cousue te reconnaît à ta démarche de curieux. »
  2. « Tu reviens vers la poupée ? Elle t’a cous un petit mot. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Branette ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Miasmax (garbodor, #569) — `garbodor`

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Regarde mes bras-jouets ! Un bras fait l’ascenseur, l’autre fait la boutique. »
- **Accueil (1ʳᵉ conversation)** : « Bwaaa… Bienvenue au sommet de la décharge ! Ici, les déchets sont des trésors en attente. »
- **Variantes de jour** :
  1. « Bwaaa… Bienvenue au sommet de la décharge ! Ici, les déchets sont des trésors en attente. »
  2. « Turbine trie mes restes. Moi, je trie les occasions. Travail de famille. »
  3. « Ce que le marché jette le jour, je le vends la nuit. Sans casse, sans vergogne. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je passe au marché en pleine odeur de gloire. Les caisses applaudissent du dedans. »
  2. « La nuit, mes tuyaux sifflent des airs de décharge. Les tonneaux ronflent en chœur. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Ma décharge te réserve toujours un trésor. »
  2. « Tu repasses au sommet ? Turbine t’a gardé une trouvaille. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Miasmax ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

### Turbine (trubbish, #570) — `trubbish`

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Regarde ! J’ai trouvé une clé dans une pomme de pin ! Non… dans une caisse. Presque pareil ! »
- **Accueil (1ʳᵉ conversation)** : « Coucou ! Je trie les affaires du marché. Les bonnes affaires vont à Miasmax, les rigolotes restent pour moi ! »
- **Variantes de jour** :
  1. « Coucou ! Je trie les affaires du marché. Les rigolotes restent pour moi ! »
  2. « Miasmax garde les trésors, moi je garde les blagues. Équilibre familial. »
  3. « Les caisses du marché sentent le soufre et la confiture. Mon régime idéal. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir, je suis de passage au marché avec Miasmax. On trie, on rigole, on recommence. »
  2. « La nuit, je brille presque dans le noir. Presque. Le soufre est mon meilleur ami. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! J’ai gardé une affaire rigolote pour toi. La voici : tu es revenu ! »
  2. « Encore toi… Ma trouvaille du jour t’attendait. Une pomme de pin. Presque. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une mission ou une prime qui me vise, Turbine ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi. »

