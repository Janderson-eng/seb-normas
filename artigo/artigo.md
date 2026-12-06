# seb-normas: um acervo aberto, local e pesquisável de normas e dados abertos do Setor Elétrico Brasileiro para apoio à gestão da operação

*seb-normas: an open, local and searchable collection of Brazilian power sector regulations and open data to support operations management*

**Autoria:** Janderson Derick Nobre Bernardo, engenheiro eletricista, especialista em automação de subestações · Âmbar Energia, Roraima (RR) · janderson.bernardo@ambarenergia-rr.com.br

---

## Resumo

A gestão da operação de sistemas de distribuição de energia elétrica no Brasil exige consulta frequente a um arcabouço normativo extenso e em revisão contínua: os onze módulos dos Procedimentos de Distribuição (PRODIST), as resoluções normativas da Agência Nacional de Energia Elétrica (ANEEL), em especial a REN nº 1.000/2021, os Procedimentos de Rede do Operador Nacional do Sistema Elétrico (ONS) e a legislação setorial. Este trabalho apresenta o seb-normas, um repositório de código aberto que reúne um catálogo curado de 213 documentos normativos com versão, ato e origem oficial, um glossário operacional de 51 termos, 16 roteiros de orientação para situações típicas da operação, um motor de busca em texto integral baseado em SQLite FTS5 e BM25 com radicalização leve do português e expansão de siglas, além de clientes para as APIs de dados abertos da ANEEL e do ONS, interface web local e servidor Model Context Protocol (MCP) para assistentes de IA. O levantamento das fontes mostrou que todos os textos normativos são públicos, inclusive o PRODIST, mantido pela ANEEL em repositório Git com histórico de versões, mas que o acesso programático é desigual: as APIs de dados abertos (CKAN) da ANEEL e do ONS e os 164 submódulos vigentes dos Procedimentos de Rede aceitam clientes automatizados, enquanto o repositório do PRODIST, a biblioteca de resoluções da ANEEL e o portal da legislação federal só permitem download manual pelo navegador. A avaliação com 30 perguntas de gestão da operação mostrou que a estratégia proposta de consulta elevou o MRR de 0,727 para 0,743 e o Recall@5 de 0,833 para 0,867 em relação à busca literal no acervo de download automático; com 10 dos 11 módulos do PRODIST acrescentados ao acervo, as duas estratégias empataram (MRR de 0,687 e 0,685), efeito atribuído a julgamentos de relevância incompletos para os novos documentos. Em um segundo conjunto, com 26 perguntas sobre o PRODIST e gabarito definido antes das buscas, a estratégia proposta elevou o MRR de 0,775 para 0,809 e o Recall@5 de 0,846 para 0,923. A latência mediana ficou abaixo de 8 ms em computador pessoal. Conclui-se que um acervo local, rastreável e independente de modelos de linguagem é viável e útil como camada de base para a consulta regulatória, e recomenda-se que a ANEEL libere o acesso programático ao repositório versionado que já mantém.

**Palavras-chave:** setor elétrico; regulação; PRODIST; Procedimentos de Rede; dados abertos; recuperação de informação; operação da distribuição.

## Abstract

Operations management in Brazilian power distribution requires frequent consultation of a large and continuously revised regulatory framework: the eleven modules of the Distribution Procedures (PRODIST), the normative resolutions of the National Electric Energy Agency (ANEEL), the Grid Procedures of the National System Operator (ONS) and sector legislation. This paper presents seb-normas, an open-source repository combining a curated catalog of 213 regulatory documents with version, legal act and official source, an operational glossary, guidance scenarios for typical operations situations, a full-text search engine based on SQLite FTS5 and BM25 with light Portuguese stemming and acronym expansion, clients for ANEEL and ONS open data APIs, a local web interface and a Model Context Protocol (MCP) server. The source survey showed that all regulatory texts are public, including PRODIST, which ANEEL maintains in a Git repository with full version history, but programmatic access is uneven: open data APIs and the 164 current ONS Grid Procedures submodules accept automated clients, whereas the PRODIST repository, ANEEL's resolution library and the federal legislation portal only allow manual download through a browser. In an evaluation with 30 operations management questions, the proposed query strategy raised MRR from 0.727 to 0.743 and Recall@5 from 0.833 to 0.867 compared with literal search on the automatically downloadable collection; with 10 of the 11 PRODIST modules added, both strategies tied (MRR 0.687 and 0.685), attributed to incomplete relevance judgments for the new documents. On a second set of 26 PRODIST questions, with answers fixed before any search, the proposed strategy raised MRR from 0.775 to 0.809 and Recall@5 from 0.846 to 0.923. Median latency stayed below 8 ms on a personal computer.

