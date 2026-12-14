# -*- coding: utf-8 -*-
"""0.39.0 (decisao 249), "Perguntas da F11": as respostas do Duda de 14/12 as oito perguntas deixadas pela 0.38.0,
todas na opcao recomendada, no servidor e no Chromium sem janela (modo de teste).

Uma trava por item, com as frases palavra por palavra:
  - (1) sem arte, parada e mudanca juntos: as tres frases da 0.38.0 ficam iguais com formato pronto; sem formato
    pronto, so sai "Os formatos prontos ficaram renderizados." (item 2). O pedido de render sai uma vez so;
  - (2) servidor: sem nenhum formato pronto, "Os formatos prontos ficaram renderizados." sai de toda parada do render
    (o problema geral, o texto na borda, o texto fora do lugar e o problema sem resposta); com formato pronto, fica;
  - (3) servidor: dois ou mais motivos de parada no mesmo lote, cada um com a sua frase, na ordem em que os formatos
    pararam, nenhum formato de fora, os prontos uma vez so, no fim, e so com formato pronto;
  - (4) servidor: depois da frase do Cancelar, o motivo de quem parou antes do corte, como numa parada, sem repetir os
    prontos; o formato do corte nao conta como parada;
  - (5) pagina: a nota depois de salvar nomeia o botao do pedido: "Aprovar este formato" quando ele veio do detalhe;
  - (6) pagina: a nota fica ate o proximo gesto no painel (um botao ou a marca de um formato), e nao sai com o tempo
    nem com o estado novo;
  - (7) pagina: o "Confirmar família" desligado sem o palco diz por que, com o palco montando e com o palco em erro, e
    volta a dica de sempre quando o palco vem;
  - (8) pagina: com o palco em erro, o desenho da familia de antes sai; fica o fundo pontilhado com a faixa e o
    "Tentar de novo"; o desenho volta com o palco.
Tudo sintetico: o job de duas linhas de apoio.ato_render (o ato de render de verdade, com montar_contrato,
sem_familia_confirmada e renderizar mexidos so no teste), o job renderizado de apoio.aprovar e o KV A nos sete
formatos da F7 (sinteticos.kv_a_b). As falhas de rota sao do teste. Nenhum job real.
"""
import contextlib
import json
import sys

import pytest

from apoio import ato_render as aren
from apoio import job as ajob
from apoio import leitura as alei
from apoio import pagina as apag
from apoio import servidor as asrv
from sinteticos import kv_a_b as KA
from vapt import plataforma
from vapt.render import execucao
from vapt.tela import estado as te
from vapt.tela import tarefas as tt


PLAT = plataforma.obter()
SO_WINDOWS = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')

# ------------------------------------------------------------------ as frases da decisao 249
# os nomes do job de duas linhas, e um quarto formato so na vista (o job tem tres)
N = {'mesma': '640x320', 'perto': '400x240', 'largo': '2048x720', 'quarto': '300x250'}
C, T, G = 'texto_editado_cortado', 'tinta_fora_da_caixa_validada', 'chromium'
PRONTOS = 'Os formatos prontos ficaram renderizados.'
# (2) sem formato pronto
GERAL_SEM = ('O render do formato 400x240 parou por um problema. Os outros pedem render de novo. Se acontecer de novo, '
             'chame a Trezion.')
GERAL_DOIS_SEM = ('O render dos formatos 400x240 e 2048x720 parou por um problema. Os outros pedem render de novo. Se '
                  'acontecer de novo, chame a Trezion.')
CORTADO_SEM = ('O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o '
               'texto e peça o render de novo.')
TINTA_SEM = ('O render do formato 400x240 parou porque um texto saiu do lugar que a família mostra. Volte à família, '
             'confira o texto e peça o render de novo.')
PAROU_SEM_RESPOSTA = ('O render parou por um problema. Os outros pedem render de novo. Se acontecer de novo, chame a '
                      'Trezion.')
# (2) com formato pronto, as frases de antes
GERAL_COM = ('O render do formato 400x240 parou por um problema. Os formatos prontos ficaram renderizados. Os outros '
             'pedem render de novo. Se acontecer de novo, chame a Trezion.')
CORTADO_COM = CORTADO_SEM + ' ' + PRONTOS
PAROU_SEM_RESPOSTA_COM = ('O render parou por um problema. Os formatos prontos ficaram renderizados. Os outros pedem '
                          'render de novo. Se acontecer de novo, chame a Trezion.')
# (3) os motivos no bloco: o problema geral diz quem pede render
GERAL_NO_BLOCO = ('O render do formato 400x240 parou por um problema. Ele pede render de novo. Se acontecer de novo, '
                  'chame a Trezion.')
GERAL_MESMA_NO_BLOCO = ('O render do formato 640x320 parou por um problema. Ele pede render de novo. Se acontecer de '
                        'novo, chame a Trezion.')
GERAL_DOIS_NO_BLOCO = ('O render dos formatos 400x240 e 300x250 parou por um problema. Eles pedem render de novo. Se '
                       'acontecer de novo, chame a Trezion.')
