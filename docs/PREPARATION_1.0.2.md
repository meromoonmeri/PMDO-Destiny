# Préparation 1.0.2 — inventaire (local uniquement, non publié)

Date : 2026-12-31. Branche locale `wip/reverie-integration-kingambit-cafe` (HEAD 7d8389e).
Aucun commit, aucun push, aucune publication pour cette préparation.

## Contenu pressenti de la 1.0.2

### 1. Nettoyage de mentions (TOUT)
- 2108 fichiers renommés + 11 dossiers renommés/fusionnés (contenus inchangés).
- 173 fichiers texte réécrits ; vérification finale : 0 occurrence des termes visés
  dans les textes et les noms, 0 « IA » autonome en md/lua/py/txt.
- Détails : `tools/purge_mentions_2026-12-31.md`. Sauvegarde d'origine :
  `/home/user/backup_purge_mentions_2026-12-31/` (hors projet).
- Catalogue éditeur resynchronisé : 4410 entrées, ids uniques, 0 `src` manquant.

### 2. Black Ticket (implémentation complète locale)
- Fiche `black_ticket.json` (base + add-on Mega_Stones_Reverie), Icon 771 (U+E3A3),
  Sprite `Destiny_Black_Ticket`, `.dir` 14×14 vérifié, index.idx synchronisés,
  glyphe +1 dans les 4 fonts.
- Lua : `black_ticket.lua`, `boutiques_marche_noir.lua`,
  `missions_marche_noir.lua`, `interface_tableau_marche_noir.lua`
  (syntaxe validée par luaparser).
- `souterrain_scene.lua` patché : boutiques des 3 marchands après dialogue,
  2 objets Action invisibles pour les tableaux du Marché noir.
- Détail et checklist de test Dev : `docs/BLACK_TICKET_IMPLEMENTATION.md`.

### 3. Animations marchands (validées, branchées au paiement)
- Mimikyu v25, Corboss v1.2, Ectoplasma v2 rejouées par
  `animation_marchand(...)` dans `boutiques_marche_noir.lua` (en `pcall`).
- Ancienne animation empruntée retirée. Vidéo de référence :
  `runtime/video_moteur_3_marchands.mp4`.

### 4. Marché noir — parité éditeur/moteur
- Intégration `--apply` réappliquée après purge : 25 cellules, dry-run ensuite à 0.
- Instantané garanti `runtime/sauvegardes_editeur8124_20261231-182358/`
  (disposition MD5 `4a83cf34c3574ed6bc7e38c6ab162de3`).
- Point ouvert : alerte « Passage0 inaccessible (centre (42, 54)) » persistante.

### 5. Couloir de Rêverie — 4 ambiances
- Version Drive « jour » récupérée le 2026-12-31 (créée 18:25:49Z, modifiée 18:30:02Z,
  1 040 103 o, MD5 `f554d7eac720a223748121f1869cf2e1`) :
  - 9 MapChars (ajout `Crocorible_1`) contre 8 en local ;
  - 214 cellules d'obstacles différentes vs la version locale du runtime
    (zone x 14–83, y 8–41) ;
  - `AssetName` interne `reverie_couloir_jour` (les locales ont `reverie_couloir`).
  - Installée en staging : `game/Data/Ground/reverie_couloir_jour.rsground` +
    banque `game/Content/Tile/reverie_couloir_jour.tile` (depuis le runtime local,
    rendu moteur OK, 0 case orpheline).
- Aube / crépuscule / nuit : fichiers Drive récupérés le 2026-12-31 via liens
  directs — **identiques octet pour octet** aux versions locales du runtime
  (MD5 vérifiés, obstacles/MapChars/layers inchangés). Installés en staging
  depuis les octets Drive : `game/Data/Ground/reverie_couloir_{aube,crepuscule,nuit}.rsground`
  + banques `.tile` du runtime. Seule la version « jour » Drive diffère de la locale.
- Structure vérifiée sur les 4 fichiers Drive récupérés : 1 layer de tuiles
  « Sol », `Decorations` vide, 3 GroundObjects (PortailCouloir, PassageNord,
  PassageSud), MapChars 9 (jour) / 8 (autres ambiances).
- Aperçus moteur : `/home/user/apercus_1.0.2/carte_reverie_couloir_*.png`.
- Éditeur couloir (8126) resynchronisé sur le rsground « jour » Drive le
  2026-12-31 : disposition de 48 items (39 objets + 9 PNJ —
  Crocorible aux places d'Escroco, Baggaïd, Séviper ajouté, Escroco ×2 à la
  place des Mascaïman, directions Lanssorien/Cizayox/Mangriff alignées) ;
  assets krokorok/krookodile inversés corrigés (dex 552/553), sprites
  Baggaïd (560), Séviper (336) et Escroco (552) extraits des `.chara` PMDO
  par `tools/extraire_pokemon_chara.py`, catalogue porté à 4412 entrées.
  L'éditeur charge désormais `disposition_couloir.json` du serveur au
  démarrage (clé localStorage v6, images manquantes masquées : aucune case
  noire ; 92 URLs vérifiées en 200). Sauvegardes `.avant-sync-couloir-rsground.bak`.
  Reste : les 214 cellules d'obstacles repeintes dans le PMDO « jour » ne sont
  pas dans l'éditeur (recalculées à la cuisson) ; le catalogue intégré de
  l'éditeur marché 8124 n'a pas été resynchronisé pour ces espèces.

## Reste à faire avant publication
- [x] Récupérer les 4 fichiers Drive du couloir (liens directs fournis le
      2026-12-31 ; l'index du connecteur ne voit pas encore les envois du jour).
- [x] Comparer chaque version Drive à la locale : aube/crépuscule/nuit
      identiques octet pour octet au runtime local ; seul le « jour » diffère
      (+1 PNJ, 214 cellules d'obstacles, AssetName par ambiance). Rendus moteur
      des 4 ambiances : 0 case orpheline avec les banques `.tile` locales.
- [ ] Vérifier le branchement moteur des 4 ambiances du couloir (Zone/script :
      convention `reverie_couloir` vs `reverie_couloir_jour`…).
- [ ] Test PMDO Dev du Black Ticket (checklist dans BLACK_TICKET_IMPLEMENTATION.md).
- [ ] Traiter ou accepter l'alerte Passage0 du Marché noir.
- [ ] Décision explicite avant tout commit/push/package public.
