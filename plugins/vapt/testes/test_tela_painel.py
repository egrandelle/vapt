# -*- coding: utf-8 -*-
"""M7b, B5: o painel de situacao por formato da tela (vapt.tela.estado.painel_dos_formatos), com a lista "o que
mudou" da fase A, o historico de versoes so para leitura e os botoes "Renderizar todos"
(antes "Renderizar os afetados") e "Aprovar" ligados aos
atos do B2 e do B4 (decisoes do Duda Q2, Q3, Q4, Q11, Q12, Q13 e Q14).

Criterio de pronto do plano: o DA ve, sem abrir arquivo, quais formatos cairam, por que e o que mudou em cada um.
Cobertos aqui:
  - a situacao de cada formato: sem layout, layout pronto (derivado), render parado (pede render), render
    desatualizado, renderizado, aprovado e aprovacao caida, com o motivo numa frase simples e a marca de pede render;
  - "o que mudou": os itens da ultima versao do historico que mexeu no formato (briefing/historico/mudancas), com a
    caixa de antes e de depois, ate o formato ser aprovado de novo; arquivo mexido ou ilegivel fica de fora;
  - o historico de versoes, da mais nova para a mais antiga, com a data, a origem e os formatos afetados;
  - o estado servido traz o painel na montagem e depois de cada ato (recarregar);
  - no Chromium, a 1280 px de largura: as linhas, o antes e o depois sobre a imagem, o render dos afetados com uma
    confirmacao, a aprovacao com a imagem final na janela e o lado do giro escolhido na janela, sem rolagem lateral.
Tudo sintetico: o job de test_tela_ato_aprovar (PSD de apoio.derivacao, fonte inventada, tres formatos
renderizados por selos de teste) e o meio de teste da tela.
"""
import json
import re
import shutil
import sys

import pytest

from apoio import derivacao as ap
from apoio import job as ajob
from apoio import aprovar as aapr
from apoio import cadeia as acad
from apoio import pagina as apag
from apoio import ato_render as aren
from apoio import fontes as fap
from apoio import jobs_da_tela as ajt
from apoio import kv_hostil as ahos
from apoio import leitura as alei
from apoio import lido as alid
from apoio import render as rap
from apoio import servidor as asrv
from vapt import arquivos, contratos, humano
from vapt.briefing import historico
from vapt.briefing import modelo as mb
from vapt.briefing import salvar
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.entrega import nucleo_aprovar
from vapt.job import nucleo
from vapt.render import execucao
from vapt.tela import estado as te

# o isolador dos filhos roda so no Windows; os dois testes de 092 e 096 (C4) rodam em qualquer sistema, como la
SO_WINDOWS = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')

IDS = aapr.IDS
NOMES = aapr.NOMES
# familia_sem_confirmacao: o formato que o render pula e o aprovar recusa (decisoes-v1.md, n 225, resposta 7)
SITUACOES = ('sem_derivacao', 'derivado', 'pede_render', 'desatualizado', 'renderizado', 'aprovado',
             'aprovacao_caida', 'familia_sem_confirmacao')
TRACO = re.compile('[–—]')


@pytest.fixture
def job(renderizado, tmp_path):  # noqa: F811
    return ajob.copiar_job(renderizado, tmp_path)


def _painel(job):
    return {f['id']: f for f in te.painel_dos_formatos(job)['formatos']}


def _aprovar(job, formatos):
    """A aprovacao pelo nucleo comum com o selo de teste da tela (o caminho do ato de aprovar, sem a janela)."""
    sessao = humano.abrir_sessao_tela(teste=True)
    try:
        with nucleo.Trava(job):
            conf = nucleo_aprovar.conferir(job, formatos)
            d = humano.exigir_tela('aprovar', sessao, confirmado=True)
            nucleo_aprovar.confirmar(job, formatos, nucleo_aprovar.vista(conf), d)
    finally:
        humano.fechar_sessao_tela(sessao)


def _mudar_so_perto(job, itens=None):
    """A troca de funcao da camada que so existe em perto, gravada como o salvar seletivo grava: o briefing com o
    historico (a entrada nova no indice com os afetados), o que mudou em briefing/historico/mudancas/<seq>.json e a
    derivacao so de perto. itens: os da diferenca (por padrao, uma frase de funcao e um moveu com as caixas)."""
    lid = acad.ids(job)['texto-apoio']
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    next(x for x in b['funcoes'] if x['layer_id'] == lid).update(funcao=ap.decisao('informacao_de_evento'))
    if itens is None:
        eid, c = acad.caixa(job, 'perto')
        itens = [{'tipo': 'funcao', 'elemento': eid, 'frase': 'O texto de apoio virou informação de evento.'},
                 {'tipo': 'moveu', 'elemento': eid, 'frase': 'O texto de apoio desceu 24 px.',
                  'antes': [c[0], c[1] - 24, c[2], c[3] - 24], 'depois': c}]
    mb.gravar_com_historico(job, b, afetados=['perto'])
    salvar._gravar_mudancas(job, {'perto': itens})
    nd.derivar(job, so=['perto'])
    return itens


