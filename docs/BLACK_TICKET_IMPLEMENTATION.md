# Black Ticket — implémentation locale (Marché Noir)

Date : 2026-12-31. **Local uniquement, aucun commit/push.** Périmètre choisi :
système complet (fiche + icône + menus des 3 marchands + tableau capture/vol
+ animation Mimikyu au paiement), à tester en PMDO Dev.

## Fichiers

### Données item (produits par `tools/black_ticket/patch_black_ticket.py`)
Modèle : `tools/objets_mega_z/generer.py` (Cristaux Z), réutilisant
`tools/icones_mega/generer_icones_mega.py` (copié dans l'arbre local).
- `base/Data/Item/black_ticket.json` + `addons/Mega_Stones_Reverie/Data/Item/black_ticket.json`
  — fiche sac : nom FR « Black Ticket », `Sprite Destiny_Black_Ticket`,
  `Icon 771` (glyphe U+E3A3, premier PUA libre après les Cristaux Z
  U+E380–U+E3A2), `Price 0`, `MaxStack 0` (empilement ordinaire, comme
  `food_apple`/`seed_reviver`), `CannotDrop true`, aucun effet d'usage.
- `base/Content/Item/Destiny_Black_Ticket.dir` (+ add-on) — sprite au sol
  14×14 dessiné pixel par pixel d'après le design du pack (ticket noir,
  bordure or, perforation, tronçon or à droite, étoile blanche).
  Aperçu : `artwork/icones/black_ticket_14x14_transparent.png`.
- `base/Content/Font/text.font` + `text.zh-hans.font` (+ add-on) — glyphe
  menu 11×11 ajouté (une seule ligne de plus par police, original inchangé).
- `base/Data/Item/index.idx` + add-on — entrée `black_ticket` ajoutée
  (base : 2585 → 2586 clés ; add-on : 84 → 85).
- Sauvegardes `.avant-black-ticket.bak` à côté des polices/index modifiés.

> Staging : l'arbre local est sparse (pas de `base/Content/Font` ni d'index
> à l'origine). Les fichiers base/add-on ont été matérialisés depuis `main`
> (originaux en `.bak`), puis patchés par le script. À l'intégration sur
> l'arbre complet, relancer plutôt :
> `python3 tools/black_ticket/patch_black_ticket.py --root <arbre-complet>`

### Scripts Lua (`game/Data/Script/destiny/`)
- `black_ticket.lua` — solde = comptage des piles `black_ticket` du sac ;
  `Payer(n)` retire des piles entières (`TakePlayerBagItem`) et rend la
  monnaie en items (pas d'API de retrait partiel dans le moteur) ;
  `Recevoir(n)` avec contrôle de place.
- `boutiques_marche_noir.lua` — les 3 comptoirs, sur le modèle de
  `boutiques_kecleon.lua`, mais paiement en Black Tickets :
  - **Corboss** : 8 Méga-Gemmes/jour (stock tournant seedé par jour),
    20 BT (40 BT : Delta, Diancie, Charizard X/Y, Mewtwo X/Y).
  - **Ectoplasma** : 4 Cristaux Z de type (18 BT) + 2 signatures (35 BT) +
    3 CT sur mesure (12 BT) par jour.
  - **Mimikyu** : caisse mystère 15 BT (tirage pondéré : trésors 55 %,
    Cristaux Z de type 28 %, Méga-Gemmes 10 %, signatures 6 %, Météorite
    Delta 1 %) et ouverture des boîtes scellées du joueur
    (8 BT/boîte, `AppraiseMenu` + `SpoilsMenu`).
  - **Après chaque paiement, chaque marchand rejoue sa propre séquence
    validée du workspace** (`runtime/…`) avec ses actions et ses sons
    natifs : Mimikyu v25 (rentre dans son stand, mains de l'ombre, revient
    derrière son comptoir), Corboss v1.2 (dos tourné, extinction
    progressive de l'écran, retournement lent, flash, applaudissements),
    Ectoplasma v2 (entrée noire du stand, phase obscure, retour de face).
    Animation et révélation protégées par `pcall` : un prix payé n'est
    jamais perdu.
- `missions_marche_noir.lua` + `interface_tableau_marche_noir.lua` —
  modèle des missions de Réverie (`missions_reverie`) : une mission/jour, capture les
  jours pairs (12 BT), vol les jours impairs (8 BT), fiche au tableau,
  récompense réclamée au tableau seulement. Preuve comparée à un
  instantané pris à l'acceptation : capture = nouvel allié de l'espèce
  cible dans l'équipe/l'assemblée ; vol = objet cible en plus dans le sac.
- `souterrain_scene.lua` (patché, sauvegarde `.avant-black-ticket.bak`) :
  le hook des PNJ ouvre la boutique des 3 marchands en k==2 (repli dialogue
  si erreur) ; deux objets d'interaction `TableauMarcheNoir(B)` créés en
  code au pied des deux meubles `tableau_quetes` **déjà posés** dans la
  disposition 8124 (émeraude 544,184 et lierre acajou 112,213), ouvrent le
  tableau capture/vol.

## Limites connues (staging)
- `ShopMenu` natif affiche le montant dans son cadre habituel ; la
  confirmation écrite précise « … Black Tickets ? ».
- Les listes utilisent les glyphes des fiches Mega/Z du projet
  (outil `tools/icones_mega`). La planche Méga du pack est absente
  de l'arbre local et la correspondance case→espèce des planches du pack
  (54/40) ne correspond pas aux inventaires (48/35) : pas de découpage inventé.
- Espèces/objets cibles des missions : liste de départ, à recaler sur les
  tables de spawn réelles (`lost_wood`, `grotte_verdoyante`).
- Dialogues des nouveaux scripts en français sans accents (à polir).
- Le `SpoilsMenu` de la caisse mystère (entrée `Item` seul) est à valider
  en Dev ; le don de l'objet est protégé quoi qu'il arrive.

## Checklist de test PMDO Dev
1. Se donner des `black_ticket`, vérifier solde/icône au sac (glyphe U+E3A3).
2. Parler à Ectoplasma, Corboss, Mimiqui devant leurs comptoirs : menus OK.
3. Acheter un Cristal Z / une Méga-Gemme : confirmation BT, solde exact
   (piles entières + monnaie), stock du jour réduit.
4. Solde insuffisant et sac plein : refus propres, aucun débit.
5. Mimikyu : caisse mystère (animation + prix au solde), ouverture d'une
   boîte scellée de donjon payée en BT.
6. Aux deux tableaux : accepter la mission du jour, l'accomplir (capture :
   recruter l'espèce ; vol : ramener l'objet), réclamer → Black Tickets reçus.
7. Revenir un autre jour : stocks et mission tournent.
