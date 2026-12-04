# -*- coding: utf-8 -*-
"""M7a, fatia 2: o passo 1 da tela, "O que eu li", com as decisoes do DA em botoes.

Criterios de pronto cobertos aqui (decisoes-v1.md, 159, 170 e 229; proposta do M7, secao 2, 163 e 166, com a 159
vencendo onde a proposta mandava o DA ao terminal; secao 4, fatia a6b):
  - o passo 1 nao tem escolha de modo de dados (decisao 229): o lido nao traz a chave, o que falta nao pede o modo e
    os atos do job nao tem o ato do modo;
  - o linkado e o valor de spec viram botoes do passo 1, com a confirmacao na janela: o Disparo da tela (meio tela) ou o
    de teste (meio medicao, origem fixture_de_teste) e o que fica gravado; dado fora da lista de candidatos ou de
    pendencias e recusado antes do dialogo;
  - os esquemas aceitam meio tela (e medicao) nos linkados e nas acoes de spec;
  - a divergencia de largura, a mesclagem e as paradas do isolador aparecem como bloqueio em texto simples, sem
    comando nem identificador do motor;
  - no Chromium sem janela: o passo 1 abre sem a secao do modo e sem a legenda do que foi enviado ao Claude.
Tudo sintetico.
"""
import json
from pathlib import Path

import pytest

import test_render_apoio as rap
import test_render_revisao as trr
import test_specs as tsp
import test_specs_apoio as sap
import test_tela_escrita as tte
import test_tela_servidor as tts
from conftest import psd_minimo
from vapt import contratos
from vapt.job import nucleo
from vapt.render import contrato as mc
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import servidor as ts

ambiente_limpo = tte.ambiente_limpo
UID = 'uuid-linkado-sintetico'
ARTE = 'entrada/campanha/arte-linkada.png'
ARQUIVO_MODO_ANTIGO = Path('briefing') / 'modo-dados.json'
PROIBIDOS = ('"vapt', 'vapt job', 'Rode', 'terminal', '--job', '\u2014', '\u2013', 'grupo')


def _laudo_de_mentira(job):
    arq = job / 'laudo' / 'laudo.json'
    if not arq.is_file():
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text('{"laudo": "sintetico"}', encoding='utf-8')


@pytest.fixture
def job_c(tmp_path):
    (tmp_path / 'kv.psd').write_bytes(psd_minimo())
    nucleo.criar(tmp_path / 'job', tmp_path / 'kv.psd')
    _laudo_de_mentira(tmp_path / 'job')
    return tmp_path / 'job'


def _servidor(job, teste=True):
    return ts.ServidorTela(tts._conteudo(), pasta=job, modo_teste=teste, atos=ta.atos_do_job(job)).iniciar()


def _ato(s, nome, dados):
    """Pede o ato e confirma. (codigo do pedido, codigo da confirmacao, texto do dialogo)."""
    if not hasattr(s, 'biscoito_do_teste'):
        s.biscoito_do_teste = tts._entrar(s)  # a entrada vale uma vez
    biscoito = s.biscoito_do_teste
    codigo, p = tte._pedir_ato(s, biscoito, nome=nome, dados=dados)
    if codigo != 200:
        return codigo, None, None
    c2 = tte._escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'}, cookie=biscoito)[0]
    return codigo, c2, p


# ------------------------------------------------------------------ sem escolha de modo (decisao 229)
def test_job_novo_nao_grava_modo(job_c):
    estado = json.loads((job_c / 'estado.json').read_text(encoding='utf-8'))
    assert 'modo_dados' not in estado and 'teto_modo_dados' not in estado
    assert not (job_c / ARQUIVO_MODO_ANTIGO).exists()


def test_atos_do_job_nao_tem_o_ato_do_modo(job_c):
    assert 'modo_dados' not in ta.atos_do_job(job_c)
    s = _servidor(job_c)
    try:
        assert _ato(s, 'modo_dados', {'modo': 'c'})[0] != 200
    finally:
        s.parar()
    assert not (job_c / ARQUIVO_MODO_ANTIGO).exists()


# ------------------------------------------------------------------ linkado na tela
@pytest.fixture
def job_linkado(tmp_path):
    psd, campanha, _dados = rap.linkado_com_campanha(tmp_path / 'origem')
    return trr._job(tmp_path, psd, campanha=campanha, fontes=False)