# ------------------------------------------------------------------ situacao por formato
@SO_WINDOWS
def test_tres_formatos_renderizados_pedem_aprovacao(job):
    p = te.painel_dos_formatos(job)
    assert [f['id'] for f in p['formatos']] == IDS
    for f in p['formatos']:
        assert f['nome'] == NOMES[f['id']]
        assert f['situacao'] == 'renderizado' and f['rotulo'] == te.ROTULOS_DA_SITUACAO['renderizado'], f
        assert f['pede_render'] is False and f['pode_aprovar'] is True and f['render_em_dia'] is True
        assert f['motivo'] == te.MOTIVOS_DO_PAINEL['renderizado'] and f['mudou'] is None
    assert p['afetados'] == []
    # o formato girado diz o giro, e o lado dele ainda falta (a janela de aprovar pergunta)
    giro = _painel(job)['giro']
    assert (giro['giro'], giro['sentido']) == (90, None) and (_painel(job)['perto']['giro'], 0) == (0, 0)
    assert giro['composicao'] == [640, 320]


@SO_WINDOWS
def test_aprovado_e_aprovacao_caida_com_o_que_mudou(job):
    _aprovar(job, ['perto', 'mesma'])
    p = _painel(job)
    assert [p[f]['situacao'] for f in IDS] == ['aprovado', 'aprovado', 'renderizado']
    assert p['perto']['pode_aprovar'] is False and p['perto']['motivo'] == te.MOTIVOS_DO_PAINEL['aprovado']
    itens = _mudar_so_perto(job)
    p = te.painel_dos_formatos(job)
    por = {f['id']: f for f in p['formatos']}
    perto = por['perto']
    assert perto['situacao'] == 'aprovacao_caida' and perto['pede_render'] is True and perto['pode_aprovar'] is False
    assert nucleo_aprovar.MOTIVOS_DA_QUEDA['impressao_formato'] in perto['motivo']
    assert te.PEDE_RENDER_DEPOIS_DA_QUEDA in perto['motivo']
    seq = historico.ler(job)['entradas'][-1]['seq']
    assert perto['mudou']['versao'] == seq and perto['mudou']['itens'] == itens
    assert perto['mudou']['quando_texto']
    # os outros ficam como estavam, sem nada em "o que mudou"
    assert (por['mesma']['situacao'], por['mesma']['mudou']) == ('aprovado', None)
    assert (por['giro']['situacao'], por['giro']['mudou']) == ('renderizado', None)
    assert p['afetados'] == ['perto']


@SO_WINDOWS
def test_render_desatualizado_pede_render(job):
    _mudar_so_perto(job)
    perto = _painel(job)['perto']
    assert perto['situacao'] == 'desatualizado' and perto['pede_render'] is True
    assert perto['render_em_dia'] is False and perto['pode_aprovar'] is False
    assert perto['motivo'] == te.MOTIVOS_DO_PAINEL['desatualizado'] and perto['mudou']['itens']


@SO_WINDOWS
def test_sem_render_render_parado_e_sem_layout(job):
    shutil.rmtree(job / 'render' / 'mesma')
    for nome in ('master.png', 'render.json', 'contrato.json'):
        (job / 'render' / 'giro' / nome).unlink()
    arquivos.gravar_json_atomico(job / 'render' / 'giro' / 'parada.json', {'formato': 'giro', 'motivo': 'parado'})
    p = _painel(job)
    assert p['mesma']['situacao'] == 'derivado' and p['mesma']['pede_render'] is True
    assert p['mesma']['motivo'] == te.MOTIVOS_DO_PAINEL['derivado']
    assert p['giro']['situacao'] == 'pede_render' and p['giro']['pede_render'] is True
    assert p['giro']['motivo'] == te.MOTIVOS_DO_PAINEL['pede_render']
    # a parada por outro problema diz que parou por um problema
    arquivos.gravar_json_atomico(job / 'render' / 'giro' / 'parada.json', {'formato': 'giro', 'motivo': 'memoria'})
    assert _painel(job)['giro']['motivo'] == te.RENDER_PAROU_POR_PROBLEMA
    # o render em dia vale mais que a parada de uma tentativa depois dele (ou que a parada ilegivel): nada a refazer
    (job / 'render' / 'perto' / 'parada.json').write_text('{', encoding='utf-8')
    assert _painel(job)['perto']['situacao'] == 'renderizado' and _painel(job)['perto']['pede_render'] is False
    (job / nd.PASTA / 'perto.json').unlink()
    p = te.painel_dos_formatos(job)
    perto = next(f for f in p['formatos'] if f['id'] == 'perto')
    assert perto['situacao'] == 'sem_derivacao' and perto['pede_render'] is False and perto['pode_aprovar'] is False
    # 0.9.6: a familia do formato esta confirmada; sem o arquivo da derivacao, o motivo e o real (o layout nao foi
    # gravado), nunca "espera uma decisao sua em Familias" (antes: MOTIVOS_DO_PAINEL['sem_derivacao'])
    assert perto['motivo'] == te.SEM_LAYOUT_GRAVADO
    assert p['afetados'] == ['mesma', 'giro']


@SO_WINDOWS
def test_master_mexido_derruba_o_render(job):
    arq = job / 'render' / 'mesma' / 'master.png'
    arq.write_bytes(arq.read_bytes() + b'\0')
    assert _painel(job)['mesma']['situacao'] == 'desatualizado'


