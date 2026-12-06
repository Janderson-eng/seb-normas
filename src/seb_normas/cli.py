"""Linha de comando `seb` - consulta a normas e dados abertos do Setor Elétrico Brasileiro."""

from __future__ import annotations

import argparse
import json
import sys
import textwrap
from pathlib import Path

from . import __version__, catalogo, config


def _utf8():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _quebra(t: str, recuo: str = "    ") -> str:
    return textwrap.fill(t, width=100, initial_indent=recuo, subsequent_indent=recuo)


# ------------------------------------------------------------------ catálogo / glossário
def cmd_catalogo(a):
    itens = catalogo.filtrar_normas(" ".join(a.texto), a.orgao, a.segmento, a.tema)
    if a.json:
        print(json.dumps([n.__dict__ for n in itens], ensure_ascii=False, indent=2)); return
    from .indice import localizar_arquivos_catalogo
    locais = localizar_arquivos_catalogo()
    grupo = None
    for n in itens:
        if n.grupo != grupo:
            grupo = n.grupo
            print(f"\n== {grupo} ==")
        marca = "●" if n.id in locais else "○"
        extra = f" [{n.ato} v{n.versao}]" if n.ato and n.versao else (f" [{n.ato}]" if n.ato else "")
        alerta = "  (conferir)" if n.verificar else ""
        print(f" {marca} {n.id:<34} {n.titulo}{extra}{alerta}")
    print(f"\n{len(itens)} documento(s). ● = arquivo disponível no acervo local; ○ = não baixado.")


def cmd_glossario(a):
    termos = catalogo.buscar_glossario(" ".join(a.termo)) if a.termo else catalogo.glossario()
    if not termos:
        print("Nenhum termo encontrado. Tente `seb buscar` para pesquisar no texto das normas."); return
    cat = catalogo.normas()
    for t in termos:
        cab = f"{t['sigla']} - {t['nome']}" if t.get("sigla") else t["nome"]
        print(f"\n{cab}")
        print(_quebra(t["definicao"]))
        refs = ", ".join(cat[r].titulo.split(" - ")[0] if r in cat else r for r in t.get("ref", []))
        print(f"    Referência: {refs}")


def cmd_roteiro(a):
    alvo = " ".join(a.palavra).lower()
    cat = catalogo.normas()
    achou = False
    for r in catalogo.roteiros():
        if alvo and alvo not in (r["id"] + " " + r["situacao"]).lower():
            continue
        achou = True
        print(f"\n[{r['id']}] {r['situacao']}")
        for d in r["documentos"]:
            print(f"    - {cat[d].titulo if d in cat else d}")
        print(f'    Busca sugerida: seb buscar "{r["consulta"]}"')
        for ds in r.get("dados", []):
            portal, nome = ds.split(":", 1)
            print(f"    Dados: seb dados mostrar {portal} {nome}")
    if not achou:
        print("Nenhum roteiro encontrado. Use `seb roteiro` sem argumentos para listar todos.")


# ------------------------------------------------------------------ acervo
def cmd_baixar(a):
    from .baixar import baixar
    contagem: dict[str, int] = {}
    bloqueados = []
    for r in baixar(a.ids or None, a.grupo, a.forcar):
        contagem[r.status] = contagem.get(r.status, 0) + 1
        print(f" {r.status:<10} {r.id:<34} {r.mensagem}")
        if r.status in ("bloqueado", "erro"):
            bloqueados.append(r)
    print("\nResumo:", ", ".join(f"{k}={v}" for k, v in sorted(contagem.items())))
    if bloqueados:
        print(textwrap.dedent(f"""
        Alguns servidores oficiais recusam downloads automatizados (proteção anti-robô).
        Baixe estes arquivos pelo navegador e salve-os em:
            {config.dir_manual()}
        com o nome original ou com o id (ex.: prodist-m8.pdf). Depois rode `seb indexar`.
        """))
        for r in bloqueados:
            print(f"   {r.id}: {r.url}")


