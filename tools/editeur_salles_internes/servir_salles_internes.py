#!/usr/bin/env python3
"""Serveur de l'éditeur des salles internes de Destiny (port 8127).

Même manière que l'éditeur du Marché noir (8124) et celui du couloir
(8126), généralisé aux salles intérieures issues des maps Kingambit
synchronisées dans tools/editeur_maps_destiny/maps_kingambit.json
(guilde Destiny, maisons Réverie, Café Spinda, dojos, maison d'équipe).

- GET  /                       : l'éditeur (index.html)
- GET  /api/salles             : les salles internes + métadonnées (grille,
                                 natives px = grille x 8 (cellule PMDO de 8 px), calques, entités)
- GET  /api/catalogue          : le catalogue du Marché noir (4580 pièces, dont les 135 ombres de l'immobilier guilde Destiny),
                                 servi avec les src réécrits vers
                                 /assets-editeur/... (même stock d'images,
                                 aucun doublon copié)
- GET  /thumbs/<stem>.png      : vignette de la map (tools/editeur_maps_destiny)
- GET  /renders/<stem>.png     : rendu pleine résolution optionnel, si un
                                 fichier renders/<stem>.png est déposé ici
- GET  /assets-editeur/<...>   : assets du catalogue (dossier editeur-complet)
- GET  /api/plan?stem=...      : plan sauvegardé de la salle, s'il existe
- POST /api/disposition-salle  : {stem, payload} -> plans/<stem>.json
                                 + plans/<stem>.placements.lua (table Lua
                                 des placements, prête pour les scripts de
                                 la salle). Aucun .rsground n'est modifié :
                                 le plan JSON reste la source de vérité,
                                 comme pour le Marché noir.

Lancement : python3 servir_salles_internes.py [port]   (8127 par défaut)
"""
import json
import re
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlparse, parse_qs

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MAPS_DIR = REPO / "tools" / "editeur_maps_destiny"
MAPS_JSON = MAPS_DIR / "maps_kingambit.json"
THUMBS = MAPS_DIR / "thumbs"
RENDERS = HERE / "renders"
PLANS = HERE / "plans"
CAT_ROOT = (REPO / "artwork" / "reverie-marche-noir" / "version-integree-meublee-v1"
            / "editeur-complet")
CATALOGUE_JSON = CAT_ROOT / "catalogue.json"
MAX_BODY = 8_000_000

STEM_RE = re.compile(r"^[\wà-ÿ-]+$", re.UNICODE)


def _est_interne(stem: str):
    """(groupe, bool) — les salles déjà éditées ailleurs (Marché noir 8124,
    couloir Réverie 8126) et les extérieurs sont exclus."""
    s = stem.lower()
    if s.startswith("guilde_destiny_"):
        return "Guilde Destiny", True
    if s in ("guild_heros_room", "guild_storage_room"):
        return "Guilde — rooms natives", True
    if s.startswith("reverie_") and (s.endswith("_home") or s in (
            "reverie_inn", "reverie_post_office", "reverie_hutte_aquatique")):
        return "Réverie — maisons & services", True
    if "spinda" in s:
        return "Café Spinda", True
    if s.startswith("dojo_") or s == "ledian_dojo":
        return "Dojos", True
    if s == "maison_equipe_falaise":
        return "Maison d'équipe", True
    return None, False


def _salles():
    data = json.loads(MAPS_JSON.read_text(encoding="utf-8-sig"))
    out = []
    for m in data:
        stem = m.get("stem") or ""
        groupe, interne = _est_interne(stem)
        if not interne:
            continue
        grille = m.get("grille") or {}
        gx, gy = int(grille.get("x") or 0), int(grille.get("y") or 0)
        plan = PLANS / f"{stem}.json"
        rendu = RENDERS / f"{stem}.png"
        out.append({
            "stem": stem,
            "groupe": groupe,
            "fichier": m.get("fichier"),
            "chemin": m.get("chemin"),
            "asset_name": m.get("asset_name"),
            "taille_octets": m.get("taille_octets"),
            "grille": {"x": gx, "y": gy} if gx and gy else None,
            "native": {"largeur": gx * 8, "hauteur": gy * 8} if gx and gy else None,
            "layers": m.get("layers") or [],
            "nb_mapchars": m.get("nb_mapchars") or 0,
            "nb_groundobjects": m.get("nb_groundobjects") or 0,
            "vignette": f"/thumbs/{quote(stem)}.png" if (THUMBS / f"{stem}.png").is_file() else None,
            "fond_rendu": f"/renders/{quote(stem)}.png" if rendu.is_file() else None,
            "plan_existe": plan.is_file(),
            "plan_mtime": plan.stat().st_mtime if plan.is_file() else None,
        })
    ordre = ["Guilde Destiny", "Guilde — rooms natives",
             "Réverie — maisons & services", "Café Spinda", "Dojos",
             "Maison d'équipe"]
    out.sort(key=lambda s: (ordre.index(s["groupe"]) if s["groupe"] in ordre else 99,
                            s["stem"]))
    return out


