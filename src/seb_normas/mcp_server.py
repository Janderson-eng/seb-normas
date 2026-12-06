"""Servidor MCP (Model Context Protocol): expõe o acervo a assistentes de IA.

Instalação: pip install -e ".[mcp]"   |   Execução: seb mcp   (transporte stdio)

Princípio: o servidor só devolve trechos literais, com documento, seção e página,
para que o assistente cite a fonte em vez de responder de memória.
"""

from __future__ import annotations

from . import catalogo
from .ckan import ClienteCKAN, resumo_conjunto
from .indice import buscar, estatisticas, ler_pagina


def main() -> None:
    try:  # mcp >= 2.0
        from mcp.server.mcpserver import MCPServer as Servidor
    except ImportError:
        try:  # mcp 1.x
            from mcp.server.fastmcp import FastMCP as Servidor
        except ImportError as e:  # dependência opcional
            raise SystemExit("Pacote `mcp` não instalado. Rode: pip install -e \".[mcp]\"") from e

    mcp = Servidor(
        "seb-normas",
        instructions=(
            "Acervo de normas do setor elétrico brasileiro (PRODIST, REN ANEEL, Procedimentos de Rede ONS, "
            "leis) e acesso aos dados abertos da ANEEL e do ONS. Sempre cite documento, seção e página "
            "dos trechos retornados; não afirme regras que não estejam nos trechos."
        ),
    )

    @mcp.tool()
    def buscar_normas(consulta: str, documento: str = "", orgao: str = "", limite: int = 8) -> dict:
        """Pesquisa no texto integral das normas indexadas. `documento` aceita id ou prefixo (ex.: prodist-m8)."""
        res, info = buscar(consulta, limite, orgao, documento)
        return {"info": info, "resultados": [r.__dict__ for r in res]}

    @mcp.tool()
    def ler_pagina_norma(documento: str, pagina: int) -> list[dict]:
        """Texto completo de uma página de um documento indexado (para ler o contexto de um resultado)."""
        return ler_pagina(documento, pagina)

    @mcp.tool()
    def glossario(termo: str = "") -> list[dict]:
        """Siglas e termos técnicos (DEC, FEC, DIC, DRP, TMAE, ERAC...), com o documento de referência."""
        return catalogo.buscar_glossario(termo) if termo else catalogo.glossario()

    @mcp.tool()
    def roteiros_operacao() -> list[dict]:
        """Situações típicas da gestão da operação e quais normas/consultas usar em cada uma."""
        return catalogo.roteiros()

    @mcp.tool()
    def catalogo_normas(texto: str = "", orgao: str = "", segmento: str = "") -> list[dict]:
        """Lista normas catalogadas com ato, versão e links oficiais."""
        return [n.__dict__ for n in catalogo.filtrar_normas(texto, orgao, segmento)]

    @mcp.tool()
    def dados_abertos_buscar(portal: str, consulta: str, limite: int = 10) -> list[dict]:
        """Busca conjuntos de dados nos portais CKAN oficiais. portal: 'aneel' ou 'ons'."""
        r = ClienteCKAN(portal).buscar(consulta, limite)
        return [resumo_conjunto(c) for c in r["results"]]

    @mcp.tool()
    def dados_abertos_consultar(portal: str, recurso_id: str, filtros: dict | None = None, limite: int = 50) -> dict:
        """Consulta registros de um recurso com DataStore ativo (campo 'consultavel' = true)."""
        return ClienteCKAN(portal).consultar(recurso_id, filtros=filtros, limite=limite)

    @mcp.resource("seb://status")
    def status() -> dict:
        return estatisticas()

    mcp.run()


if __name__ == "__main__":
    main()
