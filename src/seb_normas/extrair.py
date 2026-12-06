"""Extração de texto de PDF, HTML e texto simples, página a página."""

from __future__ import annotations

import html as html_lib
import logging
import re
from html.parser import HTMLParser
from pathlib import Path

logging.getLogger("pypdf").setLevel(logging.ERROR)

EXTENSOES = {".pdf", ".htm", ".html", ".txt", ".md"}


def extrair(caminho: Path) -> list[tuple[int, str]]:
    """Devolve [(numero_pagina, texto)]. HTML e TXT viram páginas lógicas de ~6000 caracteres."""
    ext = caminho.suffix.lower()
    if ext == ".pdf":
        return _pdf(caminho)
    if ext in {".htm", ".html"}:
        return _paginar(_html(caminho))
    if ext in {".txt", ".md"}:
        return _paginar(_ler_texto(caminho))
    raise ValueError(f"formato não suportado: {caminho.name}")


def _pdf(caminho: Path) -> list[tuple[int, str]]:
    """Usa PyMuPDF quando instalado (extração mais fiel: o pypdf perde a ligadura "ti" em
    alguns PDFs, como o da REN 1.000/2021); senão, recorre ao pypdf."""
    try:
        import pymupdf
    except ImportError:
        return _pdf_pypdf(caminho)
    with pymupdf.open(str(caminho)) as doc:
        return [(i, pag.get_text()) for i, pag in enumerate(doc, start=1)]


def _pdf_pypdf(caminho: Path) -> list[tuple[int, str]]:
    from pypdf import PdfReader

    leitor = PdfReader(str(caminho))
    paginas = []
    for i, pag in enumerate(leitor.pages, start=1):
        try:
            txt = pag.extract_text() or ""
        except Exception:  # página corrompida não derruba o documento inteiro
            txt = ""
        paginas.append((i, txt))
    return paginas


def _ler_texto(caminho: Path) -> str:
    dados = caminho.read_bytes()
    for cod in ("utf-8", "cp1252", "latin-1"):
        try:
            return dados.decode(cod)
        except UnicodeDecodeError:
            continue
    return dados.decode("utf-8", errors="replace")


class _HTMLTexto(HTMLParser):
    BLOCOS = {"p", "div", "br", "tr", "li", "h1", "h2", "h3", "h4", "h5", "h6", "table", "section", "article"}
    IGNORAR = {"script", "style", "head", "noscript"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.partes: list[str] = []
        self._ignorando = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.IGNORAR:
            self._ignorando += 1
        elif tag in self.BLOCOS:
            self.partes.append("\n")

    def handle_endtag(self, tag):
        if tag in self.IGNORAR and self._ignorando:
            self._ignorando -= 1
        elif tag in self.BLOCOS:
            self.partes.append("\n")

    def handle_data(self, data):
        if not self._ignorando:
            self.partes.append(data)


def _html(caminho: Path) -> str:
    bruto = caminho.read_bytes()
    m = re.search(rb'charset=["\']?([\w-]+)', bruto[:4000], re.IGNORECASE)
    cod = m.group(1).decode() if m else "utf-8"
    try:
        texto = bruto.decode(cod)
    except (LookupError, UnicodeDecodeError):
        texto = bruto.decode("cp1252", errors="replace")
    p = _HTMLTexto()
    p.feed(texto)
    saida = html_lib.unescape("".join(p.partes))
    saida = re.sub(r"[ \t\xa0]+", " ", saida)
    return re.sub(r"\n\s*\n+", "\n", saida)


def _paginar(texto: str, tamanho: int = 6000) -> list[tuple[int, str]]:
    paginas, atual, n = [], [], 0
    for linha in texto.split("\n"):
        atual.append(linha)
        n += len(linha) + 1
        if n >= tamanho:
            paginas.append((len(paginas) + 1, "\n".join(atual)))
            atual, n = [], 0
    if atual:
        paginas.append((len(paginas) + 1, "\n".join(atual)))
    return paginas