def cmd_coletar(a):
    """Copia para acervo/manual os arquivos do catálogo baixados pelo navegador (ex.: pasta Downloads)."""
    import hashlib
    import shutil
    origem = Path(a.pasta).expanduser() if a.pasta else Path.home() / "Downloads"
    oficiais = {n.arquivo_oficial.lower(): n for n in catalogo.normas().values() if n.arquivo_oficial}
    destino = config.dir_manual()
    destino.mkdir(parents=True, exist_ok=True)
    achados = 0
    for p in sorted(origem.glob("*")):
        n = oficiais.get(p.name.lower())
        if not n or not p.is_file():
            continue
        achados += 1
        alvo = destino / p.name
        if not p.read_bytes()[:5].startswith(b"%PDF") and p.suffix.lower() == ".pdf":
            print(f" ignorado  {n.id:<22} {p.name} (não é um PDF válido)"); continue
        if alvo.exists() and hashlib.sha256(alvo.read_bytes()).digest() == hashlib.sha256(p.read_bytes()).digest():
            print(f" existente {n.id:<22} {p.name}"); continue
        shutil.copy2(p, alvo)
        print(f" copiado   {n.id:<22} {p.name}")
    faltam = [n for n in catalogo.normas().values() if n.grupo == "prodist"
              and not (destino / n.arquivo_oficial).exists()]
    print(f"\n{achados} arquivo(s) do catálogo encontrados em {origem}.")
    if faltam:
        print("PRODIST ainda não coletado (abra no navegador e salve na pasta de downloads):")
        for n in faltam:
            print(f"   {n.id:<12} {n.url}")
    print("Depois rode `seb indexar`.")


def cmd_indexar(a):
    from .indice import estatisticas, indexar_tudo
    for r in indexar_tudo(a.forcar):
        det = f"{r.get('paginas', '')} pág., {r.get('trechos', '')} trechos" if r["status"] == "indexado" else ""
        print(f" {r['status']:<10} {r['id']:<40} {det}{r.get('aviso', '')}")
    e = estatisticas()
    print(f"\nÍndice: {e['documentos']} documentos, {e['paginas']} páginas, {e['trechos']} trechos -> {e['indice']}")


def cmd_importar(a):
    from .indice import importar
    alvo = Path(a.caminho)
    arquivos = [p for p in alvo.rglob("*") if p.is_file()] if alvo.is_dir() else [alvo]
    from .extrair import EXTENSOES
    for p in arquivos:
        if p.suffix.lower() not in EXTENSOES:
            continue
        r = importar(p, a.id if len(arquivos) == 1 else "", a.titulo if len(arquivos) == 1 else "", a.orgao)
        print(f" {r['status']:<10} {r['id']:<40} {r.get('trechos', '')} trechos{r.get('aviso', '')}")


def cmd_buscar(a):
    from .indice import buscar, estatisticas
    if estatisticas()["documentos"] == 0:
        print("O índice está vazio. Rode `seb baixar` e `seb indexar` (veja o README)."); return
    modo = "ou" if a.ou else ("e" if a.todos else "auto")
    res, info = buscar(" ".join(a.consulta), a.n, a.orgao, a.doc, a.segmento, modo, a.bruto)
    if a.json:
        print(json.dumps({"info": info, "resultados": [r.__dict__ for r in res]}, ensure_ascii=False, indent=2)); return
    if not res:
        print("Nenhum resultado. Tente menos palavras, sinônimos ou `seb glossario <termo>`."); return
    for i, r in enumerate(res, 1):
        alerta = " (conferir vigência)" if r.verificar else ""
        print(f"\n{i:>2}. {r.titulo} | p. {r.pagina}{alerta}")
        if r.secao:
            print(f"    {r.secao}")
        print(_quebra(r.trecho.replace("\n", " ")))
        print(f"    -> seb ler {r.doc_id} {r.pagina}")
    print(f"\n{len(res)} resultado(s) em {info['ms']} ms. Expressão: {info['expressao']}")
    print("Confira sempre o texto oficial vigente antes de decisões formais.")


def cmd_ler(a):
    from .indice import ler_pagina
    blocos = ler_pagina(a.doc, a.pagina)
    if not blocos:
        print("Página não encontrada no índice."); return
    for b in blocos:
        if b["secao"]:
            print(f"\n[{b['secao']}]")
        print(textwrap.fill(b["texto"], width=100))