**Keywords:** power sector; regulation; PRODIST; Grid Procedures; open data; information retrieval; distribution operations.

---

## 1 Introdução

O Setor Elétrico Brasileiro (SEB) é regulado por um conjunto de normas de natureza e origem diversas. Na distribuição, a ANEEL estabelece os Procedimentos de Distribuição (PRODIST), organizados em onze módulos aprovados pela Resolução Normativa (REN) nº 956/2021, e as Regras de Prestação do Serviço Público de Distribuição, consolidadas na REN nº 1.000/2021. Na transmissão e na geração, a coordenação e o controle da operação do Sistema Interligado Nacional (SIN) seguem os Procedimentos de Rede do ONS, cuja estrutura atual, organizada em nove módulos por macroprocesso, foi aprovada pela REN nº 903/2020 (ONS, 2026a). Somam-se a esse quadro as leis que estruturam o setor (BRASIL, 1996; 1998; 2004a; 2022), os procedimentos de regulação tarifária, as regras de comercialização e as normas de segurança do trabalho.

Esse arcabouço muda com frequência. Em 2025, por exemplo, a REN nº 1.137/2025, que trata de poda de vegetação e de comunicação em eventos climáticos severos, alterou de uma só vez os Módulos 1, 4, 6 e 8 do PRODIST (ANEEL, 2025). Entre os 164 submódulos vigentes dos Procedimentos de Rede levantados neste trabalho, há revisões datadas de 2020 a 2026. Para coordenadores e gerentes da operação, que precisam responder rapidamente a perguntas como “o que caracteriza um dia crítico?”, “qual a antecedência para avisar um desligamento programado?” ou “quem elabora o relatório de análise de perturbação?”, encontrar o trecho certo na versão vigente é uma tarefa recorrente e custosa.

Há, ao mesmo tempo, avanços na disponibilização de dados: a ANEEL e o ONS mantêm portais de dados abertos com APIs padronizadas (CKAN), e o ONS publicou em 2026 um servidor MCP oficial para que assistentes de IA consultem seus dados (ONSBR, 2026). Os *textos normativos* também são públicos, mas chegam ao usuário por canais pensados para leitura humana: páginas institucionais com PDFs e, no caso do PRODIST, um repositório Git público da ANEEL com o histórico de versões de cada módulo. Como a Seção 5 mostra, nem todos esses canais aceitam acesso automatizado, o que dificulta manter um acervo local sempre atualizado.

Este trabalho tem como objetivo projetar, implementar e avaliar um repositório aberto que facilite a consulta ao arcabouço regulatório do SEB, com foco na gestão da operação. As contribuições são:

1. um levantamento das fontes oficiais de normas e dados do SEB quanto à acessibilidade automatizada (dezembro de 2026);
2. um catálogo curado e versionado de 213 documentos, com glossário e roteiros de orientação orientados à operação;
3. uma ferramenta de busca local, portátil e sem dependência de serviços externos ou de modelos de linguagem, com integração aos dados abertos e a assistentes de IA via MCP;
4. uma avaliação quantitativa reprodutível da recuperação de documentos.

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

O seb-normas foi implementado em Python, com apenas duas dependências obrigatórias (`pypdf` e `PyYAML`). A Figura 1 resume os componentes.

**Figura 1 – Arquitetura do seb-normas**

