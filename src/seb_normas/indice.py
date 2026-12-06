"""Índice de texto completo (SQLite FTS5 + BM25) sobre o acervo de normas.

Decisões de projeto:
- SQLite já vem com o Python: o acervo inteiro é um único arquivo portátil, sem servidor.
- Tokenizador `unicode61 remove_diacritics 2`: "interrupção" casa com "interrupcao".
- Radicalização leve do português na consulta (prefixos), sem dependências externas.
- Expansão de siglas pelo glossário curado (DEC -> "duração equivalente").
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from . import config
from .catalogo import Norma, expansoes_glossario, normas, sinonimos
from .extrair import EXTENSOES, extrair
from .texto import normalizar, segmentar, sem_acentos, tokens

ESQUEMA = """
CREATE TABLE IF NOT EXISTS documentos (
    id TEXT PRIMARY KEY,
    titulo TEXT NOT NULL,
    orgao TEXT,
    tipo TEXT,
    segmentos TEXT,
    origem TEXT,          -- catalogo | interno
    caminho TEXT,
    sha256 TEXT,
    versao TEXT,
    ato TEXT,
    url TEXT,
    pagina_oficial TEXT,
    verificar INTEGER DEFAULT 0,
    paginas INTEGER,
    n_trechos INTEGER,
    indexado_em TEXT
);
CREATE VIRTUAL TABLE IF NOT EXISTS trechos USING fts5(
    titulo, secao, texto,
    doc_id UNINDEXED, pagina UNINDEXED,
    tokenize = 'unicode61 remove_diacritics 2'
);
"""

PESOS_BM25 = (2.0, 3.0, 1.0)  # titulo, secao, texto
VERSAO_ESQUEMA = 2


def conectar(caminho: Path | None = None) -> sqlite3.Connection:
    caminho = caminho or config.caminho_indice()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(caminho)
    con.row_factory = sqlite3.Row
    if con.execute("PRAGMA user_version").fetchone()[0] != VERSAO_ESQUEMA:
        # índice é derivado do acervo: em mudança de esquema, recria (rode `seb indexar`)
        con.executescript("DROP TABLE IF EXISTS documentos; DROP TABLE IF EXISTS trechos;")
        con.execute(f"PRAGMA user_version = {VERSAO_ESQUEMA}")
    con.executescript(ESQUEMA)
    return con


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


# --------------------------------------------------------------------------------------
# Indexação
# --------------------------------------------------------------------------------------

def indexar_arquivo(con: sqlite3.Connection, caminho: Path, meta: dict, forcar: bool = False) -> dict:
    """Indexa um arquivo. `meta` precisa de id e titulo; demais campos opcionais."""
    sha = _sha256(caminho)
    atual = con.execute("SELECT sha256 FROM documentos WHERE id=?", (meta["id"],)).fetchone()
    if atual and atual["sha256"] == sha and not forcar:
        return {"id": meta["id"], "status": "inalterado"}
    paginas = extrair(caminho)
    trechos = segmentar(paginas)
    chars = sum(len(t) for _, t in paginas)
    with con:
        con.execute("DELETE FROM trechos WHERE doc_id=?", (meta["id"],))
        con.executemany(
            "INSERT INTO trechos(titulo, secao, texto, doc_id, pagina) VALUES (?,?,?,?,?)",
            [(meta["titulo"], t.secao, t.texto, meta["id"], t.pagina) for t in trechos],
        )
        con.execute(
            """INSERT OR REPLACE INTO documentos
               (id, titulo, orgao, tipo, segmentos, origem, caminho, sha256, versao, ato, url,
                pagina_oficial, verificar, paginas, n_trechos, indexado_em)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                meta["id"], meta["titulo"], meta.get("orgao", ""), meta.get("tipo", ""),
                ",".join(meta.get("segmentos", [])), meta.get("origem", "catalogo"), str(caminho), sha,
                meta.get("versao", ""), meta.get("ato", ""), meta.get("url", ""), meta.get("pagina", ""),
                int(bool(meta.get("verificar"))), len(paginas), len(trechos),
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
            ),
        )
    aviso = " (pouco texto extraído: PDF digitalizado? use OCR)" if chars < 100 * max(1, len(paginas)) else ""
    return {"id": meta["id"], "status": "indexado", "paginas": len(paginas), "trechos": len(trechos), "aviso": aviso}


def _meta_norma(n: Norma) -> dict:
    return {
        "id": n.id, "titulo": n.titulo, "orgao": n.orgao, "tipo": n.tipo, "segmentos": n.segmentos,
        "versao": n.versao, "ato": n.ato, "url": n.url, "pagina": n.pagina, "verificar": n.verificar,
        "origem": "catalogo",
    }


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", normalizar(s)).strip("-")[:60]