def cmd_status(a):
    from .baixar import ler_manifesto
    from .indice import documentos, estatisticas
    e = estatisticas()
    print(f"Raiz: {config.raiz()}")
    print(f"Catálogo: {len(catalogo.normas())} normas, {len(catalogo.glossario())} termos, {len(catalogo.roteiros())} roteiros")
    print(f"Índice: {e['documentos']} documentos, {e['paginas']} páginas, {e['trechos']} trechos")
    for d in documentos():
        print(f"   {d['id']:<36} {d['orgao']:<10} {d['paginas']:>4} p. {d['n_trechos']:>5} trechos  {d['indexado_em']}")
    m = ler_manifesto()
    if m:
        bloq = [k for k, v in m.items() if v["status"] != "ok"]
        print(f"Manifesto de downloads: {len(m)} registros, {len(bloq)} pendentes de download manual")


def cmd_exportar(a):
    from .indice import exportar_jsonl
    n = exportar_jsonl(Path(a.destino))
    print(f"{n} trechos exportados para {a.destino}")


# ------------------------------------------------------------------ dados abertos
def cmd_dados(a):
    from .ckan import ClienteCKAN, ErroCKAN, resumo_conjunto
    cli = ClienteCKAN(a.portal)
    try:
        if a.acao == "listar":
            nomes = cli.listar()
            for n in nomes:
                print(" ", n)
            print(f"{len(nomes)} conjuntos em {cli.base}")
        elif a.acao == "buscar":
            r = cli.buscar(" ".join(a.args), a.n)
            for c in r["results"]:
                print(f" {c['name']:<60} {c['title']}")
            print(f"{r['count']} conjunto(s) encontrados (mostrando {len(r['results'])})")
        elif a.acao == "mostrar":
            c = resumo_conjunto(cli.conjunto(a.args[0]))
            print(f"{c['titulo']} ({c['nome']})\nOrganização: {c['organizacao']}  Atualizado: {c['atualizado']}")
            print(_quebra(c["descricao"]))
            for r in c["recursos"]:
                q = "consultável" if r["consultavel"] else "arquivo"
                print(f"  - [{r['formato']:<7}] {r['nome']:<55} {q:<11} id={r['id']}")
        elif a.acao == "consultar":
            filtros = dict(f.split("=", 1) for f in a.filtro) if a.filtro else None
            r = cli.consultar(a.args[0], " ".join(a.args[1:]), filtros, a.n)
            campos = [f["id"] for f in r["fields"] if not f["id"].startswith("_")]
            if a.json:
                print(json.dumps(r["records"], ensure_ascii=False, indent=2))
            else:
                print(" | ".join(campos))
                for reg in r["records"]:
                    print(" | ".join(str(reg.get(c, "")) for c in campos))
                print(f"{len(r['records'])} de {r.get('total', '?')} registro(s)")
        elif a.acao == "sql":
            r = cli.sql(" ".join(a.args))
            print(json.dumps(r["records"], ensure_ascii=False, indent=2))
        elif a.acao == "baixar":
            print("Salvo em", cli.baixar_recurso(a.args[0]))
        elif a.acao == "recomendados":
            recs = catalogo.fontes()["conjuntos_recomendados"].get(a.portal, [])
            for r in recs:
                print(f" {r['id']:<70} {r['uso']}")
    except (ErroCKAN, IndexError) as e:
        print(f"Erro: {e}", file=sys.stderr); sys.exit(1)


# ------------------------------------------------------------------ servidores
def cmd_web(a):
    from .web import servir
    servir(a.porta, a.abrir)


