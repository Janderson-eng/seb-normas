"""Interface web local (somente 127.0.0.1) usando apenas a biblioteca padrão."""

from __future__ import annotations

import json
import mimetypes
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from pathlib import Path

from . import catalogo
from .ckan import ClienteCKAN, ErroCKAN, resumo_conjunto
from .indice import buscar, documentos, estatisticas, ler_pagina


class Manipulador(BaseHTTPRequestHandler):
    server_version = "seb-normas"

    def log_message(self, *args):  # silencioso
        pass

    def _json(self, obj, status=200):
        corpo = json.dumps(obj, ensure_ascii=False, default=lambda o: o.__dict__).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        try:
            if url.path in ("/", "/index.html"):
                html = resources.files("seb_normas").joinpath("web/index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html)
            elif url.path == "/api/buscar":
                res, info = buscar(q.get("q", ""), int(q.get("n", 15)), q.get("orgao", ""), q.get("doc", ""),
                                   q.get("segmento", ""))
                self._json({"info": info, "resultados": res})
            elif url.path == "/api/pagina":
                self._json(ler_pagina(q["doc"], int(q["pagina"])))
            elif url.path == "/api/glossario":
                termos = catalogo.buscar_glossario(q["q"]) if q.get("q") else catalogo.glossario()
                self._json(termos)
            elif url.path == "/api/roteiros":
                self._json(catalogo.roteiros())
            elif url.path == "/api/catalogo":
                locais = {d["id"]: d for d in documentos()}
                self._json([dict(n.__dict__, indexado=n.id in locais) for n in catalogo.normas().values()])
            elif url.path == "/api/status":
                self._json(estatisticas())
            elif url.path == "/api/dados":
                cli = ClienteCKAN(q.get("portal", "aneel"))
                if q.get("conjunto"):
                    self._json(resumo_conjunto(cli.conjunto(q["conjunto"])))
                else:
                    r = cli.buscar(q.get("q", ""), int(q.get("n", 15)))
                    self._json({"total": r["count"], "conjuntos": [resumo_conjunto(c) for c in r["results"]]})
            elif url.path.startswith("/arquivo/"):
                self._arquivo(urllib.parse.unquote(url.path[len("/arquivo/"):]))
            else:
                self._json({"erro": "não encontrado"}, 404)
        except ErroCKAN as e:
            self._json({"erro": str(e)}, 502)
        except (ValueError, KeyError) as e:
            self._json({"erro": str(e)}, 400)

    def _arquivo(self, doc_id: str):
        """Serve o arquivo original de um documento indexado (para abrir o PDF na página)."""
        doc = next((d for d in documentos() if d["id"] == doc_id), None)
        if not doc or not Path(doc["caminho"]).exists():
            self._json({"erro": "arquivo não disponível"}, 404); return
        p = Path(doc["caminho"])
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(p.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(p.stat().st_size))
        self.end_headers()
        with p.open("rb") as f:
            while bloco := f.read(1 << 16):
                self.wfile.write(bloco)


def servir(porta: int = 8765, abrir: bool = False) -> None:
    srv = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    url = f"http://127.0.0.1:{porta}/"
    print(f"seb-normas: interface em {url}  (Ctrl+C para encerrar)")
    if abrir:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
