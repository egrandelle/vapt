# -*- coding: utf-8 -*-
"""A lista do passo 2 que o servidor calcula (estado.passo_2) e a pagina que a mostra.

  - o estado leva passo_2.pendencias, a lista de vapt.tela.funcoes.pendencias_na_tela sobre as escolhas do rascunho,
    e passo_2.escolhas, tudo de que ela depende (as escolhas e a prancheta); o motivo da espera de uma camada so leva
    a camada e o lugar do Ir (motivo.ir);
  - a pagina com a escolha ainda nao conferida pelo servidor (o job ocupado deixa o estado de antes) nao mistura o
    estado velho com o que ela mostra: as Familias nao dizem "Falta" na funcao de cada camada com a arvore toda com
    funcao, dizem que as escolhas estao salvas e dao o botao que pede o estado de novo. A pagina tambem pede o estado
    sozinha, e as Familias chegam quando o job libera. A troca de prancheta conta como escolha nova;
  - o indeterminado sem observacao: a pagina grava a escolha, cobra a observacao no "Faltam", na arvore e nas
    Familias, deixa o Salvar e seguir desligado e destrava quando o DA escreve. Na prancheta que nao e a da peca, a
    escolha fica guardada e nao cobra nada; a volta a prancheta dela cobra de novo.
Tudo sintetico.
"""
import json

from apoio import foto_da_tela as afot
from apoio import material as amat
from apoio import pagina as apag
from apoio import partida as apar
from apoio import servidor as asrv
from sinteticos import kv_relato as kr
from vapt import contratos
from vapt.chromium import navegador
from vapt.job import nucleo
from vapt.tela import rascunho as tr

QUADRADO = 'quadrado-sintetico'
SOLTO = 'solto-sintetico'
FUNCAO_DE_CADA_CAMADA = 'Função de cada camada'


def _laudo_e_ids(job):
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    return laudo, {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}


def _rascunho(job):
    arq = job / tr.ARQUIVO
    return json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else {}


def _f(funcao, obs=None):
    return {'funcao': funcao, 'observacao': obs}


# ------------------------------------------------------------------ o estado
def test_estado_leva_a_lista_do_passo_2_das_escolhas_do_rascunho(tmp_path):
    from vapt.tela import funcoes as tf
    job, _funcoes = apar.criar(tmp_path, psd=afot.psd_com_cobertas)
    laudo, ids = _laudo_e_ids(job)
    _conteudo, s = apar.servidor(job)
    try:
        biscoito = asrv.entrar(s)
        e = apar.estado(s, biscoito)
        vazio = {'funcoes': {}, 'cobertas': {}, 'design': {}, 'design_camadas': {}}
        # o PSD sem prancheta: a lista nao depende de quadro nenhum
        assert e['passo_2']['escolhas'] == dict(vazio, quadro=None)
        assert e['passo_2']['pendencias'] == tf.pendencias_na_tela(laudo, vazio)
        assert {x['tipo'] for x in e['passo_2']['pendencias']} == {'funcao', 'coberta'}
        # o quadrado indeterminado sem observacao: grava, e a lista pede a observacao dele
        q = ids[QUADRADO]
        passo_2 = {'funcoes': {str(ids[amat.NOME_FORM]): _f('titulo'), str(q): _f('indeterminado')}}
        assert apar.rascunho(s, biscoito, {}, passo_2) == 200
        e = apar.estado(s, biscoito)
        assert e['passo_2']['escolhas'] == dict(vazio, quadro=None, **passo_2)
        assert e['passo_2']['pendencias'] == tf.pendencias_na_tela(laudo, passo_2)
        obs = [x for x in e['passo_2']['pendencias'] if x['tipo'] == 'observacao']
        assert obs == [{'tipo': 'observacao', 'texto': 'Escreva a observação.', 'detalhe': QUADRADO,
                        'ir': {'passo': 'funcoes', 'camada': q}}]
        # o motivo da espera e o da primeira camada da lista, com o nome dela e o lugar do Ir
        m = e['passo_3']['motivo']
        primeiro = e['passo_2']['pendencias'][0]
        assert m['passo'] == 'funcoes' and m['ir'] == primeiro['ir'] and m['camadas'] == [primeiro['detalhe']]
        # com a observacao escrita, o item sai
        passo_2['funcoes'][str(q)] = _f('indeterminado', 'selo da campanha')
        assert apar.rascunho(s, biscoito, {}, passo_2) == 200
        e = apar.estado(s, biscoito)
        assert 'observacao' not in [x['tipo'] for x in e['passo_2']['pendencias']]
    finally:
        s.parar()


