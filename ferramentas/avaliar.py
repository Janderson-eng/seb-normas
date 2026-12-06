"""Avaliação da recuperação de documentos (usada no artigo).

Compara as estratégias "simples" (termos literais), "lexica" (radicalização leve do português
+ expansão de siglas), "completa" (lexica + sinônimos do setor) e "completa-dominio" (só os
sinônimos que não vieram da análise de erros da avaliação), em nível de documento:
Recall@k, MRR e latência. Uso:

    python ferramentas/avaliar.py [saida.md] [--perguntas perguntas_prodist.yaml]
"""

from __future__ import annotations

import statistics
import sys
import time
from pathlib import Path

import yaml

from seb_normas.indice import buscar, documentos

KS = (1, 3, 5, 10)


def docs_ranqueados(q: str, estrategia: str) -> tuple[list[str], float]:
    t0 = time.perf_counter()
    res, _ = buscar(q, limite=60, estrategia=estrategia)
    ms = (time.perf_counter() - t0) * 1000
    vistos: list[str] = []
    for r in res:
        if r.doc_id not in vistos:
            vistos.append(r.doc_id)
    return vistos, ms


def avaliar(perguntas: list[dict], estrategia: str) -> dict:
    acertos = {k: 0 for k in KS}
    rr, lat, detalhes = [], [], []
    for p in perguntas:
        ranking, ms = docs_ranqueados(p["q"], estrategia)
        lat.append(ms)
        pos = next((i + 1 for i, d in enumerate(ranking) if d in p["ouro"]), None)
        rr.append(1 / pos if pos else 0.0)
        for k in KS:
            acertos[k] += bool(pos and pos <= k)
        detalhes.append((p["q"], pos, ranking[:3]))
    n = len(perguntas)
    return {
        "recall": {k: acertos[k] / n for k in KS},
        "mrr": sum(rr) / n,
        "lat_med": statistics.median(lat),
        "lat_p95": sorted(lat)[int(0.95 * (n - 1))],
        "detalhes": detalhes,
    }


def main() -> None:
    raiz = Path(__file__).resolve().parents[1]
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("saida", nargs="?", default="resultados.md")
    ap.add_argument("--perguntas", default="perguntas.yaml")
    args = ap.parse_args()
    dados = yaml.safe_load((raiz / "avaliacao" / args.perguntas).read_text(encoding="utf-8"))
    indexados = {d["id"] for d in documentos()}
    perguntas = [p for p in dados["perguntas"] if set(p["ouro"]) & indexados]
    if len(perguntas) < len(dados["perguntas"]):
        print(f"Aviso: {len(dados['perguntas']) - len(perguntas)} pergunta(s) ignoradas (documentos não indexados).")
    if not perguntas:
        sys.exit("Nenhum documento de referência indexado. Rode `seb baixar` e `seb indexar`.")

    import os
    from seb_normas import catalogo
    res = {e: avaliar(perguntas, e) for e in ("simples", "lexica", "completa")}
    # variante honesta: só sinônimos de vocabulário do setor (sem os motivados pela avaliação)
    os.environ["SEB_SINONIMOS_ORIGEM"] = "dominio"
    catalogo.sinonimos.cache_clear()
    res["completa-dominio"] = avaliar(perguntas, "completa")
    del os.environ["SEB_SINONIMOS_ORIGEM"]
    catalogo.sinonimos.cache_clear()
    docs = documentos()
    linhas = [
        "# Resultados da avaliação de recuperação",
        "",
        f"Acervo: {len(docs)} documentos, {sum(d['paginas'] for d in docs)} páginas, "
        f"{sum(d['n_trechos'] for d in docs)} trechos. Perguntas: {len(perguntas)}.",
        "",
        "| Estratégia | R@1 | R@3 | R@5 | R@10 | MRR | Latência mediana (ms) | Latência p95 (ms) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for e, r in res.items():
        rc = r["recall"]
        linhas.append(f"| {e} | {rc[1]:.3f} | {rc[3]:.3f} | {rc[5]:.3f} | {rc[10]:.3f} | {r['mrr']:.3f} | "
                      f"{r['lat_med']:.1f} | {r['lat_p95']:.1f} |")
    linhas += ["", "## Posição do primeiro documento correto por pergunta", "",
               "| Pergunta | Simples | Léxica | Completa | Top-3 (completa) |", "|---|---|---|---|---|"]
    for (q, p_s, _), (_, p_l, _), (_, p_c, top) in zip(res["simples"]["detalhes"], res["lexica"]["detalhes"],
                                                       res["completa"]["detalhes"]):
        linhas.append(f"| {q} | {p_s or '-'} | {p_l or '-'} | {p_c or '-'} | {', '.join(top)} |")
    saida = raiz / "avaliacao" / args.saida
    saida.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas[:8]))
    print(f"\nRelatório completo em {saida}")


if __name__ == "__main__":
    main()
