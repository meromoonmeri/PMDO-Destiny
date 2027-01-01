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
          [[qm, "happy", f"{no} ! Pour toi, prix d’ami ! ...un ami qui paie tout de suite, hein."],
           [qo, "question", "Un prix d’ami ? Chez toi ? Montre d’abord, ami."],
           [qm, "exclaim", "La marchandise ? Les caisses ne s’ouvrent pas pour les curieux-nez !"]],
          [[qo, "sweating", f"Tes prix ont doublé, {nm} ! Ils ont encore grandi pendant la nuit ?"],
           [qm, "happy", f"Les prix grandissent la nuit. Comme les caisses. Pour toi... presque pareil."]],
        ]
    na, nb = _nom_aff(a), _nom_aff(b)
    return [
      [["a", "question", f"{nb} ! T’as vu passer la caisse avec le gros signe noir ?"],
       ["b", "exclaim", f"Je sais rien, {na} ! Et si je savais... faudrait payer pour savoir !"],
       ["a", "sweating", "La danse habituelle... Bon. Qu’est-ce que tu veux pour ton silence ?"]],
      [["b", "happy", f"{na} ! Tu tombes bien ! J’ai exactement ce qu’il te faut ! Enfin... ce que j’avais hier."],
       ["a", "question", "« Ce que t’avais hier »... C’est nouveau, ou c’est rien du tout ?"],
       ["b", "exclaim", "Nouveau, ancien... Ici les mots, ça se paie aussi !"]],
    ]

