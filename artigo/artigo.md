# seb-normas: um acervo aberto, local e pesquisável de normas e dados abertos do Setor Elétrico Brasileiro para apoio à gestão da operação

*seb-normas: an open, local and searchable collection of Brazilian power sector regulations and open data to support operations management*

**Autoria:** Janderson Derick Nobre Bernardo, engenheiro eletricista, especialista em automação de subestações · Âmbar Energia, Roraima (RR) · janderson.bernardo@ambarenergia-rr.com.br

---

## Resumo

A gestão da operação da distribuição de energia elétrica no Brasil exige consulta frequente a um arcabouço normativo extenso e em revisão contínua, que inclui os Procedimentos de Distribuição (PRODIST), as resoluções da Agência Nacional de Energia Elétrica (ANEEL), os Procedimentos de Rede do Operador Nacional do Sistema Elétrico (ONS) e a legislação setorial. Este trabalho apresenta o seb-normas, repositório de código aberto que reúne um catálogo curado de 213 documentos normativos, glossário, roteiros de orientação e sinônimos da linguagem operacional, um motor de busca em texto integral baseado em SQLite FTS5 e BM25, clientes para as APIs de dados abertos da ANEEL e do ONS, interface web e servidor Model Context Protocol (MCP) para assistentes de IA. O levantamento das fontes mostrou que os textos normativos são públicos, mas que o acesso programático é desigual: as APIs de dados abertos e os Procedimentos de Rede aceitam clientes automatizados, enquanto o repositório versionado do PRODIST, as resoluções da ANEEL e a legislação federal exigem download manual. Em dois conjuntos de perguntas, a radicalização com expansão de siglas foi igual ou superior à busca literal em todas as métricas (MRR de 0,754 contra 0,704 no acervo reprodutível), e o complemento da conjunção pela disjunção elevou o Recall@10 a 0,964 nas perguntas sobre o PRODIST, com latência mediana inferior a 20 ms. Sinônimos de mão única foram neutros em perguntas na linguagem das normas e úteis em consultas coloquiais. Conclui-se que um acervo local e rastreável é viável para a consulta regulatória.

**Palavras-chave:** setor elétrico; regulação; PRODIST; Procedimentos de Rede; dados abertos; recuperação de informação; operação da distribuição.

## Abstract

Operations management in Brazilian power distribution requires frequent consultation of a large and continuously revised regulatory framework, including the Distribution Procedures (PRODIST), the resolutions of the National Electric Energy Agency (ANEEL), the Grid Procedures of the National System Operator (ONS) and sector legislation. This paper presents seb-normas, an open-source repository combining a curated catalog of 213 regulatory documents, a glossary, guidance scenarios and synonyms from operational language, a full-text search engine based on SQLite FTS5 and BM25, clients for ANEEL and ONS open data APIs, a local web interface and a Model Context Protocol (MCP) server for AI assistants. The source survey showed that regulatory texts are public, but programmatic access is uneven: open data APIs and the Grid Procedures accept automated clients, whereas the versioned PRODIST repository, ANEEL's resolution library and the federal legislation portal require manual download. On two question sets, stemming with acronym expansion matched or outperformed literal search on every metric (MRR 0.754 versus 0.704 on the reproducible collection), and complementing conjunctive with disjunctive results raised Recall@10 to 0.964 on PRODIST questions, with median latency below 20 ms. One-way synonyms were neutral on questions written in regulatory language and helpful for colloquial queries. A local, traceable collection proves viable as a foundation for regulatory consultation.

**Keywords:** power sector; regulation; PRODIST; Grid Procedures; open data; information retrieval; distribution operations.

---

## 1 Introdução

O Setor Elétrico Brasileiro (SEB) é regulado por um conjunto de normas de natureza e origem diversas. Na distribuição, a ANEEL estabelece os Procedimentos de Distribuição (PRODIST), organizados em onze módulos aprovados pela Resolução Normativa (REN) nº 956/2021, e as Regras de Prestação do Serviço Público de Distribuição, consolidadas na REN nº 1.000/2021. Na transmissão e na geração, a coordenação e o controle da operação do Sistema Interligado Nacional (SIN) seguem os Procedimentos de Rede do ONS, cuja estrutura atual, organizada em nove módulos por macroprocesso, foi aprovada pela REN nº 903/2020 (ONS, 2026a). Somam-se a esse quadro as leis que estruturam o setor (BRASIL, 1996; 1998; 2004a; 2022), os procedimentos de regulação tarifária, as regras de comercialização e as normas de segurança do trabalho.

Esse arcabouço muda com frequência. Em 2025, por exemplo, a REN nº 1.137/2025, que trata de poda de vegetação e de comunicação em eventos climáticos severos, alterou de uma só vez os Módulos 1, 4, 6 e 8 do PRODIST (ANEEL, 2025). Entre os 164 submódulos vigentes dos Procedimentos de Rede levantados neste trabalho, há revisões datadas de 2020 a 2026. Para coordenadores e gerentes da operação, que precisam responder rapidamente a perguntas como “o que caracteriza um dia crítico?”, “qual a antecedência para avisar um desligamento programado?” ou “quem elabora o relatório de análise de perturbação?”, encontrar o trecho certo na versão vigente é uma tarefa recorrente e custosa.

Há, ao mesmo tempo, avanços na disponibilização de dados: a ANEEL e o ONS mantêm portais de dados abertos com APIs padronizadas (CKAN), e o ONS publicou em 2026 um servidor MCP oficial para que assistentes de IA consultem seus dados (ONSBR, 2026). Os *textos normativos* também são públicos, mas chegam ao usuário por canais pensados para leitura humana: páginas institucionais com PDFs e, no caso do PRODIST, um repositório Git público da ANEEL com o histórico de versões de cada módulo. Como a Seção 5 mostra, nem todos esses canais aceitam acesso automatizado, o que dificulta manter um acervo local sempre atualizado.

