"""Leitura do catálogo curado (normas, glossário, roteiros e fontes de dados)."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from . import config
from .texto import normalizar


@dataclass
class Norma:
    id: str
    titulo: str
    orgao: str
    tipo: str
    grupo: str
    segmentos: list[str] = field(default_factory=list)
    temas: list[str] = field(default_factory=list)
    ato: str = ""
    versao: str = ""
    vigencia: str = ""
    pagina: str = ""
    historico: str = ""
    url: str = ""
    verificar: bool = False
    notas: str = ""

    @property
    def arquivo_oficial(self) -> str:
        """Nome do arquivo na URL oficial (útil para reconhecer downloads manuais)."""
        return self.url.rsplit("/", 1)[-1] if self.url else ""


def _ler_yaml(nome: str) -> Any:
    caminho: Path = config.dir_catalogo() / nome
    with caminho.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


ARQUIVOS_NORMAS = ("normas.yaml", "ons_procedimentos_rede.yaml")


@lru_cache(maxsize=1)
def normas() -> dict[str, Norma]:
    dados: dict = {}
    for nome in ARQUIVOS_NORMAS:
        if (config.dir_catalogo() / nome).exists():
            dados.update(_ler_yaml(nome))
    saida: dict[str, Norma] = {}
    campos = Norma.__dataclass_fields__
    for grupo, itens in dados.items():
        for item in itens or []:
            kw = {k: v for k, v in item.items() if k in campos}
            kw["versao"] = str(kw.get("versao", ""))
            n = Norma(grupo=grupo, **kw)
            if n.id in saida:
                raise ValueError(f"id duplicado no catálogo: {n.id}")
            saida[n.id] = n
    return saida


@lru_cache(maxsize=1)
def glossario() -> list[dict]:
    return _ler_yaml("glossario.yaml")["termos"]


@lru_cache(maxsize=1)
def roteiros() -> list[dict]:
    return _ler_yaml("roteiros.yaml")["roteiros"]


@lru_cache(maxsize=1)
def sinonimos() -> list[dict]:
    """Grupos de expressões equivalentes (catalogo/sinonimos.yaml)."""
    if not (config.dir_catalogo() / "sinonimos.yaml").exists():
        return []
    grupos = _ler_yaml("sinonimos.yaml")["grupos"]
    origem = os.environ.get("SEB_SINONIMOS_ORIGEM")  # usado na avaliação: ex. "dominio"
    return [g for g in grupos if not origem or g.get("origem") == origem]


@lru_cache(maxsize=1)
def fontes() -> dict:
    return _ler_yaml("fontes_dados.yaml")


def filtrar_normas(texto: str = "", orgao: str = "", segmento: str = "", tema: str = "") -> list[Norma]:
    alvo = normalizar(texto)
    res = []
    for n in normas().values():
        if orgao and n.orgao.lower() != orgao.lower():
            continue
        if segmento and segmento not in n.segmentos:
            continue
        if tema and not any(tema in t for t in n.temas):
            continue
        if alvo:
            palheiro = normalizar(" ".join([n.id, n.titulo, n.ato, " ".join(n.temas)]))
            if not all(p in palheiro for p in alvo.split()):
                continue
        res.append(n)
    return res


def buscar_glossario(termo: str) -> list[dict]:
    """Busca por sigla exata (prioridade) ou por trecho do nome/definição."""
    alvo = normalizar(termo)
    padrao = re.compile(r"\b" + re.escape(alvo) + r"\b")  # palavra inteira: "erac" não casa "operacao"
    exatos, parciais = [], []
    for t in glossario():
        if t.get("sigla") and normalizar(t["sigla"]) == alvo:
            exatos.append(t)
        elif padrao.search(normalizar(t["nome"])) or padrao.search(normalizar(t["definicao"])):
            parciais.append(t)
    return exatos + parciais


def expansoes_glossario(tokens: list[str]) -> dict[str, list[str]]:
    """Para cada token que é sigla do glossário, devolve as expressões de busca associadas."""
    mapa: dict[str, list[str]] = {}
    por_sigla: dict[str, list[str]] = {}
    for t in glossario():  # uma sigla pode ter mais de um significado (ex.: SEP)
        if t.get("sigla"):
            por_sigla.setdefault(normalizar(t["sigla"]), []).extend(t.get("busca", []))
    for tok in tokens:
        alts = por_sigla.get(normalizar(tok))
        if alts:
            mapa[tok] = list(dict.fromkeys(b for b in alts if normalizar(b) != normalizar(tok)))
    return mapa