# ---------------------------------------------------------------- ENTITES
# Marché noir : entités nommées des defs de reverie_marche_noir/init.lua.
ENTITES = {
 "Cornebre": {
  "espece": "murkrow",
  "nom": "Cornebre",
  "accueil": "Psst ! Moi, c’est [color=#705746]Morgane[color]... Approche-toi... plus près ! Tu as l’air de quelqu’un qui cherche un passage secret, toi.",
  "cutscene": [
   "exclaim",
   "Chut ! La caisse de Corboss a bougé toute seule. Je te jure ! Enfin... je crois."
  ],
  "jour": [
   "Je guette les caisses. Elles bougent quand personne regarde.",
   "Si un tonneau ronfle, c’est qu’il y a un secret dedans. Normal.",
   "Les clients pressés ? Je les laisse courir. Les secrets n’aiment pas courir."
  ],
  "nuit": [
   "La nuit, les caisses chuchotent. Écoute... tu entends ?",
   "Je dors une patte ouverte. Au cas où une caisse s’enfuit."
  ],
  "repetition": [
   "Encore toi ! Tu collectionnes les secrets, ou quoi ?",
   "Chut... les caisses écoutent. Elles racontent tout après."
  ]
 },
 "Gloupti": {
  "espece": "gulpin",
  "nom": "Gloupti",
  "accueil": "Bonjour bonjour ! Moi, c’est [color=#A33EA1]Gaston[color] ! Tu veux goûter la caisse... ou juste la sentir, comme moi ? Miam.",
  "cutscene": [
   "happy",
   "Mmm... ça sent la pomme, le métal... et un truc bizarre. Miam quand même."
  ],
  "jour": [
   "Je goûte les pommes une par une. Pour la science. Enfin, pour miam.",
   "Cette caisse sent le pied. Celle-là sent super bon. Mystère.",
   "Pas touche à mes miettes. Une miette, c’est un petit bout de bonheur."
  ],
  "nuit": [
   "La nuit, tout sent deux fois plus fort. C’est fatigant... et miam.",
   "Moi je gonfle quand c’est la nuit. Ou quand c’est l’heure de manger. Pareil."
  ],
  "repetition": [
   "Re-bonjour ! J’ai déjà goûté trois caisses. Une quatrième ?",
   "Tu sens bon, toi. Comme une pomme propre. Miam."
  ]
 },
 "Farfuret": {
  "espece": "sneasel",
  "nom": "Farfuret",
  "accueil": "Attention où tu marches ! Moi, c’est [color=#705746]Félix[color] ! Le premier qui ouvre une caisse... nettoie tout derrière !",
  "cutscene": [
   "question",
   "Quoi ? Non, je surveille PAS la serrure. C’est elle qui me surveille. Vite, nettoie les miettes !"
  ],
  "jour": [
   "Je nettoie, je range, je brosse. Le marché doit briller, point.",
   "Si Corboss passe, dis que je nettoyais. Comme toujours. Vite.",
   "Les caisses sont pleines de poussière. De la poussière SUSPECTE."
  ],
  "nuit": [
   "La nuit, je compte les caisses. Si le compte baisse... je cours !",
   "Nettoyer la nuit, c’est mieux. Personne pour marcher dans le propre."
  ],
  "repetition": [
   "Encore toi ? Range tes pieds, range tes affaires, range tout ! Vite !",
   "Tu tournes en rond. Les caisses aussi tournent. Coïncidence ? Non."
  ]
 },
 "Roublenard": {
  "espece": "thievul",
  "nom": "Roublenard",
  "accueil": "Ah ! Un client ! Moi, c’est [color=#705746]Robin[color]. Ou un rival déguisé en client ? Montre-moi ta bourse, on va voir.",
  "cutscene": [
   "happy",
   "Héhé... une gemme contre le plan du passage secret. Marché conclu ? ...Je rigole. Peut-être."
  ],
  "jour": [
   "Chez moi, tout s’échange. Même les secrets. Surtout les secrets.",
   "Cette gemme brille trop. Je la garde. Non, je la vends. Oui, je la garde.",
   "Un plan, c’est comme une clé : ça ne sert à rien chez les autres."
  ],
  "nuit": [
   "La nuit, les plans se lisent mieux. Et les poches aussi.",
   "Psst... le plan s’arrête au milieu du lac. C’est fait exprès. Crois-moi."
  ],
  "repetition": [
   "Revoilà le client ! Ou le rival ! Petit doute... mais bienvenue quand même.",
   "Encore toi ? Ma bourse se souvient de toi. Elle tousse, là."
  ]
 },
 "Scorvol": {
  "espece": "gliscor",
  "nom": "Scorvol",
  "accueil": "Ne regarde pas en bas... Moi, c’est [color=#E2BF65]Gustave[color]. Regarde en haut. Les bonnes affaires volent bas, mais lentement.",
  "cutscene": [
   "question",
   "Pourquoi son plan s’arrête au milieu du lac, hein ? Dis... pourquoi ?"
  ],
  "jour": [
   "Le plan rétrécit à chaque nuit. Bientôt il tiendra sur une plume.",
   "Là-haut, le vent sait des choses. Je lui demande doucement.",
   "Ma queue garde le plan. Elle ne sait pas lire. Mais elle garde bien."
  ],
  "nuit": [
   "La nuit, le lac dort. Mon plan aussi. Réveille-les à l’aube.",
   "Un plan incomplet, c’est comme une aile sans vent. Ça flotte mal."
  ],
  "repetition": [
   "Encore toi... Tu as vu le milieu du plan ? Il est toujours au milieu.",
   "Lentement... doucement... les affaires aussi, quand elles sont vraies."
  ]
 },
 "Tenefix": {
  "espece": "sableye",
  "nom": "Tenefix",
  "accueil": "Héhé ! Moi, c’est [color=#735797]Gemma[color] ! Bienvenue chez les joyaux ! Attention à ta poche... et à tes cheveux. Et à tout.",
  "cutscene": [
   "happy",
   "Héhéhé ! Et pourquoi ma gemme est déjà dans TA poche ? ...Je plaisante. Ou pas."
  ],
  "jour": [
   "Je cache des gemmes partout. Même ici. Même là. Oui, même là.",
   "Une gemme brillante, ça rend tout le monde gentil. Surtout moi.",
   "Tu as compté tes poches ? Non ? Bien. Héhé."
  ],
  "nuit": [
   "La nuit, mes gemmes brillent toutes seules. Pratique pour retrouver les poches.",
   "Héhé... la nuit, les ombres volent mieux que les caisses."
  ],
  "repetition": [
   "Te revoilà ! Ta poche me manquait. Elle brille toujours autant ?",
   "Encore toi ! Je t’ai mis un caillou dans la poche hier. Cadeau, hein."
  ]
 },
 "Ectoplasma": {
  "espece": "gengar",
  "nom": "Ectoplasma",
  "accueil": "Bienvenue ! Bienvenue ! Moi, c’est [color=#735797]Mortimer[color] ! Ici on achète dans le noir, et on rigole aussi. Bouh ! ...Pardon.",
  "cutscene": [
   "happy",
   "Héhé... tu sens ça ? L’odeur d’un premier acheteur tout frais ! Miam... non, je rigole."
  ],
  "jour": [
   "Bouh ! ...Tu as sauté ! Encore ! Encore !",
   "Moi je vends des Cristaux Z. Et des frayeurs gratuites. Le prix est pareil : zéro.",
   "Traverser les murs, c’est mon raccourci préféré. Et mon sport."
  ],
  "nuit": [
   "La nuit, je suis deux fois plus rigolard. C’est scientifique. Plus ou moins.",
   "Le noir et moi, on est copains. Il me prête son noir, je lui prête mes rires."
  ],
  "repetition": [
   "Encore toi ! Bouh ! ...Tu t’habitues. C’est triste. Et drôle.",
   "Re-bouh ! Un jour tu ne sursauteras plus. Ce jour-là, je serai triste."
  ]
 },
 "Corboss": {
  "espece": "honchkrow",
  "nom": "Corboss",
  "accueil": "Ici, on ne demande pas d’où viennent les caisses. Moi, c’est [color=#705746]Victor[color]. On les ouvre. Point.",
  "cutscene": [
   "question",
   "Hmm. Un nouveau bec dans mon marché. ...Présente-toi proprement."
  ],
  "jour": [
   "Les Méga-Gemmes ne se paient qu’en Black Tickets. Pas de monnaie, pas de gemme.",
   "Une caisse fermée, c’est un secret bien gardé. Garde-le.",
   "Je vends les bonnes gemmes. Aux bonnes personnes. Toi... on verra."
  ],
  "nuit": [
   "La nuit, mon marché dort une patte ouverte. Comme moi.",
   "Les rares brillent plus fort la nuit. C’est pour ça que je les garde près de moi."
  ],
  "repetition": [
   "Encore toi. Tes poches sont pleines, cette fois ?",
   "Tu reviens souvent. Les clients sérieux reviennent souvent."
  ]
 },
 "Mimiqui": {
  "espece": "mimikyu",
  "nom": "Mimiqui",
  "accueil": "Psst... moi, c’est [color=#735797]Mimi[color]... la galerie de gauche mène à [color=#F8C060]Rêverie Town[color]. Je n’ai rien dit. Tu n’as rien entendu.",
  "cutscene": [
   "question",
   "Tu... tu me vois bien ? Le déguisement tient ? Ne réponds pas trop vite..."
  ],
  "jour": [
   "Les caisses mystères ? Je les garde au chaud. Sous mon déguisement. Chut.",
   "Si la boîte scellée bouge... c’est elle qui veut s’ouvrir. Pas moi. ...Bon, un peu moi.",
   "Je me cache derrière les stands. Les stands sont mes copains."
  ],
  "nuit": [
   "La nuit, mon déguisement pleure tout seul. C’est la poussière. Je crois.",
   "Dans le noir, on me voit encore mieux. C’est bizarre, hein ?"
  ],
  "repetition": [
   "Encore toi ! ...Pardon d’avoir sursauté. Mon déguisement a sursauté aussi.",
   "Re-bonjour... Tu restes un peu ? Les caisses aiment les visites. Moi aussi."
  ]
 },
 "CornebreGuet": {
  "espece": "murkrow",
  "nom": "Cornebre (guet)",
  "accueil": "Tu vois le tonneau, là ? Moi, c’est [color=#705746]Gwen[color]. Ce matin il était vide. Maintenant il ronfle. Normal ? NON.",
  "cutscene": [
   "exclaim",
   "LE TONNEAU RONFLE ! Les tonneaux ne ronflent PAS ! Quelque chose se trame !"
  ],
  "jour": [
   "Je surveille le tonneau. Il dort mieux que moi. Injuste.",
   "Si le tonneau bouge, je cours. Si je cours, tu cours. C’est la règle.",
   "Un tonneau qui ronfle... c’est un secret qui dort. Chuuut."
  ],
  "nuit": [
   "La nuit, le tonneau ronfle plus fort. Il fait des rêves de caisses.",
   "Je guette toute la nuit. Le tonneau, lui, il guette en dormant."
  ],
  "repetition": [
   "Encore toi ! Le tonneau te connaît déjà. Il ronfle pour toi, je crois.",
   "Tu reviens voir le tonneau ? Tout le monde revient voir le tonneau."
  ]
 },
 "Fouinar": {
  "espece": "weavile",
  "nom": "Fouinar",
  "accueil": "Chut ! Moi, c’est [color=#705746]Paulin[color]... Je cherche la caisse qui sent la Baie Oran... pas celle qui sent les pieds.",
  "cutscene": [
   "question",
   "Tu as senti ? Non ? Alors fouille du regard. Doucement. Avec le nez."
  ],
  "jour": [
   "Mon nez sait tout. Il sent les pommes, les clés, les menteurs.",
   "La caisse de droite sent le pied. Celle de gauche sent le secret. Choisis bien.",
   "Je fouine partout. C’est mon travail. Et mon sport. Et ma passion."
  ],
  "nuit": [
   "La nuit, mon nez double de puissance. Ne me demandez pas pourquoi.",
   "Snif snif... cette nuit sent la Baie Oran. Je la tiens, presque."
  ],
  "repetition": [
   "Snif... te revoilà ! Tu sens la même chose qu’hier. Bien.",
   "Encore toi ! Mon nez te reconnaît avant tes pieds."
  ]
 },
 "Cradopaud": {
  "espece": "croagunk",
  "nom": "Cradopaud",
  "accueil": "Yo. Moi, c’est [color=#A33EA1]Roger[color]. Miaouss veut me vendre un double des clés. Il a oublié un détail : c’est MOI qui ai changé la serrure.",
  "cutscene": [
   "sweating",
   "La serrure ? Changée hier. Miaouss va le découvrir demain. Suspense."
  ],
  "jour": [
   "Une serrure neuve, ça se respecte. Pas de double. Pas de copié-collé.",
   "Miaouss et ses clés... toutes fausses. Sauf la finition. La finition est belle.",
   "Ici, on ferme les portes. Fort. Pour que ça reste fermé."
  ],
  "nuit": [
   "La nuit, la serrure chante toute seule. Elle est fière d’elle.",
   "Je dors contre la porte. Comme ça, personne ne passe sans... yo. Sans moi."
  ],
  "repetition": [
   "Encore toi. La serrure t’a entendu arriver. Elle bougonne.",
   "Yo. Toujours debout ? La serrure, oui. Moi aussi, à contrecœur."
  ]
 },
 "Miaouss": {
  "espece": "meowth",
  "nom": "Miaouss",
  "accueil": "La clé ne tourne pas... Moi, c’est [color=#A8A77A]Mistigri[color] ! MAIS regarde-moi cette finition ! Une œuvre d’art !",
  "cutscene": [
   "happy",
   "Une clé qui ne tourne pas, c’est un mystère. Et les mystères... ça se collectionne."
  ],
  "jour": [
   "J’ai cent clés. Aucune ne marche. Cent chefs-d’œuvre.",
   "Celle-ci brille. Celle-là chante. Celle d’à côté... ne tourne pas. Parfait.",
   "Un collectionneur, ça ne teste pas. Ça admire."
  ],
  "nuit": [
   "La nuit, mes clés brillent toutes seules. Une collection qui luit, c’est rare.",
   "Je compte mes clés avant de dormir. Une, deux... cent. Encore raté."
  ],
  "repetition": [
   "Te revoilà ! Apporte une clé neuve, je l’échange contre deux vieilles !",
   "Encore toi ! Ma collection te dit bonjour. Elles ne tournent pas, mais elles saluent."
  ]
 },
 "koffing": {
  "espece": "koffing",
  "nom": "Smogo",
  "accueil": "Bwoum ! ...Pardon. Moi, c’est [color=#A33EA1]Raoul[color]. Ici on tousse d’abord, on parle après. C’est la politesse.",
  "cutscene": [
   "question",
   "Bwoum... tu as vu ? Ma fumée a dessiné une clé. Encore un message bizarre."
  ],
  "jour": [
   "Ma fumée sent la soupe quand je suis content. La soupe baveuse.",
   "Tousse avec moi ! Bwoum ! Voilà, on est copains.",
   "Les caisses fermées, ça fume mal. Les caisses ouvertes... aussi."
  ],
  "nuit": [
   "La nuit, ma fumée brille un peu. Les étoiles jalouses, je les connais.",
   "Bwoum... de nuit, tousser fatigue moins le nez des autres. Presque."
  ],
  "repetition": [
   "Bwoum ! Encore toi ! Ma fumée te reconnaît. Elle tousse de joie.",
   "Tu reviens ? Bwoum ! C’est le mot de passe du marché, ça."
  ]
 },
 "gastly": {
  "espece": "gastly",
  "nom": "Fantominus",
  "accueil": "Bwaaa... Pardon. Moi, c’est [color=#735797]Caspar[color]. Un fantôme qui bâille, au marché, c’est presque normal.",
  "cutscene": [
   "exclaim",
   "Bouh ! ...Désolé. Je m’entraîne à faire peur aux caisses. Elles ne bougent jamais."
  ],
  "jour": [
   "Je flotte, je bâille, je flotte encore. C’est mon programme.",
   "Les caisses ne sursautent jamais. Même pas avec mes meilleurs bouh.",
   "Si je deviens grand, je ferai peur aux grandes caisses. Les petites aussi."
  ],
  "nuit": [
   "La nuit, je bâille en flottant. C’est comme voler, mais fatigué.",
   "Un fantôme endormi fait presque pas peur. Presque."
  ],
  "repetition": [
   "Bwaaa... encore toi. Pardon, je bâille de joie. Enfin... je crois.",
   "Bouh ! ...Raté encore. Les caisses sont tes amies, je vois."
  ]
 },
 "spiritomb": {
  "espece": "spiritomb",
  "nom": "Spiritomb",
  "accueil": "Cent huit âmes dans ma tête... et une seule parle ce soir. Moi, c’est [color=#735797]Oscar[color]. Salutations, visiteur.",
  "cutscene": [
   "question",
   "Tu entends ? Mes âmes murmurent. Elles choisissent tes poches. ...Je plaisante. Peut-être."
  ],
  "jour": [
   "Première âme : bonjour. Deuxième âme : bouh. Troisième : elle réfléchit.",
   "Mes clés ? Ce sont les âmes qui les ont cachées. Elles aiment les mystères.",
   "Cent huit avis, zéro décision. C’est ma force."
  ],
  "nuit": [
   "La nuit, les âmes parlent plus fort. Je dors avec des bouchons en rêve.",
   "108 âmes qui rêvent en même temps : ça fait un gros ronflement."
  ],
  "repetition": [
   "Te revoilà ! Les âmes votent... à l’unanimité... je crois... environ.",
   "Encore toi ! Une âme dit bonjour, les autres disent rien. C’est la majorité."
  ]
 },
 "weezing": {
  "espece": "weezing",
  "nom": "Smogogo",
  "accueil": "Bwo-koff ! Deux têtes, deux avis, un seul marché. Moi, c’est [color=#A33EA1]Hector[color] ! Bienvenue ! ...Et re-bienvenue !",
  "cutscene": [
   "happy",
   "La tête de gauche dit bonjour. Celle de droite dit... bonjour aussi. Miracle !"
  ],
  "jour": [
   "Tête de gauche : j’aime les caisses. Tête de droite : moi aussi. Équipe !",
   "On tousse en chœur. La musique du marché. Bwoum bwoum !",
   "Si on n’est pas d’accord, on tousse plus fort. Ça tranche tout."
  ],
  "nuit": [
   "La nuit, on se dispute doucement pour ne pas réveiller les caisses endormies.",
   "Deux têtes, deux rêves. Ce soir, on rêve tous les deux de soupe."
  ],
  "repetition": [
   "Bwo-koff ! Encore toi ! Tête de gauche : content. Tête de droite : content aussi.",
   "Te revoilà ! On a voté : tu es bienvenu. Deux voix... plus une toux."
  ]
 },
 "zubat": {
  "espece": "zubat",
  "nom": "Nosferapti",
  "accueil": "Attention, plafond bas et grandes oreilles : moi, c’est [color=#A33EA1]Ulric[color]... je t’ai entendu arriver AVANT tes pieds !",
  "cutscene": [
   "question",
   "Chuuu ! ...Pardon. Je teste mes cris. Les caisses adorent les échos. Surtout quand je ne dors pas."
  ],
  "jour": [
   "Chuu ! Je crie dans le couloir et le couloir me répond. Copain.",
   "Mes oreilles entendent les serrures penser. C’est fatigant.",
   "Je dors la tête en bas. Comme ça, rien ne m’échappe. Sauf le sommeil."
  ],
  "nuit": [
   "La nuit, mes cris portent plus loin. Les caisses tremblent doucement.",
   "Chuuu... la nuit, je chuchote. Enfin, j’essaie. C’est dur."
  ],
  "repetition": [
   "Chuu ! Encore toi ! Mes oreilles t’ont reconnu avant tes chaussures.",
   "Te revoilà ! Je t’ai entendu au bout du couloir. Bravo."
  ]
 },
 "skuntank": {
  "espece": "skuntank",
  "nom": "Moufflair",
  "accueil": "Approche... non attends, reste là. Moi, c’est [color=#A33EA1]Bruno[color]. Mon parfum arrive toujours avant moi. Il est poli, lui.",
  "cutscene": [
   "happy",
   "Tu tiens bon ? Beaucoup abandonnent au premier jet. Toi, tu es un héros du nez."
  ],
  "jour": [
   "Je sens la soupe oubliée. C’est mon parfum de fête.",
   "Les gens reculent quand j’arrive. C’est un accueil, ça compte.",
   "Mon jet fait tousser les caisses. Elles applaudissent à leur façon."
  ],
  "nuit": [
   "La nuit, je sens deux fois plus fort. Le marché dort mieux loin de moi.",
   "Je parfume le couloir pour les visiteurs. De rien. Vraiment, de rien."
  ],
  "repetition": [
   "Te revoilà ! Tu tiens toujours bon. Mon parfum t’apprécie. Rare.",
   "Encore toi... recule un peu. Non, reste. Le juste milieu, c’est compliqué."
  ]
 },
 "dusclops": {
  "espece": "dusclops",
  "nom": "Téraclope",
  "accueil": "Mon œil voit tout. Moi, c’est [color=#735797]Onyx[color]. Surtout ce que tu caches. Surtout tes poches.",
  "cutscene": [
   "question",
   "Hmm. Ton ombre a deux secondes d’avance sur toi. La mienne a deux secondes de retard. Étrange, non ?"
  ],
  "jour": [
   "Je regarde les caisses toute la journée. Elles ne clignent jamais des yeux. Nous sommes pareils.",
   "Un œil, ça suffit pour voir les secrets. Les autres trucs, c’est du bonus.",
   "Ne cache rien devant moi. Je vois même... derrière."
  ],
  "nuit": [
   "La nuit, mon œil brille dans le noir. Les caisses le prennent pour une étoile.",
   "Je rêve avec un seul œil ouvert. L’autre rêve... il n’y en a pas."
  ],
  "repetition": [
   "Te revoilà. Mon œil t’a reconnu. Il ne se trompe jamais. Il se répète, parfois.",
   "Encore toi ! ...Je t’ai vu venir. Je vois toujours venir. C’est mon travail."
  ]
 },
 "duskull": {
  "espece": "duskull",
  "nom": "Skelénox",
  "accueil": "Je... je ne te suis pas. Moi, c’est [color=#735797]Timmy[color]... Je flotte juste derrière toi par hasard. Tout le temps. Par hasard.",
  "cutscene": [
   "question",
   "Oh ! Tu m’as vu ? Je... je m’entraînais à ne pas être vu. Raté encore."
  ],
  "jour": [
   "Si tu me vois flotter, c’est que tu regardes derrière toi. Logique... ou pas.",
   "Je connais tous les coins sombres. C’est mon salon. À moi tout seul.",
   "Pardon si je flotte trop près. Je flotte comme je peux."
  ],
  "nuit": [
   "La nuit, je flotte plus doucement. Pour ne pas réveiller les caisses.",
   "Dans le noir, je me sens moins vu. C’est mon moment préféré."
  ],
  "repetition": [
   "Encore toi... Je ne te suivais pas. Je flottais. Nuance.",
   "Te revoilà ! Je... je partais. Enfin, je flottais ailleurs. Salut."
  ]
 },
 "ekans": {
  "espece": "ekans",
  "nom": "Ékans",
  "accueil": "Sss... Moi, c’est [color=#A33EA1]Sibila[color]. Bienvenue dans les dessous. Ici, les affaires serpentent doucement.",
  "cutscene": [
   "question",
   "Le tonneau ronfle, les caisses glissent... Tout le marché bouge quand on regarde ailleurs."
  ],
  "jour": [
   "Sss... je serpente entre les stands. C’est plus rapide que marcher. Et plus rigolo.",
   "Ma queue dessine des serpentins dans la poussière. C’est ma signature.",
   "Les secrets ont une odeur. Je la suis, lentement."
  ],
  "nuit": [
   "La nuit, je dors enroulé autour d’une caisse. Pour la protéger. Et la garder.",
   "Sss... la nuit, le marché serpente encore plus doucement."
  ],
  "repetition": [
   "Sss... te revoilà. Ma queue t’a vu arriver avant moi. Elle est fière.",
   "Encore toi ! Les serpentins continuent. Suis-les, ils mènent partout."
  ]
 },
 "Crocorible": {
  "espece": "krookodile",
  "nom": "Crocorible",
  "accueil": "Stop ! ...Ah, c’est toi. Moi, c’est [color=#E2BF65]Bastos[color], le chef du couloir. Le couloir est à moi. Les baskets des ptits aussi. Circulation !",
  "cutscene": [
   "exclaim",
   "LE PREMIER QUI COURT, JE LUI CROQUE LES BASKETS ! ...C’est la règle. Il n’y en a pas d’autre."
  ],
  "jour": [
   "On garde. On surveille. On croque si ça court. C’est simple, hein ?",
   "Le portail ? Il s’ouvre pour les ptits sages. Les autres... demi-tour !",
   "Moi c’est le chef. Escroco croque. Mascaïman compte. Chacun son travail."
  ],
  "nuit": [
   "La nuit, je garde encore mieux. C’est pas possible... si, c’est possible.",
   "Les ptits qui dorment pas... je les vois. Je les surveille en dormant."
  ],
  "repetition": [
   "Encore toi ! Tu ne cours pas ? Bon. Circulation, alors.",
   "Revoilà les ptits ! Escroco, position ! ...Il est déjà en position. Position !"
  ]
 },
 "Baggaïd": {
  "espece": "scrafty",
  "nom": "Baggaïd",
  "accueil": "Yo. Moi, c’est [color=#C22E28]Kevin[color]. On garde le couloir, nous. Toi, tu passes doucement. Et tu touches à rien. Surtout pas à mon pantalon.",
  "cutscene": [
   "question",
   "Doucement, j’ai dit ! Les pierres ont des oreilles, ici. Et mon pantalon a des trous. Notez."
  ],
  "jour": [
   "Mon pantalon, il tombe tout seul. C’est le vent. Ou la gravité. Coupable : la gravité.",
   "Je fais peur aux caisses. Elles tremblent toutes seules. Enfin... presque.",
   "Le couloir, c’est mon salon. T’as pas vu mon tapis ? Il est invisible. Style."
  ],
  "nuit": [
   "La nuit, je garde en dormant. Un œil. L’autre... il préfère aussi.",
   "Yo... la nuit, mon pantalon ronfle. Les pierres écoutent. Tout le monde écoute."
  ],
  "repetition": [
   "Yo, revoilà. Mon pantalon te salue. Il tient à peine, mais il salue.",
   "Encore toi ! Doucement, hein. Le couloir est fragile. Et mon pantalon aussi."
  ]
 },
 "Lanssorien — endormi": {
  "espece": "dragapult",
  "nom": "Lanssorien",
  "accueil": "Zzz... encore cinq minutes... Moi, c’est [color=#6F35FC]Dodo[color]... Le portail est à moi... Zzz... tu disais ?",
  "cutscene": [
   "question",
   "...Cinq minutes... sauf si c’est important... les caisses peuvent attendre... Zzz..."
  ],
  "jour": [
   "Zzz... je garde le couloir en dormant. C’est plus efficace. Je crois.",
   "Si je ronfle, c’est que je surveille très fort. Zzz... super fort.",
   "Le couloir... c’est mon lit géant. Avec des virages. Zzz..."
  ],
  "nuit": [
   "Zzz... la nuit, je dors encore mieux. Cinq minutes... jusqu’au matin...",
   "Les caisses... elles rêvent aussi... en ronflant... Zzz..."
  ],
  "repetition": [
   "Zzz... encore toi... cinq minutes... je te revois après... Zzz...",
   "...Tu disais ? Je rêvais que je gardais le couloir. Ça a marché. Zzz..."
  ]
 },
 "Cizayox": {
  "espece": "scizor",
  "nom": "Cizayox",
  "accueil": "Touche pas aux brasiers. Moi, c’est [color=#A6B91A]Max[color]. Ils ronflent, et ils mordent. Et tiens-toi droit.",
  "cutscene": [
   "question",
   "Mes pinces gardent le couloir. Elles détestent les doigts qui traînent. Et les miettes."
  ],
  "jour": [
   "Je range le couloir au millimètre. Une feuille ? Je la coupe. Net.",
   "Mes pinces coupent tout : le bois, les fils, les excuses.",
   "Un couloir propre, c’est un couloir gardé. Logique de pince."
  ],
  "nuit": [
   "La nuit, je range les ombres. Elles traînent partout. Coupez, rangez.",
   "Mes pinces dorment une patte ouverte. Au cas où. Toujours au cas où."
  ],
  "repetition": [
   "Toi. Encore. Tiens-toi droit. Voilà. Merci. ...Encore.",
   "Revoilà. Le couloir est propre. Merci de ne rien salir. Cette fois."
  ]
 },
 "Dimoret": {
  "espece": "weavile",
  "nom": "Dimoret",
  "accueil": "Psst... Moi, c’est [color=#705746]Flash[color]... une plume contre un secret, ça se négocie vite. Très vite.",
  "cutscene": [
   "happy",
   "Psst... t’as entendu le tonneau ? Non ? Viens, je te raconte en échange d’une plume."
  ],
  "jour": [
   "Les plumes, ça vaut de l’or quand elles racontent des secrets.",
   "Je collectionne les chuchotements. Ils valent plus que les cailloux.",
   "Un secret bien gardé, c’est comme une plume : ça s’envole si on le lâche."
  ],
  "nuit": [
   "La nuit, les secrets chuchotent plus fort. J’écoute tout. Tout tout.",
   "Psst... le tonneau ronfle encore. Je te le revends demain, si tu veux."
  ],
  "repetition": [
   "Te revoilà ! Une plume pour un secret ? Toujours le même prix. ...C’est moi qui ai dit ça.",
   "Encore toi ! Mes secrets t’attendent. Ils sont patients. Pas moi."
  ]
 },
 "Escroco": {
  "espece": "krokorok",
  "nom": "Escroco",
  "accueil": "Le premier qui court dans le couloir, je lui croque les baskets ! Moi, c’est [color=#E2BF65]Bibi[color] ! C’est moi qui ai dit ça en premier !",
  "cutscene": [
   "exclaim",
   "Cours pas ! Je croque ! C’est mon travail ET ma passion ! Et les baskets sont mes préférées !"
  ],
  "jour": [
   "Je croque les cailloux quand il y a rien à croquer. Ça fait les dents.",
   "Les baskets neuves sentent super bon. Je résiste. À peine.",
   "Moi je garde le couloir ET je croque. Double travail, double fierté !"
  ],
  "nuit": [
   "La nuit, je croque les ombres. Elles ont un sale goût. Mais bon.",
   "Dormir ? Non ! Je garde ! En croquant doucement. Pour ne pas réveiller le chef."
  ],
  "repetition": [
   "Encore toi ! Tes baskets sont toujours là ! Je... je résiste. Pour le chef.",
   "Te revoilà ! Je te croque pas. C’est promis. ...Promis presque."
  ]
 },
 "Escroco 2": {
  "espece": "krokorok",
  "nom": "Escroco (second poste)",
  "accueil": "Moi aussi je croque les baskets ! Moi, c’est [color=#E2BF65]Jojo[color] ! Double poste, double dentition ! Position !",
  "cutscene": [
   "happy",
   "Tu connais l’autre Escroco ? Non ? Lui non plus, il paraît. ...C’est moi, l’autre. Enfin, le second."
  ],
  "jour": [
   "Le chef dit : position. Je dis : position ! ...Je copie bien, hein ?",
   "Je croque comme le premier. Presque aussi bien. Presque.",
   "Deux Escroco, un couloir, zéro basket croquée. Pour l’instant."
  ],
  "nuit": [
   "La nuit, je garde deux fois plus fort. Le chef dort, moi je double.",
   "Position... position... je tiens la position même en dormant. Presque."
  ],
  "repetition": [
   "Encore toi ! Position ! ...C’est le chef qui dit ça. Moi je surveille tes baskets.",
   "Te revoilà ! Le premier Escroco te salue. Moi aussi. On est deux, c’est plus fort."
  ]
 },
 "Mangriff": {
  "espece": "zangoose",
  "nom": "Mangriff",
  "accueil": "Si tu sens les griffes, c’est que t’as couru trop vite. Moi, c’est [color=#A8A77A]Serge[color]... ...Pardon. Réflexe.",
  "cutscene": [
   "question",
   "Attention ! ...Non, rien. C’est Séviper qui traîne dans ma tête. Il y fait des serpentins."
  ],
  "jour": [
   "Mes griffes rangent le couloir. Et coupent les liens. Et les excuses.",
   "Séviper ? Là-bas. Non, pas là-bas. Partout. Il serpente partout.",
   "Je cours vite. Trop vite. C’est pour attraper... rien. Mais vite."
  ],
  "nuit": [
   "La nuit, mes griffes rêvent de Séviper. Je me réveille en les rangeant.",
   "Le couloir, la nuit, ça griffe dans le noir. C’est moi. Pardon."
  ],
  "repetition": [
   "Encore toi ! Tes baskets sont rapides. Mes griffes les saluent. De loin.",
   "Te revoilà ! Séviper t’a vu aussi, je parie. Il serpente derrière. ...Non, je rigole."
  ]
 },
 "Séviper": {
  "espece": "seviper",
  "nom": "Séviper",
  "accueil": "On garde le couloir. Moi, c’est [color=#A33EA1]Sissi[color]. Toi, tu passes doucement. Et tu regardes pas ma queue.",
  "cutscene": [
   "happy",
   "Doucement... ma queue dessine des serpentins sur le sol. C’est beau, hein ? Ne marche pas dedans."
  ],
  "jour": [
   "Je serpente partout. Mangriff court partout. On se croise. On grogne. On continue.",
   "Ma queue sait dessiner des spirales. Mangriff, lui, sait que griffer.",
   "Le couloir est à moi la moitié du temps. L’autre moitié... je négocie."
  ],
  "nuit": [
   "La nuit, je serpente en rêvant. Mangriff aussi, probablement. Rivalité de sommeil.",
   "Sss... la nuit, mes serpentins brillent dans la poussière. Bel art."
  ],
  "repetition": [
   "Te revoilà. Mes serpentins te reconnaissent. Ils tournent autour. ...C’est bon signe.",
   "Encore toi ! Passe doucement. Mangriff dort vite. Enfin... il griffe en dormant."
  ]
 }
}

