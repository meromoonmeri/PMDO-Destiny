#!/usr/bin/env python3
"""Ajoute une lumière pixelisée et des ombres de contact aux braseros du marché.

Retouche uniquement les 20 frames Crépuscule/Nuit; les fichiers natifs restent
à 672x448 et le runtime PMDO est régénéré en tuiles 8x8 à partir des APNG.
Une sauvegarde des deux sources et des deux ressources runtime est créée avant
la première écriture. Les collisions, entités et passages ne sont pas touchés.
"""
from __future__ import annotations
import copy, hashlib, importlib.util, json, shutil, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'artwork/reverie-marche-noir/runtime-map-source'
GROUND = ROOT / 'game/Data/Ground/reverie_marche_noir.rsground'
ATLAS = ROOT / 'game/Content/Tile/Destiny_reverie_marche_noir.tile'
BACKUP = ROOT / 'backups/marche-noir-braseros-integration-before'
PREVIEW = ROOT / 'art/previews/marche-noir-braseros-integres.png'

spec = importlib.util.spec_from_file_location('marche_installer', ROOT / 'tools/install_marche_noir_4_ambiances.py')
installer = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = installer
assert spec.loader is not None
spec.loader.exec_module(installer)

# Centre X, fin des pieds latéraux et du pied central, empreinte à protéger.
# Ces coordonnées viennent du dessin natif des trépieds : les pieds latéraux
# s'arrêtent quelques pixels avant le montant central.
BRAZIERS = (
    (260, 251, 269, 171, 177, (236, 124, 284, 180)),
    (414, 405, 423, 171, 177, (390, 124, 438, 180)),
    (266, 255, 276, 336, 342, (242, 294, 290, 345)),
    (412, 401, 422, 336, 342, (388, 294, 436, 345)),
)


