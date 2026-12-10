# -*- coding: utf-8 -*-
"""M7a, fatia 1: o caminho de escrita da tela, a prova humana pela janela e o rascunho.

Criterios de pronto cobertos aqui (decisoes-v1.md, 159, 164, 167 e 170; proposta do M7, secao 2, 159b, 159c, 160b,
160c e 164; secao 3, linhas Escritas, Teto do corpo da requisicao e Gravacao do rascunho; secao 4, fatia a4):
  - so POST, e so nas rotas da tabela de escrita; cada recusa (sem CSRF, Origin errado ou ausente, Sec-Fetch-Site de
    fora, Host errado, formulario, tipo errado, corpo acima do teto, corpo sem tamanho, JSON quebrado, campo fora do
    esquema, rota fora da tabela, sem cookie) e 404 ou 403, sem corpo, e nada e gravado;
  - o token CSRF vai so na pagina servida (meta), por sessao, e nunca no estado;
  - o rascunho (briefing/rascunho.json): ida e volta, gravacao atomica, a espera da gravacao vem do registro de
    limites, a chave e o hash do laudo (rascunho de outro laudo nunca volta calado) e o preparar e o portao de entrega
    so leem o briefing confirmado; a resposta do autosave leva os campos do servidor de cada familia, lidos como o
    GET os le;
  - o Disparo da tela (meio tela) nasce so de um pedido de uso unico confirmado na janela; cancelar nao grava nada;
    o modo de teste grava origem fixture_de_teste e meio medicao, nunca num job com briefing ou rascunho do DA;
  - o servidor de verdade nao abre a escrita num processo com as marcas do Claude, e o processo de fundo cai para so
    leitura nesse caso;
  - no Chromium sem janela: a gravacao do rascunho espera o DA parar de clicar, a escolha volta ao reabrir, e a
    confirmacao na janela abre sem opcao marcada, com Cancelar sem efeito;
  - a escrita da tela so sai com o Disparo confirmado na janela (exigir_tela); a escrita direta em briefing/**,
    derivacao/** e estado.json pelo Claude so a instrucao das skills proibe (decisao n 226; risco declarado).
Tudo sintetico: laudo de mentira para as rotas e o job de test_tela_galeria para o navegador.
"""
import json

import pytest

from apoio import derivacao as ap
from apoio import leitura as alei
from apoio import job as ajob
from apoio import pagina as apag
from apoio import servidor as asrv
from vapt import contratos, humano, limites
from vapt.briefing import modelo as mb
from vapt.derivacao import galeria as mg
from vapt.tela import forma
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts


@pytest.fixture
def job(tmp_path):
    return ajob.pasta_de_job(tmp_path)


@pytest.fixture
def chamadas():
    return []


@pytest.fixture
def srv(job, chamadas):
    s = ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True, atos=asrv.atos(chamadas)).iniciar()
    yield s
    s.parar()


# ------------------------------------------------------------------ o token da pagina
def test_csrf_vai_so_na_pagina_e_e_por_sessao(srv, job, chamadas):
    biscoito = asrv.entrar(srv)
    pagina = asrv.pedir(srv, '/', cookie=biscoito)[2].decode('utf-8')
    assert '<meta name="dsd-csrf" content="%s">' % srv.csrf in pagina
    assert srv.csrf not in asrv.pedir(srv, '/api/estado', cookie=biscoito)[2].decode('utf-8')
    assert len({srv.csrf, srv.token, srv.sessao}) == 3  # numero-neutro: tres segredos diferentes
    outro = ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True, atos=asrv.atos(chamadas))
    assert outro.csrf != srv.csrf


def test_servidor_so_de_leitura_nao_tem_csrf_nem_escrita():
    s = ts.ServidorTela(asrv.conteudo()).iniciar()
    try:
        biscoito = asrv.entrar(s)
        pagina = asrv.pedir(s, '/', cookie=biscoito)[2].decode('utf-8')
        assert '<meta name="dsd-csrf" content="">' in pagina and s.csrf is None
        assert asrv.escrever(s, '/api/rascunho', {}, cookie=biscoito, csrf='x')[0] == 404
        assert asrv.pedir(s, '/api/rascunho', cookie=biscoito)[0] == 404
    finally:
        s.parar()


