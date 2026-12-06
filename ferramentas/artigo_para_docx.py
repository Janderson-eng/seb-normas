"""Converte artigo/artigo.md em artigo/artigo.docx com formatação ABNT.

Regras aplicadas (NBR 6022:2018 para artigos, com a formatação da NBR 14724):
- papel A4; margens superior e esquerda 3 cm, inferior e direita 2 cm;
- Times New Roman 12, espaçamento 1,5, texto justificado, recuo de 1,25 cm na 1ª linha;
- título centralizado em negrito; autor alinhado à direita com minicurrículo em nota de rodapé (*);
- resumo e abstract em parágrafo único, espaço simples, seguidos das palavras-chave;
- seções primárias em MAIÚSCULAS e negrito; secundárias em negrito; sem número, centralizadas;
- tabelas (bordas horizontais, padrão IBGE) e quadros (bordas fechadas) com título acima
  e fonte abaixo, em tamanho 10 e espaço simples;
- listas como alíneas a), b), c);
- referências em espaço simples, alinhadas à esquerda, separadas por uma linha em branco;
- numeração de páginas no canto superior direito.

Uso:  python ferramentas/artigo_para_docx.py
Requer: python-docx, matplotlib.
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.opc.constants import CONTENT_TYPE as CT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

RAIZ = Path(__file__).resolve().parents[1]
ORIGEM = RAIZ / "artigo" / "artigo.md"
DESTINO = RAIZ / "artigo" / "artigo.docx"
FIGURA1 = RAIZ / "artigo" / "figuras" / "figura1_arquitetura.png"

FONTE = "Times New Roman"
MONO = "Courier New"
LARGURA_UTIL_CM = 16.0  # 21 cm - 3 cm - 2 cm


# ----------------------------------------------------------------------------- figura
def gerar_figura1(destino: Path) -> None:
    """Desenha a arquitetura do seb-normas (substitui o diagrama em texto do Markdown)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    plt.rcParams["font.family"] = "serif"
    plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")

    def caixa(x, y, w, h, texto, cor="#ffffff", borda="#1f3a5f", peso="normal", tam=9):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    linewidth=1.1, edgecolor=borda, facecolor=cor))
        ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=tam, weight=peso,
                linespacing=1.25)

    def seta(x1, y1, x2, y2, texto="", dx=0, dy=1.2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11,
                                     linewidth=1.0, color="#333333"))
        if texto:
            ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, texto, ha="center", va="bottom",
                    fontsize=7.5, style="italic", color="#333333")

    azul, verde, cinza, amarelo = "#e8eef7", "#e6f2e6", "#f2f2f2", "#fff5d6"

    # Fontes
    caixa(1, 41, 20, 11, "Catálogo curado\n(YAML)\nnormas · glossário\nroteiros · fontes", azul, tam=8.5)
    caixa(1, 24, 20, 11, "Fontes oficiais\nONS (PDF) · CKAN ANEEL\ndownload automático", cinza, tam=8.5)
    caixa(1, 7, 20, 11, "Navegador do usuário\nPRODIST, RENs, leis\n(download manual)", cinza, tam=8.5)

    # Coleta
    caixa(27, 33, 15, 8, "seb baixar", amarelo, peso="bold")
    caixa(27, 9, 15, 8, "seb coletar", amarelo, peso="bold")
    caixa(27, 45, 15, 7, "manifesto.json\nURL · data · SHA-256", "#ffffff", tam=8)

    # Acervo
    caixa(47, 17, 16, 22, "Acervo local\n\noriginais/\nmanual/\ninternos/\n(normas da empresa)", "#ffffff", tam=8.5)

    # Índice
    caixa(67, 22, 13, 12, "seb indexar\n\níndice SQLite\nFTS5 · BM25", verde, peso="bold", tam=8.5)

    # Interfaces
    caixa(85, 41, 14, 8, "CLI\nseb buscar, ler\nglossário, roteiro", azul, tam=7.5)
    caixa(85, 24, 14, 8, "Interface web\nlocal (127.0.0.1)", azul, tam=7.5)
    caixa(85, 7, 14, 8, "Servidor MCP\n(assistentes de IA)", azul, tam=7.5)

    # APIs de dados
    caixa(45, 44, 36, 8, "Cliente CKAN ↔ APIs de dados abertos\nANEEL / ONS", cinza, tam=8)

    seta(21, 46, 27, 38)
    seta(21, 29, 27, 36)
    seta(21, 12, 27, 13)
    seta(34.5, 41, 34.5, 45)
    seta(42, 37, 47, 32)
    seta(42, 13, 47, 22)
    seta(63, 28, 67, 28)
    seta(80, 30, 85, 44)
    seta(80, 28, 85, 28)
    seta(80, 26, 85, 12)
    seta(81, 48, 85, 47)

    ax.text(50, 1.5, "No repositório ficam só o código e o catálogo; documentos e índice são gerados localmente a partir das fontes oficiais.",
            ha="center", fontsize=7.5, color="#555555")
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ----------------------------------------------------------------------------- utilitários docx
def configurar_documento(doc: Document) -> None:
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.top_margin, sec.left_margin = Cm(3), Cm(3)
    sec.bottom_margin, sec.right_margin = Cm(2), Cm(2)
    sec.header_distance, sec.footer_distance = Cm(2), Cm(1.25)

    normal = doc.styles["Normal"]
    normal.font.name = FONTE
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONTE)
    pf = normal.paragraph_format
    pf.space_before = pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE

    # numeração de página: canto superior direito, tamanho 10
    p = sec.header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run()
    r.font.size = Pt(10)
    for tag, texto in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = texto
        r._r.append(el)