def test_linkado_na_tela_lista_os_candidatos(job_linkado):
    laudo = contratos.ler(job_linkado / 'laudo' / 'laudo.json', 'laudo/1')
    lks = te.linkados_na_tela(job_linkado, laudo)
    assert len(lks) == 1 and lks[0]['unique_id'] == UID and not lks[0]['confirmado'] and lks[0]['arquivo'] is None
    assert [c['arquivo'] for c in lks[0]['candidatos']] == [ARTE]


def test_ato_do_linkado_confirma_o_arquivo_na_janela(job_linkado):
    s = _servidor(job_linkado)
    try:
        assert _ato(s, 'linkado', {'unique_id': UID, 'arquivo': 'entrada/campanha/outro.png'})[0] == 403
        assert _ato(s, 'linkado', {'unique_id': 'outro', 'arquivo': ARTE})[0] == 403
        assert _ato(s, 'linkado', {'unique_id': UID})[0] == 403
        c1, c2, p = _ato(s, 'linkado', {'unique_id': UID, 'arquivo': ARTE})
        assert (c1, c2) == (200, 200) and 'arte-linkada.png' in p['texto']
        assert not any(x in p['texto'] + p['titulo'] for x in PROIBIDOS)
    finally:
        s.parar()
    d = contratos.ler(job_linkado / mc.ARQUIVO_LINKADOS, mc.ESQUEMA_LINKADOS)
    quem = d['linkados'][0]['confirmado_por']
    assert d['linkados'][0]['arquivo'] == ARTE and quem['meio'] == 'medicao' and quem['origem'] == 'fixture_de_teste'
    # revisao do M7a: a entrega recusa o job com confirmacao do modo de teste
    from vapt.entrega import portao
    assert portao.confirmacao_de_teste(job_linkado) == 'confirmacao_de_fixture_de_teste'
    laudo = contratos.ler(job_linkado / 'laudo' / 'laudo.json', 'laudo/1')
    lk = te.linkados_na_tela(job_linkado, laudo)[0]
    assert lk['confirmado'] and lk['arquivo'] == ARTE


def test_ato_recarrega_o_estado_da_tela(job_linkado):
    vistos = []
    c = tts._conteudo()

    def recarregar():
        vistos.append(1)
        return dict(c['estado'], recarregado=len(vistos))
    c['recarregar'] = recarregar
    s = ts.ServidorTela(c, pasta=job_linkado, modo_teste=True, atos=ta.atos_do_job(job_linkado)).iniciar()
    try:
        # um ato recusado nao recarrega
        assert _ato(s, 'linkado', {'unique_id': 'outro', 'arquivo': ARTE})[0] == 403 and vistos == []
        assert _ato(s, 'linkado', {'unique_id': UID, 'arquivo': ARTE})[:2] == (200, 200)
        assert vistos == [1] and s.estado['recarregado'] == 1
    finally:
        s.parar()


def test_ato_do_linkado_de_verdade_grava_meio_tela(job_linkado, ambiente_limpo):
    s = _servidor(job_linkado, teste=False)
    try:
        assert _ato(s, 'linkado', {'unique_id': UID, 'arquivo': ARTE})[:2] == (200, 200)
    finally:
        s.parar()
    quem = contratos.ler(job_linkado / mc.ARQUIVO_LINKADOS, mc.ESQUEMA_LINKADOS)['linkados'][0]['confirmado_por']
    assert quem['meio'] == 'tela' and quem['origem'] == 'da'
    from vapt.entrega import portao
    assert portao.confirmacao_de_teste(job_linkado) is None


# ------------------------------------------------------------------ valores de spec na tela
@pytest.fixture
def job_spec(tmp_path):
    from vapt.specs import importar
    job = tsp._job(tmp_path, {'pme/folha.pdf': sap.folha_pme_sintetica()})
    importar.importar(job)
    _laudo_de_mentira(job)
    return job


def test_specs_na_tela_listam_as_pendencias_com_o_que_o_da_precisa(job_spec):
    lista = te.specs_pendentes(job_spec)
    assert lista and all(x['valor_id'] and x['campo'] and x['descricao'] for x in lista)
    divergentes = [x for x in lista if x['leituras']]
    assert all(len(x['leituras']) >= 2 for x in divergentes)  # numero-neutro: divergencia tem duas leituras ou mais


