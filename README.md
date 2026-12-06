# seb-normas

**Acervo pesquisável de normas, procedimentos e dados abertos do Setor Elétrico Brasileiro (SEB)**, feito para coordenadores e gerentes, principalmente da **operação** da distribuição, mas também cobrindo transmissão e geração.

Reúne em um repositório que se baixa e usa localmente:

| Componente | O que é |
|---|---|
| **Catálogo curado** (`catalogo/`) | 213 documentos: os 11 módulos do PRODIST (versão vigente), RENs-chave da ANEEL, **164 submódulos vigentes dos Procedimentos de Rede do ONS**, leis e decretos do setor, NR-10 e dicionários de dados da ANEEL, com ato, versão e link oficial |
| **Glossário operacional** | 51 siglas e termos (DEC, FEC, DIC, DICRI, DRP, DRC, TMAE, ERAC, MUST...) com a norma de referência |
| **Roteiros da operação** | 16 situações típicas (dia crítico, desligamento programado, danos elétricos, relacionamento com o ONS...) → quais normas ler + consulta pronta |
| **Motor de busca** | Texto integral indexado em SQLite FTS5 (BM25), sem acentos, com radicalização do português e expansão de siglas pelo glossário. Mostra documento, seção/artigo e página |
| **Cliente de dados abertos** | Consulta às APIs CKAN da **ANEEL** (72 conjuntos) e do **ONS** (89 conjuntos): busca, metadados, registros e download |
| **Interface web local** | Pesquisa, roteiros, glossário, catálogo e dados abertos no navegador (somente `127.0.0.1`) |
| **Servidor MCP** | Expõe o acervo a assistentes de IA (Claude, etc.) com citação obrigatória de documento, seção e página |
| **Artigo técnico-científico** | [`artigo/artigo.md`](artigo/artigo.md) |

> ⚠️ **Aviso.** Ferramenta de *apoio à consulta*. A versão oficial e vigente de qualquer norma é a publicada pelo órgão emissor (DOU / site oficial). Itens marcados como “conferir” no catálogo têm versão ou link a confirmar. Os documentos pertencem aos órgãos emissores e **não são redistribuídos** neste repositório: cada usuário os baixa das fontes oficiais.

---

## Instalação

Requer Python 3.10+.

```powershell
git clone https://github.com/Janderson-eng/seb-normas.git
```
```powershell
cd seb-normas
```
```powershell
python -m venv .venv
```
```powershell
.\.venv\Scripts\Activate.ps1
```
```powershell
pip install -e ".[dev,pdf]"
```

(Em Linux/macOS: `source .venv/bin/activate`.) Para o servidor MCP: `pip install -e ".[mcp]"`.

O extra `pdf` instala o PyMuPDF, que extrai o texto dos PDFs com mais fidelidade (sem ele, o `pypdf` perde a ligadura "ti" em alguns arquivos, como o da REN 1.000/2021). O PyMuPDF tem licença AGPL/comercial; sem ele, o seb funciona com o `pypdf`.

### Windows: atalho `seb.cmd` (sem ativar o ambiente)

Se o PowerShell recusar o `Activate.ps1` ("a execução de scripts foi desabilitada neste sistema"), use o atalho da raiz do projeto, que dispensa a ativação:

```powershell
.\seb buscar "dia crítico"
```

