# Pokémon Mystery Dungeon: Destiny 1.0.4 — Voix goofy des PNJ, interactions à la manière de la guilde de référence, braseros de la falaise

**État : préversion de publication — validation en jeu PMDO Dev (§14 de la note exhaustive 1.0.4) encore requise avant de considérer cette version vérifiée.**

## Changements

- **Voix familières/goofy des PNJ** : les 54 entrées du Marché noir et du couloir (32 entités + 22 espèces, **540 répliques**) réécrites dans un ton familier, enfantin et propre à chaque Pokémon — générateur `tools/generer_dialogues_pnj.py`, laboratoire et cinématiques en dur alignés (gestuelle : sweatdrop, exclamation au STOP, regards des gardes).
- **Interactions à la manière de la guilde de référence** : les PNJ se retournent vers le héros quand on leur parle ; le partenaire regarde l'interlocuteur ; scènes de groupe (12) et tableaux (2) avec intro saluant héros + partenaire, puis discussion face à face.
- **Prénoms colorés des PNJ (54/54)** : patron d'accueil « Moi, c'est [couleur]Prénom[couleur] ! » avec la couleur du type principal ; `[color=#F8C060]Rêverie Town[color]` dans les dialogues. Exemples : Cornebre **Morgane**, Crocorible **Bastos**, Mascaïman **Lino**.
- **Marchands qui avancent vers le joueur** : à l'ouverture du comptoir, le marchand avance pas à pas vers le héros (jusqu'à 48 px, arrêt sur la première case bloquée) puis revient à sa place à la fermeture.
- **Braseros de la falaise de la guilde** : coupes posées de part et d'autre de la porte, flammes copiées du Marché noir ; la nuit s'éclaire de la même manière que le Marché noir (halo chaud mesuré sur le composite du Marché, rayon 7,5 tuiles), le jour reste inchangé.
- **Cinématique d'arrivée §7 refaite** (interception, échange croisé, grille qui se lève, gardes écartés) et **grille de l'escalier nord** de l'accueil de la guilde avec son bouton.
- **Nettoyage des mentions de la référence externe** : docs, commentaires et noms de fichiers d'assets reformulés (523 fichiers renommés), audit final à zéro occurrence ; messages des commits 1.0.4 réécrits (arbres inchangés).

## Contenu du pack

- **Version complète Windows x64** (`PMDO-Destiny-Windows-x64-1.0.4.zip`) : le jeu autonome complet.
- **Mise à jour incrémentale** (`PMDO-Destiny-Update-1.0.1-to-1.0.4.zip`) : depuis la dernière version publiée 1.0.1 (la 1.0.2 et la 1.0.3 n'ont pas eu de release GitHub).
- SHA-256 des deux archives joints en `.sha256` et rappelés ci-dessous par la CI.

## Reste à valider en jeu

Checklist §14 de `docs/NOTE_EXHAUSTIVE_1.0.4.md` : cinématiques (arrivée §7, portail, défilé), approche des marchands, braseros de la falaise aux 4 ambiances, grille + bouton de l'accueil, dialogues et orientations des PNJ. Rien n'est coché sans avoir joué en PMDO Dev.