# ------------------------------------------------------------------ a pagina com o estado de antes
JS_CONTA = '() => document.getElementById("arvore-conta").textContent'
SALVAS_SEM_FAMILIAS = 'As suas escolhas estão salvas, e o Vapt ainda não montou as famílias com elas.'
ATUALIZAR = 'Atualizar as famílias'


def _familias(pg):
    apag.passo(pg, 'pecas')
    apag.rede_ociosa(pg)
    f = pg.evaluate(afot.JS_FAMILIAS)
    apag.passo(pg, 'funcoes')
    return f


def _tudo_menos_o_solto(pg, ids):
    """O passo 2 e o Design system pelos cliques, sem a funcao da camada solta: a lista do passo 2 fica so com ela."""
    apag.passo(pg, 'funcoes')
    afot.funcao(pg, ids[amat.NOME_FORM], 'titulo')
    afot.coberta(pg, ids[afot.COBERTA_ACEITA], 'aceita')
    afot.coberta(pg, ids[afot.COBERTA_INVERTIDA], 'inverte')
    afot.indeterminado(pg, ids[QUADRADO], 'selo da campanha')
    afot.funcao(pg, ids['fundo-sintetico'], 'fundo')
    afot.funcao(pg, ids[amat.NOME_APOIO], 'texto_de_apoio')
    apag.passo(pg, 'design')
    for chave in afot.chaves_do_design(pg):
        afot.design(pg, chave, *afot.DESIGN.get(chave[1:], afot.OUTRA))
    apag.passo(pg, 'funcoes')
    afot.assentar(pg)


def test_familias_nao_dizem_falta_com_a_arvore_toda_com_funcao(pw, tmp_path):
    """O beco: a ultima camada ganha funcao com o job ocupado. O rascunho grava, mas o estado que volta e o de antes,
    que ainda espera a funcao dessa camada. A arvore diz "Todas com função"; a lista das Familias tem de dizer o
    mesmo, e nunca "Falta" na funcao de cada camada. Sem acao para o DA, as Familias ficavam paradas: elas dizem que
    as escolhas estao salvas e dao o botao que pede o estado de novo."""
    job, _funcoes = apar.criar(tmp_path, psd=afot.psd_com_cobertas)
    _laudo, ids = _laudo_e_ids(job)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        _tudo_menos_o_solto(pg, ids)
        antes = _familias(pg)
        assert [x for x in antes['espera']['lista'] if x[0] == FUNCAO_DE_CADA_CAMADA] == [
            [FUNCAO_DE_CADA_CAMADA, 'Falta. 1 camada sem função, no passo 2']]
        with nucleo.Trava(job):
            afot.funcao(pg, ids[SOLTO], 'fora_da_peca')
            afot.assentar(pg)
            assert _rascunho(job)['funcoes'][str(ids[SOLTO])] == _f('fora_da_peca')
            assert pg.evaluate(JS_CONTA) == 'Todas com função'
            f = _familias(pg)
            assert f['espera'] is not None
            assert [x for x in f['espera']['lista'] if x[0] == FUNCAO_DE_CADA_CAMADA] == [
                [FUNCAO_DE_CADA_CAMADA, 'Feito. Todas as camadas têm função']], f
            assert not [x for x in f['espera']['lista'] if x[1].startswith('Falta')], f
            assert pg.evaluate(JS_CONTA) == 'Todas com função'
            # as escolhas estao salvas, e o estado ainda e o de antes: as Familias dizem isso e dao um botao, e a
            # pagina pede o estado de novo sozinha
            assert f['espera']['texto'].startswith(SALVAS_SEM_FAMILIAS), f
            assert f['espera']['botao'] == ATUALIZAR, f
        # o job livre: o botao pede o estado, e as Familias saem das escolhas salvas
        apag.passo(pg, 'pecas')
        apag.clicar(pg, '#espera-ir')
        apag.rede_ociosa(pg)
        f = pg.evaluate(afot.JS_FAMILIAS)
        assert f['espera'] is None or not f['espera']['texto'].startswith(SALVAS_SEM_FAMILIAS), f
        assert f['espera'] is None or [x for x in f['espera']['lista'] if x[0] == FUNCAO_DE_CADA_CAMADA] == [
            [FUNCAO_DE_CADA_CAMADA, 'Feito. Todas as camadas têm função']], f