def overlay_light(im: Image.Image, cx: int, foot_y: int, sprite_box: tuple[int, int, int, int]) -> Image.Image:
    """Lueur chaude en aplats de 4 px, sans flou ni filtre bilinéaire."""
    overlay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    x0, y0, x1, y1 = sprite_box
    # Le halo se concentre au niveau du sol et s'éteint par paliers carrés.
    gx0 = ((cx - 36) // 4) * 4
    gy0 = ((foot_y - 16) // 4) * 4
    gx1 = cx + 36
    gy1 = foot_y + 17
    for y in range(gy0, gy1, 4):
        for x in range(gx0, gx1, 4):
            mx, my = x + 2, y + 2
            nx = abs(mx - cx) / 36.0
            ny = abs(my - (foot_y - 1)) / 23.0
            r = nx * nx + ny * ny
            if r >= 1.0 or (x < x1 and x + 4 > x0 and y < y1 and y + 4 > y0):
                continue
            # Trois anneaux discrets, volontairement légers pour garder la nuit.
            alpha = 27 if r < 0.20 else 20 if r < 0.48 else 13 if r < 0.76 else 7
            draw.rectangle((x, y, x + 3, y + 3), fill=(226, 145, 61, alpha))
    return Image.alpha_composite(im, overlay)


def stone_footing(im: Image.Image, original: Image.Image, cx: int, left_x: int,
                  right_x: int, side_y: int, center_y: int) -> Image.Image:
    """Petit socle rocheux sous le trépied, avec le métal remis au premier plan."""
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Ombre de pose étroite sous le bloc, puis une dalle irrégulière à facettes.
    d.polygon([(cx - 10, center_y + 2), (cx - 7, center_y + 1),
               (cx + 8, center_y + 1), (cx + 11, center_y + 3),
               (cx + 7, center_y + 5), (cx - 8, center_y + 5)],
              fill=(20, 14, 7, 82))
    d.polygon([(cx - 13, center_y - 6), (cx - 10, center_y - 8),
               (cx + 9, center_y - 8), (cx + 13, center_y - 5),
               (cx + 12, center_y + 1), (cx + 8, center_y + 3),
               (cx - 9, center_y + 3), (cx - 13, center_y + 1)],
              fill=(31, 28, 19, 255))
    d.polygon([(cx - 12, center_y - 2), (cx + 12, center_y - 2),
               (cx + 12, center_y + 1), (cx + 8, center_y + 3),
               (cx - 9, center_y + 3), (cx - 13, center_y + 1)],
              fill=(48, 43, 29, 255))
    d.polygon([(cx - 11, center_y - 6), (cx - 9, center_y - 7),
               (cx + 8, center_y - 7), (cx + 11, center_y - 5),
               (cx + 10, center_y - 1), (cx + 7, center_y),
               (cx - 8, center_y), (cx - 11, center_y - 2)],
              fill=(64, 57, 38, 255))
    # Facettes granuleuses en petits clusters, dans la gamme des roches voisines.
    d.polygon([(cx - 8, center_y - 6), (cx - 4, center_y - 7),
               (cx - 2, center_y - 5), (cx - 6, center_y - 4)],
              fill=(79, 69, 46, 255))
    d.rectangle((cx + 2, center_y - 6, cx + 6, center_y - 5), fill=(75, 66, 43, 255))
    d.rectangle((cx - 5, center_y - 2, cx - 2, center_y - 1), fill=(55, 49, 33, 255))
    d.rectangle((cx + 5, center_y - 2, cx + 8, center_y - 1), fill=(58, 52, 35, 255))
    result = Image.alpha_composite(im, layer)

    # Le ground est aplati; on remet au-dessus du socle les pixels du métal
    # qui appartiennent aux trois pattes. Les pixels chauds du sol ne passent
    # pas ce petit masque gris, ce qui évite tout halo ou découpage artificiel.
    mask = Image.new('L', im.size, 0)
    md = ImageDraw.Draw(mask)
    md.rectangle((cx - 3, side_y - 2, cx + 3, center_y + 1), fill=255)
    md.rectangle((left_x - 4, side_y - 5, left_x + 4, side_y + 1), fill=255)
    md.rectangle((right_x - 4, side_y - 5, right_x + 4, side_y + 1), fill=255)
    src = original.convert('RGBA').load()
    mpx = mask.load()
    for y in range(max(0, side_y - 5), min(im.height, center_y + 2)):
        for x in range(max(0, cx - 16), min(im.width, cx + 17)):
            r, g, b, a = src[x, y]
            if mpx[x, y] and a and max(r, g, b) < 135 and max(r, g, b) - min(r, g, b) <= 42:
                mpx[x, y] = 255
            else:
                mpx[x, y] = 0
    result.paste(original.convert('RGBA'), (0, 0), mask)
    return result


def contact_shadow(im: Image.Image, cx: int, left_x: int, right_x: int,
                   side_y: int, center_y: int) -> Image.Image:
    """Occlusion très courte sous chaque patte, sans ombre détachée."""
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Halcyon ancre ses braseros sur un vrai dessus de dalle. Ici le sol est
    # irrégulier : trois touches d'occlusion suivent précisément les trois
    # terminaisons du trépied, et non une ellipse flottante en dessous.
    d.rectangle((left_x - 1, side_y + 1, left_x + 1, side_y + 1), fill=(29, 19, 10, 100))
    d.rectangle((cx - 1, center_y + 1, cx + 1, center_y + 2), fill=(25, 16, 8, 118))
    d.rectangle((right_x - 1, side_y + 1, right_x + 1, side_y + 1), fill=(29, 19, 10, 100))
    return Image.alpha_composite(im, layer)


def soften_flame_highlights(im: Image.Image, cx: int, top: int, bottom: int) -> None:
    """Réduit légèrement les hautes lumières rouge/jaune sans changer leur forme."""
    px = im.load()
    for y in range(top, bottom):
        for x in range(cx - 19, cx + 20):
            r, g, b, a = px[x, y]
            if a and r > 150 and g > 35 and b < 100 and r > g * 0.80:
                px[x, y] = (round(r * 0.94), round(g * 0.94), round(b * 0.92), a)


def refine_frame(source: Image.Image) -> Image.Image:
    original = source.convert('RGBA').copy()
    im = original.copy()
    for cx, _left_x, _right_x, _side_y, center_y, box in BRAZIERS:
        im = overlay_light(im, cx, center_y, box)
    # Comme au Ledian Dojo : le trépied repose sur un support de pierre, pas
    # sur une ombre isolée. On remet ses pixels métal au-dessus de la dalle.
    for cx, left_x, right_x, side_y, center_y, _ in BRAZIERS:
        im = stone_footing(im, original, cx, left_x, right_x, side_y, center_y)
    # Les marques courtes de contact restent juste sous chaque pied.
    for cx, left_x, right_x, side_y, center_y, _ in BRAZIERS:
        im = contact_shadow(im, cx, left_x, right_x, side_y, center_y)
    for cx, _left_x, _right_x, _side_y, center_y, _ in BRAZIERS:
        top = 122 if center_y < 200 else 292
        bottom = 157 if center_y < 200 else 328
        soften_flame_highlights(im, cx, top, bottom)
    return im


def refine_apng(path: Path) -> None:
    src = Image.open(path)
    if src.size != (672, 448) or src.n_frames != 20:
        raise RuntimeError(f'{path.name}: APNG inattendue {src.size}/{src.n_frames}')
    durations = []
    frames = []
    for i in range(src.n_frames):
        src.seek(i)
        durations.append(src.info.get('duration', 50))
        frames.append(refine_frame(src.convert('RGBA').copy()))
    frames[0].save(path, format='PNG', save_all=True, append_images=frames[1:],
                   duration=durations, loop=src.info.get('loop', 0),
                   disposal=0, blend=0, optimize=False)


def install_runtime() -> tuple[int, dict]:
    doc = json.loads(GROUND.read_text(encoding='utf-8-sig'))
    obj = doc['Object']
    if [layer['Name'] for layer in obj.get('Layers', [])] != [
        '00 Jour — eau animée', '01 Aube — eau animée',
        '02 Crépuscule — eau et braseros animés', '03 Nuit — eau et braseros animés',
    ]:
        raise RuntimeError('Les quatre calques runtime attendus ne sont pas présents')
    original_entities = copy.deepcopy(obj.get('Entities'))
    original_obstacles = copy.deepcopy(obj.get('obstacles'))
    atlas_entries = installer.read_atlas(ATLAS)
    used = {(x, y) for x, y, _ in atlas_entries}
    # Réutilise les PNG de tuiles déjà présents avant d'ajouter quoi que ce soit.
    # png_for_tile produit le même codage canonique que l'installateur initial.
    existing_by_png = {payload: (x, y) for x, y, payload in atlas_entries}
    next_y = max(y for _, y, _ in atlas_entries) + 1
    tile_locs: dict[bytes, tuple[int, int]] = {}
    added: list[tuple[int, int, bytes]] = []

    def get_loc(tile: bytes) -> tuple[int, int]:
        nonlocal next_y
        loc = tile_locs.get(tile)
        if loc is not None:
            return loc
        payload = installer.png_for_tile(tile)
        loc = existing_by_png.get(payload)
        if loc is not None:
            tile_locs[tile] = loc
            return loc
        index = len(added)
        loc = (index % 64, next_y + index // 64)
        if loc in used:
            raise RuntimeError(f'Coordonnée d’atlas déjà utilisée : {loc}')
        used.add(loc)
        added.append((loc[0], loc[1], payload))
        tile_locs[tile] = loc
        return loc

    names = {
        'jour': '00 Jour — eau animée',
        'aube': '01 Aube — eau animée',
        'crepuscule': '02 Crépuscule — eau et braseros animés',
        'nuit': '03 Nuit — eau et braseros animés',
    }
    layers = []
    for mood, title, cadence in installer.MOODS:
        frames = installer.apng_frames(SOURCE / f'{mood}.png')
        layer = installer.make_layer(names[mood], frames, cadence, get_loc)
        layer['Layer'] = len(layers)
        layer['Visible'] = mood == 'jour'
        layers.append(layer)
    obj['Layers'] = layers
    if obj.get('Entities') != original_entities or obj.get('obstacles') != original_obstacles:
        raise AssertionError('Les données gameplay ne doivent pas changer')

    atlas_tmp = ATLAS.with_suffix('.tile.tmp')
    ground_tmp = GROUND.with_suffix('.rsground.tmp')
    installer.write_atlas(atlas_tmp, atlas_entries + added)
    ground_tmp.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')), encoding='utf-8-sig')
    atlas_tmp.replace(ATLAS)
    ground_tmp.replace(GROUND)
    return len(added), {'Entities': original_entities, 'obstacles': original_obstacles}


def main() -> None:
    for path in (SOURCE / 'crepuscule.png', SOURCE / 'nuit.png', GROUND, ATLAS):
        if not path.is_file():
            raise FileNotFoundError(path)
    if BACKUP.exists():
        raise RuntimeError(f'Sauvegarde déjà présente; arrêt sans modification : {BACKUP}')
    if len(json.loads(GROUND.read_text(encoding='utf-8-sig'))['Object']['Layers']) != 4:
        raise RuntimeError('Le ground runtime doit déjà contenir ses quatre ambiances')

    BACKUP.mkdir(parents=True)
    for path in (SOURCE / 'crepuscule.png', SOURCE / 'nuit.png', GROUND, ATLAS):
        target = BACKUP / path.name
        shutil.copy2(path, target)

    before_entities = json.loads(GROUND.read_text(encoding='utf-8-sig'))['Object']['Entities']
    before_obstacles = json.loads(GROUND.read_text(encoding='utf-8-sig'))['Object']['obstacles']
    try:
        refine_apng(SOURCE / 'crepuscule.png')
        refine_apng(SOURCE / 'nuit.png')
        added, preserved = install_runtime()
        assert preserved['Entities'] == before_entities
        assert preserved['obstacles'] == before_obstacles
        # Aperçu fixe : frame 0 de nuit sur fond neutre, en taille native.
        im = Image.open(SOURCE / 'nuit.png')
        im.seek(0)
        im.convert('RGBA').save(PREVIEW)
    except Exception:
        for name in ('crepuscule.png', 'nuit.png'):
            shutil.copy2(BACKUP / name, SOURCE / name)
        shutil.copy2(BACKUP / GROUND.name, GROUND)
        shutil.copy2(BACKUP / ATLAS.name, ATLAS)
        raise

    print('Braseros retouchés : 4 empreintes, Crépuscule et Nuit, 20 frames chacune.')
    print(f'Tuiles d’atlas ajoutées : {added}; collisions et entités préservées.')
    print(f'Aperçu : {PREVIEW}')
    print(f'Sauvegarde : {BACKUP}')

if __name__ == '__main__':
    main()
