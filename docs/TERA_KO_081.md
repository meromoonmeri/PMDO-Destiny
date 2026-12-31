# Correction expérimentale : état Téra après KO

Un banc local a montré une incohérence : après `DieSilent()` puis `FullRestore()`, le type normal revenait mais les drapeaux Téra et la couronne restaient actifs. La réactivation était refusée. Le journal avant correction est conservé dans `preuves-081/tera-ko-avant.log`.

Le moteur efface maintenant le champ visuel et les quatre clés Lua Téra lors d'un KO effectif ou d'un retrait (`OnRemove`). Pour `Die()`, l'effacement n'a lieu que si le personnage est effectivement marqué KO après les événements de mort ; une éventuelle annulation ne doit pas être traitée comme un KO effectif. Les états Z ne sont pas modifiés. La restauration du type continue d'être prise en charge par le code de mort existant.

Tests Linux sur moteur reconstruit avec personnages préparés par script :

- `banc-tera-ko.lua` : Téra Eau sur Dracaufeu, `DieSilent`, réanimation `FullRestore`, contrôle du retour au type Feu et réactivation Eau réussie (`tera-ko-corrige.log`).
- `banc-tera-ko-combat.lua` : Mew ennemi Téra Eau, dégâts létaux via `InflictDamage`, KO effectif et état/visuel effacés, puis restauration du personnage et type initial (`tera-ko-combat.log`). L'ennemi et les dégâts sont préparés par script ; ce n'est pas une partie naturelle.
- Compilation locale du moteur et de PMDC ; garde-fou structurel `tools/tests/test_tera_ko_081.py`, également ajouté à la CI Windows.

Les animations et la réanimation naturelle par objet, les effets qui annulent un KO, le KO du chef et les changements de forme ou d'objet restent à tester. Ces changements sont sur la branche expérimentale, pas dans la version 0.8.1 déjà publiée. Ils ne constituent pas une validation exhaustive des sauvegardes ni des fonctionnalités Téra/Z.
