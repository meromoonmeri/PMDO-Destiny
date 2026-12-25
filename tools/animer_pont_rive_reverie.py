#!/usr/bin/env python3
"""Pont suspendu et rive est : animation + symétrie des deux falaises.

Les planches `pont_reverie_*` et `rive_est_reverie_*` (4 ambiances) étaient
des images uniques figées (1 calque statique, FrameLength 999, fond vide),
alors que le promontoire voisin est animé en 3 calques (fond ciel/nuages,
mer en 12 images FrameLength 8, terrain statique) et que la rive est n'est
pas le symétrique du promontoire (chemin et tête de falaise différents).

Ce script reconstruit pont et rive sur le modèle du promontoire :
1. Pour chaque ambiance, la silhouette du terrain du pont est extraite de
   son image figée par classes de couleur apprises sur le promontoire
   (comparaison rendu complet / rendu terrain seul). Le contrôle est
   strict : fond + mer (image 0) + terrain reconstitué doit redonner
   l'image d'origine au pixel près, sinon rien n'est écrit.
2. Le pont devient : fond du promontoire (ciel, étoiles, nuages animés),
   mer animée du promontoire (12 frames, FrameLength 8, planche du
   promontoire), terrain du pont en nouveau calque (tuiles neuves ajoutées
   en fin des planches `Destiny_pont_reverie_*`, dédoublonnées par pixels).
3. La rive est devient le symétrique du pont pour le terrain (chemin et
   tête de falaise face au promontoire) : même fond, terrain du pont
   retourné horizontalement et ré-encodé dans
   `Destiny_rive_est_reverie_*`. Pour la mer : les tuiles du promontoire
   sont conservées telles quelles là où elles existent (le reflet de lune
   reste donc sous la lune) ; là où le promontoire est terre mais la rive
   est mer (sud-ouest, sous le pont), la case symétrique est empruntée et
   ses tuiles sont retournées dans le sens des pixels puis ré-encodées
   dans la planche de la rive (12 frames, FrameLength 8 conservés). Les
   coutures entre ces deux provenances tombent sous la falaise de la rive.
   Les tuiles empruntées portant un reflet de lune dense (nuit) sont
   remplacées par des tuiles de la même rangée sans reflet, pour ne pas
   afficher un second reflet là où la lune n'est pas.

`obstacles`, `Entities` (marqueurs, passages), musique et noms sont
conservés à l'identique. Les tuiles déjà présentes dans les planches
(même PNG) sont réutilisées : un second passage du script ne duplique
rien. Après écriture, les planches sont relues depuis le disque et
re-rendues : le pont doit redonner son image d'origine à l'image 0 près
(0 pixel différent) et la rive le composite attendu.

Usage : python3 tools/animer_pont_rive_reverie.py [--check]
  --check : calcule les plans et vérifie la reconstruction, sans rien écrire.
"""
from __future__ import annotations

import copy
import importlib.util
import io
import json
import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
AMBIANCES = ["jour", "aube", "crepuscule", "nuit"]
NX, NY, TILE = 80, 64, 8
TMP_RENDER = Path("/tmp/_render_pont_rive.rsground")


def charger_renderer():
    spec = importlib.util.spec_from_file_location("pm", ROOT / "tools/preview_maps.py")
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    return pm, pm.GroundRenderer()


def charger(stem):
    path = ROOT / "game/Data/Ground" / f"{stem}.rsground"
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rendre(renderer, objet):
    TMP_RENDER.write_text(json.dumps({"Object": objet}, ensure_ascii=False), encoding="utf-8")
    img, _meta = renderer.render(TMP_RENDER)
    return img.convert("RGBA")