# ------------------------------------------------------------------ recusas da escrita


@pytest.mark.parametrize('caso', sorted(asrv.RECUSAS))
def test_cada_recusa_da_escrita_e_403_ou_404_sem_corpo_e_nada_gravado(srv, job, caso):
    biscoito = asrv.entrar(srv)
    kw = dict(asrv.RECUSAS[caso])
    corpo = kw.pop('corpo', None)
    dados = None if corpo is not None else asrv.rascunho(srv)
    codigo, cab, resto = asrv.escrever(srv, '/api/rascunho', dados, cookie=biscoito, corpo=corpo, **kw)
    assert codigo in (403, 404), (caso, codigo)
    assert resto == b'' and cab['content-length'] == ['0']
    assert not (job / tr.ARQUIVO).exists()


def test_corpo_acima_do_teto_e_recusado_sem_ler(srv, job):
    biscoito = asrv.entrar(srv)
    teto = int(limites.valor('tela.corpo_max_bytes'))
    assert srv.corpo_max == teto
    codigo, _cab, resto = asrv.escrever(srv, '/api/rascunho', cookie=biscoito, corpo=b'',
                                    extra=[('Content-Length', str(teto + 1))])
    assert codigo == 403 and resto == b''
    assert srv.contagem['corpo_recusado'] == 1 and not (job / tr.ARQUIVO).exists()


def test_teto_do_corpo_tem_fonte_e_e_a_calibrar():
    lim = limites.obter('tela.corpo_max_bytes')
    assert lim.valor == 2 * 1024 * 1024 and lim.fonte is not None and lim.situacao == 'a_calibrar'
    assert lim.efeito == 'registra' and 'Origem:' in lim.nota
    esp = limites.obter('tela.rascunho_espera_ms')
    assert esp.valor == 500 and esp.fonte is not None and esp.situacao == 'a_calibrar' and esp.efeito == 'registra'


@pytest.mark.parametrize('rota', ['/api/outra', '/api/rascunho/x', '/api/ato', '/api/estado', '/fonte/f01', '/'])
def test_post_fora_da_tabela_de_escrita_da_404(srv, rota):
    biscoito = asrv.entrar(srv)
    assert asrv.escrever(srv, rota, {}, cookie=biscoito)[0] == 404


@pytest.mark.parametrize('metodo', ['PUT', 'DELETE', 'PATCH', 'OPTIONS'])
def test_outro_metodo_na_rota_de_escrita_da_404(srv, metodo):
    biscoito = asrv.entrar(srv)
    codigo = asrv.pedir(srv, '/api/rascunho', metodo=metodo, cookie=biscoito,
                        extra=[('Content-Type', 'application/json'), ('Origin', srv.origem),
                               ('Sec-Fetch-Site', 'same-origin'), ('X-Vapt-CSRF', srv.csrf)],
                        corpo=b'{}')[0]
    assert codigo == 404
    assert set(ts.METODOS) == {'GET', 'POST'}


def test_escrita_sem_cookie_da_404(srv, job):
    codigo, _c, resto = asrv.escrever(srv, '/api/rascunho', asrv.rascunho(srv), cookie=None)
    assert codigo == 404 and resto == b'' and not (job / tr.ARQUIVO).exists()


def test_get_nas_rotas_so_de_escrita_da_404(srv):
    biscoito = asrv.entrar(srv)
    for rota in ('/api/ato/pedir', '/api/ato/confirmar', '/api/ato/cancelar'):
        assert asrv.pedir(srv, rota, cookie=biscoito)[0] == 404