_RE_INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)")


def adicionar_texto(par, texto: str, tamanho: float | None = None, negrito: bool = False,
                    italico: bool = False) -> None:
    """Escreve texto com marcação inline (**negrito**, *itálico*, `código`)."""
    for pedaco in _RE_INLINE.split(texto):
        if not pedaco:
            continue
        b, i, mono = negrito, italico, False
        if pedaco.startswith("**") and pedaco.endswith("**"):
            pedaco, b = pedaco[2:-2], True
        elif pedaco.startswith("`") and pedaco.endswith("`"):
            pedaco, mono = pedaco[1:-1], True
        elif pedaco.startswith("*") and pedaco.endswith("*") and len(pedaco) > 2:
            pedaco, i = pedaco[1:-1], True
        r = par.add_run(pedaco)
        r.bold, r.italic = b, i
        if mono:
            r.font.name = MONO
            r.font.size = Pt((tamanho or 12) - 1.5)
        elif tamanho:
            r.font.size = Pt(tamanho)


def paragrafo(doc, texto="", alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY, recuo=True, simples=False,
              antes=0, depois=0, tamanho=None, negrito=False, italico=False, recuo_esq=None):
    p = doc.add_paragraph()
    p.alignment = alinhamento
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25) if recuo else Cm(0)
    if recuo_esq is not None:
        pf.left_indent = recuo_esq
    pf.space_before, pf.space_after = Pt(antes), Pt(depois)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE if simples else WD_LINE_SPACING.ONE_POINT_FIVE
    if texto:
        adicionar_texto(p, texto, tamanho, negrito, italico)
    return p


def titulo_secao(doc, texto: str, nivel: int) -> None:
    sem_numero = not re.match(r"^\d", texto)
    if nivel == 2:
        p = paragrafo(doc, alinhamento=WD_ALIGN_PARAGRAPH.CENTER if sem_numero else WD_ALIGN_PARAGRAPH.LEFT,
                      recuo=False, antes=18, depois=18)
        r = p.add_run(texto.upper())
    else:
        p = paragrafo(doc, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, antes=18, depois=18)
        r = p.add_run(texto)
    r.bold = True
    p.paragraph_format.keep_with_next = True


def borda_celula(celula, lados: dict[str, bool]) -> None:
    tcPr = celula._tc.get_or_add_tcPr()
    bordas = OxmlElement("w:tcBorders")
    for lado in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{lado}")
        if lados.get(lado):
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "6")
            el.set(qn("w:color"), "000000")
        else:
            el.set(qn("w:val"), "nil")
        bordas.append(el)
    tcPr.append(bordas)