Funciona com qualquer comando (`.\seb web --abrir`, `.\seb status`...). No Prompt de Comando (cmd), basta `seb ...`. Alternativa: liberar scripts só na janela atual com `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

## Montando o acervo

### 1. Download automático

```powershell
seb baixar
```

Baixa o que os servidores oficiais permitem e registra tudo em `acervo/manifesto.json` (URL, data, SHA-256). Situação verificada em dez/2026:

| Fonte | Download automático |
|---|---|
| Procedimentos de Rede do ONS (164 submódulos) | ✅ liberado |
| Dicionários de dados da ANEEL (CKAN) | ✅ liberado |
| PRODIST (GitLab da ANEEL, `git.aneel.gov.br`) | ❌ bloqueado a clientes automatizados (Cloudflare, HTTP 403). É público e versionado: baixe pelo navegador e use `seb coletar` |
| Resoluções da ANEEL (`www2.aneel.gov.br/cedoc`) | ❌ bloqueado (HTTP 403) |
| Legislação (Planalto) | ❌ conexão recusada a clientes automatizados |

Os documentos bloqueados **são públicos**: o bloqueio vale só para downloads automatizados. A ferramenta **não tenta contornar** a proteção anti-robô e lista as URLs que você deve abrir no navegador. O GitLab da ANEEL guarda também todas as versões anteriores de cada módulo do PRODIST (link `historico` no catálogo).

### 2. Download manual (PRODIST, RENs, leis)

Abra no seu navegador as URLs que o `seb baixar` listou (o PRODIST abre normalmente no navegador) e deixe os arquivos irem para a pasta **Downloads**, com o nome original. Depois:

```powershell
seb coletar
```

O comando procura em `Downloads` (ou na pasta indicada: `seb coletar D:\pasta`) os arquivos com o nome oficial do catálogo, confere se são PDFs válidos, copia-os para **`acervo/manual/`** e lista os módulos do PRODIST que ainda faltam. Também é possível salvar direto em `acervo/manual/`, com o nome original (ex.: `aren20251137_Prodist_modulo_8_v14.pdf`) ou com o id do catálogo (ex.: `prodist-m8.pdf`, `ren-1000-2021.pdf`, `lei-14300-2022.html`).

### 3. Documentos internos da empresa (opcional)

Normas técnicas, instruções de operação e procedimentos internos em PDF/HTML/TXT podem ser colocados em **`acervo/internos/`** (subpastas permitidas) ou importados de qualquer lugar:

```powershell
seb importar "C:\Normas\NT-001 Manobras.pdf" --titulo "NT-001 Manobras em Redes de Distribuição"
```

### 4. Indexar

```powershell
seb indexar
```

Só reprocessa arquivos alterados (comparação por SHA-256).

## Uso

```powershell
seb buscar "dia crítico"
```
```powershell
seb buscar "interrupção programada aviso" --doc ren-1000-2021
```
```powershell
seb buscar recomposição fluente --orgao ONS -n 5
```
```powershell
seb ler ons-sm-5.8-op 4
```
```powershell
seb glossario DICRI
```
```powershell
seb roteiro emergência
```
```powershell
seb catalogo --orgao ONS recomposição
```
```powershell
seb status
```

Dicas de busca:
- Acentos e plural não importam (`interrupcoes` encontra “interrupção”).
- Siglas do glossário são expandidas (`DEC` também busca “duração equivalente”).
- Linguagem do dia a dia é traduzida para a da norma pelo catálogo `catalogo/sinonimos.yaml`: “aparelho queimado” busca também “dano elétrico” e “ressarcimento”; “conta de luz”, “fatura”; “placa solar”, “microgeração”; “temporal”, “evento climático”. A expansão é de mão única: termos que já são da norma não são expandidos, para não trazer ruído.
- Use aspas para frase exata: `seb buscar '"tensão precária"'`.
- Os resultados com todos os termos vêm primeiro; se forem poucos, a lista é completada com resultados que têm parte dos termos. Force um só modo com `--todos` ou `--ou`.
- `--bruto` aceita a sintaxe FTS5 diretamente (`NEAR`, `OR`, `NOT`).

### Dados abertos (ANEEL e ONS)

```powershell
seb dados recomendados aneel
```
```powershell
seb dados buscar aneel continuidade
```
```powershell
seb dados mostrar aneel indicadores-coletivos-de-continuidade-dec-e-fec
```
```powershell
seb dados consultar aneel fd69e1dd-fd66-4269-b60c-cc0b7eb221b4 --filtro SigAgente=CEMIG-D -n 20
```
```powershell
seb dados mostrar ons interrupcao_carga
```
```powershell
seb dados baixar ons <id-do-recurso>
```

Recursos marcados como **consultável** aceitam consulta por API (`consultar`, `sql`). Os demais (CSV/ZIP/Parquet) são baixados com `seb dados baixar` para `acervo/dados/`.

### Interface web

```powershell
seb web --abrir
```

Abre `http://127.0.0.1:8765` com abas de pesquisa, roteiros, glossário, catálogo e dados abertos. Cada resultado abre o PDF na página exata.

### Assistentes de IA (MCP)

```powershell
pip install -e ".[mcp]"
```

