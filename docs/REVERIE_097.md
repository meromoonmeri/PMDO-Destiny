# Pokémon Mystery Dungeon: Destiny 0.9.7 — Étang du Doyen : vérification dev et arrivées retravaillées

**État : candidat de publication — ne pas considérer comme release vérifiée.**

## Changements prévus

- **Vérification des scènes en mode dev** : la boucle de téléportation au spawn entre l'Étang du Doyen et le sentier boisé (héros spawnant sur les colliders de sortie `PassageReseau`/`Nord`) est corrigée par une grâce de 45 frames après chaque entrée ; la garde d'accès direct dev s'applique aussi depuis `UpdateCarte` ; la cinématique de première arrivée est **rejouable en dev** (première visite ignorée) et un partenaire temporaire est créé quand l'équipe de test de l'éditeur est en solo.
- **Arrivée de Mélotic** : approche en ombre sous l'eau sombre (ondes mobiles depuis l'ouest) puis **émergence écumeuse devant la cascade, derrière la plateforme centrale** — comme une sortie de plongée — face au groupe.
- **Arrivée de Dracoloss** : approche depuis le nord-ouest avec son **ombre portée visible pendant tout le vol** et battement d'ailes, jusqu'à l'atterrissage sur la plateforme.
- **Gestuelle et déplacements** : le héros et le partenaire montent les marches pendant le plan d'accueil, le partenaire est placé à l'est du héros (le panneau d'indication reste dégagé), le garde vert avance d'un pas avant son « Halte ! », regards croisés ajoutés, puis **le groupe avance vers la plateforme** avant que le Doyen paraisse et soit remarqué.
- **Cadrage** : plans d'accueil décalés pour que la boîte de dialogue ne masque plus les Pokémon.

## Validation

- Captures moteur complètes rejouées avec la scène retravaillée (banc Lua + captures PNG 640×480, montage de séquence) en ambiance jour et nuit : ombre de Dracoloss en vol, approche et émergence écumeuse de Mélotic à la cascade, avancée du groupe et marqueur de fin atteints dans les deux ambiances.
- Le harnais Lua de la scène et les tests versionnés de l'Étang restent applicables ; le build Windows et la suite de validation complète sont exécutés par le workflow Build Windows sur le SHA exact. La vérification en éditeur dev (Test Map / Travel) reste à confirmer par un joueur sur sa machine.
- Ne pas considérer cette publication comme vérifiée avant la validation gameplay sur le build Windows et l'autorisation de redistribution documentée.

## Mise à jour du tag (2026-12-27) — changements intégrés

Le tag `v0.9.7` a été déplacé du commit initial `9e24c7c2` vers le nouvel état ci-dessous, et la release a été reconstruite par CI (build Windows vérifié + publication, SHA-256 mis à jour automatiquement dans les notes de release) :

- **Marché noir — cinématique d'entrée retravaillée de zéro** : Cornebre existant accueille les visiteurs (descente par le couloir libre, file indienne désynchronisée, retour à son poste), Ectoplasma fixe à son comptoir, aucun téléport ni collision touchée en scène, caméra panoramique et respirations courtes selon le guide de mise en scène.
- **Marché noir — marchands visibles à leur comptoir** : les sprites des marchands, masqués par la bande du comptoir du Premier plan, sont dégagés par des boîtes de collision allongées vers le nord (16×48, centres remontés de 16 px, bas de boîte inchangé) — dialogue et raccord entrée→retour restent valides ; test runtime du partenaire réparé (non bloquant après `Suivre`).
- **Étang du Doyen — aucune ombre d'arbre ajoutée** : les disques d'ombre sous les arbres ont été retirés ; scènes, cartes des quatre ambiances, banques de tuiles et tests alignés en conséquence (nettoyage des tuiles filtrées `Sign*`/`Tent*` associées).
- **Documentation de travail** : `PROMPT_PROCHAIN_AGENT.md` à la racine du dépôt consigne les audits de collisions par layer et les standards de cutscene pour la suite des travaux.
