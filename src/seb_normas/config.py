"""Caminhos do repositório e configurações gerais."""

from __future__ import annotations

import os
from pathlib import Path

USER_AGENT = "seb-normas/0.1 (ferramenta aberta de consulta regulatoria)"


def raiz() -> Path:
    """Raiz do repositório.

    Usa a variável SEB_HOME se definida; senão sobe a partir deste arquivo
    até achar a pasta `catalogo/`; por fim usa o diretório atual.
    """
    env = os.environ.get("SEB_HOME")
    if env:
        return Path(env).resolve()
    aqui = Path(__file__).resolve()
    for p in [*aqui.parents, Path.cwd()]:
        if (p / "catalogo" / "normas.yaml").exists():
            return p
    return Path.cwd()


def dir_catalogo() -> Path:
    return raiz() / "catalogo"


def dir_acervo() -> Path:
    return raiz() / "acervo"


def dir_originais() -> Path:
    """Arquivos baixados automaticamente (um por id do catálogo)."""
    return dir_acervo() / "originais"


def dir_manual() -> Path:
    """Arquivos baixados pelo usuário via navegador (nomeados pelo id ou pelo nome oficial)."""
    return dir_acervo() / "manual"


def dir_internos() -> Path:
    """Documentos internos da empresa (normas técnicas, instruções de operação)."""
    return dir_acervo() / "internos"


def caminho_indice() -> Path:
    return Path(os.environ.get("SEB_INDICE", dir_acervo() / "indice.sqlite"))
