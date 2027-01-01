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
- **Lignes de contexte** (façon topics de référence) : certains PNJ réagissent
  à ce que tu as déjà fait — parlé à un rival 3 fois, surpris leur dispute…
  C'est l'« interruption » : la conversation d'avant te reconnaît.
- **Le partenaire commente la nuit** à l'arrivée (une fois par nuit), et
  un **promeneur** traverse la salle en boucle chaque nuit.
- Marchands (Ectoplasma, Corboss, Mimiqui) : la boutique s'ouvre d'abord ;
  ces dialogues sont l'accueil/lignes de repli variés autour de la boutique.

## Rotation des nuits (visiteurs spawnés à l'entrée du marché)

Nuit = JourneeVille % 7 + 1. Chaque nuit, ces Pokémon « passent par là » :

- **Nuit 1** : Benne (`garbodor`), Bidon (`trubbish`), Loulou (`drifloon`)
- **Nuit 2** : Boo (`haunter`), Luna (`misdreavus`), Vlad (`golbat`)
- **Nuit 3** : Serena (`medicham`), Luli (`litwick`), Vic (`drapion`), Turbo (`crobat`)
- **Nuit 4** : Lux (`lampent`), Falbala (`banette`), Sssara (`arbok`)
- **Nuit 5** : Candela (`chandelure`), Roland (`armaldo`), Nox (`dusknoir`)
- **Nuit 6** : Presto (`mismagius`), Baudoin (`drifblim`), Gontran (`toxicroak`)
- **Nuit 7** : Fifi (`furret`), Dino (`sandile`), Nori (`tatsugiri`)

## Disposition des nuits — qui est là chaque nuit