ESPECES = {
 "furret": {
  "espece": "furret",
  "nom": "Fouinette",
  "accueil": "Moi, c’est [color=#A8A77A]Fifi[color] ! Oh ! Un visiteur ! Moi je passe par le couloir le soir, c’est mon rituel préféré !",
  "cutscene": [
   "happy",
   "Tu sens ? Ça sent le soir et les caisses. Mon nez est en fête !"
  ],
  "jour": [
   "Je serpente jusqu’à [color=#F8C060]Rêverie Town[color] et je reviens avant la nuit. Enfin... presque toujours.",
   "Les passages étroits ? C’est mon terrain de jeu. Et mon raccourci.",
   "Mon corps est long comme un chemin. Je croise des gens partout."
  ],
  "nuit": [
   "Ce soir je suis de passage au marché ! Les caisses fermées me rendent curieuse curieuse.",
   "La nuit, je serpente entre les stands. Snif snif, tout sent bon."
  ],
  "repetition": [
   "Te revoilà ! Tu suis le même chemin que moi, on dirait. Copain de couloir !",
   "Encore toi... Le couloir du soir a ses habitués. Bienvenue au club !"
  ]
 },
 "sandile": {
  "espece": "sandile",
  "nom": "Escroco (jeune)",
  "accueil": "Moi, c’est [color=#E2BF65]Dino[color] ! Je mords les talons pour apprendre ! Le couloir, c’est mon école !",
  "cutscene": [
   "exclaim",
   "Aïe... pardon ! Je testais ton talon. Il est officiellement croqué !"
  ],
  "jour": [
   "Je mords les talons pour apprendre. Aujourd’hui c’était le tien. Bravo, talon.",
   "Escroco mon grand frère garde le poste du sud. Moi, je garde les talons.",
   "Le sable du couloir sent les baskets neuves. Mon dessert préféré !"
  ],
  "nuit": [
   "La nuit, je rôde dans le couloir et je croque les ombres. Et les talons.",
   "Ce soir c’est mon premier marché ! Mes premières caisses ! Ma grande soirée !"
  ],
  "repetition": [
   "Encore toi ! Ton talon est plus dur qu’hier. Je progresse, tu progresses !",
   "Re-bonjour, talon ! ...Pardon, re-bonjour toi. Le talon me distrait."
  ]
 },
 "arbok": {
  "espece": "arbok",
  "nom": "Arbok",
  "accueil": "Moi, c’est [color=#A33EA1]Sssara[color] ! Sss... le motif sur ma poitrine te salue. Nous parlons bas, mais gentiment.",
  "cutscene": [
   "question",
   "Mon motif change de tête quand je suis content. Là... il réfléchit. Comme moi."
  ],
  "jour": [
   "Mon motif fait semblant d’être effrayant. C’est un déguisement. Comme Mimiqui.",
   "Je serpente doucement. Les secrets aiment les serpents silencieux.",
   "Si mon motif sourit, c’est bon. S’il boude... boude avec lui."
  ],
  "nuit": [
   "La nuit, mon motif change encore. Il aime les nouvelles têtes.",
   "Sss... la nuit, je dors les yeux ouverts. Les motifs veillent."
  ],
  "repetition": [
   "Sss... te revoilà. Mon motif te reconnaît. Il change justement de tête.",
   "Encore toi ! Mon motif dit bonjour. Enfin... il essaie. Il est timide."
  ]
 },
 "toxicroak": {
  "espece": "toxicroak",
  "nom": "Coatox",
  "accueil": "Moi, c’est [color=#A33EA1]Gontran[color] ! Yo, du calme. Mon venin reste dans mes joues. Sauf pour les serrures... et les mauvais joueurs.",
  "cutscene": [
   "sweating",
   "Touche pas aux joues ! Les sacs de venin, c’est pour les autres. ...Et les serrures."
  ],
  "jour": [
   "Yo. Moi je garde les portes. Et mes joues gardent le venin. Chacun son travail.",
   "Le venin, ça colle aux doigts. Ne touche pas aux doigts.",
   "Je coasse quand je suis content. Coac ! Voilà."
  ],
  "nuit": [
   "La nuit, mes joues brillent un peu. C’est le venin qui se déguise en lampe.",
   "Yo... la nuit, je monte la garde en coassant doucement. Coac..."
  ],
  "repetition": [
   "Te revoilà. Mes joues te disent yo. En silence. Elles sont pleines.",
   "Encore toi ! Coac ! Pardon. C’est mon bonjour officiel. Le premier aussi."
  ]
 },
 "tatsugiri": {
  "espece": "tatsugiri",
  "nom": "Tatsugiri",
  "accueil": "Moi, c’est [color=#6390F0]Nori[color] ! ...Glou glou. Pardon, coutume des profondeurs. Ici on se présente avec des bulles.",
  "cutscene": [
   "happy",
   "Glou ! Tu as vu la bulle ? Elle dit bonjour à ta place. Glou glou."
  ],
  "jour": [
   "Glou... je nage dans l’air du marché. C’est comme dans l’eau, mais sans l’eau.",
   "Les bulles, c’est ma langue. Glou = bonjour. Glou glou = comment ça va ?",
   "Je tourne doucement. Les questions me font tourner. Les réponses aussi."
  ],
  "nuit": [
   "...Glou... la nuit, mes bulles brillent. Les caisses les prennent pour des étoiles.",
   "Glou glou... je dors en flottant. Comme une bulle fatiguée."
  ],
  "repetition": [
   "Glou ! Encore toi. Ma bulle te reconnaît. Glou glou !",
   "...Glou... tu reviens souvent. Ma bulle grossit à chaque visite."
  ]
 },
 "drapion": {
  "espece": "drapion",
  "nom": "Drapion",
  "accueil": "Moi, c’est [color=#A33EA1]Vic[color] ! Ne t’approche pas par derrière. Ma queue pique les surprises avant que je les voie.",
  "cutscene": [
   "question",
   "Tu as compté mes pinces ? Trois paires. Chacune a son avis. Et ma queue a le dernier."
  ],
  "jour": [
   "Ma queue fait tout avant moi. Elle pique, elle teste, elle approuve.",
   "Les pinces, c’est pour tenir. La queue, c’est pour décider. Moi, je regarde.",
   "Je n’aime pas les surprises. Ma queue non plus. On s’entend bien."
  ],
  "nuit": [
   "La nuit, ma queue veille toute seule. Je dors entre mes pinces.",
   "Trois paires de pinces, une queue décidée : la nuit est à moi. Enfin... à elle."
  ],
  "repetition": [
   "Encore toi. Ma queue approuve. C’est rare. Profite.",
   "Te revoilà ! Mes pinces ont compté tes visites. Elles ne se trompent jamais."
  ]
 },
 "haunter": {
  "espece": "haunter",
  "nom": "Spectrum",
  "accueil": "Héhéhé ! Un visiteur ! Moi, c’est [color=#735797]Boo[color], la version qui rit de Fantominus. Enchanté !",
  "cutscene": [
   "happy",
   "Bouh ! ...Tu sursautes bien. J’adore. Fantominus bâille, moi je ris. Chacun son talent."
  ],
  "jour": [
   "Je traverse les murs pour dire bonjour. C’est plus rigolo que la porte.",
   "Héhé ! Les caisses tremblent quand je ris. Elles applaudissent, je crois.",
   "Moi et Fantominus ? Copains. Lui bâille, moi je ris. Équipe complète."
  ],
  "nuit": [
   "La nuit, mon rire porte plus loin. Les caisses dansent doucement.",
   "Héhéhé... la nuit, je ris moins fort. Pour laisser dormir les caisses. Enfin... presque."
  ],
  "repetition": [
   "Te revoilà ! Héhé ! Ton sursaut me manquait. ...Je rigole, tu adores ça.",
   "Encore toi ! Bouh ! Raté ? Non... tu as bougé une oreille. Ça compte."
  ]
 },
 "misdreavus": {
  "espece": "misdreavus",
  "nom": "Feuforêve",
  "accueil": "Moi, c’est [color=#735797]Luna[color] ! Tu... tu me vois ? Oh tant mieux. Je flotte entre les stands pour mieux entendre.",
  "cutscene": [
   "question",
   "Chuu... Si je touche tes peurs, elles deviennent toutes douces. Tu veux essayer ?"
  ],
  "jour": [
   "Je flotte partout. Les coins sombres, c’est chez moi.",
   "Tes peurs ? Je les cache sous mon chapeau. Elles y dorment bien.",
   "Chuu... les caisses chuchotent la nuit. Moi je les écoute en flottant."
  ],
  "nuit": [
   "La nuit, mes cheveux dansent tout seuls. C’est eux qui gardent le marché.",
   "Je flotte plus doucement la nuit. Pour ne réveiller personne. Sauf les caisses."
  ],
  "repetition": [
   "Te revoilà... Je te voyais venir en flottant. Enfin... je crois.",
   "Encore toi ! Mes cheveux te saluent. Ils dansent pour les copains."
  ]
 },
 "mismagius": {
  "espece": "mismagius",
  "nom": "Magirêve",
  "accueil": "Moi, c’est [color=#735797]Presto[color] ! Bienvenue, petit rêveur ! Mon chapeau de sorcière connaît toutes les nuits du marché.",
  "cutscene": [
   "happy",
   "Abracadabra... Non, je plaisante. Mais j’aurais pu. Hihi."
  ],
  "jour": [
   "Abracadabra... et hop ! Non. Rien. Mais c’était beau, hein ?",
   "Mon chapeau garde les secrets. Les grands, les petits, les très petits.",
   "Je fais semblant de jeter des sorts. C’est presque aussi bien que les vrais."
  ],
  "nuit": [
   "La nuit, mon chapeau brille tout seul. Les sorts aiment la nuit.",
   "Hihi... tu veux un sort ? Je n’en ai plus. Je les ai tous... jetés ailleurs."
  ],
  "repetition": [
   "Te revoilà, petit rêveur ! Mon chapeau te reconnaît. Il grossit de joie.",
   "Encore toi ! Abracadabra... et te revoilà déjà. La magie des visites."
  ]
 },
 "golbat": {
  "espece": "golbat",
  "nom": "Nosferalto",
  "accueil": "Chuu ! ...Pardon pour le cri. Moi, c’est [color=#A33EA1]Vlad[color] ! Nosferapti s’est fait les oreilles, moi je m’en sers fort.",
  "cutscene": [
   "exclaim",
   "Chuuu ! Voilà. L’écho du couloir approuve. Les caisses tremblent doucement."
  ],
  "jour": [
   "CHUU ! ...Pardon. Le couloir est long, je teste la longueur. Il est long.",
   "Mes ailes font du bruit quand je dors. Je dors en volant. Pratique.",
   "Nosferapti crie petit. Moi je crie grand. Équipe !"
  ],
  "nuit": [
   "La nuit, mes cris réveillent les étoiles. Elles crient en retour. Chuu !",
   "Je vole dans le noir en criant doucement. Enfin... moi je crie normalement."
  ],
  "repetition": [
   "Chuu ! Encore toi ! Mon écho te reconnaît aussi. Il a grandi d’une visite.",
   "Te revoilà ! CHUU ! ...Pardon. C’est mon bonjour officiel. Le premier aussi."
  ]
 },
 "crobat": {
  "espece": "crobat",
  "nom": "Nostenfer",
  "accueil": "Moi, c’est [color=#A33EA1]Turbo[color] ! Le patron du ciel nocturne descend rarement. Tu as de la chance, visiteur. ...Ou pas.",
  "cutscene": [
   "question",
   "Quatre ailes, zéro bruit. Regarde bien : je suis déjà parti... non, je rigole. Je suis là."
  ],
  "jour": [
   "Je vole sans bruit. Même les caisses ne m’entendent pas arriver.",
   "Disparaître, c’est mon jeu préféré. Réapparaître aussi.",
   "Le ciel, la nuit, le silence : mon salon. Bienvenue... ou pas."
  ],
  "nuit": [
   "La nuit, je suis chez moi partout. Le couloir, le ciel, tout.",
   "Zéro bruit, quatre ailes. Je traverse la nuit comme une ombre polie."
  ],
  "repetition": [
   "...Déjà là. Tu m’as vu arriver ? C’est rare. Bravo.",
   "Te revoilà. Je ne bouge pas. C’est toi qui bouges. Logique."
  ]
 },
 "dusknoir": {
  "espece": "dusknoir",
  "nom": "Noctunoir",
  "accueil": "Moi, c’est [color=#735797]Nox[color] ! Je reviens d’un long voyage entre les portes. Ici, les portes ne mènent nulle part. J’aime.",
  "cutscene": [
   "question",
   "Mon antenne capte les passages. La tienne... hésite entre deux couloirs. Choisis-le bien."
  ],
  "jour": [
   "Je connais toutes les portes du marché. Celles qui s’ouvrent, celles qui ronflent.",
   "Mon antenne écoute les passages. Elle en entend plus que moi.",
   "Les portes fermées ? Je les salue en passant. Poliment."
  ],
  "nuit": [
   "La nuit, les portes murmurent. Mon antenne traduit. À peu près.",
   "Je voyage entre les portes la nuit. Le marché dort, les portes veillent."
  ],
  "repetition": [
   "Te revoilà. Mon antenne t’a senti arriver. Elle hésite moins, maintenant.",
   "Encore toi ! Les portes te reconnaissent. Elles s’entrebâillent déjà."
  ]
 },
 "drifloon": {
  "espece": "drifloon",
  "nom": "Baudrive",
  "accueil": "Moi, c’est [color=#735797]Loulou[color] ! Je flotte parce que le sol est loin. Tu veux que je te raconte le ciel ?",
  "cutscene": [
   "happy",
   "Hihihi ! Mon filin... Si tu tires dessus, je pars en voyage. Tout seul. Sans moi."
  ],
  "jour": [
   "Je suis léger comme une plume. Plus léger. Une plume avec des rêves.",
   "Le vent me promène partout. Aujourd’hui : ici. Hier : aussi ici, par chance.",
   "Tiens mon filin... non, lâche-le. Je pars vite sinon. Hihihi."
  ],
  "nuit": [
   "La nuit, je flotte doucement. Les étoiles me prennent pour un cousin.",
   "Hihihi... la nuit, le ciel est mon lit. Avec des étoiles en oreiller."
  ],
  "repetition": [
   "Te revoilà ! Mon filin te salue. Il flotte de joie. Enfin... il flotte.",
   "Encore toi ! Je suis toujours là. Le vent m’a ramené. Coïncidence ?"
  ]
 },
 "drifblim": {
  "espece": "drifblim",
  "nom": "Grodrive",
  "accueil": "Moi, c’est [color=#735797]Baudoin[color] ! Je plane au-dessus des couloirs. De là-haut, les marchés ressemblent à des jouets.",
  "cutscene": [
   "happy",
   "Magnifique, non ? Le marché vu d’en haut... et Baudrive tout petit en dessous. Haha."
  ],
  "jour": [
   "De là-haut, tout est petit. Les caisses, les stands, les soucis.",
   "Je plane lentement. Le vent me pousse, je me laisse pousser.",
   "Baudrive vole en bas, moi en haut. On se croise au milieu. C’est notre règle."
  ],
  "nuit": [
   "La nuit, je plane au-dessus des toits. Le marché ronfle doucement en dessous.",
   "De nuit, tout semble calme. Même les caisses ronflent moins fort."
  ],
  "repetition": [
   "Te revoilà là-haut... enfin, en bas. Baudrive te salue de sa petite hauteur.",
   "Encore toi ! Vu d’en haut, tu as l’air content. De là-haut, tout a l’air content."
  ]
 },
 "medicham": {
  "espece": "medicham",
  "nom": "Charmina",
  "accueil": "Moi, c’est [color=#F95587]Serena[color] ! Salutations. Je sens ton aura d’ici... Elle a l’odeur des bonnes affaires.",
  "cutscene": [
   "question",
   "Ton aura hésite entre deux stands. Lequel t’appelle ? Écoute... il appelle fort, celui-là."
  ],
  "jour": [
   "Mon aura détecte les bonnes affaires à dix stands. Neuf stands, surtout.",
   "Je médite pour sentir les prix. Les prix justes sentent le miel.",
   "Ton aura est équilibrée. Comme une pomme bien posée."
  ],
  "nuit": [
   "La nuit, les auras brillent plus fort. Je les lis comme des étiquettes.",
   "Méditer la nuit, c’est sentir les secrets avant les gens."
  ],
  "repetition": [
   "Te revoilà. Ton aura a grandi. Elle sent toujours les bonnes affaires.",
   "Encore toi ! Ton aura dit bonjour avant toi. Elle est polie."
  ]
 },
 "litwick": {
  "espece": "litwick",
  "nom": "Funécire",
  "accueil": "Moi, c’est [color=#EE8130]Luli[color] ! Tiens-toi près de ma flamme... Elle chauffe les mains. Et les secrets, un peu.",
  "cutscene": [
   "happy",
   "Miaou... je plaisante. Ma flamme danse quand les caisses sont contentes. Regarde !"
  ],
  "jour": [
   "Ma flamme est petite mais courageuse. Elle éclaire tout le couloir.",
   "Je chauffe les mains froides. C’est mon travail. Et mon plaisir.",
   "Si ma flamme danse, c’est que tu es gentil. Merci."
  ],
  "nuit": [
   "La nuit, ma flamme veille toute seule. Je dors dans la lumière.",
   "Ma petite flamme éclaire les caisses endormies. Chuuut... doucement."
  ],
  "repetition": [
   "Te revoilà ! Ma flamme danse pour toi. C’est son bonjour officiel.",
   "Encore toi... Ma flamme te reconnaît. Elle chauffe un peu plus fort."
  ]
 },
 "lampent": {
  "espece": "lampent",
  "nom": "Mélancolux",
  "accueil": "Moi, c’est [color=#EE8130]Lux[color] ! ...Les âmes perdues suivent ma lampe. Toi, tu suis les bonnes affaires. Équipe.",
  "cutscene": [
   "question",
   "Tu sens la cire chaude ? C’est mon parfum. Les âmes perdues l’adorent."
  ],
  "jour": [
   "Ma lampe attire les perdus. Et les curieux. Et les papillons, parfois.",
   "Je suis la lampe du couloir. Les perdus me suivent, les gentils aussi.",
   "Une lampe fidèle, ça ne s’éteint jamais. Sauf quand je dors."
  ],
  "nuit": [
   "La nuit, ma lampe brille de loin. Les perdus arrivent en file.",
   "Je veille la nuit avec ma lampe. Les âmes perdues ronflent derrière."
  ],
  "repetition": [
   "Te revoilà... Ma lampe t’a vu de loin. Elle brille plus fort pour les copains.",
   "Encore toi ! Les âmes perdues te saluent. Elles suivent ma lampe. Et moi."
  ]
 },
 "chandelure": {
  "espece": "chandelure",
  "nom": "Lugulabre",
  "accueil": "Moi, c’est [color=#EE8130]Candela[color] ! Approchez, approchez... Mes flammes hypnotisent, mais rassurez-vous : elles sont gentilles.",
  "cutscene": [
   "happy",
   "Regarde mes bras danser... Le marché entier retient son souffle. ...C’était une blague. Respire !"
  ],
  "jour": [
   "Mes flammes dansent quand je suis content. Souvent, donc.",
   "Approcher mes flammes ? Doucement. Elles mordent... de rire.",
   "Je suis la grande lampe du marché. Les petites flammes m’admirent."
  ],
  "nuit": [
   "La nuit, mes flammes dansent toutes seules. Le marché regarde, fasciné.",
   "Mes bras de flamme dorment debout la nuit. C’est du talent."
  ],
  "repetition": [
   "Te revoilà ! Mes flammes dansent pour toi. Encore. Toujours. C’est contagieux.",
   "Encore toi ! Approche... doucement. Mes flammes sont contentes de te voir."
  ]
 },
 "armaldo": {
  "espece": "armaldo",
  "nom": "Armaldo",
  "accueil": "Moi, c’est [color=#A6B91A]Roland[color] ! Un fossile au marché noir ? Les vieilles lames valent de l’or. Les jeunes... aussi, parfois.",
  "cutscene": [
   "question",
   "Ma lame a cent millions d’années et toujours la même opinion. Les jeunes courent trop vite."
  ],
  "jour": [
   "De mon temps, les caisses étaient en pierre. C’était mieux. Enfin... c’était lourd.",
   "Ma lame a tout vu. Les marchés, les mers, les modes qui passent.",
   "Les vieilles lames ne rouillent pas. Elles se reposent."
  ],
  "nuit": [
   "La nuit, je rêve de l’océan d’avant. Il était grand. Comme mon marché.",
   "Cent millions d’années de sommeil... et je garde encore les caisses."
  ],
  "repetition": [
   "Te revoilà, jeune visiteur. Ma lame te reconnaît. Elle a vu passer ton espèce.",
   "Encore toi ! Les vieilles lames saluent lentement. Mais elles saluent."
  ]
 },
 "banette": {
  "espece": "banette",
  "nom": "Branette",
  "accueil": "Moi, c’est [color=#735797]Falbala[color] ! Ma bouche cousue garde les secrets... jusqu’à ce qu’elle décide de les coudre ailleurs.",
  "cutscene": [
   "question",
   "Tu as vu mes fermetures éclair ? Chacune pend un secret. Ne tire pas dessus."
  ],
  "jour": [
   "Un secret cousu, c’est un secret gardé. Enfin... jusqu’à ce que je rigole.",
   "Ma bouche se décousue quand je ris. Les secrets s’envolent. Oups.",
   "Je couds les secrets des autres. Et les miens. Surtout les miens."
  ],
  "nuit": [
   "La nuit, mes fermetures brillent doucement. Les secrets dorment dedans.",
   "Je veille la nuit en cousant des rêves. Ils tiennent chaud aux caisses."
  ],
  "repetition": [
   "Te revoilà ! Ma bouche cousue te reconnaît. Elle se retient de rire. Presque.",
   "Encore toi ! Un secret pour toi... non. Ma bouche dit non. Enfin... elle essaie."
  ]
 },
 "garbodor": {
  "espece": "garbodor",
  "nom": "Miasmax",
  "accueil": "Bwaaa ! Moi, c’est [color=#A33EA1]Benne[color] ! Bienvenue au sommet de la décharge ! Ici, les déchets sont des trésors !",
  "cutscene": [
   "happy",
   "Regarde mes bras-jouets ! Un bras fait l’ascenseur, l’autre fait le coucou ! Bwaaa !"
  ],
  "jour": [
   "Je trie les trésors dans les poubelles. Les vieux jouets, c’est de l’or.",
   "Mon bras-ascenseur monte les caisses. Mon bras-coucou salue les clients.",
   "Sentir mauvais ? C’est mon parfum de champion."
  ],
  "nuit": [
   "La nuit, je trie les ordures pendant que le marché dort. Bruit de trésors.",
   "Bwaaa... la nuit, mes bras-jouets jouent tout seuls. Ils sont fatigants."
  ],
  "repetition": [
   "Te revoilà ! Mon bras-coucou te salue ! Coucou ! Coucou !",
   "Encore toi ! J’ai trouvé un trésor pour toi... dans une poubelle. Cadeau."
  ]
 },
 "trubbish": {
  "espece": "trubbish",
  "nom": "Turbine",
  "accueil": "Moi, c’est [color=#A33EA1]Bidon[color] ! Coucou ! Je trie les affaires du marché. Les bonnes vont à Mimiqui, les drôles à moi !",
  "cutscene": [
   "exclaim",
   "Regarde ! J’ai trouvé une clé dans une pomme de pin ! Non... c’était une graine. Mais presque une clé !"
  ],
  "jour": [
   "Je trie, je trie, je trouve des trésors partout. Même dans les ordures. Surtout dans les ordures.",
   "Une pomme de pin, une vis, un bouton... c’est mon magasin préféré.",
   "Les déchets des uns, c’est les jouets des autres. Règle de Turbine."
  ],
  "nuit": [
   "La nuit, je trie encore plus doucement. Les trésors dorment dans les poubelles.",
   "Coucou... je trie la nuit pour ne réveiller personne. Sauf les trésors."
  ],
  "repetition": [
   "Te revoilà ! J’ai trouvé un nouveau trésor pour toi. Une vis brillante ! Cadeau !",
   "Encore toi ! Ma poubelle te salue. Elle déborde de bonheur. Et de déchets."
  ]
 }
}