```
 catalogo/*.yaml ──► baixar ──► acervo/originais ─┐            ┌─► CLI  (seb buscar, ler, glossario, roteiro)
 (normas, glossário,    │      acervo/manual  ────┼─► indexar ─► indice.sqlite ─┼─► Web local (127.0.0.1)
  roteiros, fontes)     │      acervo/internos ───┘  (FTS5/BM25)               └─► Servidor MCP (assistentes de IA)
                        └─► manifesto.json (URL, data, SHA-256)
 APIs CKAN ANEEL / ONS ◄────────────── cliente CKAN ◄──── seb dados / Web / MCP
```

Fonte: Elaborado pelo autor (2026).

### 4.3 Curadoria

O catálogo, em YAML legível e versionável com git, registra para cada documento o identificador, título, órgão, tipo, segmentos, temas, ato de aprovação, versão, vigência, página oficial e URL do arquivo. Os 164 submódulos do ONS são gerados por script a partir da página oficial de documentos vigentes, o que permite atualização periódica. O glossário traz definições resumidas, com redação própria, e a referência normativa de cada termo; valores numéricos são marcados para conferência. Os roteiros associam situações da operação (por exemplo, caracterização de dia crítico, aviso de desligamento programado, relacionamento com o ONS) aos documentos e a consultas prontas.

### 4.4 Extração, segmentação e indexação

O texto é extraído página a página (PDF) ou em páginas lógicas (HTML/TXT). Um segmentador baseado em expressões regulares reconhece a estrutura típica dos normativos (Título, Capítulo, Seção, Anexo, “Art. N”, itens numerados “8.2.3”) e produz trechos de 350 a 1.600 caracteres, cada um associado à página inicial e ao rótulo estrutural (por exemplo, “CAPÍTULO III > Art. 362”). Os trechos são indexados em uma tabela virtual FTS5 com o tokenizador `unicode61 remove_diacritics 2`, que torna a busca insensível a acentos. O índice inteiro é um único arquivo SQLite; a reindexação é incremental, guiada pelo hash SHA-256 de cada arquivo.

### 4.5 Estratégia de consulta

A consulta do usuário é convertida em expressão FTS5 em quatro passos: (i) remoção de palavras vazias do português; (ii) radicalização leve, por remoção de sufixos de plural, gênero e das terminações -ção/-ções, -são/-sões, convertendo o radical em consulta por prefixo (por exemplo, “interrupções” → `"interrupc"*`); (iii) expansão de siglas pelo glossário (por exemplo, DEC → `("dec" OR "duracao equivalente")`), com suporte a siglas ambíguas como SEP; e (iv) conjunção de todos os termos, com recurso automático à disjunção quando a conjunção não retorna resultados. O ranqueamento usa BM25 com pesos 2, 3 e 1 para título, rótulo estrutural e texto. Os resultados trazem trecho destacado, documento, seção, página, aviso de vigência a conferir e link para o arquivo na página exata.

### 4.6 Integração com dados abertos e assistentes de IA

Um cliente CKAN genérico permite listar, buscar e detalhar conjuntos, consultar registros e baixar recursos da ANEEL e do ONS. O catálogo de fontes indica conjuntos recomendados para a gestão da operação (continuidade, interrupções, ocorrências emergenciais, conformidade de tensão, situação de emergência, segurança do trabalho, interrupção de carga no SIN, entre outros). O servidor MCP expõe sete ferramentas (busca nas normas, leitura de página, glossário, roteiros, catálogo, busca e consulta de dados abertos). As instruções do servidor exigem citação de documento, seção e página, e as respostas trazem apenas trechos literais.

### 4.7 Protocolo de avaliação

