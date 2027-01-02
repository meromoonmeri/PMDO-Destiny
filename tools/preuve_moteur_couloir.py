#!/usr/bin/env python3
"""Preuve moteur du couloir : les maps installées == l'éditeur couloir.

Pour chaque ambiance (jour, aube, crépuscule, nuit) :
- référence ÉDITEUR : pile complète de l'éditeur couloir
  (construire_couloir._pile : base -> portail -> pièces -> teinte ->
  filtre -> lumières braseros), portail fermé puis ouvert, frame 0 ;
- rendu MOTEUR : ground installé rendu par tools/render_ground_moteur.py
  (tick 0), auquel on superpose la planche PortailCouloir_<amb>.dir
  installée (frame 0 = fermé, frame 8 = ouvert), comme le moteur
  dessine l'objet au-dessus du sol ;
- exigence : 0 pixel différent partout (tuiles seules, portail fermé,
  portail ouvert), 0 orphelin.

Sorties : /home/user/preuve_moteur_couloir.png (montage jour) et
/home/user/preuve_moteur_couloir.txt (chiffres), à côté du dépôt.
Usage :
    python3 .../couloir-integre/construire_couloir.py --install  # d'abord re-cuire
    python3 tools/preuve_moteur_couloir.py
"""
from __future__ import annotations

import importlib.util
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artwork/reverie-marche-noir/version-integree-meublee-v1"
COULOIR = ART / "couloir-integre"
ED = ART / "editeur-complet"
sys.path.insert(0, str(ROOT / "tools"))
import render_ground_moteur as rgm  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "construire_couloir", COULOIR / "construire_couloir.py")
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)

PORTAIL_IMGS = {
    "ferme": Image.open(cc.BASE_DIR / "portail_ferme_pmdo_net.png").convert("RGBA"),
    "ouvert": Image.open(cc.BASE_DIR / "portail_ouvert_pmdo_net.png").convert("RGBA"),
}


def dir_frame(amb: str, etat: str) -> Image.Image:
    """Frame installée de PortailCouloir_<amb>.dir (0 = fermé, 8 = ouvert)."""
    raw = (ROOT / f"game/Content/Object/PortailCouloir_{amb}.dir").read_bytes()
    ln, = struct.unpack_from("<q", raw, 0)
    strip = Image.open(io.BytesIO(raw[8:8 + ln])).convert("RGBA")
    idx = 0 if etat == "ferme" else 8
    return strip.crop((idx * 96, 0, idx * 96 + 96, 96))


def stats(ref: Image.Image, rendu: Image.Image) -> tuple[int, int, int]:
    r = np.asarray(ref).astype(int)
    m = np.asarray(rendu.convert("RGBA")).astype(int)
    alpha_diff = np.abs(r[:, :, 3] - m[:, :, 3]) > 0
    d = np.where(alpha_diff, 255, np.abs(r[:, :, :3] - m[:, :, :3]).max(axis=2))
    mask = r[:, :, 3] > 0
    return int(mask.sum()), int((d[mask] > 0).sum()), int(d[mask].max()) if mask.any() else 0


def main() -> int:
    catalogue = {d["id"]: d for d in
                 json.loads((ED / "catalogue.json").read_text(encoding="utf-8"))}
    pieces, _pnj, _doc = cc.charge_disposition(ED / "disposition_couloir.json", catalogue)
    base_img = Image.open(cc.BASE_DIR / "base_sans_portail_pmdo_adapt256.png").convert("RGBA")
    base_pm = cc._premult(base_img)
    x0, y0 = cc.PORTAIL_RECT

    lignes = [
        "PREUVE MOTEUR — Couloir de Rêverie : maps installées vs éditeur couloir",
        "Méthode : référence = pile éditeur complète (construire_couloir._pile,",
        "frame 0) ; rendu = ground installé via render_ground_moteur (tick 0)",
        "orphelins 0 exigés + planche PortailCouloir_<amb>.dir composite par-",
        "dessus (frame 0 fermé / frame 8 ouvert, comme le moteur dessine",
        "l'objet). Exigence : 0 pixel différent, portail fermé comme ouvert.",
        "",
    ]
    montage = None
    ok_global = True
    for amb in cc.AMBIANCES:
        sol_ref = cc._straight(cc._pile(amb, pieces, base_pm, 0))
        obj = rgm.charge(f"reverie_couloir_{amb}")
        rendu, orph = rgm.rendu(rgm.prepare(obj), 0)
        lignes.append(f"[{amb}] ground reverie_couloir_{amb} — orphelins : {orph}")
        npx, ndiff, emax = stats(sol_ref, rendu)
        lignes.append(f"  tuiles seules vs pile sol      : {ndiff} px différents "
                      f"(masque {npx}, écart max {emax})")
        ok_global &= (ndiff == 0 and orph == 0)
        refs = {}
        for etat in ("ferme", "ouvert"):
            pile = cc._straight(cc._pile(amb, pieces, base_pm, 0,
                                         cc._premult(PORTAIL_IMGS[etat])))
            refs[etat] = pile
            comp = rendu.copy()
            region = comp.crop((x0, y0, x0 + 96, y0 + 96))
            comp.paste(Image.alpha_composite(region, dir_frame(amb, etat)), (x0, y0))
            npx2, ndiff2, emax2 = stats(pile, comp)
            lignes.append(f"  + portail {etat:7s} (planche .dir) : {ndiff2} px différents "
                          f"(masque {npx2}, écart max {emax2})")
            ok_global &= (ndiff2 == 0)
            if amb == "jour" and etat == "ferme":
                montage = (pile, comp)
        lignes.append("")
    lignes.append(f"VERDICT : {'100 % — 0 pixel différent partout' if ok_global else 'ÉCARTS RESTANTS'}")

    if montage:
        ref_j, moteur_j = montage
        W, H = ref_j.size
        echelle = 2
        canvas = Image.new("RGBA", (W * 2 * echelle + 24, H * echelle + 48), (24, 24, 28, 255))
        canvas.paste(ref_j.resize((W * echelle, H * echelle), Image.NEAREST), (8, 40))
        canvas.paste(moteur_j.resize((W * echelle, H * echelle), Image.NEAREST),
                     (W * echelle + 16, 40))
        dr = ImageDraw.Draw(canvas)
        try:
            fonte = ImageFont.load_default(size=20)
        except TypeError:
            fonte = ImageFont.load_default()
        dr.text((8, 8), "Éditeur couloir (pile, portail fermé)", fill=(255, 255, 255), font=fonte)
        dr.text((W * echelle + 16, 8), "Moteur PMDO installé (tuiles + portail .dir)",
                fill=(255, 255, 255), font=fonte)
        png = Path("/home/user/preuve_moteur_couloir.png")
        canvas.save(png)
        lignes.append(f"montage -> {png} ({canvas.size})")
    txt = Path("/home/user/preuve_moteur_couloir.txt")
    txt.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    lignes.append(f"rapport -> {txt}")
    print("\n".join(lignes))
    return 0 if ok_global else 1


if __name__ == "__main__":
    sys.exit(main())