@pytest.mark.parametrize('mexer', [
    lambda d: d.update(extra=1),
    lambda d: d.update(job_id='cd' * 16),
    lambda d: d.update(origem='da'),
    lambda d: d['familias'].update({'Fora Do Padrao': {'versao': None, 'confirmada': False, 'edicoes': []}}),
    lambda d: d['familias']['vertical-1'].update(confirmada='sim'),
    lambda d: d['familias']['vertical-1']['edicoes'].append({'elemento': 'el1', 'acao': 'pintar'}),
])
def test_rascunho_fora_do_esquema_e_recusado(srv, job, mexer):
    biscoito = asrv.entrar(srv)
    d = asrv.rascunho(srv)
    mexer(d)
    codigo, _c, resto = asrv.escrever(srv, '/api/rascunho', d, cookie=biscoito)
    assert codigo == 403 and resto == b'' and not (job / tr.ARQUIVO).exists()


# ------------------------------------------------------------------ rascunho
def test_rascunho_ida_e_volta(srv, job):
    biscoito = asrv.entrar(srv)
    d = asrv.rascunho(srv, **{'vertical-1': {'versao': 'espelhado', 'confirmada': False,
                                         'edicoes': [{'elemento': 'el2', 'acao': 'mover', 'dx': 0.1, 'dy': -0.05}]},
                          'faixa-1': {'versao': None, 'confirmada': False, 'edicoes': []}})
    codigo, cab, corpo = asrv.escrever(srv, '/api/rascunho', d, cookie=biscoito)
    assert codigo == 200, codigo
    gravado = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
    assert gravado['esquema'] == tr.ESQUEMA and gravado['origem'] == mb.ORIGEM_FIXTURE
    assert gravado['laudo_sha256'] == srv.laudo_sha256 and gravado['familias'] == d['familias']
    assert json.loads(corpo)['atualizado_em'] == gravado['atualizado_em']
    # volta pela rota de leitura, com a espera da gravacao do registro de limites
    lido = json.loads(asrv.pedir(srv, '/api/rascunho', cookie=biscoito)[2])
    assert lido['rascunho']['familias'] == d['familias'] and lido['de_outro_laudo'] is False
    assert lido['espera_ms'] == limites.valor('tela.rascunho_espera_ms')
    # gravacao atomica: nenhum temporario fica na pasta
    assert sorted(p.name for p in (job / 'briefing').iterdir()) == ['rascunho.json']
    assert srv.contagem['rascunho'] == 1 and srv.contagem['rascunho_lido'] == 1


def _confirmada(formatos, pecas):
    """A familia confirmada pelo ato da janela, como o rascunho a grava."""
    conf = {'origem': mb.ORIGEM_FIXTURE, 'meio': 'tela', 'em': '2026-12-09T10:00:00', 'galeria': mg.GALERIA_VERSAO,
            'formatos': list(formatos), 'pecas': pecas}
    return {'versao': None, 'confirmada': True, 'edicoes': [], 'confirmacao': conf}