La salle ne se présente jamais deux fois pareille : chaque nuit,
3 Pokémon placés sont absents (ils reviennent les nuits suivantes),
les visiteurs de la nuit prennent les places libres ou l'entrée sud,
et deux paires ont échangé leurs places pour la nuit (placement direct à l'ouverture, aucun déplacement à travers la salle).
Les marchands (Ectoplasma, Corboss, Mimiqui) sont toujours là.

- **Nuit 1** — absents : litwick, Cradopaud, zubat. Visiteurs : Benne (`garbodor`) en (243,154) — litwick; Bidon (`trubbish`) en (285,202) — Cradopaud; Loulou (`drifloon`) en (264,376) — entrée sud. Échanges : Roublenard ↔ Falbala; Moufflair ↔ Scorvol. Promeneur : Spiritomb.
- **Nuit 2** — absents : Roublenard, Scorvol, skuntank. Visiteurs : Boo (`haunter`) en (393,181) — Roublenard; Luna (`misdreavus`) en (439,215) — Scorvol; Vlad (`golbat`) en (264,376) — entrée sud. Échanges : Cradopaud ↔ Roland; Serena ↔ Tenefix. Promeneur : Farfuret.
- **Nuit 3** — absents : Gloupti, banette, dusclops. Visiteurs : Serena (`medicham`) en (218,217) — Gloupti; Luli (`litwick`) en (536,255) — banette; Vic (`drapion`) en (264,376) — entrée sud; Turbo (`crobat`) en (408,376) — entrée sud. Échanges : Farfuret ↔ Serena; Ékans ↔ Moufflair. Promeneur : Roland.
- **Nuit 4** — absents : Miaouss, zubat, duskull. Visiteurs : Lux (`lampent`) en (371,226) — Miaouss; Falbala (`banette`) en (152,260) — zubat; Sssara (`arbok`) en (264,376) — entrée sud. Échanges : Roland ↔ Ékans; Luli ↔ Serena. Promeneur : Serena.
- **Nuit 5** — absents : Farfuret, skuntank, ekans. Visiteurs : Candela (`chandelure`) en (259,232) — Farfuret; Roland (`armaldo`) en (124,255) — skuntank; Nox (`dusknoir`) en (264,376) — entrée sud. Échanges : Téraclope ↔ Luli; Spiritomb ↔ Smogo. Promeneur : Fantominus.
- **Nuit 6** — absents : Tenefix, dusclops, gastly. Visiteurs : Presto (`mismagius`) en (408,259) — Tenefix; Baudoin (`drifblim`) en (514,278) — dusclops; Gontran (`toxicroak`) en (264,376) — entrée sud. Échanges : Ékans ↔ Gloupti; Scorvol ↔ Roublenard. Promeneur : Gloupti.
- **Nuit 7** — absents : armaldo, duskull, Cornebre. Visiteurs : Fifi (`furret`) en (558,252) — armaldo; Dino (`sandile`) en (232,306) — duskull; Nori (`tatsugiri`) en (264,376) — entrée sud. Échanges : Luli ↔ Scorvol; Tenefix ↔ Cradopaud. Promeneur : Farfuret.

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
  - **Moufflair** (`question`) : « Cousin ?! Mon odeur, c’est un métier. Ta fumée, c’est juste de la toux. Nuance ! »
  - **Smogo** (`happy`) : « Alors partageons le couloir d’air : toi au sol, moi au plafond. Marché ? »
  - **Moufflair** (`happy`) : « Marché. Mais si je tousse, tu baisses d’un cran de soufre. »
  - **Smogo** (`happy`) : « Cran de soufre accepté ! Bwoum ! Marché conclu ! »
- **Version 2** (nuits paires) :
  - **Smogo** (`exclaim`) : « Bwo-koff ! Tu as empoisonné MON nuage, Moufflair ! »
  - **Moufflair** (`exclaim`) : « Ton nuage empoisonne mes narines depuis ce matin ! »
  - **Smogo** (`question`) : « Échangeons : une bouffée de fumée contre un jet d’odeur, à tour de rôle ? »
  - **Moufflair** (`sweating`) : « …À tour de rôle. Mais lentement. Je ne veux pas finir en sauce. »
  - **Smogo** (`happy`) : « Sauce évitée. Bwoum… on signe en fumée. »

### Falbala ↔ Roland — `banette_armaldo` (environ 547,253)

- **Version 1** (nuits impaires) :
  - **Falbala** (`question`) : « Tu achètes des secrets cousus, fossile ? Ils datent de… presque hier. »
  - **Roland** (`happy`) : « Un fossile ne ment pas sur l’âge. Tes secrets, par contre, sentent la nouveauté. »
  - **Falbala** (`happy`) : « Nouveauté cousue main, garantie grinçante. Parfait pour effrayer les clients. »
  - **Roland** (`happy`) : « Ma lame coupe les prix, tes fils cousent les bouches. Équipe ! »
  - **Falbala** (`happy`) : « Scellé ! Je te couds une étiquette « pièce rare »… métaphoriquement. »
- **Version 2** (nuits paires) :
  - **Roland** (`exclaim`) : « Branette ! Tu as cousu ma lame dans ta robe ! »
  - **Falbala** (`sweating`) : « C’est un accessoire ! Les clientes adorent les accessoires tranchants. »
  - **Roland** (`question`) : « Rends la lame, chiffon ! Les fossiles sont pas des broches ! »
  - **Falbala** (`happy`) : « Tiens. …Un fil restera scotché. C’est souvenir, souvenir. »
  - **Roland** (`sweating`) : « Un souvenir qui pique mes écailles. Marché de dupes. »

### Téraclope ↔ Ékans — `dusclops_ekans` (environ 517,293)

- **Version 1** (nuits impaires) :
  - **Téraclope** (`question`) : « Ton sifflement couvre mes pas, serpent. Et mes secrets ont besoin de silence. »
  - **Ékans** (`happy`) : « Ssss... siffler bas, c’est mon travail. Regarder partout, c’est le tien, l’œil vide ! »
  - **Téraclope** (`happy`) : « Alors siffle bas, je regarderai haut. Le couloir sera gardé des deux côtés. »
  - **Ékans** (`happy`) : « Des deux côtés, ssss… Marché conclu, œil unique. »
- **Version 2** (nuits paires) :
  - **Ékans** (`exclaim`) : « Encore ton œil braqué sur moi, Téraclope ! »
  - **Téraclope** (`question`) : « Mon œil est braqué sur tout. Toi compris. Surtout toi, ce soir. »
  - **Ékans** (`sweating`) : « Ssss… Je sentais bien qu’on me fliquait depuis le pilier. »
  - **Téraclope** (`happy`) : « …Bien. Tu es doué pour sentir les regards. Utile, au marché. »
  - **Ékans** (`happy`) : « Flatteur. Continue de garder, je continue de siffler bas. »

### Candela ↔ Skelénox — `chandelure_duskull` (environ 229,286)

- **Version 1** (nuits impaires) :
  - **Candela** (`happy`) : « Petit Skelénox, tu suis ma flamme depuis le pilier. Elle te plaît ? »
  - **Skelénox** (`question`) : « Je… je ne la suis pas. Je passe juste là où la lumière est. Tout le temps. »
  - **Candela** (`happy`) : « Alors passe près de moi souvent. Les lustres aiment la compagnie discrète. »
  - **Skelénox** (`happy`) : « Je… je peux rester dans ton ombre ? Elle est chaude, ton ombre. »
  - **Candela** (`happy`) : « Reste. Mais ne souffle jamais sur mes bougies. Jamais, hein. »
- **Version 2** (nuits paires) :
  - **Skelénox** (`exclaim`) : « Ta flamme m’a presque brûlé le crâne, Lugulabre ! »
  - **Candela** (`sweating`) : « Presque seulement ! Mon feu est poli, il ne brûle que les hésitations. »
  - **Skelénox** (`question`) : « Mon crâne hésitait, alors. Désolé pour l’hésitation. »
  - **Candela** (`happy`) : « Excuses acceptées. Garde tes distances, petit fantôme. Et ta belle ombre. »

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
  - **Cornebre** (`happy`) : « Parano, serrure, caisse... Moi je note tout, je récite tout ! »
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
  - **Roublenard** (`happy`) : « Miaouss ! Mon plan du passage secret contre ta belle écoute. Marché ? »
  - **Miaouss** (`exclaim`) : « Ma clé ne tourne pas, ton plan ne mène nulle part ! Belle paire d’affaires ! »
  - **Roublenard** (`question`) : « Le plan mène à [color=#F8C060]Rêverie Town[color] par la galerie de gauche. Mimiqui l’a confirmé. »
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
  - **Tenefix** (`happy`) : « Parce que la suite, c’est une gemme. Et elle doit être dans TA poche ! »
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
  - **Cradopaud** (`happy`) : « Les honnêtes clients toquent. Toi, tu forces. Nuance, Miaouss. »
  - **Miaouss** (`sweating`) : « …Je toquerai. Mais la finition de cette clé… elle crie justice. »
- **Version 2** (nuits paires) :
  - **Cradopaud** (`happy`) : « Miaouss. J’ai graissé la serrure. UNE goutte. Pour jeudi. »
  - **Miaouss** (`exclaim`) : « Jeudi ?! Ma clé trépigne depuis des lunes ! »
  - **Cradopaud** (`question`) : « Jeudi, la serrure chantera. D’ici là, la finition fera le spectacle. »
  - **Miaouss** (`happy`) : « …La finition, oui. Elle est magnifique. Tant pis pour jeudi. »
  - **Cradopaud** (`happy`) : « Tant pis pour jeudi. La serrure chantera jeudi. Le marché adore attendre. »

### Corboss ↔ Roublenard — `corboss_roublenard` (environ 360,158)

- **Version 1** (nuits impaires) :
  - **Roublenard** (`happy`) : « Patron ! Un client pour la gemme… enfin, pour VOTRE gemme. Je la revends, promis. »
  - **Corboss** (`question`) : « Tu revends, tu revends… Roublenard, le marché sait compter. »
  - **Roublenard** (`sweating`) : « Je compte double, patron ! Un pour vous... et un pour ma poche. ...Je plaisante ! »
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
  - **Crocorible** (`question`) : « Escroco ! On croque APRÈS l’avertissement. C’est la règle n°1 ! »
  - **Escroco** (`sweating`) : « L’avertissement... je l’ai croqué aussi, chef. Par accident ! »
  - **Crocorible** (`happy`) : « Par accident... Bon. Circulation, les ptits ! Et toi : position ! »
  - **Escroco** (`happy`) : « Position ! Je croquerai dans l’ordre, chef ! Promis... presque ! »
- **Version 2** (nuits paires) :
  - **Crocorible** (`exclaim`) : « Escroco ! Ce couloir sent la panique... et les baskets neuves ! »
  - **Escroco** (`happy`) : « C’est moi, chef ! Je m’entraîne à croquer les échos du soir ! »
  - **Crocorible** (`question`) : « Les échos portent pas de baskets, Escroco. »
  - **Escroco** (`happy`) : « Alors ils sont tranquilles ! Les ptits, eux... je les surveille ! »
  - **Crocorible** (`happy`) : « Surveille bien. L’équipe veille aussi. ...Moi, je veux dire. L’équipe, c’est nous. »

### Baggaïd ↔ Dimoret — `couloir_baggaid_dimoret` (environ 104,272)

- **Version 1** (nuits impaires) :
  - **Baggaïd** (`question`) : « Dimoret. Ton secret du tonneau... il ronfle encore ? »
  - **Dimoret** (`happy`) : « Psst... une plume contre la réponse, Baggaïd. Marché de couloir ? »
  - **Baggaïd** (`sweating`) : « Une plume ? Mon pantalon déteste les plumes. Il tombe déjà tout seul. »
  - **Dimoret** (`happy`) : « Alors écoute gratuit : le tonneau ronfle en si bémol. Terrible. »
  - **Baggaïd** (`question`) : « Si bémol... noté. Le couloir est prévenu. »
- **Version 2** (nuits paires) :
  - **Dimoret** (`exclaim`) : « Baggaïd ! Ton pantalon a encore glissé dans le couloir ! »
  - **Baggaïd** (`sweating`) : « Chuuut ! C’est le vent, j’ai dit. Le vent des profondeurs. »
  - **Dimoret** (`happy`) : « Le vent des profondeurs... avec des jambes dedans ? »
  - **Baggaïd** (`question`) : « Exactement. Et il avance très bien, ce vent. »
  - **Dimoret** (`happy`) : « Je remonte mon vent... euh, mon pantalon ! Il tient, promis ! »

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

- Groupe (par proximité) : Roland, Falbala, Téraclope, Ékans
- Zone d'écoute : centre (576,230), rayon 115 px

- **Version 1** (nuit impaire) :
  - Roland (happy) : « La quête de livraisons nocturnes est libre. Trois caisses, un couloir, zéro question. »
  - Falbala (question) : « Zéro question, c'est ton genre de quête. Qu'est-ce qu'il y a DANS les caisses, Roland ? »
  - Téraclope (sweating) : « Rien qu'on doit savoir. C'est ça, le règlement du marché. »
  - Ékans (exclaim) : « Le règlement dit aussi : qui livre vite est payé double. Je pars à la tombée de la nuit. »
  - Roland (happy) : « Alors on se partage ? Toi tu portes, Ékans, nous on garde les caisses. »
  - Téraclope (question) : « Garder les caisses… et les ouvrir, pendant que j'y suis ? »
  - Falbala (happy) : « On ouvre. Enfin — on vérifie le contenu. Pour la sécurité du client. »
- **Version 2** (nuit paire) :
  - Roland (question) : « Quelqu'un a lu la nouvelle affiche ? « Ne pas nourrir les gardiens »… elle est pour qui, celle-là ? »
  - Falbala (exclaim) : « Pour nos amis du portail, évidemment. Ils ont l'air affamés, ces derniers temps. »
  - Téraclope (sweating) : « Moi je nourris personne. Je paye, je pars, je reviens riche. C'est mon programme. »
  - Ékans (happy) : « Programme approuvé. Et si quelqu'un demande, on n'a jamais parlé de rien du tout. »
  - Roland (happy) : « Parfait. On est d'accord : rien à vendre, rien à dire, tout à oublier. »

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

- **Prénom** : `Morgane` (couleur `#705746`)

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Chut ! La caisse de Corboss a bougé toute seule. Je te jure ! Enfin... je crois. »
- **Accueil (1ʳᵉ conversation)** : « Psst ! Moi, c’est [color=#705746]Morgane[color]... Approche-toi... plus près ! Tu as l’air de quelqu’un qui cherche un passage secret, toi. »
- **Variantes de jour** :
  1. « Je guette les caisses. Elles bougent quand personne regarde. »
  2. « Si un tonneau ronfle, c’est qu’il y a un secret dedans. Normal. »
  3. « Les clients pressés ? Je les laisse courir. Les secrets n’aiment pas courir. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les caisses chuchotent. Écoute... tu entends ? »
  2. « Je dors une patte ouverte. Au cas où une caisse s’enfuit. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Tu collectionnes les secrets, ou quoi ? »
  2. « Chut... les caisses écoutent. Elles racontent tout après. »
- **Variante mission/prime (10ᵉ)** :
  1. « Psst... une prime qui te vise ? Chuuut. Ça se discute entre caisses, loin des oreilles qui traînent. »

### Gloupti (gulpin, #316) — `Gloupti`

- **Prénom** : `Gaston` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Mmm... ça sent la pomme, le métal... et un truc bizarre. Miam quand même. »
- **Accueil (1ʳᵉ conversation)** : « Bonjour bonjour ! Moi, c’est [color=#A33EA1]Gaston[color] ! Tu veux goûter la caisse... ou juste la sentir, comme moi ? Miam. »
- **Variantes de jour** :
  1. « Je goûte les pommes une par une. Pour la science. Enfin, pour miam. »
  2. « Cette caisse sent le pied. Celle-là sent super bon. Mystère. »
  3. « Pas touche à mes miettes. Une miette, c’est un petit bout de bonheur. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, tout sent deux fois plus fort. C’est fatigant... et miam. »
  2. « Moi je gonfle quand c’est la nuit. Ou quand c’est l’heure de manger. Pareil. »
- **Si on revient (répétition)** :
  1. « Re-bonjour ! J’ai déjà goûté trois caisses. Une quatrième ? »
  2. « Tu sens bon, toi. Comme une pomme propre. Miam. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime ? Si c’est pour une caisse de pommes, j’enquête ! Pour goûter. Miam... enfin, pour la science. »

### Farfuret (sneasel, #215) — `Farfuret`

- **Prénom** : `Félix` (couleur `#705746`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Quoi ? Non, je surveille PAS la serrure. C’est elle qui me surveille. Vite, nettoie les miettes ! »
- **Accueil (1ʳᵉ conversation)** : « Attention où tu marches ! Moi, c’est [color=#705746]Félix[color] ! Le premier qui ouvre une caisse... nettoie tout derrière ! »
- **Variantes de jour** :
  1. « Je nettoie, je range, je brosse. Le marché doit briller, point. »
  2. « Si Corboss passe, dis que je nettoyais. Comme toujours. Vite. »
  3. « Les caisses sont pleines de poussière. De la poussière SUSPECTE. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je compte les caisses. Si le compte baisse... je cours ! »
  2. « Nettoyer la nuit, c’est mieux. Personne pour marcher dans le propre. »
- **Si on revient (répétition)** :
  1. « Encore toi ? Range tes pieds, range tes affaires, range tout ! Vite ! »
  2. « Tu tournes en rond. Les caisses aussi tournent. Coïncidence ? Non. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime ? Vite, nettoie tes traces, range ton sac, et pars avant que je compte tes miettes ! »

### Roublenard (thievul, #828) — `Roublenard`

- **Prénom** : `Robin` (couleur `#705746`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Héhé... une gemme contre le plan du passage secret. Marché conclu ? ...Je rigole. Peut-être. »
- **Accueil (1ʳᵉ conversation)** : « Ah ! Un client ! Moi, c’est [color=#705746]Robin[color]. Ou un rival déguisé en client ? Montre-moi ta bourse, on va voir. »
- **Variantes de jour** :
  1. « Chez moi, tout s’échange. Même les secrets. Surtout les secrets. »
  2. « Cette gemme brille trop. Je la garde. Non, je la vends. Oui, je la garde. »
  3. « Un plan, c’est comme une clé : ça ne sert à rien chez les autres. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les plans se lisent mieux. Et les poches aussi. »
  2. « Psst... le plan s’arrête au milieu du lac. C’est fait exprès. Crois-moi. »
- **Si on revient (répétition)** :
  1. « Revoilà le client ! Ou le rival ! Petit doute... mais bienvenue quand même. »
  2. « Encore toi ? Ma bourse se souvient de toi. Elle tousse, là. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime contre toi ? Marché conclu : je te vends le plan pour... t’enfuir. ...Je plaisante. Enfin, presque. »

### Scorvol (gliscor, #472) — `Scorvol`

- **Prénom** : `Gustave` (couleur `#E2BF65`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Pourquoi son plan s’arrête au milieu du lac, hein ? Dis... pourquoi ? »
- **Accueil (1ʳᵉ conversation)** : « Ne regarde pas en bas... Moi, c’est [color=#E2BF65]Gustave[color]. Regarde en haut. Les bonnes affaires volent bas, mais lentement. »
- **Variantes de jour** :
  1. « Le plan rétrécit à chaque nuit. Bientôt il tiendra sur une plume. »
  2. « Là-haut, le vent sait des choses. Je lui demande doucement. »
  3. « Ma queue garde le plan. Elle ne sait pas lire. Mais elle garde bien. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, le lac dort. Mon plan aussi. Réveille-les à l’aube. »
  2. « Un plan incomplet, c’est comme une aile sans vent. Ça flotte mal. »
- **Si on revient (répétition)** :
  1. « Encore toi... Tu as vu le milieu du plan ? Il est toujours au milieu. »
  2. « Lentement... doucement... les affaires aussi, quand elles sont vraies. »
- **Variante mission/prime (10ᵉ)** :
  1. « Si la prime parle d’un lac... mon plan s’arrête au milieu. Comme toujours. Lentement, mais sûrement. »

### Tenefix (sableye, #302) — `Tenefix`

- **Prénom** : `Gemma` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Héhéhé ! Et pourquoi ma gemme est déjà dans TA poche ? ...Je plaisante. Ou pas. »
- **Accueil (1ʳᵉ conversation)** : « Héhé ! Moi, c’est [color=#735797]Gemma[color] ! Bienvenue chez les joyaux ! Attention à ta poche... et à tes cheveux. Et à tout. »
- **Variantes de jour** :
  1. « Je cache des gemmes partout. Même ici. Même là. Oui, même là. »
  2. « Une gemme brillante, ça rend tout le monde gentil. Surtout moi. »
  3. « Tu as compté tes poches ? Non ? Bien. Héhé. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes gemmes brillent toutes seules. Pratique pour retrouver les poches. »
  2. « Héhé... la nuit, les ombres volent mieux que les caisses. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Ta poche me manquait. Elle brille toujours autant ? »
  2. « Encore toi ! Je t’ai mis un caillou dans la poche hier. Cadeau, hein. »
- **Variante mission/prime (10ᵉ)** :
  1. « Héhé ! Une prime sur toi ? Ma gemme est déjà dans ta poche, alors. Juste... remets-la. »

### Ectoplasma (gengar, #94) — `Ectoplasma`

- **Prénom** : `Mortimer` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Héhé... tu sens ça ? L’odeur d’un premier acheteur tout frais ! Miam... non, je rigole. »
- **Accueil (1ʳᵉ conversation)** : « Bienvenue ! Bienvenue ! Moi, c’est [color=#735797]Mortimer[color] ! Ici on achète dans le noir, et on rigole aussi. Bouh ! ...Pardon. »
- **Variantes de jour** :
  1. « Bouh ! ...Tu as sauté ! Encore ! Encore ! »
  2. « Moi je vends des Cristaux Z. Et des frayeurs gratuites. Le prix est pareil : zéro. »
  3. « Traverser les murs, c’est mon raccourci préféré. Et mon sport. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je suis deux fois plus rigolard. C’est scientifique. Plus ou moins. »
  2. « Le noir et moi, on est copains. Il me prête son noir, je lui prête mes rires. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Bouh ! ...Tu t’habitues. C’est triste. Et drôle. »
  2. « Re-bouh ! Un jour tu ne sursauteras plus. Ce jour-là, je serai triste. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime sur toi ? Bouh ! ...Pardon, réflexe. Cours vite, achète une CT, et fais semblant de rien. »

### Corboss (honchkrow, #430) — `Corboss`

- **Prénom** : `Victor` (couleur `#705746`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Hmm. Un nouveau bec dans mon marché. ...Présente-toi proprement. »
- **Accueil (1ʳᵉ conversation)** : « Ici, on ne demande pas d’où viennent les caisses. Moi, c’est [color=#705746]Victor[color]. On les ouvre. Point. »
- **Variantes de jour** :
  1. « Les Méga-Gemmes ne se paient qu’en Black Tickets. Pas de monnaie, pas de gemme. »
  2. « Une caisse fermée, c’est un secret bien gardé. Garde-le. »
  3. « Je vends les bonnes gemmes. Aux bonnes personnes. Toi... on verra. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon marché dort une patte ouverte. Comme moi. »
  2. « Les rares brillent plus fort la nuit. C’est pour ça que je les garde près de moi. »
- **Si on revient (répétition)** :
  1. « Encore toi. Tes poches sont pleines, cette fois ? »
  2. « Tu reviens souvent. Les clients sérieux reviennent souvent. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime qui te vise ? Remporte-la proprement... et reviens me voir. Les Méga-Gemmes attendent les clients sérieux. »

### Mimiqui (mimikyu, #778) — `Mimiqui`

- **Prénom** : `Mimi` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu... tu me vois bien ? Le déguisement tient ? Ne réponds pas trop vite... »
- **Accueil (1ʳᵉ conversation)** : « Psst... moi, c’est [color=#735797]Mimi[color]... la galerie de gauche mène à [color=#F8C060]Rêverie Town[color]. Je n’ai rien dit. Tu n’as rien entendu. »
- **Variantes de jour** :
  1. « Les caisses mystères ? Je les garde au chaud. Sous mon déguisement. Chut. »
  2. « Si la boîte scellée bouge... c’est elle qui veut s’ouvrir. Pas moi. ...Bon, un peu moi. »
  3. « Je me cache derrière les stands. Les stands sont mes copains. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon déguisement pleure tout seul. C’est la poussière. Je crois. »
  2. « Dans le noir, on me voit encore mieux. C’est bizarre, hein ? »
- **Si on revient (répétition)** :
  1. « Encore toi ! ...Pardon d’avoir sursauté. Mon déguisement a sursauté aussi. »
  2. « Re-bonjour... Tu restes un peu ? Les caisses aiment les visites. Moi aussi. »
- **Variante mission/prime (10ᵉ)** :
  1. « T’as une prime sur la tête... de quelqu’un d’autre ? Les caisses, ça se mérite. Psst, même les boîtes scellées. »

### Cornebre (guet) (murkrow, #198) — `CornebreGuet`

- **Prénom** : `Gwen` (couleur `#705746`)

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « LE TONNEAU RONFLE ! Les tonneaux ne ronflent PAS ! Quelque chose se trame ! »
- **Accueil (1ʳᵉ conversation)** : « Tu vois le tonneau, là ? Moi, c’est [color=#705746]Gwen[color]. Ce matin il était vide. Maintenant il ronfle. Normal ? NON. »
- **Variantes de jour** :
  1. « Je surveille le tonneau. Il dort mieux que moi. Injuste. »
  2. « Si le tonneau bouge, je cours. Si je cours, tu cours. C’est la règle. »
  3. « Un tonneau qui ronfle... c’est un secret qui dort. Chuuut. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, le tonneau ronfle plus fort. Il fait des rêves de caisses. »
  2. « Je guette toute la nuit. Le tonneau, lui, il guette en dormant. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Le tonneau te connaît déjà. Il ronfle pour toi, je crois. »
  2. « Tu reviens voir le tonneau ? Tout le monde revient voir le tonneau. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime sur toi ? Vite, cache-toi derrière le tonneau ! Il ronfle, mais il couvre bien. »

### Fouinar (weavile, #461) — `Fouinar`

- **Prénom** : `Paulin` (couleur `#705746`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu as senti ? Non ? Alors fouille du regard. Doucement. Avec le nez. »
- **Accueil (1ʳᵉ conversation)** : « Chut ! Moi, c’est [color=#705746]Paulin[color]... Je cherche la caisse qui sent la Baie Oran... pas celle qui sent les pieds. »
- **Variantes de jour** :
  1. « Mon nez sait tout. Il sent les pommes, les clés, les menteurs. »
  2. « La caisse de droite sent le pied. Celle de gauche sent le secret. Choisis bien. »
  3. « Je fouine partout. C’est mon travail. Et mon sport. Et ma passion. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon nez double de puissance. Ne me demandez pas pourquoi. »
  2. « Snif snif... cette nuit sent la Baie Oran. Je la tiens, presque. »
- **Si on revient (répétition)** :
  1. « Snif... te revoilà ! Tu sens la même chose qu’hier. Bien. »
  2. « Encore toi ! Mon nez te reconnaît avant tes pieds. »
- **Variante mission/prime (10ᵉ)** :
  1. « Snif... une prime qui te vise ? Mon nez te sent déjà courir. La Baie Oran, ça aide à fuir. »

### Cradopaud (croagunk, #453) — `Cradopaud`

- **Prénom** : `Roger` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `sweating`) : « La serrure ? Changée hier. Miaouss va le découvrir demain. Suspense. »
- **Accueil (1ʳᵉ conversation)** : « Yo. Moi, c’est [color=#A33EA1]Roger[color]. Miaouss veut me vendre un double des clés. Il a oublié un détail : c’est MOI qui ai changé la serrure. »
- **Variantes de jour** :
  1. « Une serrure neuve, ça se respecte. Pas de double. Pas de copié-collé. »
  2. « Miaouss et ses clés... toutes fausses. Sauf la finition. La finition est belle. »
  3. « Ici, on ferme les portes. Fort. Pour que ça reste fermé. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, la serrure chante toute seule. Elle est fière d’elle. »
  2. « Je dors contre la porte. Comme ça, personne ne passe sans... yo. Sans moi. »
- **Si on revient (répétition)** :
  1. « Encore toi. La serrure t’a entendu arriver. Elle bougonne. »
  2. « Yo. Toujours debout ? La serrure, oui. Moi aussi, à contrecœur. »
- **Variante mission/prime (10ᵉ)** :
  1. « Yo. Une prime ? La serrure ne s’ouvrira pas pour elle. Ni pour toi. Ferme la porte derrière toi. »

### Miaouss (meowth, #52) — `Miaouss`

- **Prénom** : `Mistigri` (couleur `#A8A77A`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Une clé qui ne tourne pas, c’est un mystère. Et les mystères... ça se collectionne. »
- **Accueil (1ʳᵉ conversation)** : « La clé ne tourne pas... Moi, c’est [color=#A8A77A]Mistigri[color] ! MAIS regarde-moi cette finition ! Une œuvre d’art ! »
- **Variantes de jour** :
  1. « J’ai cent clés. Aucune ne marche. Cent chefs-d’œuvre. »
  2. « Celle-ci brille. Celle-là chante. Celle d’à côté... ne tourne pas. Parfait. »
  3. « Un collectionneur, ça ne teste pas. Ça admire. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes clés brillent toutes seules. Une collection qui luit, c’est rare. »
  2. « Je compte mes clés avant de dormir. Une, deux... cent. Encore raté. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Apporte une clé neuve, je l’échange contre deux vieilles ! »
  2. « Encore toi ! Ma collection te dit bonjour. Elles ne tournent pas, mais elles saluent. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime ?! Magnifique ! Une de plus dans ma collection... je collectionne les primes maintenant. Celle-là brille ! »

## Marché noir — PNJ sans nom d'entité (hook auto)

### Smogo (koffing, #109) — `koffing`

- **Prénom** : `Raoul` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Bwoum... tu as vu ? Ma fumée a dessiné une clé. Encore un message bizarre. »
- **Accueil (1ʳᵉ conversation)** : « Bwoum ! ...Pardon. Moi, c’est [color=#A33EA1]Raoul[color]. Ici on tousse d’abord, on parle après. C’est la politesse. »
- **Variantes de jour** :
  1. « Ma fumée sent la soupe quand je suis content. La soupe baveuse. »
  2. « Tousse avec moi ! Bwoum ! Voilà, on est copains. »
  3. « Les caisses fermées, ça fume mal. Les caisses ouvertes... aussi. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, ma fumée brille un peu. Les étoiles jalouses, je les connais. »
  2. « Bwoum... de nuit, tousser fatigue moins le nez des autres. Presque. »
- **Si on revient (répétition)** :
  1. « Bwoum ! Encore toi ! Ma fumée te reconnaît. Elle tousse de joie. »
  2. « Tu reviens ? Bwoum ! C’est le mot de passe du marché, ça. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Smogo ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Fantominus (gastly, #92) — `gastly`

- **Prénom** : `Caspar` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Bouh ! ...Désolé. Je m’entraîne à faire peur aux caisses. Elles ne bougent jamais. »
- **Accueil (1ʳᵉ conversation)** : « Bwaaa... Pardon. Moi, c’est [color=#735797]Caspar[color]. Un fantôme qui bâille, au marché, c’est presque normal. »
- **Variantes de jour** :
  1. « Je flotte, je bâille, je flotte encore. C’est mon programme. »
  2. « Les caisses ne sursautent jamais. Même pas avec mes meilleurs bouh. »
  3. « Si je deviens grand, je ferai peur aux grandes caisses. Les petites aussi. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je bâille en flottant. C’est comme voler, mais fatigué. »
  2. « Un fantôme endormi fait presque pas peur. Presque. »
- **Si on revient (répétition)** :
  1. « Bwaaa... encore toi. Pardon, je bâille de joie. Enfin... je crois. »
  2. « Bouh ! ...Raté encore. Les caisses sont tes amies, je vois. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Fantominus ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Spiritomb (spiritomb, #442) — `spiritomb`

- **Prénom** : `Oscar` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu entends ? Mes âmes murmurent. Elles choisissent tes poches. ...Je plaisante. Peut-être. »
- **Accueil (1ʳᵉ conversation)** : « Cent huit âmes dans ma tête... et une seule parle ce soir. Moi, c’est [color=#735797]Oscar[color]. Salutations, visiteur. »
- **Variantes de jour** :
  1. « Première âme : bonjour. Deuxième âme : bouh. Troisième : elle réfléchit. »
  2. « Mes clés ? Ce sont les âmes qui les ont cachées. Elles aiment les mystères. »
  3. « Cent huit avis, zéro décision. C’est ma force. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les âmes parlent plus fort. Je dors avec des bouchons en rêve. »
  2. « 108 âmes qui rêvent en même temps : ça fait un gros ronflement. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Les âmes votent... à l’unanimité... je crois... environ. »
  2. « Encore toi ! Une âme dit bonjour, les autres disent rien. C’est la majorité. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Spiritomb ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Smogogo (weezing, #110) — `weezing`

- **Prénom** : `Hector` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « La tête de gauche dit bonjour. Celle de droite dit... bonjour aussi. Miracle ! »
- **Accueil (1ʳᵉ conversation)** : « Bwo-koff ! Deux têtes, deux avis, un seul marché. Moi, c’est [color=#A33EA1]Hector[color] ! Bienvenue ! ...Et re-bienvenue ! »
- **Variantes de jour** :
  1. « Tête de gauche : j’aime les caisses. Tête de droite : moi aussi. Équipe ! »
  2. « On tousse en chœur. La musique du marché. Bwoum bwoum ! »
  3. « Si on n’est pas d’accord, on tousse plus fort. Ça tranche tout. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, on se dispute doucement pour ne pas réveiller les caisses endormies. »
  2. « Deux têtes, deux rêves. Ce soir, on rêve tous les deux de soupe. »
- **Si on revient (répétition)** :
  1. « Bwo-koff ! Encore toi ! Tête de gauche : content. Tête de droite : content aussi. »
  2. « Te revoilà ! On a voté : tu es bienvenu. Deux voix... plus une toux. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Smogogo ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Nosferapti (zubat, #41) — `zubat`

- **Prénom** : `Ulric` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Chuuu ! ...Pardon. Je teste mes cris. Les caisses adorent les échos. Surtout quand je ne dors pas. »
- **Accueil (1ʳᵉ conversation)** : « Attention, plafond bas et grandes oreilles : moi, c’est [color=#A33EA1]Ulric[color]... je t’ai entendu arriver AVANT tes pieds ! »
- **Variantes de jour** :
  1. « Chuu ! Je crie dans le couloir et le couloir me répond. Copain. »
  2. « Mes oreilles entendent les serrures penser. C’est fatigant. »
  3. « Je dors la tête en bas. Comme ça, rien ne m’échappe. Sauf le sommeil. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes cris portent plus loin. Les caisses tremblent doucement. »
  2. « Chuuu... la nuit, je chuchote. Enfin, j’essaie. C’est dur. »
- **Si on revient (répétition)** :
  1. « Chuu ! Encore toi ! Mes oreilles t’ont reconnu avant tes chaussures. »
  2. « Te revoilà ! Je t’ai entendu au bout du couloir. Bravo. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Nosferapti ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Moufflair (skuntank, #435) — `skuntank`

- **Prénom** : `Bruno` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Tu tiens bon ? Beaucoup abandonnent au premier jet. Toi, tu es un héros du nez. »
- **Accueil (1ʳᵉ conversation)** : « Approche... non attends, reste là. Moi, c’est [color=#A33EA1]Bruno[color]. Mon parfum arrive toujours avant moi. Il est poli, lui. »
- **Variantes de jour** :
  1. « Je sens la soupe oubliée. C’est mon parfum de fête. »
  2. « Les gens reculent quand j’arrive. C’est un accueil, ça compte. »
  3. « Mon jet fait tousser les caisses. Elles applaudissent à leur façon. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je sens deux fois plus fort. Le marché dort mieux loin de moi. »
  2. « Je parfume le couloir pour les visiteurs. De rien. Vraiment, de rien. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Tu tiens toujours bon. Mon parfum t’apprécie. Rare. »
  2. « Encore toi... recule un peu. Non, reste. Le juste milieu, c’est compliqué. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Moufflair ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Téraclope (dusclops, #356) — `dusclops`

- **Prénom** : `Onyx` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Hmm. Ton ombre a deux secondes d’avance sur toi. La mienne a deux secondes de retard. Étrange, non ? »
- **Accueil (1ʳᵉ conversation)** : « Mon œil voit tout. Moi, c’est [color=#735797]Onyx[color]. Surtout ce que tu caches. Surtout tes poches. »
- **Variantes de jour** :
  1. « Je regarde les caisses toute la journée. Elles ne clignent jamais des yeux. Nous sommes pareils. »
  2. « Un œil, ça suffit pour voir les secrets. Les autres trucs, c’est du bonus. »
  3. « Ne cache rien devant moi. Je vois même... derrière. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon œil brille dans le noir. Les caisses le prennent pour une étoile. »
  2. « Je rêve avec un seul œil ouvert. L’autre rêve... il n’y en a pas. »
- **Si on revient (répétition)** :
  1. « Te revoilà. Mon œil t’a reconnu. Il ne se trompe jamais. Il se répète, parfois. »
  2. « Encore toi ! ...Je t’ai vu venir. Je vois toujours venir. C’est mon travail. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Téraclope ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Skelénox (duskull, #355) — `duskull`

- **Prénom** : `Timmy` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Oh ! Tu m’as vu ? Je... je m’entraînais à ne pas être vu. Raté encore. »
- **Accueil (1ʳᵉ conversation)** : « Je... je ne te suis pas. Moi, c’est [color=#735797]Timmy[color]... Je flotte juste derrière toi par hasard. Tout le temps. Par hasard. »
- **Variantes de jour** :
  1. « Si tu me vois flotter, c’est que tu regardes derrière toi. Logique... ou pas. »
  2. « Je connais tous les coins sombres. C’est mon salon. À moi tout seul. »
  3. « Pardon si je flotte trop près. Je flotte comme je peux. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je flotte plus doucement. Pour ne pas réveiller les caisses. »
  2. « Dans le noir, je me sens moins vu. C’est mon moment préféré. »
- **Si on revient (répétition)** :
  1. « Encore toi... Je ne te suivais pas. Je flottais. Nuance. »
  2. « Te revoilà ! Je... je partais. Enfin, je flottais ailleurs. Salut. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Skelénox ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Ékans (ekans, #23) — `ekans`

- **Prénom** : `Sibila` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Le tonneau ronfle, les caisses glissent... Tout le marché bouge quand on regarde ailleurs. »
- **Accueil (1ʳᵉ conversation)** : « Sss... Moi, c’est [color=#A33EA1]Sibila[color]. Bienvenue dans les dessous. Ici, les affaires serpentent doucement. »
- **Variantes de jour** :
  1. « Sss... je serpente entre les stands. C’est plus rapide que marcher. Et plus rigolo. »
  2. « Ma queue dessine des serpentins dans la poussière. C’est ma signature. »
  3. « Les secrets ont une odeur. Je la suis, lentement. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je dors enroulé autour d’une caisse. Pour la protéger. Et la garder. »
  2. « Sss... la nuit, le marché serpente encore plus doucement. »
- **Si on revient (répétition)** :
  1. « Sss... te revoilà. Ma queue t’a vu arriver avant moi. Elle est fière. »
  2. « Encore toi ! Les serpentins continuent. Suis-les, ils mènent partout. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Ékans ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

## Couloir de Rêverie

### Crocorible (krookodile, #553) — `Crocorible`

- **Prénom** : `Bastos` (couleur `#E2BF65`)

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « LE PREMIER QUI COURT, JE LUI CROQUE LES BASKETS ! ...C’est la règle. Il n’y en a pas d’autre. »
- **Accueil (1ʳᵉ conversation)** : « Stop ! ...Ah, c’est toi. Moi, c’est [color=#E2BF65]Bastos[color], le chef du couloir. Le couloir est à moi. Les baskets des ptits aussi. Circulation ! »
- **Variantes de jour** :
  1. « On garde. On surveille. On croque si ça court. C’est simple, hein ? »
  2. « Le portail ? Il s’ouvre pour les ptits sages. Les autres... demi-tour ! »
  3. « Moi c’est le chef. Escroco croque. Mascaïman compte. Chacun son travail. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je garde encore mieux. C’est pas possible... si, c’est possible. »
  2. « Les ptits qui dorment pas... je les vois. Je les surveille en dormant. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Tu ne cours pas ? Bon. Circulation, alors. »
  2. « Revoilà les ptits ! Escroco, position ! ...Il est déjà en position. Position ! »
- **Variante mission/prime (10ᵉ)** :
  1. « Stop ! ...Ah, c’est toi. Une prime avec ton nom dessus ? Circulation... mais lentement. Moins vite que d’habitude. »

### Baggaïd (scrafty, #560) — `Baggaïd`

- **Prénom** : `Kevin` (couleur `#C22E28`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Doucement, j’ai dit ! Les pierres ont des oreilles, ici. Et mon pantalon a des trous. Notez. »
- **Accueil (1ʳᵉ conversation)** : « Yo. Moi, c’est [color=#C22E28]Kevin[color]. On garde le couloir, nous. Toi, tu passes doucement. Et tu touches à rien. Surtout pas à mon pantalon. »
- **Variantes de jour** :
  1. « Mon pantalon, il tombe tout seul. C’est le vent. Ou la gravité. Coupable : la gravité. »
  2. « Je fais peur aux caisses. Elles tremblent toutes seules. Enfin... presque. »
  3. « Le couloir, c’est mon salon. T’as pas vu mon tapis ? Il est invisible. Style. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je garde en dormant. Un œil. L’autre... il préfère aussi. »
  2. « Yo... la nuit, mon pantalon ronfle. Les pierres écoutent. Tout le monde écoute. »
- **Si on revient (répétition)** :
  1. « Yo, revoilà. Mon pantalon te salue. Il tient à peine, mais il salue. »
  2. « Encore toi ! Doucement, hein. Le couloir est fragile. Et mon pantalon aussi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime, hein ? Yo... garde la capuche basse. Et mon pantalon... non, oublie le pantalon. »

### Lanssorien (dragapult, #887) — `Lanssorien — endormi`

- **Prénom** : `Dodo` (couleur `#6F35FC`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « ...Cinq minutes... sauf si c’est important... les caisses peuvent attendre... Zzz... »
- **Accueil (1ʳᵉ conversation)** : « Zzz... encore cinq minutes... Moi, c’est [color=#6F35FC]Dodo[color]... Le portail est à moi... Zzz... tu disais ? »
- **Variantes de jour** :
  1. « Zzz... je garde le couloir en dormant. C’est plus efficace. Je crois. »
  2. « Si je ronfle, c’est que je surveille très fort. Zzz... super fort. »
  3. « Le couloir... c’est mon lit géant. Avec des virages. Zzz... »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Zzz... la nuit, je dors encore mieux. Cinq minutes... jusqu’au matin... »
  2. « Les caisses... elles rêvent aussi... en ronflant... Zzz... »
- **Si on revient (répétition)** :
  1. « Zzz... encore toi... cinq minutes... je te revois après... Zzz... »
  2. « ...Tu disais ? Je rêvais que je gardais le couloir. Ça a marché. Zzz... »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Lanssorien ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Cizayox (scizor, #212) — `Cizayox`

- **Prénom** : `Max` (couleur `#A6B91A`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Mes pinces gardent le couloir. Elles détestent les doigts qui traînent. Et les miettes. »
- **Accueil (1ʳᵉ conversation)** : « Touche pas aux brasiers. Moi, c’est [color=#A6B91A]Max[color]. Ils ronflent, et ils mordent. Et tiens-toi droit. »
- **Variantes de jour** :
  1. « Je range le couloir au millimètre. Une feuille ? Je la coupe. Net. »
  2. « Mes pinces coupent tout : le bois, les fils, les excuses. »
  3. « Un couloir propre, c’est un couloir gardé. Logique de pince. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je range les ombres. Elles traînent partout. Coupez, rangez. »
  2. « Mes pinces dorment une patte ouverte. Au cas où. Toujours au cas où. »
- **Si on revient (répétition)** :
  1. « Toi. Encore. Tiens-toi droit. Voilà. Merci. ...Encore. »
  2. « Revoilà. Le couloir est propre. Merci de ne rien salir. Cette fois. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Cizayox ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Dimoret (weavile, #461) — `Dimoret`

- **Prénom** : `Flash` (couleur `#705746`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Psst... t’as entendu le tonneau ? Non ? Viens, je te raconte en échange d’une plume. »
- **Accueil (1ʳᵉ conversation)** : « Psst... Moi, c’est [color=#705746]Flash[color]... une plume contre un secret, ça se négocie vite. Très vite. »
- **Variantes de jour** :
  1. « Les plumes, ça vaut de l’or quand elles racontent des secrets. »
  2. « Je collectionne les chuchotements. Ils valent plus que les cailloux. »
  3. « Un secret bien gardé, c’est comme une plume : ça s’envole si on le lâche. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les secrets chuchotent plus fort. J’écoute tout. Tout tout. »
  2. « Psst... le tonneau ronfle encore. Je te le revends demain, si tu veux. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Une plume pour un secret ? Toujours le même prix. ...C’est moi qui ai dit ça. »
  2. « Encore toi ! Mes secrets t’attendent. Ils sont patients. Pas moi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Dimoret ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Escroco (krokorok, #552) — `Escroco`

- **Prénom** : `Bibi` (couleur `#E2BF65`)

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Cours pas ! Je croque ! C’est mon travail ET ma passion ! Et les baskets sont mes préférées ! »
- **Accueil (1ʳᵉ conversation)** : « Le premier qui court dans le couloir, je lui croque les baskets ! Moi, c’est [color=#E2BF65]Bibi[color] ! C’est moi qui ai dit ça en premier ! »
- **Variantes de jour** :
  1. « Je croque les cailloux quand il y a rien à croquer. Ça fait les dents. »
  2. « Les baskets neuves sentent super bon. Je résiste. À peine. »
  3. « Moi je garde le couloir ET je croque. Double travail, double fierté ! »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je croque les ombres. Elles ont un sale goût. Mais bon. »
  2. « Dormir ? Non ! Je garde ! En croquant doucement. Pour ne pas réveiller le chef. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Tes baskets sont toujours là ! Je... je résiste. Pour le chef. »
  2. « Te revoilà ! Je te croque pas. C’est promis. ...Promis presque. »
- **Variante mission/prime (10ᵉ)** :
  1. « Une prime sur toi ?! Je croque ta prime ! ...Non, les primes se croquent pas. Les baskets, oui. »

### Escroco (second poste) (krokorok, #552) — `Escroco 2`

- **Prénom** : `Jojo` (couleur `#E2BF65`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Tu connais l’autre Escroco ? Non ? Lui non plus, il paraît. ...C’est moi, l’autre. Enfin, le second. »
- **Accueil (1ʳᵉ conversation)** : « Moi aussi je croque les baskets ! Moi, c’est [color=#E2BF65]Jojo[color] ! Double poste, double dentition ! Position ! »
- **Variantes de jour** :
  1. « Le chef dit : position. Je dis : position ! ...Je copie bien, hein ? »
  2. « Je croque comme le premier. Presque aussi bien. Presque. »
  3. « Deux Escroco, un couloir, zéro basket croquée. Pour l’instant. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je garde deux fois plus fort. Le chef dort, moi je double. »
  2. « Position... position... je tiens la position même en dormant. Presque. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Position ! ...C’est le chef qui dit ça. Moi je surveille tes baskets. »
  2. « Te revoilà ! Le premier Escroco te salue. Moi aussi. On est deux, c’est plus fort. »
- **Variante mission/prime (10ᵉ)** :
  1. « Le chef dit : circulation. Moi je dis : circulation ! ...Ta prime, elle reste là. Les baskets aussi. Position. »

### Mangriff (zangoose, #335) — `Mangriff`

- **Prénom** : `Serge` (couleur `#A8A77A`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Attention ! ...Non, rien. C’est Séviper qui traîne dans ma tête. Il y fait des serpentins. »
- **Accueil (1ʳᵉ conversation)** : « Si tu sens les griffes, c’est que t’as couru trop vite. Moi, c’est [color=#A8A77A]Serge[color]... ...Pardon. Réflexe. »
- **Variantes de jour** :
  1. « Mes griffes rangent le couloir. Et coupent les liens. Et les excuses. »
  2. « Séviper ? Là-bas. Non, pas là-bas. Partout. Il serpente partout. »
  3. « Je cours vite. Trop vite. C’est pour attraper... rien. Mais vite. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes griffes rêvent de Séviper. Je me réveille en les rangeant. »
  2. « Le couloir, la nuit, ça griffe dans le noir. C’est moi. Pardon. »
- **Si on revient (répétition)** :
  1. « Encore toi ! Tes baskets sont rapides. Mes griffes les saluent. De loin. »
  2. « Te revoilà ! Séviper t’a vu aussi, je parie. Il serpente derrière. ...Non, je rigole. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Mangriff ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Séviper (seviper, #336) — `Séviper`

- **Prénom** : `Sissi` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Doucement... ma queue dessine des serpentins sur le sol. C’est beau, hein ? Ne marche pas dedans. »
- **Accueil (1ʳᵉ conversation)** : « On garde le couloir. Moi, c’est [color=#A33EA1]Sissi[color]. Toi, tu passes doucement. Et tu regardes pas ma queue. »
- **Variantes de jour** :
  1. « Je serpente partout. Mangriff court partout. On se croise. On grogne. On continue. »
  2. « Ma queue sait dessiner des spirales. Mangriff, lui, sait que griffer. »
  3. « Le couloir est à moi la moitié du temps. L’autre moitié... je négocie. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je serpente en rêvant. Mangriff aussi, probablement. Rivalité de sommeil. »
  2. « Sss... la nuit, mes serpentins brillent dans la poussière. Bel art. »
- **Si on revient (répétition)** :
  1. « Te revoilà. Mes serpentins te reconnaissent. Ils tournent autour. ...C’est bon signe. »
  2. « Encore toi ! Passe doucement. Mangriff dort vite. Enfin... il griffe en dormant. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Séviper ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

## Visiteurs — par espèce (spawnés la nuit ou placés par l'éditeur)

### Fifi (furret, #162) — `furret`

- **Prénom** : `Fifi` (couleur `#A8A77A`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Tu sens ? Ça sent le soir et les caisses. Mon nez est en fête ! »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#A8A77A]Fifi[color] ! Oh ! Un visiteur ! Moi je passe par le couloir le soir, c’est mon rituel préféré ! »
- **Variantes de jour** :
  1. « Je serpente jusqu’à [color=#F8C060]Rêverie Town[color] et je reviens avant la nuit. Enfin... presque toujours. »
  2. « Les passages étroits ? C’est mon terrain de jeu. Et mon raccourci. »
  3. « Mon corps est long comme un chemin. Je croise des gens partout. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « Ce soir je suis de passage au marché ! Les caisses fermées me rendent curieuse curieuse. »
  2. « La nuit, je serpente entre les stands. Snif snif, tout sent bon. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Tu suis le même chemin que moi, on dirait. Copain de couloir ! »
  2. « Encore toi... Le couloir du soir a ses habitués. Bienvenue au club ! »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Fifi ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Dino (sandile, #552) — `sandile`

- **Prénom** : `Dino` (couleur `#E2BF65`)

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Aïe... pardon ! Je testais ton talon. Il est officiellement croqué ! »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#E2BF65]Dino[color] ! Je mords les talons pour apprendre ! Le couloir, c’est mon école ! »
- **Variantes de jour** :
  1. « Je mords les talons pour apprendre. Aujourd’hui c’était le tien. Bravo, talon. »
  2. « Escroco mon grand frère garde le poste du sud. Moi, je garde les talons. »
  3. « Le sable du couloir sent les baskets neuves. Mon dessert préféré ! »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je rôde dans le couloir et je croque les ombres. Et les talons. »
  2. « Ce soir c’est mon premier marché ! Mes premières caisses ! Ma grande soirée ! »
- **Si on revient (répétition)** :
  1. « Encore toi ! Ton talon est plus dur qu’hier. Je progresse, tu progresses ! »
  2. « Re-bonjour, talon ! ...Pardon, re-bonjour toi. Le talon me distrait. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Dino ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Sssara (arbok, #24) — `arbok`

- **Prénom** : `Sssara` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Mon motif change de tête quand je suis content. Là... il réfléchit. Comme moi. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#A33EA1]Sssara[color] ! Sss... le motif sur ma poitrine te salue. Nous parlons bas, mais gentiment. »
- **Variantes de jour** :
  1. « Mon motif fait semblant d’être effrayant. C’est un déguisement. Comme Mimiqui. »
  2. « Je serpente doucement. Les secrets aiment les serpents silencieux. »
  3. « Si mon motif sourit, c’est bon. S’il boude... boude avec lui. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon motif change encore. Il aime les nouvelles têtes. »
  2. « Sss... la nuit, je dors les yeux ouverts. Les motifs veillent. »
- **Si on revient (répétition)** :
  1. « Sss... te revoilà. Mon motif te reconnaît. Il change justement de tête. »
  2. « Encore toi ! Mon motif dit bonjour. Enfin... il essaie. Il est timide. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Sssara ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Gontran (toxicroak, #454) — `toxicroak`

- **Prénom** : `Gontran` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `sweating`) : « Touche pas aux joues ! Les sacs de venin, c’est pour les autres. ...Et les serrures. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#A33EA1]Gontran[color] ! Yo, du calme. Mon venin reste dans mes joues. Sauf pour les serrures... et les mauvais joueurs. »
- **Variantes de jour** :
  1. « Yo. Moi je garde les portes. Et mes joues gardent le venin. Chacun son travail. »
  2. « Le venin, ça colle aux doigts. Ne touche pas aux doigts. »
  3. « Je coasse quand je suis content. Coac ! Voilà. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes joues brillent un peu. C’est le venin qui se déguise en lampe. »
  2. « Yo... la nuit, je monte la garde en coassant doucement. Coac... »
- **Si on revient (répétition)** :
  1. « Te revoilà. Mes joues te disent yo. En silence. Elles sont pleines. »
  2. « Encore toi ! Coac ! Pardon. C’est mon bonjour officiel. Le premier aussi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Gontran ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Nori (tatsugiri, #978) — `tatsugiri`

- **Prénom** : `Nori` (couleur `#6390F0`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Glou ! Tu as vu la bulle ? Elle dit bonjour à ta place. Glou glou. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#6390F0]Nori[color] ! ...Glou glou. Pardon, coutume des profondeurs. Ici on se présente avec des bulles. »
- **Variantes de jour** :
  1. « Glou... je nage dans l’air du marché. C’est comme dans l’eau, mais sans l’eau. »
  2. « Les bulles, c’est ma langue. Glou = bonjour. Glou glou = comment ça va ? »
  3. « Je tourne doucement. Les questions me font tourner. Les réponses aussi. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « ...Glou... la nuit, mes bulles brillent. Les caisses les prennent pour des étoiles. »
  2. « Glou glou... je dors en flottant. Comme une bulle fatiguée. »
- **Si on revient (répétition)** :
  1. « Glou ! Encore toi. Ma bulle te reconnaît. Glou glou ! »
  2. « ...Glou... tu reviens souvent. Ma bulle grossit à chaque visite. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Nori ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Vic (drapion, #452) — `drapion`

- **Prénom** : `Vic` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu as compté mes pinces ? Trois paires. Chacune a son avis. Et ma queue a le dernier. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#A33EA1]Vic[color] ! Ne t’approche pas par derrière. Ma queue pique les surprises avant que je les voie. »
- **Variantes de jour** :
  1. « Ma queue fait tout avant moi. Elle pique, elle teste, elle approuve. »
  2. « Les pinces, c’est pour tenir. La queue, c’est pour décider. Moi, je regarde. »
  3. « Je n’aime pas les surprises. Ma queue non plus. On s’entend bien. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, ma queue veille toute seule. Je dors entre mes pinces. »
  2. « Trois paires de pinces, une queue décidée : la nuit est à moi. Enfin... à elle. »
- **Si on revient (répétition)** :
  1. « Encore toi. Ma queue approuve. C’est rare. Profite. »
  2. « Te revoilà ! Mes pinces ont compté tes visites. Elles ne se trompent jamais. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Vic ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Boo (haunter, #93) — `haunter`

- **Prénom** : `Boo` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Bouh ! ...Tu sursautes bien. J’adore. Fantominus bâille, moi je ris. Chacun son talent. »
- **Accueil (1ʳᵉ conversation)** : « Héhéhé ! Un visiteur ! Moi, c’est [color=#735797]Boo[color], la version qui rit de Fantominus. Enchanté ! »
- **Variantes de jour** :
  1. « Je traverse les murs pour dire bonjour. C’est plus rigolo que la porte. »
  2. « Héhé ! Les caisses tremblent quand je ris. Elles applaudissent, je crois. »
  3. « Moi et Fantominus ? Copains. Lui bâille, moi je ris. Équipe complète. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon rire porte plus loin. Les caisses dansent doucement. »
  2. « Héhéhé... la nuit, je ris moins fort. Pour laisser dormir les caisses. Enfin... presque. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Héhé ! Ton sursaut me manquait. ...Je rigole, tu adores ça. »
  2. « Encore toi ! Bouh ! Raté ? Non... tu as bougé une oreille. Ça compte. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Boo ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Luna (misdreavus, #200) — `misdreavus`

- **Prénom** : `Luna` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Chuu... Si je touche tes peurs, elles deviennent toutes douces. Tu veux essayer ? »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#735797]Luna[color] ! Tu... tu me vois ? Oh tant mieux. Je flotte entre les stands pour mieux entendre. »
- **Variantes de jour** :
  1. « Je flotte partout. Les coins sombres, c’est chez moi. »
  2. « Tes peurs ? Je les cache sous mon chapeau. Elles y dorment bien. »
  3. « Chuu... les caisses chuchotent la nuit. Moi je les écoute en flottant. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes cheveux dansent tout seuls. C’est eux qui gardent le marché. »
  2. « Je flotte plus doucement la nuit. Pour ne réveiller personne. Sauf les caisses. »
- **Si on revient (répétition)** :
  1. « Te revoilà... Je te voyais venir en flottant. Enfin... je crois. »
  2. « Encore toi ! Mes cheveux te saluent. Ils dansent pour les copains. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Luna ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Presto (mismagius, #429) — `mismagius`

- **Prénom** : `Presto` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Abracadabra... Non, je plaisante. Mais j’aurais pu. Hihi. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#735797]Presto[color] ! Bienvenue, petit rêveur ! Mon chapeau de sorcière connaît toutes les nuits du marché. »
- **Variantes de jour** :
  1. « Abracadabra... et hop ! Non. Rien. Mais c’était beau, hein ? »
  2. « Mon chapeau garde les secrets. Les grands, les petits, les très petits. »
  3. « Je fais semblant de jeter des sorts. C’est presque aussi bien que les vrais. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mon chapeau brille tout seul. Les sorts aiment la nuit. »
  2. « Hihi... tu veux un sort ? Je n’en ai plus. Je les ai tous... jetés ailleurs. »
- **Si on revient (répétition)** :
  1. « Te revoilà, petit rêveur ! Mon chapeau te reconnaît. Il grossit de joie. »
  2. « Encore toi ! Abracadabra... et te revoilà déjà. La magie des visites. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Presto ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Vlad (golbat, #42) — `golbat`

- **Prénom** : `Vlad` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Chuuu ! Voilà. L’écho du couloir approuve. Les caisses tremblent doucement. »
- **Accueil (1ʳᵉ conversation)** : « Chuu ! ...Pardon pour le cri. Moi, c’est [color=#A33EA1]Vlad[color] ! Nosferapti s’est fait les oreilles, moi je m’en sers fort. »
- **Variantes de jour** :
  1. « CHUU ! ...Pardon. Le couloir est long, je teste la longueur. Il est long. »
  2. « Mes ailes font du bruit quand je dors. Je dors en volant. Pratique. »
  3. « Nosferapti crie petit. Moi je crie grand. Équipe ! »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes cris réveillent les étoiles. Elles crient en retour. Chuu ! »
  2. « Je vole dans le noir en criant doucement. Enfin... moi je crie normalement. »
- **Si on revient (répétition)** :
  1. « Chuu ! Encore toi ! Mon écho te reconnaît aussi. Il a grandi d’une visite. »
  2. « Te revoilà ! CHUU ! ...Pardon. C’est mon bonjour officiel. Le premier aussi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Vlad ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Turbo (crobat, #169) — `crobat`

- **Prénom** : `Turbo` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Quatre ailes, zéro bruit. Regarde bien : je suis déjà parti... non, je rigole. Je suis là. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#A33EA1]Turbo[color] ! Le patron du ciel nocturne descend rarement. Tu as de la chance, visiteur. ...Ou pas. »
- **Variantes de jour** :
  1. « Je vole sans bruit. Même les caisses ne m’entendent pas arriver. »
  2. « Disparaître, c’est mon jeu préféré. Réapparaître aussi. »
  3. « Le ciel, la nuit, le silence : mon salon. Bienvenue... ou pas. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je suis chez moi partout. Le couloir, le ciel, tout. »
  2. « Zéro bruit, quatre ailes. Je traverse la nuit comme une ombre polie. »
- **Si on revient (répétition)** :
  1. « ...Déjà là. Tu m’as vu arriver ? C’est rare. Bravo. »
  2. « Te revoilà. Je ne bouge pas. C’est toi qui bouges. Logique. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Turbo ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Nox (dusknoir, #477) — `dusknoir`

- **Prénom** : `Nox` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Mon antenne capte les passages. La tienne... hésite entre deux couloirs. Choisis-le bien. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#735797]Nox[color] ! Je reviens d’un long voyage entre les portes. Ici, les portes ne mènent nulle part. J’aime. »
- **Variantes de jour** :
  1. « Je connais toutes les portes du marché. Celles qui s’ouvrent, celles qui ronflent. »
  2. « Mon antenne écoute les passages. Elle en entend plus que moi. »
  3. « Les portes fermées ? Je les salue en passant. Poliment. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les portes murmurent. Mon antenne traduit. À peu près. »
  2. « Je voyage entre les portes la nuit. Le marché dort, les portes veillent. »
- **Si on revient (répétition)** :
  1. « Te revoilà. Mon antenne t’a senti arriver. Elle hésite moins, maintenant. »
  2. « Encore toi ! Les portes te reconnaissent. Elles s’entrebâillent déjà. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Nox ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Loulou (drifloon, #425) — `drifloon`

- **Prénom** : `Loulou` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Hihihi ! Mon filin... Si tu tires dessus, je pars en voyage. Tout seul. Sans moi. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#735797]Loulou[color] ! Je flotte parce que le sol est loin. Tu veux que je te raconte le ciel ? »
- **Variantes de jour** :
  1. « Je suis léger comme une plume. Plus léger. Une plume avec des rêves. »
  2. « Le vent me promène partout. Aujourd’hui : ici. Hier : aussi ici, par chance. »
  3. « Tiens mon filin... non, lâche-le. Je pars vite sinon. Hihihi. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je flotte doucement. Les étoiles me prennent pour un cousin. »
  2. « Hihihi... la nuit, le ciel est mon lit. Avec des étoiles en oreiller. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Mon filin te salue. Il flotte de joie. Enfin... il flotte. »
  2. « Encore toi ! Je suis toujours là. Le vent m’a ramené. Coïncidence ? »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Loulou ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Baudoin (drifblim, #426) — `drifblim`

- **Prénom** : `Baudoin` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Magnifique, non ? Le marché vu d’en haut... et Baudrive tout petit en dessous. Haha. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#735797]Baudoin[color] ! Je plane au-dessus des couloirs. De là-haut, les marchés ressemblent à des jouets. »
- **Variantes de jour** :
  1. « De là-haut, tout est petit. Les caisses, les stands, les soucis. »
  2. « Je plane lentement. Le vent me pousse, je me laisse pousser. »
  3. « Baudrive vole en bas, moi en haut. On se croise au milieu. C’est notre règle. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je plane au-dessus des toits. Le marché ronfle doucement en dessous. »
  2. « De nuit, tout semble calme. Même les caisses ronflent moins fort. »
- **Si on revient (répétition)** :
  1. « Te revoilà là-haut... enfin, en bas. Baudrive te salue de sa petite hauteur. »
  2. « Encore toi ! Vu d’en haut, tu as l’air content. De là-haut, tout a l’air content. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Baudoin ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Serena (medicham, #308) — `medicham`

- **Prénom** : `Serena` (couleur `#F95587`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Ton aura hésite entre deux stands. Lequel t’appelle ? Écoute... il appelle fort, celui-là. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#F95587]Serena[color] ! Salutations. Je sens ton aura d’ici... Elle a l’odeur des bonnes affaires. »
- **Variantes de jour** :
  1. « Mon aura détecte les bonnes affaires à dix stands. Neuf stands, surtout. »
  2. « Je médite pour sentir les prix. Les prix justes sentent le miel. »
  3. « Ton aura est équilibrée. Comme une pomme bien posée. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, les auras brillent plus fort. Je les lis comme des étiquettes. »
  2. « Méditer la nuit, c’est sentir les secrets avant les gens. »
- **Si on revient (répétition)** :
  1. « Te revoilà. Ton aura a grandi. Elle sent toujours les bonnes affaires. »
  2. « Encore toi ! Ton aura dit bonjour avant toi. Elle est polie. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Serena ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Luli (litwick, #607) — `litwick`

- **Prénom** : `Luli` (couleur `#EE8130`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Miaou... je plaisante. Ma flamme danse quand les caisses sont contentes. Regarde ! »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#EE8130]Luli[color] ! Tiens-toi près de ma flamme... Elle chauffe les mains. Et les secrets, un peu. »
- **Variantes de jour** :
  1. « Ma flamme est petite mais courageuse. Elle éclaire tout le couloir. »
  2. « Je chauffe les mains froides. C’est mon travail. Et mon plaisir. »
  3. « Si ma flamme danse, c’est que tu es gentil. Merci. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, ma flamme veille toute seule. Je dors dans la lumière. »
  2. « Ma petite flamme éclaire les caisses endormies. Chuuut... doucement. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Ma flamme danse pour toi. C’est son bonjour officiel. »
  2. « Encore toi... Ma flamme te reconnaît. Elle chauffe un peu plus fort. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Luli ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Lux (lampent, #608) — `lampent`

- **Prénom** : `Lux` (couleur `#EE8130`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu sens la cire chaude ? C’est mon parfum. Les âmes perdues l’adorent. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#EE8130]Lux[color] ! ...Les âmes perdues suivent ma lampe. Toi, tu suis les bonnes affaires. Équipe. »
- **Variantes de jour** :
  1. « Ma lampe attire les perdus. Et les curieux. Et les papillons, parfois. »
  2. « Je suis la lampe du couloir. Les perdus me suivent, les gentils aussi. »
  3. « Une lampe fidèle, ça ne s’éteint jamais. Sauf quand je dors. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, ma lampe brille de loin. Les perdus arrivent en file. »
  2. « Je veille la nuit avec ma lampe. Les âmes perdues ronflent derrière. »
- **Si on revient (répétition)** :
  1. « Te revoilà... Ma lampe t’a vu de loin. Elle brille plus fort pour les copains. »
  2. « Encore toi ! Les âmes perdues te saluent. Elles suivent ma lampe. Et moi. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Lux ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Candela (chandelure, #609) — `chandelure`

- **Prénom** : `Candela` (couleur `#EE8130`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Regarde mes bras danser... Le marché entier retient son souffle. ...C’était une blague. Respire ! »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#EE8130]Candela[color] ! Approchez, approchez... Mes flammes hypnotisent, mais rassurez-vous : elles sont gentilles. »
- **Variantes de jour** :
  1. « Mes flammes dansent quand je suis content. Souvent, donc. »
  2. « Approcher mes flammes ? Doucement. Elles mordent... de rire. »
  3. « Je suis la grande lampe du marché. Les petites flammes m’admirent. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes flammes dansent toutes seules. Le marché regarde, fasciné. »
  2. « Mes bras de flamme dorment debout la nuit. C’est du talent. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Mes flammes dansent pour toi. Encore. Toujours. C’est contagieux. »
  2. « Encore toi ! Approche... doucement. Mes flammes sont contentes de te voir. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Candela ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Roland (armaldo, #348) — `armaldo`

- **Prénom** : `Roland` (couleur `#A6B91A`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Ma lame a cent millions d’années et toujours la même opinion. Les jeunes courent trop vite. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#A6B91A]Roland[color] ! Un fossile au marché noir ? Les vieilles lames valent de l’or. Les jeunes... aussi, parfois. »
- **Variantes de jour** :
  1. « De mon temps, les caisses étaient en pierre. C’était mieux. Enfin... c’était lourd. »
  2. « Ma lame a tout vu. Les marchés, les mers, les modes qui passent. »
  3. « Les vieilles lames ne rouillent pas. Elles se reposent. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je rêve de l’océan d’avant. Il était grand. Comme mon marché. »
  2. « Cent millions d’années de sommeil... et je garde encore les caisses. »
- **Si on revient (répétition)** :
  1. « Te revoilà, jeune visiteur. Ma lame te reconnaît. Elle a vu passer ton espèce. »
  2. « Encore toi ! Les vieilles lames saluent lentement. Mais elles saluent. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Roland ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Falbala (banette, #353) — `banette`

- **Prénom** : `Falbala` (couleur `#735797`)

- **Cutscene 1ʳᵉ rencontre** (emote `question`) : « Tu as vu mes fermetures éclair ? Chacune pend un secret. Ne tire pas dessus. »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#735797]Falbala[color] ! Ma bouche cousue garde les secrets... jusqu’à ce qu’elle décide de les coudre ailleurs. »
- **Variantes de jour** :
  1. « Un secret cousu, c’est un secret gardé. Enfin... jusqu’à ce que je rigole. »
  2. « Ma bouche se décousue quand je ris. Les secrets s’envolent. Oups. »
  3. « Je couds les secrets des autres. Et les miens. Surtout les miens. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, mes fermetures brillent doucement. Les secrets dorment dedans. »
  2. « Je veille la nuit en cousant des rêves. Ils tiennent chaud aux caisses. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Ma bouche cousue te reconnaît. Elle se retient de rire. Presque. »
  2. « Encore toi ! Un secret pour toi... non. Ma bouche dit non. Enfin... elle essaie. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Falbala ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Benne (garbodor, #569) — `garbodor`

- **Prénom** : `Benne` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `happy`) : « Regarde mes bras-jouets ! Un bras fait l’ascenseur, l’autre fait le coucou ! Bwaaa ! »
- **Accueil (1ʳᵉ conversation)** : « Bwaaa ! Moi, c’est [color=#A33EA1]Benne[color] ! Bienvenue au sommet de la décharge ! Ici, les déchets sont des trésors ! »
- **Variantes de jour** :
  1. « Je trie les trésors dans les poubelles. Les vieux jouets, c’est de l’or. »
  2. « Mon bras-ascenseur monte les caisses. Mon bras-coucou salue les clients. »
  3. « Sentir mauvais ? C’est mon parfum de champion. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je trie les ordures pendant que le marché dort. Bruit de trésors. »
  2. « Bwaaa... la nuit, mes bras-jouets jouent tout seuls. Ils sont fatigants. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! Mon bras-coucou te salue ! Coucou ! Coucou ! »
  2. « Encore toi ! J’ai trouvé un trésor pour toi... dans une poubelle. Cadeau. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Benne ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

### Bidon (trubbish, #570) — `trubbish`

- **Prénom** : `Bidon` (couleur `#A33EA1`)

- **Cutscene 1ʳᵉ rencontre** (emote `exclaim`) : « Regarde ! J’ai trouvé une clé dans une pomme de pin ! Non... c’était une graine. Mais presque une clé ! »
- **Accueil (1ʳᵉ conversation)** : « Moi, c’est [color=#A33EA1]Bidon[color] ! Coucou ! Je trie les affaires du marché. Les bonnes vont à Mimiqui, les drôles à moi ! »
- **Variantes de jour** :
  1. « Je trie, je trie, je trouve des trésors partout. Même dans les ordures. Surtout dans les ordures. »
  2. « Une pomme de pin, une vis, un bouton... c’est mon magasin préféré. »
  3. « Les déchets des uns, c’est les jouets des autres. Règle de Turbine. »
- **Variantes de nuit (visiteur de la nuit)** :
  1. « La nuit, je trie encore plus doucement. Les trésors dorment dans les poubelles. »
  2. « Coucou... je trie la nuit pour ne réveiller personne. Sauf les trésors. »
- **Si on revient (répétition)** :
  1. « Te revoilà ! J’ai trouvé un nouveau trésor pour toi. Une vis brillante ! Cadeau ! »
  2. « Encore toi ! Ma poubelle te salue. Elle déborde de bonheur. Et de déchets. »
- **Variante mission/prime (10ᵉ)** :
  1. « Tu as une prime ou une mission qui me vise, Bidon ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux. »