Este trabalho tem como objetivo projetar, implementar e avaliar um repositório aberto que facilite a consulta ao arcabouço regulatório do SEB, com foco na gestão da operação. As contribuições são:

1. um levantamento das fontes oficiais de normas e dados do SEB quanto à acessibilidade automatizada (dezembro de 2026);
2. um catálogo curado e versionado de 213 documentos, com glossário, roteiros de orientação para a operação e um catálogo de sinônimos que traduz a linguagem do dia a dia para a redação normativa;
3. uma ferramenta de busca local, portátil e sem dependência de serviços externos ou de modelos de linguagem, com integração aos dados abertos e a assistentes de IA via MCP;
4. uma avaliação quantitativa da recuperação de documentos, com dois conjuntos de perguntas e análise de ablação de cada componente da estratégia de consulta.

O restante do artigo está organizado assim: a Seção 2 apresenta a fundamentação; a Seção 3, os trabalhos relacionados; a Seção 4, a metodologia e a arquitetura; a Seção 5, os resultados; a Seção 6, a discussão; e a Seção 7, as conclusões.

## 2 Fundamentação

### 2.1 Arcabouço institucional e normativo

A ANEEL, instituída pela Lei nº 9.427/1996, regula e fiscaliza a geração, a transmissão, a distribuição e a comercialização de energia elétrica (BRASIL, 1996). O ONS, criado pela Lei nº 9.648/1998, coordena e controla a operação das instalações de geração e transmissão do SIN (BRASIL, 1998). A Câmara de Comercialização de Energia Elétrica (CCEE) e a Empresa de Pesquisa Energética (EPE) foram criadas em 2004 no novo modelo do setor (BRASIL, 2004a; 2004b).

Para a operação da distribuição, os documentos centrais são:

- **PRODIST**: Módulo 1 (glossário), 2 (planejamento da expansão), 3 (conexão), 4 (procedimentos operativos), 5 (medição), 6 (informações requeridas e obrigações), 7 (perdas), 8 (qualidade do fornecimento: indicadores de continuidade DEC, FEC, DIC, FIC, DMIC e DICRI, conformidade de tensão, atendimento a ocorrências emergenciais), 9 (ressarcimento de danos elétricos), 10 (sistema de informação geográfica regulatório) e 11 (fatura).
- **REN nº 1.000/2021**: direitos e deveres na prestação do serviço, incluindo prazos de ligação e religação, suspensão do fornecimento e comunicação de interrupções programadas.
- **Procedimentos de Rede**: nove módulos (relacionamento com agentes; critérios e requisitos; planejamento da operação; programação da operação; operação do sistema; avaliação da operação; integração de instalações; contratos e contabilização; indicadores), divididos em submódulos tipificados como Definição, Critérios, Requisitos, Responsabilidades, Procedimental, Metodologia, Operacional e Indicadores. A ANEEL aprova os tipos normativos; o ONS aprova os operacionais (ONS, 2026a).

A interface entre distribuidora e ONS (esquemas regionais de alívio de carga, recomposição, intervenções na Rede Básica, montantes de uso do sistema de transmissão) faz com que o gestor da distribuição também precise consultar os Procedimentos de Rede.

### 2.2 Dados abertos

A Lei de Acesso à Informação (BRASIL, 2011) e a Política de Dados Abertos do Poder Executivo federal (BRASIL, 2016) impulsionaram a publicação de dados em formato aberto. A ANEEL e o ONS adotam o CKAN, plataforma que expõe uma API REST para busca de conjuntos (`package_search`), metadados (`package_show`) e, quando o recurso está carregado no DataStore, consultas tabulares (`datastore_search`, `datastore_search_sql`) (CKAN, 2026). Os princípios FAIR (WILKINSON et al., 2016), que pedem dados localizáveis, acessíveis, interoperáveis e reutilizáveis, servem de referência para avaliar também a publicação de normativos.

### 2.3 Recuperação de informação

A recuperação lexical ranqueada por BM25 (ROBERTSON; ZARAGOZA, 2009) continua sendo uma linha de base forte e é o modelo de ranqueamento do módulo FTS5 do SQLite (SQLITE, 2026). Em português, a variação morfológica (plural, gênero, sufixos como -ção/-ções) reduz a revocação da busca literal, o que motiva o uso de radicalizadores como o RSLP (ORENGO; HUYCK, 2001). Sistemas de geração aumentada por recuperação (RAG) combinam um recuperador a um modelo de linguagem (LEWIS et al., 2020) e têm sido aplicados à regulação do setor elétrico (Seção 3). Neles, a qualidade da recuperação limita a qualidade da resposta, e a citação literal da fonte é a principal defesa contra alucinações (JI et al., 2023). O Model Context Protocol (MCP) padroniza a exposição de ferramentas e dados a assistentes de IA (ANTHROPIC, 2024).

## 3 Trabalhos relacionados

A busca por repositórios públicos no GitHub (termos “PRODIST”, “ANEEL”, “ONS”, “setor elétrico”, “RAG”, “MCP”) e na web, realizada em dezembro de 2026, identificou as iniciativas do Quadro 1.

**Quadro 1 – Iniciativas relacionadas**