def test_ato_da_spec_confirma_um_valor_na_janela(job_spec):
    from vapt.specs import importar, modelo
    alvo = next(x for x in te.specs_pendentes(job_spec) if not x['leituras'])
    s = _servidor(job_spec)
    try:
        assert _ato(s, 'spec_valor', {'valor_id': 'nao-existe'})[0] == 403
        assert _ato(s, 'spec_valor', {'valor_id': alvo['valor_id'], 'leitura': 0})[0] == 403
        c1, c2, p = _ato(s, 'spec_valor', {'valor_id': alvo['valor_id']})
        assert (c1, c2) == (200, 200)
        assert not any(x in p['texto'] + p['titulo'] for x in PROIBIDOS)
    finally:
        s.parar()
    acoes = importar.ler_confirmacoes(job_spec)['acoes']
    assert len(acoes) == 1 and acoes[0]['meio'] == 'medicao' and acoes[0]['por'] == 'fixture_de_teste'
    from vapt.entrega import portao
    assert portao.confirmacao_de_teste(job_spec) == 'confirmacao_de_fixture_de_teste'
    doc = contratos.ler(job_spec / 'specs' / 'rascunho.json', 'spec/1')
    v = modelo.indice_de_valores(doc)[alvo['valor_id']][2]
    assert v['situacao'] == 'confirmado' and v['confirmacao']['meio'] == 'medicao'
    assert alvo['valor_id'] not in {x['valor_id'] for x in te.specs_pendentes(job_spec)}


@pytest.fixture
def job_divergente(tmp_path):
    from vapt.specs import importar
    job = tsp._job(tmp_path, {'globo/meia.html': sap.html_meia_pagina(), 'globo/vertical.html': sap.html_vertical(),
                              'globo/orientacoes.html': sap.html_orientacoes()})
    importar.importar(job)
    _laudo_de_mentira(job)
    return job


def test_ato_da_spec_escolhe_a_leitura_de_um_divergente(job_divergente):
    from vapt.specs import importar
    job_spec = job_divergente
    alvo = next(x for x in te.specs_pendentes(job_spec) if x['leituras'])
    assert all(lei['descricao'] for lei in alvo['leituras'])
    s = _servidor(job_spec)
    try:
        assert _ato(s, 'spec_valor', {'valor_id': alvo['valor_id']})[0] == 403  # divergente pede a leitura
        assert _ato(s, 'spec_valor', {'valor_id': alvo['valor_id'], 'leitura': len(alvo['leituras'])})[0] == 403
        assert _ato(s, 'spec_valor', {'valor_id': alvo['valor_id'], 'leitura': True})[0] == 403
        assert _ato(s, 'spec_valor', {'valor_id': alvo['valor_id'], 'leitura': 1})[:2] == (200, 200)
    finally:
        s.parar()
    acoes = importar.ler_confirmacoes(job_spec)['acoes']
    assert acoes[0]['acao'] == 'escolher_leitura' and acoes[0]['leitura'] == 1 and acoes[0]['meio'] == 'medicao'


def test_ato_da_spec_de_verdade_grava_meio_tela(job_spec, ambiente_limpo):
    from vapt.specs import importar
    alvo = next(x for x in te.specs_pendentes(job_spec) if not x['leituras'])
    s = _servidor(job_spec, teste=False)
    try:
        assert _ato(s, 'spec_valor', {'valor_id': alvo['valor_id']})[:2] == (200, 200)
    finally:
        s.parar()
    a = importar.ler_confirmacoes(job_spec)['acoes'][0]
    assert a['meio'] == 'tela' and a['por'] == 'da'
    from vapt.entrega import portao
    assert portao.confirmacao_de_teste(job_spec) is None


def test_esquemas_aceitam_meio_tela():
    acao = {'n': 1, 'acao': 'confirmar', 'valor_id': 'x', 'impressao': '0' * 64, 'por': 'da', 'meio': 'tela',
            'em': '2026-11-05T10:00:00-03:00'}
    contratos.validar({'esquema': 'spec-confirmacoes/1', 'acoes': [acao]}, 'spec-confirmacoes/1')
    contratos.validar({'esquema': 'spec-confirmacoes/1', 'acoes': [dict(acao, por='fixture_de_teste', meio='medicao')]},
                      'spec-confirmacoes/1')
    with pytest.raises(contratos.ErroContrato):
        contratos.validar({'esquema': 'spec-confirmacoes/1', 'acoes': [dict(acao, meio='claude')]},
                          'spec-confirmacoes/1')


