"""Cliente mínimo para portais CKAN de dados abertos (ANEEL, ONS e outros).

API CKAN v3: https://docs.ckan.org/en/latest/api/
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import config

PORTAIS = {
    "aneel": "https://dadosabertos.aneel.gov.br",
    "ons": "https://dados.ons.org.br",
    "ccee": "https://dadosabertos.ccee.org.br",
}


class ErroCKAN(RuntimeError):
    pass


class ClienteCKAN:
    def __init__(self, portal: str, timeout: int = 60):
        self.base = PORTAIS.get(portal, portal).rstrip("/")
        self.timeout = timeout

    def _acao(self, acao: str, **params) -> dict | list:
        params = {k: v for k, v in params.items() if v not in (None, "")}
        url = f"{self.base}/api/3/action/{acao}"
        if params:
            url += "?" + urllib.parse.urlencode(
                {k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in params.items()}
            )
        req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                corpo = r.read()
        except urllib.error.HTTPError as e:
            raise ErroCKAN(f"{acao}: HTTP {e.code} em {self.base}") from e
        except urllib.error.URLError as e:
            raise ErroCKAN(f"{acao}: falha de rede ({e.reason})") from e
        try:
            dados = json.loads(corpo)
        except json.JSONDecodeError as e:
            raise ErroCKAN(f"{acao}: resposta não é JSON (portal pode estar bloqueando o acesso)") from e
        if not dados.get("success"):
            raise ErroCKAN(f"{acao}: {dados.get('error')}")
        return dados["result"]

    # ---- catálogo ----
    def listar(self) -> list[str]:
        return self._acao("package_list")

    def buscar(self, q: str, linhas: int = 10) -> dict:
        return self._acao("package_search", q=q, rows=linhas)

    def conjunto(self, nome: str) -> dict:
        return self._acao("package_show", id=nome)

    # ---- dados tabulares (DataStore) ----
    def consultar(self, recurso: str, q: str = "", filtros: dict | None = None, limite: int = 20,
                  offset: int = 0, ordenar: str = "") -> dict:
        return self._acao("datastore_search", resource_id=recurso, q=q, filters=filtros or None,
                          limit=limite, offset=offset, sort=ordenar)

    def sql(self, consulta: str) -> dict:
        return self._acao("datastore_search_sql", sql=consulta)

    def baixar_recurso(self, recurso: str, destino_dir: Path | None = None) -> Path:
        info = self._acao("resource_show", id=recurso)
        url = info["url"]
        destino_dir = destino_dir or (config.dir_acervo() / "dados")
        destino_dir.mkdir(parents=True, exist_ok=True)
        nome = urllib.parse.unquote(url.rsplit("/", 1)[-1]) or recurso
        destino = destino_dir / nome
        req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
        with urllib.request.urlopen(req, timeout=self.timeout * 5) as r, destino.open("wb") as f:
            while bloco := r.read(1 << 20):
                f.write(bloco)
        return destino


def resumo_conjunto(c: dict) -> dict:
    return {
        "nome": c.get("name"),
        "titulo": c.get("title"),
        "organizacao": (c.get("organization") or {}).get("title"),
        "atualizado": c.get("metadata_modified"),
        "descricao": (c.get("notes") or "").strip()[:500],
        "recursos": [
            {"id": r.get("id"), "nome": r.get("name"), "formato": r.get("format"),
             "consultavel": bool(r.get("datastore_active")), "url": r.get("url")}
            for r in c.get("resources", [])
        ],
    }