Foram elaborados dois conjuntos de perguntas. O primeiro tem 30 perguntas em linguagem natural, típicas da gestão da operação, cada uma associada ao conjunto de documentos considerados corretos (relevância em nível de documento). Para garantir reprodutibilidade, o conjunto se restringe aos documentos de download automático: os submódulos do ONS e os dicionários de dados da ANEEL. Comparam-se duas estratégias sobre o mesmo índice: **simples** (termos literais normalizados, sem radicalização nem expansão, com o mesmo recurso conjunção → disjunção) e **completa** (Seção 4.5). As métricas são Recall@k (k = 1, 3, 5, 10), isto é, a fração de perguntas com ao menos um documento correto entre os k primeiros documentos distintos, e o Mean Reciprocal Rank (MRR) (MANNING; RAGHAVAN; SCHÜTZE, 2008), além da latência. O segundo tem 28 perguntas sobre os 11 módulos do PRODIST, com gabarito definido antes de qualquer busca a partir do escopo oficial de cada módulo (Seção 5.3). Os experimentos são executados por `python ferramentas/avaliar.py` (o segundo com a opção `--perguntas perguntas_prodist.yaml`).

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

O catálogo resultante contém 213 documentos: 11 módulos do PRODIST, 6 resoluções normativas, 3 procedimentos regulatórios, 9 módulos e 164 submódulos dos Procedimentos de Rede, o Manual de Procedimentos da Operação, 10 leis e decretos, a NR-10, as regras de comercialização da CCEE e 7 dicionários de dados da ANEEL, além de 51 termos de glossário e 16 roteiros. Somente com as fontes de download automático, o acervo indexado reuniu 171 documentos, 1.719 páginas e 4.926 trechos; com 10 dos 11 módulos do PRODIST (obtidos manualmente pelo navegador; faltou o Módulo 3), 181 documentos, 2.028 páginas e 5.695 trechos. A indexação completa levou cerca de 26 s em um computador pessoal com Windows 11, e o índice ocupa 7,1 MB (os PDFs originais, 29 MB). A filtragem de linhas de sumário reduziu o número de trechos do acervo automático de 5.329 para 4.927 e eliminou resultados espúrios (por exemplo, a consulta “corte manual de carga” deixou de retornar o sumário do Submódulo 2.5 em primeiro lugar e passou a retornar o item 3.5 do Submódulo 5.7-OP, “Gerenciamento da carga”). No PRODIST, o segmentador inicialmente tomava frases do corpo iniciadas por “Módulo 1 do PRODIST, inclusive…” como títulos; a regra foi restringida a palavras-chave em maiúsculas ou a linhas curtas sem ponto final, e os trechos passaram a ser rotulados corretamente (por exemplo, “Seção 8.1 > item 97.1”). Essa correção custou uma pergunta em R@1 no acervo do ONS (de 0,667 para 0,633), contrapartida aceita em favor de rótulos corretos.

### 5.3 Qualidade da recuperação

A Tabela 2 apresenta as métricas das duas estratégias em dois cenários: (A) acervo reprodutível, apenas com documentos de download automático; e (B) acervo A acrescido de 10 dos 11 módulos do PRODIST. O gabarito foi elaborado antes de o PRODIST estar disponível; a única alteração, feita quando apenas o Módulo 8 havia sido obtido, foi incluí-lo como resposta correta nas três perguntas cujo tema ele regula (tempo médio de deslocamento, DRP/DRC e compensação por violação do DIC). Os demais módulos não foram acrescentados ao gabarito após a observação dos resultados, para evitar ajuste a posteriori.

**Tabela 2 – Recuperação em nível de documento (30 perguntas)**

| Estratégia | R@1 | R@3 | R@5 | R@10 | MRR | Latência mediana (ms) | Latência p95 (ms) |
|---|---|---|---|---|---|---|---|
| A – Simples (literal) | 0,633 | 0,800 | 0,833 | 0,867 | 0,727 | 7,9 | 15,0 |
| A – Completa (proposta) | 0,633 | 0,867 | 0,867 | 0,867 | 0,743 | 7,3 | 17,3 |
| B – Simples (literal) | 0,567 | 0,833 | 0,833 | 0,867 | 0,687 | 6,5 | 16,8 |
| B – Completa (proposta) | 0,533 | 0,867 | 0,867 | 0,867 | 0,685 | 4,5 | 18,1 |

