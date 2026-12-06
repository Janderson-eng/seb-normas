"""Testes offline: catálogo, normalização, segmentação, índice e busca."""

from pathlib import Path

import pytest

from seb_normas import catalogo, indice
from seb_normas.texto import normalizar, segmentar, tokens


def test_catalogo_ids_unicos_e_campos():
    normas = catalogo.normas()
    assert len(normas) > 100
    for n in normas.values():
        assert n.id and n.titulo and n.orgao
        assert n.url or n.pagina, f"{n.id} sem url nem página oficial"
    assert "prodist-m8" in normas and normas["prodist-m8"].versao == "14"


def test_referencias_do_glossario_e_roteiros_existem():
    ids = set(catalogo.normas())
    for t in catalogo.glossario():
        for r in t.get("ref", []):
            assert r in ids, f"glossário {t['nome']} referencia id inexistente {r}"
    for r in catalogo.roteiros():
        for d in r["documentos"]:
            assert d in ids, f"roteiro {r['id']} referencia id inexistente {d}"


def test_glossario_sigla_exata_primeiro():
    res = catalogo.buscar_glossario("dec")
    assert res[0]["sigla"] == "DEC"


def test_normalizacao_e_tokens():
    assert normalizar("  Interrupção  PROGRAMADA ") == "interrupcao programada"
    assert tokens("prazo de religação da unidade") == ["prazo", "religação", "unidade"]
    assert "8.2.1" in tokens("ver item 8.2.1 do módulo")


def test_radical_unifica_plural_e_cao():
    r = indice.radical
    assert r("interrupções") == r("interrupção")
    assert r("tensões") == r("tensão")
    assert r("programada") == r("programado")


def test_segmentacao_por_artigos():
    texto = "CAPÍTULO I\nDAS DISPOSIÇÕES\n" + "\n".join(
        f"Art. {i}º " + ("texto do artigo sobre religação " * 20) for i in range(1, 4)
    )
    trechos = segmentar([(1, texto)])
    assert len(trechos) >= 3
    assert any("Art. 2" in t.secao for t in trechos)
    assert all(t.secao.startswith("CAPÍTULO I") for t in trechos)


def test_montar_consulta_expande_sigla():
    expr = indice.montar_consulta("limite de DEC")
    assert '"dec"' in expr and "duracao equivalente" in expr and " AND " in expr


@pytest.fixture()
def indice_temporario(tmp_path, monkeypatch):
    caminho = tmp_path / "indice.sqlite"
    monkeypatch.setenv("SEB_INDICE", str(caminho))
    doc = tmp_path / "norma_teste.txt"
    doc.write_text(
        "CAPÍTULO III\nDA SUSPENSÃO E RELIGAÇÃO\n"
        "Art. 362. A distribuidora deve religar a unidade consumidora no prazo de 24 horas "
        "contado da solicitação, em área urbana.\n"
        "Art. 363. Interrupções programadas devem ser avisadas aos consumidores com antecedência.\n"
        + "\n".join(f"Art. {400+i}. Texto genérico de preenchimento número {i}." for i in range(30)),
        encoding="utf-8",
    )
    con = indice.conectar(caminho)
    indice.indexar_arquivo(con, doc, {"id": "teste", "titulo": "Norma de Teste", "orgao": "ANEEL"})
    con.close()
    return caminho


def test_busca_ranqueia_trecho_correto(indice_temporario):
    res, info = indice.buscar("prazo religação urbana", caminho_indice=indice_temporario)
    assert res and "religar" in res[0].trecho.lower()
    assert res[0].secao.startswith("CAPÍTULO III")


def test_busca_flexiona_plural(indice_temporario):
    res, _ = indice.buscar("interrupção programada", caminho_indice=indice_temporario)
    assert res and "programadas" in res[0].trecho.lower()


def test_busca_recorre_a_ou_quando_e_vazio(indice_temporario):
    res, info = indice.buscar("religação inexistentetermo", caminho_indice=indice_temporario)
    assert res and " OR " in info["expressao"]


def test_glossario_casa_palavra_inteira():
    # "erac" não deve casar dentro de "operacao"
    siglas = [t.get("sigla") for t in catalogo.buscar_glossario("ERAC")]
    assert siglas == ["ERAC"]


def test_sinonimos_expandem_linguagem_do_dia_a_dia():
    expr = indice.montar_consulta("aparelho queimado")
    assert '"aparelh"*' in expr and '"queimad"*' in expr and '"ressarciment"*' in expr


def test_sinonimos_mao_unica_e_sem_duplicar():
    expr = indice.montar_consulta("desligamento programado")
    assert '"interrupc"*' in expr and '"programad"*' in expr
    # termo da norma não expande (mão única): evita ruído
    assert "falta" not in indice.montar_consulta("interrupção programada")
    expr2 = indice.montar_consulta("blecaute apagão")
    assert expr2.count("recomposic") == 1


def test_estrategia_lexica_nao_usa_sinonimos():
    assert "dano" not in indice.montar_consulta("aparelho queimado", usar_sinonimos=False)


def test_ligaduras_normalizadas():
    from seb_normas.texto import limpar
    assert limpar("ﬁscalização e ﬂuxo") == "fiscalização e fluxo"
