#!/usr/bin/env python3
"""Serveur statique de l'éditeur complet (port 8124) + sauvegarde de la
disposition validée.

POST /api/disposition : reçoit le JSON d'export de l'éditeur (bouton
« Sauvegarder la disposition (serveur 8124) ») et l'écrit tel quel dans
disposition_validee_8124.json (à côté de ce script), pour figer la
disposition exacte vue dans le navigateur (localStorage non accessible
depuis le sandbox). Le reste est un serveur de fichiers statiques
classique sur ce dossier. Aucun secret, aucune autre écriture."""
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "disposition_validee_8124.json"
MAX_BODY = 5_000_000


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)

    def do_POST(self):
        if self.path.split("?")[0].rstrip("/") != "/api/disposition":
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
        except Exception as e:
            self._json(400, {"ok": False, "error": f"JSON illisible : {e}"})
            return
        items = payload.get("items") if isinstance(payload, dict) else None
        if not isinstance(items, list):
            self._json(400, {"ok": False, "error": "champ items[] absent"})
            return
        OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        libres = payload.get("collisions_libres") or []
        print(f"disposition sauvegardee: {len(items)} objets, {len(libres)} collisions libres -> {OUT}", flush=True)
        self._json(200, {"ok": True, "count": len(items), "collisions_libres": len(libres)})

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