Configuração (ex.: Claude Desktop / Claude Code):

```json
{
  "mcpServers": {
    "seb-normas": { "command": "C:/caminho/seb-normas/.venv/Scripts/seb.exe", "args": ["mcp"] }
  }
}
```

Ferramentas expostas: `buscar_normas`, `ler_pagina_norma`, `glossario`, `roteiros_operacao`, `catalogo_normas`, `dados_abertos_buscar`, `dados_abertos_consultar`. Para dados do ONS com camada semântica, combine com o MCP oficial do ONS ([ONSBR/TIAGO-Dados-Abertos](https://github.com/ONSBR/TIAGO-Dados-Abertos)).

### Exportar para RAG

```powershell
seb exportar acervo/trechos.jsonl
```

Gera um trecho por linha (documento, seção, página, texto, URL) para uso com embeddings e busca vetorial.

## Estrutura

```
catalogo/
  normas.yaml                  PRODIST, RENs, leis, NR-10, dicionários de dados
  ons_procedimentos_rede.yaml  164 submódulos vigentes do ONS (gerado)
  glossario.yaml               siglas e termos com referência normativa
  sinonimos.yaml               linguagem do dia a dia -> termos da norma
  roteiros.yaml                situações da operação -> normas e consultas
  fontes_dados.yaml            APIs e portais, status de acesso, conjuntos recomendados
src/seb_normas/                código (CLI, índice, extração, CKAN, web, MCP)
ferramentas/                   atualização do catálogo do ONS
acervo/                        documentos baixados e índice (fora do git)
artigo/                        artigo técnico-científico
tests/                         testes automatizados
seb.cmd                        atalho para Windows (dispensa ativar o ambiente)
```

## Mantendo o catálogo atualizado

- **PRODIST**: confira a [página oficial](https://www.gov.br/aneel/pt-br/centrais-de-conteudos/procedimentos-regulatorios/prodist) e atualize `url`, `versao` e `ato` em `catalogo/normas.yaml`.
- **Procedimentos de Rede**: siga as instruções em `ferramentas/gerar_catalogo_ons.py` (script de console + gerador).
- **Mudanças em discussão**: `seb dados mostrar aneel audiencias-e-consultas-publicas`.
- Após atualizar: `seb baixar` e `seb indexar`.

## Projetos relacionados

Levantamento feito em dez/2026 (detalhes no artigo):

- [ONSBR/TIAGO-Dados-Abertos](https://github.com/ONSBR/TIAGO-Dados-Abertos): servidor MCP oficial do ONS para os dados abertos, com camada semântica (ODCS) e DuckDB.
- [ONSBR/DadosAbertos](https://github.com/ONSBR/DadosAbertos): repositório colaborativo do ONS.
- [vgguerra/OpenEnergyRag](https://github.com/vgguerra/OpenEnergyRag): RAG híbrido com citação sobre PRODIST/ONS/MME.
- [Raoni022/ren1000-rag](https://github.com/Raoni022/ren1000-rag): busca semântica sobre a REN 1.000/2021.
- Projetos acadêmicos de RAG sobre atos da ANEEL (UFG/CEIA): [juliacoit/RAG-ANEEL-CEIA](https://github.com/juliacoit/RAG-ANEEL-CEIA), [alexoliveiramartins/RAG-NLP](https://github.com/alexoliveiramartins/RAG-NLP), [vidal56/aneel-rag](https://github.com/vidal56/aneel-rag).
- [cdgadielsantos-stack/monitoramento-aneel](https://github.com/cdgadielsantos-stack/monitoramento-aneel): monitoramento de audiências e consultas públicas.
- [mpfarias/tarifas-energia-api](https://github.com/mpfarias/tarifas-energia-api): API de tarifas a partir dos dados da ANEEL.

O diferencial do seb-normas é ser **local, sem servidor e sem dependência de LLM**: um índice portátil que cobre o arcabouço inteiro (distribuição + Rede Básica + legislação + dados), com orientação por situações da operação e rastreabilidade (versão, hash, página).

## Licença

Código sob licença MIT. Os documentos normativos e dados pertencem aos respectivos órgãos emissores (ANEEL, ONS, Presidência da República etc.) e seguem as condições de uso de cada fonte.
