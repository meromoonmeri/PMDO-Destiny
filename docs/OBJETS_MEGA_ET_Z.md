# Objets PMDO — Méga-Gemmes et Cristaux Z

## Contenu et périmètre

- **47 Méga-Gemmes existantes** : données, dessins, effets et crédits conservés dans l’add-on facultatif `Mega_Stones_Reverie`.
- **35 nouveaux dessins de Cristaux Z** : 18 génériques de type et 17 signatures déjà gérées par les règles de Destiny. Chaque fiche possède maintenant son sprite au sol et son pictogramme de menu, au lieu d’un minerai générique.
- **Météorite Delta existante conservée à part**. Ce n’est pas une Méga-Gemme supplémentaire : total de 82 objets demandés, plus cet objet déjà présent.
- **Pas de Gemme Sésame**, conformément au choix de l’utilisateur.

## Format natif

- Objet au sol : banque `DirSheet` `.dir`, une pose **14×14**, RGBA prémultiplié.
- Menu : glyphe **11×11**, ajouté aux deux polices `text.font` et `text.zh-hans.font`.
- Cristaux Z : caractères privés **U+E380 à U+E3A2**, sans collision avec les 54 pictogrammes Méga/baies existants.
- Les six variantes de polices (base, Destiny, add-on ; latin et chinois simplifié) préservent les caractères, rectangles et métriques antérieurs. Les polices sources sont conservées sous `art/source/objets_mega_z/polices-originales`.
- Les index d’objets et les alias d’éditeur sont synchronisés. Les identifiants des objets sont inchangés, pour ne pas casser les règles et les sauvegardes.

## Où sont les objets ?

### Cristaux Z dans Destiny

Les 35 fiches sous `base/Data/Item/held_z_*.json` sont reliées aux nouveaux sprites `base/Content/Item/Destiny_Z_*.dir`. La distribution existante à la Source et la commande Z de Destiny restent inchangées. Les règles d’espèce, de forme, de capacité et d’utilisation en combat ne sont pas remplacées.

### Méga-Gemmes dans l’add-on facultatif

Les Méga-Gemmes restent des objets de **l’add-on `Mega_Stones_Reverie`**, et ne sont pas ajoutées arbitrairement à la progression du jeu autonome. Les 35 Cristaux Z y sont également liés pour que les icônes de l’add-on ne masquent pas celles de Destiny lorsque sa police est prioritaire.

Installer le dossier `Mega_Stones_Reverie` dans `MODS` d’une installation PMDO compatible et l’activer avec Destiny. **Ne pas activer simultanément le mod Mega Stones original** : même UUID et même espace de noms. Conserver une sauvegarde du précédent dossier d’add-on avant remplacement.

**Ne jamais copier les index `Data/Item`, `Data/Status`, `Data/Zone` de l’add-on directement par-dessus ceux du jeu autonome.** Ce pack n’est pas une mise à jour différentielle de l’exécutable Destiny 0.8.3. L’installation d’un add-on PMDO ne se confond pas avec l’extraction du patch officiel 0.8.2 → 0.8.3.

Les formes Méga manquantes ou non prises en charge restent limitées par l’add-on et les données du jeu ; générer un objet ne crée pas un sprite de Pokémon absent. Le catalogue de référence `tools/icones_mega/Catalogue-des-pierres.json` reste inchangé.

## Reproduction et contrôles

```sh
python tools/objets_mega_z/generer.py
python tools/tests/test_objets_mega_z.py
python tools/tests/test_cristaux_z_080.py
python tools/tests/test_regles_z_080.py
```

Le générateur part des polices sources conservées, ce qui évite l’empilement des glyphes lors d’une seconde exécution. Les anciens dessins et fichiers de Méga-Gemmes ne sont pas régénérés ou remplacés : leurs PNG sont exportés pour le catalogue.

Les contrats conservés sous `Contrats-originaux.json`, issus du commit `b9730c17b03d774aefbd59b569d31ac9e55aa7b2`, contrôlent que les changements des fiches Z se limitent à `Sprite` et `Icon`. Les 48 objets Méga/Delta gardent exactement leurs données et banques de départ. Tests de structure et de pixels : **pas une nouvelle validation visuelle native ni une preuve d’activation de toutes les formes**.

## Sources et crédits

- Nouveaux Cristaux Z : dessins procéduraux réalisés pixel par pixel aux tailles natives pour cette révision, assistés par l’IA ; **ce ne sont pas des sprites extraits d’un jeu officiel**.
- Dessins, sources et contrats : `art/source/objets_mega_z/` ; générateur : `tools/objets_mega_z/generer.py`.
- Méga-Gemmes : sprites personnalisés déjà présents dans Destiny et sources de génération conservés sous `tools/icones_mega`. Ne pas attribuer ces nouveaux exports à un rip officiel.
- Mega Stones : code et données de Deeshura, licence MIT conservée dans l’add-on et `docs/LICENCE_MEGA_STONES.txt`. Crédits d’amont, dont Ryveriel pour les icônes d’origine, conservés sans les réattribuer aux nouveaux dessins Z.
- Les personnages, noms et ressources Pokémon/PMDO restent soumis à leurs propres crédits et droits. Aucune nouvelle attestation générale de droits n’est créée par ce pack.

## Version publiée

La préversion 0.8.3 déjà publiée n’est pas remplacée silencieusement. Cette révision est un travail ultérieur sur **la même branche `dojos-kingambit-pmd`** ; elle devra passer par un nouveau paquet pour apparaître dans une prochaine distribution autonome.
