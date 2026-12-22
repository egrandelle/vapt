# -*- coding: utf-8 -*-
"""Os valores de spec confirmados em lote: uma confirmacao por valor com um Disparo, as recusas e o passo 1 no
Chromium."""
import sys

import pytest

from apoio import job as ajob
from apoio import lido as alid
from apoio import material as amat
from apoio import pagina as apag
from apoio import disparo as adis
from vapt import contratos
from vapt.tela import estado as te


EMAIL = 'Formato: 640x320\nPeso máximo: 250 KB\nFormato: 300x600\nPeso máximo: 150 KB\n'


@pytest.fixture
def job_email(tmp_path, ambiente_limpo):  # noqa: F811
    from vapt.job import nucleo
    from vapt.render import autoteste
    fontes = tmp_path / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    specs = tmp_path / 'origem-specs'
    (specs / 'e').mkdir(parents=True)
    (specs / 'e' / 'email.txt').write_text(EMAIL, encoding='utf-8')
    job = tmp_path / 'job'
    nucleo.criar(job, amat.psd_hostil(tmp_path / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes],
                 specs=specs)
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    return job


def test_lote_grava_uma_confirmacao_por_valor_com_um_disparo(job_spec):  # noqa: F811
    from vapt.specs import importar, modelo
    lista = te.specs_pendentes(job_spec)
    lote = [x for x in lista if x['em_lote']]
    assert len(lote) >= 3 and all(x['grupo'] and x['grupo_nome'] for x in lote)  # numero-neutro: a folha PME
    nomes = {x['grupo_nome'] for x in lote}
    assert te.GRUPO_GERAL in nomes and not any('|' in n for n in nomes), nomes
    ids = [x['valor_id'] for x in lote[:3]]
    s = alid.servidor(job_spec)
    try:
        c1, c2, p = alid.ato(s, 'spec_valores', {'valor_ids': ids})
        assert (c1, c2) == (200, 200)
        assert '3 valores de spec' in p['texto'] and not any(x in p['texto'] + p['titulo'] for x in alid.PROIBIDOS), p
    finally:
        s.parar()
    acoes = importar.ler_confirmacoes(job_spec)['acoes']
    assert [a['valor_id'] for a in acoes] == ids
    assert all(a['acao'] == 'confirmar' and a['meio'] == 'medicao' and a['por'] == 'fixture_de_teste' for a in acoes)
    assert len({a['em'] for a in acoes}) == 1 and [a['n'] for a in acoes] == [1, 2, 3]  # numero-neutro: ordem
    doc = contratos.ler(job_spec / 'specs' / 'rascunho.json', 'spec/1')
    idx = modelo.indice_de_valores(doc)
    assert all(idx[i][2]['situacao'] == 'confirmado' for i in ids)
    assert not set(ids) & {x['valor_id'] for x in te.specs_pendentes(job_spec)}
    from vapt.entrega import portao
    assert portao.confirmacao_de_teste(job_spec) == 'confirmacao_de_fixture_de_teste'


def test_lote_recusa_pedido_fora_da_regra(job_spec):  # noqa: F811
    lote = [x['valor_id'] for x in te.specs_pendentes(job_spec) if x['em_lote']]
    s = alid.servidor(job_spec)
    try:
        for dados in ({'valor_ids': []}, {'valor_ids': [lote[0], lote[0]]}, {'valor_ids': ['nao-existe']},
                      {'valor_ids': lote[0]}, {'valor_ids': [lote[0]], 'leitura': 0}, {'valor_id': lote[0]},
                      {'valor_ids': [1]}):
            assert alid.ato(s, 'spec_valores', dados)[0] == 403, dados
    finally:
        s.parar()
    from vapt.specs import importar
    assert importar.ler_confirmacoes(job_spec)['acoes'] == []


def test_lote_deixa_o_divergente_fora(job_divergente):  # noqa: F811
    lista = te.specs_pendentes(job_divergente)
    div = next(x for x in lista if x['leituras'])
    assert div['em_lote'] is False
    s = alid.servidor(job_divergente)
    try:
        assert alid.ato(s, 'spec_valores', {'valor_ids': [div['valor_id']]})[0] == 403
    finally:
        s.parar()