def tabela(doc, linhas: list[list[str]], quadro: bool) -> None:
    ncol = len(linhas[0])
    def _peso(texto: str, cabecalho: bool) -> int:
        limpo = re.sub(r"[*`]", "", texto)
        # no cabeçalho conta a palavra mais longa (o título pode quebrar em linhas)
        return max((len(w) for w in limpo.split()), default=1) if cabecalho else len(limpo)

    pesos = [max(_peso(l[c], k == 0) for k, l in enumerate(linhas)) for c in range(ncol)]
    pesos = [min(max(p, 7), 60) for p in pesos]
    larguras = [LARGURA_UTIL_CM * p / sum(pesos) for p in pesos]
    t = doc.add_table(rows=len(linhas), cols=ncol)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, linha in enumerate(linhas):
        for j, texto in enumerate(linha):
            cel = t.cell(i, j)
            cel.width = Cm(larguras[j])
            p = cel.paragraphs[0]
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (i == 0 or _numerico(texto)) else WD_ALIGN_PARAGRAPH.LEFT
            adicionar_texto(p, texto, tamanho=10, negrito=(i == 0))
            if i < len(linhas) - 1:  # mantém a tabela inteira na mesma página quando couber
                p.paragraph_format.keep_with_next = True
            if quadro:
                borda_celula(cel, {"top": True, "left": True, "bottom": True, "right": True})
            else:  # tabela IBGE: traço no topo, abaixo do cabeçalho e no fim; laterais abertas
                borda_celula(cel, {"top": i in (0, 1), "bottom": i == 0 or i == len(linhas) - 1})
    for j, col in enumerate(t.columns):
        col.width = Cm(larguras[j])
    for k, row in enumerate(t.rows):  # linhas não se dividem; cabeçalho se repete se a tabela quebrar
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if k == 0:
            trPr.append(OxmlElement("w:tblHeader"))


def _numerico(s: str) -> bool:
    return bool(re.fullmatch(r"[\d.,\s%/-]+", s.strip())) and any(ch.isdigit() for ch in s)


def legenda(doc, texto: str) -> None:
    """'Tabela 1 – Título' acima do elemento: rótulo em negrito, tamanho 10, espaço simples."""
    m = re.match(r"^(Tabela|Quadro|Figura)\s+(\d+)\s*[–-]\s*(.*)$", texto)
    p = paragrafo(doc, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, simples=True, antes=12, depois=6)
    r = p.add_run(f"{m.group(1)} {m.group(2)} – ")
    r.bold, r.font.size = True, Pt(10)
    adicionar_texto(p, m.group(3), tamanho=10)
    p.paragraph_format.keep_with_next = True


def nota_fonte(doc, texto: str) -> None:
    paragrafo(doc, texto, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, simples=True, antes=4,
              depois=12, tamanho=10)


# ----------------------------------------------------------------------------- nota de rodapé
_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def nota_rodape_asterisco(doc, paragrafo_ref, texto: str) -> None:
    """Cria nota de rodapé com marca '*' (NBR 6022: minicurrículo do autor)."""
    from xml.sax.saxutils import escape

    rpr = (f'<w:rPr><w:rFonts w:ascii="{FONTE}" w:hAnsi="{FONTE}"/><w:sz w:val="20"/></w:rPr>')
    xml = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:footnotes xmlns:w="{_W}">'
        '<w:footnote w:type="separator" w:id="-1"><w:p><w:pPr><w:spacing w:after="0" w:line="240" '
        'w:lineRule="auto"/></w:pPr><w:r><w:separator/></w:r></w:p></w:footnote>'
        '<w:footnote w:type="continuationSeparator" w:id="0"><w:p><w:pPr><w:spacing w:after="0" '
        'w:line="240" w:lineRule="auto"/></w:pPr><w:r><w:continuationSeparator/></w:r></w:p></w:footnote>'
        '<w:footnote w:id="1"><w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/>'
        '<w:jc w:val="both"/></w:pPr>'
        f'<w:r>{rpr}<w:t xml:space="preserve">* {escape(texto)}</w:t></w:r></w:p></w:footnote>'
        '</w:footnotes>'
    )
    parte = Part(PackURI("/word/footnotes.xml"), CT.WML_FOOTNOTES, xml.encode("utf-8"), doc.part.package)
    doc.part.relate_to(parte, RT.FOOTNOTES)

    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    va = OxmlElement("w:vertAlign")
    va.set(qn("w:val"), "superscript")
    rPr.append(va)
    r.append(rPr)
    ref = OxmlElement("w:footnoteReference")
    ref.set(qn("w:customMarkFollows"), "1")
    ref.set(qn("w:id"), "1")
    r.append(ref)
    t = OxmlElement("w:t")
    t.text = "*"
    r.append(t)
    paragrafo_ref._p.append(r)


