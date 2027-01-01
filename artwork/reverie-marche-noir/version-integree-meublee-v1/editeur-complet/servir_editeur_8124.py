#!/usr/bin/env python3
"""Serveur statique de l'éditeur complet (port 8124) + sauvegarde de la
disposition validée + recuit PNJ + ajout de Pokémon PMDO au catalogue.

POST /api/disposition : reçoit le JSON d'export de l'éditeur (bouton
« Sauvegarder la disposition (serveur 8124) »), l'écrit dans
disposition_validee_8124.json, puis lance le recuit moteur des PNJ
(appliquer_pnj_marche.py : directions des MapChars + marche_pnj_data.lua).

GET /api/pokemon_fichiers : liste les espèces présentes dans
assets/pokemon/ (fichiers <espece>_<anim>_<dir>.gif et pose <espece>.png).

POST /api/plan_nuits {nuits, connexions} : sauvegarde le plan nocturne
custom édité dans l'aperçu (plan_nuits_perso.json), puis régénère les
données du jeu (tools/generer_dialogues_pnj.py). GET /api/plan_nuits :
relit ce fichier pour l'éditeur.

POST /api/pokemon_ajouter {espece, nom, anim} : crée l'entrée catalogue
d'une espèce PMDO dont les sprites sont déposés dans assets/pokemon/
(catalogue.json + CATALOG inline de index.html, sauvegardes horodatées,
variantes d'ambiance produites). Aucun secret, aucune écriture ailleurs.
"""
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import appliquer_pnj_marche  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "disposition_validee_8124.json"
PERSO = HERE / "plan_nuits_perso.json"
REPO = HERE.parents[3]
GEN = REPO / "tools" / "generer_dialogues_pnj.py"
CATJ = HERE / "catalogue.json"
INDEX = HERE / "index.html"
POKE_DIR = HERE / "assets" / "pokemon"
MAX_BODY = 5_000_000
AMB_GAINS = {
    "jour": (1.05, 1.02, 0.98),
    "aube": (1.07, 0.89, 0.96),
    "crepuscule": (1.10, 0.85, 0.69),
    "nuit": (0.52, 0.62, 0.94),
}
SPRITE_RE = re.compile(r"^([a-z0-9]+)_([a-z]+)_(\d+)\.(gif|png)$")
ESPECE_RE = re.compile(r"^[a-z0-9_]+$")


def _amb_variant(src_rel, amb, gains):
    from PIL import Image
    rel = src_rel[len("assets/"):] if src_rel.startswith("assets/") else src_rel
    src = HERE / src_rel
    dst = HERE / "assets" / "amb" / amb / rel
    if dst.exists() or not src.exists():
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    gr, gg, gb = gains
    frames, durs = [], []
    with Image.open(src) as im:
        for fr in range(getattr(im, "n_frames", 1)):
            im.seek(fr)
            f = im.convert("RGBA")
            r, g, b, a = f.split()
            frames.append(Image.merge("RGBA", (
                r.point(lambda v: min(255, int(v * gr))),
                g.point(lambda v: min(255, int(v * gg))),
                b.point(lambda v: min(255, int(v * gb))), a)))
            durs.append(im.info.get("duration", 100))
        loop = im.info.get("loop", 0)
    frames[0].save(dst, save_all=True, append_images=frames[1:],
                   duration=durs, loop=loop, disposal=2)


def _scan_pokemon():
    especes = {}
    if POKE_DIR.exists():
        for f in sorted(POKE_DIR.iterdir()):
            m = SPRITE_RE.match(f.name)
            if m:
                esp, anim, dnum = m.group(1), m.group(2), int(m.group(3))
                especes.setdefault(esp, {"espece": esp, "anims": {}, "pose": False})
                especes[esp]["anims"].setdefault(anim, []).append(dnum)
            elif f.suffix.lower() == ".png" and re.match(r"^[a-z0-9]+\.png$", f.name):
                esp = f.stem
                especes.setdefault(esp, {"espece": esp, "anims": {}, "pose": False})
                especes[esp]["pose"] = True
    out = []
    for esp in sorted(especes):
        e = especes[esp]
        e["anims"] = {a: sorted(ds) for a, ds in sorted(e["anims"].items())}
        out.append(e)
    return out


