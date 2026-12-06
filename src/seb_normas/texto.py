"""Normalização de texto em português e segmentação de documentos normativos em trechos."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

STOPWORDS = set(
    """
    a o as os um uma uns umas de do da dos das d em no na nos nas num numa por pelo pela pelos pelas
    para pra com sem sob sobre entre ate após apos ante e ou mas nem que se ao aos à às como qual quais
    quando onde quem cujo cuja ser é são foi era deve devem pode podem há ha seu sua seus suas
    este esta estes estas esse essa esses essas isso isto aquele aquela lhe lhes já ja não nao mais menos
    muito muita qualquer cada outro outra todo toda todos todas ser sera serão serao tem têm tem
    """.split()
)


def sem_acentos(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def normalizar(s: str) -> str:
    """Minúsculas, sem acentos, espaços simples."""
    return re.sub(r"\s+", " ", sem_acentos(s or "").lower()).strip()


def tokens(s: str) -> list[str]:
    """Tokens relevantes para busca (sem stopwords, preservando siglas e números como 8.2)."""
    brutos = re.findall(r"[\wºª]+(?:[.,]\d+)*", s or "", flags=re.UNICODE)
    return [t for t in brutos if normalizar(t) not in STOPWORDS and len(t) > 1 or t.isdigit()]


# --------------------------------------------------------------------------------------
# Segmentação
# --------------------------------------------------------------------------------------

_RE_ESTRUTURA = re.compile(
    r"^\s*((?:T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|SUBSE[ÇC][ÃA]O|ANEXO|M[ÓO]DULO)\s+[\dIVXLC]+(?:\.\d+)*\b.*)$",
    re.IGNORECASE,
)
_RE_ARTIGO = re.compile(r"^\s*(Art\.?\s*\d+(?:\.\d+)*\s*[ºo°]?(?:-[A-Z])?)", re.IGNORECASE)
_RE_ITEM = re.compile(r"^\s*(\d{1,2}(?:\.\d{1,3}){1,4})\.?\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])")

TAM_MIN = 350
TAM_MAX = 1600


@dataclass
class Trecho:
    pagina: int
    secao: str
    texto: str


_RE_SUMARIO = re.compile(r"(\.\s?){6,}\s*\d{1,4}\s*$|^\s*(\.\s?){10,}\s*$")


_LIGADURAS = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi",
                             "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"})


def limpar(texto: str) -> str:
    texto = texto.translate(_LIGADURAS)
    texto = texto.replace("­", "").replace("\x0c", "\n")
    texto = re.sub(r"(\w)-\n(\w)", r"\1\2", texto)  # hifenização de quebra de linha
    # descarta linhas de sumário ("6.1. Corte direto .......... 8"), que poluem o ranqueamento
    texto = "\n".join(l for l in texto.split("\n") if not _RE_SUMARIO.search(l))
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def _eh_titulo_estrutural(linha: str) -> bool:
    """Evita tomar frases do corpo ("Módulo 1 do PRODIST, inclusive...") por títulos.

    Título estrutural: palavra-chave em maiúsculas (CAPÍTULO, MÓDULO 8 – ...) ou linha curta
    que não termina em ponto ("Seção 8.1").
    """
    s = linha.strip()
    chave = s.split()[0] if s else ""
    if chave.isupper():
        return True
    # em caixa mista, só "Seção 8.1" ou "Seção 8.1 – Título" (sem ponto final)
    return bool(re.fullmatch(r"\S+\s+[\dIVXLC]+(?:\.\d+)*\s*(?:[–-]\s*.*)?", s)) and not s.endswith((".", ",", ";", ")"))


def _rotulo(estrutura: str, item: str) -> str:
    est = re.sub(r"\s+", " ", estrutura).strip()[:90]
    return " > ".join(p for p in (est, item) if p)


def segmentar(paginas: list[tuple[int, str]]) -> list[Trecho]:
    """Divide o texto em trechos coerentes, guardando página inicial e seção/artigo/item.

    Regras: um novo artigo ("Art. 12") ou item numerado ("8.2.3") inicia trecho quando o
    trecho atual já tem tamanho mínimo; trechos muito longos são quebrados em fim de frase.
    """
    trechos: list[Trecho] = []
    estrutura, item = "", ""
    buf: list[str] = []
    buf_pag, buf_rot = 1, ""

    def descarregar():
        nonlocal buf
        corpo = re.sub(r"\s+", " ", " ".join(buf)).strip()
        buf = []
        if len(corpo) < 20:
            return
        while len(corpo) > TAM_MAX:
            corte = corpo.rfind(". ", TAM_MIN, TAM_MAX)
            corte = corte + 1 if corte > 0 else TAM_MAX
            trechos.append(Trecho(buf_pag, buf_rot, corpo[:corte].strip()))
            corpo = corpo[corte:].strip()
        if corpo:
            trechos.append(Trecho(buf_pag, buf_rot, corpo))

    for pag, texto in paginas:
        for linha in limpar(texto).split("\n"):
            if not linha.strip():
                continue
            m_est = _RE_ESTRUTURA.match(linha) if _eh_titulo_estrutural(linha) else None
            m_art = _RE_ARTIGO.match(linha)
            m_item = _RE_ITEM.match(linha)
            novo_ponto = False
            if m_est:
                estrutura, item = linha.strip(), ""
                novo_ponto = True
            elif m_art:
                item = re.sub(r"\s+", " ", m_art.group(1)).replace("Art ", "Art. ")
                novo_ponto = True
            elif m_item:
                item = "item " + m_item.group(1)
                novo_ponto = True
            tamanho = sum(len(x) for x in buf)
            if buf and ((novo_ponto and tamanho >= TAM_MIN) or tamanho >= TAM_MAX):
                descarregar()
            if not buf:
                buf_pag, buf_rot = pag, _rotulo(estrutura, item)
            buf.append(linha)
    descarregar()
    return trechos