| Iniciativa | Escopo | Abordagem | Diferença em relação a este trabalho |
|---|---|---|---|
| ONSBR/TIAGO-Dados-Abertos (ONS) | Dados abertos do ONS | Servidor MCP oficial com camada semântica (ODCS) e DuckDB | Trata dados, não textos normativos; complementar |
| ONSBR/DadosAbertos | Dados do ONS | Repositório colaborativo de exemplos | Sem normas |
| vgguerra/OpenEnergyRag | PRODIST, ONS, MME (12 PDFs) | RAG híbrido (denso + BM25, RRF) com citação obrigatória | Requer serviços (Qdrant, LLM); acervo pequeno; sem dados abertos |
| Raoni022/ren1000-rag | REN 1.000/2021 | Busca semântica com citação de artigo | Uma única norma |
| juliacoit/RAG-ANEEL-CEIA, alexoliveiramartins/RAG-NLP, vidal56/aneel-rag | Atos normativos da ANEEL | Pipelines RAG acadêmicos (grupo de PLN da UFG) | Foco em modelo de linguagem; sem catálogo curado |
| cdgadielsantos-stack/monitoramento-aneel | Audiências e consultas públicas | Monitoramento automatizado | Acompanha normas em discussão, não vigentes |
| mpfarias/tarifas-energia-api | Tarifas | API sobre dados da ANEEL | Domínio tarifário |
| diegonerii/Dados-Abertos-Setor-Eletrico-Brasileiro | Dados do setor | Notebooks e análises | Sem normas |

Fonte: Elaborado pelo autor (2026).

Observa-se que (i) as iniciativas sobre textos normativos priorizam RAG com modelos de linguagem e cobrem poucos documentos; (ii) nenhuma integra, em um só artefato, distribuição e Rede Básica, legislação e dados abertos; e (iii) nenhuma oferece orientação por situações de gestão da operação. O OpenEnergyRag relata recall@10 de 1,000 com busca híbrida em 25 perguntas, resultado que reforça o valor da componente lexical (BM25) na recuperação regulatória.

## 4 Metodologia e arquitetura

### 4.1 Levantamento das fontes

Para cada fonte oficial foram feitas, em 6 de dezembro de 2026, requisições a partir de um cliente automatizado que se identifica de forma transparente (`User-Agent: seb-normas/0.1`), registrando o código HTTP e o tipo de conteúdo. Quando a página oficial era montada por JavaScript (caso dos Procedimentos de Rede), a lista de documentos foi extraída de um navegador. Quando o acesso automatizado era bloqueado, verificou-se se o documento estava disponível ao público pelo navegador (caso do PRODIST), e os arquivos foram obtidos manualmente. Não se tentou contornar mecanismos anti-robô, por razões éticas e de conformidade com as condições de uso das fontes.

### 4.2 Arquitetura

O seb-normas foi implementado em Python, com apenas duas dependências obrigatórias (`pypdf` e `PyYAML`); o PyMuPDF, opcional, melhora a extração de texto dos PDFs (Seção 4.4). A Figura 1 resume os componentes.

**Figura 1 – Arquitetura do seb-normas**

```
 catalogo/*.yaml ──► seb baixar ──► acervo/originais ─┐              ┌─► CLI (seb buscar, ler, glossario, roteiro)
 navegador ────────► seb coletar ─► acervo/manual   ──┼─► seb indexar ─► indice.sqlite ─┼─► Web local (127.0.0.1)
 normas da empresa ──────────────► acervo/internos ───┘   (FTS5/BM25)                  └─► Servidor MCP
 seb baixar ─► manifesto.json (URL, data, SHA-256)      APIs CKAN ANEEL/ONS ◄─► cliente CKAN
```

Fonte: Elaborado pelo autor (2026).

### 4.3 Curadoria

O catálogo, em YAML legível e versionável com git, registra para cada documento o identificador, título, órgão, tipo, segmentos, temas, ato de aprovação, versão, vigência, página oficial e URL do arquivo. Os 164 submódulos do ONS são gerados por script a partir da página oficial de documentos vigentes, o que permite atualização periódica. O glossário traz definições resumidas, com redação própria, e a referência normativa de cada termo; valores numéricos são marcados para conferência. Os roteiros associam situações da operação (por exemplo, caracterização de dia crítico, aviso de desligamento programado, relacionamento com o ONS) aos documentos e a consultas prontas. O catálogo de sinônimos reúne 24 grupos que associam termos usados no dia a dia (“aparelho queimado”, “conta de luz”, “placa solar”, “temporal”, “trafo”) aos termos das normas (“dano elétrico” e “ressarcimento”, “fatura”, “microgeração”, “evento climático”, “transformador”). Cada grupo registra a origem: vocabulário usual do setor (20 grupos) ou motivado por erros observados na avaliação (4 grupos), distinção usada na Seção 5.3 para não superestimar o efeito dos sinônimos.

### 4.4 Extração, segmentação e indexação

O texto é extraído página a página (PDF) ou em páginas lógicas (HTML/TXT). Para PDFs, a ferramenta usa o PyMuPDF quando instalado e recorre ao `pypdf` caso contrário; ligaduras tipográficas (ﬁ, ﬂ, ﬀ) são normalizadas para as letras correspondentes. Linhas de sumário (título seguido de pontilhado e número de página) são descartadas, pois competiam no ranqueamento com o texto que descrevem. Um segmentador baseado em expressões regulares reconhece a estrutura típica dos normativos (Título, Capítulo, Seção, Anexo, “Art. N”, itens numerados “8.2.3”) e produz trechos de 350 a 1.600 caracteres, cada um associado à página inicial e ao rótulo estrutural (por exemplo, “Seção 8.1 > item 97.1” ou “Seção VIII > Art. 677”). Para não confundir frases do corpo com títulos, uma linha só é tomada como título se a palavra-chave estiver em maiúsculas ou se tiver a forma “Seção 8.1 – Título”, sem ponto final. Os trechos são indexados em uma tabela virtual FTS5 com o tokenizador `unicode61 remove_diacritics 2`, que torna a busca insensível a acentos. O índice inteiro é um único arquivo SQLite; a reindexação é incremental, guiada pelo hash SHA-256 de cada arquivo.

### 4.5 Estratégia de consulta

A consulta do usuário é convertida em expressão FTS5 em cinco etapas:

