# Fragments de décor isolés autour des lacs

Audit de la carte complète à deux fois l'échelle native, puis vérification des secteurs suspects aux phases d'animation individuelles. Trois défauts ont été retenus :

- Grand lac, berge ouest-sud (450–461, 349–351 px) : onze pixels sombres issus d'un élément tronqué apparaissaient sur le gazon. Un masque reprend à ces positions le gazon déjà présent sur la couche de base. Les quatre images de la rive restent inchangées.
- Bassin résidentiel (1135, 2083–2087 px) : une piste isolée ne contenait qu'un trait de cinq pixels pendant les deux premières de ses sept phases. Cette piste seule est retirée ; les ondulations du rocher et les autres pistes restent en place.

- Quartier nord-ouest (352, 584 px) : un petit fragment vert coupé au-dessus d’un rocher a été retiré ; le rocher et les herbes voisines restent intacts.

Les arbres, la forme des rives, les autres animations, les entités et les obstacles n'ont pas été modifiés. Les dix cartes peuvent être reconstituées exactement avant cette passe. Le test `test_reverie_fragments_lacs.py` vérifie les quatre phases de la rive, les sept phases de la piste retirée et les empreintes des dix cartes. Le rendu hors moteur et les tests ne remplacent pas une partie en jeu.
