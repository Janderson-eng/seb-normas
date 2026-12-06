"""Download dos documentos do catálogo, com manifesto de integridade (SHA-256).

Alguns repositórios oficiais (GitLab e biblioteca da ANEEL, por exemplo) usam proteção
anti-robô. A ferramenta NÃO tenta contornar essas proteções: quando o download automático
é recusado, ela informa a URL para o usuário baixar pelo navegador e salvar em `acervo/manual/`.
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from . import config
from .catalogo import Norma, normas


@dataclass
class ResultadoDownload:
    id: str
    status: str  # ok | bloqueado | erro | sem-url | existente
    caminho: str = ""
    sha256: str = ""
    mensagem: str = ""
    url: str = ""
    data: str = ""


def _extensao(url: str, content_type: str) -> str:
    ct = content_type.lower()
    if "pdf" in ct or url.lower().endswith(".pdf"):
        return ".pdf"
    if "html" in ct or url.lower().endswith((".htm", ".html")):
        return ".html"
    return ".bin"


def _parece_bloqueio(corpo: bytes, esperado_pdf: bool) -> bool:
    inicio = corpo[:3000].lower()
    if esperado_pdf and not corpo.startswith(b"%PDF"):
        return True
    return b"cloudflare" in inicio and b"blocked" in inicio or b"acesso bloqueado" in inicio


def caminho_manifesto() -> Path:
    return config.dir_acervo() / "manifesto.json"


def ler_manifesto() -> dict:
    p = caminho_manifesto()
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {}


def _gravar_manifesto(m: dict) -> None:
    p = caminho_manifesto()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")


def baixar_norma(n: Norma, forcar: bool = False, timeout: int = 60) -> ResultadoDownload:
    agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if not n.url:
        return ResultadoDownload(n.id, "sem-url", mensagem=f"consulte {n.pagina}", data=agora)
    destino_dir = config.dir_originais()
    destino_dir.mkdir(parents=True, exist_ok=True)
    existentes = list(destino_dir.glob(f"{n.id}.*"))
    if existentes and not forcar:
        return ResultadoDownload(n.id, "existente", caminho=str(existentes[0]), url=n.url, data=agora)

    req = urllib.request.Request(n.url, headers={"User-Agent": config.USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            corpo = r.read()
            ctype = r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        status = "bloqueado" if e.code in (401, 403, 429) else "erro"
        return ResultadoDownload(n.id, status, url=n.url, data=agora, mensagem=f"HTTP {e.code}")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return ResultadoDownload(n.id, "erro", url=n.url, data=agora, mensagem=str(e))

    esperado_pdf = n.url.lower().endswith(".pdf")
    if _parece_bloqueio(corpo, esperado_pdf):
        return ResultadoDownload(n.id, "bloqueado", url=n.url, data=agora,
                                 mensagem="resposta não é o documento (proteção anti-robô)")
    destino = destino_dir / f"{n.id}{_extensao(n.url, ctype)}"
    destino.write_bytes(corpo)
    return ResultadoDownload(n.id, "ok", caminho=str(destino), sha256=hashlib.sha256(corpo).hexdigest(),
                             url=n.url, data=agora)


def baixar(ids: list[str] | None = None, grupo: str = "", forcar: bool = False, pausa: float = 1.0):
    """Baixa os documentos selecionados; gera e atualiza o manifesto. Rende os resultados."""
    cat = normas()
    alvo = [cat[i] for i in ids] if ids else [n for n in cat.values() if not grupo or n.grupo == grupo]
    manifesto = ler_manifesto()
    for n in alvo:
        res = baixar_norma(n, forcar=forcar)
        if res.status in ("ok", "bloqueado", "erro"):
            anterior = manifesto.get(n.id, {})
            if res.status != "ok" and anterior.get("status") == "ok":
                pass  # mantém registro do último download bem-sucedido
            else:
                manifesto[n.id] = asdict(res)
            _gravar_manifesto(manifesto)
            time.sleep(pausa)  # educação com os servidores públicos
        yield res
