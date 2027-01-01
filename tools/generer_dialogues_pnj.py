#!/usr/bin/env python3
"""Génère les dialogues des PNJ du Marché noir et du couloir de Rêverie.

Le catalogue de textes (ENTITES + ESPECES + NUITS ci-dessous) est la source
éditoriale unique. Ce script produit :
- game/Data/Script/destiny/dialogues_pnj_data.lua (chargé par
  souterrain_scene.lua et couloir_scene.lua ; compteur de conversations
  persisté dans SV.Destiny.Dialogues ; « nuit » = JourneeVille % 7 + 1) ;
- docs/DIALOGUES_PNJ_MARCHE_COULOIR.md (liste lisible complète).

Structure d'une entrée : espece (slug catalogue), nom (affiché),
accueil (1re rencontre), cutscene [emote, ligne] jouée juste avant
l'accueil à la toute première conversation, jour [variantes],
nuit [variantes visiteur de la nuit], repetition [variantes],
mission [variante prime/mission active visant ce PNJ].
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITEUR = ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1/editeur-complet"
LUA_OUT = ROOT / "game/Data/Script/destiny/dialogues_pnj_data.lua"
MD_OUT = ROOT / "docs/DIALOGUES_PNJ_MARCHE_COULOIR.md"
PERSO_PATH = EDITEUR / "plan_nuits_perso.json"
_PERSO_CHARGE = None

def charger_perso():
    """Plan nocturne custom édité dans l'éditeur 8124 (sauvegarde serveur).
    Surcharge les absents/visiteurs/déplacements/promeneur par nuit et les
    connexions (scènes). Enregistre une entrée thématique pour toute espèce
    visiteuse custom inconnue du catalogue de textes."""
    global _PERSO_CHARGE
    if _PERSO_CHARGE is not None:
        return _PERSO_CHARGE
    _PERSO_CHARGE = {}
    try:
        if PERSO_PATH.exists():
            _PERSO_CHARGE = json.loads(PERSO_PATH.read_text(encoding="utf-8")) or {}
    except Exception as e:
        print(f"[perso] plan_nuits_perso.json illisible ({e}) : plan par défaut utilisé")
        _PERSO_CHARGE = {}
    for pd in (_PERSO_CHARGE.get("nuits") or {}).values():
        for v in ((pd or {}).get("visiteurs") or []):
            esp = (v or {}).get("espece")
            if esp and esp not in ESPECES:
                nom = esp.capitalize()
                ESPECES[esp] = {"espece": esp, "nom": nom,
                  "accueil": f"Psst… {nom} vient de se glisser entre les stands. Tu cherches quelque chose de rare, toi aussi ?",
                  "cutscene": ["question", f"{nom} renifle l'air du marché : ça sent les affaires… et les secrets."],
                  "jour": [f"{nom} rôde près des caisses le jour. Les bonnes affaires ne dorment jamais.",
                           f"On dit que {nom} a toujours une petite chose « entreposée » quelque part, sous le manteau."],
                  "nuit": [f"Cette nuit, {nom} est de passage au marché. Les ombres lui font de la place.",
                           f"{nom} murmure aux stands fermés. Le marché adore les confidences."],
                  "repetition": [f"Encore toi ? {nom} a deux ou trois choses à te vendre très discrètement.",
                                 f"Tu reviens souvent… {nom} commence à te connaître."]}
    return _PERSO_CHARGE

def _nom_aff(ent):
    if ent in ENTITES: return ENTITES[ent]["nom"]
    if ent in ESPECES: return ESPECES[ent]["nom"]
    return ent

def _textes_connexion(a, b):
    """Scène thématique (2 versions) pour une connexion custom de l'éditeur,
    dans la veine des scènes du Marché noir (négociation / dispute)."""
    if a in MARCHANDS or b in MARCHANDS:
        march = a if a in MARCHANDS else b
        qm = "a" if march == a else "b"; qo = "b" if march == a else "a"
        nm, no = _nom_aff(march), _nom_aff(b if march == a else a)
        return [
          [[qm, "happy", f"Pour toi, {no}, je fais un prix d'ami. Un très bon ami. Le genre qui paie comptant."],
           [qo, "question", "Sous un prix d'ami se cache toujours une arnaque d'ami. Montre la marchandise d'abord."],
           [qm, "exclaim", "La marchandise ? Elle se mérite. Ici, les caisses ne s'ouvrent pas pour les curieux."]],
          [[qo, "sweating", f"Ton prix a doublé depuis hier, {nm}. Les nuits changent, les affaires aussi ?"],
           [qm, "happy", f"Les nuits changent, oui. Et les prix avec. Mais pour toi… presque la même chose."]],
        ]
    na, nb = _nom_aff(a), _nom_aff(b)
    return [
      [["a", "question", f"{nb}, tu as vu passer la caisse marquée au signe noir ?"],
       ["b", "exclaim", f"Je ne sais rien, {na}. Et même si je savais, il faudrait négocier."],
       ["a", "sweating", f"Toujours la même danse… Bon. Qu'est-ce que tu veux en échange de ton silence ?"]],
      [["b", "happy", f"{na}… tu tombes bien. J'ai exactement ce qu'il te faut. Enfin, j'ai exactement ce que j'avais hier."],
       ["a", "question", "« Exactement ce que tu avais hier »… C'est-à-dire rien de nouveau, ou rien du tout ?"],
       ["b", "exclaim", "Nouveau, ancien… Au marché noir, les mots sont une monnaie comme les autres."]],
    ]

# ---------------------------------------------------------------- ENTITES
# Marché noir : entités nommées des defs de reverie_marche_noir/init.lua.
ENTITES = {
"Cornebre": {"espece": "murkrow", "nom": "Cornebre",
 "accueil": "Psst ! Approche… plus près. Tu as l’air de quelqu’un qui cherche une porte dérobée.",
 "cutscene": ["exclaim", "Chut ! La caisse de Corboss vient de bouger toute seule. Encore."],
 "jour": ["Je guette les caisses depuis… disons depuis que c’est l’aube, là-dessous.",
          "Si tu croises un tonneau qui ronfle, dis-lui que je sais. Je sais tout.",
          "Les clients pressés finissent mal. Ici, on prend son temps. Toujours."],
 "nuit": ["Cette nuit, les caisses promettent du bruit. J’ai l’œil ouvert, promis.",
          "Si un fantôme passe, fais semblant de ne rien voir. Il déteste ça."],
 "repetition": ["Encore toi ? La caisse n’a pas bougé, je te le jure.",
                "Tu collectes les secrets ? Ici, ça se paie en secrets."]},
"Gloupti": {"espece": "gulpin", "nom": "Gloupti",
 "accueil": "Bonjour bonjour ! Tu viens pour les caisses, ou juste pour sentir la bonne odeur d’ici ?",
 "cutscene": ["happy", "Mmm… ça sent la pomme, le métal… et un petit quelque chose d’interdit."],
 "jour": ["Si c’est la caisse de pommes, je veux bien enquêter. Pour goûter.",
          "J’avale les odeurs bizarres, je recrache les infos. Échange équitable.",
          "Le marché sent le soufre, la baie et les excuses. Ma préférée : les excuses."],
 "nuit": ["La nuit, les odeurs se réveillent. Celle-ci… elle murmure mon nom.",
          "Si je gonfle cette nuit, c’est que j’ai flairé une affaire en or."],
 "repetition": ["Tu reviens déjà ? Je n’ai pas encore digéré la dernière rumeur.",
                "Encore faim de secrets ? J’en ai plein l’estomac."]},
"Farfuret": {"espece": "sneasel", "nom": "Farfuret",
 "accueil": "Attention où tu mets les pieds ! Le premier qui ouvre une caisse nettoie la salle.",
 "cutscene": ["question", "Quoi ? Non, je ne surveillais pas la serrure. C’est la serrure qui me surveille."],
 "jour": ["Je garde les griffes propres et les poches fermées. Ordre du chef.",
          "Chaque caisse a un poids, un bruit, une odeur. Je connais les trois par cœur.",
          "Si Corboss passe, dis que je nettoyais. Comme toujours."],
 "nuit": ["La nuit, je compte les caisses à voix basse. Si le compte change… je cours.",
          "Personne ne touche à la troisième caisse en partant de la gauche. Personne."],
 "repetition": ["Tu tournes en rond. Les caisses aussi, parfois. Suspect.",
                "Encore toi… Tu as déposé une plume quelque part ?"]},
"Roublenard": {"espece": "thievul", "nom": "Roublenard",
 "accueil": "Ah, un client ! Ou un rival déguisé en client ? Montre-moi ta bourse, on verra.",
 "cutscene": ["question", "Une gemme contre le plan du passage. Marché conclu ?… Je plaisante. Presque."],
 "jour": ["Une gemme contre le plan du passage. Marché conclu ?",
          "Je vends des plans, des cartes et des certitudes. Les certitudes coûtent plus cher.",
          "Ce que tu vois ici vaut de l’or. Ce que tu entends vaut encore plus."],
 "nuit": ["Cette nuit, mes plans brillent dans le noir. Comme les yeux de qui les vole.",
          "Les ombres achètent bien la nuit. Toi, tu as l’air d’une ombre solvable."],
 "repetition": ["Encore toi ? Je commence à croire que tu me suis. Flatteur.",
                "Tu reviens pour la gemme, hein ? Elle aussi te regrette."]},
"Scorvol": {"espece": "gliscor", "nom": "Scorvol",
 "accueil": "Ne regarde pas en bas, regarde en haut. Les affaires intéressantes pendent au plafond.",
 "cutscene": ["question", "Pourquoi son plan s’arrête-t-il au milieu du lac, hein ? Dis-moi."],
 "jour": ["Pourquoi son plan s’arrête au milieu du lac ?",
          "Je plane au-dessus du marché. Rien ne m’échappe, sauf les promotions.",
          "Les caisses lourdes volent mal. Celles-là, je les laisse aux costauds."],
 "nuit": ["La nuit, je réchauffe mes ailes au-dessus des brasiers et je rêve de cargaisons.",
          "Si une caisse s’envole cette nuit, c’était moi. Ou le vent. Je plaide le vent."],
 "repetition": ["Tu reviens sous mon perchoir ? L’abonnement coûte une baie.",
                "Encore toi… Le lac est toujours là, le plan aussi."]},
"Tenefix": {"espece": "sableye", "nom": "Tenefix",
 "accueil": "Miaou… non. Groumpf… pardon : bienvenue chez les joyaux, visiteur précieux.",
 "cutscene": ["happy", "Et pourquoi ma gemme est déjà dans ta poche ?… Je plaisante. Évidemment."],
 "jour": ["Et pourquoi ma gemme est déjà dans sa poche ?",
          "Je trie les gemmes au toucher. Celle-ci brille. Celle-là… chante ?",
          "Une pierre parfaite, ça ne se trouve pas. Ça se… déniche."],
 "nuit": ["La nuit, mes yeux voient les reflets que les autres ratent. Quel spectacle.",
          "Si une gemme disparaît cette nuit, regarde les ombres. Elles adorent ça."],
 "repetition": ["Encore toi ? Mes gemmes se souviennent de tes poches.",
                "Tu reviens pour la pierre qui chante ? Elle t’attendait."]},
"Ectoplasma": {"espece": "gengar", "nom": "Ectoplasma",
 "accueil": "Bienvenue ! Les bonnes affaires se font dans l’ombre — et les miennes sont les meilleures.",
 "cutscene": ["happy", "Hehe… Tu sens ? Ça, c’est l’odeur d’une première visite qui va durer."],
 "jour": ["Bienvenue ! Les bonnes affaires se font dans l’ombre.",
          "Mes CT sur mesure ? Il y en a pour tous les goûts… et tous les budgets discrets.",
          "Le premier achat est toujours un sourire. Le deuxième, une facture."],
 "nuit": ["La nuit est ma complice : elle garde mes secrets mieux que mes coffres.",
          "Ce soir, les prix dansent. Littéralement. Ne cligne pas des yeux."],
 "repetition": ["Te revoilà ! Ton portefeuille a murmuré mon nom, avoue.",
                "Encore toi… Les bonnes affaires non plus ne dorment jamais."]},
"Corboss": {"espece": "honchkrow", "nom": "Corboss",
 "accueil": "Ici, on ne pose pas de questions sur les caisses. On les ouvre. Point.",
 "cutscene": ["exclaim", "Hmm. Un nouveau visage dans mon marché. Intéressant. Très intéressant."],
 "jour": ["Ici, on ne pose pas de questions sur les caisses.",
          "Mes Méga-Gemmes brillent plus fort que la loi. C’est pour ça qu’on est sous terre.",
          "Cornebre éternue, le marché tousse. C’est la saison des caisses."],
 "nuit": ["La nuit, l’argent change de poche plus vite que Cornebre ne cligne des yeux.",
          "Celle qui s’ouvre cette nuit… reste entre nous. Règle numéro un."],
 "repetition": ["Encore toi. Tu commences à ressembler à un habitué.",
                "Reviens quand tu voudras. La règle numéro un reste la même."]},
"Mimiqui": {"espece": "mimikyu", "nom": "Mimiqui",
 "accueil": "Psst… La galerie de gauche mène à Rêverie. Je n’ai rien dit, tu n’as rien entendu.",
 "cutscene": ["question", "Tu… tu me vois bien ? Le déguisement tient ? Ne réponds pas, j’ai peur."],
 "jour": ["Psst… La galerie de gauche mène à Rêverie.",
          "Des objets de donjon uniques ? Je les trouve avant les autres. C’est mon truc.",
          "Ne touche pas le déguisement. Il y tient plus que moi."],
 "nuit": ["La nuit, les Cristaux Z brillent sous le tissu. Chut.",
          "Ce soir, je cache une clé. Si tu la trouves, elle est à toi. Peut-être."],
 "repetition": ["Encore toi ! Tu… tu n’as pas peur de moi ? Alors reste.",
                "Tu reviens toujours. Le déguisement aussi. Il adore ça."]},
"CornebreGuet": {"espece": "murkrow", "nom": "Cornebre (guet)",
 "accueil": "Tu vois le tonneau, là ? Il était vide ce matin. Maintenant, il ronfle.",
 "cutscene": ["sweating", "Le tonneau ronfle. LES TONNEAUX NE RONFLENT PAS. Quelque chose cloche."],
 "jour": ["Tu vois le tonneau, là ? Il était vide ce matin. Maintenant, il ronfle.",
          "Je surveille le tonneau, Cornebre surveille les caisses. Division du travail.",
          "Si le tonneau se réveille, je veux être ailleurs. Genre très ailleurs."],
 "nuit": ["Cette nuit, le tonneau chante. Des chansons que je ne connais pas. Je panique proprement.",
          "Ne t’approche pas du tonneau après minuit. Il connaît ton nom, maintenant."],
 "repetition": ["Encore toi ? Le tonneau ronflait encore à ton nom.",
                "Tu reviens vérifier le tonneau ? Moi, je fais semblant de ne pas regarder."]},
"Fouinar": {"espece": "weavile", "nom": "Fouinar",
 "accueil": "Chut ! Je cherche la caisse qui sent la Baie Oran… pas celle qui sent les pieds.",
 "cutscene": ["question", "Tu as senti ? Non ? Bon… fouille du regard, mais doucement."],
 "jour": ["Chut ! Je cherche la caisse qui sent la Baie Oran… pas celle qui sent les pieds.",
          "Mon flair trouve tout : les baies, les gemmes et les menteurs. Surtout les menteurs.",
          "Si Gloupti enquête, je gagne. Si je gagne, Gloupti enquête. Cercle parfait."],
 "nuit": ["La nuit, les odeurs mentent moins. Celle de la caisse du fond… dit la vérité. Laquelle ?",
          "Ne suis pas ton nez après minuit. Il suit les miennes, et les miennes suivent les caisses."],
 "repetition": ["Encore toi… Tu sens la baie, toi aussi ? Non ? Dommage.",
                "Tu tournes autour des caisses. Je tourne autour de toi. Équitable."]},
"Cradopaud": {"espece": "croagunk", "nom": "Cradopaud",
 "accueil": "Yo. Miaouss me propose un double des clés. Il a oublié que c’est moi qui ai changé la serrure.",
 "cutscene": ["happy", "La serrure ? Changée hier. Miaouss le découvrira demain. Suspense absolu."],
 "jour": ["Miaouss me propose un double des clés. Il a oublié que c’est moi qui ai changé la serrure.",
          "Ici, les portes s’ouvrent pour qui sait attendre. Ou pour qui sait crocheter.",
          "Le venin ? Juste pour les serrures récalcitrantes. Et les clients trop bruyants."],
 "nuit": ["La nuit, la serrure chante doucement. Je la laisse chanter. Elle est heureuse.",
          "Si Miaouss essaie sa clé ce soir… préviens les brasiers. Ils adorent le spectacle."],
 "repetition": ["Encore toi ? La serrure te reconnaît déjà. Elle te juge, mais gentiment.",
                "Tu reviens pour la clé ? Elle a peur de toi, la pauvre."]},
"Miaouss": {"espece": "meowth", "nom": "Miaouss",
 "accueil": "Bon, la clé ne tourne pas. Mais regarde un peu cette finition ! Quelle classe !",
 "cutscene": ["exclaim", "Une clé qui ne tourne pas, c’est un mystère. Et les mystères, ça se vend."],
 "jour": ["Bon, la clé ne tourne pas. Mais regarde un peu cette finition !",
          "Cradopaud a changé la serrure, paraît-il. Moi, je change d’avis : jamais.",
          "Une belle finition vaut mille serrures. Surtout celles des autres."],
 "nuit": ["Cette nuit, je graisserai la serrure. Ou les pattes de Cradopaud. À décider.",
          "Les clés brillent la nuit. Celle-ci brille… presque. Presque, c’est déjà quelque chose."],
 "repetition": ["Encore toi ? La clé a enfin tourné. Dans ma tête. C’est déjà ça.",
                "Tu reviens pour la finition ? Tout le monde revient pour la finition."]},
}

# Marché noir : PNJ sans nom (ent = slug espèce, hooks rajoutés par la scène).
ENTITES.update({
"koffing": {"espece": "koffing", "nom": "Smogo",
 "accueil": "Koffing ! …pardon, théière ! Ici on ne fait pas de bruit, on fait de la fumée discrète.",
 "cutscene": ["happy", "Bwoum… tu as vu ? Ma fumée a dessiné une clé. Encore un message."],
 "jour": ["Koffing ! …pardon, théière ! Ici on ne fait pas de bruit, on fait de la fumée discrète.",
          "La fumée du marché sent le soufre et le secret. Mon parfum préféré.",
          "Si un client tousse, c’est qu’il a trouvé une affaire. Ou ma fumée."],
 "nuit": ["La nuit, ma fumée grimpe au plafond et surveille les piliers. Utile. Et jolie.",
          "Ce soir je fume en chantant. Les caisses adorent."],
 "repetition": ["Encore toi ? Ma fumée t’a reconnu avant tes pas.",
                "Tu reviens respirer l’ambiance ? Littéralement ?"]},
"gastly": {"espece": "gastly", "nom": "Fantominus",
 "accueil": "Bwoaa… Pardon. Un fantôme qui bâille, c’est presque poli, ici.",
 "cutscene": ["exclaim", "Bouh ! …Désolé. Je m’entraîne à faire peur aux caisses. Ça marche."],
 "jour": ["Bwoaa… Pardon. Un fantôme qui bâille, c’est presque poli, ici.",
          "Je traverse les murs du marché pour raccourcir les files d’attente. Enfin, pour moi.",
          "Les caisses fermées, c’est mon plat préféré. Imaginer ce qu’il y a dedans."],
 "nuit": ["La nuit, je brille un peu plus fort. C’est mon heure de gloire gazeuse.",
          "Ce soir, je hante le couloir des tonneaux. Le tonneau ronfleur me connaît déjà."],
 "repetition": ["Encore toi… Tu sens le passage d’un habitué. Ou d’un fantôme bien élevé.",
                "Tu reviens pour le spectacle ? Je suis tout gaz, tout flamme."]},
"spiritomb": {"espece": "spiritomb", "nom": "Spiritomb",
 "accueil": "Cent huit âmes… et une seule qui parle, ce soir. Salutations, voyageur.",
 "cutscene": ["question", "Tu entends ? Ce sont mes clés qui murmurent. Elles choisissent leurs oreilles."],
 "jour": ["Cent huit âmes nattées ensemble… et c’est moi qui te parle. Quelle chance.",
          "On m’a scellé autrefois pour avoir trop parlé. Ici, parler est un commerce.",
          "Les fissures de ma prison laissent passer les secrets. Et les ragots."],
 "nuit": ["La nuit, mes âmes chantent. Le chœur est faux, mais solennel.",
          "Ce soir, une âme de plus voudrait sortir. Elle attend sa chance. Comme tout le monde."],
 "repetition": ["Te revoilà. Mes cent huit âmes débattent pour savoir si tu reviendras encore.",
                "Tu collectes les murmures ? Prends-en deux, le troisième est à moi."]},
"weezing": {"espece": "weezing", "nom": "Smogogo",
 "accueil": "Bwo-koff ! Deux têtes, deux avis, un seul marché. Bienvenue chez Smogogo.",
 "cutscene": ["happy", "La tête de gauche dit bonjour. Celle de droite dit… aussi bonjour. Miracle."],
 "jour": ["Bwo-koff ! Deux têtes, deux avis, un seul marché.",
          "Ma fumée chasse les curieux et attire les acheteurs. Talent naturel.",
          "Koffing est mon cousin. Il tousse moins, mais il rêve plus fort."],
 "nuit": ["La nuit, nos deux têtes fredonnent en canon. Les caisses applaudissent en dedans.",
          "Ce soir, je parfume le couloir. Personne ne saura ce qui se prépare."],
 "repetition": ["Encore toi ! La tête de gauche t’avait prédit. Celle de droite aussi.",
                "Tu reviens dans notre fumée ? Elle te garde au chaud."]},
"zubat": {"espece": "zubat", "nom": "Nosferapti",
 "accueil": "Attention, plafond bas et oreilles grandes : je t’ai entendu arriver avant de te voir.",
 "cutscene": ["exclaim", "Chuu… ! Pardon. Je teste mes cris. Les caisses adorent les avertissements sonores."],
 "jour": ["Je dors le jour, accroché au plafond. La nuit, je deviens… enfin, moi.",
          "Mes oreilles comptent les pas : clients, gardes, et Cradopaud qui change de serrure.",
          "Un plafond, c’est un salon pour qui sait s’y accrocher."],
 "nuit": ["À la tombée de la nuit, je décroche et je patrouille. C’est mon marché à moi aussi.",
          "Ce soir, je guide les égarés vers les bonnes caisses. Moyennant… rien. Amour du guidage."],
 "repetition": ["Encore toi ! Tes pas ont une odeur sonore reconnaissable.",
                "Tu reviens sous mon plafond ? Je t’y attendais, accroché."]},
"skuntank": {"espece": "skuntank", "nom": "Moufflair",
 "accueil": "Approche… non, reste là. Mon parfum annonce mon arrivée avant mes pattes.",
 "cutscene": ["happy", "Tu tiens bon ? Beaucoup abandonnent au premier jet. Tu es en acier."],
 "jour": ["Approche… non, reste là. Mon parfum annonce mon arrivée avant mes pattes.",
          "Je garde l’entrée des odeurs disputées. Personne ne conteste deux fois.",
          "Le marché sent le soufre ? C’est moi. Et le mystère, c’est moi aussi."],
 "nuit": ["La nuit, mon parfum devient un chemin. Suivez-le, chuchote-t-il. Suivez-le.",
          "Ce soir, je parfume la sortie. Les indésirables partent sans se retourner."],
 "repetition": ["Encore toi… et tu respires encore. Quel courage, quelle fidélité.",
                "Tu reviens humer les secrets ? Le nez fin, toi."]},
"dusclops": {"espece": "dusclops", "nom": "Téraclope",
 "accueil": "Mon corps est vide et mon œil unique voit tout. Surtout ce que tu caches.",
 "cutscene": ["question", "Hmm. Ton ombre a deux secondes d’avance sur toi. La mienne aussi. On s’entendra bien."],
 "jour": ["Mon corps est vide et mon œil unique voit tout. Surtout ce que tu caches.",
          "Je stocke les secrets comme d’autres stockent les gemmes. Au fond, sans bruit.",
          "Si la caisse de Corboss bouge encore, je saurai pourquoi. Je sais déjà."],
 "nuit": ["La nuit, mon œil brille dans le vide de mon torse. Phare des égarés.",
          "Ce soir, je garde la porte des absents. Ils passent toujours par là."],
 "repetition": ["Encore toi. Mon œil ne fatigue jamais, mais il se lasse des mêmes questions.",
                "Tu reviens vers le vide ? Il a une fascination pour toi."]},
"duskull": {"espece": "duskull", "nom": "Skelénox",
 "accueil": "Je… je ne file personne. Je flotte juste là où les gens se sentent suivis.",
 "cutscene": ["sweating", "Oh ! Tu m’as vu ? Je… je m’entraînais à ne pas être vu. Encore raté."],
 "jour": ["Je… je ne file personne. Je flotte juste là où les gens se sentent suivis.",
          "Mon crâne absorbe les sons utiles : serrures, caisses, et pas de Miaouss.",
          "Être petit et silencieux, c’est la meilleure des assurances ici-bas."],
 "nuit": ["La nuit, je deviens presque invisible. Presque. C’est frustrant, mais utile.",
          "Ce soir, je suis ton ombre bienveillante. Ne te retourne pas trop vite."],
 "repetition": ["Encore toi… Tu me pistes ou je te piste ? Mystère des deux côtés.",
                "Tu reviens ? Je flottais juste là. Toujours là, en fait."]},
"ekans": {"espece": "ekans", "nom": "Ékans",
 "accueil": "Ssss… Bienvenue, voyageur des dessous. Ici, les affaires siklent comme les serpents : bas.",
 "cutscene": ["question", "Le tonneau ronfle, les caisses glissent… Tout le marché est un serpent ce soir."],
 "jour": ["Ssss… Bienvenue, voyageur des dessous.",
          "Je sens les vibrations des caisses avant les marchands. Talent de sol.",
          "Les serpents du marché vendent des secrets à perte. Moi, je les vends au prix fort."],
 "nuit": ["La nuit, je serpente entre les stands et je compte les risques. Il y en a toujours un de plus.",
          "Ce soir, le sol lui-même semble écouter. Alors je parle bas. Comme toi, j’espère."],
 "repetition": ["Encore toi, ssss… Tu rampe mieux que tu ne le crois.",
                "Tu reviens vers le serpent ? Les affaires aussi rampent vers toi."]},
})

# Couloir de Rêverie : entités de couloir_pnj_data.lua (généré par construire_couloir.py).
ENTITES.update({
"Crocorible": {"espece": "krookodile", "nom": "Crocorible",
 "accueil": "Halte ! …Ah non, c’est toi. Le portail veille. Moi aussi. Circulation, les ptits.",
 "cutscene": ["exclaim", "Le premier qui court dans le couloir, je lui croque les baskets. C’est la règle."],
 "jour": ["Le portail veille. Moi aussi. Circulation, les ptits.",
          "Je garde le couloir parce que quelqu’un doit garder les couloirs.",
          "Les brasiers ronflent, les gardes veillent. Tout est sous contrôle."],
 "nuit": ["La nuit, le couloir chante. Je fais semblant de ne pas écouter.",
          "Ce soir, le portail cligne des yeux. Ne le fixe pas trop longtemps."],
 "repetition": ["Encore toi ? Circulation, les ptits. Enfin… passe, passe.",
                "Tu repasses souvent. Le couloir commence à te connaître."]},
"Baggaïd": {"espece": "scrafty", "nom": "Baggaïd",
 "accueil": "On garde le couloir. Toi, tu passes doucement. C’est tout.",
 "cutscene": ["question", "Doucement, j’ai dit. Les pierres ici ont des oreilles."],
 "jour": ["On garde le couloir. Toi, tu passes doucement.",
          "Mon pantalon de peau déteste la poussière des caisses. Le couloir est plus propre.",
          "Crocorible aboie, je grogne, le portail écoute. Équipe soudée."],
 "nuit": ["La nuit, le couloir devient un théâtre. Je joue les statues. Les statues gagnent toujours.",
          "Si tu touches aux brasiers cette nuit, ils ronfleront plus fort que moi."],
 "repetition": ["Encore toi… Doucement, toujours doucement.",
                "Tu repasses ? Le couloir te garde une place. De marbre."]},
"Lanssorien — endormi": {"espece": "dragapult", "nom": "Lanssorien",
 "accueil": "Zzz… encore cinq minutes… le portail est à moi… Zzz… tu disais ?",
 "cutscene": ["sweating", "…Cinq minutes… sauf si c’est important… les caisses peuvent attendre… Zzz."],
 "jour": ["Zzz… encore cinq minutes… le portail est à moi…",
          "Dormir sur un couloir, c’est un art. Je suis un artiste incompris.",
          "Si Crocorible demande, je suis éveillé. Méga éveillé. Zzz."],
 "nuit": ["La nuit, je dors plus fort. C’est ma façon de veiller.",
          "Ne réveille pas un Lanssorien qui rêve de caisses. Il les croit siennes."],
 "repetition": ["Zzz… encore toi… cinq minutes de plus… pour toi aussi…",
                "Tu repasses… je dors… tout est cohérent… Zzz."]},
"Cizayox": {"espece": "scizor", "nom": "Cizayox",
 "accueil": "Touche pas aux brasiers. Ils ronflent, et ils mordent.",
 "cutscene": ["question", "Mes pinces gardent le couloir. Et elles ont horreur des doigts curieux."],
 "jour": ["Touche pas aux brasiers. Ils ronflent, et ils mordent.",
          "Je coupe le vent, les rumeurs et les raccourcis. Dans cet ordre.",
          "Le couloir est une frontière. Je suis la frontière avec des pinces."],
 "nuit": ["La nuit, mes pinces brillent au feu des brasiers. Spectacle inclus, doigts exclus.",
          "Ce soir, la frontière ronfle en deux temps : brasiers, puis moi."],
 "repetition": ["Encore toi. Les pinces se souviennent. Les doigts aussi, paraît-il.",
                "Tu repasses ? La frontière t’a à l’œil."]},
"Dimoret": {"espece": "weavile", "nom": "Dimoret",
 "accueil": "Psst… une plume contre un secret, ça se négocie vite.",
 "cutscene": ["happy", "Psst… tu as entendu le tonneau ? Non ? Viens, je te raconte tout. Contre une plume."],
 "jour": ["Psst… une plume contre un secret, ça se négocie vite.",
          "Je vends des secrets la journée et je les rachète la nuit. Boucle complète.",
          "Fouinar fouille les caisses, moi je fouille les regards. Plus rentable."],
 "nuit": ["Psst… la nuit, les secrets portent des chapeaux. Je les reconnais tous.",
          "Ce soir, une plume vaut double. Le couloir est pleine lune de secrets."],
 "repetition": ["Encore toi… Une plume, un secret. On recommence ?",
                "Tu reviens négocier ? Le tarif secret a doublé. Pour toi."]},
"Escroco": {"espece": "krokorok", "nom": "Escroco",
 "accueil": "Le premier qui court dans le couloir, je lui croque les baskets.",
 "cutscene": ["exclaim", "Cours pas. Je croque. C’est mon travail et ma passion."],
 "jour": ["Le premier qui court dans le couloir, je lui croque les baskets.",
          "Je garde le passage avec Crocorible : lui aboie, moi je croque. Logique.",
          "Les baskets qui courent sentent la panique. La panique sent bon."],
 "nuit": ["La nuit, je croque les échos. Ils courent moins vite que les baskets.",
          "Ce soir, le couloir est à nous. Les coureurs, à la niche."],
 "repetition": ["Encore toi ? Tu marches bien, pour un habitué du croc.",
                "Tu repasses ? Je garde tes baskets à l’œil."]},
"Escroco 2": {"espece": "krokorok", "nom": "Escroco (second poste)",
 "accueil": "Moi aussi je croque les baskets. Double poste, double dentition.",
 "cutscene": ["question", "Tu connais l’autre Escroco ? Non ? Lui non plus, il paraît. Frères de poste."],
 "jour": ["Moi aussi je croque les baskets. Double poste, double dentition.",
          "Le couloir a deux extrémités et deux Escroco. Mathématique parfaite.",
          "Si tu cours entre nous deux… tu cours deux fois plus fort. Réfléchis."],
 "nuit": ["La nuit, on échange nos crocs contre des ronflements. C’est le deal.",
          "Ce soir, les deux postes ronflent en stéréo. Ambiance couloir garantie."],
 "repetition": ["Encore toi… L’autre poste te salue. Depuis son poste.",
                "Tu passes de l’un à l’autre ? Le couloir adore les retours."]},
"Mangriff": {"espece": "zangoose", "nom": "Mangriff",
 "accueil": "Si tu sens les griffes, c’est que t’as couru trop vite.",
 "cutscene": ["sweating", "Attention ! …Pardon. Réflexe de couloir. Je range les griffes."],
 "jour": ["Si tu sens les griffes, c’est que t’as couru trop vite.",
          "Séviper garde une extrémité, moi l’autre. Rivalité éternelle, service continu.",
          "Le couloir est propre quand je passe. Les traces de panique aussi s’effacent."],
 "nuit": ["La nuit, mes griffes dessinent des ombres sur les murs. Ne les suis pas.",
          "Ce soir, je compte les passages. Les coureurs paient double griffes."],
 "repetition": ["Encore toi… Tu marches à la bonne vitesse, maintenant.",
                "Tu repasses ? Les griffes se rangent toutes seules, promis."]},
"Séviper": {"espece": "seviper", "nom": "Séviper",
 "accueil": "On garde le couloir. Toi, tu passes doucement.",
 "cutscene": ["question", "Doucement… ma queue dessine des serpentins sur le sol. Marche dedans, doucement."],
 "jour": ["On garde le couloir. Toi, tu passes doucement.",
          "Mangriff râle à l’autre bout. Moi, je glisse. Chacun son style de garde.",
          "Les serpents du couloir ne mordent que les raccourcis."],
 "nuit": ["La nuit, je me déroule lentement le long du couloir. Lentement, mais sûrement.",
          "Ce soir, les pierres sont fraîches et les passages, silencieux. Comme il faut."],
 "repetition": ["Encore toi… Tu passes toujours aussi doucement. Bien.",
                "Tu repasses ? Le couloir te déroule le tapis. Littéralement."]},
})

# Visiteurs : espèces du catalogue sans entité fixe (spawnées la nuit
# par souterrain_scene, ou placées par l'utilisateur dans l'éditeur).
ESPECES = {
"furret": {"espece": "furret", "nom": "Fouinette",
 "accueil": "Oh ! Un visiteur ! Je passe toujours par le couloir le soir, c’est mon rituel.",
 "cutscene": ["happy", "Tu sens ? Le parfum du soir et des caisses. Mon chemin de ronde préféré."],
 "jour": ["Je serpente jusqu’à Rêverie et je reviens avant la nuit. Enfin, presque.",
          "Les passages étroits sont mon terrain de jeu. Et mon raccourci préféré.",
          "Un Fouinard… pardon, Fouinar… creuse les caisses. Moi, je creuse les chemins."],
 "nuit": ["Ce soir, je suis de passage au marché. Les caisses fermées me rendent curieuse.",
          "La nuit, mon long corps fait de la lumière une vague. Beau, non ?"],
 "repetition": ["Te revoilà ! Tu suis le même chemin que moi, on dirait.",
                "Encore toi… Le couloir du soir a ses habitués. Bienvenue au club."]},
"sandile": {"espece": "sandile", "nom": "Escroco (jeune)",
 "accueil": "Je mords les talons pour apprendre. C’est mon école, le couloir.",
 "cutscene": ["exclaim", "Aïe… pardon ! Je testais ton talon. Il est officiellement croqué."],
 "jour": ["Je mords les talons pour apprendre. C’est mon école, le couloir.",
          "Escroco mon grand frère garde le poste du sud. Moi, je garde les talons.",
          "Le sable du couloir sent les baskets neuves. Mon dessert préféré."],
 "nuit": ["La nuit, je rôde dans le couloir et je croque les ombres. Les talons aussi.",
          "Ce soir, je suis de passage. Mon premier marché, mes premières caisses."],
 "repetition": ["Encore toi ! Ton talon est plus dur qu’hier. Je progresse, tu progresses.",
                "Tu repasses devant mon poste ? Croque obligatoire, désolé."]},
"arbok": {"espece": "arbok", "nom": "Arbok",
 "accueil": "Ssss… Le motif sur ma poitrine te salue. Les serpents parlent bas, mais portent loin.",
 "cutscene": ["question", "Ressemblance, menace, avertissement… Mon motif change de sens selon qui regarde."],
 "jour": ["Ssss… Le motif sur ma poitrine te salue.",
          "Ékans glisse entre les stands ; moi, je statue le long des murs.",
          "Un Arbok qui se déploie, c’est une pancarte vivante : « Ici, on négocie. »"],
 "nuit": ["Cette nuit, mon motif brille plus fort dans la pénombre du marché.",
          "Ce soir, je passe entre les caisses comme une rivière. Silencieuse, et utile."],
 "repetition": ["Encore toi, ssss… Le motif te reconnaît. Rare honneur.",
                "Tu reviens vers le serpent roi ? Les affaires aussi rampent ici."]},
"toxicroak": {"espece": "toxicroak", "nom": "Coatox",
 "accueil": "Yo, du calme. Mon venin ne sort que pour les serrures… et les mauvais payeurs.",
 "cutscene": ["happy", "Touche pas aux joues. Les sacs empoisonnés, c’est pour les grandes occasions."],
 "jour": ["Yo, du calme. Mon venin ne sort que pour les serrures… et les mauvais payeurs.",
          "Cradopaud et moi, on surveille les toxines du marché. Travail d’équipe.",
          "Une grenouille respectable ne crie jamais. Elle gonfle. Nuance."],
 "nuit": ["Ce soir, je passe au marché pour affaires empoisonnées. Rien de personnel.",
          "La nuit, mon venin sent la menthe et la menace. Choisis ton parfum."],
 "repetition": ["Encore toi ? Tu respires encore, donc tout se passe bien.",
                "Tu reviens sous les sacs empoisonnés ? Ambiance garantie."]},
"tatsugiri": {"espece": "tatsugiri", "nom": "Tatsugiri",
 "accueil": "…Glou glou. Pardon, coutume des profondeurs. Ici, on se présente sans bulle.",
 "cutscene": ["happy", "Glou ! Tu as vu la bulle ? Elle dit bonjour à ta place."],
 "jour": ["…Glou glou. Pardon, coutume des profondeurs.",
          "On me traite de sushi ambulant. Moi, je traite les profondeurs de maison.",
          "Le couloir sent l’eau de source. Rêverie n’est pas si loin, alors."],
 "nuit": ["Ce soir, je remonte jusqu’au marché. Les caisses mouillent mes rêves.",
          "La nuit, je glisse sur l’humidité des pierres. Glissant, glauque, glorieux."],
 "repetition": ["Glou ! Encore toi. Ma bulle te reconnaît.",
                "Tu repasses dans mon courant ? Reste, l’eau est bonne."]},
"drapion": {"espece": "drapion", "nom": "Drapion",
 "accueil": "Ne t’approche pas par derrière. Ma queue pique les surprises avant les clients.",
 "cutscene": ["question", "Tu as compté mes pinces ? Trois paires. Chacune a une opinion sur toi."],
 "jour": ["Ne t’approche pas par derrière. Ma queue pique les surprises avant les clients.",
          "Je taille les caisses à ma mesure : largeur soigneusement mesurée, évidemment.",
          "Scorvol plane, moi je creuse. Le marché a besoin des deux airs."],
 "nuit": ["Ce soir, je passe au ras des stands. Les ombres se rangent sur mon passage.",
          "La nuit, ma queue tresse des signes que seuls les scorpions déchiffrent."],
 "repetition": ["Encore toi. Ma queue a déjà étalonné ton pas.",
                "Tu reviens sous les pinces ? Elles ont pris des notes."]},
"haunter": {"espece": "haunter", "nom": "Spectrum",
 "accueil": "Héhéhé… Un visiteur ! Je suis la version qui rit de Fantominus. Enchanté.",
 "cutscene": ["exclaim", "Bouh ! …Tu sursautes bien. J’adore. Fantominus bâille, moi je triomphe."],
 "jour": ["Héhéhé… Un visiteur ! Je suis la version qui rit de Fantominus.",
          "Je traverse les caisses pour vérifier qu’elles sont pleines. Contrôle qualité spectral.",
          "Ectoplasma est mon idole. Un jour, je rirai comme lui. Plus fort."],
 "nuit": ["Ce soir, le marché est mon terrain de rires. Les tonneaux ronflent, je ricane.",
          "La nuit, je passe entre les piliers en fredonnant des chansons d’Ectoplasma."],
 "repetition": ["Te revoilà ! Ton sursaut est devenu un rituel. J’aime les rituels.",
                "Encore toi… Fantominus dort, moi je veille à ton arrivée."]},
"misdreavus": {"espece": "misdreavus", "nom": "Feuforêve",
 "accueil": "Tu… tu me vois ? Tant mieux. Je flotte entre les stands pour mieux entendre les secrets.",
 "cutscene": ["question", "Chuu… Si je touche tes peurs, elles deviennent douces. C’est un service."],
 "jour": ["Je flotte entre les stands pour mieux entendre les secrets.",
          "Mes cheveux chantent quand les caisses mentent. Écoute bien.",
          "Magirêve, mon évolution, garde la tour des chapeaux. Moi, je garde les couloirs."],
 "nuit": ["Ce soir, je suis de passage au marché. Les gemmes de Ténéfix fredonnent avec moi.",
          "La nuit, mes mèches s’éclairent comme des veilleuses. Suis-moi, doucement."],
 "repetition": ["Encore toi… Mes cheveux chantent encore plus fort en te voyant.",
                "Tu reviens écouter les secrets ? Ils te reconnaissent déjà."]},
"mismagius": {"espece": "mismagius", "nom": "Magirêve",
 "accueil": "Bienvenue, petit rêveur. Mon chapeau de sorcière connaît toutes les nuits du marché.",
 "cutscene": ["happy", "Abracadabra… Non, je plaisante. Mais j’aurais pu."],
 "jour": ["Bienvenue, petit rêveur. Mon chapeau de sorcière connaît toutes les nuits du marché.",
          "Je psalmodie des incantations douces. Les caisses s’ouvrent presque toutes seules.",
          "Feuforêve court les couloirs ; moi, je préside aux grandes nuits."],
 "nuit": ["Ce soir, je passe au marché en majesté. Les gemmes se mettent à scintiller.",
          "La grande nuit est mon élément. Les chapeaux s’inclinent. Les secrets aussi."],
 "repetition": ["Te revoilà, petit rêveur. Le marché garde ta silhouette en mémoire.",
                "Encore toi… Mon chapeau te salue. Il ne salue pas tout le monde."]},
"golbat": {"espece": "golbat", "nom": "Nosferalto",
 "accueil": "Chuu ! …Pardon pour le cri. Nosferapti s’est fait les oreilles, moi je me suis fait la voix.",
 "cutscene": ["exclaim", "Chuuu ! Voilà. L’écho du couloir approuve. Les caisses tremblent, c’est bon signe."],
 "jour": ["Chuu ! …Pardon pour le cri. Nosferapti s’est fait les oreilles, moi je me suis fait la voix.",
          "Je dors tête en bas au plafond du couloir. Le marché ronfle en dessous de moi.",
          "Crobat, mon évolution, vole entre les piliers comme un patron. J’apprends."],
 "nuit": ["Ce soir, je patrouille au plafond du marché. Les caisses n’ont qu’à bien se tenir.",
          "La nuit venue, mon cri aigu réveille les tonneaux. Le ronfleur proteste en chantant."],
 "repetition": ["Chuu ! Encore toi. Tes pas résonnent dans mon plafond.",
                "Tu repasses sous mes ailes ? Le couloir te garde au chaud."]},
"crobat": {"espece": "crobat", "nom": "Nostenfer",
 "accueil": "Le patron du ciel nocturne descend rarement. Tu as de la chance, visiteur.",
 "cutscene": ["happy", "Quatre ailes, zéro bruit. Regarde bien : je suis déjà parti… et déjà revenu."],
 "jour": ["Le patron du ciel nocturne descend rarement. Tu as de la chance, visiteur.",
          "Nosferapti dort, Nosferalto crie, moi… je plane. Chacun son poste dans le ciel.",
          "Les piliers du couloir sont mes branches. Le marché, mon arbre entier."],
 "nuit": ["Ce soir, je survole le marché en silence. Les stands retiennent leur souffle.",
          "La nuit est mon bureau. Les caisses sont mes dossiers. Classés."],
 "repetition": ["Te revoilà. Mon vol silencieux te reconnaît à l’odeur du pas.",
                "Encore toi… Le patron te laisse passer. C’est un honneur rare."]},
"dusknoir": {"espece": "dusknoir", "nom": "Noctunoir",
 "accueil": "Je reviens d’un long voyage entre les portes. Ici, les portes ne mènent qu’à Rêverie. Reposant.",
 "cutscene": ["question", "Mon antenne capte les passages. Le tien… hésite entre deux couloirs."],
 "jour": ["Je reviens d’un long voyage entre les portes. Ici, les portes ne mènent qu’à Rêverie.",
          "Téraclope garde les secrets au fond. Moi, je les escorte jusqu’à la sortie.",
          "Skelénox file les clients tout doux, moi je les guide tout court."],
 "nuit": ["Ce soir, je passe au marché en manteau de nuit. Les fantômes se rangent.",
          "La nuit, mon antenne fait des étincelles douces. Suivez la lumière, doucement."],
 "repetition": ["Encore toi. Mon antenne t’a déjà guidé hier. Le chemin te connaît.",
                "Tu repasses entre les portes ? Je veille à ce que tu ressortes du bon côté."]},
"drifloon": {"espece": "drifloon", "nom": "Baudrive",
 "accueil": "Je flotte parce que le sol est trop triste. Tu veux que je te raconte ?",
 "cutscene": ["happy", "Hihihi ! Mon filou de filin… Si tu tires dessus, je pars en ballade."],
 "jour": ["Je flotte parce que le sol est trop triste. Tu veux que je te raconte ?",
          "Grodrive plane plus haut que moi. Moi, je plane au ras des caisses.",
          "Les enfants de Rêverie me confondent avec des ballons. Je ne dément jamais."],
 "nuit": ["Ce soir, je passe au marché comme un souhait qui flotte. Ne souhaite rien de fou.",
          "La nuit, mon filin scintille entre les piliers. Suis-le, il connaît le chemin."],
 "repetition": ["Te revoilà ! Mon filin t’a dessiné une boucle de retrouvailles.",
                "Encore toi… Je flotte toujours au même endroit. Par confort."]},
"drifblim": {"espece": "drifblim", "nom": "Grodrive",
 "accueil": "Je plane au-dessus des couloirs. De là-haut, les marchés ressemblent à des jouets. Magnifiques.",
 "cutscene": ["exclaim", "Magnifique, non ? Le marché vu d’en haut… et Baudrive tout petit, tout fier."],
 "jour": ["Je plane au-dessus des couloirs. De là-haut, les marchés ressemblent à des jouets.",
          "Baudrive flotte au ras des caisses ; moi, je surveille l’ensemble. Ensemble, on couvre tout.",
          "Le vent du couloir me pousse doucement. Je le laisse faire."],
 "nuit": ["Ce soir, je passe au marché en pleine lune de soufre. Les brasiers me saluent.",
          "La nuit, mon ombre couvre les stands. Rien ne bouge sans mon accord."],
 "repetition": ["Te revoilà, petit visiteur du sol. De là-haut, je te reconnais.",
                "Encore toi… Baudrive aussi t’a repéré. Il flotte de joie."]},
"medicham": {"espece": "medicham", "nom": "Charmina",
 "accueil": "Salutations. Je sens ton aura d’ici… elle a l’odeur des bonnes affaires prudentes.",
 "cutscene": ["question", "Ton chakra hésite entre deux stands. Intéressant. Lequel t’appellera ce soir ?"],
 "jour": ["Salutations. Je sens ton aura d’ici… elle a l’odeur des bonnes affaires prudentes.",
          "Je médite entre les caisses. Les murmures du marché entrent mieux en silence.",
          "Une aura détendue achète mieux. Respire. Le marché fait le reste."],
 "nuit": ["Ce soir, ton aura brille plus fort que les gemmes de Ténéfix. Impressionnant.",
          "La nuit, je lis les auras comme des cartes. La tienne m’invite à rester."],
 "repetition": ["Te revoilà. Ton aura a mûri entre nos deux rencontres. Bien.",
                "Encore toi… La méditation du marché te reconnaît."]},
"litwick": {"espece": "litwick", "nom": "Funécire",
 "accueil": "Tiens-toi près de ma flamme… elle chauffe les mains et les secrets.",
 "cutscene": ["happy", "Miaou… je plaisante. Ma flamme danse quand les caisses sont pleines. Regarde !"],
 "jour": ["Tiens-toi près de ma flamme… elle chauffe les mains et les secrets.",
          "Je vis près de la Tour des Cieux, mais le marché sent meilleur : soufre et beurre.",
          "Mélancolux veille sur les lampes mortes. Moi, je veille sur les miennes."],
 "nuit": ["Ce soir, ma flamme est bleue comme jamais. C’est bon signe. Ou mauvais. Les deux.",
          "La nuit, je guide les égarés entre les piliers. Ma lumière ne tremble jamais."],
 "repetition": ["Encore toi ! Ma flamme te salue en bleu. C’est son bonjour officiel.",
                "Tu reviens te chauffer ? Les secrets aussi aiment la chaleur."]},
"lampent": {"espece": "lampent", "nom": "Mélancolux",
 "accueil": "…Les âmes perdues suivent ma lampe. Toi, tu suis les bonnes affaires. Chacun sa lumière.",
 "cutscene": ["question", "Tu sens l’odeur de cire chaude ? C’est mon parfum de deuil joyeux."],
 "jour": ["…Les âmes perdues suivent ma lampe. Toi, tu suis les bonnes affaires.",
          "Funécire brûle gaiement, Lugulabre illumine. Moi, je veille entre les deux.",
          "Une lampe noire au marché, c’est un phare pour les clients égarés."],
 "nuit": ["Ce soir, ma flamme éclaire les visages louches avec tendresse. Et précision.",
          "La nuit, je deviens le réverbère du marché. Les ombres achètent mieux sous ma lumière."],
 "repetition": ["Encore toi… Ma lampe te reconnaît à ta silhouette de client fidèle.",
                "Tu repasses sous ma lumière ? Elle te va très bien."]},
"chandelure": {"espece": "chandelure", "nom": "Lugulabre",
 "accueil": "Approchez, approchez… Mes flammes hypnotisent, mais rassurez-vous : elles ne mordent que les secrets.",
 "cutscene": ["happy", "Regarde mes bras danser… Le marché entier retient son souffle. C’est normal."],
 "jour": ["Approchez, approchez… Mes flammes hypnotisent doucement les clients pressés.",
          "Funécire est la bougie, Mélancolux la lampe, moi : le lustre du marché.",
          "Mes quatre flammes aspirent les hésitations. Les affaires décidées restent."],
 "nuit": ["Ce soir, je passe au marché en lustre souverain. Les stands se penchent.",
          "La nuit, mes flammes bleues dessinent des constellations sur les piliers."],
 "repetition": ["Te revoilà… Mes flammes se souviennent de ton hésitation. Elle a fondu entre-temps.",
                "Encore toi… Le lustre du marché te salue avec quatre flammes."]},
"armaldo": {"espece": "armaldo", "nom": "Armaldo",
 "accueil": "Un fossile au marché noir ? Les lames anciennes valent de l’or. Les vivantes aussi, paraît-il.",
 "cutscene": ["question", "Ma lame a cent millions d’années et toujours la même opinion : avance."],
 "jour": ["Un fossile au marché noir ? Les lames anciennes valent de l’or.",
          "Je taille les caisses comme des roches. Au marteau, au burin, au doute.",
          "Scorvol plane, Drapion creuse, moi je tranche. Le marché est un artisanat complet."],
 "nuit": ["Ce soir, je passe au marché en armure complète. Les ombres me saluent au garde-à-vous.",
          "La nuit, mes lames luisent au feu des brasiers. Le vieux métal chante doucement."],
 "repetition": ["Encore toi. Ma lame t’a gravé dans la pierre des habitués.",
                "Tu repasses devant le fossile ? L’histoire te fait un signe de tête."]},
"banette": {"espece": "banette", "nom": "Branette",
 "accueil": "Ma bouche cousue garde les secrets… jusqu’à ce qu’elle décide de les coudre ailleurs.",
 "cutscene": ["exclaim", "Tu as vu mes fermetures éclairs ? Chacune pend un secret. Tires-en une, si tu oses."],
 "jour": ["Ma bouche cousue garde les secrets… jusqu’à ce qu’elle décide de les coudre ailleurs.",
          "On m’a jetée comme une poupée. Ici, on me collectionne. Progrès.",
          "Mes fermetures grincent quand les clients mentent. Écoute bien."],
 "nuit": ["Ce soir, je passe au marché en robe de nuit déchirée. Les aiguilles m’accompagnent.",
          "La nuit, mes fils scintillent entre les piliers. Suis-les… ou pas."],
 "repetition": ["Encore toi… Ma bouche cousue te reconnaît à ta démarche de curieux.",
                "Tu reviens vers la poupée ? Elle t’a cous un petit mot."]},
"garbodor": {"espece": "garbodor", "nom": "Miasmax",
 "accueil": "Bwaaa… Bienvenue au sommet de la décharge ! Ici, les déchets sont des trésors en attente.",
 "cutscene": ["happy", "Regarde mes bras-jouets ! Un bras fait l’ascenseur, l’autre fait la boutique."],
 "jour": ["Bwaaa… Bienvenue au sommet de la décharge ! Ici, les déchets sont des trésors en attente.",
          "Turbine trie mes restes. Moi, je trie les occasions. Travail de famille.",
          "Ce que le marché jette le jour, je le vends la nuit. Sans casse, sans vergogne."],
 "nuit": ["Ce soir, je passe au marché en pleine odeur de gloire. Les caisses applaudissent du dedans.",
          "La nuit, mes tuyaux sifflent des airs de décharge. Les tonneaux ronflent en chœur."],
 "repetition": ["Encore toi ! Ma décharge te réserve toujours un trésor.",
                "Tu repasses au sommet ? Turbine t’a gardé une trouvaille."]},
"trubbish": {"espece": "trubbish", "nom": "Turbine",
 "accueil": "Coucou ! Je trie les affaires du marché. Les bonnes affaires vont à Miasmax, les rigolotes restent pour moi !",
 "cutscene": ["exclaim", "Regarde ! J’ai trouvé une clé dans une pomme de pin ! Non… dans une caisse. Presque pareil !"],
 "jour": ["Coucou ! Je trie les affaires du marché. Les rigolotes restent pour moi !",
          "Miasmax garde les trésors, moi je garde les blagues. Équilibre familial.",
          "Les caisses du marché sentent le soufre et la confiture. Mon régime idéal."],
 "nuit": ["Ce soir, je suis de passage au marché avec Miasmax. On trie, on rigole, on recommence.",
          "La nuit, je brille presque dans le noir. Presque. Le soufre est mon meilleur ami."],
 "repetition": ["Te revoilà ! J’ai gardé une affaire rigolote pour toi. La voici : tu es revenu !",
                "Encore toi… Ma trouvaille du jour t’attendait. Une pomme de pin. Presque."]},
}

# Rotation des nuits : visiteurs spawnés à l'entrée du marché (3-4 par nuit).
# nuit = JourneeVille % 7 + 1. Les points de spawn sont dans le générateur Lua.
NUITS = [
 ["garbodor", "trubbish", "drifloon"],
 ["haunter", "misdreavus", "golbat"],
 ["medicham", "litwick", "drapion", "crobat"],
 ["lampent", "banette", "arbok"],
 ["chandelure", "armaldo", "dusknoir"],
 ["mismagius", "drifblim", "toxicroak"],
 ["furret", "sandile", "tatsugiri"],
]

# ---------------------------------------------------------------- ÉMETTEUR
# ---------------------------------------------------------------- VARIANTES MISSION/PRIME
# 10e variante par PNJ (note 1.0.3 §5) : jouée quand une mission ou une prime
# active du joueur vise ce PNJ (Cible = son espèce, ou NomCible = son nom).
# Textes uniques pour les personnages clés ; repli personnalisé sinon.
MISSIONS_PERSO = {
"Corboss": ["Hé ! Une prime qui te vise ? Alors écoute bien : ici, les Méga-Gemmes se paient en Black Tickets, jamais en Poké. Gagne-les aux tableaux, et reviens me voir."],
"Ectoplasma": ["Tu cours après une prime ? Dans l’ombre, les affaires se font vite… et discrètement. Un Cristal Z paie parfois mieux qu’une récompense."],
"Mimiqui": ["T’as une prime sur la tête… de quelqu’un d’autre ? Les caisses, ça se mérite. Et les boîtes scellées aussi. Psst."],
"Crocorible": ["Halte ! …Ah non, c’est toi. Le portail veille. Moi aussi. Si c’est ton nom sur l’affiche de prime, circulation — mais plus lentement."],
"Escroco": ["Encore toi ? Si ton nom est sur une prime, je te croque les baskets deux fois plus fort. C’est la règle."],
"Escroco 2": ["Le chef dit de te laisser passer. Moi, je dis que tes baskets méritent une petite morsure quand même."],
"Baggaïd": ["Une prime, hein ? Garde la capuche basse et les poches pleines. C’est tout ce que je sais faire."],
"Cornebre": ["Psst… une prime sur moi ? Chuuut. Ça se discute entre caisses, loin des oreilles."],
"Roublenard": ["Une gemme contre un plan… et une prime contre des renseignements. Marché conclu ?"],
"Scorvol": ["Si la prime parle d’un lac, méfie-toi : mon plan s’arrête toujours au milieu."],
"Tenefix": ["Ma gemme est déjà dans ta poche ? Alors la prime aussi, sans doute."],
"Farfuret": ["Le premier qui touche à la prime nettoie la salle. …D’accord, toi tu peux toucher. Vite."],
"Gloupti": ["Une prime ? Si c’est pour une caisse de pommes, j’enquête. Pour goûter, surtout."],
"CornebreGuet": ["Tu vois le tonneau ? Si ta prime le réveille, cours. Ou paie double."],
"Fouinar": ["Je cherche la caisse qui sent la Baie Oran. Si ta prime sent pareil… on est faits pour s’entendre."],
"Cradopaud": ["Miaouss vend des doubles des clés. Moi, j’ai changé la serrure. Ta prime, elle, entre par la porte, comme tout le monde."],
"Miaouss": ["La clé ne tourne pas, mais regarde cette finition ! Une prime bien faite, c’est pareil : faut la tourner dans le bon sens."],
}

def _mission_defaut(nom):
    return [f"Tu as une mission ou une prime qui me vise, {nom} ? Alors on a les yeux sur toi. Fais ton travail, et reviens me voir : je saurai si c’est réussi."]

def remplir_missions():
    for cle, e in ENTITES.items():
        if not e.get("mission"):
            e["mission"] = MISSIONS_PERSO.get(cle) or _mission_defaut(e.get("nom") or cle)
    for cle, e in ESPECES.items():
        if not e.get("mission"):
            e["mission"] = MISSIONS_PERSO.get(cle) or _mission_defaut(e.get("nom") or cle)

def lua_str(s):
    return json.dumps(str(s), ensure_ascii=False)

def emit_entry(e):
    parts = [f"espece = {lua_str(e['espece'])}", f"accueil = {lua_str(e['accueil'])}"]
    if e.get("cutscene"):
        parts.append(f"cutscene = {{ {lua_str(e['cutscene'][0])}, {lua_str(e['cutscene'][1])} }}")
    for champ in ("jour", "nuit", "repetition", "mission"):
        vals = e.get(champ) or []
        if vals:
            inner = ", ".join(lua_str(v) for v in vals)
            parts.append(f"{champ} = {{ {inner} }}")
    return "{ " + ", ".join(parts) + " }"

LUA_FONCTIONS = '''
local function journee()
  SV.Destiny = SV.Destiny or {}
  return math.max(0, math.floor(tonumber(SV.Destiny.JourneeVille) or 0))
end

function dialogues.NuitActuelle()
  return (journee() % 7) + 1
end

function dialogues.VisiteurCeSoir(espece)
  if espece == nil then return false end
  local liste = dialogues.NUITS[dialogues.NuitActuelle()]
  if liste == nil then return false end
  for _, v in ipairs(liste) do
    if v.espece == espece then return true end
  end
  return false
end

-- Choisit la réplique suivante pour une conversation avec un PNJ.
-- Retour : nil si aucune donnée (l'appelant garde son texte de repli),
-- sinon { premiere = bool, emote = string|nil, lignes = {texte, ...} }.
-- 1re conversation : ligne de cutscene (avec son emote) puis accueil.
-- Ensuite, par priorité : contextes (topics), variante « mission » si une
-- mission/prime active vise ce PNJ, variantes « nuit » si l'espèce est
-- visiteuse cette nuit, variantes « jour » les 4 premiers échanges, puis
-- répétitions ;
-- rotation dans chaque pool : jamais deux fois la même ligne de suite.
local function contexte_ok(c)
  local cond = c.cond
  if cond == 'a_parle_a' then
    local d = SV.Destiny.Compteurs or {}
    return (math.floor(tonumber(d[c.ent]) or 0)) >= (c.min or 1)
  elseif cond == 'a_vu_scene' then
    local vues = SV.Destiny.ScenesVues or {}
    local prefixe = c.scene .. '@'
    for k in pairs(vues) do
      if string.sub(tostring(k), 1, #prefixe) == prefixe then return true end
    end
    return false
  elseif cond == 'partenaire' then
    local ok, nb = pcall(function() return GAME:GetPlayerPartyCount() end)
    return ok and nb ~= nil and nb > 1
  elseif cond == 'premiere_nuit' then
    return journee() == 0
  end
  return false
end

-- Mission/prime active visant ce PNJ : lit l'état persisté des tableaux
-- (SV.Destiny.Missions[<cle>].Active, cf. missions_quotidiennes.lua).
local function mission_visee(e, cle)
  local d = SV.Destiny.Missions
  if type(d) ~= 'table' then return nil end
  for _, k in ipairs({ 'PrimesGuilde', 'MarcheNoir', 'Reverie' }) do
    local tab = d[k]
    local m = type(tab) == 'table' and tab.Active or nil
    if type(m) == 'table' and (m.Etat == 'en_cours' or m.Etat == 'reussie') then
      if m.Cible ~= nil and e.espece ~= nil and m.Cible == e.espece then return m end
      if m.NomCible ~= nil and m.NomCible == cle then return m end
    end
  end
  return nil
end

function dialogues.Choisir(ent, espece)
  local e = dialogues.ENTITES[ent]
  if e == nil and espece ~= nil then e = dialogues.ESPECES[espece] end
  if e == nil then return nil end
  SV.Destiny = SV.Destiny or {}
  SV.Destiny.Dialogues = SV.Destiny.Dialogues or {}
  local cle = ent or espece
  local n = math.floor(tonumber(SV.Destiny.Dialogues[cle]) or 0) + 1
  SV.Destiny.Dialogues[cle] = n
  if not SV.Destiny.Compteurs then SV.Destiny.Compteurs = {} end
  SV.Destiny.Compteurs[cle] = (math.floor(tonumber(SV.Destiny.Compteurs[cle]) or 0)) + 1
  if n == 1 then
    local lignes = {}
    if e.cutscene ~= nil then
      lignes[#lignes + 1] = e.cutscene[2]
    end
    lignes[#lignes + 1] = e.accueil
    return { premiere = true, emote = e.cutscene and e.cutscene[1] or nil, lignes = lignes }
  end
  local ctxs = dialogues.CONTEXTES and (dialogues.CONTEXTES[cle] or dialogues.CONTEXTES[espece]) or nil
  if ctxs then
    for _, c in ipairs(ctxs) do
      if contexte_ok(c) then
        local pool = c.lignes
        local res2 = { premiere = false, lignes = { pool[((n - 2) % #pool) + 1] } }
        if c.emote then res2.emote = c.emote end
        return res2
      end
    end
  end
  if e.mission ~= nil and #e.mission > 0 and mission_visee(e, cle) ~= nil then
    local poolm = e.mission
    return { premiere = false, emote = 'exclaim', lignes = { poolm[((n - 2) % #poolm) + 1] } }
  end
  local visiteur = dialogues.VisiteurCeSoir(e.espece)
  local pool = nil
  if visiteur and e.nuit ~= nil and #e.nuit > 0 then
    pool = e.nuit
  elseif n <= 4 and e.jour ~= nil and #e.jour > 0 then
    pool = e.jour
  elseif e.repetition ~= nil and #e.repetition > 0 then
    pool = e.repetition
  else
    pool = e.jour
  end
  if pool == nil or #pool == 0 then return nil end
  local res = { premiere = false, lignes = { pool[((n - 2) % #pool) + 1] } }
  if visiteur then res.emote = 'exclaim' end
  return res
end

'''

def generer_lua():
    remplir_missions()
    out = []
    out.append("-- Produit par tools/generer_dialogues_pnj.py — NE PAS ÉDITER À LA MAIN")
    out.append("-- Textes éditables dans le générateur (catalogue ENTITES/ESPECES/NUITS).")
    out.append("-- Dialogues des PNJ du Marché noir et du couloir de Rêverie :")
    out.append("-- accueil (1re rencontre + mini-cinématique), variantes de jour,")
    out.append("-- variantes de nuit (visiteur de la nuit), répétitions, variante")
    out.append("-- mission/prime (10e variante, quand une prime vise ce PNJ).")
    out.append("-- Compteurs persistés dans SV.Destiny.Dialogues ;")
    out.append("-- nuit du marché = JourneeVille % 7 + 1 (rotation NUITS ci-dessous).")
    out.append("-- Lu par souterrain_scene.lua (Marché noir) et couloir_scene.lua.")
    out.append("")
    out.append("local dialogues = {}")
    out.append("")
    out.append("dialogues.ENTITES = {")
    for cle, e in ENTITES.items():
        out.append(f"  [{lua_str(cle)}] = {emit_entry(e)},")
    out.append("}")
    out.append("")
    out.append("dialogues.ESPECES = {")
    for cle, e in ESPECES.items():
        out.append(f"  [{lua_str(cle)}] = {emit_entry(e)},")
    out.append("}")
    out.append("")
    out.append("dialogues.CONTEXTES = {")
    for cle, ctxs in CONTEXTES.items():
        morceaux = []
        for c in ctxs:
            champs = [f"cond = {lua_str(c['cond'])}"]
            if c.get("ent"): champs.append(f"ent = {lua_str(c['ent'])}")
            if c.get("min"): champs.append(f"min = {c['min']}")
            if c.get("scene"): champs.append(f"scene = {lua_str(c['scene'])}")
            if c.get("emote"): champs.append(f"emote = {lua_str(c['emote'])}")
            champs.append("lignes = { " + ", ".join(lua_str(v) for v in c["lignes"]) + " }")
            morceaux.append("{ " + ", ".join(champs) + " }")
        out.append(f"  [{lua_str(cle)}] = {{ {', '.join(morceaux)} }},")
    out.append("}")
    out.append("")
    nuits_txt = ", ".join(f"[{i}] = {lua_str(s)}" for i, s in enumerate(PARTENAIRE["nuits"], start=1))
    out.append(f"dialogues.PARTENAIRE = {{ nuits = {{ {nuits_txt} }}, defaut = {lua_str(PARTENAIRE['defaut'])} }}")
    out.append("")
    out.append("dialogues.ENT_PAR_ESPECE = { " + ", ".join("[%s] = %s" % (lua_str(k), lua_str(v)) for k, v in ENT_PAR_ESPECE.items()) + " }")
    out.append("dialogues.SPECTATEUR = { " + ", ".join(lua_str(s) for s in SPECTATEUR) + " }")
    out.append("")
    out.append("dialogues.NUITS = {")
    for i, nuit in enumerate(NUITS, start=1):
        items = ", ".join(
            "{ espece = %s, nom = %s }" % (lua_str(s), lua_str(ESPECES[s]["nom"]))
            for s in nuit)
        out.append(f"  [{i}] = {{ {items} }},")
    out.append("}")
    out.append("")
    out.append("-- Points d'entrée sud du marché noir (spawn des visiteurs de la nuit).")
    out.append("dialogues.POINTS_VISITEURS = { {264, 376}, {312, 392}, {360, 392}, {408, 376} }")
    placed = places_depuis_disposition()
    plans = plan_des_nuits(placed)
    scenes = scenes_resolues(placed)
    out.append("")
    out.append("dialogues.DISPOSITION_NUIT = {")
    for n in range(1, 8):
        pl = plans[n]
        absents = ", ".join(lua_str(a) for a in pl["absents"])
        vits = ", ".join("{ espece = %s, nom = %s, x = %d, y = %d }" % (lua_str(v["espece"]), lua_str(v["nom"]), v["x"], v["y"]) for v in pl["visiteurs"])
        deps = ", ".join("{ ent = %s, x = %d, y = %d }" % (lua_str(d["ent"]), d["x"], d["y"]) for d in pl["deplacements"])
        prom = pl.get("promeneur")
        if prom:
            pts = ", ".join("{ %d, %d }" % (x, y) for x, y in prom["points"])
            prom_s = "{ ent = %s, points = { %s } }" % (lua_str(prom["ent"]), pts)
        else:
            prom_s = "nil"
        out.append(f"  [{n}] = {{ absents = {{ {absents} }}, visiteurs = {{ {vits} }}, deplacements = {{ {deps} }}, promeneur = {prom_s} }},")
    out.append("}")
    out.append("")
    def emit_scene(sc):
        vers = []
        for ver in sc["versions"]:
            lignes = ", ".join("{ %s, %s, %s }" % (lua_str(qui), lua_str(em), lua_str(tx)) for qui, em, tx in ver)
            vers.append("{ " + lignes + " }")
        return "{ id = %s, a = %s, b = %s, x = %d, y = %d, rayon = %d, versions = { %s } }" % (
            lua_str(sc["id"]), lua_str(sc["a"]), lua_str(sc["b"]), sc["x"], sc["y"], sc.get("rayon", 64), ", ".join(vers))
    out.append("dialogues.SCENES = {")
    for sc in scenes:
        out.append(f"  {emit_scene(sc)},")
    out.append("}")
    out.append("")
    out.append("dialogues.SCENES_COULOIR = {")
    for sc in SCENES_COULOIR:
        out.append(f"  {emit_scene(sc)},")
    out.append("}")
    out.append("dialogues.SCENES_TABLES = {")
    for tb in groupes_tables(placed):
        vers = []
        for ver in tb["versions"]:
            lignes = ", ".join("{ %s, %s, %s }" % (lua_str(e), lua_str(em), lua_str(tx)) for e, em, tx in ver)
            vers.append("{ " + lignes + " }")
        memb = ", ".join(lua_str(e) for e in tb["membres"])
        out.append("  { id = %s, membres = { %s }, x = %d, y = %d, rayon = %d, versions = { %s } }," % (lua_str(tb["id"]), memb, tb["x"], tb["y"], tb["rayon"], ", ".join(vers)))
    out.append("}")
    out.append(LUA_FONCTIONS)
    out.append(LUA_SCENE_HELPERS)
    out.append("return dialogues")
    LUA_OUT.write_text("\n".join(out) + "\n", encoding="utf-8")

def fmt_entree(titre, cle, e, rows):
    rows.append(f"### {titre} — `{cle}`")
    rows.append("")
    if e.get("cutscene"):
        rows.append(f"- **Cutscene 1ʳᵉ rencontre** (emote `{e['cutscene'][0]}`) : « {e['cutscene'][1]} »")
    rows.append(f"- **Accueil (1ʳᵉ conversation)** : « {e['accueil']} »")
    for label, champ in (("Variantes de jour", "jour"),
                         ("Variantes de nuit (visiteur de la nuit)", "nuit"),
                         ("Si on revient (répétition)", "repetition"),
                         ("Variante mission/prime (10ᵉ)", "mission")):
        vals = e.get(champ) or []
        if vals:
            rows.append(f"- **{label}** :")
            for i, v in enumerate(vals, start=1):
                rows.append(f"  {i}. « {v} »")
    rows.append("")

def generer_md():
    remplir_missions()
    cat = {}
    catj = EDITEUR / "catalogue.json"
    if catj.exists():
        for e in json.load(open(catj, encoding="utf-8")):
            if e.get("type") == "pokemon" and e.get("espece"):
                cat[e["espece"]] = e
    rows = []
    rows.append("# Dialogues des PNJ — Marché noir & couloir de Rêverie")
    rows.append("")
    rows.append("Liste complète des textes joués quand le joueur interagit avec les PNJ,")
    rows.append("générée par `tools/generer_dialogues_pnj.py` (source des textes : le")
    rows.append("catalogue du générateur ; diffusion en jeu :")
    rows.append("`game/Data/Script/destiny/dialogues_pnj_data.lua`).")
    rows.append("")
    rows.append("## Comment ça se joue")
    rows.append("")
    rows.append("- **1ʳᵉ conversation** avec un PNJ : mini-cinématique (emote + ligne de")
    rows.append("  cutscene) puis l'accueil. Une seule fois par partie et par PNJ")
    rows.append("  (compteur persisté dans la sauvegarde).")
    rows.append("- **Conversations suivantes** : les variantes tournent en rotation —")
    rows.append("  jamais deux fois la même ligne de suite.")
    rows.append("- **Variantes de nuit** : si l'espèce du PNJ est *visiteuse de la nuit*")
    rows.append("  (voir la rotation plus bas), il joue ses lignes de nuit avec un emote")
    rows.append("  `exclaim`. Les visiteurs de la nuit sont **spawnés à l'entrée sud du")
    rows.append("  marché** à chaque nouvelle journée (JourneeVille).")
    rows.append("- Les textes d'origine des `defs` (Marché noir) et de `couloir_pnj_data.lua`")
    rows.append("  restent en repli si une entrée est absente : le joueur n'est jamais bloqué.")
    rows.append("- **Variante mission/prime** (10ᵉ variante) : si une mission ou une")
    rows.append("  prime active du joueur vise ce PNJ (Cible = son espèce), il joue")
    rows.append("  sa ligne de mission avec un emote `exclaim`, avant nuit/jour.")
    rows.append("- **Lignes de contexte** (façon topics Halcyon) : certains PNJ réagissent")
    rows.append("  à ce que tu as déjà fait — parlé à un rival 3 fois, surpris leur dispute…")
    rows.append("  C'est l'« interruption » : la conversation d'avant te reconnaît.")
    rows.append("- **Le partenaire commente la nuit** à l'arrivée (une fois par nuit), et")
    rows.append("  un **promeneur** traverse la salle en boucle chaque nuit.")
    rows.append("- Marchands (Ectoplasma, Corboss, Mimiqui) : la boutique s'ouvre d'abord ;")
    rows.append("  ces dialogues sont l'accueil/lignes de repli variés autour de la boutique.")
    rows.append("")
    rows.append("## Rotation des nuits (visiteurs spawnés à l'entrée du marché)")
    rows.append("")
    rows.append("Nuit = JourneeVille % 7 + 1. Chaque nuit, ces Pokémon « passent par là » :")
    rows.append("")
    for i, nuit in enumerate(NUITS, start=1):
        noms = ", ".join(f"{ESPECES[s]['nom']} (`{s}`)" for s in nuit)
        rows.append(f"- **Nuit {i}** : {noms}")
    rows.append("")
    marche_nommes = ["Cornebre", "Gloupti", "Farfuret", "Roublenard", "Scorvol", "Tenefix",
                     "Ectoplasma", "Corboss", "Mimiqui", "CornebreGuet", "Fouinar",
                     "Cradopaud", "Miaouss"]
    marche_slug = ["koffing", "gastly", "spiritomb", "weezing", "zubat", "skuntank",
                   "dusclops", "duskull", "ekans"]
    couloir = ["Crocorible", "Baggaïd", "Lanssorien — endormi", "Cizayox", "Dimoret",
               "Escroco", "Escroco 2", "Mangriff", "Séviper"]
    def titre(cle, e):
        dex = cat.get(e["espece"], {}).get("dex")
        base = f"{e['nom']} ({e['espece']}" + (f", #{dex}" if dex else "") + ")"
        return base
    placed = places_depuis_disposition()
    plans = plan_des_nuits(placed)
    scenes = scenes_resolues(placed)
    def nom_de(ent):
        if ent in ENTITES: return ENTITES[ent]["nom"]
        if ent in ESPECES: return ESPECES[ent]["nom"]
        return ent
    rows.append("## Disposition des nuits — qui est là chaque nuit")
    rows.append("")
    rows.append("La salle ne se présente jamais deux fois pareille : chaque nuit,")
    rows.append("3 Pokémon placés sont absents (ils reviennent les nuits suivantes),")
    rows.append("les visiteurs de la nuit prennent les places libres ou l'entrée sud,")
    rows.append("et deux paires ont échangé leurs places pour la nuit (placement direct à l'ouverture, aucun déplacement à travers la salle).")
    rows.append("Les marchands (Ectoplasma, Corboss, Mimiqui) sont toujours là.")
    rows.append("")
    for n in range(1, 8):
        pl = plans[n]
        vits = "; ".join(f"{v['nom']} (`{v['espece']}`) en ({v['x']},{v['y']}) — {v['spot_de']}" for v in pl["visiteurs"])
        deps = "; ".join(f"{nom_de(d['ent'])} → ({d['x']},{d['y']})" for d in pl["deplacements"])
        prom_txt = nom_de(pl["promeneur"]["ent"]) if pl.get("promeneur") else "—"
        ech = []
        dd = pl['deplacements']
        for i in range(0, len(dd) - 1, 2):
            ech.append(f"{nom_de(dd[i]['ent'])} ↔ {nom_de(dd[i+1]['ent'])}")
        rows.append(f"- **Nuit {n}** — absents : {', '.join(pl['absents'])}. Visiteurs : {vits}. Échanges : {'; '.join(ech) if ech else '—'}. Promeneur : {prom_txt}.")
    rows.append("")
    rows.append("Positions des PNJ placés (disposition de l'éditeur, source du plan) :")
    rows.append("")
    for pp in placed:
        rows.append(f"- `{pp['ent']}` ({pp['espece']}) en ({pp['x']},{pp['y']})")
    rows.append("")
    rows.append("## Scènes surprises — ce qu'on entend au marché")
    rows.append("")
    rows.append("Quand le joueur passe près d'une paire, la conversation entre les deux")
    rows.append("Pokémon se joue (une fois par nuit et par scène ; la version alterne")
    rows.append("selon la parité de la nuit). Si l'un des deux est absent cette nuit-là,")
    rows.append("la scène n'a pas lieu.")
    rows.append("")
    def fmt_scene(sc):
        ta, tb = nom_de(sc["a"]), nom_de(sc["b"])
        rows.append(f"### {ta} ↔ {tb} — `{sc['id']}` (environ {sc['x']},{sc['y']})")
        rows.append("")
        for vi, ver in enumerate(sc["versions"], start=1):
            rows.append(f"- **Version {vi}** ({'nuits impaires' if vi == 1 else 'nuits paires'}) :")
            for qui, em, tx in ver:
                rows.append(f"  - **{ta if qui == 'a' else tb}** (`{em}`) : « {tx} »")
        rows.append("")
    for sc in scenes:
        fmt_scene(sc)
    rows.append("### Couloir de Rêverie")
    rows.append("")
    for sc in SCENES_COULOIR:
        fmt_scene(sc)
    rows.append("## Discussions aux tableaux — ce qu'on entend en approchant")
    rows.append("")
    rows.append("Aux deux tableaux (primes au sud-ouest, quêtes au sud-est), les")
    rows.append("4 Pokémon placés les plus proches discutent entre eux. Quand le")
    rows.append("joueur s'approche, l'un d'eux se retourne vers lui (et son")
    rows.append("partenaire), puis la discussion se joue pour les oreilles du")
    rows.append("joueur — une fois par nuit et par tableau.")
    rows.append("")
    for tb in groupes_tables(placed):
        noms_m = ", ".join(nom_de(e) for e in tb["membres"])
        rows.append(f"### Tableau {'sud-ouest (primes)' if tb['id'] == 'table_sud_ouest' else 'sud-est (quêtes)'} — `{tb['id']}`")
        rows.append("")
        rows.append(f"- Groupe (par proximité) : {noms_m}")
        rows.append(f"- Zone d'écoute : centre ({tb['x']},{tb['y']}), rayon {tb['rayon']} px")
        rows.append("")
        for vi, ver in enumerate(tb["versions"], start=1):
            rows.append(f"- **Version {vi}** ({"nuit impaire" if vi == 1 else "nuit paire"}) :")
            for e, em, tx in ver:
                rows.append(f"  - {nom_de(e)} ({em}) : « {tx} »")
        rows.append("")
    rows.append("## Lignes de contexte — ils se souviennent de toi")
    rows.append("")
    rows.append("Jouées en priorité quand la condition est remplie (avant les variantes")
    rows.append("de jour/nuit). Ex. : Miaouss après 3 conversations avec Cradopaud, ou")
    rows.append("après avoir surpris leur dispute.")
    rows.append("")
    for cle, ctxs in CONTEXTES.items():
        rows.append(f"### {nom_de(cle)} — `{cle}`")
        rows.append("")
        for c in ctxs:
            if c["cond"] == "a_parle_a":
                cond_txt = f"après ≥{c.get('min', 1)} conversation(s) avec `{c['ent']}`"
            elif c["cond"] == "a_vu_scene":
                cond_txt = f"après avoir surpris la scène `{c['scene']}`"
            elif c["cond"] == "partenaire":
                cond_txt = "quand le partenaire est dans l'équipe"
            elif c["cond"] == "premiere_nuit":
                cond_txt = "la première nuit (JourneeVille = 0)"
            else:
                cond_txt = c["cond"]
            for v in c["lignes"]:
                rows.append(f"- ({cond_txt}) « {v} »")
        rows.append("")
    rows.append("## Le partenaire commente la nuit")
    rows.append("")
    for i, s in enumerate(PARTENAIRE["nuits"], start=1):
        rows.append(f"- **Nuit {i}** : « {s} »")
    rows.append(f"- **Autres nuits** : « {PARTENAIRE['defaut']} »")
    rows.append("")
    rows.append("## Marché noir — entités nommées")
    rows.append("")
    for cle in marche_nommes:
        fmt_entree(titre(cle, ENTITES[cle]), cle, ENTITES[cle], rows)
    rows.append("## Marché noir — PNJ sans nom d'entité (hook auto)")
    rows.append("")
    for cle in marche_slug:
        fmt_entree(titre(cle, ENTITES[cle]), cle, ENTITES[cle], rows)
    rows.append("## Couloir de Rêverie")
    rows.append("")
    for cle in couloir:
        fmt_entree(titre(cle, ENTITES[cle]), cle, ENTITES[cle], rows)
    rows.append("## Visiteurs — par espèce (spawnés la nuit ou placés par l'éditeur)")
    rows.append("")
    for cle, e in ESPECES.items():
        fmt_entree(titre(cle, e), cle, e, rows)
    MD_OUT.write_text("\n".join(rows) + "\n", encoding="utf-8")

# ---------------------------------------------------------------- CONTEXTES
# Lignes de contexte (façon topics Halcyon : prédicat + priorité) : jouées
# en priorité sur les pools jour/nuit/répétition quand la condition est
# remplie. cond : a_parle_a (ent, min), a_vu_scene (scene), partenaire,
# premiere_nuit. Clés = noms d'entité (ou slug pour les PNJ sans nom).
CONTEXTES = {
"Miaouss": [
  {"cond": "a_parle_a", "ent": "Cradopaud", "min": 3, "lignes": ["Trois fois que tu lui parles, hein ? La serrure de Cradopaud n’a plus de secrets pour toi… ni pour moi, bientôt."]},
  {"cond": "a_vu_scene", "scene": "cradopaud_miaouss", "lignes": ["Tu as entendu notre dispute de la serrure ? ELLE était magnifique. Ne la répète à personne."]},
],
"Cradopaud": [
  {"cond": "a_parle_a", "ent": "Miaouss", "min": 3, "lignes": ["Miaouss t’a parlé de ma serrure ?… Il exagère. La finition est belle, la clé est nulle. Les deux."]},
  {"cond": "a_vu_scene", "scene": "cradopaud_miaouss", "lignes": ["Tu as surpris notre dispute ? Discrétion, visiteur. La serrure a son jardin secret."]},
],
"Cornebre": [
  {"cond": "a_vu_scene", "scene": "cornebre_gloupti", "lignes": ["Tu as entendu la caisse éternuer ? JE TE JURE que je l’ai entendue. Note-le dans ta tête."]},
  {"cond": "a_parle_a", "ent": "Gloupti", "min": 2, "lignes": ["Gloupti a enquêté sur la caisse de pommes, paraît-il. En goûtant. Quelle science."]},
],
"Gloupti": [
  {"cond": "a_vu_scene", "scene": "gloupti_farfuret", "lignes": ["L’enquête pommes avance ! Farfuret compte les miettes, moi je les ai mangées. Équilibre parfait."]},
  {"cond": "a_parle_a", "ent": "Farfuret", "min": 2, "lignes": ["Farfuret et ses miettes… Je nettoierai, promis. Les pommes, jamais."]},
],
"Roublenard": [
  {"cond": "a_parle_a", "ent": "Miaouss", "min": 2, "lignes": ["Miaouss et sa clé : je lui ai vendu le plan, il m’a vendu l’écoute. Belle affaire, non ?"]},
],
"Tenefix": [
  {"cond": "a_parle_a", "ent": "gastly", "min": 2, "lignes": ["Fantominus et sa lumière… mes gemmes brillent moins depuis qu’il flotte près d’elles. Jalousie gazeuse."]},
],
"Ectoplasma": [
  {"cond": "premiere_nuit", "lignes": ["Première nuit au marché ? Bienvenue dans l’ombre, les affaires commencent."]},
  {"cond": "partenaire", "lignes": ["Ton partenaire a l’air malin. Les malins achètent mieux les CT sur mesure."]},
],
"Corboss": [
  {"cond": "a_vu_scene", "scene": "corboss_roublenard", "lignes": ["Tu as surpris Roublenard et son impasse fabriquée ? Le marché sait compter. Surtout Cornebre."]},
],
"Mimiqui": [
  {"cond": "partenaire", "lignes": ["Ton partenaire… il ne tremble pas devant mon déguisement. Les téméraires achètent bien."]},
  {"cond": "a_parle_a", "ent": "Tenefix", "min": 2, "lignes": ["Ténéfix murmure près de mes cristaux, la nuit. Je surveille. Je surveille toujours."]},
],
"Scorvol": [
  {"cond": "a_parle_a", "ent": "Tenefix", "min": 2, "lignes": ["Tenefix dit que la suite du plan est dans mon cœur. Je plane, je réfléchis. Toujours pas de poche."]},
],
"koffing": [
  {"cond": "a_parle_a", "ent": "skuntank", "min": 2, "lignes": ["Moufflair et moi, on s’est partagé le couloir d’air. La fumée au plafond, l’odeur au sol. Diplomatie gazeuse."]},
],
}

# Le partenaire commente l'arrivée au marché, une fois par nuit (façon
# dialogues contextuels du partenaire chez Halcyon : lieu + progression).
PARTENAIRE = {
 "nuits": [
  "Ce Miasmax à la place de Cornebre… Le marché change de visage chaque nuit, j’aime ça.",
  "Spectrum rit doucement près des piliers. Cette nuit, écoutons plus que nous ne parlons.",
  "Charmina médite entre les caisses… et Drapion creuse déjà son trou de nuit. Nuit chargée.",
  "Branette est absente ce soir. Le marché respire un peu plus lentement, tu ne trouves pas ?",
  "Lugulabre illumine la salle comme un lustre. Les stands ont l’air moins louches, presque.",
  "Magirêve préside la nuit… Les chapeaux s’inclinent. Les secrets aussi.",
  "Dernière nuit du cycle… demain, la disposition tournera encore. On revient, hein ?",
 ],
 "defaut": "Le marché noir… chaque nuit est une autre salle. Restons attentifs.",
}

PROM_POINTS = [(264, 376), (340, 340), (440, 352), (340, 384)]

# ---------------------------------------------------------------- TABLEAUX
# Discussions entendues aux tableaux des quêtes/primes : les 4 PNJ placés
# les plus proches de chaque tableau discutent entre eux ; le joueur qui
# s'approche écoute (une seule fois par nuit et par tableau). {0}..{3} =
# noms des membres dans l'ordre de proximité au tableau.
TABLEAUX = {
    "table_sud_ouest": {"x": 141, "y": 260, "rayon": 115, "cles": "primes"},
    "table_sud_est": {"x": 576, "y": 230, "rayon": 115, "cles": "quetes"},
}
TABLE_TEXTES = {
 "primes": [
  [[0, "question", "La prime sur les égouts est passée à 300, vous avez vu ?"],
   [1, "exclaim", "300 ? Hier elle était à 150. Quelqu'un a dû échouer… ou réussir trop fort."],
   [2, "sweating", "Moi je dis que c'est un piège. Les primes qui doublent, ça finit toujours mal."],
   [3, "happy", "Ou alors quelqu'un a enfin compris la valeur du travail bien fait. Moi."],
   [0, "question", "Toi, {3}, tu l'as touchée, la prime ?"],
   [3, "happy", "Disons que mes caisses sont plus légères de quelques marchandises… et mes poches plus lourdes."],
   [1, "exclaim", "Chanceux. La prochaine prime qui double, je la prends avant toi."]],
  [[0, "exclaim", "C'est écrit noir sur blanc : mille pour la relique du couloir. MILLE."],
   [2, "question", "Et c'est toujours le même qui la décroche. Faut être copain avec le tableau, on dirait."],
   [1, "sweating", "Copain ? Il y dort, à ce tableau. Littéralement. On l'a vu ronfler devant."],
   [3, "happy", "700 pour moi si je guide. 300 pour celui qui porte. Affaire conclue ?"],
   [0, "question", "700 ? Tu portes quoi, le couloir entier, {3} ?"],
   [3, "exclaim", "Je porte ta chance, mon ami. Sans moi, tu restes devant le tableau."]],
 ],
 "quetes": [
  [[0, "happy", "La quête de livraisons nocturnes est libre. Trois caisses, un couloir, zéro question."],
   [1, "question", "Zéro question, c'est ton genre de quête. Qu'est-ce qu'il y a DANS les caisses, {0} ?"],
   [2, "sweating", "Rien qu'on doit savoir. C'est ça, le règlement du marché."],
   [3, "exclaim", "Le règlement dit aussi : qui livre vite est payé double. Je pars à la tombée de la nuit."],
   [0, "happy", "Alors on se partage ? Toi tu portes, {3}, nous on garde les caisses."],
   [2, "question", "Garder les caisses… et les ouvrir, pendant que j'y suis ?"],
   [1, "happy", "On ouvre. Enfin — on vérifie le contenu. Pour la sécurité du client."]],
  [[0, "question", "Quelqu'un a lu la nouvelle affiche ? « Ne pas nourrir les gardiens »… elle est pour qui, celle-là ?"],
   [1, "exclaim", "Pour nos amis du portail, évidemment. Ils ont l'air affamés, ces derniers temps."],
   [2, "sweating", "Moi je nourris personne. Je paye, je pars, je reviens riche. C'est mon programme."],
   [3, "happy", "Programme approuvé. Et si quelqu'un demande, on n'a jamais parlé de rien du tout."],
   [0, "happy", "Parfait. On est d'accord : rien à vendre, rien à dire, tout à oublier."]],
 ],
}
SPECTATEUR = [
 "Ils parlaient de nous, tu crois ? …Je préfère croire qu'ils parlaient de primes.",
 "On dirait qu'on a interrompu quelque chose d'important. Leurs disputes valent de l'or, ici.",
 "Je fais semblant de ne rien remarquer. C'est la politesse du marché noir. Ici.",
]

def groupes_tables(placed):
    """4 PNJ placés les plus proches de chaque tableau (ordre = proximité)."""
    out = []
    for tid, tb in TABLEAUX.items():
        tries = sorted(placed, key=lambda p: (p["x"] - tb["x"]) ** 2 + (p["y"] - tb["y"]) ** 2)
        membres = [p["ent"] for p in tries[:4]]
        noms = [_nom_aff(e) for e in membres]
        versions = []
        for ver in TABLE_TEXTES[tb["cles"]]:
            vv = []
            for idx, em, tx in ver:
                vv.append((membres[idx], em, tx.format(*noms)))
            versions.append(vv)
        out.append({"id": tid, "membres": membres, "x": tb["x"], "y": tb["y"],
                    "rayon": tb["rayon"], "versions": versions})
    return out

# ---------------------------------------------------------------- SCÈNES
# Scènes surprises du Marché noir : conversations entendues entre deux PNJ
# placés (positions réelles de la disposition), jouées quand le joueur
# passe à portée — une version par parité de nuit, une fois par nuit.
# Format ligne : [qui ('a'/'b'), emote, texte].
SCENES_MARCHE = [
{"id": "koffing_skuntank", "a": "koffing", "b": "skuntank", "versions": [
 [["a", "happy", "Bwoum… Ton parfum et ma fumée se marchent sur les tuyaux, cousin Moufflair."],
  ["b", "question", "Cousin ? Mon odeur est un commerce, ta fumée une excuse. Nuance."],
  ["a", "happy", "Alors partageons le couloir d’air : toi au sol, moi au plafond. Marché ?"],
  ["b", "happy", "Marché. Mais si je tousse, tu baisses d’un cran de soufre."],
  ["a", "happy", "Cran de soufre accepté. Bwoum… deal scellé."]],
 [["a", "exclaim", "Bwo-koff ! Tu as empoisonné MON nuage, Moufflair !"],
  ["b", "exclaim", "Ton nuage empoisonne mes narines depuis ce matin !"],
  ["a", "question", "Échangeons : une bouffée de fumée contre un jet d’odeur, à tour de rôle ?"],
  ["b", "sweating", "…À tour de rôle. Mais lentement. Je ne veux pas finir en sauce."],
  ["a", "happy", "Sauce évitée. Bwoum… on signe en fumée."]]]},
{"id": "banette_armaldo", "a": "banette", "b": "armaldo", "versions": [
 [["a", "question", "Tu achètes des secrets cousus, fossile ? Ils datent de… presque hier."],
  ["b", "happy", "Un fossile ne ment pas sur l’âge. Tes secrets, par contre, sentent la nouveauté."],
  ["a", "happy", "Nouveauté cousue main, garantie grinçante. Parfait pour effrayer les clients."],
  ["b", "happy", "Ma lame tranche les prix, tes fils nouent les bouches. Association rentable."],
  ["a", "happy", "Scellé ! Je te couds une étiquette « pièce rare »… métaphoriquement."]],
 [["b", "exclaim", "Branette ! Tu as cousu ma lame dans ta robe !"],
  ["a", "sweating", "C’est un accessoire ! Les clientes adorent les accessoires tranchants."],
  ["b", "question", "Rends la lame, poupée. Les fossiles ne sont pas des broches."],
  ["a", "happy", "Tiens. …Un fil restera scotché. C’est souvenir, souvenir."],
  ["b", "sweating", "Un souvenir qui pique mes écailles. Marché de dupes."]]]},
{"id": "dusclops_ekans", "a": "dusclops", "b": "ekans", "versions": [
 [["a", "question", "Ton sifflement couvre mes pas, serpent. Et mes secrets ont besoin de silence."],
  ["b", "happy", "Ssss… Mes sifflements sont ma signature. Silence, c’est ton département, vide."],
  ["a", "happy", "Alors siffle bas, je regarderai haut. Le couloir sera gardé des deux côtés."],
  ["b", "happy", "Des deux côtés, ssss… Marché conclu, œil unique."]],
 [["b", "exclaim", "Encore ton œil braqué sur moi, Téraclope !"],
  ["a", "question", "Mon œil est braqué sur tout. Toi compris. Surtout toi, ce soir."],
  ["b", "sweating", "Ssss… Je sentais bien qu’on me fliquait depuis le pilier."],
  ["a", "happy", "…Bien. Tu es doué pour sentir les regards. Utile, au marché."],
  ["b", "happy", "Flatteur. Continue de garder, je continue de siffler bas."]]]},
{"id": "chandelure_duskull", "a": "chandelure", "b": "duskull", "versions": [
 [["a", "happy", "Petit Skelénox, tu suis ma flamme depuis le pilier. Elle te plaît ?"],
  ["b", "question", "Je… je ne la suis pas. Je passe juste là où la lumière est. Tout le temps."],
  ["a", "happy", "Alors passe près de moi souvent. Les lustres aiment la compagnie discrète."],
  ["b", "happy", "Je… je peux rester dans ton ombre ? Elle est chaude, ton ombre."],
  ["a", "happy", "Reste. Mais ne souffle jamais sur mes bougies. Jamais, hein."]],
 [["b", "exclaim", "Ta flamme m’a presque brûlé le crâne, Lugulabre !"],
  ["a", "sweating", "Presque seulement ! Mon feu est poli, il ne brûle que les hésitations."],
  ["b", "question", "Mon crâne hésitait, alors. Désolé pour l’hésitation."],
  ["a", "happy", "Excuses acceptées. Garde tes distances, petit fantôme. Et ta belle ombre."]]]},
{"id": "cornebre_cradopaud", "a": "Cornebre", "b": "Cradopaud", "versions": [
 [["a", "exclaim", "Cradopaud ! La caisse de Corboss a encore bougé. Tu connais la serrure, toi."],
  ["b", "happy", "La serrure ? Changée. La caisse ? Pas mon rayon. Moi, c’est les portes."],
  ["a", "question", "Une caisse qui bouge, c’est une porte qui rêve, non ?"],
  ["b", "happy", "Si elle rêve, elle rêvera mieux verrouillée. Je note ça pour Miaouss."],
  ["a", "happy", "Note-le deux fois. Cornebre note tout, de toute façon."]],
 [["b", "question", "Cornebre, arrête de guetter ma serrure du coin de l’œil."],
  ["a", "exclaim", "Je guette TOUT du coin de l’œil, c’est mon métier !"],
  ["b", "sweating", "Ton métier va me rendre parano. Le venin monte déjà."],
  ["a", "happy", "Parano, serrure, caisse… Ce marché est un poème. Je le récite."],
  ["b", "happy", "Récite bas. Les murs ont des oreilles, ici. Et des serrures."]]]},
{"id": "gloupti_farfuret", "a": "Gloupti", "b": "Farfuret", "versions": [
 [["a", "happy", "Farfuret ! La caisse de pommes sent le secret. Enquêtons… en goûtant."],
  ["b", "question", "On n’enquête pas en goûtant ! On nettoie, on surveille, on…"],
  ["a", "happy", "…On goûte une pomme pour vérifier, une seule. Science, Farfuret."],
  ["b", "sweating", "Une. Une seule. Et je compte les miettes après."],
  ["a", "happy", "Marché conclu, inspecteur. La science avant tout."]],
 [["b", "exclaim", "Gloupti ! Encore des miettes de pomme près de ma caisse !"],
  ["a", "exclaim", "Preuve que j’enquête ! Les miettes sont des indices comestibles."],
  ["b", "question", "Des indices qui salissent sont des indices sabotés."],
  ["a", "sweating", "…D’accord, je nettoierai. Mais les pommes, jamais."],
  ["b", "happy", "Je prends ça pour un aveu. Affaire classée."]]]},
{"id": "gastly_tenefix", "a": "gastly", "b": "Tenefix", "versions": [
 [["a", "happy", "Tenefix ! Ta gemme brille dans le noir. Je peux… flotter près ? Juste pour la lumière."],
  ["b", "happy", "Approche, gazouillis… euh, Fantominus. Mes gemmes aiment les spectateurs gazeux."],
  ["a", "exclaim", "Bouh ! …Pardon, réflexe. Ta gemme m’a fait sursauter de joie."],
  ["b", "happy", "Joyeux sursaut accepté. Reste dans le halo, tu scintilles presque autant."],
  ["a", "happy", "Scintiller près d’une gemme… c’est mieux que hanter un tonneau."]],
 [["b", "question", "Qui a éteint ma gemme, Fantominus ? Toi, avec ton gaz ?"],
  ["a", "sweating", "Moi ? Je… je respire à peine ! Enfin, presque pas !"],
  ["b", "exclaim", "Ton « presque pas » a fait tousser la pierre. Remballe ton gaz."],
  ["a", "question", "Je remballe, je remballe… On partage la lumière à tour de rôle ?"],
  ["b", "happy", "À tour de rôle. Et doucement avec les bouffées, fantôme."]]]},
{"id": "roublenard_miaouss", "a": "Roublenard", "b": "Miaouss", "versions": [
 [["a", "happy", "Miaouss ! Ton plan du passage contre ma gemme… enfin, contre ton écoute."],
  ["b", "exclaim", "Ma clé ne tourne pas, ton plan ne mène nulle part ! Belle paire d’affaires !"],
  ["a", "question", "Le plan mène à Rêverie par la galerie de gauche. Mimiqui l’a confirmé."],
  ["b", "happy", "Mimiqui confirme tout le monde. Vends-moi plutôt la finition de ta gemme."],
  ["a", "happy", "Finition incluse. Marché : ton écoute contre mon plan. Sauf la fin."]],
 [["b", "exclaim", "Roublenard ! Ta gemme est FAUSSE. Elle ne brille même pas la nuit !"],
  ["a", "sweating", "Elle brille… en esprit. Les gemmes spirituelles sont les meilleures."],
  ["b", "question", "En esprit ?!? Je ne paie pas en esprit, renard rusé !"],
  ["a", "happy", "Alors paie en secrets. J’en ai un beau, cousu par Branette."],
  ["b", "happy", "…Branette ? Vendu. Mais je vérifie le filin avant de payer."]]]},
{"id": "scorvol_tenefix", "a": "Scorvol", "b": "Tenefix", "versions": [
 [["a", "question", "Tenefix ! Ton plan s’arrête au milieu du lac. Pourquoi ? Dis-moi."],
  ["b", "happy", "Parce que la gemme doit être dans TA poche pour continuer, Scorvol."],
  ["a", "exclaim", "Ma poche ?! Je n’ai pas de poche ! Je suis un scorpion volant, regarde !"],
  ["b", "happy", "Alors mets-la dans ton cœur. C’est là que les plans continuent, paraît-il."],
  ["a", "sweating", "…Je plane. Je réfléchis en planant. Ne me suis pas du regard."]],
 [["b", "exclaim", "Scorvol ! Encore ton plan du lac ! Il s’arrêtera toujours au milieu !"],
  ["a", "exclaim", "Parce que personne ne me donne la suite ! Et la suite est une gemme !"],
  ["b", "question", "La suite est une gemme qui se mérite. En planant doucement."],
  ["a", "happy", "Je plane doucement. Je plane très doucement. Voilà."],
  ["b", "happy", "Alors la suite viendra. Au milieu du lac, comme toujours."]]]},
{"id": "cradopaud_miaouss", "a": "Cradopaud", "b": "Miaouss", "versions": [
 [["b", "exclaim", "Cradopaud ! Ta serrure refuse ma clé ! C’est un complot de grenouille !"],
  ["a", "happy", "La serrure ? C’est MOI qui l’ai changée, Miaouss. Pas un complot : un artisanat."],
  ["b", "question", "Un artisanat qui bloque les honnêtes clients ! Je dénonce !"],
  ["a", "happy", "Les honnêtes clients toquent. Toi, tu forces. Nuance poétique."],
  ["b", "sweating", "…Je toquerai. Mais la finition de cette clé… elle crie justice."]],
 [["a", "happy", "Miaouss. J’ai graissé la serrure. UNE goutte. Pour jeudi."],
  ["b", "exclaim", "Jeudi ?! Ma clé trépigne depuis des lunes !"],
  ["a", "question", "Jeudi, la serrure chantera. D’ici là, la finition fera le spectacle."],
  ["b", "happy", "…La finition, oui. Elle est magnifique. Tant pis pour jeudi."],
  ["a", "happy", "Tant pis pour jeudi. Le marché adore les délais élégants."]]]},
{"id": "corboss_roublenard", "a": "Corboss", "b": "Roublenard", "versions": [
 [["b", "happy", "Patron ! Un client pour la gemme… enfin, pour VOTRE gemme. Je la revends, promis."],
  ["a", "question", "Tu revends, tu revends… Roublenard, le marché sait compter."],
  ["b", "sweating", "Je compte double, patron. Un pour vous, un pour la plume…"],
  ["a", "happy", "Une plume ? Cornebre te regardera compter. Il adore les chiffres."],
  ["b", "happy", "Cornebre ! …Entendu, patron. La règle numéro un, toujours."]],
 [["a", "exclaim", "Roublenard ! Ton plan du passage finit dans une impasse FABRIQUÉE."],
  ["b", "exclaim", "Une impasse ?! C’est un raccourci de luxe, patron !"],
  ["a", "question", "Un raccourci qui boucle sur lui-même n’est pas un raccourci. C’est un message."],
  ["b", "sweating", "…Un message de ma part, alors. Pour les clients trop pressés."],
  ["a", "happy", "Message reçu. Et noté par Cornebre, qui note tout."]]]},
{"id": "cornebre_gloupti", "a": "Cornebre", "b": "Gloupti", "versions": [
 [["a", "exclaim", "Gloupti ! La caisse a éternué. JE TE JURE que je l’ai entendue !"],
  ["b", "happy", "Si c’est la caisse de pommes, je veux bien enquêter. En goûtant les éternuements."],
  ["a", "question", "Des éternuements qui sentent la pomme… C’est un indice, Gloupti !"],
  ["b", "happy", "Indice confirmé : ça sent la pomme. Et le mystère. Et un peu la poussière."],
  ["a", "happy", "Le marché tousse, Gloupti enquête, Cornebre note. Tout est en ordre."]],
 [["b", "exclaim", "Cornebre ! Ta caisse éternuée m’a reniflé la dernière pomme !"],
  ["a", "exclaim", "Ma caisse ?! C’est celle de Corboss ! Ne me fais pas porter les pots de pommes !"],
  ["b", "question", "Les pots de pommes ?! Tu avoues qu’il y a des pots de pommes ?"],
  ["a", "sweating", "…Je note tout, je n’avoue rien. C’est la règle du guetteur."],
  ["b", "happy", "Règle notée. J’enquête quand même. En goûtant."]]]},
]

SCENES_COULOIR = [
{"id": "couloir_crocorible_escroco", "a": "Crocorible", "b": "Escroco", "x": 168, "y": 180, "rayon": 64, "versions": [
 [["b", "exclaim", "Chef ! Un ptit a couru dans le couloir ! Je lui croque les baskets ?"],
  ["a", "question", "Escroco ! Les baskets se croquent APRÈS l’avertissement. C’est la règle."],
  ["b", "sweating", "L’avertissement… je l’ai croqué aussi, chef. Par accident."],
  ["a", "happy", "Par accident. …Bon. Circulation, les ptits. Et toi, position."],
  ["b", "happy", "Position ! Je croquerai dans l’ordre, chef. Promis."]],
 [["a", "exclaim", "Escroco ! Ce couloir sent la panique et les baskets neuves !"],
  ["b", "happy", "C’est moi, chef. Je m’entraîne à croquer les échos du soir."],
  ["a", "question", "Les échos ne portent pas de baskets, Escroco."],
  ["b", "happy", "Alors ils sont tranquilles. Les ptits, eux… je les surveille."],
  ["a", "happy", "Surveille bien. Le portail veille aussi. Équipe."]]]},
{"id": "couloir_baggaid_dimoret", "a": "Baggaïd", "b": "Dimoret", "x": 104, "y": 272, "rayon": 64, "versions": [
 [["a", "question", "Dimoret. Ton secret du tonneau… il ronfle encore ?"],
  ["b", "happy", "Psst… une plume contre la réponse, Baggaïd. Marché de couloir ?"],
  ["a", "sweating", "Une plume ? Mon pantalon de peau déteste les plumes bavardes."],
  ["b", "happy", "Alors écoute gratuit : le tonneau ronfle en si bémol. Terrible."],
  ["a", "happy", "Si bémol… Noté. Le couloir garde ses mystères. Et ses ronflements."]],
 [["b", "exclaim", "Baggaïd ! Tu as marché sur MON secret en disant « doucement » !"],
  ["a", "exclaim", "Ton secret était sur le sol ?! Les secrets se portent, ils ne se posent pas !"],
  ["b", "question", "Il était posé LE TEMPS d’un ronflement de tonneau !"],
  ["a", "sweating", "…Je passe doucement. Même les secrets ont droit au silence."],
  ["b", "happy", "Voilà qui est dit. Psst… merci pour le silence, Baggaïd."]]]},
]

ENT_PAR_ESPECE = {"murkrow": "Cornebre", "gulpin": "Gloupti", "sneasel": "Farfuret",
 "thievul": "Roublenard", "gliscor": "Scorvol", "sableye": "Tenefix",
 "gengar": "Ectoplasma", "honchkrow": "Corboss", "mimikyu": "Mimiqui",
 "croagunk": "Cradopaud", "meowth": "Miaouss"}
MARCHANDS = {"Ectoplasma", "Corboss", "Mimiqui"}
ENTREES_SUD = [(264, 376), (408, 376)]

def places_depuis_disposition():
    """PNJ réellement placés dans la disposition de l'éditeur 8124."""
    dispo = json.load(open(EDITEUR / "disposition_validee_8124.json", encoding="utf-8"))
    cat = {e["id"]: e for e in json.load(open(EDITEUR / "catalogue.json", encoding="utf-8"))}
    placed, seen = [], set()
    for it in dispo["items"]:
        d = cat.get(it["id"])
        if not d or d.get("type") != "pokemon":
            continue
        esp = d.get("espece") or it["id"].replace("pokemon_", "")
        ex = it.get("extra") or {}
        ent = ex.get("npc") or ENT_PAR_ESPECE.get(esp) or esp
        if ent in seen:
            continue
        seen.add(ent)
        placed.append({"ent": ent, "espece": esp, "x": it["x"], "y": it["y"]})
    return placed