1. termos do catálogo de sinônimos são reconhecidos e substituídos por um grupo de alternativas. A expansão é de mão única: só termos do usuário disparam a expansão para os termos da norma (“aparelho queimado” → `(NEAR("aparelh"* "queimad"*, 2) OR NEAR("dano" "eletric"*, 2) OR "ressarciment"* …)`); termos que já pertencem ao vocabulário normativo não são expandidos. Expressões de várias palavras são buscadas por proximidade (`NEAR`), com radicais, o que aceita plural, gênero e palavras de ligação;
2. palavras vazias do português são removidas;
3. as demais palavras passam por radicalização leve, que remove sufixos de plural, gênero e as terminações -ção/-ções e -são/-sões e converte o radical em consulta por prefixo (por exemplo, “interrupções” → `"interrupc"*`);
4. siglas do glossário são expandidas (por exemplo, DEC → `("dec" OR "duracao equivalente")`), com suporte a siglas ambíguas como SEP;
5. a busca exige primeiro todos os termos (conjunção); se ela retornar menos resultados que o solicitado, a lista é completada, sem repetições, com os resultados da disjunção.

O ranqueamento usa BM25 com pesos 2, 3 e 1 para título, rótulo estrutural e texto. Os resultados trazem trecho destacado, documento, seção, página, aviso de vigência a conferir e link para o arquivo na página exata.

### 4.6 Integração com dados abertos e assistentes de IA

Um cliente CKAN genérico permite listar, buscar e detalhar conjuntos, consultar registros e baixar recursos da ANEEL e do ONS. O catálogo de fontes indica conjuntos recomendados para a gestão da operação (continuidade, interrupções, ocorrências emergenciais, conformidade de tensão, situação de emergência, segurança do trabalho, interrupção de carga no SIN, entre outros). O servidor MCP expõe sete ferramentas (busca nas normas, leitura de página, glossário, roteiros, catálogo, busca e consulta de dados abertos). As instruções do servidor exigem citação de documento, seção e página, e as respostas trazem apenas trechos literais.

### 4.7 Protocolo de avaliação

Foram elaborados dois conjuntos de perguntas em linguagem natural, cada pergunta associada aos documentos considerados corretos (relevância em nível de documento). O primeiro tem 30 perguntas típicas da gestão da operação, com gabarito restrito aos documentos de download automático (submódulos do ONS e dicionários de dados da ANEEL). O segundo tem 28 perguntas sobre os 11 módulos do PRODIST, com gabarito definido antes de qualquer busca a partir do escopo oficial de cada módulo.

Os experimentos usam dois acervos: (A) reprodutível, com os 171 documentos de download automático; e (B) completo, com o acervo A acrescido dos 11 módulos do PRODIST e da REN nº 1.000/2021, obtidos manualmente (183 documentos). O primeiro conjunto é avaliado nos dois acervos; o segundo, no acervo B, de modo que os módulos do PRODIST competem com os submódulos do ONS, a REN nº 1.000/2021 e os dicionários de dados.

Comparam-se quatro estratégias, todas com a etapa da alínea e da Seção 4.5: **simples** (termos literais normalizados); **léxica** (alíneas b a d: radicalização e expansão de siglas); **completa** (léxica com os sinônimos da alínea a); e **completa-domínio** (completa apenas com os 20 grupos de sinônimos de vocabulário usual, sem os motivados pela avaliação). As métricas são Recall@k (k = 1, 3, 5, 10), isto é, a fração de perguntas com ao menos um documento correto entre os k primeiros documentos distintos, e o Mean Reciprocal Rank (MRR) (MANNING; RAGHAVAN; SCHÜTZE, 2008), além da latência. Os experimentos são executados por `python ferramentas/avaliar.py` (o segundo conjunto com a opção `--perguntas perguntas_prodist.yaml`).

## 5 Resultados

### 5.1 Acessibilidade das fontes

A Tabela 1 resume o levantamento realizado em 6 de dezembro de 2026.

**Tabela 1 – Acesso automatizado às fontes oficiais**

| Fonte | Conteúdo | Resultado do acesso automatizado |
|---|---|---|
| API CKAN da ANEEL (`dadosabertos.aneel.gov.br`) | 72 conjuntos de dados | Liberado (JSON); recursos com DataStore aceitam consultas tabulares |
| API CKAN do ONS (`dados.ons.org.br`) | 89 conjuntos de dados | Liberado; arquivos em bucket S3 público (CC-BY 4.0) |
| API CKAN da CCEE | Dados de comercialização | Bloqueado (“acesso bloqueado”) |
| Procedimentos de Rede (ONS) | 164 submódulos vigentes | Lista via navegador (página dinâmica); PDFs liberados (164/164 obtidos) |
| GitLab público da ANEEL (`git.aneel.gov.br`) | PRODIST, com histórico de versões | Bloqueado a clientes automatizados, inclusive a API REST (HTTP 403, Cloudflare); público e com download livre pelo navegador (11/11 módulos verificados) |
| Biblioteca da ANEEL (`www2.aneel.gov.br/cedoc`) | Resoluções normativas | Bloqueado (HTTP 403) |
| Planalto (`planalto.gov.br`) | Leis e decretos | Conexão encerrada pelo servidor |

Fonte: Elaborado pelo autor (2026).

O GitLab da ANEEL merece destaque: a pasta de cada módulo do PRODIST mantém todas as versões históricas (no Módulo 8, 15 arquivos, da v0, aprovada pela REN nº 345/2008, à v14, aprovada pela REN nº 1.137/2025), o que o torna uma fonte valiosa para análise da evolução regulatória.

### 5.2 Acervo e desempenho de indexação

O catálogo resultante contém 213 documentos: 11 módulos do PRODIST, 6 resoluções normativas, 3 procedimentos regulatórios, 9 módulos e 164 submódulos dos Procedimentos de Rede, o Manual de Procedimentos da Operação, 10 leis e decretos, a NR-10, as regras de comercialização da CCEE e 7 dicionários de dados da ANEEL, além de 51 termos de glossário, 16 roteiros e 24 grupos de sinônimos. O acervo A reuniu 171 documentos, 1.719 páginas e 4.793 trechos; o acervo B, 183 documentos, 2.177 páginas e 6.401 trechos. A indexação completa do acervo B levou 6,9 s em um computador pessoal com Windows 11, e o índice ocupa 14 MB (os PDFs originais, 42 MB).

