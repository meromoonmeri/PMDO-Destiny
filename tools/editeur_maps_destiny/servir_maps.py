#!/usr/bin/env python3
"""Serveur de l'éditeur de sélection des maps de Destiny.

- GET  /              : page de sélection (index.html)
- GET  /api/maps      : liste des maps installées (game/Data/Ground) + sélection enregistrée
- GET  /thumbs/<stem>.png
- POST /api/selection {maps:[stems]} : enregistre les maps désignées pour retrait
  dans selection_a_retirer.json (à côté de ce script). Aucune suppression n'est
  effectuée par ce serveur : la sélection est relue ensuite pour appliquer le retrait.
"""
import argparse
import json
import os
from urllib.parse import unquote
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GROUND = Path(os.environ.get("MAPS_GROUND_DIR", HERE / "maps_kingambit" if (HERE / "maps_kingambit").is_dir() else ROOT / "game" / "Data" / "Ground"))
THUMBS = HERE / "thumbs"
SELECTION = HERE / "selection_a_retirer.json"
STEM_RE = re.compile(r"^[\w-]+$")


def info_map(path: Path) -> dict:
    stem = path.stem
    info = {
        "stem": stem,
        "fichier": path.name,
        "chemin": str(path.relative_to(ROOT)),
        "taille_octets": path.stat().st_size,
        "vignette": f"/thumbs/{stem}.png" if (THUMBS / f"{stem}.png").is_file() else None,
        "asset_name": None,
        "layers": [],
        "grille": None,
        "nb_mapchars": 0,
        "nb_groundobjects": 0,
    }
    try:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
        obj = doc.get("Object") or {}
        info["asset_name"] = obj.get("AssetName")
        info["layers"] = [l.get("Name") for l in obj.get("Layers") or []]
        obst = obj.get("obstacles") or []
        if obst and isinstance(obst[0], list):
            info["grille"] = {"x": len(obst), "y": len(obst[0])}
        for ent in obj.get("Entities") or []:
            info["nb_mapchars"] += len(ent.get("MapChars") or [])
            info["nb_groundobjects"] += len(ent.get("GroundObjects") or [])
    except Exception as exc:
        info["erreur"] = str(exc)
    return info


def scan() -> list[dict]:
    pre = HERE / "maps_kingambit.json"
    if pre.is_file():
        try:
            return json.loads(pre.read_text(encoding="utf-8"))
        except Exception:
            pass
    return [info_map(p) for p in sorted(GROUND.rglob("*.rsground"))]


def selection_enregistree() -> dict | None:
    if SELECTION.is_file():
        try:
            return json.loads(SELECTION.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = unquote(self.path.split("?")[0])
        if path in ("/", "/index.html"):
            body = (HERE / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/maps":
            self._json(200, {"maps": scan(), "selection": selection_enregistree()})
        elif path.startswith("/thumbs/") and path.endswith(".png"):
            stem = path[len("/thumbs/"):-len(".png")]
            f = THUMBS / f"{stem}.png"
            if STEM_RE.match(stem) and f.is_file():
                body = f.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path.split("?")[0] != "/api/selection":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        except Exception:
            self._json(400, {"ok": False, "erreur": "JSON invalide"})
            return
        connues = {m["stem"] for m in scan()}
        demandees = [s for s in (payload.get("maps") or []) if isinstance(s, str) and s in connues]
        doc = {"date": datetime.now().isoformat(timespec="seconds"), "maps": demandees}
        SELECTION.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        self._json(200, {"ok": True, "nb": len(demandees), "selection": doc})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8130)
    args = ap.parse_args()
    srv = ThreadingHTTPServer(("0.0.0.0", args.port), Handler)
    print(f"Éditeur des maps Destiny sur http://0.0.0.0:{args.port}/ ({len(scan())} maps)", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