def plan_des_nuits(placed):
    """Plan nocturne déterministe : absents tournants, visiteurs qui
    prennent les places libres (ou l'entrée sud), déplacements-échanges."""
    elig = [p for p in placed if p["ent"] not in MARCHANDS]
    E = len(elig)
    plans = {}
    for n in range(1, 8):
        absents = []
        for off in (0, 5, 11):
            i = (n * 2 + off) % E
            if elig[i] not in absents:
                absents.append(elig[i])
        spots = [(a["x"], a["y"], a["ent"]) for a in absents[:2]]
        spots += [(x, y, "entrée sud") for x, y in ENTREES_SUD]
        visiteurs = []
        for sfx, (x, y, spot_de) in zip(NUITS[n - 1], spots):
            visiteurs.append({"espece": sfx, "nom": ESPECES[sfx]["nom"],
                              "x": x, "y": y, "spot_de": spot_de})
        presents = [p for p in elig if p not in absents]
        P = len(presents)
        deps = []
        for ia, ib in (((n * 3) % P, (n * 3 + 6) % P), ((n * 3 + 9) % P, (n * 3 + 4) % P)):
            if ia != ib:
                A, B = presents[ia], presents[ib]
                deps.append({"ent": A["ent"], "x": B["x"], "y": B["y"]})
                deps.append({"ent": B["ent"], "x": A["x"], "y": A["y"]})
        prom = None
        if presents:
            pe = presents[(n * 4) % len(presents)]
            prom = {"ent": pe["ent"], "points": PROM_POINTS}
        plans[n] = {"absents": [a["ent"] for a in absents],
                    "visiteurs": visiteurs, "deplacements": deps,
                    "promeneur": prom}
    perso = charger_perso()
    if perso and isinstance(perso.get("nuits"), dict):
        ents = {p["ent"] for p in placed}
        for nk, pd in perso["nuits"].items():
            try:
                n = int(nk)
            except Exception:
                continue
            if n not in plans or not isinstance(pd, dict):
                continue
            absents_p = [e for e in (pd.get("absents") or []) if e in ents]
            vits_p = []
            for v in (pd.get("visiteurs") or []):
                if not isinstance(v, dict) or not v.get("espece"):
                    continue
                esp = v["espece"]
                vits_p.append({"espece": esp, "nom": (ESPECES.get(esp) or {}).get("nom") or esp,
                               "x": int(v.get("x", 0)), "y": int(v.get("y", 0)),
                               "spot_de": v.get("spot") or "entrée sud"})
            deps_p = []
            for ent, xy in (pd.get("deplacements") or {}).items():
                if ent in ents and isinstance(xy, (list, tuple)) and len(xy) >= 2:
                    deps_p.append({"ent": ent, "x": int(xy[0]), "y": int(xy[1])})
            prom_p = pd.get("promeneur")
            prom_out = None
            if isinstance(prom_p, dict) and prom_p.get("ent") in ents:
                pts = [(int(q[0]), int(q[1])) for q in (prom_p.get("points") or [])
                       if isinstance(q, (list, tuple)) and len(q) >= 2]
                prom_out = {"ent": prom_p["ent"], "points": pts or PROM_POINTS}
            plans[n] = {"absents": absents_p, "visiteurs": vits_p,
                        "deplacements": deps_p, "promeneur": prom_out}
        print("[perso] plan des nuits surchargé depuis plan_nuits_perso.json")
    return plans