Três problemas de extração e segmentação foram encontrados e corrigidos durante o trabalho. Primeiro, no PDF da REN nº 1.000/2021, o `pypdf` descartava todas as ocorrências da ligadura “ti” (restou 1 ocorrência em 108 páginas, contra 2.086 extraídas pelo PyMuPDF) e mantinha 852 ligaduras “ﬁ”/“ﬂ” como caracteres especiais, o que tornava inacessíveis à busca palavras como “normativas” e “partir”; nos demais documentos verificados, as duas bibliotecas extraíram o mesmo texto. Segundo, linhas de sumário dominavam consultas curtas: “corte manual de carga” retornava em primeiro lugar o sumário do Submódulo 2.5-CR, e a filtragem dessas linhas eliminou cerca de 7,5% dos trechos da primeira versão do acervo. Terceiro, frases do corpo iniciadas por “Módulo 1 do PRODIST, inclusive…” eram tomadas como títulos de seção, erro corrigido pela regra descrita na Seção 4.4.

### 5.3 Qualidade da recuperação

A Tabela 2 apresenta as métricas do primeiro conjunto nos acervos A e B, e a Tabela 3, as do conjunto do PRODIST.

**Tabela 2 – Recuperação no conjunto da operação (30 perguntas)**

| Acervo e estratégia | R@1 | R@3 | R@5 | R@10 | MRR | Latência mediana (ms) |
|---|---|---|---|---|---|---|
| A – Simples | 0,567 | 0,800 | 0,867 | 0,900 | 0,704 | 11,2 |
| A – Léxica | 0,633 | 0,867 | 0,900 | 0,900 | 0,754 | 13,2 |
| A – Completa-domínio | 0,633 | 0,867 | 0,900 | 0,900 | 0,754 | 14,3 |
| A – Completa | 0,700 | 0,933 | 0,967 | 0,967 | 0,818 | 13,9 |
| B – Simples | 0,533 | 0,867 | 0,867 | 0,900 | 0,684 | 12,3 |
| B – Léxica | 0,600 | 0,867 | 0,867 | 0,900 | 0,719 | 17,9 |
| B – Completa-domínio | 0,600 | 0,867 | 0,867 | 0,900 | 0,719 | 18,3 |
| B – Completa | 0,633 | 0,933 | 0,933 | 0,967 | 0,767 | 18,6 |

Fonte: Elaborado pelo autor (2026). Resultados por pergunta em `avaliacao/resultados_reprodutivel.md` e `avaliacao/resultados_com_prodist.md`.

**Tabela 3 – Recuperação no conjunto do PRODIST (28 perguntas, acervo B)**

| Estratégia | R@1 | R@3 | R@5 | R@10 | MRR | Latência mediana (ms) |
|---|---|---|---|---|---|---|
| Simples | 0,643 | 0,821 | 0,857 | 0,964 | 0,743 | 11,7 |
| Léxica | 0,643 | 0,857 | 0,893 | 0,964 | 0,757 | 15,6 |
| Completa-domínio | 0,643 | 0,857 | 0,929 | 0,964 | 0,759 | 15,9 |
| Completa | 0,679 | 0,893 | 0,929 | 0,964 | 0,785 | 16,3 |

Fonte: Elaborado pelo autor (2026). Resultados por pergunta em `avaliacao/resultados_prodist.md`.

**Radicalização e siglas.** A estratégia léxica foi igual ou superior à simples em todas as métricas dos três cenários, com ganho de MRR de 5,0 pontos percentuais no acervo A, 3,5 no B e 1,4 no PRODIST. O ganho não é uniforme por pergunta: no primeiro conjunto, a posição do primeiro documento correto melhorou em 5 perguntas e piorou em 5; no PRODIST, melhorou em 3 e piorou em 2. As melhorias vieram de flexões morfológicas (“requisitos para o centro de operação”, “requisitos de proteção e teleproteção”) e da expansão de siglas (“apuração do MUST”); as pioras, de radicais genéricos (“falhas” → `"falh"*`), que diluem o ranqueamento em documentos longos de critérios e requisitos.

**Sinônimos.** Os sinônimos de vocabulário usual (completa-domínio) foram neutros nos dois conjuntos: resultados idênticos à estratégia léxica no primeiro e ganho de 0,2 ponto de MRR no PRODIST. Isso é esperado, pois as perguntas foram redigidas majoritariamente na linguagem das normas. A estratégia completa obteve os melhores números (MRR de 0,818 no acervo A e de 0,785 no PRODIST), mas o ganho sobre a léxica concentrou-se em três perguntas atendidas por grupos motivados pela própria avaliação (“operação remota de subestações”, da 12ª à 1ª posição no acervo A; “significado dos termos técnicos”, de não recuperada à 1ª; e “ressarcimento de aparelho queimado”, da 4ª à 1ª), razão pela qual esse ganho deve ser lido como limite superior, e não como estimativa de desempenho. Em consultas formuladas em linguagem cotidiana, fora dos conjuntos de avaliação, o efeito é visível: “prazo para pagar aparelho queimado” retornava um submódulo do ONS sobre apuração de indisponibilidades e passou a retornar o PRODIST Módulo 9 (ressarcimento de danos elétricos).