# ------------------------------------------------------------------ o indeterminado sem observacao
JS_DO_QUADRADO = '''(lid) => {
  const b = document.querySelector('#arvore button[data-camada="' + lid + '"]');
  return [b.querySelector('.funcao').textContent, b.classList.contains('falta')];
}'''


def _itens_do_passo_2(pg):
    return [tuple(x) for x in afot.itens_do_passo_2(afot.ler_faltam(pg))]


def test_indeterminado_sem_observacao_grava_cobra_trava_e_destrava(pw, tmp_path):
    job, _funcoes = apar.criar(tmp_path, psd=afot.psd_com_cobertas)
    _laudo, ids = _laudo_e_ids(job)
    q = ids[QUADRADO]
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        apag.passo(pg, 'funcoes')
        afot.funcao(pg, ids[amat.NOME_FORM], 'titulo')
        afot.coberta(pg, ids[afot.COBERTA_ACEITA], 'aceita')
        afot.coberta(pg, ids[afot.COBERTA_INVERTIDA], 'inverte')
        afot.funcao(pg, ids['fundo-sintetico'], 'fundo')
        afot.funcao(pg, ids[amat.NOME_APOIO], 'texto_de_apoio')
        afot.funcao(pg, ids[SOLTO], 'fora_da_peca')
        # o indeterminado sem a observacao grava e cobra a observacao
        afot.funcao(pg, q, 'indeterminado')
        afot.assentar(pg)
        assert _rascunho(job)['funcoes'][str(q)] == _f('indeterminado')
        assert pg.evaluate('() => document.activeElement.id') == 'observacao'
        assert not pg.evaluate('() => document.getElementById("observacao-erro").hidden')
        apag.passo(pg, 'design')
        for chave in afot.chaves_do_design(pg):
            afot.design(pg, chave, *afot.DESIGN.get(chave[1:], afot.OUTRA))
        apag.passo(pg, 'funcoes')
        afot.assentar(pg)
        cobra = ('Escreva a observação.', QUADRADO)
        assert _itens_do_passo_2(pg) == [cobra]
        assert pg.evaluate(JS_DO_QUADRADO, q) == ['Indeterminado, falta a observação', True]
        assert pg.evaluate(JS_CONTA) == 'Todas com função, 1 sem observação'
        f = _familias(pg)
        assert [x for x in f['espera']['lista'] if x[0] == FUNCAO_DE_CADA_CAMADA] == [
            [FUNCAO_DE_CADA_CAMADA, 'Falta. 1 observação a escrever, no passo 2']]
        assert f['espera']['botao'] == 'Ir para Funções' and f['abas'] == []
        assert pg.evaluate(apag.SALVAR_DESABILITADO)
        # o Ir das Familias abre o cartao do quadrado
        apag.passo(pg, 'pecas')
        apag.clicar(pg, '#espera-ir')
        apag.esperar(pg, *apag.SINAL_DO_PASSO['funcoes'])
        assert pg.evaluate('() => document.querySelector("#arvore button[aria-current]").dataset.camada') == str(q)
        # a observacao escrita destrava
        apag.valor(pg, '#observacao', 'selo da campanha')
        afot.assentar(pg)
        assert _rascunho(job)['funcoes'][str(q)] == _f('indeterminado', 'selo da campanha')
        assert _itens_do_passo_2(pg) == []
        assert pg.evaluate(JS_DO_QUADRADO, q) == ['Indeterminado', False]
        assert pg.evaluate(JS_CONTA) == 'Todas com função'
        f = _familias(pg)
        assert f['espera'] is None or not [x for x in f['espera']['lista'] if x[1].startswith('Falta')], f