Fonte: Elaborado pelo autor (2026). Resultados por pergunta em `avaliacao/resultados_reprodutivel.md` e `avaliacao/resultados_com_prodist.md`.

No cenário A, a estratégia completa foi igual ou superior à simples em todas as métricas, com ganho de 6,7 pontos percentuais em R@3, 3,3 pontos em R@5 e R@10 idêntico. No cenário B, manteve o ganho em R@3 e R@5, perdeu 3,3 pontos em R@1 e empatou em MRR. A análise por pergunta mostra que o ganho não é uniforme: a estratégia completa melhorou a posição do primeiro documento correto em 5 perguntas e piorou em 5 no cenário A (5 e 6 no cenário B). As melhorias vieram de (i) flexões morfológicas, como “requisitos para o centro de operação”, que não era recuperada pela busca literal e passou à 1ª posição, e “requisitos de proteção e teleproteção”, que passou de não recuperada à 2ª posição; e (ii) da expansão de siglas, como “apuração do MUST”, da 2ª à 1ª posição. As pioras decorreram de radicais excessivamente genéricos (“termos técnicos” → `"termo"*`; “falhas” → `"falh"*`), que diluem o ranqueamento em documentos longos de critérios e requisitos. Com 30 perguntas, a diferença entre as estratégias não deve ser tomada como estatisticamente conclusiva; ela indica, contudo, que o pré-processamento lexical voltado ao português e ao vocabulário setorial traz ganho sem custo de latência perceptível (mediana abaixo de 8 ms em todos os casos).

A queda das duas estratégias no cenário B decorre sobretudo de módulos do PRODIST que passaram a ocupar as primeiras posições em perguntas cujo gabarito só previa submódulos do ONS ou dicionários de dados. Em parte desses casos, o documento do PRODIST é plausivelmente relevante: o Módulo 4 para “corte manual de carga solicitado pelo ONS às distribuidoras”, o Módulo 6 para “alertas meteorológicos para a operação” e o Módulo 1 (glossário) para “tensão precária e crítica DRP DRC”. Trata-se do viés conhecido de julgamentos de relevância incompletos, que penaliza documentos novos não avaliados (MANNING; RAGHAVAN; SCHÜTZE, 2008). O resultado indica que o conjunto de avaliação precisa de um gabarito próprio para a distribuição, elaborado de forma independente.

Para isso, foi elaborado um segundo conjunto de 28 perguntas sobre a distribuição (`avaliacao/perguntas_prodist.yaml`), cobrindo os 11 módulos do PRODIST. O gabarito, isto é, o módulo em que a regra se encontra, foi definido antes de qualquer busca no índice, com base apenas no escopo oficial de cada módulo. As 2 perguntas sobre o Módulo 3, que não pôde ser obtido, foram excluídas automaticamente, restando 26. A busca foi feita sobre o acervo completo do cenário B (181 documentos), de modo que os módulos do PRODIST competem com os 164 submódulos do ONS e os dicionários de dados.

**Tabela 3 – Recuperação no conjunto do PRODIST (26 perguntas, cenário B)**

| Estratégia | R@1 | R@3 | R@5 | R@10 | MRR | Latência mediana (ms) | Latência p95 (ms) |
|---|---|---|---|---|---|---|---|
| Simples (literal) | 0,692 | 0,846 | 0,846 | 0,885 | 0,775 | 4,5 | 13,8 |
| Completa (proposta) | 0,731 | 0,885 | 0,923 | 0,962 | 0,809 | 3,5 | 14,8 |

Fonte: Elaborado pelo autor (2026). Resultados por pergunta em `avaliacao/resultados_prodist.md`.