def _ajouter_pokemon(espece, nom, anim):
    from PIL import Image
    espece = (espece or "").strip().lower()
    anim = (anim or "idle").strip().lower() or "idle"
    if not ESPECE_RE.match(espece) or not ESPECE_RE.match(anim):
        return 400, {"ok": False, "error": "espèce/animation invalide (a-z, 0-9, _)"}
    files = {}
    for f in sorted(POKE_DIR.glob(f"{espece}_{anim}_*.*")):
        m = re.match(r"^.+_\d+\.(gif|png)$", f.name)
        if m:
            dnum = int(f.stem.rsplit("_", 1)[1])
            files[dnum] = f
    if not files:
        return 400, {"ok": False, "error":
                     f"aucun sprite {espece}_{anim}_<dir>.gif/png dans assets/pokemon/"}
    dirs = {}
    for dnum in sorted(files):
        with Image.open(files[dnum]) as im:
            w, h = im.size
        dirs[str(dnum)] = {"src": f"assets/pokemon/{files[dnum].name}", "w": w, "h": h}
    entry = {
        "id": f"pokemon_{espece}",
        "name": nom or espece,
        "section": "Pokémon PMDO — ajoutés par l'utilisateur",
        "src": dirs[sorted(dirs, key=int)[0]]["src"],
        "w": dirs["0"]["w"] if "0" in dirs else dirs[sorted(dirs, key=int)[0]]["w"],
        "h": dirs["0"]["h"] if "0" in dirs else dirs[sorted(dirs, key=int)[0]]["h"],
        "type": "pokemon",
        "espece": espece,
        "anim": anim if len(dirs) > 1 else anim,
        "dirs": dirs,
    }
    pose = POKE_DIR / f"{espece}.png"
    if pose.exists():
        with Image.open(pose) as im:
            pw, ph = im.size
        entry["pose"] = f"assets/pokemon/{espece}.png"
        entry["posew"], entry["poseh"] = pw, ph

    cat = json.loads(CATJ.read_text(encoding="utf-8"))
    if any(e.get("id") == entry["id"] for e in cat):
        return 409, {"ok": False, "error": f"entrée {entry['id']} déjà au catalogue"}
    h = INDEX.read_text(encoding="utf-8")
    lines = h.split("\n")
    li = next((i for i, ln in enumerate(lines)
               if ln.lstrip().startswith("const CATALOG = [")), None)
    if li is None:
        return 500, {"ok": False, "error": "CATALOG inline introuvable dans index.html"}
    m = re.match(r"^(.*const CATALOG = )(\[.*\]);\s*$", lines[li])
    if not m:
        return 500, {"ok": False, "error": "ligne CATALOG inattendue"}
    inline = json.loads(m.group(2))
    if any(e.get("id") == entry["id"] for e in inline):
        return 409, {"ok": False, "error": f"entrée {entry['id']} déjà dans la page"}

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(CATJ, HERE / f"catalogue.json.avant-ajout-{espece}-{ts}.bak")
    shutil.copy2(INDEX, HERE / f"index.html.avant-ajout-{espece}-{ts}.bak")
    cat.append(entry)
    CATJ.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
    inline.append(entry)
    lines[li] = (m.group(1) + json.dumps(inline, ensure_ascii=False,
                                         separators=(",", ":")) + ";")
    INDEX.write_text("\n".join(lines), encoding="utf-8")
    for dv in dirs.values():
        for amb, gains in AMB_GAINS.items():
            _amb_variant(dv["src"], amb, gains)
    return 200, {"ok": True, "entry": entry}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)

    def end_headers(self):
        # Les assets livrés datent de 1980 (zip d'origine) : sans en-tête de
        # cache, le navigateur les garde en cache heuristique pendant des
        # années et ne revoit jamais les versions réproduites (GIF de
        # brasero corrigés invisibles). On interdit le cache pour l'aperçu.
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?")[0].rstrip("/") == "/api/plan_nuits":
            if PERSO.exists():
                try:
                    self._json(200, {"ok": True, "plan": json.loads(PERSO.read_text(encoding="utf-8"))})
                except Exception as e:
                    self._json(200, {"ok": False, "error": f"perso illisible: {e}"})
            else:
                self._json(200, {"ok": False, "error": "aucun plan custom sauvegarde"})
            return
        if self.path.split("?")[0].rstrip("/") == "/api/pokemon_fichiers":
            self._json(200, {"ok": True, "especes": _scan_pokemon()})
            return
        super().do_GET()

    def do_POST(self):
        path = self.path.split("?")[0].rstrip("/")
        if path not in ("/api/disposition", "/api/pokemon_ajouter", "/api/plan_nuits"):
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            self._json(400, {"ok": False, "error": f"taille invalide ({length})"})
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self._json(400, {"ok": False, "error": "JSON illisible"})
            return
        if path == "/api/pokemon_ajouter":
            code, obj = _ajouter_pokemon(payload.get("espece"), payload.get("nom"),
                                         payload.get("anim"))
            print(f"ajout pokemon PMDO: {payload.get('espece')} -> HTTP {code}", flush=True)
            self._json(code, obj)
            return
        if path == "/api/plan_nuits":
            if not isinstance(payload, dict) or not isinstance(payload.get("nuits"), dict):
                self._json(400, {"ok": False, "error": "champ nuits{} absent"})
                return
            PERSO.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
            rep = {"ok": True, "regen": False}
            try:
                r = subprocess.run([sys.executable, str(GEN)], cwd=str(REPO),
                                   capture_output=True, text=True, timeout=300)
                rep["regen"] = (r.returncode == 0)
                rep["log"] = (r.stdout or "")[-400:]
                if r.returncode != 0:
                    rep["erreur_regen"] = (r.stderr or "")[-400:]
            except Exception as e:
                rep["erreur_regen"] = f"{type(e).__name__}: {e}"
            print(f"plan nuits perso sauvegarde, regen={rep['regen']} -> {PERSO}", flush=True)
            self._json(200, rep)
            return
        items = payload.get("items") if isinstance(payload, dict) else None
        if not isinstance(items, list):
            self._json(400, {"ok": False, "error": "champ items[] absent"})
            return
        OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        libres = payload.get("collisions_libres") or []
        murs = payload.get("murs_peints") or []
        rep = {"ok": True, "count": len(items),
               "collisions_libres": len(libres), "murs_peints": len(murs)}
        try:
            res = appliquer_pnj_marche.recuire(payload)
            rep["pnj"] = True
            rep["pnj_associes"] = res.get("associes")
            rep["pnj_crees"] = res.get("crees")
        except Exception as e:  # la disposition reste sauvegardée
            rep["pnj"] = False
            rep["pnj_erreur"] = f"{type(e).__name__}: {e}"
            print(f"recuit PNJ en échec: {e}", flush=True)
        print(f"disposition sauvegardee: {len(items)} objets, {len(libres)} collisions libres, "
              f"pnj={rep['pnj']} -> {OUT}", flush=True)
        self._json(200, rep)

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8124
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"editeur complet sur 0.0.0.0:{port} (dossier {HERE})", flush=True)
    server.serve_forever()