def cmd_mcp(a):
    from .mcp_server import main as mcp_main
    mcp_main()


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="seb",
        description="Consulta a normas (PRODIST, REN ANEEL, Procedimentos de Rede ONS) e dados abertos do setor elétrico.",
        epilog='Exemplos:  seb buscar "dia crítico"   |   seb glossario DEC   |   seb roteiro emergencia   |   seb dados buscar aneel continuidade',
    )
    p.add_argument("--versao", action="version", version=f"seb-normas {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("catalogo", help="lista as normas catalogadas")
    s.add_argument("texto", nargs="*"); s.add_argument("--orgao", default=""); s.add_argument("--segmento", default="")
    s.add_argument("--tema", default=""); s.add_argument("--json", action="store_true")
    s.set_defaults(f=cmd_catalogo)

    s = sub.add_parser("glossario", help="siglas e termos técnicos (DEC, FEC, DRP, TMAE...)")
    s.add_argument("termo", nargs="*"); s.set_defaults(f=cmd_glossario)

    s = sub.add_parser("roteiro", help="orientação: qual norma consultar em cada situação")
    s.add_argument("palavra", nargs="*"); s.set_defaults(f=cmd_roteiro)

    s = sub.add_parser("baixar", help="baixa documentos do catálogo para acervo/originais")
    s.add_argument("ids", nargs="*"); s.add_argument("--grupo", default="", help="ex.: prodist, legislacao")
    s.add_argument("--forcar", action="store_true"); s.set_defaults(f=cmd_baixar)

    s = sub.add_parser("coletar", help="copia para o acervo os arquivos oficiais baixados pelo navegador")
    s.add_argument("pasta", nargs="?", default="", help="padrão: pasta Downloads do usuário")
    s.set_defaults(f=cmd_coletar)

    s = sub.add_parser("indexar", help="(re)constrói o índice de busca a partir do acervo")
    s.add_argument("--forcar", action="store_true"); s.set_defaults(f=cmd_indexar)

    s = sub.add_parser("importar", help="indexa um arquivo ou pasta (ex.: normas internas)")
    s.add_argument("caminho"); s.add_argument("--id", default=""); s.add_argument("--titulo", default="")
    s.add_argument("--orgao", default="Interno"); s.set_defaults(f=cmd_importar)

    s = sub.add_parser("buscar", help="pesquisa no texto integral das normas")
    s.add_argument("consulta", nargs="+"); s.add_argument("-n", type=int, default=8)
    s.add_argument("--orgao", default=""); s.add_argument("--doc", default="", help="id ou prefixo (ex.: prodist-m8)")
    s.add_argument("--segmento", default=""); s.add_argument("--ou", action="store_true", help="qualquer termo")
    s.add_argument("--todos", action="store_true", help="exige todos os termos")
    s.add_argument("--bruto", action="store_true", help="expressão FTS5 literal"); s.add_argument("--json", action="store_true")
    s.set_defaults(f=cmd_buscar)

    s = sub.add_parser("ler", help="mostra o texto de uma página indexada")
    s.add_argument("doc"); s.add_argument("pagina", type=int); s.set_defaults(f=cmd_ler)

    s = sub.add_parser("status", help="situação do catálogo, downloads e índice"); s.set_defaults(f=cmd_status)

    s = sub.add_parser("exportar", help="exporta os trechos em JSONL (para RAG/LLM)")
    s.add_argument("destino"); s.set_defaults(f=cmd_exportar)

    s = sub.add_parser("dados", help="dados abertos via API CKAN (aneel, ons)")
    s.add_argument("acao", choices=["listar", "buscar", "mostrar", "consultar", "sql", "baixar", "recomendados"])
    s.add_argument("portal", help="aneel | ons | URL de outro portal CKAN"); s.add_argument("args", nargs="*")
    s.add_argument("-n", type=int, default=10); s.add_argument("--filtro", action="append", help="campo=valor")
    s.add_argument("--json", action="store_true"); s.set_defaults(f=cmd_dados)

    s = sub.add_parser("web", help="interface web local de pesquisa")
    s.add_argument("--porta", type=int, default=8765); s.add_argument("--abrir", action="store_true")
    s.set_defaults(f=cmd_web)

    s = sub.add_parser("mcp", help="servidor MCP para assistentes de IA (requer `pip install .[mcp]`)")
    s.set_defaults(f=cmd_mcp)
    return p


def main(argv: list[str] | None = None) -> None:
    _utf8()
    a = construir_parser().parse_args(argv)
    try:
        a.f(a)
    except ValueError as e:
        print(f"Erro: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