def localizar_arquivos_catalogo() -> dict[str, Path]:
    """Associa arquivos de acervo/originais e acervo/manual aos ids do catálogo.

    Em acervo/manual o arquivo pode ter o nome do id (prodist-m8.pdf) ou o nome oficial
    (aren20251137_Prodist_modulo_8_v14.pdf).
    """
    cat = normas()
    por_nome_oficial = {n.arquivo_oficial.lower(): n.id for n in cat.values() if n.arquivo_oficial}
    achados: dict[str, Path] = {}
    for pasta in (config.dir_originais(), config.dir_manual()):  # manual tem precedência
        if not pasta.exists():
            continue
        for p in pasta.iterdir():
            if p.suffix.lower() not in EXTENSOES:
                continue
            doc_id = p.stem if p.stem in cat else por_nome_oficial.get(p.name.lower())
            if doc_id:
                achados[doc_id] = p
    return achados


def indexar_tudo(forcar: bool = False):
    """Indexa catálogo (originais + manual) e documentos internos. Rende um resultado por arquivo."""
    with closing(conectar()) as con:
        cat = normas()
        for doc_id, caminho in sorted(localizar_arquivos_catalogo().items()):
            try:
                yield indexar_arquivo(con, caminho, _meta_norma(cat[doc_id]), forcar)
            except Exception as e:  # um arquivo ruim não interrompe o lote
                yield {"id": doc_id, "status": "erro", "aviso": str(e)}
        internos = config.dir_internos()
        if internos.exists():
            for p in sorted(internos.rglob("*")):
                if p.is_file() and p.suffix.lower() in EXTENSOES and not p.name.upper().startswith("LEIA-ME"):
                    meta = {"id": "int-" + _slug(p.stem), "titulo": p.stem.replace("_", " "),
                            "orgao": "Interno", "tipo": "documento-interno", "origem": "interno"}
                    try:
                        yield indexar_arquivo(con, p, meta, forcar)
                    except Exception as e:
                        yield {"id": meta["id"], "status": "erro", "aviso": str(e)}


def importar(caminho: Path, doc_id: str = "", titulo: str = "", orgao: str = "Interno") -> dict:
    """Indexa um arquivo avulso (ex.: norma técnica interna) sem copiá-lo."""
    cat = normas()
    with closing(conectar()) as con:
        if doc_id in cat:
            return indexar_arquivo(con, caminho, _meta_norma(cat[doc_id]), forcar=True)
        meta = {"id": doc_id or "int-" + _slug(caminho.stem), "titulo": titulo or caminho.stem,
                "orgao": orgao, "tipo": "documento-interno", "origem": "interno"}
        return indexar_arquivo(con, caminho, meta, forcar=True)


# --------------------------------------------------------------------------------------
# Busca
# --------------------------------------------------------------------------------------

_SUFIXOS = [  # (sufixo, substituição) aplicados ao token normalizado (sem acentos)
    ("coes", "c"), ("cao", "c"), ("soes", "s"), ("sao", "s"), ("oes", ""), ("aes", ""), ("ao", ""),
    ("mente", ""), ("idades", "idad"), ("idade", "idad"), ("ais", "a"), ("eis", "e"),
    ("es", ""), ("s", ""),
]


def radical(tok: str) -> str:
    """Radicalização leve do português (suficiente para plural/gênero/-ção)."""
    t = normalizar(tok)
    if len(t) <= 4 or t.isdigit():
        return t
    for suf, sub in _SUFIXOS:
        if t.endswith(suf) and len(t) - len(suf) + len(sub) >= 4:
            t = t[: len(t) - len(suf)] + sub
            break
    if len(t) > 5 and t[-1] in "aoe":
        t = t[:-1]
    return t


def _termo_fts(tok: str, radicalizar: bool = True) -> str:
    if re.fullmatch(r"\d+(?:[.,]\d+)+", tok):  # 8.2.1 -> frase "8 2 1"
        return '"' + " ".join(re.split(r"[.,]", tok)) + '"'
    eh_sigla = tok.isupper() and len(tok) <= 6
    if eh_sigla or tok.isdigit():
        return f'"{normalizar(tok)}"'
    if not radicalizar:
        return f'"{normalizar(tok)}"'
    r = radical(tok)
    return f'"{r}"*' if len(r) >= 4 else f'"{r}"'


def _norm_mesmo_tamanho(texto: str) -> str:
    """Minúsculas sem acento preservando o comprimento (para mapear posições ao original)."""
    saida = []
    for c in texto:
        n = sem_acentos(c).lower()
        saida.append(n if len(n) == 1 else c)
    return "".join(saida)