_SALLES_CONNUES = None


def _connues():
    global _SALLES_CONNUES
    if _SALLES_CONNUES is None:
        _SALLES_CONNUES = {s["stem"]: s for s in _salles()}
    return _SALLES_CONNUES


_CAT_CACHE = {"mtime": None, "data": None}


def _catalogue():
    """Catalogue du Marché noir, src réécrits vers /assets-editeur/."""
    mtime = CATALOGUE_JSON.stat().st_mtime
    if _CAT_CACHE["data"] is None or _CAT_CACHE["mtime"] != mtime:
        cat = json.loads(CATALOGUE_JSON.read_text(encoding="utf-8"))

        def rw(v):
            if isinstance(v, str) and v.startswith("assets/"):
                return "/assets-editeur/" + v[len("assets/"):]
            return v

        for e in cat:
            if "src" in e:
                e["src"] = rw(e["src"])
            if "pose" in e:
                e["pose"] = rw(e["pose"])
            for d in (e.get("dirs") or {}).values():
                if "src" in d:
                    d["src"] = rw(d["src"])
        _CAT_CACHE.update(mtime=mtime, data=cat)
    return _CAT_CACHE["data"]


def _lua_escape(s) -> str:
    return str(s).replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")


def _generer_lua(stem, payload) -> str:
    salle = payload.get("salle") or {}
    grille = salle.get("grille") or {}
    lignes = [
        "-- Placements de la salle %s — générés par l'éditeur des salles" % stem,
        "-- internes (port 8127) le %s." % datetime.now().isoformat(timespec="seconds"),
        "-- Source : plans/%s.json (le .rsground n'est pas modifié par l'éditeur)." % stem,
        "-- Grille : %sx%s cases (native %sx%s px)." % (
            grille.get("x"), grille.get("y"),
            (salle.get("native") or {}).get("largeur"),
            (salle.get("native") or {}).get("hauteur")),
        "return {",
        "  items = {",
    ]
    for it in payload.get("items") or []:
        col = it.get("collision")
        col_s = "nil"
        if isinstance(col, dict) and col:
            col_s = "{x=%s, y=%s, largeur=%s, hauteur=%s}" % (
                col.get("x"), col.get("y"), col.get("largeur"), col.get("hauteur"))
        lignes.append(
            "    {id='%s', nom='%s', type='%s', x=%s, y=%s, centre_x=%s, centre_y=%s,"
            " largeur=%s, hauteur=%s, direction=%s, flip=%s, layer='%s',"
            " entite='%s', collision=%s}," % (
                _lua_escape(it.get("id", "")), _lua_escape(it.get("nom", "")),
                _lua_escape(it.get("type", "")), it.get("x"), it.get("y"),
                it.get("centre_x"), it.get("centre_y"), it.get("largeur"),
                it.get("hauteur"),
                it.get("direction") if it.get("direction") is not None else "nil",
                "true" if it.get("retourne") else "false",
                _lua_escape(it.get("layer") or "objet"),
                _lua_escape(it.get("entite") or ""), col_s))
    lignes.append("  },")
    lignes.append("  collisions_libres = {")
    for c in payload.get("collisions_libres") or []:
        lignes.append("    {x=%s, y=%s, largeur=%s, hauteur=%s}," % (
            c.get("x"), c.get("y"), c.get("largeur"), c.get("hauteur")))
    lignes.append("  },")
    lignes.append("  murs_peints = {%s}," % ", ".join(
        "'%s'" % _lua_escape(m) for m in (payload.get("murs_peints") or [])))
    lignes.append("}")
    return "\n".join(lignes) + "\n"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def _json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _fichier(self, chemin: Path, ctype="application/octet-stream"):
        if not chemin.is_file():
            self.send_error(404)
            return
        body = chemin.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        path = unquote(u.path)
        if path in ("/", "/index.html"):
            self._fichier(HERE / "index.html", "text/html; charset=utf-8")
        elif path == "/api/salles":
            salles = _salles()
            self._json(200, {"ok": True, "salles": salles, "nb": len(salles)})
        elif path == "/api/catalogue":
            self._json(200, {"ok": True, "catalogue": _catalogue()})
        elif path == "/api/plan":
            stem = (parse_qs(u.query).get("stem") or [""])[0]
            if stem not in _connues():
                self._json(404, {"ok": False, "error": "salle inconnue"})
                return
            plan = PLANS / f"{stem}.json"
            if not plan.is_file():
                self._json(404, {"ok": False, "error": "aucun plan sauvegardé"})
                return
            try:
                self._json(200, {"ok": True, "plan": json.loads(
                    plan.read_text(encoding="utf-8"))})
            except Exception as e:
                self._json(500, {"ok": False, "error": f"plan illisible : {e}"})
        elif path.startswith("/thumbs/") and path.endswith(".png"):
            stem = path[len("/thumbs/"):-len(".png")]
            if STEM_RE.match(stem):
                self._fichier(THUMBS / f"{stem}.png", "image/png")
            else:
                self.send_error(404)
        elif path.startswith("/renders/") and path.endswith(".png"):
            stem = path[len("/renders/"):-len(".png")]
            if STEM_RE.match(stem):
                self._fichier(RENDERS / f"{stem}.png", "image/png")
            else:
                self.send_error(404)
        elif path.startswith("/assets-editeur/"):
            rel = path[len("/assets-editeur/"):]
            cible = (CAT_ROOT / "assets" / rel).resolve()
            racine = (CAT_ROOT / "assets").resolve()
            if cible.is_file() and str(cible).startswith(str(racine)):
                ctype = ("image/gif" if cible.suffix.lower() == ".gif"
                         else "image/png")
                self._fichier(cible, ctype)
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def do_POST(self):
        if urlparse(self.path).path.rstrip("/") != "/api/disposition-salle":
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
            payload_req = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception as e:
            self._json(400, {"ok": False, "error": f"JSON illisible : {e}"})
            return
        stem = payload_req.get("stem") if isinstance(payload_req, dict) else None
        payload = payload_req.get("payload") if isinstance(payload_req, dict) else None
        if stem not in _connues() or not isinstance(payload, dict):
            self._json(400, {"ok": False, "error": "stem/payload invalide"})
            return
        items = payload.get("items")
        if not isinstance(items, list):
            self._json(400, {"ok": False, "error": "champ items[] absent"})
            return
        PLANS.mkdir(parents=True, exist_ok=True)
        payload["salle_stem"] = stem
        payload["date_sauvegarde"] = datetime.now().isoformat(timespec="seconds")
        (PLANS / f"{stem}.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        (PLANS / f"{stem}.placements.lua").write_text(
            _generer_lua(stem, payload), encoding="utf-8")
        # NB : _salles() est relu à chaque GET /api/salles (plan_existe frais) ;
        # surtout ne pas retirer le stem du cache de validation ici.
        print("plan salle sauvegarde : %s (%d objets, %d collisions libres, "
              "%d murs) -> %s" % (stem, len(items),
                                  len(payload.get("collisions_libres") or []),
                                  len(payload.get("murs_peints") or []),
                                  PLANS / f"{stem}.json"), flush=True)
        self._json(200, {"ok": True, "stem": stem, "count": len(items),
                         "collisions_libres": len(payload.get("collisions_libres") or []),
                         "murs_peints": len(payload.get("murs_peints") or [])})


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8127
    PLANS.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Éditeur des salles internes sur 0.0.0.0:{port} "
          f"({len(_salles())} salles, dossier {HERE})", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