def test_resposta_do_autosave_leva_os_campos_do_servidor_como_o_get(job, chamadas):
    """A resposta do POST do autosave leva, de cada familia, os campos que so o servidor grava, ja lidos pela regra
    da confirmacao do GET (rascunho.sem_confirmacao_velha). A familia confirmada que perde a confirmacao na leitura
    (um formato com spec por confirmar, um formato que saiu) ja vem sem ela."""
    pecas = {'espera': '1' * 64, 'segue': '2' * 64, 'saiu': '3' * 64}
    formatos = {'espera': ['v300'], 'segue': ['mesmo'], 'saiu': ['a', 'b']}
    conteudo = asrv.conteudo()
    # na tela agora: o v300 espera a spec, e o b saiu da familia 'saiu'
    conteudo['familias'] = {
        g: forma.familia({}, None, fs if g != 'saiu' else ['a'], versoes=[], partida=None, pecas=pecas[g],
                         por_confirmar={'v300'}, copiar_de=[]) for g, fs in formatos.items()}
    gravado = {'esquema': tr.ESQUEMA, 'job_id': ap.JOB, 'laudo_sha256': tr.laudo_sha256(job),
               'origem': mb.ORIGEM_FIXTURE, 'atualizado_em': '2026-12-09T10:00:00',
               'familias': {g: dict(_confirmada(fs, pecas[g]), formatos=list(fs)) for g, fs in formatos.items()}}
    (job / 'briefing').mkdir()
    contratos.gravar(job / tr.ARQUIVO, gravado, tr.ESQUEMA)
    s = ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=asrv.atos(chamadas)).iniciar()
    try:
        biscoito = asrv.entrar(s)
        # a pagina manda as tres confirmadas, com as escolhas gravadas e sem os campos do servidor
        pagina = {g: {'versao': None, 'confirmada': True, 'edicoes': []} for g in formatos}
        codigo, _cab, corpo = asrv.escrever(s, '/api/rascunho', asrv.rascunho(s, **pagina), cookie=biscoito)
        assert codigo == 200, codigo
        resposta = json.loads(corpo)['familias']
        lido = json.loads(asrv.pedir(s, '/api/rascunho', cookie=biscoito)[2])['rascunho']
    finally:
        s.parar()
    assert resposta == tr.campos_do_servidor(lido)
    assert {g for g, f in lido['familias'].items() if f['confirmada']} == {'segue'}
    # a confirmacao fica gravada no disco: so a leitura a tira
    disco = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))['familias']
    assert all(f['confirmada'] and 'confirmacao' in f for f in disco.values())
    assert resposta['segue'] == {'confirmacao': gravado['familias']['segue']['confirmacao'], 'formatos': ['mesmo']}
    assert resposta['espera'] == {'formatos': ['v300']} and resposta['saiu'] == {'formatos': ['a', 'b']}


def test_rascunho_de_outro_laudo_e_recusado_e_nunca_volta_calado(srv, job):
    biscoito = asrv.entrar(srv)
    d = asrv.rascunho(srv)
    d['laudo_sha256'] = '0' * 64
    assert asrv.escrever(srv, '/api/rascunho', d, cookie=biscoito)[0] == 403
    assert not (job / tr.ARQUIVO).exists()
    # um rascunho valido, e depois o PSD relido (laudo novo): o rascunho velho nao volta
    assert asrv.escrever(srv, '/api/rascunho', asrv.rascunho(srv), cookie=biscoito)[0] == 200
    (job / 'laudo' / 'laudo.json').write_text('{"laudo": "relido"}', encoding='utf-8')
    novo = ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True).iniciar()
    try:
        b2 = asrv.entrar(novo)
        lido = json.loads(asrv.pedir(novo, '/api/rascunho', cookie=b2)[2])
        assert lido['rascunho'] is None and lido['de_outro_laudo'] is True
        # e o servidor novo nao aceita o rascunho com o hash velho
        velho = asrv.rascunho(srv)
        assert asrv.escrever(novo, '/api/rascunho', velho, cookie=b2)[0] == 403
    finally:
        novo.parar()
    assert tr.ler(job, tr.laudo_sha256(job)) == (None, True)


def test_rascunho_corrompido_nao_volta(job):
    (job / 'briefing').mkdir()
    (job / tr.ARQUIVO).write_text('{"esquema": "rascunho-tela/1"', encoding='utf-8')
    assert tr.ler(job, tr.laudo_sha256(job)) == (None, True)
    assert tr.ler(job / 'nada', None) == (None, False)


def test_rascunho_solto_e_ignorado_pelo_briefing_e_pelo_portao(job):
    (job / 'briefing').mkdir()
    (job / tr.ARQUIVO).write_text(json.dumps({'esquema': tr.ESQUEMA}), encoding='utf-8')
    assert tr.ARQUIVO != mb.ARQUIVO
    assert mb.ler(job) is None
    assert mb.conferir_para_entrega(job) == (False, 'sem_briefing')


def test_preparar_da_derivacao_le_so_o_briefing_confirmado():
    import inspect

    from vapt.derivacao import nucleo as nd
    fonte = inspect.getsource(nd)
    assert 'rascunho.json' not in fonte and 'tela.rascunho' not in fonte