def _termo_sinonimo(termo: str, radicalizar: bool) -> str:
    """Expressão FTS5 de um termo de sinônimo: frase para várias palavras; radical se seguro."""
    palavras = normalizar(termo).split()
    if len(palavras) > 1:
        # NEAR com radicais: aceita plural/gênero e palavras de ligação ("linha de transmissão")
        uteis = tokens(termo)
        if len(uteis) > 1:
            partes = [_termo_sinonimo(u, radicalizar) for u in uteis]
            partes = [p if not p.startswith("(") else f'"{normalizar(u)}"' for p, u in zip(partes, uteis)]
            return f"NEAR({' '.join(partes)}, {len(palavras)})"
        termo = uteis[0] if uteis else termo
    if termo.isupper():
        return f'"{normalizar(termo)}"'
    r = radical(termo) if radicalizar else normalizar(termo)
    if radicalizar and len(r) >= 5:
        return f'"{r}"*'
    base = normalizar(termo)  # palavra curta: prefixo seria ambíguo ("rele" -> "relevante")
    return f'("{base}" OR "{base}s")'


def extrair_sinonimos(consulta: str, radicalizar: bool = True) -> tuple[str, list[str]]:
    """Encontra expressões do catálogo de sinônimos na consulta.

    Devolve a consulta sem os trechos reconhecidos e a lista de grupos FTS5 (um por trecho).
    Expressões mais longas têm prioridade ("interrupção programada" antes de "interrupção").
    """
    grupos = sinonimos()
    if not grupos:
        return consulta, []
    # mão única: só os termos do usuário disparam a expansão para os termos da norma
    termos = sorted(((t, g) for g in grupos for t in g.get("usuario", [])), key=lambda x: -len(x[0]))
    original, norm = list(consulta), _norm_mesmo_tamanho(consulta)
    achados: dict[int, list[str]] = {}  # id do grupo -> termos do usuário encontrados
    grupo_por_id: dict[int, dict] = {}
    for termo, grupo in termos:
        if termo.isupper():  # sigla: só casa em maiúsculas
            alvo_txt, padrao = "".join(original), r"(?<!\w)" + re.escape(termo) + r"(?!\w)"
        else:
            alvo_txt, padrao = norm, r"(?<!\w)" + re.escape(_norm_mesmo_tamanho(termo)) + r"(?!\w)"
        m = re.search(padrao, alvo_txt)
        if not m:
            continue
        for k in range(m.start(), m.end()):
            original[k] = " "
        norm = norm[: m.start()] + " " * (m.end() - m.start()) + norm[m.end():]
        achados.setdefault(id(grupo), []).append(termo)  # vários termos do mesmo grupo: um OU só
        grupo_por_id[id(grupo)] = grupo
    expressoes = []
    for gid, usados in achados.items():
        alts = dict.fromkeys(_termo_sinonimo(t, radicalizar) for t in [*usados, *grupo_por_id[gid].get("norma", [])])
        expressoes.append("(" + " OR ".join(alts) + ")")
    return "".join(original), expressoes


def montar_consulta(consulta: str, modo: str = "e", expandir: bool = True, radicalizar: bool = True,
                    usar_sinonimos: bool = True) -> str:
    """Converte a consulta do usuário em expressão FTS5.

    - Frases entre aspas são mantidas como frase.
    - Expressões do catálogo de sinônimos viram grupos OU ("blecaute" -> recomposição...).
    - Siglas do glossário são expandidas: DEC -> ("dec" OR "duracao equivalente").
    - modo "e" exige todos os termos; modo "ou" aceita qualquer um.
    """
    frases = re.findall(r'"([^"]+)"', consulta)
    resto = re.sub(r'"[^"]+"', " ", consulta)
    grupos_sin: list[str] = []
    if usar_sinonimos:
        resto, grupos_sin = extrair_sinonimos(resto, radicalizar)
    toks = tokens(resto)
    exp = expansoes_glossario(toks) if expandir else {}
    partes = list(grupos_sin)
    for tok in toks:
        termo = _termo_fts(tok, radicalizar)
        if exp.get(tok):
            alts = [termo] + [f'"{normalizar(e)}"' for e in exp[tok]]
            partes.append("(" + " OR ".join(alts) + ")")
        else:
            partes.append(termo)
    partes += [f'"{normalizar(f)}"' for f in frases]
    return (" AND " if modo == "e" else " OR ").join(partes)


@dataclass
class Resultado:
    doc_id: str
    titulo: str
    orgao: str
    secao: str
    pagina: int
    trecho: str
    score: float
    verificar: bool
    caminho: str
    url: str