Nesse conjunto, a estratégia completa superou a simples em todas as métricas, com ganhos de 3,8 a 7,7 pontos percentuais, e encontrou o módulo correto entre os dez primeiros documentos em 25 das 26 perguntas. Ela melhorou a posição em 3 perguntas, piorou em 3 e manteve em 20, mas as melhorias foram mais expressivas: “procedimento de manobra e intervenção programada na rede de distribuição” passou da 7ª à 1ª posição, e “definição de unidade consumidora” e “limites de distorção harmônica de tensão”, não recuperadas pela busca literal, passaram à 6ª e à 2ª posições. As pioras foram de uma a três posições (por exemplo, “aferição do medidor solicitada pelo consumidor”, da 2ª à 5ª, superada por submódulos do ONS sobre medição para faturamento). A única pergunta sem acerto nos dez primeiros, “periodicidade de leitura dos medidores”, retornou o Módulo 6 em vez do Módulo 5, outra lacuna de vocabulário entre a pergunta e a redação normativa.

Os erros remanescentes concentram-se em lacunas de vocabulário: “blecaute” e “recomposição”, “operação remota” e “teleassistida”, “significado dos termos” e “glossário”. Esse é o caso típico em que a busca densa (por similaridade semântica) complementa a lexical.

### 5.4 Exemplos de uso na operação

O Quadro 2 ilustra respostas obtidas com a ferramenta, com o trecho localizado (resumido) e sua origem.

**Quadro 2 – Exemplos de consultas**

| Consulta | Primeiro resultado (documento, item, página) | Conteúdo localizado (resumo) |
|---|---|---|
| `corte manual de carga` | Submódulo 5.7-OP, item 3.5, p. 5 | Prioridade de restabelecimento das cargas cortadas manualmente antes da normalização da tensão |
| `ERAC subfrequência` | Submódulo 2.3-CR, item 2.4.8.2, p. 28 | Critérios de dimensionamento do ERAC (estabilização da frequência e frequência mínima de referência) |
| `tempo médio de deslocamento` | Dicionário de dados ANEEL – Atendimento às Ocorrências Emergenciais, p. 1 | Definição dos indicadores TMP, TMD, TME, TMAE e PNIE |
| `prazo regularização tensão reclamação` | PRODIST Módulo 8, Seção 8.1, item 97.1, p. 29 e 31 | Após reclamação de nível de tensão, comunicar ao usuário o resultado da medição e as providências em até 15 dias |
| `dia crítico` (filtro `prodist-m8`) | PRODIST Módulo 8, Seção 8.2, p. 39 e 43 | Cálculo do DICRI e desagregação de DEC/FEC por origem, distinguindo interrupções em dia crítico |
| `ressarcimento dano prazo verificação` | PRODIST Módulo 9, Seção 9.3, item 50.1, p. 7 | Prazo de resposta ao pedido de ressarcimento: 30 dias após a verificação |
| `poda vegetação` | PRODIST Módulo 4, Seção 4.7, item 98.1, p. 19 e 20 | Conteúdo exigido sobre inspeções e podas preventivas, incluindo ciclos de poda |
| `evento climático plano de contingência` | PRODIST Módulo 4, Seção 4.11, p. 28 | Objetivo e conteúdo do plano de contingência da distribuidora |

Fonte: Elaborado pelo autor (2026).

Os roteiros complementam a busca quando o gestor não sabe por onde começar. Por exemplo, o roteiro “situação de emergência” aponta os Módulos 4, 6 e 8 do PRODIST e a REN nº 1.137/2025, sugere uma consulta pronta e indica o conjunto de dados abertos `evento-situacao-de-emergencia` da ANEEL.

## 6 Discussão