# ------------------------------------------------------------------ atos confirmados na janela


def test_pedir_devolve_o_texto_da_confirmacao_sem_resposta_marcada(srv, chamadas):
    biscoito = asrv.entrar(srv)
    codigo, p = asrv.pedir_ato(srv, biscoito)
    assert codigo == 200 and len(p['pedido']) == 32  # numero-neutro: 16 bytes em hexadecimal
    assert (p['titulo'], p['texto'], p['sim'], p['nao']) == ('Confirmar o teste', 'Este é um ato de teste.',
                                                            'Confirmar', 'Cancelar')
    assert 'padrao' not in p and 'marcada' not in p and chamadas == []


def test_cancelar_nao_grava_nada_e_gasta_o_pedido(srv, job, chamadas):
    biscoito = asrv.entrar(srv)
    antes = sorted(p.name for p in job.rglob('*'))
    _c, p = asrv.pedir_ato(srv, biscoito)
    codigo, _cab, resto = asrv.escrever(srv, '/api/ato/cancelar', {'pedido': p['pedido']}, cookie=biscoito)
    assert codigo == 204 and resto == b''
    assert asrv.escrever(srv, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                     cookie=biscoito)[0] == 403
    assert chamadas == [] and sorted(p.name for p in job.rglob('*')) == antes


def test_confirmar_gera_um_disparo_de_teste_de_uso_unico(srv, chamadas):
    biscoito = asrv.entrar(srv)
    _c, p = asrv.pedir_ato(srv, biscoito)
    codigo, _cab, corpo = asrv.escrever(srv, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                                    cookie=biscoito)
    assert codigo == 200 and json.loads(corpo) == {'feito': True}
    assert len(chamadas) == 1
    d, dados = chamadas[0]
    assert d.meio == humano.MEIO_MEDICAO and d.origem == mb.ORIGEM_FIXTURE and d.comando == asrv.COMANDO
    assert dados == {}
    # o selo foi gasto pelo ato: o mesmo disparo nao serve de novo
    with pytest.raises(humano.ErroHumano):
        humano.conferir(d, asrv.COMANDO)
    # o pedido vale uma vez
    assert asrv.escrever(srv, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                     cookie=biscoito)[0] == 403
    assert len(chamadas) == 1


@pytest.mark.parametrize('corpo', [{'resposta': 'confirmar'}, {'pedido': 'x' * 32, 'resposta': 'confirmar'},
                                   'sem_resposta', 'resposta_outra'])
def test_confirmar_sem_pedido_valido_ou_sem_resposta_explicita_e_recusado(srv, chamadas, corpo):
    biscoito = asrv.entrar(srv)
    _c, p = asrv.pedir_ato(srv, biscoito)
    if corpo == 'sem_resposta':
        corpo = {'pedido': p['pedido']}
    elif corpo == 'resposta_outra':
        corpo = {'pedido': p['pedido'], 'resposta': 'sim'}
    assert asrv.escrever(srv, '/api/ato/confirmar', corpo, cookie=biscoito)[0] == 403
    assert chamadas == []


def test_pedido_novo_derruba_o_anterior(srv, chamadas):
    biscoito = asrv.entrar(srv)
    _c, p1 = asrv.pedir_ato(srv, biscoito)
    _c, p2 = asrv.pedir_ato(srv, biscoito)
    assert asrv.escrever(srv, '/api/ato/confirmar', {'pedido': p1['pedido'], 'resposta': 'confirmar'},
                     cookie=biscoito)[0] == 403
    assert asrv.escrever(srv, '/api/ato/confirmar', {'pedido': p2['pedido'], 'resposta': 'confirmar'},
                     cookie=biscoito)[0] == 200
    assert len(chamadas) == 1


def test_ato_desconhecido_ou_com_dados_e_recusado(srv, chamadas):
    biscoito = asrv.entrar(srv)
    assert asrv.pedir_ato(srv, biscoito, nome='aprovar')[0] == 403
    assert asrv.pedir_ato(srv, biscoito, dados={'x': 1})[0] == 403
    assert chamadas == []


