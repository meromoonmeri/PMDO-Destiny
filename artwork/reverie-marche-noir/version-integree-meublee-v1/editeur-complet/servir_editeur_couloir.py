#!/usr/bin/env python3
"""Serveur de l'éditeur couloir (port 8126) + sauvegarde de la disposition.

POST /api/disposition-couloir : reçoit le JSON d'export de l'éditeur
couloir et l'écrit dans disposition_couloir.json (à côté de ce script).
Le reste est un serveur de fichiers statiques sur ce dossier, sans cache
(même raison que l'éditeur complet : les GIF réproduits doivent être
revus immédiatement dans le navigateur)."""
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "disposition_couloir.json"
MAX_BODY = 5_000_000


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def do_GET(self):
        # la racine redirige vers l'editeur couloir (sinon index.html = Marche noir)
        if self.path.split("?")[0] in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", "/editeur_couloir.html")
            self.end_headers()
            return
        super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0].rstrip("/") != "/api/disposition-couloir":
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
        print(f"disposition couloir sauvegardee: {len(items)} objets -> {OUT}", flush=True)
        self._json(200, {"ok": True, "count": len(items)})

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8126
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"editeur couloir sur 0.0.0.0:{port} (dossier {HERE})", flush=True)
    server.serve_forever()