ENTITES["Mascaïman"] = {
  "espece": "sandile", "nom": "Mascaïman",
  "accueil": "Moi, c’est [color=#E2BF65]Lino[color] ! On surveille la grille. Les baskets qui courent... je les vois toutes.",
  "cutscene": ["exclaim", "Eh ! La grille se lève devant MOI ?! ...C’est moi qui surveille, normalement !"],
  "jour": [
    "On surveille la grille. Rien ne passe sans échanger... ou sans croquer les baskets.",
    "Toi, là. Doucement. Le couloir déteste les coureurs. Moi aussi.",
    "Le chef dit STOP, tout le monde s’arrête. Même moi. Surtout moi."],
  "nuit": [
    "La nuit, la grille ronfle. Moi je ronfle aussi. Équipe.",
    "Chut... les ptits dorment. Enfin, presque. Circulation douce."],
  "repetition": [
    "Encore toi ? La grille se souvient de tout le monde.",
    "Tu reviens ? Doucement, hein. Toujours doucement."],
}

# ---------------------------------------------------------------- PRÉNOMS
# Chaque PNJ reçoit un prénom fixe, introduit en couleur dans l'accueil
# (couleur du type principal de son espèce, même palette que
# destiny/cinematique.lua NomColore). Les visiteurs de la nuit
# (ESPECES) prennent leur prénom comme surnom à l'apparition.
_PRENOMS_ENTITES = {
 'Cornebre': 'Morgane', 'Gloupti': 'Gaston', 'Farfuret': 'Félix',
 'Roublenard': 'Robin', 'Scorvol': 'Gustave', 'Tenefix': 'Gemma',
 'Ectoplasma': 'Mortimer', 'Corboss': 'Victor', 'Mimiqui': 'Mimi',
 'CornebreGuet': 'Gwen', 'Fouinar': 'Paulin', 'Cradopaud': 'Roger',
 'Miaouss': 'Mistigri', 'koffing': 'Raoul', 'gastly': 'Caspar',
 'spiritomb': 'Oscar', 'weezing': 'Hector', 'zubat': 'Ulric',
 'skuntank': 'Bruno', 'dusclops': 'Onyx', 'duskull': 'Timmy',
 'ekans': 'Sibila', 'Crocorible': 'Bastos', 'Baggaïd': 'Kevin',
 'Lanssorien — endormi': 'Dodo', 'Cizayox': 'Max', 'Dimoret': 'Flash',
 'Escroco': 'Bibi', 'Escroco 2': 'Jojo', 'Mangriff': 'Serge',
 'Séviper': 'Sissi', 'Mascaïman': 'Lino',
}
_PRENOMS_ESPECES = {
 'furret': 'Fifi', 'sandile': 'Dino', 'arbok': 'Sssara',
 'toxicroak': 'Gontran', 'tatsugiri': 'Nori', 'drapion': 'Vic',
 'haunter': 'Boo', 'misdreavus': 'Luna', 'mismagius': 'Presto',
 'golbat': 'Vlad', 'crobat': 'Turbo', 'dusknoir': 'Nox',
 'drifloon': 'Loulou', 'drifblim': 'Baudoin', 'medicham': 'Serena',
 'litwick': 'Luli', 'lampent': 'Lux', 'chandelure': 'Candela',
 'armaldo': 'Roland', 'banette': 'Falbala', 'garbodor': 'Benne',
 'trubbish': 'Bidon',
}
_COULEURS_PRINCIPALES = {
 'murkrow': '#705746', 'gulpin': '#A33EA1', 'sneasel': '#705746',
 'thievul': '#705746', 'gliscor': '#E2BF65', 'sableye': '#735797',
 'gengar': '#735797', 'honchkrow': '#705746', 'mimikyu': '#735797',
 'krookodile': '#E2BF65', 'krokorok': '#E2BF65', 'sandile': '#E2BF65',
 'scrafty': '#C22E28', 'dragapult': '#6F35FC', 'scizor': '#A6B91A',
 'weavile': '#705746', 'croagunk': '#A33EA1', 'meowth': '#A8A77A',
 'koffing': '#A33EA1', 'gastly': '#735797', 'spiritomb': '#735797',
 'weezing': '#A33EA1', 'zubat': '#A33EA1', 'skuntank': '#A33EA1',
 'dusclops': '#735797', 'duskull': '#735797', 'ekans': '#A33EA1',
 'furret': '#A8A77A', 'arbok': '#A33EA1', 'toxicroak': '#A33EA1',
 'tatsugiri': '#6390F0', 'drapion': '#A33EA1', 'haunter': '#735797',
 'misdreavus': '#735797', 'mismagius': '#735797', 'golbat': '#A33EA1',
 'crobat': '#A33EA1', 'dusknoir': '#735797', 'drifloon': '#735797',
 'drifblim': '#735797', 'medicham': '#F95587', 'litwick': '#EE8130',
 'lampent': '#EE8130', 'chandelure': '#EE8130', 'armaldo': '#A6B91A',
 'banette': '#735797', 'garbodor': '#A33EA1', 'trubbish': '#A33EA1',
 'zangoose': '#A8A77A', 'seviper': '#A33EA1',
}
for _cle, _e in ENTITES.items():
    _e["prenom"] = _PRENOMS_ENTITES.get(_cle)
    _e["couleur"] = _COULEURS_PRINCIPALES.get(_e["espece"])