CORTADO_LARGO = ('O render do formato 2048x720 parou porque um texto passou da borda dele. Volte à família, ajuste o '
                 'texto e peça o render de novo.')
CORTADO_DOIS = ('O render dos formatos 400x240 e 2048x720 parou porque um texto passou da borda deles. Volte à '
                'família, ajuste o texto e peça o render de novo.')
TINTA_LARGO = ('O render do formato 2048x720 parou porque um texto saiu do lugar que a família mostra. Volte à '
               'família, confira o texto e peça o render de novo.')
GERAL_BORDA_SEM = GERAL_NO_BLOCO + ' ' + CORTADO_LARGO
BORDA_GERAL_SEM = CORTADO_LARGO + ' ' + GERAL_NO_BLOCO
GERAL_BORDA_COM = GERAL_BORDA_SEM + ' ' + PRONTOS
BORDA_GERAL_COM = BORDA_GERAL_SEM + ' ' + PRONTOS
TRES_EM_DOIS = CORTADO_DOIS + ' ' + GERAL_MESMA_NO_BLOCO
TAMBEM_UM = 'O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação.'
SEM_ARTE_QUARTO_CURTA = ('O formato 300x250 fica sem arte porque a família dele não está confirmada. Confirme a '
                         'família e clique em Salvar e seguir.')
SEM_ARTE_LARGO_CURTA = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a '
                        'família e clique em Salvar e seguir.')
SEM_ARTE_LARGO_INTEIRA = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a '
                          'família, clique em Salvar e seguir e peça o render de novo.')
# (4) o Cancelar
CANCELADO_SEM = 'O render foi cancelado. O formato que estava no meio pede render de novo.'
CANCELADO_COM = ('O render foi cancelado. Os formatos prontos ficaram renderizados. O formato que estava no meio pede '
                 'render de novo.')
# (1) as tres frases da 0.38.0 (docs/m1-interfaces.md, 0.38.0, item 6), com formato pronto
TRIPLA_PROPRIA = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família e '
                  'clique em Salvar e seguir. O render do formato 400x240 parou porque um texto passou da borda dele. '
                  'Volte à família, ajuste o texto e peça o render de novo. Os formatos prontos ficaram renderizados. '
                  'O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação.')
TRIPLA_GERAL = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família, '
                'clique em Salvar e seguir e peça o render de novo. O render do formato 400x240 parou por um '
                'problema. Os formatos prontos ficaram renderizados. Os outros pedem render de novo. Se acontecer de '
                'novo, chame a Trezion. O formato 640x320 também pede render de novo, porque mudou depois da sua '
                'confirmação.')
TRIPLA_CANCELAR = ('O render foi cancelado. O formato que estava no meio pede render de novo. O formato 640x320 '
                   'também pede render de novo, porque mudou depois da sua confirmação. O formato 2048x720 fica sem '
                   'arte porque a família dele não está confirmada. Confirme a família, clique em Salvar e seguir e '
                   'peça o render de novo.')
# (5) e (6) tela.js
PAINEL_SEM_GRAVAR = ('O trabalho não foi pedido porque a sua última escolha não foi salva. A frase embaixo, à '
                     'esquerda, diz o que fazer.')
PAINEL_SALVOU = {'render': 'A sua última escolha foi salva. Clique em Renderizar todos de novo.',
                 'aprovar': 'A sua última escolha foi salva. Clique em Aprovar de novo.',
                 'detalhe': 'A sua última escolha foi salva. Clique em Aprovar este formato de novo.'}
# (7) tela.js
PALCO_MONTANDO = 'Espere o palco desta família abrir.'
PALCO_ERRO = 'A prévia desta família não veio. Clique em Tentar de novo no palco.'
# (8) a faixa do palco (tela.js, faixaDeEspera), igual a de antes
FAIXA_ERRO = 'A prévia não veio.'
TENTAR = 'Tentar de novo'

# os sete formatos da maquete da F7 (test_tela_barra_e_ajuda.py)
FORMATOS_F7 = [('v1080x1350', 1080, 1350), ('v1080x1920', 1080, 1920), ('v1080x2160', 1080, 2160),
               ('v300x600', 300, 600), ('q1080x1080', 1080, 1080), ('h2048x720', 2048, 720), ('f1920x192', 1920, 192)]
SEM_GALERIA, EM_PE, QUADRADO = 'h2048x720', 'v1080x2160', 'q1080x1080'
PERTO = 'perto'  # o job renderizado de apoio.aprovar

JS_PAINEL = '''() => { const n = document.getElementById("painel-mensagem");
  return {texto: n.hidden ? null : n.textContent, tipo: n.dataset.tipo || ""}; }'''
JS_CONFIRMAR = '''() => { const b = document.getElementById("confirmar-familia");
  return {desligado: b.disabled, familia: JSON.parse(b.dataset.dados || "{}").familia || null, titulo: b.title}; }'''