@SO_WINDOWS
def test_o_que_mudou_ilegivel_ou_mexido_fica_de_fora(job):
    _mudar_so_perto(job)
    seq = historico.ler(job)['entradas'][-1]['seq']
    arq = job / salvar.PASTA_MUDANCAS / ('%d.json' % seq)
    dados = arquivos.ler_json(arq)
    dados['formatos']['perto'][0]['frase'] = 7
    arquivos.gravar_json_atomico(arq, dados)
    assert _painel(job)['perto']['mudou'] is None
    arq.write_text('{', encoding='utf-8')
    assert _painel(job)['perto']['mudou'] is None
    # o arquivo com outro numero no nome que o seq dentro dele nao conta
    shutil.copy(job / salvar.PASTA_MUDANCAS / ('%d.json' % seq), job / salvar.PASTA_MUDANCAS / 'x.json')
    assert _painel(job)['perto']['mudou'] is None


@SO_WINDOWS
def test_o_que_mudou_some_quando_o_formato_e_aprovado_de_novo(job):
    _mudar_so_perto(job)
    sessao = humano.abrir_sessao_tela(teste=True)
    try:
        from vapt.render import execucao
        _c, _b, pede = execucao.montar_contrato(job, 'perto')
        d = humano.exigir_tela('render', sessao, confirmado=True, alvo='perto')
        execucao.renderizar(job, disparo=d, formato='perto', aceites=sorted({c['codigo'] for c in pede}))
    finally:
        humano.fechar_sessao_tela(sessao)
    perto = _painel(job)['perto']
    assert perto['situacao'] == 'renderizado' and perto['mudou'] is not None
    _aprovar(job, ['perto'])
    assert _painel(job)['perto']['mudou'] is None


# ------------------------------------------------------------------ historico
@SO_WINDOWS
def test_historico_de_versoes_do_mais_novo_para_o_mais_antigo(job):
    antes = (historico.ler(job) or {'entradas': []})['entradas']
    _mudar_so_perto(job)
    h = te.painel_dos_formatos(job)['historico']
    assert len(h) == len(antes) + 1
    assert [x['versao'] for x in h] == sorted((x['versao'] for x in h), reverse=True)
    novo = h[0]
    assert novo['formatos'] == ['400x240'] and novo['origem_texto'] == te.ORIGENS_DA_VERSAO['teste']
    assert novo['formatos_texto'] == 'Mudou o formato 400x240.'
    assert re.match(r'^\d{2}/\d{2}/\d{4}, \d{2}:\d{2}$', novo['quando_texto']), novo
    # a gravacao sem os afetados calculados diz que eles nao foram registrados
    dados = historico.ler(job)
    for e in dados['entradas']:
        e['formatos_afetados'] = None
    contratos.gravar(job / historico.ARQUIVO, dados, historico.ESQUEMA)
    h = te.painel_dos_formatos(job)['historico'][0]
    assert h['formatos'] is None and h['formatos_texto'] == te.SEM_AFETADOS_REGISTRADOS
    dados['entradas'][-1]['formatos_afetados'] = []
    contratos.gravar(job / historico.ARQUIVO, dados, historico.ESQUEMA)
    assert te.painel_dos_formatos(job)['historico'][0]['formatos_texto'] == te.NENHUM_AFETADO


@SO_WINDOWS
def test_origem_da_versao_em_palavras():
    assert te.origem_da_versao({'origem': 'da', 'meio': 'tela'}) == te.ORIGENS_DA_VERSAO['tela']
    assert te.origem_da_versao({'origem': 'da', 'meio': 'terminal'}) == te.ORIGENS_DA_VERSAO['fora']
    assert te.origem_da_versao({'origem': 'fixture_de_teste', 'meio': 'medicao'}) == te.ORIGENS_DA_VERSAO['teste']
    assert te.origem_da_versao({'origem': None, 'meio': None}) == te.ORIGENS_DA_VERSAO['sem_registro']


@SO_WINDOWS
def test_job_sem_briefing_da_painel_vazio(tmp_path):
    p = te.painel_dos_formatos(tmp_path)
    assert p == {'formatos': [], 'historico': [], 'afetados': []}


# ------------------------------------------------------------------ o estado servido
@SO_WINDOWS
def test_estado_da_tela_traz_o_painel_na_montagem_e_depois_do_ato(job):
    c = te.montar(job)
    assert [f['id'] for f in c['estado']['painel']['formatos']] == IDS
    _aprovar(job, ['mesma'])
    novo = c['recarregar']()
    assert {f['id']: f['situacao'] for f in novo['painel']['formatos']}['mesma'] == 'aprovado'
    # a aprovacao do B4 continua no estado, e o painel le os mesmos dados
    assert novo['aprovacoes']['mesma']['situacao'] == 'aprovado'


# ------------------------------------------------------------------ no Chromium, a 1280 px de largura


def _sem_rolagem_lateral(pg):
    return pg.evaluate('''() => [document.documentElement.scrollWidth, document.documentElement.clientWidth,
        ...Array.from(document.querySelectorAll(".painel-coluna, .formato-detalhe, .linha-formato, .topo"))
          .map(n => n.scrollWidth - n.clientWidth)]''')