def test_ato_com_comando_que_nao_e_humano_e_recusado_na_montagem(job):
    with pytest.raises(ValueError):
        ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True,
                        atos={'x': ts.Ato(comando='tela abrir', titulo='t', texto='t', sim='s', nao='n',
                                          executar=lambda d, x: {})})
    with pytest.raises(ValueError):
        ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True,
                        atos={'Fora Do Padrao': ts.Ato(comando=asrv.COMANDO, titulo='t', texto='t', sim='s', nao='n',
                                                       executar=lambda d, x: {})})


# ------------------------------------------------------------------ o Disparo da tela no humano
def test_disparo_da_tela_pede_a_confirmacao_e_uma_sessao_registrada():
    sessao = humano.abrir_sessao_tela(teste=True)
    try:
        with pytest.raises(humano.ErroHumano):
            humano.exigir_tela(asrv.COMANDO, sessao, confirmado=False)
        forjada = humano.SessaoTela(chave='0' * 32, teste=True)
        with pytest.raises(humano.ErroHumano):
            humano.exigir_tela(asrv.COMANDO, forjada, confirmado=True)
        with pytest.raises(ValueError):
            humano.exigir_tela('tela abrir', sessao, confirmado=True)
        d = humano.exigir_tela(asrv.COMANDO, sessao, confirmado=True)
        assert humano.conferir(d, asrv.COMANDO) is d and d.meio == humano.MEIO_MEDICAO
    finally:
        humano.fechar_sessao_tela(sessao)
    with pytest.raises(humano.ErroHumano):
        humano.exigir_tela(asrv.COMANDO, sessao, confirmado=True)


def test_sessao_de_verdade_recusa_o_processo_com_as_marcas_do_claude(ambiente_limpo, monkeypatch, job):
    monkeypatch.setenv('CLAUDECODE', '1')
    with pytest.raises(humano.ErroHumano) as e:
        humano.abrir_sessao_tela()
    assert str(e.value) == 'processo_aberto_pelo_claude'
    with pytest.raises(humano.ErroHumano):
        ts.ServidorTela(asrv.conteudo(), pasta=job)
    monkeypatch.delenv('CLAUDECODE')
    monkeypatch.setenv('TERM_PROGRAM', 'claude-desktop')
    with pytest.raises(humano.ErroHumano):
        humano.abrir_sessao_tela()


def test_sessao_de_verdade_no_ambiente_limpo_da_meio_tela(ambiente_limpo, job, chamadas):
    s = ts.ServidorTela(asrv.conteudo(), pasta=job, atos=asrv.atos(chamadas)).iniciar()
    try:
        biscoito = asrv.entrar(s)
        assert asrv.escrever(s, '/api/rascunho', asrv.rascunho(s), cookie=biscoito)[0] == 200
        assert json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))['origem'] == mb.ORIGEM_RASCUNHO
        _c, p = asrv.pedir_ato(s, biscoito)
        assert asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                         cookie=biscoito)[0] == 200
        d = chamadas[0][0]
        assert d.meio == humano.MEIO_TELA and d.origem == mb.ORIGEM_DA
        assert d.registro()['meio'] == 'tela' and 'selo' not in d.registro()
    finally:
        s.parar()


def test_exigir_do_terminal_nunca_da_meio_tela(pessoa):
    d = pessoa.exigir(asrv.COMANDO)
    assert d.meio == 'terminal' and d.origem == mb.ORIGEM_DA


# ------------------------------------------------------------------ modo de teste so em job sintetico
def test_modo_de_teste_recusa_job_com_briefing_do_da(job):
    (job / 'briefing').mkdir()
    (job / mb.ARQUIVO).write_text(json.dumps({'cabecalho': {'origem': mb.ORIGEM_DA}}), encoding='utf-8')
    with pytest.raises(ValueError):
        ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True)