# ------------------------------------------------------------------ as tentativas sozinhas
TENTA_SOZINHO = 'Ele tenta de novo sozinho em alguns segundos.'
# a maior espera entre as tentativas sozinhas (tela.js, REPETIR_ESTADO_MS)
MAIOR_ESPERA_MS = 30000  # numero-neutro: ms do tela.js


def test_tentativas_sozinhas_trazem_as_familias_quando_o_job_libera(pw, tmp_path):
    """O mesmo beco, sem clique: com as escolhas salvas e o estado ainda de outras, a pagina diz que tenta sozinha e
    pede o estado de novo. Quando o job libera, a tentativa seguinte traz as Familias. O relogio da pagina corre as
    esperas, e o teste nao espera por elas."""
    job, _funcoes = apar.criar(tmp_path, psd=afot.psd_com_cobertas)
    apar.antes(job)
    _laudo, ids = _laudo_e_ids(job)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        _tudo_menos_o_solto(pg, ids)
        # o relogio de mentira anda junto com o de verdade, e o teste o adianta quando quer
        pg.clock.install()
        with nucleo.Trava(job):
            afot.funcao(pg, ids[SOLTO], 'fora_da_peca')
            afot.assentar(pg)
            apag.passo(pg, 'pecas')
            apag.rede_ociosa(pg)
            f = pg.evaluate(afot.JS_FAMILIAS)
            assert f['espera'] is not None and f['espera']['texto'] == SALVAS_SEM_FAMILIAS + ' ' + TENTA_SOZINHO, f
            assert f['espera']['botao'] == ATUALIZAR and f['abas'] == [], f
        # o job livre: a proxima tentativa sozinha pede o estado, e as Familias aparecem sem clique
        pg.clock.run_for(MAIOR_ESPERA_MS)
        apag.ate_que(pg, lambda: pg.evaluate(afot.JS_FAMILIAS)['abas'])
        f = pg.evaluate(afot.JS_FAMILIAS)
        assert f['espera'] is None and f['abas'], f


# ------------------------------------------------------------------ a troca de prancheta
JS_RASCUNHO_SALVO = '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""'


def _relato(tmp_path, funcoes=None, design_camadas=None, design=None):
    """O KV do relato (duas pranchetas: "01", com a peca, e "02", oculta, so com o fundo dela; a camada "Background"
    fica fora das duas) com os valores de spec confirmados e o rascunho na prancheta "01". funcoes: as funcoes por
    papel, por cima das do relato. Devolve (job, ids por papel, {nome da prancheta: id do quadro})."""
    job, ids, laudo = kr.criar(tmp_path)
    apar.antes(job)
    quadros = {q['nome']: q['id'] for q in laudo['documento']['quadros']}
    p2 = kr.passo_2(ids, design)
    for papel, f in (funcoes or {}).items():
        p2['funcoes'][str(ids[papel])] = f
    if design_camadas:
        p2['design_camadas'] = {str(ids[papel]): d for papel, d in design_camadas.items()}
    _conteudo, s = apar.servidor(job)
    try:
        biscoito = asrv.entrar(s)
        p1 = apar.passo_1(apar.estado(s, biscoito), quadro=quadros['01'])
        assert apar.rascunho(s, biscoito, {}, dict(p2, **p1)) == 200
    finally:
        s.parar()
    return job, ids, quadros


def _prancheta(pg, quadro):
    apag.passo(pg, 'lido')
    apag.clicar(pg, '#lido-quadros button[data-quadro="%s"]' % quadro)
    afot.assentar(pg)