**Disponibilidade pública e acesso programático.** O levantamento não indica falta de transparência: os textos normativos são públicos e gratuitos. A ANEEL vai além da publicação em páginas institucionais e mantém o PRODIST em um repositório Git público (`git.aneel.gov.br/publico/centralconteudo`), com o histórico completo de versões de cada módulo. Qualquer pessoa consulta e baixa os arquivos pelo navegador; neste trabalho, os 11 módulos vigentes foram verificados por esse meio. A diferença observada está em outro plano, o do *acesso programático*. Os dados abertos (APIs CKAN da ANEEL e do ONS) e os Procedimentos de Rede aceitam clientes automatizados, enquanto o GitLab da ANEEL (inclusive sua API REST e os links diretos para os arquivos), a biblioteca de resoluções e o portal da legislação federal respondem com bloqueio a esses clientes. Na prática, quem quer manter um acervo atualizado precisa de um passo manual justamente para os documentos de maior uso na distribuição: o PRODIST, que define DEC e FEC, e a REN nº 1.000/2021, que fixa prazos. A proteção anti-robô é legítima para preservar a infraestrutura, e a ferramenta não a contorna. À luz da LAI e dos princípios FAIR, porém, a infraestrutura que a ANEEL já mantém permitiria fechar essa lacuna com pouco esforço: liberar a leitura da API do GitLab a clientes identificados, com limite de taxa ou token, ou publicar no portal CKAN um índice dos normativos vigentes com seus links. O ONS, ao publicar os Procedimentos de Rede com acesso direto aos PDFs e ao manter um servidor MCP para seus dados, mostra que esse modelo é viável no setor.

**Busca lexical como base.** A estratégia proposta melhora a busca literal sem qualquer modelo de linguagem, roda em computador comum e devolve o trecho literal com página. Ela não resolve a lacuna de vocabulário entre a pergunta do gestor e a redação normativa (por exemplo, “blecaute” e “recomposição”), o que explica parte dos erros remanescentes. A busca densa ou híbrida pode reduzir essa lacuna (CORMACK; CLARKE; BÜTTCHER, 2009). Por isso o seb-normas exporta os trechos em JSONL e expõe o índice via MCP, servindo de camada de recuperação auditável para sistemas RAG.

**Vigência e responsabilidade.** Nenhuma ferramenta substitui a verificação da versão vigente no órgão emissor. O catálogo registra ato e versão, marca itens a conferir, e o manifesto guarda URL, data e hash de cada arquivo, o que permite saber exatamente qual versão fundamentou uma consulta.

**Limitações.** (i) Os dois conjuntos de avaliação (30 e 28 perguntas) foram elaborados no âmbito deste trabalho, sem validação por especialistas independentes, com relevância em nível de documento; há risco de viés favorável a termos presentes nos títulos e no glossário, cuja curadoria também foi feita no âmbito deste trabalho. (ii) Os documentos de maior interesse para a distribuição (PRODIST e REN nº 1.000/2021) exigem download manual; o cenário B inclui 10 dos 11 módulos do PRODIST, mas com gabarito incompleto para eles, e a avaliação reprodutível (cenário A) não os inclui; a REN nº 1.000/2021 ainda não foi indexada. (iii) PDFs digitalizados sem camada de texto exigem OCR, não incluído. (iv) O segmentador baseado em regras pode errar rótulos em documentos de leiaute atípico.

## 7 Conclusão

Este trabalho apresentou o seb-normas, um repositório aberto que reúne catálogo curado, glossário, roteiros, busca em texto integral e acesso a dados abertos do Setor Elétrico Brasileiro, voltado à gestão da operação. O levantamento evidenciou que os textos normativos do setor são públicos, e o PRODIST inclusive versionado em Git pela ANEEL, mas que parte das fontes não aceita clientes automatizados. Isso justifica a abordagem híbrida adotada: download automático quando permitido e coleta manual pelo navegador quando necessário, com rastreabilidade por versão e hash. A estratégia de consulta proposta foi igual ou superior à busca literal no acervo reprodutível e superior em todas as métricas no conjunto dedicado ao PRODIST (MRR de 0,809 contra 0,775), com latência de milissegundos e sem dependência de serviços externos. Também se verificou que acrescentar documentos ao acervo sem ampliar o gabarito distorce a avaliação, o que reforça a necessidade de conjuntos de teste por domínio.

Como trabalhos futuros, propõem-se: (i) avaliação com gestores da operação de distribuidoras, com perguntas e julgamentos de relevância independentes; (ii) recuperação híbrida (lexical + densa) e reordenação; (iii) acompanhamento automático de novas versões e de consultas públicas da ANEEL; (iv) inclusão das regras de comercialização da CCEE e dos procedimentos tarifários; e (v) extração estruturada de prazos e limites regulatórios em tabelas consultáveis.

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
