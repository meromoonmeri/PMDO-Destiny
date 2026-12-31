# Visuel Téra expérimental — branche de travail

Le talisman Téra commande désormais une couronne animée et une légère teinte pulsée du sprite pendant l'état actif. Le rendu utilise le point `Head` de la pose courante et une propriété propre au personnage ; il ne modifie pas la texture en cache partagée avec les autres instances. Le visuel est masqué si le personnage est KO, déguisé, indiscernable ou si l'opacité de sa pose est nulle. Il est effacé à la sortie d'étage / `OnRemove` ; il est sauvegardé avec l'état du personnage. Les 18 types standards utilisent les banques `TeraGen_*`, sauf Électrik qui utilise `TeraV7_CouronneElectrik`. Stellaire n'est pas disponible.

**Ce raccordement n'est pas la cinématique complète V18.** La coloration est un voile lumineux simple, pas les facettes animées du prototype ; les 18 couronnes ont une même vue frontale pour les différentes orientations. Leur positionnement dépend des points `Head` des sprites, et peut nécessiter un ajustement selon l'espèce ou la pose. L'animation de transformation complète avec fissures, cristal et éclatement n'est pas encore intégrée.

## Tests sur banc Linux local

- Objet Téra Eau utilisé depuis le vrai menu avec un Dracaufeu créé avant le donjon ; couronne visible. Suspension par `Quicksave`, reprise par `Continue` : état actif, type Eau, objet et champ visuel Eau conservés ; la couronne est à nouveau visible. `preuves-081/tera-visuel-reprise.log`, `tera-visuel-eau.png`, `tera-visuel-reprise.png`.
- Changement d'étage par l'escalier natif et confirmation au clavier après préparation par banc : champ visuel `fire` avant puis `nil` après, état Téra retiré, verrou Z maintenu. `preuves-081/tera-visuel-transition.log` et captures associées.
- Les 18 talismans ont été activés sur Dracaufeu par script dans les huit orientations immobiles : banques de 32 images, champ visuel et type contrôlés, désactivation contrôlée. `preuves-081/tera-visuel-18.log`, script `banc-tera-visuel-18.lua`. La capture existe dans le dossier de banc ; ce test ne vérifie ni la marche ni toutes les espèces, poses et dimensions.

Ces bancs utilisent une reconstruction locale du moteur et des personnages créés par script, pas le binaire Windows ni une partie complète. La compilation CI Windows, le KO et la réanimation, les changements de forme, de chef ou d'objet, les superpositions avec d'autres effets, et le rendu d'espèces multiples et poses variées sont encore à vérifier. Le test structurel `tools/tests/test_tera_visuel_081.py` ne remplace pas ces essais.