for _cle, _e in ESPECES.items():
    _e["prenom"] = _PRENOMS_ESPECES.get(_cle)
    if _e["prenom"]:
        _e["nom"] = _e["prenom"]
    _e["couleur"] = _COULEURS_PRINCIPALES.get(_e["espece"])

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
 "Corboss": [
  "Tu as une prime qui te vise ? Remporte-la proprement... et reviens me voir. Les Méga-Gemmes attendent les clients sérieux."
 ],
 "Ectoplasma": [
  "Une prime sur toi ? Bouh ! ...Pardon, réflexe. Cours vite, achète une CT, et fais semblant de rien."
 ],
 "Mimiqui": [
  "T’as une prime sur la tête... de quelqu’un d’autre ? Les caisses, ça se mérite. Psst, même les boîtes scellées."
 ],
 "Crocorible": [
  "Stop ! ...Ah, c’est toi. Une prime avec ton nom dessus ? Circulation... mais lentement. Moins vite que d’habitude."
 ],
 "Escroco": [
  "Une prime sur toi ?! Je croque ta prime ! ...Non, les primes se croquent pas. Les baskets, oui."
 ],
 "Escroco 2": [
  "Le chef dit : circulation. Moi je dis : circulation ! ...Ta prime, elle reste là. Les baskets aussi. Position."
 ],
 "Baggaïd": [
  "Une prime, hein ? Yo... garde la capuche basse. Et mon pantalon... non, oublie le pantalon."
 ],
 "Cornebre": [
  "Psst... une prime qui te vise ? Chuuut. Ça se discute entre caisses, loin des oreilles qui traînent."
 ],
 "Roublenard": [
  "Une prime contre toi ? Marché conclu : je te vends le plan pour... t’enfuir. ...Je plaisante. Enfin, presque."
 ],
 "Scorvol": [
  "Si la prime parle d’un lac... mon plan s’arrête au milieu. Comme toujours. Lentement, mais sûrement."
 ],
 "Tenefix": [
  "Héhé ! Une prime sur toi ? Ma gemme est déjà dans ta poche, alors. Juste... remets-la."
 ],
 "Farfuret": [
  "Une prime ? Vite, nettoie tes traces, range ton sac, et pars avant que je compte tes miettes !"
 ],
 "Gloupti": [
  "Une prime ? Si c’est pour une caisse de pommes, j’enquête ! Pour goûter. Miam... enfin, pour la science."
 ],
 "CornebreGuet": [
  "Une prime sur toi ? Vite, cache-toi derrière le tonneau ! Il ronfle, mais il couvre bien."
 ],
 "Fouinar": [
  "Snif... une prime qui te vise ? Mon nez te sent déjà courir. La Baie Oran, ça aide à fuir."
 ],
 "Cradopaud": [
  "Yo. Une prime ? La serrure ne s’ouvrira pas pour elle. Ni pour toi. Ferme la porte derrière toi."
 ],
 "Miaouss": [
  "Une prime ?! Magnifique ! Une de plus dans ma collection... je collectionne les primes maintenant. Celle-là brille !"
 ]
}