def scenes_resolues(placed):
    """Scènes du marché avec centre calculé depuis la disposition.
    Si l'éditeur a sauvegardé des connexions custom, elles font foi
    (textes des scènes par défaut réutilisés quand la paire existe)."""
    byent = {p["ent"]: p for p in placed}
    perso = charger_perso()
    if perso and isinstance(perso.get("connexions"), list):
        defs = {frozenset((sc["a"], sc["b"])): sc for sc in SCENES_MARCHE}
        out = []
        for pr in perso["connexions"]:
            if not (isinstance(pr, (list, tuple)) and len(pr) == 2):
                continue
            a, b = pr[0], pr[1]
            if a not in byent or b not in byent:
                continue
            A, B = byent[a], byent[b]
            sc = defs.get(frozenset((a, b)))
            if sc:
                out.append({**sc, "x": (A["x"] + B["x"]) // 2, "y": (A["y"] + B["y"]) // 2, "rayon": 64})
            else:
                out.append({"id": f"{a}_{b}".lower(), "a": a, "b": b,
                            "versions": _textes_connexion(a, b),
                            "x": (A["x"] + B["x"]) // 2, "y": (A["y"] + B["y"]) // 2, "rayon": 64})
        print(f"[perso] {len(out)} scènes depuis les connexions de l'éditeur")
        return out
    out = []
    for sc in SCENES_MARCHE:
        if sc["a"] in byent and sc["b"] in byent:
            A, B = byent[sc["a"]], byent[sc["b"]]
            out.append({**sc, "x": (A["x"] + B["x"]) // 2, "y": (A["y"] + B["y"]) // 2,
                        "rayon": 64})
        else:
            print(f"scene ignoree (ent absent de la disposition) : {sc['id']}")
    return out

LUA_SCENE_HELPERS = '''
function dialogues.Journee()
  return journee()
end

function dialogues.SceneDejaVue(id, jour)
  SV.Destiny = SV.Destiny or {}
  local vues = SV.Destiny.ScenesVues or {}
  return vues[id .. '@' .. tostring(jour)] == true
end

function dialogues.MarquerScene(id, jour)
  SV.Destiny = SV.Destiny or {}
  SV.Destiny.ScenesVues = SV.Destiny.ScenesVues or {}
  SV.Destiny.ScenesVues[id .. '@' .. tostring(jour)] = true
end

function dialogues.PartenaireTexte(nuit)
  local P = dialogues.PARTENAIRE
  if P == nil then return nil end
  return P.nuits[nuit] or P.defaut
end
'''

if __name__ == "__main__":
    charger_perso()
    generer_lua()
    generer_md()
    total = sum(1 + (1 if e.get("cutscene") else 0) + len(e.get("jour") or [])
                + len(e.get("nuit") or []) + len(e.get("repetition") or []) + len(e.get("mission") or [])
                for e in list(ENTITES.values()) + list(ESPECES.values()))
    print(f"dialogues_pnj_data.lua + DIALOGUES_PNJ_MARCHE_COULOIR.md générés : "
          f"{len(ENTITES)} entités, {len(ESPECES)} espèces, {len(NUITS)} nuits, {total} répliques")