# ------------------------------------------------------------------ bloqueios em texto simples
def test_paradas_viram_texto_simples_sem_comando(job_c, monkeypatch):
    confirmar = [{'codigo': 'largura_divergente', 'medidas': {'camadas': [{'layer_id': 3}]}},
                 {'codigo': 'efeito_sobre_texto_sem_aplicar', 'medidas': {'camadas': [4]}},
                 {'codigo': 'clipping_dividido_por_texto', 'medidas': {'camadas': [5]}}]
    monkeypatch.setattr(mc, 'montar', lambda pasta: (None, [{'codigo': 'composicao_acima_do_orcamento'}], confirmar))
    laudo = {'camadas': [{'identidade': {'layer_id': 3}, 'nome': 'Titulo', 'aparencia': {}},
                         {'identidade': {'layer_id': 6}, 'nome': 'Brilho', 'aparencia': {'blend': 'SCREEN',
                                                                                         'visivel_efetiva': True}}],
             'recusas': [{'tipo': 'tempo', 'etapa': 'composicao'}]}
    ps = te.paradas(job_c, laudo)
    tipos = [p['tipo'] for p in ps]
    assert tipos.count('largura') == 1 and 'mesclagem' in tipos and 'isolador' in tipos
    assert next(p for p in ps if p['tipo'] == 'largura')['camadas'] == ['Titulo']
    assert any(p['tipo'] == 'mesclagem' and 'Brilho' in p['camadas'] for p in ps)
    for p in ps:
        assert p['texto'] and not any(x in p['texto'] for x in PROIBIDOS), p


def test_paradas_de_um_job_sem_problema_e_vazia(job_c, monkeypatch):
    monkeypatch.setattr(mc, 'montar', lambda pasta: (None, [], []))
    assert te.paradas(job_c, {'camadas': [], 'recusas': []}) == []


def test_paradas_com_contrato_ilegivel_nao_quebram_a_tela(job_c, monkeypatch):
    def quebra(pasta):
        raise ValueError('x')
    monkeypatch.setattr(mc, 'montar', quebra)
    assert te.paradas(job_c, {'camadas': [], 'recusas': []}) == []


def test_bloqueio_de_fase_na_tela_nao_leva_comando(job_c):
    estado = json.loads((job_c / 'estado.json').read_text(encoding='utf-8'))
    estado['fases']['fontes'] = {'situacao': 'ok', 'bloqueio': {'situacao': 'ok_com_bloqueio',
                                                                'o_que_fazer': 'Rode "vapt job proxima".',
                                                                'contagens': {}}}
    b = te.bloqueio_na_tela('fontes', estado['fases']['fontes']['bloqueio'])
    assert b['descricao'] and b['texto'] and not any(x in b['texto'] for x in PROIBIDOS)


# ------------------------------------------------------------------ no Chromium sem janela
def test_passo_1_no_chromium(job_galeria):  # noqa: F811
    from playwright.sync_api import sync_playwright

    import test_tela_palco as tp
    from vapt.chromium import navegador
    c = te.montar(job_galeria)
    assert 'modo_dados' not in c['estado']['lido']
    assert callable(c.get('recarregar'))
    navegador.apontar_playwright()
    with ts.ServidorTela(c, pasta=job_galeria, modo_teste=True, atos=ta.atos_do_job(job_galeria)) as srv, \
            sync_playwright() as pw:
        nav = pw.chromium.launch(headless=True, args=list(navegador.ARGUMENTOS))
        pg = nav.new_context(viewport={'width': 2048, 'height': 720}).new_page()  # numero-neutro: a tela do Duda
        try:
            try:
                pg.goto(srv.url_entrada, wait_until='commit')
            except Exception:  # noqa: BLE001 - o 204 nao completa a navegacao
                pass
            pg.goto(srv.url_pagina, wait_until='load')
            tp._esperar(pg, tp.JS_PRONTO)
            assert pg.evaluate('''() => document.querySelectorAll(
                "#t-modo, #lido-modo, #enviado-legenda, [data-ato=modo_dados], [data-modo]").length''') == 0
            texto = pg.evaluate('() => document.getElementById("passo-lido").textContent')
            assert not any(x in texto for x in PROIBIDOS), texto
            assert 'Enviado ao Claude' not in texto and 'modo de dados' not in texto.lower()
            faltam = pg.evaluate('''() => Array.from(document.querySelectorAll("#itens-faltam li"))
                .map(li => li.textContent)''')
            assert not any('modo de dados' in x.lower() for x in faltam), faltam
            assert pg.evaluate('() => document.querySelectorAll("form, [onerror]").length') == 0
        finally:
            nav.close()
        assert srv.contagem['csrf_recusado'] == 0
    assert not (job_galeria / ARQUIVO_MODO_ANTIGO).exists()


from test_tela_galeria import job_galeria  # noqa: E402,F401 - fixture do job sintetico com galeria