def _mission_defaut(nom):
    return [f"Tu as une prime ou une mission qui me vise, {nom} ?! Alors cours vite... et reviens me voir après. J’aime les clients sérieux."]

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
    if e.get("prenom"):
        parts.append(f"prenom = {lua_str(e['prenom'])}")
    if e.get("couleur"):
        parts.append(f"couleur = {lua_str(e['couleur'])}")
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
        base = "{ id = %s, a = %s, b = %s, x = %d, y = %d, rayon = %d, versions = { %s }" % (
            lua_str(sc["id"]), lua_str(sc["a"]), lua_str(sc["b"]), sc["x"], sc["y"], sc.get("rayon", 64), ", ".join(vers))
        if sc.get("intro"):
            il = ", ".join("{ %s, %s, %s }" % (lua_str(q), lua_str(em), lua_str(tx)) for q, em, tx in sc["intro"])
            base += ", intro = { " + il + " }"
        return base + " }"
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
        ligne = "  { id = %s, membres = { %s }, x = %d, y = %d, rayon = %d, versions = { %s }" % (lua_str(tb["id"]), memb, tb["x"], tb["y"], tb["rayon"], ", ".join(vers))
        if tb.get("intro"):
            ligne += ", intro = %s" % lua_str(tb["intro"])
        out.append(ligne + " },")
    out.append("}")
    out.append(LUA_FONCTIONS)
    out.append(LUA_SCENE_HELPERS)
    out.append("return dialogues")
    LUA_OUT.write_text("\n".join(out) + "\n", encoding="utf-8")