@SO_WINDOWS
def test_painel_no_chromium_a_1280_renderiza_e_aprova_pela_tela(job):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.entrega import portao
    _mudar_so_perto(job)
    navegador.apontar_playwright()
    s = aren.servidor(job).iniciar()
    try:
        with sync_playwright() as pw:
            nav, pg = apag.abrir_painel(pw, s)
            try:
                assert apag.situacoes_na_tela(pg) == [['perto', 'desatualizado'], ['mesma', 'renderizado'],
                                                  ['giro', 'renderizado']]
                assert pg.evaluate('() => document.getElementById("passo-atual").textContent') == 'Passo 5 de 5'
                largura = _sem_rolagem_lateral(pg)
                assert largura[0] <= largura[1] == apag.LARGURA and all(x <= 0 for x in largura[2:]), largura
                # o formato que pede atencao abre sozinho: o motivo, o que mudou e o antes e o depois
                assert pg.evaluate('() => document.getElementById("formato-detalhe").dataset.formato') == 'perto'
                apag.esperar(pg, '() => document.querySelector("#formato-detalhe .ad-quadro").dataset.pronto || ""')
                caixas = pg.evaluate('''() => Array.from(document.querySelectorAll("#formato-detalhe .ad-caixas > div"))
                    .map(c => [c.className, getComputedStyle(c).borderTopStyle, c.getBoundingClientRect().height > 0])''')
                assert caixas == [['caixa-antes', 'dashed', True], ['caixa-depois', 'solid', True]], caixas
                assert apag.textos(pg, '#formato-detalhe .mudou-item') == [
                    'O texto de apoio virou informação de evento.', 'O texto de apoio desceu 24 px.']
                assert te.MOTIVOS_DO_PAINEL['desatualizado'] in apag.textos(pg, '#formato-detalhe .detalhe-motivo')
                # sem render em dia, a imagem e a previa do layout; o antes fica 24 px acima do depois
                antes, depois = pg.evaluate('''() => Array.from(document.querySelectorAll("#formato-detalhe .ad-caixas > div"))
                    .map(c => c.getBoundingClientRect().top)''')
                assert antes < depois
                assert pg.evaluate('() => document.querySelectorAll("#formato-detalhe .ad-previa .recorte").length') > 0
                # o historico so para leitura, da versao mais nova para a mais antiga
                versoes = apag.textos(pg, '#historico-versoes .versao-formatos')
                assert versoes[0] == 'Mudou o formato 400x240.'
                assert pg.evaluate('() => document.querySelectorAll("#historico-versoes button, #historico-versoes '
                                   'input").length') == 0
                # nada vem marcado, e o perto (render velho) nao pode ser marcado para aprovar
                assert pg.evaluate('() => Array.from(document.querySelectorAll(".linha-marca"))'
                                   '.map(c => [c.checked, c.disabled])') == [[False, True], [False, False],
                                                                             [False, False]]
                assert pg.evaluate('() => document.getElementById("aprovar-marcados").disabled') is True
                # 0.17.3: "Marcar todos" marca so os que podem ser aprovados, vira "Desmarcar todos" e volta; marcar
                # nao grava nada (o Aprovar continua pela janela)
                todos = '() => { const b = document.getElementById("aprovar-todos"); return [b.textContent, b.disabled]; }'
                marcas = '() => Array.from(document.querySelectorAll(".linha-marca")).map(c => c.checked)'
                assert pg.evaluate(todos) == ['Marcar todos', False]
                pg.evaluate('() => document.getElementById("aprovar-todos").click()')
                assert pg.evaluate(marcas) == [False, True, True]
                assert pg.evaluate(todos) == ['Desmarcar todos', False]
                assert pg.evaluate('() => document.getElementById("aprovar-marcados").getAttribute("aria-label")') == \
                    'Aprovar, 2 formatos marcados'
                pg.evaluate('() => document.getElementById("aprovar-todos").click()')
                assert pg.evaluate(marcas) == [False, False, False]
                assert pg.evaluate(todos) == ['Marcar todos', False]
                assert pg.evaluate('() => document.getElementById("aprovar-marcados").disabled') is True
                assert s.contagem['ato_confirmar'] == 0
                # Renderizar todos (antes "Renderizar os afetados"): uma confirmacao para todos os que pedem render
                assert pg.evaluate('() => document.getElementById("renderizar-afetados").firstChild.textContent') == \
                    'Renderizar todos'
                pg.evaluate('() => document.getElementById("renderizar-afetados").click()')
                apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
                assert '400x240' in pg.evaluate('() => document.getElementById("confirmacao-texto").textContent')
                assert apag.textos(pg, '#confirmacao-extra li') == ['400x240']
                pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')
                apag.esperar(pg, apag.JS_ATO, 'feito', teto_s=600)  # numero-neutro: teto do teste para o render
                assert apag.situacoes_na_tela(pg)[0] == ['perto', 'renderizado']
                assert pg.evaluate('() => document.getElementById("renderizar-afetados").disabled') is True
                assert pg.evaluate('() => document.getElementById("painel-mensagem").textContent') == \
                    'O render terminou.'
                # o detalhe do perto agora mostra o master pela rota /render
                pg.evaluate('() => document.querySelector(\'.linha-formato[data-formato="perto"] .linha-abrir\').click()')
                apag.esperar(pg, '() => document.querySelector("#formato-detalhe .ad-quadro").dataset.pronto || ""')
                assert pg.evaluate('() => { const i = document.querySelector("#formato-detalhe .ad-imagem");'
                                   ' return i && i.naturalWidth; }') == 400  # numero-neutro: largura de perto
                # Aprovar perto e giro: o giro sem lado abre a janela do lado, com a figura de cada opcao
                pg.evaluate('''() => ["perto", "giro"].forEach(f => document.querySelector(
                    '.linha-formato[data-formato="' + f + '"] .linha-marca').click())''')
                pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
                apag.esperar(pg, '() => document.getElementById("sentido").open ? "1" : ""')
                opcoes = pg.evaluate('''() => Array.from(document.querySelectorAll("#sentido .sentido-opcao"))
                    .map(b => [b.dataset.sentido, b.getAttribute("aria-pressed"), !!b.querySelector("svg .giro-topo")])''')
                assert opcoes == [['horario', 'false', True], ['anti_horario', 'false', True]], opcoes
                assert pg.evaluate('() => document.querySelector("#sentido [data-resposta=sim]").disabled') is True
                pg.evaluate('() => document.querySelector("#sentido .sentido-opcao[data-sentido=horario]").click()')
                pg.evaluate('() => document.querySelector("#sentido [data-resposta=sim]").click()')
                apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""',
                             teto_s=120)  # numero-neutro: teto do preparo
                apag.esperar(pg, '''() => { const is = Array.from(document.querySelectorAll("#confirmacao-extra img"));
                    return is.length === 2 && is.every(i => i.complete && i.naturalWidth > 0) ? "1" : ""; }''')
                assert apag.textos(pg, '#confirmacao-extra .final-nome') == ['400x240', '320x640']
                assert pg.evaluate('() => document.getElementById("confirmacao").classList.contains('
                                   '"confirmacao-larga")') is True
                # o arquivo final do giro ja vem girado: de pe
                assert pg.evaluate('() => Array.from(document.querySelectorAll("#confirmacao-extra img"))'
                                   '.map(i => i.naturalHeight > i.naturalWidth)') == [False, True]
                pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')
                apag.esperar(pg, apag.JS_ATO, 'feito', teto_s=120)  # numero-neutro: teto do teste para a aprovacao
                assert apag.situacoes_na_tela(pg) == [['perto', 'aprovado'], ['mesma', 'renderizado'],
                                                  ['giro', 'aprovado']]
                assert pg.evaluate('() => document.querySelectorAll(".linha-marca:checked").length') == 0
                largura = _sem_rolagem_lateral(pg)
                assert largura[0] <= largura[1] and all(x <= 0 for x in largura[2:]), largura
            finally:
                nav.close()
    finally:
        s.parar()
    sentido = contratos.ler(job / portao.ARQUIVO_PARAMETROS, portao.ESQUEMA_PARAMETROS)['formatos']['giro']
    assert sentido['rotacao_sentido']['valor'] == 'horario'
    assert {f: v['situacao'] for f, v in nucleo_aprovar.situacao(job).items()} == {
        'perto': 'aprovado', 'mesma': 'sem_aprovacao', 'giro': 'aprovado'}
    # o servidor nunca recebeu pedido fora da tabela nem sem cookie
    assert s.contagem['proibido'] == 0 and s.contagem['sem_cookie'] == 0