# ----------------------------------------------------------------------------- conversão
def converter() -> Path:
    gerar_figura1(FIGURA1)
    linhas = ORIGEM.read_text(encoding="utf-8").splitlines()
    doc = Document()
    configurar_documento(doc)

    secao = ""            # seção atual (Resumo, Abstract, Referências...)
    i = 0
    letra = 0             # contador de alíneas
    legenda_pendente = ""
    while i < len(linhas):
        l = linhas[i].rstrip()
        s = l.strip()

        if not s or s == "---":
            letra = 0 if not s else letra
            i += 1
            continue

        # Título do artigo
        if s.startswith("# "):
            paragrafo(doc, s[2:], alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, simples=True,
                      depois=12, negrito=True)
            i += 1
            continue

        # Título em inglês (linha em itálico logo após o título)
        if re.fullmatch(r"\*[^*].*\*", s) and not secao:
            paragrafo(doc, s[1:-1], alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, simples=True,
                      depois=18, italico=True)
            i += 1
            continue

        # Autoria -> nome à direita + nota de rodapé
        if s.startswith("**Autoria:**"):
            partes = [x.strip() for x in s.replace("**Autoria:**", "").split("·")]
            nome, _, credenciais = partes[0].partition(",")
            p = paragrafo(doc, nome.strip(), alinhamento=WD_ALIGN_PARAGRAPH.RIGHT, recuo=False, simples=True,
                          depois=18)
            curriculo = credenciais.strip()
            curriculo = curriculo[0].upper() + curriculo[1:] if curriculo else ""
            nota = f"{curriculo}. {partes[1]}. E-mail: {partes[2]}." if len(partes) >= 3 else curriculo
            nota_rodape_asterisco(doc, p, nota)
            i += 1
            continue

        # Títulos de seção
        if s.startswith("## "):
            secao = s[3:].strip()
            titulo_secao(doc, secao, 2)
            i += 1
            continue
        if s.startswith("### "):
            titulo_secao(doc, s[4:].strip(), 3)
            i += 1
            continue

        # Legendas de tabela/quadro/figura
        m = re.fullmatch(r"\*\*((?:Tabela|Quadro|Figura)\s+\d+\s*[–-].*)\*\*", s)
        if m:
            legenda_pendente = m.group(1)
            legenda(doc, legenda_pendente)
            i += 1
            continue

        # Fonte
        if s.startswith("Fonte:"):
            nota_fonte(doc, s)
            i += 1
            continue

        # Bloco de código (Figura 1)
        if s.startswith("```"):
            j = i + 1
            while j < len(linhas) and not linhas[j].strip().startswith("```"):
                j += 1
            if legenda_pendente.startswith("Figura") and FIGURA1.exists():
                p = paragrafo(doc, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, simples=True)
                p.add_run().add_picture(str(FIGURA1), width=Cm(LARGURA_UTIL_CM))
            else:
                for cod in linhas[i + 1:j]:
                    paragrafo(doc, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, simples=True).add_run(
                        cod).font.name = MONO
            legenda_pendente = ""
            i = j + 1
            continue

        # Tabela Markdown
        if s.startswith("|"):
            bloco = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                bloco.append(linhas[i].strip())
                i += 1
            celulas = [[c.strip() for c in b.strip("|").split("|")] for b in bloco
                       if not re.fullmatch(r"\|[\s:|-]+\|", b)]
            tabela(doc, celulas, quadro=legenda_pendente.startswith("Quadro"))
            legenda_pendente = ""
            continue

        # Listas -> alíneas
        m_lista = re.match(r"^(?:\d+\.|-)\s+(.*)$", s)
        if m_lista:
            p = paragrafo(doc, alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY, recuo=False, recuo_esq=Cm(1.25))
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.paragraph_format.left_indent = Cm(1.85)
            p.add_run(f"{chr(ord('a') + letra)}) ")
            adicionar_texto(p, m_lista.group(1))
            letra += 1
            i += 1
            continue
        letra = 0

        # Referências
        if secao.lower().startswith("refer"):
            paragrafo(doc, s, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, simples=True, depois=12)
            i += 1
            continue

        # Resumo / Abstract: espaço simples, sem recuo
        if secao.lower() in ("resumo", "abstract"):
            paragrafo(doc, s, recuo=False, simples=True, antes=6 if s.startswith("**") else 0)
            i += 1
            continue

        paragrafo(doc, s)
        i += 1

    doc.core_properties.title = linhas[0].lstrip("# ").strip()
    doc.core_properties.author = "Janderson Derick Nobre Bernardo"
    doc.core_properties.language = "pt-BR"
    doc.save(DESTINO)
    return DESTINO


if __name__ == "__main__":
    print(f"Gerado: {converter()}")
