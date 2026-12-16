"""Servidor local em 127.0.0.1 — só biblioteca padrão."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import AGENTE, PORTA
from .core import caso_demo, mediar
from .web import PAGINA


def criar_servidor(porta: int = PORTA) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silêncio: nada de log com dados do caso
            pass

        def _json(self, obj, status=200):
            corpo = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def do_GET(self):
            if self.path == "/api/health":
                self._json({"ok": True, "agente": AGENTE, "porta": PORTA})
            elif self.path == "/api/demo":
                caso = caso_demo()
                self._json({"caso": caso, "resultado": mediar(caso)})
            elif self.path in ("/", "/index.html"):
                corpo = PAGINA.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)
            else:
                self._json({"erro": "rota não encontrada"}, 404)

        def do_POST(self):
            if self.path != "/api/mediar":
                self._json({"erro": "rota não encontrada"}, 404)
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                caso = json.loads(self.rfile.read(tamanho).decode("utf-8"))
                self._json(mediar(caso))
            except (ValueError, UnicodeDecodeError) as exc:
                self._json({"erro": str(exc)}, 400)

    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def servir(porta: int = PORTA) -> None:
    servidor = criar_servidor(porta)
    print(f"ARA 229 Mediação de Conflitos em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
