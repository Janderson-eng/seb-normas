"""Gera catalogo/ons_procedimentos_rede.yaml a partir da lista de submódulos vigentes do ONS.

A página https://www.ons.org.br/paginas/sobre-o-ons/procedimentos-de-rede/vigentes é montada
por JavaScript. Para atualizar o catálogo:

1. Abra a página no navegador, aguarde carregar e execute no console (F12) o trecho
   em `ferramentas/extrair_vigentes_ons.js`; ele copia para a área de transferência uma
   lista no formato  codigo|titulo|tipo|revisao|vigencia|arquivo  (uma linha por submódulo).
2. Cole o conteúdo em um arquivo .txt e rode:
       python ferramentas/gerar_catalogo_ons.py lista.txt
"""

from __future__ import annotations

import sys
import urllib.parse
from datetime import date
from pathlib import Path

import yaml

BASE_PDF = ("https://proxyportais.ons.org.br/ons.portalempregado.proxy/garapi/api/processo/"
            "retornarpdf?url=/sites/soumaisons/portalgar/ecmpdf/")
PAGINA = "https://www.ons.org.br/paginas/sobre-o-ons/procedimentos-de-rede/vigentes"

MODULOS = {
    "1": ("Relacionamento com os Agentes", ["transmissao", "geracao", "distribuicao"]),
    "2": ("Critérios e Requisitos", ["transmissao", "geracao", "distribuicao"]),
    "3": ("Planejamento da Operação", ["transmissao", "geracao"]),
    "4": ("Programação da Operação", ["transmissao", "geracao", "distribuicao"]),
    "5": ("Operação do Sistema", ["transmissao", "geracao", "distribuicao"]),
    "6": ("Avaliação da Operação", ["transmissao", "geracao"]),
    "7": ("Integração de Instalações", ["transmissao", "geracao", "distribuicao"]),
    "8": ("Administração dos Contratos e Contabilização Financeira", ["transmissao", "comercializacao"]),
    "9": ("Indicadores", ["transmissao", "geracao"]),
}
SIGLAS_TIPO = {"OP": "Operacional", "RS": "Responsabilidades", "PR": "Procedimental", "DF": "Definição",
               "CR": "Critérios", "MT": "Metodologia", "RQ": "Requisitos", "IN": "Indicadores"}


def main(lista: Path, destino: Path) -> None:
    itens = []
    for linha in lista.read_text(encoding="utf-8").splitlines():
        if not linha.strip() or linha.startswith("Processos/"):
            continue
        codigo, titulo, tipo, rev, vig, arquivo = linha.split("|")
        modulo = codigo.split(".")[0]
        nome_mod, segmentos = MODULOS[modulo]
        itens.append({
            "id": f"ons-sm-{codigo.lower()}",
            "titulo": f"Submódulo {codigo} - {titulo}",
            "orgao": "ONS",
            "tipo": "procedimento",
            "segmentos": list(segmentos),
            "temas": ["procedimentos-de-rede", f"modulo-{modulo}", tipo.lower()],
            "ato": f"Procedimentos de Rede - Módulo {modulo} ({nome_mod})",
            "versao": rev,
            "vigencia": vig,
            "pagina": PAGINA,
            "url": BASE_PDF + urllib.parse.quote(arquivo),
        })
    cabecalho = (
        "# Submódulos VIGENTES dos Procedimentos de Rede do ONS (estrutura da REN ANEEL 903/2020).\n"
        f"# Gerado por ferramentas/gerar_catalogo_ons.py em {date.today().isoformat()} a partir de\n"
        f"# {PAGINA}\n"
        "# Sufixos: " + ", ".join(f"{k}={v}" for k, v in SIGLAS_TIPO.items()) + "\n"
        "# Confira a vigência na página oficial antes de uso formal.\n\n"
    )
    corpo = yaml.safe_dump({"ons_submodulos": itens}, allow_unicode=True, sort_keys=False, width=200)
    destino.write_text(cabecalho + corpo, encoding="utf-8")
    print(f"{len(itens)} submódulos gravados em {destino}")


if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    main(Path(sys.argv[1]), raiz / "catalogo" / "ons_procedimentos_rede.yaml")