def buscar(consulta: str, limite: int = 10, orgao: str = "", doc: str = "", segmento: str = "",
           modo: str = "auto", bruto: bool = False, caminho_indice: Path | None = None,
           estrategia: str = "completa") -> tuple[list[Resultado], dict]:
    """Busca ranqueada (BM25). Em modo "auto", tenta E e, se vazio, recorre a OU.

    estrategia: "simples" = termos literais (linha de base); "lexica" = radicalização +
    expansão de siglas; "completa" = lexica + catálogo de sinônimos do setor (padrão).
    """
    avancada = estrategia in ("lexica", "completa")
    opc = {"expandir": avancada, "radicalizar": avancada, "usar_sinonimos": estrategia == "completa"}
    inicio = time.perf_counter()
    with closing(conectar(caminho_indice)) as con:
        tentativas = [consulta] if bruto else (
            [montar_consulta(consulta, "e", **opc), montar_consulta(consulta, "ou", **opc)] if modo == "auto"
            else [montar_consulta(consulta, modo, **opc)]
        )
        filtros, params = [], []
        if orgao:
            filtros.append("lower(d.orgao)=lower(?)"); params.append(orgao)
        if doc:
            filtros.append("(d.id=? OR d.id LIKE ?)"); params += [doc, doc + "%"]
        if segmento:
            filtros.append("d.segmentos LIKE ?"); params.append(f"%{segmento}%")
        where_extra = (" AND " + " AND ".join(filtros)) if filtros else ""
        sql = f"""
            SELECT trechos.doc_id, d.titulo, d.orgao, trechos.secao, trechos.pagina, d.verificar, d.caminho, d.url,
                   snippet(trechos, 2, '«', '»', ' … ', 40) AS trecho,
                   bm25(trechos, {PESOS_BM25[0]}, {PESOS_BM25[1]}, {PESOS_BM25[2]}) AS score
            FROM trechos JOIN documentos d ON d.id = trechos.doc_id
            WHERE trechos MATCH ? {where_extra}
            ORDER BY score LIMIT ?"""
        usadas, linhas, vistos = [], [], set()
        for expr in tentativas:
            if not expr.strip() or len(linhas) >= limite:
                continue
            try:
                novas = con.execute(sql, [expr, *params, limite]).fetchall()
            except sqlite3.OperationalError as e:
                raise ValueError(f"consulta inválida para o índice: {expr!r} ({e})") from e
            # resultados com todos os termos (E) vêm primeiro; se forem poucos, completa com OU
            for r in novas:
                chave = (r["doc_id"], r["pagina"], r["secao"], r["trecho"])
                if chave not in vistos and len(linhas) < limite:
                    vistos.add(chave)
                    linhas.append(r)
            if novas:
                usadas.append(expr)
        usada = " ⟶ ".join(usadas) if usadas else (tentativas[0] if tentativas else "")
    res = [Resultado(r["doc_id"], r["titulo"], r["orgao"], r["secao"], int(r["pagina"]),
                     r["trecho"], round(-r["score"], 3), bool(r["verificar"]), r["caminho"], r["url"])
           for r in linhas]
    info = {"expressao": usada, "ms": round((time.perf_counter() - inicio) * 1000, 1)}
    return res, info


def ler_pagina(doc_id: str, pagina: int) -> list[dict]:
    with closing(conectar()) as con:
        rows = con.execute(
            "SELECT secao, texto FROM trechos WHERE doc_id=? AND pagina=? ORDER BY rowid",
            (doc_id, pagina),
        ).fetchall()
    return [dict(r) for r in rows]


def documentos() -> list[dict]:
    with closing(conectar()) as con:
        return [dict(r) for r in con.execute("SELECT * FROM documentos ORDER BY orgao, id")]


def estatisticas() -> dict:
    with closing(conectar()) as con:
        d = con.execute("SELECT count(*), coalesce(sum(paginas),0), coalesce(sum(n_trechos),0) FROM documentos").fetchone()
    return {"documentos": d[0], "paginas": d[1], "trechos": d[2], "indice": str(config.caminho_indice())}


def exportar_jsonl(destino: Path) -> int:
    """Exporta todos os trechos em JSONL (para RAG/embeddings em outras ferramentas)."""
    n = 0
    with closing(conectar()) as con, destino.open("w", encoding="utf-8") as f:
        for r in con.execute("SELECT t.doc_id, d.titulo, d.orgao, t.secao, t.pagina, t.texto, d.url "
                             "FROM trechos t JOIN documentos d ON d.id=t.doc_id"):
            f.write(json.dumps(dict(r), ensure_ascii=False) + "\n")
            n += 1
    return n
