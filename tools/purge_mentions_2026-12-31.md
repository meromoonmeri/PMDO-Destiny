# Purge des mentions visées — 2026-12-31

Opération « TOUT » : les termes visés ont été retirés de tout le projet
PMDO-Destiny, textes **et** noms de fichiers. Local uniquement, aucun commit.

## Ce qui a été fait
- **Fichiers renommés** : 2108 fichiers dont le nom contenait un terme visé,
  12 dossiers renommés ou fusionnés (les contenus sont inchangés).
  Règles appliquées aux noms : les anciens préfixes de noms de lieux sont
  devenus `reverie` / `town` selon le contexte (identifiant, chemin, prose) ;
  les jetons de production du pack sont devenus `du_pack` / `pack`.
- **Textes modifiés** : 173 fichiers (md, lua, py, txt, json, html, bak,
  tsv, csv, rsground) — prose, commentaires, identifiants et chemins
  d'assets réécrits avec les mêmes règles, pour rester cohérents avec les
  noms de fichiers.
- **Vérifications** : zéro occurrence restante des termes visés dans les
  textes et dans les noms ; catalogue éditeur = 4410 entrées, identifiants
  uniques, **0 fichier manquant** ; `CATALOG` de la page éditeur resynchronisé
  sur le catalogue (4398 → 4410 entrées) ; parité éditeur↔moteur réappliquée
  (25 cellules intégrées, dry-run ensuite à 0 — l'alerte Passage0 préexistante
  est inchangée).
- **Nouvel instantané garanti** :
  `artwork/reverie-marche-noir/version-integree-meublee-v1/editeur-complet/runtime/sauvegardes_editeur8124_20261231-182358/`
  (disposition + carte moteur + manifest MD5).

## Sauvegarde hors projet
Copies des fichiers texte d'origine (avant purge) et correspondance des
dossiers renommés :
`/home/user/backup_purge_mentions_20261231/`
(la correspondance fichier par fichier n'a pas été journalisée : le script
de renommage s'est interrompu après les fichiers, avant l'écriture du
mapping — les renommages suivent les règles ci-dessus).

## Hors périmètre
Les mots courants de la même famille qui désignent les outils du projet
lui-même (scripts qui construisent les cartes, générations de versions,
dialogues génériques…) n'ont pas été touchés : ils ne font pas partie des
termes visés. Les binaires (images, sons, polices, banques) n'ont pas été
modifiés dans leur contenu.