def test_lote_com_a_folha_mudada_no_meio_nao_grava_nada(job_spec, monkeypatch):  # noqa: F811
    from vapt import humano
    from vapt.job import nucleo
    from vapt.specs import confirmar, importar
    lote = [x['valor_id'] for x in te.specs_pendentes(job_spec) if x['em_lote']]
    adis.simular_console(monkeypatch)
    d = humano.exigir(confirmar.COMANDO)
    # um id que deixou de ser pendencia (a folha mudou): o lote inteiro e recusado, nada e gravado
    assert confirmar.confirmar_lote_da_tela(job_spec, lote[:2] + ['sumiu'], disparo=d,
                                            fases_em_dia=nucleo.FasesEmDia) is None
    assert importar.ler_confirmacoes(job_spec)['acoes'] == []


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_passo_1_confirma_a_linha_e_o_resto_em_lote_no_chromium(job_email):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.specs import importar
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    lote = [x for x in te.specs_pendentes(job_email) if x['em_lote']]
    assert len(lote) >= 4  # numero-neutro: dimensao e peso dos dois formatos do e-mail
    conteudo = te.montar(job_email)
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job_email, modo_teste=False,
                         atos=ta.atos_do_job(job_email, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav = pw.chromium.launch(headless=True, args=list(navegador.ARGUMENTOS))
        pg = nav.new_context(viewport={'width': 1440, 'height': 900}).new_page()  # numero-neutro: janela do teste
        try:
            apag.entrar(pg.context, srv)
            pg.goto(srv.url_pagina, wait_until='load')
            apag.esperar(pg, apag.JS_PRONTO)
            pg.evaluate('() => document.querySelector("#passos [data-passo=lido]").click()')
            apag.esperar(pg, '() => document.getElementById("spec-lote") ? "1" : ""')
            # decisao 209 e F6 (1.4): o lote mora na tabela "Formatos do job" (#lido-formatos). Os valores ficam a vista
            # na linha de cada formato, sem caixa de marcar; cada linha tem o seu "Confirmar", e "Confirmar os N" no
            # alto leva o lote inteiro. Nada vem marcado: cada botao e um clique do DA, e a confirmacao e na janela
            antes = pg.evaluate('''() => ({
                cartoes: Array.from(document.querySelectorAll("#lido-formatos tr.linha-spec .formato-nome"))
                  .map(n => n.textContent),
                caixas: document.querySelectorAll("#lido-formatos input[type=checkbox]").length,
                valores: Array.from(document.querySelectorAll("#lido-formatos li.spec-valor[data-valor]"))
                  .map(n => n.dataset.valor),
                linhas: document.querySelectorAll("#lido-formatos button.spec-confirmar-linha").length,
                confirmar: document.getElementById("spec-lote-confirmar").disabled,
                rotulo: document.getElementById("spec-lote-confirmar").textContent,
                ids: JSON.parse(document.getElementById("spec-lote-confirmar").dataset.dados).valor_ids,
                todos: document.getElementById("spec-lote-todos"),
                texto: document.getElementById("lido-formatos").textContent})''')
            assert antes['caixas'] == 0 and antes['todos'] is None and antes['confirmar'] is False, antes
            assert sorted(antes['valores']) == sorted(x['valor_id'] for x in lote), antes
            assert antes['rotulo'] == 'Confirmar os %d' % len(lote), antes
            assert sorted(antes['ids']) == sorted(x['valor_id'] for x in lote), antes
            assert antes['linhas'] >= 2 and any('640 x 320' in c for c in antes['cartoes']), antes
            assert not any(x in antes['texto'] for x in alid.PROIBIDOS), antes['texto']
            # o "Confirmar" da primeira linha: a janela lista so os valores dela, um item por valor
            linha = pg.evaluate('''() => {
                const b = document.querySelector("#lido-formatos button.spec-confirmar-linha");
                const vs = Array.from(b.closest("tr").querySelectorAll("li.spec-valor[data-valor]"));
                return {ids: JSON.parse(b.dataset.dados).valor_ids, daLinha: vs.map(n => n.dataset.valor)}; }''')
            assert linha['ids'] and sorted(linha['ids']) == sorted(linha['daLinha']), linha
            assert len(linha['ids']) < len(lote), linha
            pg.evaluate('() => document.querySelector("#lido-formatos button.spec-confirmar-linha").click()')
            apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
            janela = pg.evaluate('''() => ({texto: document.getElementById("confirmacao-texto").textContent,
                itens: document.querySelectorAll("#confirmacao-extra .spec-lista-janela li").length,
                foco: document.activeElement.tagName})''')
            n_linha = len(linha['ids'])
            assert janela['itens'] == n_linha and janela['foco'] != 'BUTTON', janela
            assert ('1 valor de spec' if n_linha == 1 else '%d valores de spec' % n_linha) in janela['texto'], janela
            pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao button"))
                .find(b => b.dataset.resposta === "sim").click()''')
            apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
            pg.evaluate('() => { document.documentElement.dataset.estadoAto = ""; }')
            resto = len(lote) - n_linha
            apag.esperar(pg, '() => { const b = document.getElementById("spec-lote-confirmar"); '
                         'return b && JSON.parse(b.dataset.dados).valor_ids.length === %d ? "1" : ""; }' % resto)
            assert srv.contagem['ato_confirmar'] == 1
            # o resto pelo "Confirmar os N": o numero do botao e o do lote que sobrou
            assert pg.evaluate('() => document.getElementById("spec-lote-confirmar").textContent') == \
                ('Confirmar o valor' if resto == 1 else 'Confirmar os %d' % resto)
            pg.evaluate('() => document.getElementById("spec-lote-confirmar").click()')
            apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
            janela = pg.evaluate('''() => ({texto: document.getElementById("confirmacao-texto").textContent,
                itens: document.querySelectorAll("#confirmacao-extra .spec-lista-janela li").length,
                foco: document.activeElement.tagName})''')
            assert janela['itens'] == resto and janela['foco'] != 'BUTTON', janela
            assert ('1 valor de spec' if resto == 1 else '%d valores de spec' % resto) in janela['texto'], janela
            # revisao adversarial: a frase nao repete os formatos, que a lista ja mostra; o numero do grupo tem unidade
            assert '640 x 320' not in janela['texto'] and '300 x 600' not in janela['texto'], janela
            contas = pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao-extra .registro-conta"))
                .map(n => n.textContent)''')
            assert contas and all(c.endswith('valor') or c.endswith('valores') for c in contas), contas
            pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao button"))
                .find(b => b.dataset.resposta === "sim").click()''')
            apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
            apag.esperar(pg, '() => document.getElementById("spec-lote") ? "" : "1"')
            # revisao adversarial (pedido 3): o giro em lote. Nada vem marcado; um clique do DA deixa sem giro os
            # formatos que faltam e em que a folha nao fala de giro, e o rascunho grava
            # (decisao 209: cada linha da tabela diz se o giro dela esta feito, em data-giro)
            giro = pg.evaluate('''() => ({b: document.getElementById("giro-lote") && document.getElementById("giro-lote").textContent,
                feitos: document.querySelectorAll("#lido-formatos tr[data-giro=feito]").length,
                todos: document.querySelectorAll("#lido-formatos tr[data-giro]").length})''')
            assert giro['b'] and giro['feitos'] == 0 and giro['todos'] >= 2, giro
            pg.evaluate('() => document.getElementById("giro-lote").click()')
            apag.esperar(pg, '() => document.getElementById("giro-lote") ? "" : "1"')
            depois = pg.evaluate('''() => [document.querySelectorAll("#lido-formatos tr[data-giro=feito]").length,
                document.querySelectorAll("#lido-formatos tr[data-giro]").length,
                document.getElementById("dica-acoes").textContent]''')
            assert depois[0] == depois[1] == giro['todos'], depois
            assert 'giro' not in depois[2], depois
        finally:
            nav.close()
        # uma janela pela linha e outra pelo resto: as duas somam no ato_confirmar
        assert srv.contagem['ato_confirmar'] == 2 and srv.contagem['csrf_recusado'] == 0
    acoes = importar.ler_confirmacoes(job_email)['acoes']
    assert sorted(a['valor_id'] for a in acoes) == sorted(x['valor_id'] for x in lote)
    assert all(a['acao'] == 'confirmar' and a['meio'] == 'tela' and a['por'] == 'da' for a in acoes)