JS_PALCO = '''() => { const visivel = n => !n.hidden && n.getClientRects().length > 0 ? n.textContent : null;
  const a = document.getElementById("palco"); const f = document.getElementById("espera-palco");
  const b = document.getElementById("espera-palco-tentar");
  return {pronto: a.dataset.pronto || "", filhos: Array.from(a.children).map(n => n.id || n.className),
          mundo: !!a.querySelector(".mundo"), rotulos: a.querySelectorAll(".rotulo").length,
          faixa: f && f.parentNode === a && !f.hidden ? f.querySelector(".espera-palco-texto").textContent : null,
          tentar: b && !b.hidden && b.getClientRects().length > 0 ? b.textContent : null,
          fundo: getComputedStyle(a).backgroundImage !== "none",
          variante: visivel(document.getElementById("variante-palco")),
          devolucao: visivel(document.getElementById("devolucao"))}; }'''
JS_ABRIR_FORMATO = '''f => document.querySelector(
  '#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-abrir').click()'''
JS_QUADRO_PRONTO = ('() => { const q = document.querySelector("#formato-detalhe .ad-quadro"); '
                    'return q && q.dataset.pronto ? "1" : ""; }')


@contextlib.contextmanager
def _pagina(job, janela, passo=None, *, rotas=(), conteudo=None, erros_aceitos=False):
    """O servidor da tela no modo de teste e a pagina; os erros de script da pagina fazem o teste falhar."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    conteudo = conteudo or te.montar(job)
    navegador.apontar_playwright()
    erros = []
    srv = asrv.servidor_tela(job, conteudo)
    try:
        with sync_playwright() as pw:
            nav = apag.lancar(pw)
            try:
                p = apag.Pagina.abrir(nav, srv, janela=janela, passo=None, rotas=list(rotas))
                p.pg.on('pageerror', lambda e: erros.append(str(e)))
                if passo:
                    p.passo(passo)
                yield p
            finally:
                nav.close()
    finally:
        srv.parar()
    assert erros_aceitos or not erros, erros


# ------------------------------------------------------------------ os jobs
@pytest.fixture(scope='module')
def job_f7(tmp_path_factory):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    antes = KA.FORMATOS
    KA.FORMATOS = FORMATOS_F7
    try:
        j = KA.criar_job(tmp_path_factory.mktemp('f12-f7'), 'a')
    finally:
        KA.FORMATOS = antes
    return j


@pytest.fixture
def copia(renderizado, tmp_path):
    """Uma copia do job renderizado por teste: o preparo do aprovar grava as previas da entrega."""
    return ajob.copiar_job(renderizado, tmp_path)


@pytest.fixture
def job_render(modelo_ato_render, tmp_path):
    return ajob.copiar_job(modelo_ato_render, tmp_path)


def _rascunho_f7(j):
    """O rascunho do job da F7 com o passo 2 feito e as familias sem nada; devolve o conteudo da tela."""
    job = j['job']
    ajob.limpar_rascunho(job)
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        fams = {gid: {'versao': None, 'confirmada': False, 'edicoes': [], 'quebras': []}
                for gid in conteudo['familias']}
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': fams}, **KA.passo_2(j['funcoes']))
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200  # numero-neutro: HTTP
    finally:
        s.parar()
    return te.montar(job)


def _clicar_familia(pg, estado, gid):
    """O clique na aba e no cartao da familia, sem esperar o palco (ele pode falhar)."""
    o = next(o for o in estado['orientacoes'] if any(g['id'] == gid for g in o['grupos']))
    pg.evaluate('''([t, g]) => { Array.from(document.querySelectorAll("#orientacoes [role=tab]"))
        .find(b => b.textContent.startsWith(t)).click();
      document.querySelector('#composicoes [data-grupo="' + g + '"]').click(); }''', [o['rotulo'], gid])


# ------------------------------------------------------------------ (1) a (4) no servidor, pela vista da tarefa
def _vista(situacao, motivo, *, feitos=(), mudaram=(), pararam=None, sem_arte=(), resposta=True):
    """O texto da vista da tarefa de render, com a resposta como o ato de render a monta (pararam na ordem em que os
    formatos pararam)."""
    t = tt.Tarefa('render', list(N))
    t.situacao, t.motivo, t.feitos = situacao, motivo, list(feitos)
    if resposta:
        r = {'feitos': list(feitos), 'mudaram': list(mudaram), 'pararam': dict(pararam or {}), 'tempos_s': {}}
        if mudaram or pararam:
            r['nomes'] = {f: N[f] for f in list(pararam or {}) + list(mudaram)}
        if sem_arte:
            r['sem_familia'] = [{'id': f, 'nome': N[f]} for f in sem_arte]
        t.resposta = r
    return t.vista()['texto']


def _conferir_bloco(v, pararam):
    """(3) nenhum formato parado fica fora, os prontos no maximo uma vez e no fim do bloco, a Trezion no maximo uma vez,
    e "Os outros pedem render de novo." nunca junto de outro motivo."""
    for f in pararam:
        assert N[f] in v, (f, v)
    assert v.count(PRONTOS) <= 1 and v.count('chame a Trezion') <= 1, v
    if len(set(m if m in (C, T) else G for m in pararam.values())) > 1:
        assert 'Os outros pedem render de novo.' not in v, v


@pytest.mark.parametrize('args,texto', [
    (dict(pararam={'perto': G}), GERAL_SEM),
    (dict(pararam={'perto': G, 'largo': 'pilha_hash'}), GERAL_DOIS_SEM),
    (dict(pararam={'perto': C}), CORTADO_SEM),
    (dict(pararam={'perto': T}), TINTA_SEM),
    (dict(pararam={'perto': G}, feitos=['mesma']), GERAL_COM),
    (dict(pararam={'perto': C}, feitos=['mesma']), CORTADO_COM),
], ids=['geral-sem-pronto', 'geral-dois-sem-pronto', 'cortado-sem-pronto', 'tinta-sem-pronto', 'geral-com-pronto',
        'cortado-com-pronto'])
def test_2_parada_sem_formato_pronto(args, texto):
    """(2) sem formato pronto, a parada nao diz que os prontos ficaram; com formato pronto, a frase de antes."""
    motivo = next(iter(args['pararam'].values()))
    v = _vista('parou', motivo, **args)
    assert v == texto
    assert (PRONTOS in v) is bool(args.get('feitos')), v
    # o texto do motivo, fora da vista, diz o mesmo
    if motivo in (C, T):
        assert tt.texto_do_motivo(motivo, dict(args, nomes=N)) == texto


def test_2_parada_sem_resposta():
    """(2) o render que parou sem resposta (um erro sem o ato) segue os formatos prontos da tarefa."""
    assert _vista('parou', 'RuntimeError', resposta=False) == PAROU_SEM_RESPOSTA
    assert _vista('parou', 'RuntimeError', feitos=['mesma'], resposta=False) == PAROU_SEM_RESPOSTA_COM
    assert tt.TEXTOS_POR_TAREFA['render']['parou'] == PAROU_SEM_RESPOSTA_COM


@pytest.mark.parametrize('args,texto', [
    (dict(pararam={'perto': G, 'largo': C}), GERAL_BORDA_SEM),
    (dict(pararam={'largo': C, 'perto': G}), BORDA_GERAL_SEM),
    (dict(pararam={'perto': G, 'largo': C}, feitos=['mesma']), GERAL_BORDA_COM),
    (dict(pararam={'largo': C, 'perto': G}, feitos=['mesma']), BORDA_GERAL_COM),
    (dict(pararam={'perto': C, 'mesma': G, 'largo': C}), TRES_EM_DOIS),
    (dict(pararam={'perto': G, 'largo': T, 'quarto': 'pilha_hash'}), GERAL_DOIS_NO_BLOCO + ' ' + TINTA_LARGO),
    (dict(pararam={'perto': G, 'largo': C}, mudaram=['mesma']), GERAL_BORDA_SEM + ' ' + TAMBEM_UM),
    (dict(pararam={'largo': C, 'perto': G}, mudaram=['mesma'], feitos=['quarto']),
     BORDA_GERAL_COM + ' ' + TAMBEM_UM),
    (dict(pararam={'perto': G, 'largo': C}, mudaram=['mesma'], sem_arte=['quarto']),
     SEM_ARTE_QUARTO_CURTA + ' ' + GERAL_BORDA_SEM + ' ' + TAMBEM_UM),
], ids=['geral-e-borda', 'borda-e-geral', 'geral-e-borda-com-pronto', 'borda-e-geral-com-pronto', 'tres-em-dois',
        'dois-gerais-e-tinta', 'dois-motivos-e-mudou', 'dois-motivos-mudou-e-pronto', 'dois-motivos-sem-arte-e-mudou'])
def test_3_dois_motivos_cada_um_com_a_sua_frase(args, texto):
    """(3) cada motivo com a sua frase, na ordem em que os formatos pararam; os prontos uma vez so, no fim do bloco; o
    que a 0.38.0 junta (tambem mudou, sem arte) vem depois, com o pedido de render uma vez so."""
    motivo = next(iter(args['pararam'].values()))
    v = _vista('parou', motivo, **args)
    assert v == texto
    _conferir_bloco(v, args['pararam'])
    if args.get('feitos'):
        assert v.index(PRONTOS) > max(v.index(N[f]) for f in args['pararam']), v
    if args.get('sem_arte'):
        assert v.count('peça o render de novo') == 1, v


@pytest.mark.parametrize('args,texto', [
    (dict(pararam={'perto': C}), CANCELADO_SEM + ' ' + CORTADO_SEM),
    (dict(pararam={'perto': C}, feitos=['mesma']), CANCELADO_COM + ' ' + CORTADO_SEM),
    (dict(pararam={'perto': G}), CANCELADO_SEM + ' ' + GERAL_NO_BLOCO),
    (dict(pararam={'perto': C}, mudaram=['mesma']), CANCELADO_SEM + ' ' + CORTADO_SEM + ' ' + TAMBEM_UM),
    # 0.40.0 (n 250 (1)): com parada antes do corte, os sem arte vem antes dela, na forma curta
    (dict(pararam={'perto': C}, sem_arte=['largo']), CANCELADO_SEM + ' ' + SEM_ARTE_LARGO_CURTA + ' ' + CORTADO_SEM),
    (dict(pararam={'perto': C}, mudaram=['mesma'], sem_arte=['largo']),
     CANCELADO_SEM + ' ' + SEM_ARTE_LARGO_CURTA + ' ' + CORTADO_SEM + ' ' + TAMBEM_UM),
    (dict(pararam={'perto': G, 'largo': C}, feitos=['mesma']), CANCELADO_COM + ' ' + GERAL_BORDA_SEM),
    (dict(pararam={'perto': 'parado'}), CANCELADO_SEM),
], ids=['borda-sem-pronto', 'borda-com-pronto', 'geral', 'borda-e-mudou', 'borda-e-sem-arte',
        'borda-mudou-e-sem-arte', 'dois-motivos-com-pronto', 'so-o-corte'])
def test_4_cancelar_depois_de_um_formato_que_parou(args, texto):
    """(4) depois da frase do Cancelar, o motivo de quem parou antes do corte, sem repetir os prontos. O formato do
    corte (o motivo parado) nao conta como parada."""
    v = _vista('cancelada', None, **args)
    assert v == texto
    assert v.count(PRONTOS) == (1 if args.get('feitos') else 0), v
    # 0.40.0 (n 250 (1)): no Cancelar com parada antes do corte, a frase dos sem arte vem antes da parada, na forma
    # curta, e o pedido de render sai uma vez so, na frase da parada (a revisao da 0.39.0 a punha inteira, no fim)
    if args.get('sem_arte'):
        assert v.index(SEM_ARTE_LARGO_CURTA) < v.index(CORTADO_SEM) and SEM_ARTE_LARGO_INTEIRA not in v, v
        assert v.count('peça o render de novo') == 1, v


@pytest.mark.parametrize('args,texto', [
    (dict(pararam={'perto': C}, mudaram=['mesma'], sem_arte=['largo'], feitos=['quarto']), TRIPLA_PROPRIA),
    (dict(pararam={'perto': G}, mudaram=['mesma'], sem_arte=['largo'], feitos=['quarto']), TRIPLA_GERAL),
], ids=['parada-propria', 'problema-geral'])
def test_1_tripla_com_formato_pronto_fica_igual(args, texto):
    """(1) as frases da tripla da 0.38.0 ficam iguais com formato pronto. Sem formato pronto, so sai a frase dos
    prontos (item 2)."""
    motivo = next(iter(args['pararam'].values()))
    assert _vista('parou', motivo, **args) == texto
    sem = dict(args, feitos=[])
    assert _vista('parou', motivo, **sem) == tt.sem_prontos(texto) == texto.replace(' ' + PRONTOS, '')


def test_1_tripla_do_cancelar_fica_igual():
    assert _vista('cancelada', None, mudaram=['mesma'], sem_arte=['largo']) == TRIPLA_CANCELAR


# ------------------------------------------------------------------ (1) a (4) pelo ato de render de verdade
def _mexer(monkeypatch, s, *, mudam=(), fora=(), falha=None, cancelar_em=None):
    """Depois do pedido: o contrato de mudam muda, a familia de fora cai, o render de falha para com o motivo, e o
    Cancelar chega quando o render de cancelar_em comeca (como test_tela_sobras_f11._mexer)."""
    montar, sem_familia, renderizar = (execucao.montar_contrato, execucao.sem_familia_confirmada,
                                       execucao.renderizar)

    def mudar(pasta, formato='origem', funcoes=None):
        contrato, bloqueios, confirmar = montar(pasta, formato, funcoes)
        if formato in mudam and contrato is not None:
            contrato = dict(contrato, fora_da_peca=list(contrato['fora_da_peca']) + ['mudou-depois'])
        return contrato, bloqueios, confirmar

    def sem(pasta, formato, **k):
        return True if formato in fora else sem_familia(pasta, formato, **k)

    def render(pasta, **k):
        f = k.get('formato')
        if falha and f in falha:
            raise execucao.ErroRender('falha do teste', falha[f])
        if f == cancelar_em:
            s.tarefas.cancelar(s.tarefas.ultima.id)
        return renderizar(pasta, **k)
    monkeypatch.setattr(execucao, 'montar_contrato', mudar)
    monkeypatch.setattr(execucao, 'sem_familia_confirmada', sem)
    monkeypatch.setattr(execucao, 'renderizar', render)


def _ato(job, monkeypatch, pedidos, **mexer):
    s = aren.servidor(job).iniciar()
    try:
        biscoito = asrv.entrar(s)
        _c, v = aren.pedir(s, biscoito, pedidos)
        assert v and v['situacao'] == 'feita', v
        _mexer(monkeypatch, s, **mexer)
        _codigo, fim = aren.confirmar(s, biscoito, v['resposta']['pedido'])
    finally:
        s.parar()
    return fim


@aren.RENDER
@pytest.mark.parametrize('pedidos,mexer,situacao,texto', [
    (['perto'], dict(falha={'perto': G}), 'parou', GERAL_SEM),
    (['perto'], dict(falha={'perto': C}), 'parou', CORTADO_SEM),
    (['mesma', 'perto'], dict(falha={'perto': G}), 'parou', GERAL_COM),
    (['perto', 'largo'], dict(falha={'perto': G, 'largo': C}), 'parou', GERAL_BORDA_SEM),
    (['largo', 'perto'], dict(falha={'perto': G, 'largo': C}), 'parou', BORDA_GERAL_SEM),
    (['perto', 'mesma', 'largo'], dict(falha={'perto': G, 'largo': C}), 'parou', GERAL_BORDA_COM),
    (['perto', 'mesma', 'largo'], dict(falha={'perto': C, 'mesma': G, 'largo': C}), 'parou', TRES_EM_DOIS),
    (['mesma', 'perto', 'largo'], dict(mudam=['mesma'], falha={'perto': G, 'largo': C}), 'parou',
     GERAL_BORDA_SEM + ' ' + TAMBEM_UM),
    (['perto', 'largo', 'mesma'], dict(falha={'perto': C}, cancelar_em='largo'), 'cancelada',
     CANCELADO_SEM + ' ' + CORTADO_SEM),
    (['mesma', 'perto', 'largo'], dict(falha={'perto': C}, cancelar_em='largo'), 'cancelada',
     CANCELADO_COM + ' ' + CORTADO_SEM),
    (['mesma', 'perto', 'largo'], dict(mudam=['mesma'], falha={'perto': C}, cancelar_em='largo'), 'cancelada',
     CANCELADO_SEM + ' ' + CORTADO_SEM + ' ' + TAMBEM_UM),
    (['perto', 'largo', 'mesma'], dict(fora=['largo'], falha={'perto': C}, cancelar_em='mesma'), 'cancelada',
     CANCELADO_SEM + ' ' + SEM_ARTE_LARGO_CURTA + ' ' + CORTADO_SEM),  # 0.40.0 (n 250 (1))
], ids=['geral-sem-pronto', 'cortado-sem-pronto', 'geral-com-pronto', 'geral-e-borda', 'borda-e-geral',
        'geral-e-borda-com-pronto', 'tres-em-dois', 'dois-motivos-e-mudou', 'cancelar-sem-pronto',
        'cancelar-com-pronto', 'cancelar-e-mudou', 'cancelar-e-sem-arte'])
def test_2_3_4_pelo_ato_de_render(job_render, monkeypatch, pedidos, mexer, situacao, texto):
    fim = _ato(job_render, monkeypatch, pedidos, **mexer)
    assert fim['situacao'] == situacao, fim
    assert fim['texto'] == texto
    for p in aren.PROIBIDOS:
        if p == 'Trezion' and 'chame a Trezion' in texto:
            continue
        assert p not in fim['texto'], (p, fim['texto'])


# ------------------------------------------------------------------ (5) e (6) a nota depois de salvar
def _rota_rascunho(estado):
    def tratar(route):
        if route.request.method != 'POST' or estado['modo'] == 'ok':
            return route.continue_()
        return route.fulfill(status=500, body='')  # numero-neutro: HTTP
    return tratar


def _mudar_passo_2(p, outra=False):
    """Uma escolha nova no passo 2 (a funcao de uma camada), que grava o rascunho."""
    pg = p.pg
    p.passo('funcoes')
    pg.wait_for_selector('#arvore button[data-camada]', state='attached')
    pg.evaluate('i => document.querySelectorAll("#arvore button[data-camada]")[i].click()', 1 if outra else 0)
    pg.wait_for_selector('#detalhe button[data-funcao]', state='attached')
    pg.evaluate('''() => Array.from(document.querySelectorAll("#detalhe button[data-funcao]"))
        .find(b => b.getAttribute("aria-pressed") !== "true").click()''')


GESTOS = {
    # a marca de um formato que pode ser aprovado
    'marca': '() => document.querySelector("#lista-formatos .linha-marca:not(:disabled)").click()',
    # "Marcar todos"
    'marcar-todos': '() => document.getElementById("aprovar-todos").click()',
    # o botao que abre um formato na lista
    'abrir': '() => document.querySelector("#lista-formatos .linha-abrir").click()',
    # 0.40.0 (n 250 (4)): o "Ir até lá" da faixa do briefing salvo; devolve o texto do botao a vista, ou null
    'ir-ate-la': '''() => { const f = document.getElementById("faixa-salvo");
      const b = document.getElementById("faixa-salvo-ir");
      const visivel = !f.hidden && !b.hidden && b.getClientRects().length > 0; b.click();
      return visivel ? b.textContent : null; }''',
}


def _nota_pelo_caminho(job, caminho, gesto):
    """(5) a mudanca do passo 2 nao grava, o pedido nao sai e o painel diz por que; o Vapt grava sozinho depois e a
    caixa vira a nota do botao do caminho. (6) a nota fica com o tempo e com o estado novo do servidor, e sai no gesto
    seguinte no painel."""
    estado = {'modo': 'falhar'}
    with _pagina(job, (1440, 900), 'formatos', rotas=[('**/api/rascunho', _rota_rascunho(estado))],
                 erros_aceitos=True) as p:
        pg = p.pg
        _mudar_passo_2(p)
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "erro" ? "1" : ""')
        p.passo('formatos')
        if caminho == 'detalhe':
            pg.evaluate(JS_ABRIR_FORMATO, PERTO)
            apag.esperar(pg, JS_QUADRO_PRONTO)
            botao = '#formato-detalhe .detalhe-aprovar'
        elif caminho == 'aprovar':
            pg.evaluate('''() => document.querySelector("#lista-formatos .linha-marca:not(:disabled)").click()''')
            botao = '#aprovar-marcados'
        else:
            botao = '#renderizar-afetados'
        apag.esperar(pg, '(s => () => document.querySelector(s).disabled ? "" : "1")(%s)' % json.dumps(botao))
        pedidos = len([u for u in p.urls if '/api/ato/pedir' in u])
        pg.evaluate('s => document.querySelector(s).click()', botao)
        apag.esperar(pg, '() => document.getElementById("painel-mensagem").hidden ? "" : "1"')
        antes = pg.evaluate(JS_PAINEL)
        assert len([u for u in p.urls if '/api/ato/pedir' in u]) == pedidos
        estado['modo'] = 'ok'
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""', teto_s=30)
        apag.quadros(pg, 2)
        salvou = pg.evaluate(JS_PAINEL)
        # o tempo passa e o estado do servidor chega de novo (a escolha seguinte do passo 2 grava e redesenha)
        estados = len([u for u in p.urls if u.endswith('/api/estado')])
        pg.wait_for_timeout(3000)  # numero-neutro: o tempo que a nota nao some sozinha
        _mudar_passo_2(p, outra=True)
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""', teto_s=30)
        apag.rede_ociosa(pg)
        p.passo('formatos')
        apag.quadros(pg, 2)
        depois_do_tempo = pg.evaluate(JS_PAINEL)
        novos_estados = len([u for u in p.urls if u.endswith('/api/estado')]) - estados
        # o gesto no painel
        botao_do_gesto = pg.evaluate(GESTOS[gesto])
        apag.quadros(pg, 2)
        fim = pg.evaluate(JS_PAINEL)
        if gesto == 'abrir':
            pedidos_depois = len([u for u in p.urls if '/api/ato/pedir' in u])
            assert pedidos_depois == pedidos
    return antes, salvou, depois_do_tempo, novos_estados, fim, botao_do_gesto


@SO_WINDOWS
@pytest.mark.parametrize('caminho,fixture,gesto', [
    ('render', 'job_render', 'abrir'),
    ('aprovar', 'copia', 'marca'),
    ('detalhe', 'copia', 'marcar-todos'),
    ('render', 'job_render', 'ir-ate-la'),
], ids=['render', 'aprovar', 'aprovar-este-formato', 'render-ir-ate-la'])
def test_5_6_nota_pelo_caminho_ate_o_gesto(request, caminho, fixture, gesto):
    job = request.getfixturevalue(fixture)
    antes, salvou, depois, novos_estados, fim, botao = _nota_pelo_caminho(job, caminho, gesto)
    # 0.40.0 (n 250 (4)): o "Ir até lá" da faixa estava a vista quando o DA clicou
    assert gesto != 'ir-ate-la' or botao == 'Ir até lá', botao
    assert antes['texto'] == PAINEL_SEM_GRAVAR and antes['tipo'] == 'parou', antes
    assert salvou == {'texto': PAINEL_SALVOU[caminho], 'tipo': ''}, salvou
    # (6) nem o tempo nem o estado novo tiram a nota
    assert novos_estados >= 1, novos_estados
    assert depois == salvou, depois
    # (6) o gesto no painel tira a nota; a caixa fica escondida, como antes da falha
    assert fim == {'texto': None, 'tipo': ''}, fim


@SO_WINDOWS
def test_5_nota_nao_nomeia_botao_desligado(copia):
    """Revisao da 0.39.0 (o por que da n 249): a nota so nomeia um botao ligado. O DA desmarca o formato enquanto a
    escolha nao grava; quando ela grava, o Aprovar esta desligado e a caixa fica vazia, sem "Clique em Aprovar"."""
    estado = {'modo': 'falhar'}
    with _pagina(copia, (1440, 900), 'formatos', rotas=[('**/api/rascunho', _rota_rascunho(estado))],
                 erros_aceitos=True) as p:
        pg = p.pg
        _mudar_passo_2(p)
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "erro" ? "1" : ""')
        p.passo('formatos')
        marca = '#lista-formatos .linha-marca:not(:disabled)'
        pg.evaluate('s => document.querySelector(s).click()', marca)
        apag.esperar(pg, '() => document.getElementById("aprovar-marcados").disabled ? "" : "1"')
        pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
        apag.esperar(pg, '() => document.getElementById("painel-mensagem").hidden ? "" : "1"')
        antes = pg.evaluate(JS_PAINEL)
        # o DA desmarca o formato enquanto a escolha nao grava
        pg.evaluate('s => document.querySelector(s).click()', marca)
        apag.quadros(pg, 2)
        desligado = pg.evaluate('() => document.getElementById("aprovar-marcados").disabled')
        estado['modo'] = 'ok'
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""', teto_s=30)
        apag.quadros(pg, 2)
        salvou = pg.evaluate(JS_PAINEL)
    assert antes['texto'] == PAINEL_SEM_GRAVAR, antes
    assert desligado is True
    assert salvou == {'texto': None, 'tipo': ''}, salvou


# ------------------------------------------------------------------ (7) e (8) o palco que monta e que falha
@SO_WINDOWS
def test_7_8_confirmar_familia_e_palco_sem_o_palco(job_f7):
    """(7) com o palco montando e em erro, o "Confirmar família" desligado diz por que; com o palco de volta, a dica de
    sempre. (8) com o palco em erro, o desenho da familia de antes sai; fica o fundo, a faixa e o Tentar de novo; o
    desenho volta com o palco."""
    conteudo = _rascunho_f7(job_f7)
    estado = conteudo['estado']
    modo = {'palco': 'ok', 'presos': []}

    def palco(route):
        if modo['palco'] == 'segurar':
            modo['presos'].append(route)
            return None
        if modo['palco'] == 'falhar':
            return route.fulfill(status=500, body='')  # numero-neutro: HTTP
        return route.continue_()
    ga, gb = alei.familia_de(conteudo, SEM_GALERIA), alei.familia_de(conteudo, QUADRADO)
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo, rotas=[('**/api/previa/**', palco)],
                     erros_aceitos=True) as p:
            pg = p.pg
            apag.abrir_familia(pg, estado, ga)
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            antes = pg.evaluate(JS_CONFIRMAR)
            palco_antes = pg.evaluate(JS_PALCO)
            # o palco da familia nova ainda nao chegou
            modo['palco'] = 'segurar'
            _clicar_familia(pg, estado, gb)
            apag.esperar_com_pagina(pg, lambda: modo['presos'])
            apag.quadros(pg, 2)
            montando = pg.evaluate(JS_CONFIRMAR)
            # e nao vem
            modo['palco'] = 'falhar'
            for r in modo['presos']:
                r.fulfill(status=500, body='')  # numero-neutro: HTTP
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto', 'erro')
            apag.quadros(pg, 2)
            no_erro = pg.evaluate(JS_CONFIRMAR)
            palco_erro = pg.evaluate(JS_PALCO)
            # o Tentar de novo que falha de novo segue vazio
            modo['presos'] = []
            pg.evaluate('() => document.getElementById("espera-palco-tentar").click()')
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto', 'erro')
            apag.quadros(pg, 2)
            palco_erro_2 = pg.evaluate(JS_PALCO)
            # o Tentar de novo que da certo traz o palco e a dica de sempre
            modo['palco'] = 'ok'
            pg.evaluate('() => document.getElementById("espera-palco-tentar").click()')
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto')
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            apag.quadros(pg, 2)
            de_novo = pg.evaluate(JS_CONFIRMAR)
            palco_de_novo = pg.evaluate(JS_PALCO)
            # o palco de outra familia que falha, e a familia seguinte desenha normalmente (o palco ja visto da
            # familia de antes vem sem pedido)
            modo['palco'] = 'falhar'
            _clicar_familia(pg, estado, alei.familia_de(conteudo, EM_PE))
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto', 'erro')
            apag.quadros(pg, 2)
            erro_outra = pg.evaluate(JS_PALCO)
            modo['palco'] = 'ok'
            apag.abrir_familia(pg, estado, gb)
            apag.quadros(pg, 2)
            outra = pg.evaluate(JS_PALCO)
            sempre = pg.evaluate(JS_CONFIRMAR)
    finally:
        ajob.limpar_rascunho(job_f7['job'])
    # (7)
    assert antes['desligado'] is False and antes['familia'] == ga and antes['titulo'] == '', antes
    assert montando == {'desligado': True, 'familia': gb, 'titulo': PALCO_MONTANDO}, montando
    assert no_erro == {'desligado': True, 'familia': gb, 'titulo': PALCO_ERRO}, no_erro
    assert de_novo == sempre and de_novo['familia'] == gb and de_novo['titulo'] != PALCO_ERRO, (de_novo, sempre)
    assert PALCO_MONTANDO not in de_novo['titulo'], de_novo
    # (8)
    assert palco_antes['mundo'] and palco_antes['rotulos'] > 0 and palco_antes['pronto'] == '1', palco_antes
    vazio = {'pronto': 'erro', 'filhos': ['espera-palco'], 'mundo': False, 'rotulos': 0, 'faixa': FAIXA_ERRO,
             'tentar': TENTAR, 'fundo': palco_antes['fundo'], 'variante': None, 'devolucao': None}
    assert palco_erro == vazio and palco_erro_2 == vazio, (palco_erro, palco_erro_2)
    assert palco_de_novo['pronto'] == '1' and palco_de_novo['mundo'] and palco_de_novo['rotulos'] > 0, palco_de_novo
    # revisao da 0.39.0: a familia de antes tinha a linha da versao acima do palco; no erro da familia seguinte ela
    # sai, como o desenho
    assert palco_de_novo['variante'] and palco_de_novo['variante'].startswith('Versão'), palco_de_novo
    assert erro_outra == vazio, erro_outra
    assert palco_de_novo['faixa'] is None and palco_de_novo['tentar'] is None, palco_de_novo
    assert outra['pronto'] == '1' and outra['mundo'] and outra['rotulos'] > 0, outra