def test_modo_de_teste_recusa_job_com_rascunho_do_da(job):
    (job / 'briefing').mkdir()
    (job / tr.ARQUIVO).write_text(json.dumps({'origem': mb.ORIGEM_RASCUNHO}), encoding='utf-8')
    with pytest.raises(ValueError):
        ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True)


@pytest.mark.parametrize('arquivo, dados', [
    # revisao do M7a: alem do briefing e do rascunho, qualquer decisao do DA ja gravada no job tira o modo de teste
    ('briefing/linkados-confirmados.json', {'linkados': [{'confirmado_por': {'meio': 'terminal', 'quando': 'x'}}]}),
    ('briefing/linkados-confirmados.json',
     {'linkados': [{'confirmado_por': {'meio': 'tela', 'quando': 'x', 'origem': 'da'}}]}),
    ('specs/confirmacoes.json', {'acoes': [{'por': 'da', 'meio': 'terminal'}]}),
    ('briefing/modo-dados.json', {'origem': 'da', 'valor': 'c'}),
    ('briefing/linkados-confirmados.json', 'nao e json'),
])
def test_modo_de_teste_recusa_job_com_decisao_do_da(job, arquivo, dados):
    arq = job / arquivo
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(dados if isinstance(dados, str) else json.dumps(dados), encoding='utf-8')
    with pytest.raises(ValueError):
        ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True)


def test_modo_de_teste_aceita_job_so_com_decisoes_de_teste(job):
    (job / 'briefing').mkdir()
    (job / 'briefing' / 'linkados-confirmados.json').write_text(json.dumps(
        {'linkados': [{'confirmado_por': {'meio': 'medicao', 'quando': 'x', 'origem': 'fixture_de_teste'}}]}),
        encoding='utf-8')
    (job / 'briefing' / 'modo-dados.json').write_text(json.dumps({'origem': 'fixture_de_teste', 'valor': 'c'}),
                                                      encoding='utf-8')
    (job / 'specs').mkdir()
    (job / 'specs' / 'confirmacoes.json').write_text(json.dumps({'acoes': [{'por': 'fixture_de_teste'}]}),
                                                     encoding='utf-8')
    ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=True)


def test_servidor_com_escrita_pede_o_laudo(tmp_path):
    with pytest.raises(ValueError):
        ts.ServidorTela(asrv.conteudo(), pasta=tmp_path, modo_teste=True)


def test_processo_de_fundo_cai_para_so_leitura_com_as_marcas_do_claude(ambiente_limpo, monkeypatch, job):
    from vapt.tela import processo
    monkeypatch.setenv('CLAUDECODE', '1')
    assert processo.opcoes_do_servidor(job) == {}
    monkeypatch.delenv('CLAUDECODE')
    assert processo.opcoes_do_servidor(job) == {'pasta': job}


def test_varredura_do_fecho_procura_tambem_o_csrf(srv, tmp_path):
    from vapt.tela import processo
    perfil = tmp_path / 'perfil'
    perfil.mkdir()
    (perfil / 'Sessao').write_bytes(b'x' + srv.csrf.encode('ascii') + b'y')
    assert processo.varrer_fechado(perfil, srv)['segredos'] == 1


# ------------------------------------------------------------------ no Chromium sem janela