def test_estado_de_outra_prancheta_nao_deixa_a_pagina_parada(pw, tmp_path):
    """A lista do servidor depende da prancheta. A troca de prancheta com o job ocupado grava, e o estado que volta
    ainda e o da prancheta de antes: a pagina nao o toma como seu. As Familias dizem que as escolhas estao salvas e
    dao o botao, e nunca o motivo do servidor sobre a prancheta de antes. Com o job livre, a arvore e a da prancheta
    nova."""
    job, ids, quadros = _relato(tmp_path)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        # a "01" com o passo 2 todo feito e o motor recusando (o bloco com regras diferentes): o motivo do servidor
        apag.passo(pg, 'funcoes')
        afot.assentar(pg)
        f = _familias(pg)
        assert f['espera'] is not None and kr.NOMES['grafismo'] in f['espera']['texto'], f
        with nucleo.Trava(job):
            _prancheta(pg, quadros['02'])
            assert _rascunho(job)['quadro'] == quadros['02']
            f = _familias(pg)
            assert f['espera'] is not None and f['espera']['texto'].startswith(SALVAS_SEM_FAMILIAS), f
            assert kr.NOMES['grafismo'] not in f['espera']['texto'], f
            assert not [x for x in f['espera']['lista'] if x[1].startswith('Falta')], f
            assert f['espera']['botao'] == ATUALIZAR, f
        apag.passo(pg, 'pecas')
        apag.clicar(pg, '#espera-ir')
        apag.rede_ociosa(pg)
        apag.passo(pg, 'funcoes')
        nomes = [x[0] for x in pg.evaluate(afot.JS_FALTAM_E_ARVORE)['arvore']]
        assert nomes == [kr.NOMES['background']], nomes


# o rodape do Salvar e seguir com o passo 2 por fazer, e com so as familias por confirmar (tela.js, dicaDoPasso2 e
# faltaConfirmar). F2 (11/12): a dica diz quanto falta; no passo 2 aberto, sem o "no passo 2"
DICA_DO_PASSO_2 = 'Falta escrever 1 observação.'
FALTA_CONFIRMAR = 'Falta confirmar '


def test_indeterminado_sem_observacao_de_outra_prancheta_nao_trava_e_volta_a_cobrar(pw, tmp_path):
    """O titulo da "01" fica indeterminado e sem observacao. Na "01", a lista cobra a observacao e o Salvar e seguir
    espera o passo 2. A troca para a "02" deixa a escolha guardada e nao cobra nada: as Familias saem, e o Salvar e
    seguir so espera a confirmacao delas. A volta para a "01" cobra de novo."""
    obs = ('Escreva a observação.', kr.NOMES['titulo'])
    job, ids, quadros = _relato(tmp_path, funcoes={'titulo': _f('indeterminado')},
                                design_camadas={'titulo': {'regra': 'altura', 'x': 'esquerda', 'y': 'topo'}},
                                design=kr.DESIGN_MESMA_REGRA)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        apag.passo(pg, 'funcoes')
        afot.assentar(pg)
        assert _itens_do_passo_2(pg) == [obs]
        assert pg.evaluate(apag.PAGINA)['salvar']['dica'] == DICA_DO_PASSO_2
        assert pg.evaluate(apag.SALVAR_DESABILITADO)
        _prancheta(pg, quadros['02'])
        apag.passo(pg, 'funcoes')
        afot.assentar(pg)
        assert _itens_do_passo_2(pg) == []
        assert _rascunho(job)['funcoes'][str(ids['titulo'])] == _f('indeterminado')
        f = _familias(pg)
        assert f['espera'] is None and f['abas'], f
        assert pg.evaluate(apag.PAGINA)['salvar']['dica'].startswith(FALTA_CONFIRMAR)
        _prancheta(pg, quadros['01'])
        apag.passo(pg, 'funcoes')
        afot.assentar(pg)
        assert _itens_do_passo_2(pg) == [obs]
        assert pg.evaluate(apag.PAGINA)['salvar']['dica'] == DICA_DO_PASSO_2
        assert pg.evaluate(apag.SALVAR_DESABILITADO)
