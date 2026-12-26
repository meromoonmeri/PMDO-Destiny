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