**Decisões guiadas pela medição.** Duas escolhas de projeto resultaram da avaliação. A primeira versão do catálogo expandia os sinônimos nos dois sentidos; nesse caso, os grupos de vocabulário usual reduziram o MRR do primeiro conjunto no acervo B de 0,713 para 0,680, porque termos normativos como “interrupção” e “centro de operação” passavam a aceitar expressões coloquiais que não ocorrem nos documentos. A expansão de mão única eliminou essa perda. A segunda foi o complemento da conjunção pela disjunção (alínea e da Seção 4.5): antes, a disjunção só era usada quando a conjunção não retornava nada, e uma conjunção com um único trecho ocultava documentos relevantes. O complemento elevou o Recall@10 da estratégia léxica de 0,893 para 0,964 no PRODIST e de 0,867 para 0,900 no primeiro conjunto (acervo B), ao custo de uma segunda consulta ao índice: a latência mediana passou de 3–10 ms para 11–19 ms, ainda imperceptível para o usuário.

**Efeito do acervo e erros remanescentes.** Todas as estratégias tiveram desempenho menor no acervo B que no A, pois documentos novos, sem julgamento de relevância, passam a ocupar as primeiras posições: o PRODIST Módulo 4 para “corte manual de carga solicitado pelo ONS às distribuidoras” e o Módulo 6 para “alertas meteorológicos para a operação”, ambos plausivelmente relevantes. Trata-se do viés conhecido de julgamentos de relevância incompletos (MANNING; RAGHAVAN; SCHÜTZE, 2008), que justifica avaliar cada domínio com gabarito próprio, como no conjunto do PRODIST. Nesse conjunto, a estratégia completa encontrou o módulo correto entre os dez primeiros documentos em 27 das 28 perguntas. A exceção ilustra a mudança de vocabulário regulatório: “etapas e prazos do parecer de acesso para conexão” não recuperou o Módulo 3 porque a expressão “parecer de acesso”, usual antes da consolidação normativa de 2021, não aparece na versão vigente do módulo, que trata do “orçamento da conexão”. Os demais erros também são lacunas de vocabulário entre a pergunta e a redação normativa, caso típico em que a busca densa (por similaridade semântica) complementa a lexical.

### 5.4 Exemplos de uso na operação

O Quadro 2 ilustra respostas obtidas com a estratégia completa no acervo B, com o trecho localizado (resumido) e sua origem.

**Quadro 2 – Exemplos de consultas**

| Consulta | Primeiro resultado (documento, item, página) | Conteúdo localizado (resumo) |
|---|---|---|
| `corte manual de carga` | Submódulo 2.5-CR, item 5.2.1, p. 9 | Critérios do Plano de Corte Manual de Carga (PCMC) dos agentes de distribuição |
| `ERAC subfrequência` | Submódulo 2.3-CR, item 2.4.8.2, p. 28 | Critérios de dimensionamento do ERAC (estabilização da frequência e frequência mínima de referência) |
| `tempo médio de deslocamento` | PRODIST Módulo 8, Seção 8.2, p. 37 | Definição e cálculo do TMD da equipe de atendimento de emergência |
| `prazo regularização tensão reclamação` | PRODIST Módulo 8, Seção 8.1, item 97.1, p. 31 | Após reclamação de nível de tensão, comunicar ao usuário o resultado da medição e as providências em até 15 dias |
| `dia crítico` (filtro `prodist-m8`) | PRODIST Módulo 8, Seção 8.2, p. 43 | Desagregação de DEC/FEC por origem, distinguindo interrupções em dia crítico |
| `religação prazo área urbana` | REN nº 1.000/2021, Seção VI, p. 56 | Prazos de religação normal: 24 horas em área urbana e 48 horas em área rural |
| `prazo para pagar aparelho queimado` | PRODIST Módulo 9, Seção 9.1, item 13.1, p. 3 | Prazos da solicitação de ressarcimento de danos elétricos, incluindo o limite de 90 dias da data provável da ocorrência |
| `poda vegetação` | PRODIST Módulo 4, Seção 4.7, item 98.1, p. 20 | Conteúdo exigido sobre inspeções e podas preventivas |
| `evento climático plano de contingência` | PRODIST Módulo 4, Seção 4.11, p. 28 | Objetivo e conteúdo do plano de contingência da distribuidora |

Fonte: Elaborado pelo autor (2026).

Os roteiros complementam a busca quando o gestor não sabe por onde começar. Por exemplo, o roteiro “situação de emergência” aponta os Módulos 4, 6 e 8 do PRODIST e a REN nº 1.137/2025, sugere uma consulta pronta e indica o conjunto de dados abertos `evento-situacao-de-emergencia` da ANEEL.

## 6 Discussão

**Disponibilidade pública e acesso programático.** O levantamento não indica falta de transparência: os textos normativos são públicos e gratuitos. A ANEEL vai além da publicação em páginas institucionais e mantém o PRODIST em um repositório Git público (`git.aneel.gov.br/publico/centralconteudo`), com o histórico completo de versões de cada módulo. Qualquer pessoa consulta e baixa os arquivos pelo navegador; neste trabalho, os 11 módulos vigentes foram verificados por esse meio. A diferença observada está em outro plano, o do *acesso programático*. Os dados abertos (APIs CKAN da ANEEL e do ONS) e os Procedimentos de Rede aceitam clientes automatizados, enquanto o GitLab da ANEEL (inclusive sua API REST e os links diretos para os arquivos), a biblioteca de resoluções e o portal da legislação federal respondem com bloqueio a esses clientes. Na prática, quem quer manter um acervo atualizado precisa de um passo manual justamente para os documentos de maior uso na distribuição: o PRODIST, que define DEC e FEC, e a REN nº 1.000/2021, que fixa prazos. A proteção anti-robô é legítima para preservar a infraestrutura, e a ferramenta não a contorna. À luz da LAI e dos princípios FAIR, porém, a infraestrutura que a ANEEL já mantém permitiria fechar essa lacuna com pouco esforço: liberar a leitura da API do GitLab a clientes identificados, com limite de taxa ou token, ou publicar no portal CKAN um índice dos normativos vigentes com seus links. O ONS, ao publicar os Procedimentos de Rede com acesso direto aos PDFs e ao manter um servidor MCP para seus dados, mostra que esse modelo é viável no setor.