@SO_WINDOWS
def test_tela_so_para_ver_mostra_o_painel_sem_botao_ligado(job):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import servidor as ts
    navegador.apontar_playwright()
    with ts.ServidorTela(te.montar(job)) as srv, sync_playwright() as pw:
        nav, pg = apag.abrir_painel(pw, srv)
        try:
            assert [x[1] for x in apag.situacoes_na_tela(pg)] == ['renderizado'] * 3
            assert pg.evaluate('''() => [document.getElementById("renderizar-afetados").disabled,
                document.getElementById("aprovar-marcados").disabled,
                Array.from(document.querySelectorAll(".linha-marca")).every(c => c.disabled)]''') == [True, True, True]
            assert 'só mostra' in pg.evaluate('() => document.getElementById("painel-resumo").textContent')
            # a tela so para ver nao serve o master: a imagem e a previa
            apag.esperar(pg, '() => document.querySelector("#formato-detalhe .ad-quadro").dataset.pronto || ""')
            assert pg.evaluate('() => document.querySelectorAll("#formato-detalhe .ad-imagem").length') == 0
        finally:
            nav.close()


@SO_WINDOWS
def test_familia_sem_confirmacao_o_aprovar_desligado_manda_confirmar_a_familia(job):
    """Depois da subida da galeria (n 225), todo formato espera a confirmacao da familia e nada pede render: o title
    do "Aprovar" e do "Marcar todos" desligados manda confirmar a familia, nao renderizar (o render esta travado)."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    for c in b['composicoes']:
        c['confirmacao']['galeria'] = '0.19.4'  # a confirmacao de antes da subida
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    assert {f['situacao'] for f in _painel(job).values()} == {'familia_sem_confirmacao'}
    navegador.apontar_playwright()
    s = aren.servidor(job).iniciar()
    try:
        with sync_playwright() as pw:
            nav, pg = apag.abrir_painel(pw, s)
            try:
                botoes = pg.evaluate('''() => ["renderizar-afetados", "aprovar-marcados", "aprovar-todos"].map(i => {
                    const b = document.getElementById(i); return [b.disabled, b.title]; })''')
                assert [x[0] for x in botoes] == [True, True, True]
                assert botoes[1][1] == botoes[2][1] == te.FALTA_CONFIRMAR_A_FAMILIA
            finally:
                nav.close()
    finally:
        s.parar()


@SO_WINDOWS
def test_textos_do_painel_para_o_da():
    textos = list(te.ROTULOS_DA_SITUACAO.values()) + list(te.MOTIVOS_DO_PAINEL.values()) + \
        list(te.ORIGENS_DA_VERSAO.values()) + [te.PEDE_RENDER_DEPOIS_DA_QUEDA, te.APROVE_DE_NOVO,
                                               te.RENDER_PAROU_POR_PROBLEMA, te.SEM_AFETADOS_REGISTRADOS,
                                               te.NENHUM_AFETADO, te.ROTULO_CONFIRMADA_SEM_SALVAR,
                                               te.CONFIRMADA_SEM_SALVAR]
    assert set(te.ROTULOS_DA_SITUACAO) == set(SITUACOES) and set(te.MOTIVOS_DO_PAINEL) == set(SITUACOES)
    for t in textos:
        assert not TRACO.search(t), t
        for proibido in aren.PROIBIDOS + ('não é', 'não são', 'terminal', 'comando', 'rode ', 'rodar'):
            assert proibido not in t, (proibido, t)


@pytest.fixture(scope='module')
def base(base_da_tela):
    return base_da_tela


@pytest.fixture(scope='module')
def modelo(modelo_hostil):
    return modelo_hostil


def _abrir_com_o_biscoito(pw, s, biscoito):
    """A pagina do passo 5 a 1280 x 800 com o cookie que o teste ja tem (a entrada e de uso unico)."""
    return apag.abrir_painel(pw, s, cookie=biscoito)


FORMATOS_DE_PE = [ap.formato('perto', 400, 240, rotacao={'graus': 0, 'sentido': None}),
                  ap.formato('deitado', 640, 320, rotacao={'graus': 90, 'sentido': None})]
TIPOS_DE_PE = {'perto': ['image/jpeg'], 'deitado': ['image/jpeg', 'image/png']}


@pytest.fixture
def job_de_pe(tmp_path):
    """Dois formatos renderizados por selos de teste presos a cada um; deitado (640 x 320) gira 90 graus para o
    veiculo, entao a peca dele (o master) e de pe, 320 x 640."""
    from vapt.job import fases as mod_fases
    fontes = tmp_path / 'origem-fontes'
    ajob.gravar(fontes, 'inventada.ttf', fap.fonte(ps=rap.FONTE))
    job = tmp_path / 'job'
    nucleo.criar(job, ap.psd_derivacao(tmp_path / 'origem' / 'kv.psd'), fontes=[fontes])
    assert nucleo.proxima(job, todas=True).codigo == 0
    arquivos.gravar_json_atomico(job / mb.ARQUIVO_FORMATOS, {'tipo': 'formatos_do_job', 'formatos': [
        {'id': f['id'], 'chave': f['chave'], 'campos': aapr.campos(TIPOS_DE_PE[f['id']])} for f in FORMATOS_DE_PE]})
    estado = nucleo.ler_estado(job)
    estado['fases']['specs']['hash_saidas'] = nucleo.hashes_das_saidas(
        job, next(f for f in mod_fases.ESTEIRA if f.id == 'specs'))
    nucleo.gravar_estado(job, estado)
    assert nucleo.proxima(job, todas=True).codigo == 0
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    b, _ids = ap.briefing_do_job(laudo, FORMATOS_DE_PE)
    b['composicoes'] = [acad.familia('perto'), acad.familia('deitado')]
    arq = tmp_path / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    nd.derivar(job)
    sessao = humano.abrir_sessao_tela(teste=True)
    try:
        for f in ('perto', 'deitado'):
            _c, _b, pede = execucao.montar_contrato(job, f)
            d = humano.exigir_tela('render', sessao, confirmado=True, alvo=f)
            execucao.renderizar(job, disparo=d, formato=f, aceites=sorted({c['codigo'] for c in pede}))
    finally:
        humano.fechar_sessao_tela(sessao)
    return job


def test_botoes_desligados_do_passo_5_dizem_por_que(base, pw, tmp_path):
    """D6: Renderizar todos (antes "Renderizar os afetados"), Aprovar e as caixas de marcar desligados levam o motivo."""
    job, _f = ajt.copia(base, 'kva-specs-pendentes', tmp_path)
    with apag.Tela(pw, job) as pg:
        apag.passo(pg, 'formatos')
        sem_motivo = pg.evaluate('''() => ["renderizar-afetados", "aprovar-marcados"].filter(id => {
            const b = document.getElementById(id);
            return b.disabled && !b.hidden && b.getClientRects().length && !b.title; })''')
        caixas = pg.evaluate('''() => Array.from(document.querySelectorAll("#lista-formatos input.linha-marca"))
            .filter(c => c.disabled && !c.title).length''')
    assert sem_motivo == [] and caixas == 0, (sem_motivo, caixas)


def test_motivo_do_formato_sem_layout_na_familia_confirmada():
    from vapt.derivacao import nucleo as nd
    # sem familia confirmada, a frase de sempre; confirmada, o motivo real (nunca "espera uma decisao sua")
    assert te.motivo_sem_layout(None, False) == te.MOTIVOS_DO_PAINEL['sem_derivacao']
    assert te.motivo_sem_layout(None, True) == te.SEM_LAYOUT_GRAVADO
    from vapt import __version__
    dev = {'situacao': 'devolvido', 'devolucao': {'motivo': 'formato_sem_folha'}, 'registros': [],
           'motor_versao': __version__}
    assert te.motivo_sem_layout(dev, True) == te.SEM_LAYOUT_MOTIVO_DO_MOTOR
    # revisao adversarial: a devolucao gravada por uma versao de antes pede "Salvar e seguir" de novo
    assert te.motivo_sem_layout(dict(dev, motor_versao='0.9.5'), True) == te.SEM_LAYOUT_GRAVADO
    erro = dict(dev, registros=[{'codigo': 'erro_na_proposta', 'medidas': {'erro': 'KeyError'}}])
    assert te.motivo_sem_layout(erro, True) == te.SEM_LAYOUT_ERRO
    spec = dict(dev, devolucao={'motivo': nd.MOTIVO_SPEC_POR_CONFIRMAR})
    assert te.motivo_sem_layout(spec, True) == te.SPEC_POR_CONFIRMAR
    for frase in (te.SEM_LAYOUT_GRAVADO, te.SEM_LAYOUT_ERRO, te.SEM_LAYOUT_QUEBRA, te.SEM_LAYOUT_MOTIVO_DO_MOTOR,
                  te.AVISO_VALIDACAO_ACEITA, te.AVISO_TEXTO_CORTADO):
        assert 'Famílias. ' not in frase or 'Tire' in frase
        assert not any(x in frase for x in alid.PROIBIDOS), frase
    # o aviso aceito: as frases da conferencia, sem repetir
    reg = {'codigo': proposta.CODIGO_APROVADO_COM_AVISO,
           'medidas': {'falhas': [{'texto': 'A e B passam a se sobrepor.'}, {'texto': 'A e B passam a se sobrepor.'}],
                       'validacoes': [{'nome': 'enquadramento'}], 'texto_na_borda': []}}
    assert te.avisos_aceitos({'registros': [reg]}) == ['A e B passam a se sobrepor.',
                                                       'Uma parte do elemento fica fora do formato.']
    # revisao adversarial: a falha generica da conferencia sai pela frase concreta de cada validacao, com o lado
    reg2 = {'codigo': proposta.CODIGO_APROVADO_COM_AVISO,
            'medidas': {'falhas': [{'codigo': te.CODIGO_VALIDACAO_GENERICA,
                                    'texto': 'A conferência do motor reprova esta versão.'}],
                        'validacoes': [{'nome': 'membro_dentro_do_canvas', 'elementos': ['f'],
                                        'medidas': {'membros': [{'membro': 1, 'lados': ['base']}]}}]}}
    d = {'registros': [reg2], 'elementos': [{'id': 'f', 'funcao': 'fundo'}]}
    assert te.avisos_aceitos(d) == ['Uma parte do fundo fica fora do formato, na base.']
    assert te.frase_da_validacao({'nome': 'inventario'}) == te.AVISO_VALIDACAO_ACEITA
    for v in te.FRASES_DA_VALIDACAO:
        frase = te.frase_da_validacao({'nome': v, 'elementos': ['f']}, {'f': 'titulo'})
        assert not any(x in frase for x in alid.PROIBIDOS) and 'reprova' not in frase, frase


@SO_WINDOWS
def test_previa_do_passo_5_e_o_layout_salvo_depois_de_editar_e_salvar(modelo, tmp_path):  # noqa: F811
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    job = tmp_path / 'job'
    shutil.copytree(modelo['job'], job)
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        b = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, b, conteudo)
        assert asrv.salvar(s, b, job)[1] == 200
        gv = alei.familia_de(conteudo, 'v1')
        # o DA desce o titulo da familia vertical, confirma a familia e salva de novo, na mesma janela
        escolhas[gv]['edicoes'][0]['dy'] = 0.1
        assert asrv.gravar_rascunho(s, b, escolhas, ahos.passo_2_do_da(modelo['funcoes'])) == 200
        asrv.confirmar_todas(s, b, escolhas)
        cod, p = asrv.pedir_ato(s, b, nome='salvar', dados={'rascunho': asrv.vista(job)})
        assert cod == 200, (cod, p)
        assert asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                             cookie=b)[0] == 200
        d = contratos.ler(job / 'derivacao' / 'v1.json', 'derivacao/1')
        titulo = next(e for e in d['elementos'] if e['funcao'] == 'titulo')
        estado = json.loads(asrv.pedir(s, '/api/estado', cookie=b)[2])
        v1 = next(f for f in estado['painel']['formatos'] if f['id'] == 'v1')
        assert v1['render_em_dia'] is False and v1['layout']
        # a rota da previa leva o layout salvo, com o titulo onde a derivacao gravada o pos
        previa = json.loads(asrv.pedir(s, '/api/previa/v1', cookie=b)[2])
        salvo = previa['salvo']
        assert next(e for e in salvo['elementos'] if e['id'] == titulo['id'])['caixa'] == titulo['caixa']
        assert {e['id'] for e in salvo['elementos']} == {e['id'] for e in d['elementos']}
        navegador.apontar_playwright()
        with sync_playwright() as pw:
            nav, pg = _abrir_com_o_biscoito(pw, s, b)
            try:
                pg.evaluate('() => document.querySelector(\'.linha-formato[data-formato="v1"] .linha-abrir\').click()')
                apag.esperar(pg, '() => document.querySelector("#formato-detalhe .ad-quadro").dataset.pronto || ""')
                visto = pg.evaluate('''(eid) => {
                    const r = n => { if (!n) return null; const b = n.getBoundingClientRect();
                      return [b.left, b.top, b.right, b.bottom]; };
                    const s = document.getElementById("salvo"), f = document.querySelector("footer.acoes");
                    return {recortes: Array.from(document.querySelectorAll("#formato-detalhe .ad-previa .recorte"))
                              .map(n => n.dataset.elemento || ""),
                            titulo: r(document.querySelector('#formato-detalhe .ad-previa .recorte[data-elemento="' + eid + '"]')),
                            depois: r(document.querySelector('#formato-detalhe .caixa-depois[data-elemento="' + eid + '"]')),
                            aviso: r(s), aviso_visivel: !s.hidden, rodape: r(f), altura: innerHeight};
                }''', titulo['id'])
            finally:
                nav.close()
    finally:
        s.parar()
    # so os elementos do layout salvo (o logo que a familia apagou fica de fora)
    assert set(visto['recortes']) == {e['id'] for e in d['elementos']}, visto
    # o titulo desenhado cobre o meio da caixa de "onde ficou"
    meio = (visto['depois'][1] + visto['depois'][3]) / 2
    assert visto['titulo'][1] <= meio <= visto['titulo'][3], visto
    # o aviso do briefing salvo cabe no rodape, dentro da janela
    assert visto['aviso_visivel'], visto
    assert visto['aviso'][1] >= visto['rodape'][1] and visto['aviso'][3] <= min(visto['rodape'][3], visto['altura']), visto


@SO_WINDOWS
def test_figura_do_giro_mostra_a_peca_de_pe_que_sai_deitada(job_de_pe):
    import io

    from PIL import Image
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.entrega import codificar
    with Image.open(job_de_pe / 'render' / 'deitado' / 'master.png') as m:
        master = m.size
    assert master[0] < master[1]  # a peca e de pe
    navegador.apontar_playwright()
    s = aren.servidor(job_de_pe).iniciar()
    try:
        b = asrv.entrar(s)
        with sync_playwright() as pw:
            nav, pg = _abrir_com_o_biscoito(pw, s, b)
            try:
                pg.evaluate('() => document.querySelector(\'.linha-formato[data-formato="deitado"] .linha-marca\').click()')
                pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
                apag.esperar(pg, '() => document.getElementById("sentido").open ? "1" : ""', teto_s=120)
                figuras = pg.evaluate('''() => Array.from(document.querySelectorAll("#sentido .sentido-opcao")).map(b => {
                    const r = n => [+n.getAttribute("x"), +n.getAttribute("y"), +n.getAttribute("width"), +n.getAttribute("height")];
                    const pecas = Array.from(b.querySelectorAll("svg rect.giro-peca")).map(r);
                    const topos = Array.from(b.querySelectorAll("svg rect.giro-topo")).map(r);
                    return {sentido: b.dataset.sentido, pecas: pecas, topos: topos}; })''')
                pg.evaluate('() => document.querySelector("#sentido [data-resposta=nao]").click()')
            finally:
                nav.close()
    finally:
        s.parar()
    assert [f['sentido'] for f in figuras] == ['horario', 'anti_horario'], figuras
    for f in figuras:
        antes, depois = f['pecas']
        fin = codificar.arquivo_final(job_de_pe, 'deitado', sentido=f['sentido'])
        with Image.open(io.BytesIO(fin.dados)) as im:
            final = im.size
        assert antes[2] < antes[3] and depois[2] > depois[3] and final[0] > final[1], (f, final)
        # o topo antes do giro e a borda de cima; depois, uma borda do lado, dentro da peca e da figura
        topo_antes, topo_depois = f['topos']
        assert topo_antes[1] == antes[1] and topo_antes[2] == antes[2]
        assert topo_depois[3] == depois[3] and depois[0] <= topo_depois[0] <= depois[0] + depois[2] - topo_depois[2]
        assert depois[0] + depois[2] <= 148 and depois[1] + depois[3] <= 64  # numero-neutro: o viewBox da figura
        lado = 'direita' if topo_depois[0] > depois[0] else 'esquerda'
        assert lado == ('direita' if f['sentido'] == 'horario' else 'esquerda'), f
    assert not (job_de_pe / 'parametros').exists()  # a janela foi cancelada: nada gravado