def classes_terrain(renderer, prom):
    """Votes par classe de couleur (RGB//16) : terrain ou non, d'après le promontoire."""
    complet = rendre(renderer, prom)
    seul = copy.deepcopy(prom)
    seul["Layers"] = [prom["Layers"][1]]
    seul["Background"] = {"BGAnim": {"AnimIndex": "", "Alpha": 255}}
    seul["Decorations"] = []
    terrain_seul = rendre(renderer, seul)
    votes = {}
    for px, tpx in zip(complet.getdata(), terrain_seul.getdata()):
        if px[3] < 10:
            continue
        cle = (px[0] // 16, px[1] // 16, px[2] // 16)
        c = votes.setdefault(cle, [0, 0])
        c[0 if tpx[3] > 10 else 1] += 1
    return votes


def extraire_terrain(image, votes):
    largeur, _ = image.size
    sortie = []
    for idx, (r, g, b, a) in enumerate(image.getdata()):
        if a < 10:
            sortie.append((0, 0, 0, 0))
            continue
        c = votes.get((r // 16, g // 16, b // 16))
        if c is not None:
            garder = c[0] >= c[1]
        else:  # classe jamais vue sur le promontoire : heuristique mer/ciel
            garder = not ((b > g + 8 and b > r) or (idx // largeur < 170 and min(r, g, b) > 150))
        sortie.append((r, g, b, a) if garder else (0, 0, 0, 0))
    out = Image.new("RGBA", image.size, (0, 0, 0, 0))
    out.putdata(sortie)
    return out


def image_fond(pm, renderer, prom):
    canvas = Image.new("RGBA", (NX * TILE, NY * TILE), (0, 0, 0, 0))
    for bl in prom["Background"].get("Layers") or []:
        b = bl["BG"]
        anim = b["BGAnim"]
        im = renderer.bg_image(anim.get("AnimIndex") or "", anim.get("Alpha", 255))
        loc = b.get("MapLoc") or {}
        if im is not None:
            pm.paste_over(canvas, im, int(loc.get("X", 0)), int(loc.get("Y", 0)))
    return canvas


def image_mer(renderer, prom):
    seul = copy.deepcopy(prom)
    seul["Layers"] = [prom["Layers"][0]]
    seul["Background"] = {"BGAnim": {"AnimIndex": "", "Alpha": 255}}
    seul["Decorations"] = []
    return rendre(renderer, seul)


def lire_banque(raw):
    tile_size, count = struct.unpack_from("<ii", raw, 0)
    entrees = []
    for i in range(count):
        x, y, off = struct.unpack_from("<iiq", raw, 8 + 16 * i)
        (ln,) = struct.unpack_from("<q", raw, off)
        entrees.append((x, y, raw[off + 8: off + 8 + ln]))
    return tile_size, entrees


def ecrire_banque(path, tile_size, entrees):
    out = io.BytesIO()
    out.write(struct.pack("<ii", tile_size, len(entrees)))
    for _ in entrees:
        out.write(b"\0" * 16)
    offsets = []
    for _x, _y, png in entrees:
        offsets.append(out.tell())
        out.write(struct.pack("<q", len(png)))
        out.write(png)
    corps = out.getvalue()
    out = io.BytesIO(corps)
    for i, ((x, y, _png), off) in enumerate(zip(entrees, offsets)):
        out.seek(8 + 16 * i)
        out.write(struct.pack("<iiq", x, y, off))
    path.write_bytes(out.getvalue())


def png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=False)
    return buf.getvalue()


class AjoutTuiles:
    """Ajoute des tuiles en fin de planche, dédoublonnées par contenu.

    Les tuiles déjà présentes (même PNG, y compris celles d'un passage
    précédent du script) sont réutilisées ; les nouvelles partent sur les
    lignes au-dessous du maximum Y existant.
    """

    def __init__(self, entrees):
        self.entrees = entrees
        self.max_y = max(y for _x, y, _png in entrees)
        self.presents = {png: (x, y) for x, y, png in entrees}
        self.cache = {}
        self.compteur = 0

    def texloc(self, crop):
        cle = crop.tobytes()
        if cle not in self.cache:
            png = png_bytes(crop)
            if png in self.presents:
                self.cache[cle] = self.presents[png]
            else:
                pos = (self.compteur % 64, self.max_y + 1 + self.compteur // 64)
                self.compteur += 1
                self.entrees.append((pos[0], pos[1], png))
                self.presents[png] = pos
                self.cache[cle] = pos
        return self.cache[cle]


def calque_terrain(image, sheet, nom_calque, ajout):
    """Calque terrain depuis l'image (RGBA, transparent = pas de terrain)."""
    tiles = []
    for x in range(NX):
        colonne = []
        for y in range(NY):
            crop = image.crop((x * TILE, y * TILE, x * TILE + TILE, y * TILE + TILE))
            if any(p[3] > 0 for p in crop.getdata()):
                tx, ty = ajout.texloc(crop)
                colonne.append({"Layers": [{"Frames": [{"Sheet": sheet, "TexLoc": {"X": tx, "Y": ty}}],
                                             "FrameLength": 60}]})
            else:
                colonne.append({"Layers": []})
        tiles.append(colonne)
    return {"Name": nom_calque, "Layer": 0, "Visible": True, "Tiles": tiles}


def planche_propre(objet, jeton):
    """Planche propre à la map (parmi toutes les planches référencées).

    Sur une map déjà reconstruite, le calque de mer référence la planche
    du promontoire : on cherche donc la planche contenant `jeton`
    (ex. 'pont_reverie'), qu'elle soit au calque unique d'origine ou au
    calque terrain de la version reconstruite.
    """
    trouvees = set()
    for calque in objet.get("Layers") or []:
        for col in calque.get("Tiles") or []:
            for cell in col:
                for track in cell.get("Layers") or []:
                    for f in track.get("Frames") or []:
                        if jeton in (f.get("Sheet") or "").lower():
                            trouvees.add(f["Sheet"])
    assert len(trouvees) == 1, f"planche '{jeton}' introuvable ou ambiguë : {trouvees}"
    return trouvees.pop()


def premiere_planche(calque):
    for col in calque["Tiles"]:
        for cell in col:
            for track in cell.get("Layers") or []:
                if track.get("Frames"):
                    return track["Frames"][0]["Sheet"]
    raise ValueError("calque sans aucune tuile")


def cases_donor(tiles_mer, terrain_image):
    """Cases où la rive a besoin d'une mer empruntée à la case symétrique.

    Le promontoire n'a pas de tuile de mer à ces cases (il y est terre),
    la case symétrique en a une, et le terrain de la rive n'y est pas
    entièrement opaque (sinon la mer serait de toute façon cachée).
    """
    donor = set()
    for x in range(NX):
        for y in range(NY):
            if tiles_mer[x][y].get("Layers"):
                continue
            if not tiles_mer[NX - 1 - x][y].get("Layers"):
                continue
            crop = terrain_image.crop((x * TILE, y * TILE, x * TILE + TILE, y * TILE + TILE))
            if not all(p[3] == 255 for p in crop.getdata()):
                donor.add((x, y))
    return donor


def est_reflet_dense(image):
    """Tuile à reflet de lune dense : plus du quart des pixels sont quasi blancs.

    (Mesuré sur les planches du promontoire : seules les tuiles de la
    colonne de reflets de nuit dépassent 0,25 ; les scintillements des
    autres ambiances plafonnent à 0,25.)
    """
    px = list(image.getdata())
    clair = sum(1 for r, g, b, a in px if a > 200 and min(r, g, b) > 170)
    return clair * 4 > len(px)


def tuile_donor(lecteur, src, x, y, indice_trame):
    """Image de la tuile de mer empruntée pour la case (x, y), retournée.

    Si la tuile symétrique porte un reflet dense (reflet de lune), elle
    est remplacée par la tuile de la même rangée, décalée horizontalement,
    qui n'en porte pas : la rive n'affiche pas un second reflet là où la
    lune n'est pas.
    """
    sx = NX - 1 - x

    def lire(col):
        t = src[col][y]["Layers"][0]["Frames"][indice_trame]["TexLoc"]
        tim = lecteur.get_tile(int(t["X"]), int(t["Y"]))
        assert tim is not None and tim.size == (TILE, TILE), \
            f"tuile mer illisible ou mal dimensionnée : {t}"
        return tim.transpose(Image.FLIP_LEFT_RIGHT)

    im = lire(sx)
    if not est_reflet_dense(im):
        return im
    # Plus proche tuile de la même rangée sans reflet dense (bord de la
    # colonne de reflets) : même couleur d'horizon, motif de mer générique.
    for dist in range(1, 41):
        for col in (sx - dist, sx + dist):
            if 0 <= col < NX and src[col][y].get("Layers"):
                im2 = lire(col)
                if not est_reflet_dense(im2):
                    return im2
    raise AssertionError(f"aucune tuile de substitution pour la case donor {(x, y)}")


def calque_mer_rive(prom, sheet_rive, ajout, donor, lecteur):
    """Calque mer de la rive : tuiles du promontoire conservées là où elles
    existent ; cases `donor` empruntées à la case symétrique, tuiles
    retournées dans le sens des pixels et ré-encodées dans la planche de
    la rive (12 frames, FrameLength inchangés)."""
    mer = prom["Layers"][0]
    src = mer["Tiles"]
    tiles = []
    for x in range(NX):
        colonne = []
        for y in range(NY):
            if (x, y) in donor:
                cell = copy.deepcopy(src[NX - 1 - x][y])
                for track in cell.get("Layers") or []:
                    frames = []
                    for idx in range(len(track.get("Frames") or [])):
                        tx, ty = ajout.texloc(tuile_donor(lecteur, src, x, y, idx))
                        frames.append({"Sheet": sheet_rive, "TexLoc": {"X": tx, "Y": ty}})
                    track["Frames"] = frames
                colonne.append(cell)
            elif src[x][y].get("Layers"):
                colonne.append(copy.deepcopy(src[x][y]))
            else:
                colonne.append({"Layers": []})
        tiles.append(colonne)
    return {"Name": mer["Name"], "Layer": mer["Layer"],
            "Visible": mer["Visible"], "Tiles": tiles}


def differences(a, b):
    return sum(1 for x, y in zip(a.getdata(), b.getdata()) if x != y)


def preparer(amb, renderer, pm):
    """Calcule le plan d'une ambiance (aucune écriture)."""
    prom = charger(f"falaise_promontoire_{amb}")["Object"]
    doc_pont = charger(f"pont_reverie_{amb}")
    doc_rive = charger(f"rive_est_reverie_{amb}")
    pont, rive = doc_pont["Object"], doc_rive["Object"]

    votes = classes_terrain(renderer, prom)
    cuit = rendre(renderer, pont)
    terrain_pont = extraire_terrain(cuit, votes)
    fond = image_fond(pm, renderer, prom)
    mer_img = image_mer(renderer, prom)

    # Contrôle strict : le composite reconstitué doit égaler l'original.
    recompose = Image.new("RGBA", cuit.size, (0, 0, 0, 0))
    recompose.alpha_composite(fond)
    recompose.alpha_composite(mer_img)
    recompose.alpha_composite(terrain_pont)
    diff = differences(cuit, recompose)
    assert diff == 0, f"{amb} : reconstruction du pont != original ({diff} px)"

    sheet_pont = planche_propre(pont, "pont_reverie")
    sheet_rive = planche_propre(rive, "rive_est_reverie")
    size_pont, entrees_pont = lire_banque(
        (ROOT / "game/Content/Tile" / f"{sheet_pont}.tile").read_bytes())
    size_rive, entrees_rive = lire_banque(
        (ROOT / "game/Content/Tile" / f"{sheet_rive}.tile").read_bytes())
    assert size_pont == TILE and size_rive == TILE

    ajout_pont = AjoutTuiles(entrees_pont)
    ajout_rive = AjoutTuiles(entrees_rive)
    terrain_rive_img = terrain_pont.transpose(Image.FLIP_LEFT_RIGHT)
    calque_terrain_pont = calque_terrain(terrain_pont, sheet_pont, "01_Pont_Terrain", ajout_pont)
    calque_terrain_rive = calque_terrain(terrain_rive_img, sheet_rive, "01_Rive_Terrain", ajout_rive)
    donor = cases_donor(prom["Layers"][0]["Tiles"], terrain_rive_img)
    lecteur = pm.SheetReader(
        ROOT / "game/Content/Tile" / f"{premiere_planche(prom['Layers'][0])}.tile")
    calque_mer_nouveau = calque_mer_rive(prom, sheet_rive, ajout_rive, donor, lecteur)

    for doc, calque_terrain_nouveau, calque_mer in (
        (doc_pont, calque_terrain_pont, copy.deepcopy(prom["Layers"][0])),
        (doc_rive, calque_terrain_rive, calque_mer_nouveau),
    ):
        obj = doc["Object"]
        assert len(obj["obstacles"]) == NX and len(obj["obstacles"][0]) == NY
        obj["Background"] = copy.deepcopy(prom["Background"])
        obj["Layers"] = [calque_mer, calque_terrain_nouveau]

    # Image attendue de la rive : fond + mer hybride + terrain retourné.
    mer_rive_img = mer_img.copy()
    for (x, y) in donor:
        mer_rive_img.paste(tuile_donor(lecteur, prom["Layers"][0]["Tiles"], x, y, 0),
                           (x * TILE, y * TILE))
    lecteur.close()
    attendu_rive = Image.new("RGBA", cuit.size, (0, 0, 0, 0))
    attendu_rive.alpha_composite(fond)
    attendu_rive.alpha_composite(mer_rive_img)
    attendu_rive.alpha_composite(terrain_rive_img)

    return {
        "amb": amb, "doc_pont": doc_pont, "doc_rive": doc_rive,
        "cuit_pont": cuit, "attendu_rive": attendu_rive,
        "size_pont": size_pont, "entrees_pont": entrees_pont,
        "size_rive": size_rive, "entrees_rive": entrees_rive,
        "sheet_pont": sheet_pont, "sheet_rive": sheet_rive,
        "n_tuiles_pont": len(entrees_pont), "n_tuiles_rive": len(entrees_rive),
        "n_donor": len(donor),
    }


def verifier(plan):
    """Relecture disque + re-rendu des fichiers écrits (renderer neuf)."""
    pm, renderer = charger_renderer()
    pont = charger(f"pont_reverie_{plan['amb']}")["Object"]
    rive = charger(f"rive_est_reverie_{plan['amb']}")["Object"]
    diff_pont = differences(rendre(renderer, pont), plan["cuit_pont"])
    diff_rive = differences(rendre(renderer, rive), plan["attendu_rive"])
    for nom, obj in ((f"pont {plan['amb']}", pont), (f"rive {plan['amb']}", rive)):
        cases_mer = [c for col in obj["Layers"][0]["Tiles"] for c in col if c.get("Layers")]
        assert cases_mer and all(len(c["Layers"][0]["Frames"]) == 12 for c in cases_mer), nom
        assert all(c["Layers"][0]["FrameLength"] == 8 for c in cases_mer), nom
    print(f"{plan['amb']} : pont image 0 = {diff_pont} px diff, rive = {diff_rive} px diff ; "
          f"mer animée 12f FL8 sur pont et rive")
    assert diff_pont == 0 and diff_rive == 0


def main():
    check_only = "--check" in sys.argv[1:]
    pm, renderer = charger_renderer()
    plans = []
    for amb in AMBIANCES:
        plan = preparer(amb, renderer, pm)
        plans.append(plan)
        print(f"{amb} : plan prêt (pont {plan['n_tuiles_pont']} tuiles, "
              f"rive {plan['n_tuiles_rive']} tuiles dont {plan['n_donor']} cases de mer "
              f"empruntées, reconstruction exacte)")
    if check_only:
        print("--check : aucun fichier écrit")
        return 0

    # 1) Planches d'abord (ajouts en fin de banque), pour pouvoir re-rendre.
    #    Un renderer neuf est créé ensuite : les SheetReader ouverts pendant
    #    la préparation pointaient sur les anciens fichiers.
    for plan in plans:
        ecrire_banque(ROOT / "game/Content/Tile" / f"{plan['sheet_pont']}.tile",
                      plan["size_pont"], plan["entrees_pont"])
        ecrire_banque(ROOT / "game/Content/Tile" / f"{plan['sheet_rive']}.tile",
                      plan["size_rive"], plan["entrees_rive"])
    # 2) Contrôle des nouveaux objets en mémoire sur les planches à jour.
    pm2, renderer2 = charger_renderer()
    for plan in plans:
        diff = differences(rendre(renderer2, plan["doc_pont"]["Object"]), plan["cuit_pont"])
        diff_r = differences(rendre(renderer2, plan["doc_rive"]["Object"]), plan["attendu_rive"])
        print(f"{plan['amb']} : re-rendu mémoire pont {diff} px, rive {diff_r} px, "
              f"tuiles manquantes {renderer2.missing_tiles}, planches manquantes {sorted(renderer2.missing_sheets)}")
        assert diff == 0 and diff_r == 0, f"{plan['amb']} : re-rendu mémoire diffère ({diff}/{diff_r})"
    print("re-rendu mémoire des 8 planches : exact")
    # 3) Fichiers Ground.
    for plan in plans:
        for doc, stem in ((plan["doc_pont"], f"pont_reverie_{plan['amb']}"),
                          (plan["doc_rive"], f"rive_est_reverie_{plan['amb']}")):
            path = ROOT / "game/Data/Ground" / f"{stem}.rsground"
            path.write_bytes(json.dumps(doc, ensure_ascii=False).encode("utf-8"))
    # 4) Vérification finale en relisant les fichiers écrits.
    for plan in plans:
        verifier(plan)
    print("terminé : pont et rive est animés (fond + mer 12f + terrain), rive symétrique du pont")
    return 0


if __name__ == "__main__":
    sys.exit(main())