**Busca lexical como base.** A estratégia proposta melhora a busca literal sem qualquer modelo de linguagem, roda em computador comum e devolve o trecho literal com página. O catálogo de sinônimos atenua a lacuna de vocabulário entre a pergunta do gestor e a redação normativa, mas a avaliação mostrou seus limites: ele só ajuda quando a consulta usa termos que foram previstos, e expandir termos normativos em direção à linguagem coloquial prejudica a precisão. A lacuna é também temporal: a terminologia muda com a regulação, como no caso de “parecer de acesso” e “orçamento da conexão”, e um catálogo de sinônimos precisa acompanhar essas mudanças. A busca densa ou híbrida pode reduzir essa lacuna sem curadoria manual (CORMACK; CLARKE; BÜTTCHER, 2009). Por isso o seb-normas exporta os trechos em JSONL e expõe o índice via MCP, servindo de camada de recuperação auditável para sistemas RAG.

**Qualidade da extração.** A perda silenciosa da ligadura “ti” na REN nº 1.000/2021 mostra que a qualidade da recuperação depende de uma etapa anterior à busca e raramente avaliada: a extração do texto. O documento era indexado sem erro aparente, mas parte de suas palavras não podia ser encontrada. Recomenda-se que acervos regulatórios verifiquem a extração de cada documento, por exemplo comparando bibliotecas ou a frequência de sequências comuns do idioma, antes de avaliar a busca.

**Vigência e responsabilidade.** Nenhuma ferramenta substitui a verificação da versão vigente no órgão emissor. O catálogo registra ato e versão, marca itens a conferir, e o manifesto guarda URL, data e hash de cada arquivo, o que permite saber exatamente qual versão fundamentou uma consulta.

**Limitações.** (i) Os dois conjuntos de avaliação (30 e 28 perguntas) foram elaborados no âmbito deste trabalho, sem validação por especialistas independentes, com relevância em nível de documento; há risco de viés favorável a termos presentes nos títulos e no glossário, cuja curadoria também foi feita no âmbito deste trabalho. (ii) Os documentos de maior interesse para a distribuição (PRODIST e REN nº 1.000/2021) exigem download manual, de modo que o acervo B não é reprodutível de forma automática; além disso, o arquivo da REN nº 1.000/2021 indexado corresponde ao texto original de 2021, sem as alterações posteriores consolidadas no texto compilado. (iii) Quatro dos 24 grupos de sinônimos foram motivados por erros observados nos próprios conjuntos de avaliação; seu efeito foi isolado na variante completa-domínio, mas uma estimativa sem viés exige perguntas novas, redigidas por terceiros. (iv) PDFs digitalizados sem camada de texto exigem OCR, não incluído. (v) O segmentador baseado em regras pode errar rótulos em documentos de leiaute atípico.

## 7 Conclusão

Este trabalho apresentou o seb-normas, um repositório aberto que reúne catálogo curado, glossário, roteiros, busca em texto integral e acesso a dados abertos do Setor Elétrico Brasileiro, voltado à gestão da operação. O levantamento evidenciou que os textos normativos do setor são públicos, e o PRODIST inclusive versionado em Git pela ANEEL, mas que parte das fontes não aceita clientes automatizados. Isso justifica a abordagem híbrida adotada: download automático quando permitido e coleta manual pelo navegador quando necessário, com rastreabilidade por versão e hash. Na avaliação, a radicalização com expansão de siglas foi igual ou superior à busca literal em todas as métricas dos três cenários (MRR de 0,754 contra 0,704 no acervo reprodutível), e o complemento da conjunção pela disjunção elevou o Recall@10 a 0,964 no conjunto do PRODIST, com latência inferior a 20 ms e sem dependência de serviços externos. Os sinônimos de vocabulário usual foram neutros nas perguntas redigidas em linguagem normativa e úteis em consultas coloquiais, desde que a expansão seja de mão única. Também se verificou que acrescentar documentos ao acervo sem ampliar o gabarito distorce a avaliação, e que falhas de extração de texto podem tornar partes de um documento invisíveis à busca, o que reforça a necessidade de conjuntos de teste por domínio e de verificação da extração.

Como trabalhos futuros, propõem-se: (i) avaliação com gestores da operação de distribuidoras, com perguntas e julgamentos de relevância independentes; (ii) recuperação híbrida (lexical + densa) e reordenação, comparada ao catálogo de sinônimos; (iii) acompanhamento automático de novas versões e de consultas públicas da ANEEL; (iv) inclusão das regras de comercialização da CCEE e dos procedimentos tarifários; e (v) extração estruturada de prazos e limites regulatórios em tabelas consultáveis.

## Disponibilidade

Código, catálogo, conjunto de avaliação e scripts: https://github.com/Janderson-eng/seb-normas (licença MIT). Os documentos normativos e os dados pertencem aos órgãos emissores e são obtidos por cada usuário nas fontes oficiais.

## Referências

ANEEL – AGÊNCIA NACIONAL DE ENERGIA ELÉTRICA. **Procedimentos de Distribuição de Energia Elétrica no Sistema Elétrico Nacional – PRODIST**. Brasília: ANEEL, 2026. Disponível em: https://www.gov.br/aneel/pt-br/centrais-de-conteudos/procedimentos-regulatorios/prodist. Acesso em: 6 dez. 2026.

ANEEL – AGÊNCIA NACIONAL DE ENERGIA ELÉTRICA. **Resolução Normativa nº 956, de 2021**. Estabelece os Procedimentos de Distribuição de Energia Elétrica no Sistema Elétrico Nacional – PRODIST. Brasília: ANEEL, 2021a.