def fmt_entree(titre, cle, e, rows):
    rows.append(f"### {titre} — `{cle}`")
    rows.append("")
    if e.get("prenom"):
        rows.append(f"- **Prénom** : `{e['prenom']}` (couleur `{e.get('couleur', '?')}`)")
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
    rows.append("- **Lignes de contexte** (façon topics de référence) : certains PNJ réagissent")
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
# Lignes de contexte (façon topics de référence : prédicat + priorité) : jouées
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
# dialogues contextuels du partenaire dans la guilde de référence : lieu + progression).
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

TABLE_INTROS = {
 "primes": "Oh ! Des ptits écoutent... Toi et ton copain, là. Vous cherchez la prime, ou juste les ragots ?",
 "quetes": "Tiens, des visiteurs ! Toi et ton copain, vous voulez des missions... ou juste écouter aux portes ?",
}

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
                    "rayon": tb["rayon"], "versions": versions, "intro": TABLE_INTROS[tb["cles"]]})
    return out

# ---------------------------------------------------------------- SCÈNES
# Scènes surprises du Marché noir : conversations entendues entre deux PNJ
# placés (positions réelles de la disposition), jouées quand le joueur
# passe à portée — une version par parité de nuit, une fois par nuit.
# Format ligne : [qui ('a'/'b'), emote, texte].
SCENES_MARCHE = [
{"id": "koffing_skuntank", "a": "koffing", "b": "skuntank", "intro": [["a", "exclaim", "Oh ! Un ptit qui écoute entre les nuages... Toi ET ton copain ?!"], ["b", "question", "Ssss... approchez, ptits. On garde le courant d’air, pas les curieux."]], "versions": [
 [["a", "happy", "Bwoum… Ton parfum et ma fumée se marchent sur les tuyaux, cousin Moufflair."],
  ["b", "question", "Cousin ?! Mon odeur, c’est un métier. Ta fumée, c’est juste de la toux. Nuance !"],
  ["a", "happy", "Alors partageons le couloir d’air : toi au sol, moi au plafond. Marché ?"],
  ["b", "happy", "Marché. Mais si je tousse, tu baisses d’un cran de soufre."],
  ["a", "happy", "Cran de soufre accepté ! Bwoum ! Marché conclu !"]],
 [["a", "exclaim", "Bwo-koff ! Tu as empoisonné MON nuage, Moufflair !"],
  ["b", "exclaim", "Ton nuage empoisonne mes narines depuis ce matin !"],
  ["a", "question", "Échangeons : une bouffée de fumée contre un jet d’odeur, à tour de rôle ?"],
  ["b", "sweating", "…À tour de rôle. Mais lentement. Je ne veux pas finir en sauce."],
  ["a", "happy", "Sauce évitée. Bwoum… on signe en fumée."]]]},
{"id": "banette_armaldo", "a": "banette", "b": "armaldo", "intro": [["a", "happy", "Tiens, des visiteurs ! Toi et ton copain, vous achetez des secrets ou juste des ragots ?"], ["b", "happy", "Approchez. On a des secrets, des lames... et des clients."]], "versions": [
 [["a", "question", "Tu achètes des secrets cousus, fossile ? Ils datent de… presque hier."],
  ["b", "happy", "Un fossile ne ment pas sur l’âge. Tes secrets, par contre, sentent la nouveauté."],
  ["a", "happy", "Nouveauté cousue main, garantie grinçante. Parfait pour effrayer les clients."],
  ["b", "happy", "Ma lame coupe les prix, tes fils cousent les bouches. Équipe !"],
  ["a", "happy", "Scellé ! Je te couds une étiquette « pièce rare »… métaphoriquement."]],
 [["b", "exclaim", "Branette ! Tu as cousu ma lame dans ta robe !"],
  ["a", "sweating", "C’est un accessoire ! Les clientes adorent les accessoires tranchants."],
  ["b", "question", "Rends la lame, chiffon ! Les fossiles sont pas des broches !"],
  ["a", "happy", "Tiens. …Un fil restera scotché. C’est souvenir, souvenir."],
  ["b", "sweating", "Un souvenir qui pique mes écailles. Marché de dupes."]]]},
{"id": "dusclops_ekans", "a": "dusclops", "b": "ekans", "intro": [["a", "question", "Deux visiteurs... mon œil vous a vus avant vos baskets. Vous voulez quoi ?"], ["b", "happy", "Ssss... bienvenue, ptits. Sifflez bas et tout ira bien."]], "versions": [
 [["a", "question", "Ton sifflement couvre mes pas, serpent. Et mes secrets ont besoin de silence."],
  ["b", "happy", "Ssss... siffler bas, c’est mon travail. Regarder partout, c’est le tien, l’œil vide !"],
  ["a", "happy", "Alors siffle bas, je regarderai haut. Le couloir sera gardé des deux côtés."],
  ["b", "happy", "Des deux côtés, ssss… Marché conclu, œil unique."]],
 [["b", "exclaim", "Encore ton œil braqué sur moi, Téraclope !"],
  ["a", "question", "Mon œil est braqué sur tout. Toi compris. Surtout toi, ce soir."],
  ["b", "sweating", "Ssss… Je sentais bien qu’on me fliquait depuis le pilier."],
  ["a", "happy", "…Bien. Tu es doué pour sentir les regards. Utile, au marché."],
  ["b", "happy", "Flatteur. Continue de garder, je continue de siffler bas."]]]},
{"id": "chandelure_duskull", "a": "chandelure", "b": "duskull", "intro": [["a", "happy", "Oh ! De la compagnie pour ma flamme ! Toi, et ton copain aussi, approchez doucement."], ["b", "question", "Je... je ne vous suivais pas. Je flotte juste près de la lumière. Tout le temps."]], "versions": [
 [["a", "happy", "Petit Skelénox, tu suis ma flamme depuis le pilier. Elle te plaît ?"],
  ["b", "question", "Je… je ne la suis pas. Je passe juste là où la lumière est. Tout le temps."],
  ["a", "happy", "Alors passe près de moi souvent. Les lustres aiment la compagnie discrète."],
  ["b", "happy", "Je… je peux rester dans ton ombre ? Elle est chaude, ton ombre."],
  ["a", "happy", "Reste. Mais ne souffle jamais sur mes bougies. Jamais, hein."]],
 [["b", "exclaim", "Ta flamme m’a presque brûlé le crâne, Lugulabre !"],
  ["a", "sweating", "Presque seulement ! Mon feu est poli, il ne brûle que les hésitations."],
  ["b", "question", "Mon crâne hésitait, alors. Désolé pour l’hésitation."],
  ["a", "happy", "Excuses acceptées. Garde tes distances, petit fantôme. Et ta belle ombre."]]]},
{"id": "cornebre_cradopaud", "a": "Cornebre", "b": "Cradopaud", "intro": [["a", "exclaim", "Deux ptits ! Je note tout : costumes, baskets, tout !"], ["b", "happy", "Yo. Toi, ton copain... vous toquez avant d’entrer, c’est la règle."]], "versions": [
 [["a", "exclaim", "Cradopaud ! La caisse de Corboss a encore bougé. Tu connais la serrure, toi."],
  ["b", "happy", "La serrure ? Changée. La caisse ? Pas mon rayon. Moi, c’est les portes."],
  ["a", "question", "Une caisse qui bouge, c’est une porte qui rêve, non ?"],
  ["b", "happy", "Si elle rêve, elle rêvera mieux verrouillée. Je note ça pour Miaouss."],
  ["a", "happy", "Note-le deux fois. Cornebre note tout, de toute façon."]],
 [["b", "question", "Cornebre, arrête de guetter ma serrure du coin de l’œil."],
  ["a", "exclaim", "Je guette TOUT du coin de l’œil, c’est mon métier !"],
  ["b", "sweating", "Ton métier va me rendre parano. Le venin monte déjà."],
  ["a", "happy", "Parano, serrure, caisse... Moi je note tout, je récite tout !"],
  ["b", "happy", "Récite bas. Les murs ont des oreilles, ici. Et des serrures."]]]},
{"id": "gloupti_farfuret", "a": "Gloupti", "b": "Farfuret", "intro": [["a", "happy", "Des visiteurs ! Toi et ton copain, vous voulez goûter la caisse de pommes ?"], ["b", "question", "On n’enquête pas en goûtant ! ...Enfin, lui oui. Moi je surveille."]], "versions": [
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
{"id": "gastly_tenefix", "a": "gastly", "b": "Tenefix", "intro": [["a", "happy", "Bwaaa ! Des visiteurs ! Toi et ton copain, vous voulez voir briller la gemme ?"], ["b", "happy", "Approchez, ptits. Mes gemmes aiment les spectateurs. Même gazeux."]], "versions": [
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
{"id": "roublenard_miaouss", "a": "Roublenard", "b": "Miaouss", "intro": [["a", "happy", "Ah ! Des clients ! Ou des rivaux... Toi et ton copain, montrez-moi vos bourses !"], ["b", "exclaim", "Des ptits ! Enfin des gens qui savent écouter une belle finition !"]], "versions": [
 [["a", "happy", "Miaouss ! Mon plan du passage secret contre ta belle écoute. Marché ?"],
  ["b", "exclaim", "Ma clé ne tourne pas, ton plan ne mène nulle part ! Belle paire d’affaires !"],
  ["a", "question", "Le plan mène à [color=#F8C060]Rêverie Town[color] par la galerie de gauche. Mimiqui l’a confirmé."],
  ["b", "happy", "Mimiqui confirme tout le monde. Vends-moi plutôt la finition de ta gemme."],
  ["a", "happy", "Finition incluse. Marché : ton écoute contre mon plan. Sauf la fin."]],
 [["b", "exclaim", "Roublenard ! Ta gemme est FAUSSE. Elle ne brille même pas la nuit !"],
  ["a", "sweating", "Elle brille… en esprit. Les gemmes spirituelles sont les meilleures."],
  ["b", "question", "En esprit ?!? Je ne paie pas en esprit, renard rusé !"],
  ["a", "happy", "Alors paie en secrets. J’en ai un beau, cousu par Branette."],
  ["b", "happy", "…Branette ? Vendu. Mais je vérifie le filin avant de payer."]]]},
{"id": "scorvol_tenefix", "a": "Scorvol", "b": "Tenefix", "intro": [["a", "exclaim", "Deux ptits en bas ! Je descends... doucement ! Vous avez la suite du plan, hein ?"], ["b", "happy", "Approchez, ptits. La gemme continue le plan. Toujours."]], "versions": [
 [["a", "question", "Tenefix ! Ton plan s’arrête au milieu du lac. Pourquoi ? Dis-moi."],
  ["b", "happy", "Parce que la suite, c’est une gemme. Et elle doit être dans TA poche !"],
  ["a", "exclaim", "Ma poche ?! Je n’ai pas de poche ! Je suis un scorpion volant, regarde !"],
  ["b", "happy", "Alors mets-la dans ton cœur. C’est là que les plans continuent, paraît-il."],
  ["a", "sweating", "…Je plane. Je réfléchis en planant. Ne me suis pas du regard."]],
 [["b", "exclaim", "Scorvol ! Encore ton plan du lac ! Il s’arrêtera toujours au milieu !"],
  ["a", "exclaim", "Parce que personne ne me donne la suite ! Et la suite est une gemme !"],
  ["b", "question", "La suite est une gemme qui se mérite. En planant doucement."],
  ["a", "happy", "Je plane doucement. Je plane très doucement. Voilà."],
  ["b", "happy", "Alors la suite viendra. Au milieu du lac, comme toujours."]]]},
{"id": "cradopaud_miaouss", "a": "Cradopaud", "b": "Miaouss", "intro": [["a", "happy", "Yo. Toi et ton copain... vous toquez, vous ? C’est la règle des serrures."], ["b", "exclaim", "Des clients ! Un ptit qui TOQUE enfin ! Bienvenue, bienvenue !"]], "versions": [
 [["b", "exclaim", "Cradopaud ! Ta serrure refuse ma clé ! C’est un complot de grenouille !"],
  ["a", "happy", "La serrure ? C’est MOI qui l’ai changée, Miaouss. Pas un complot : un artisanat."],
  ["b", "question", "Un artisanat qui bloque les honnêtes clients ! Je dénonce !"],
  ["a", "happy", "Les honnêtes clients toquent. Toi, tu forces. Nuance, Miaouss."],
  ["b", "sweating", "…Je toquerai. Mais la finition de cette clé… elle crie justice."]],
 [["a", "happy", "Miaouss. J’ai graissé la serrure. UNE goutte. Pour jeudi."],
  ["b", "exclaim", "Jeudi ?! Ma clé trépigne depuis des lunes !"],
  ["a", "question", "Jeudi, la serrure chantera. D’ici là, la finition fera le spectacle."],
  ["b", "happy", "…La finition, oui. Elle est magnifique. Tant pis pour jeudi."],
  ["a", "happy", "Tant pis pour jeudi. La serrure chantera jeudi. Le marché adore attendre."]]]},
{"id": "corboss_roublenard", "a": "Corboss", "b": "Roublenard", "intro": [["a", "question", "Deux ptits... Crocorible t’amènes encore des enfants ? ...Montrez les tickets, on verra."], ["b", "happy", "Patron ! Des clients pour NOTRE gemme... enfin, la vôtre !"]], "versions": [
 [["b", "happy", "Patron ! Un client pour la gemme… enfin, pour VOTRE gemme. Je la revends, promis."],
  ["a", "question", "Tu revends, tu revends… Roublenard, le marché sait compter."],
  ["b", "sweating", "Je compte double, patron ! Un pour vous... et un pour ma poche. ...Je plaisante !"],
  ["a", "happy", "Une plume ? Cornebre te regardera compter. Il adore les chiffres."],
  ["b", "happy", "Cornebre ! …Entendu, patron. La règle numéro un, toujours."]],
 [["a", "exclaim", "Roublenard ! Ton plan du passage finit dans une impasse FABRIQUÉE."],
  ["b", "exclaim", "Une impasse ?! C’est un raccourci de luxe, patron !"],
  ["a", "question", "Un raccourci qui boucle sur lui-même n’est pas un raccourci. C’est un message."],
  ["b", "sweating", "…Un message de ma part, alors. Pour les clients trop pressés."],
  ["a", "happy", "Message reçu. Et noté par Cornebre, qui note tout."]]]},
{"id": "cornebre_gloupti", "a": "Cornebre", "b": "Gloupti", "intro": [["a", "exclaim", "Deux ptits ! Je note : toi, ton copain, baskets impeccables. Tout !"], ["b", "happy", "Des visiteurs ! Vous voulez sentir la caisse... ou la goûter ?"]], "versions": [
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
 {
  "id": "couloir_crocorible_escroco",
  "a": "Crocorible",
  "b": "Escroco",
  "x": 168,
  "y": 180,
  "rayon": 64,
  "versions": [
   [
    [
     "b",
     "exclaim",
     "Chef ! Un ptit a couru dans le couloir ! Je lui croque les baskets ?"
    ],
    [
     "a",
     "question",
     "Escroco ! On croque APRÈS l’avertissement. C’est la règle n°1 !"
    ],
    [
     "b",
     "sweating",
     "L’avertissement... je l’ai croqué aussi, chef. Par accident !"
    ],
    [
     "a",
     "happy",
     "Par accident... Bon. Circulation, les ptits ! Et toi : position !"
    ],
    [
     "b",
     "happy",
     "Position ! Je croquerai dans l’ordre, chef ! Promis... presque !"
    ]
   ],
   [
    [
     "a",
     "exclaim",
     "Escroco ! Ce couloir sent la panique... et les baskets neuves !"
    ],
    [
     "b",
     "happy",
     "C’est moi, chef ! Je m’entraîne à croquer les échos du soir !"
    ],
    [
     "a",
     "question",
     "Les échos portent pas de baskets, Escroco."
    ],
    [
     "b",
     "happy",
     "Alors ils sont tranquilles ! Les ptits, eux... je les surveille !"
    ],
    [
     "a",
     "happy",
     "Surveille bien. L’équipe veille aussi. ...Moi, je veux dire. L’équipe, c’est nous."
    ]
   ]
  ]
 },
 {
  "id": "couloir_baggaid_dimoret",
  "a": "Baggaïd",
  "b": "Dimoret",
  "x": 104,
  "y": 272,
  "rayon": 64,
  "versions": [
   [
    [
     "a",
     "question",
     "Dimoret. Ton secret du tonneau... il ronfle encore ?"
    ],
    [
     "b",
     "happy",
     "Psst... une plume contre la réponse, Baggaïd. Marché de couloir ?"
    ],
    [
     "a",
     "sweating",
     "Une plume ? Mon pantalon déteste les plumes. Il tombe déjà tout seul."
    ],
    [
     "b",
     "happy",
     "Alors écoute gratuit : le tonneau ronfle en si bémol. Terrible."
    ],
    [
     "a",
     "question",
     "Si bémol... noté. Le couloir est prévenu."
    ]
   ],
   [
    [
     "b",
     "exclaim",
     "Baggaïd ! Ton pantalon a encore glissé dans le couloir !"
    ],
    [
     "a",
     "sweating",
     "Chuuut ! C’est le vent, j’ai dit. Le vent des profondeurs."
    ],
    [
     "b",
     "happy",
     "Le vent des profondeurs... avec des jambes dedans ?"
    ],
    [
     "a",
     "question",
     "Exactement. Et il avance très bien, ce vent."
    ],
    [
     "b",
     "happy",
     "Je remonte mon vent... euh, mon pantalon ! Il tient, promis !"
    ]
   ]
  ]
 }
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
        for ka, kb in (((n * 3) % P, (n * 3 + 6) % P), ((n * 3 + 9) % P, (n * 3 + 4) % P)):
            if ka != kb:
                A, B = presents[ka], presents[kb]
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