def test_rascunho_espera_e_confirmacao_no_chromium(job_galeria):  # noqa: F811
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import estado as te
    c = te.montar(job_galeria)
    chamadas = []
    navegador.apontar_playwright()
    with ts.ServidorTela(c, pasta=job_galeria, modo_teste=True, atos=asrv.atos(chamadas)) as srv, \
            sync_playwright() as pw:
        nav = apag.lancar(pw)
        p = apag.Pagina.abrir(nav, srv, janela=(2048, 720))  # numero-neutro: a tela do Duda (decisao 157)
        pg = p.pg
        try:
            assert pg.evaluate('() => document.querySelector("meta[name=dsd-csrf]").content') == srv.csrf
            # 0.10.0 (decisao 199): a familia abre no arquivo de edicao, o unico com a galeria
            ref = apag.abrir(pg, c['estado'], 'vertical')
            familia = pg.evaluate('() => document.querySelector("#composicoes [aria-selected=true]").dataset.grupo')
            vs = c['previas'][ref]['galeria']['variantes']
            # a primeira versao vem do motor sem clique: nada e gravado. A pagina marca "pendente" na hora da mudanca
            # (tela.js, mudouRascunho), e a rede ociosa traz de volta a gravacao que tiver saido
            p.sem_gravacao(lambda: None)
            assert alei.rascunho_gravado(job_galeria) is None and srv.contagem['rascunho'] == 0
            # tres cliques seguidos: uma gravacao so, com a ultima escolha
            for n in (2, 3, 2):
                pg.evaluate('n => document.querySelector("#variantes [role=tab]:nth-child(" + n + ")").click()', n)
            apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""')
            # o "salvo" so vem com nada esperando (tela.js, gravarRascunho): nenhuma gravacao depois dele
            p.sem_gravacao(lambda: None)
            assert srv.contagem['rascunho'] == 1
            r = alei.rascunho_gravado(job_galeria)
            assert r['familias'][familia]['versao'] == vs[1]['id'] and r['origem'] == mb.ORIGEM_FIXTURE
            assert 'salvo' in pg.evaluate('() => document.getElementById("selo").textContent').lower()
            # reabrir a tela: a escolha volta
            pg.reload(wait_until='load')
            apag.esperar(pg, apag.JS_PRONTO)
            pg.evaluate('() => document.querySelector("#passos [data-passo=pecas]").click()')
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')
            apag.abrir(pg, c['estado'], 'vertical')
            assert apag.variante_no_palco(pg) == vs[1]['id']
            # a confirmacao na janela: nenhuma opcao marcada, Cancelar nao faz nada
            pg.evaluate('''() => { const b = document.createElement("button"); b.type = "button";
                b.id = "ato-teste"; b.dataset.ato = "teste"; b.textContent = "Teste"; document.body.appendChild(b); }''')
            pg.evaluate('() => document.getElementById("ato-teste").click()')
            apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
            dialogo = pg.evaluate('''() => { const d = document.getElementById("confirmacao");
                return [d.querySelector("h2").textContent, d.querySelector(".confirmacao-texto").textContent,
                        Array.from(d.querySelectorAll("button")).map(b => b.textContent),
                        d.contains(document.activeElement) && document.activeElement.tagName,
                        d.querySelectorAll("[autofocus], input:checked, [aria-checked=true]").length]; }''')
            assert dialogo[0] == 'Confirmar o teste' and dialogo[1] == 'Este é um ato de teste.'
            assert sorted(dialogo[2]) == ['Cancelar', 'Confirmar']
            assert dialogo[3] != 'BUTTON' and dialogo[4] == 0, dialogo
            pg.keyboard.press('Enter')  # Enter sem opcao em foco nao confirma
            assert pg.evaluate('() => document.getElementById("confirmacao").open')
            pg.keyboard.press('Escape')
            apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "" : "1"')
            # o "cancelado" vem depois da resposta do /api/ato/cancelar (tela.js)
            apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "cancelado" ? "1" : ""')
            assert chamadas == [] and srv.contagem['ato_cancelar'] == 1
            assert pg.evaluate('() => document.documentElement.dataset.estadoAto') == 'cancelado'
            # de novo, agora confirmando
            pg.evaluate('() => document.getElementById("ato-teste").click()')
            apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
            pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao button"))
                .find(b => b.textContent === "Confirmar").click()''')
            apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "" : "1"')
            apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
            assert len(chamadas) == 1 and chamadas[0][0].meio == humano.MEIO_MEDICAO
            assert 'conseguiu' not in pg.evaluate('() => document.getElementById("selo").textContent')
            assert pg.evaluate('() => document.querySelectorAll("form, [onerror]").length') == 0
        finally:
            nav.close()
        contagem = dict(srv.contagem)
    assert contagem['proibido'] == 0 and contagem['sem_cookie'] == 0 and contagem['csrf_recusado'] == 0