ANEEL – AGÊNCIA NACIONAL DE ENERGIA ELÉTRICA. **Resolução Normativa nº 1.000, de 2021**. Estabelece as Regras de Prestação do Serviço Público de Distribuição de Energia Elétrica. Brasília: ANEEL, 2021b.

ANEEL – AGÊNCIA NACIONAL DE ENERGIA ELÉTRICA. **FAQ – Resolução Normativa nº 1.137/2025**. Brasília: ANEEL, 2025. Disponível em: https://www.gov.br/aneel/pt-br/acesso-a-informacao/perguntas-frequentes/faq-resolucao-normativa-no-1-137-2025/. Acesso em: 6 dez. 2026.

ANEEL – AGÊNCIA NACIONAL DE ENERGIA ELÉTRICA. **Portal de Dados Abertos da ANEEL**. Brasília: ANEEL, 2026. Disponível em: https://dadosabertos.aneel.gov.br. Acesso em: 6 dez. 2026.

ANTHROPIC. **Model Context Protocol: specification**. 2024. Disponível em: https://modelcontextprotocol.io. Acesso em: 6 dez. 2026.

BRASIL. **Lei nº 9.427, de 26 de dezembro de 1996**. Institui a Agência Nacional de Energia Elétrica – ANEEL e disciplina o regime das concessões de serviços públicos de energia elétrica. Brasília, DF: Presidência da República, 1996.

BRASIL. **Lei nº 9.648, de 27 de maio de 1998**. Altera dispositivos das Leis nº 3.890-A/1961, nº 8.666/1993, nº 8.987/1995, nº 9.074/1995 e nº 9.427/1996 e autoriza o Poder Executivo a promover a reestruturação da Eletrobras. Brasília, DF: Presidência da República, 1998.

BRASIL. **Lei nº 10.848, de 15 de março de 2004**. Dispõe sobre a comercialização de energia elétrica. Brasília, DF: Presidência da República, 2004a.

BRASIL. **Lei nº 10.847, de 15 de março de 2004**. Autoriza a criação da Empresa de Pesquisa Energética – EPE. Brasília, DF: Presidência da República, 2004b.

BRASIL. **Lei nº 12.527, de 18 de novembro de 2011**. Regula o acesso a informações. Brasília, DF: Presidência da República, 2011.

BRASIL. **Decreto nº 8.777, de 11 de maio de 2016**. Institui a Política de Dados Abertos do Poder Executivo federal. Brasília, DF: Presidência da República, 2016.

BRASIL. **Lei nº 14.300, de 6 de janeiro de 2022**. Institui o marco legal da microgeração e minigeração distribuída. Brasília, DF: Presidência da República, 2022.

CKAN. **API guide**. Open Knowledge Foundation, 2026. Disponível em: https://docs.ckan.org/en/latest/api/. Acesso em: 6 dez. 2026.

CORMACK, G. V.; CLARKE, C. L. A.; BÜTTCHER, S. Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. In: INTERNATIONAL ACM SIGIR CONFERENCE ON RESEARCH AND DEVELOPMENT IN INFORMATION RETRIEVAL, 32., 2009, Boston. **Proceedings** [...]. New York: ACM, 2009. p. 758-759.

JI, Z. et al. Survey of hallucination in natural language generation. **ACM Computing Surveys**, v. 55, n. 12, p. 1-38, 2023.

LEWIS, P. et al. Retrieval-augmented generation for knowledge-intensive NLP tasks. In: ADVANCES IN NEURAL INFORMATION PROCESSING SYSTEMS, 33., 2020. **Proceedings** [...]. 2020. p. 9459-9474.

MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. **Introduction to information retrieval**. Cambridge: Cambridge University Press, 2008.

ONS – OPERADOR NACIONAL DO SISTEMA ELÉTRICO. **Procedimentos de Rede: o que são**. Rio de Janeiro: ONS, 2026a. Disponível em: https://www.ons.org.br/paginas/sobre-o-ons/procedimentos-de-rede/o-que-sao. Acesso em: 6 dez. 2026.

ONS – OPERADOR NACIONAL DO SISTEMA ELÉTRICO. **Procedimentos de Rede vigentes**. Rio de Janeiro: ONS, 2026b. Disponível em: https://www.ons.org.br/paginas/sobre-o-ons/procedimentos-de-rede/vigentes. Acesso em: 6 dez. 2026.

ONS – OPERADOR NACIONAL DO SISTEMA ELÉTRICO. **Portal de Dados Abertos do ONS**. Rio de Janeiro: ONS, 2026c. Disponível em: https://dados.ons.org.br. Acesso em: 6 dez. 2026.

ONSBR. **TIAGO-Dados-Abertos: servidor MCP oficial do dados.ons.org.br**. GitHub, 2026. Disponível em: https://github.com/ONSBR/TIAGO-Dados-Abertos. Acesso em: 6 dez. 2026.

ORENGO, V. M.; HUYCK, C. A stemming algorithm for the Portuguese language. In: INTERNATIONAL SYMPOSIUM ON STRING PROCESSING AND INFORMATION RETRIEVAL (SPIRE), 8., 2001, Laguna de San Rafael. **Proceedings** [...]. IEEE, 2001. p. 186-193.

ROBERTSON, S.; ZARAGOZA, H. The probabilistic relevance framework: BM25 and beyond. **Foundations and Trends in Information Retrieval**, v. 3, n. 4, p. 333-389, 2009.

SQLITE. **SQLite FTS5 extension**. 2026. Disponível em: https://www.sqlite.org/fts5.html. Acesso em: 6 dez. 2026.

VGGUERRA. **OpenEnergyRag: citation-first RAG over Brazilian electricity-sector regulations**. GitHub, 2026. Disponível em: https://github.com/vgguerra/OpenEnergyRag. Acesso em: 6 dez. 2026.

WILKINSON, M. D. et al. The FAIR guiding principles for scientific data management and stewardship. **Scientific Data**, v. 3, 160018, 2016.
