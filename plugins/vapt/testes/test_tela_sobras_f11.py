# -*- coding: utf-8 -*-
"""0.38.0 (decisao 248), "Sobras da F8 e perguntas da 0.37.0": as respostas do Duda de 13/12, todas na opcao
recomendada do plano da F11, no servidor e no Chromium sem janela (modo de teste).

Uma trava por item, com as frases palavra por palavra:
  - (1) a gravacao que falha: o "Confirmar família" desligado aponta para a frase do rodape; o painel diz que o
    trabalho nao foi pedido e aponta para a mesma frase (revisa a n 219); quando o Vapt salva sozinho depois, a caixa
    vira nota neutra com o botao a clicar de novo (render e aprovar);
  - (2) sem a previa da familia, a dica da Area segura diz que a previa nao veio (a frase de sempre fica para a previa
    que chegou sem area segura); com o palco em falha, a barra, os cartoes de "Como fica em cada arquivo" e a galeria
    saem ate o Tentar de novo trazer o palco;
  - (3) abaixo de 1280 px, o nome do arquivo sai do topo do passo 4 e o selo cabe inteiro em ate duas linhas, sem
    tirar altura do palco; de 1280 px para cima, nada muda;
  - (4) a nota dos cartoes da faixa com no maximo 2 linhas, o texto inteiro no title e no "Ver grande", com um item
    por aviso (sem repetidos); a nota fora da faixa fica inteira; o palco nao encolhe com a nota mais longa;
  - (5) servidor: o render com formato sem arte e formato que mudou diz os fatos primeiro e um pedido so, no fim; sem
    formato sem arte, as tres frases da n 247 (6) ficam iguais;
  - (6) servidor e pagina: o render que parou por outro motivo, ou que o Cancelar cortou, diz no fim quem tambem
    mudou; o problema geral diz qual formato parou; o Cancelar sem formato pronto nao diz que os prontos ficaram; com
    sem arte, parada e mudanca juntos, o pedido de render sai uma vez so; a pagina mostra o texto do render como vem;
  - (7) a imagem que nao abre: o visor diz qual imagem e oferece "Tentar de novo"; a janela de aprovar diz o que
    fazer na caixa e desliga o Confirmar, com a frase embaixo dos botoes; o painel nao chama o render que nao abriu
    de "Prévia do layout".
Tudo sintetico: o KV A nos sete formatos da F7 (sinteticos.kv_a_b), o KV da diagonal (apoio.estado_da_tela), o job
de duas linhas de apoio.ato_render e o job renderizado de apoio.aprovar. As falhas de rota sao do teste. Nenhum job
real.
"""
import contextlib
import json
import re
import sys

import pytest

from apoio import ato_render as aren
from apoio import estado_da_tela as aest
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

# ------------------------------------------------------------------ as frases da decisao 248
# (1) tela.js
FAMILIA_SEM_GRAVAR = 'A sua última mudança não foi salva. A frase embaixo, à esquerda, diz o que fazer.'
PAINEL_SEM_GRAVAR = ('O trabalho não foi pedido porque a sua última escolha não foi salva. A frase embaixo, à '
                     'esquerda, diz o que fazer.')
PAINEL_SALVOU = {'render': 'A sua última escolha foi salva. Clique em Renderizar todos de novo.',
                 'aprovar': 'A sua última escolha foi salva. Clique em Aprovar de novo.'}
# (2) tela.js
SEGURA_SEM_PREVIA = 'A prévia desta família não veio. Sem ela, a tela não sabe se há área segura.'
SEGURA_SEM = 'Os arquivos desta família não têm área segura na folha.'
# (3) as frases do selo, iguais as de antes (tela.js, SELOS e seloDaVersao)
SELO_PROPOSTA = 'Proposta do Vapt, ainda sem a sua confirmação'
SELO_VERSAO = re.compile(r'^Versão \d+ de \d+, ainda sem a sua confirmação$')
SELO_EDICOES = 'Com as suas edições, ainda sem a sua confirmação'
# (5) e (6) tarefas.py, com os nomes dos formatos do job de duas linhas
N = {'mesma': '640x320', 'perto': '400x240', 'largo': '2048x720'}
MUDOU_SO = 'O formato 640x320 mudou depois da sua confirmação e ficou sem render. Peça o render de novo.'
MUDOU_E_RENDERIZADO = ('O formato 640x320 mudou depois da sua confirmação e ficou sem render. Os outros ficaram '
                       'renderizados. Peça o render de novo.')
MUDOU_E_SEM_ARTE = ('O formato 640x320 mudou depois da sua confirmação e ficou sem render. O formato 2048x720 fica sem '
                    'arte porque a família dele não está confirmada. Nada foi renderizado. Confirme a família, clique '
                    'em Salvar e seguir e peça o render de novo.')
MUDOU_SEM_ARTE_E_RENDERIZADO = ('O formato 640x320 mudou depois da sua confirmação e ficou sem render. O formato '
                                '2048x720 fica sem arte porque a família dele não está confirmada. Os outros ficaram '
                                'renderizados. Confirme a família, clique em Salvar e seguir e peça o render de novo.')
DOIS_MUDARAM_E_SEM_ARTE = ('Os formatos 640x320 e 400x240 mudaram depois da sua confirmação e ficaram sem render. O '
                           'formato 2048x720 fica sem arte porque a família dele não está confirmada. Nada foi '
                           'renderizado. Confirme a família, clique em Salvar e seguir e peça o render de novo.')
MUDOU_E_DOIS_SEM_ARTE = ('O formato 640x320 mudou depois da sua confirmação e ficou sem render. Os formatos 400x240 e '
                         '2048x720 ficam sem arte porque não estão numa família confirmada. Nada foi renderizado. '
                         'Confirme as famílias deles, clique em Salvar e seguir e peça o render de novo.')
TAMBEM_UM = 'O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação.'
TAMBEM_DOIS = 'Os formatos 640x320 e 2048x720 também pedem render de novo, porque mudaram depois da sua confirmação.'
# 0.39.0 (n 249 (2)): sem formato pronto (os lotes abaixo nao tem 'feitos'), a parada nao diz que os prontos ficaram;
# com formato pronto, PAROU_GERAL_COM_PRONTO, a frase da 0.38.0
PAROU_CORTADO = ('O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o '
                 'texto e peça o render de novo.')
PAROU_GERAL = ('O render do formato 400x240 parou por um problema. Os outros pedem render de novo. Se acontecer de '
               'novo, chame a Trezion.')
PAROU_GERAL_COM_PRONTO = ('O render do formato 400x240 parou por um problema. Os formatos prontos ficaram '
                          'renderizados. Os outros pedem render de novo. Se acontecer de novo, chame a Trezion.')
PAROU_GERAL_DOIS = ('O render dos formatos 400x240 e 2048x720 parou por um problema. Os outros pedem render de novo. '
                    'Se acontecer de novo, chame a Trezion.')
CANCELADO = ('O render foi cancelado. Os formatos prontos ficaram renderizados. O formato que estava no meio pede '
             'render de novo.')
CANCELADO_SEM_PRONTOS = 'O render foi cancelado. O formato que estava no meio pede render de novo.'
SEM_ARTE_SEM_RENDER = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família '
                       'e clique em Salvar e seguir.')
# revisao da 0.38.0: no problema geral e no Cancelar, a frase da parada so diz quem pede render; a dos sem arte leva o
# pedido inteiro, e ele sai uma vez so
SEM_ARTE_INTEIRO = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família, '
                    'clique em Salvar e seguir e peça o render de novo.')
# (7) tela.js
TENTAR = 'Tentar de novo'
CABER = 'Caber na janela'
VISOR_FINAL_NAO_ABRIU = 'O arquivo final não abriu. Tente de novo.'
VISOR_RENDER_NAO_ABRIU = 'A imagem do render não abriu. Tente de novo.'
FINAL_NAO_ABRIU = 'O arquivo final não abriu. Cancele e peça a aprovação de novo.'
UM_FINAL_NAO_ABRIU = 'Um arquivo final não abriu. Cancele e peça a aprovação de novo.'
RENDER_NAO_ABRIU = 'A imagem do render não abriu.'
PREVIA_DO_LAYOUT = 'Prévia do layout, ainda sem render'

# os sete formatos da maquete da F7 (test_tela_barra_e_ajuda.py)
FORMATOS_F7 = [('v1080x1350', 1080, 1350), ('v1080x1920', 1080, 1920), ('v1080x2160', 1080, 2160),
               ('v300x600', 300, 600), ('q1080x1080', 1080, 1080), ('h2048x720', 2048, 720), ('f1920x192', 1920, 192)]
SEM_GALERIA, EM_PE, QUADRADO = 'h2048x720', 'v1080x2160', 'q1080x1080'
JANELAS = [(1024, 768), (1100, 800), (1280, 720), (1440, 900)]
PERTO, MESMA, GIRO = 'perto', 'mesma', 'giro'  # o job renderizado de apoio.aprovar
NOMES_APROVAR = {PERTO: '400x240', MESMA: '640x320', GIRO: '320x640'}

# avisos longos com os moldes do servidor (proposta._base_passa_da_borda, galeria._avisos_de_elemento e AVISO_CAIXA)
PASSA = ('A imagem chega até a borda de cima e a borda de baixo neste arquivo e fica cortada ali, para o desenho ficar '
         'no mesmo lugar em relação à forma. No seu arquivo, ela não chegava a essas bordas.')
PASSA_2 = ('A forma chega até a borda direita neste arquivo e fica cortada ali, para continuar cobrindo o arquivo. No '
           'seu arquivo, ela não chegava a essa borda.')
CAIXA = 'O Vapt conferiu a forma pela caixa, porque não tem o desenho dela.'
CENTRO = 'A forma cresceu em volta do centro, porque a borda dela não deixava continuar sangrando.'
CORPO = 'O título fica com corpo de 7,4 px, abaixo de 8 px.'
FUNDO = 'Só 38% do fundo aparece no formato, menos de 50%.'
AVISOS = {'longa': [PASSA, CAIXA],
          'pior': [PASSA, PASSA_2, CENTRO, CAIXA, CORPO, FUNDO, CAIXA]}  # CAIXA repetido: um item so no Ver grande


# ------------------------------------------------------------------ o que a pagina mede
JS_PAINEL = '''() => { const n = document.getElementById("painel-mensagem");
  return {texto: n.hidden ? null : n.textContent, tipo: n.dataset.tipo || "",
          fundo: getComputedStyle(n).backgroundColor}; }'''
JS_SELO = '''() => { const s = document.getElementById("selo-palco");
  const t = document.querySelector("#passo-pecas .mesa-topo");
  const n = document.getElementById("nome-palco"); const r = s.getBoundingClientRect(), rt = t.getBoundingClientRect();
  const lh = parseFloat(getComputedStyle(s).lineHeight);
  return {texto: s.textContent, title: s.title, largura: r.width, altura: r.height,
          linhas: Math.round((s.clientHeight - parseFloat(getComputedStyle(s).paddingTop) -
            parseFloat(getComputedStyle(s).paddingBottom)) / lh),
          cortado: s.scrollWidth > s.clientWidth + 1 || s.scrollHeight > s.clientHeight + 1,
          dentro: r.top >= rt.top - 0.5 && r.bottom <= rt.bottom + 0.5, quebra: getComputedStyle(s).whiteSpace,
          nome: n.getClientRects().length > 0, topo: rt.height,
          palco: document.getElementById("palco").getBoundingClientRect().height}; }'''
JS_NOTAS = '''() => Array.from(document.querySelectorAll("#membros-lista .selo-nota")).map(n => {
  const lh = parseFloat(getComputedStyle(n).lineHeight);
  return {texto: n.textContent, title: n.title, linhas: Math.round(n.clientHeight / lh),
          corta: n.scrollHeight > n.clientHeight + 1}; })'''
JS_PALCO = '() => document.getElementById("palco").getBoundingClientRect().height'
JS_ESCONDIDOS = '''() => ["barra-edicao", "membros", "galeria"].map(i => document.getElementById(i).hidden)'''
JS_VISOR = '''() => { const d = document.getElementById("visor"); const b = document.getElementById("visor-escala");
  const i = document.querySelector("#visor-area img");
  return {aberto: d.open, nota: document.getElementById("visor-nota").textContent, botao: b.textContent,
          desligado: b.disabled, imagem: !!i, carregou: !!(i && i.complete && i.naturalWidth > 0)}; }'''
JS_JANELA = '''() => { const d = document.getElementById("confirmacao");
  const sim = d.querySelector("[data-resposta=sim]"); const a = document.getElementById("confirmacao-aviso");
  const r = d.querySelector(".confirmacao-acoes").getBoundingClientRect();
  return {aberta: d.open, sim: sim.disabled, aviso: a.hidden ? null : a.textContent,
          aviso_embaixo: a.hidden ? null : a.getBoundingClientRect().top >= r.bottom - 0.5,
          dica: (n => n ? n.getClientRects().length > 0 : null)(d.querySelector(".finais-dica")),
          caixas: Array.from(d.querySelectorAll(".final")).map(f => { const c = f.querySelector(".final-caixa");
            return {nome: f.querySelector(".final-nome").textContent, img: !!c.querySelector("img"),
                    carregando: c.classList.contains("carregando"), clicavel: c.classList.contains("visivel-grande"),
                    papel: c.getAttribute("role"), texto: c.textContent}; })}; }'''
JS_ABRIR_FORMATO = '''f => document.querySelector(
  '#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-abrir').click()'''
JS_QUADRO_PRONTO = ('() => { const q = document.querySelector("#formato-detalhe .ad-quadro"); '
                    'return q && q.dataset.pronto ? "1" : ""; }')


def _json(route, dados, status=200):  # numero-neutro: codigo HTTP
    route.fulfill(status=status, content_type='application/json', body=json.dumps(dados).encode('utf-8'))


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
def modelo_derivado(tmp_path_factory):
    return aest.modelo_derivado(tmp_path_factory.mktemp('f11-derivado'))


@pytest.fixture(scope='module')
def job_f7(tmp_path_factory):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    antes = KA.FORMATOS
    KA.FORMATOS = FORMATOS_F7
    try:
        j = KA.criar_job(tmp_path_factory.mktemp('f11-f7'), 'a')
    finally:
        KA.FORMATOS = antes
    j['el'] = {papel: 'el%d' % lid for papel, lid in j['ids'].items()}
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
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
    finally:
        s.parar()
    return te.montar(job)


def _clicar_familia(pg, estado, gid):
    """O clique na aba e no cartao da familia, sem esperar o palco (ele pode falhar)."""
    o = next(o for o in estado['orientacoes'] if any(g['id'] == gid for g in o['grupos']))
    pg.evaluate('''([t, g]) => { Array.from(document.querySelectorAll("#orientacoes [role=tab]"))
        .find(b => b.textContent.startsWith(t)).click();
      document.querySelector('#composicoes [data-grupo="' + g + '"]').click(); }''', [o['rotulo'], gid])


# ------------------------------------------------------------------ (5) e (6) no servidor, pela vista da tarefa
def _vista(nome, situacao, motivo, *, feitos=(), mudaram=(), pararam=None, sem_arte=()):
    """O texto da vista de uma tarefa do job de duas linhas, com a resposta como o ato de render a monta."""
    t = tt.Tarefa(nome, list(N))
    t.situacao, t.motivo, t.feitos = situacao, motivo, list(feitos)
    r = {'feitos': list(feitos), 'mudaram': list(mudaram), 'pararam': dict(pararam or {}), 'tempos_s': {}}
    if mudaram or pararam:
        r['nomes'] = {f: N[f] for f in list(pararam or {}) + list(mudaram)}
    if sem_arte:
        r['sem_familia'] = [{'id': f, 'nome': N[f]} for f in sem_arte]
    t.resposta = r
    return t.vista()['texto']


@pytest.mark.parametrize('args,texto', [
    (dict(mudaram=['mesma']), MUDOU_SO),
    (dict(feitos=['perto'], mudaram=['mesma']), MUDOU_E_RENDERIZADO),
    (dict(mudaram=['mesma'], sem_arte=['largo']), MUDOU_E_SEM_ARTE),
    (dict(feitos=['perto'], mudaram=['mesma'], sem_arte=['largo']), MUDOU_SEM_ARTE_E_RENDERIZADO),
    (dict(mudaram=['mesma', 'perto'], sem_arte=['largo']), DOIS_MUDARAM_E_SEM_ARTE),
    (dict(mudaram=['mesma'], sem_arte=['perto', 'largo']), MUDOU_E_DOIS_SEM_ARTE),
], ids=['so-mudou', 'mudou-e-renderizado', 'mudou-e-sem-arte', 'mudou-sem-arte-e-renderizado',
        'dois-mudaram-e-sem-arte', 'mudou-e-dois-sem-arte'])
def test_5_fatos_primeiro_e_um_pedido_so(args, texto):
    """(5) quem mudou, quem ficou sem arte, o resultado e um pedido so, no fim. Sem formato sem arte, a frase da n 247
    (6) fica igual."""
    v = _vista('render', 'parou', 'contrato_mudou', **args)
    assert v == texto
    assert v.count('render de novo') == 1 and 'Formato:' not in v
    if args.get('sem_arte'):
        # "Os outros" vem depois dos sem arte: nunca conta um formato que nao saiu
        assert v.index('sem arte') < v.index('Os outros') if 'Os outros' in v else 'Nada foi renderizado.' in v


def test_5_a_frase_dos_sem_arte_e_as_duas_partes_juntas():
    """(5) SEM_ARTE (a janela antes do render, o comando e o fim do lote) segue a frase de antes, agora dividida em
    fato e pedido."""
    assert tt.SEM_ARTE == (
        'O formato {formatos} fica sem arte porque a família dele não está confirmada. Confirme a família, clique em '
        'Salvar e seguir e peça o render de novo.',
        'Os formatos {formatos} ficam sem arte porque não estão numa família confirmada. Confirme as famílias deles, '
        'clique em Salvar e seguir e peça o render de novo.')
    # o lote so com sem arte ('feita') fica como antes
    t = tt.Tarefa('render', list(N))
    t.situacao, t.feitos = 'feita', ['perto']
    t.resposta = {'feitos': ['perto'], 'mudaram': [], 'pararam': {}, 'tempos_s': {},
                  'sem_familia': [{'id': 'largo', 'nome': '2048x720'}]}
    assert t.vista()['texto'] == 'O render terminou. ' + tt.SEM_ARTE[0].format(formatos='2048x720')


@pytest.mark.parametrize('nome,situacao,motivo,args,texto', [
    ('render', 'parou', 'texto_editado_cortado', dict(mudaram=['mesma'], pararam={'perto': 'texto_editado_cortado'}),
     PAROU_CORTADO + ' ' + TAMBEM_UM),
    ('render', 'parou', 'chromium', dict(mudaram=['mesma'], pararam={'perto': 'chromium'}),
     PAROU_GERAL + ' ' + TAMBEM_UM),
    ('render', 'parou', 'chromium', dict(mudaram=['mesma', 'largo'], pararam={'perto': 'chromium'}),
     PAROU_GERAL + ' ' + TAMBEM_DOIS),
    ('render', 'parou', 'chromium', dict(pararam={'perto': 'chromium', 'largo': 'pilha_hash'}), PAROU_GERAL_DOIS),
    ('render', 'parou', 'chromium', dict(feitos=['largo'], pararam={'perto': 'chromium'}), PAROU_GERAL_COM_PRONTO),
    ('render', 'cancelada', None, dict(feitos=['largo'], mudaram=['mesma']), CANCELADO + ' ' + TAMBEM_UM),
    ('render', 'cancelada', None, dict(mudaram=['mesma']), CANCELADO_SEM_PRONTOS + ' ' + TAMBEM_UM),
    ('render', 'cancelada', None, dict(), CANCELADO_SEM_PRONTOS),
    ('render', 'cancelada', None, dict(feitos=['largo']), CANCELADO),
    ('render', 'parou', 'texto_editado_cortado',
     dict(mudaram=['mesma'], pararam={'perto': 'texto_editado_cortado'}, sem_arte=['largo']),
     SEM_ARTE_SEM_RENDER + ' ' + PAROU_CORTADO + ' ' + TAMBEM_UM),
    ('render', 'parou', 'chromium', dict(mudaram=['mesma'], pararam={'perto': 'chromium'}, sem_arte=['largo']),
     SEM_ARTE_INTEIRO + ' ' + PAROU_GERAL + ' ' + TAMBEM_UM),
    ('render', 'cancelada', None, dict(mudaram=['mesma'], sem_arte=['largo']),
     CANCELADO_SEM_PRONTOS + ' ' + TAMBEM_UM + ' ' + SEM_ARTE_INTEIRO),
    ('render', 'cancelada', None, dict(feitos=['perto'], mudaram=['mesma'], sem_arte=['largo']),
     CANCELADO + ' ' + TAMBEM_UM + ' ' + SEM_ARTE_INTEIRO),
    ('render', 'cancelada', None, dict(sem_arte=['largo']), CANCELADO_SEM_PRONTOS + ' ' + SEM_ARTE_INTEIRO),
], ids=['cortado-e-mudou', 'geral-e-mudou', 'geral-e-dois-mudaram', 'geral-dois-parados', 'geral-sem-mudou',
        'cancelar-com-pronto-e-mudou', 'cancelar-sem-pronto-e-mudou', 'cancelar-sem-pronto', 'cancelar-com-pronto',
        'sem-arte-cortado-e-mudou', 'sem-arte-geral-e-mudou', 'sem-arte-cancelar-e-mudou',
        'sem-arte-cancelar-com-pronto-e-mudou', 'sem-arte-cancelar-sem-mudou'])
def test_6_frase_da_parada_diz_quem_tambem_mudou(nome, situacao, motivo, args, texto):
    """(6) a frase da parada com quem tambem mudou; o problema geral com o formato; o Cancelar sem pronto sem os
    prontos; com sem arte, parada e mudanca juntos, o pedido de render uma vez so (revisao da 0.38.0: nem zero vez,
    no problema geral e no Cancelar)."""
    v = _vista(nome, situacao, motivo, **args)
    assert v == texto
    if args.get('sem_arte'):
        assert v.count('peça o render de novo') == 1, v


def test_6_o_aprovar_fica_como_antes():
    """(6) so o render ganha a frase de quem tambem mudou: o aprovar tambem manda 'mudaram'."""
    t = tt.Tarefa('aprovar', ['mesma'])
    t.situacao, t.motivo = 'parou', 'mudou_durante_a_confirmacao'
    t.resposta = {'mudaram': ['mesma'], 'nomes': {'mesma': '640x320'}}
    assert t.vista()['texto'] == tt.TEXTOS_POR_MOTIVO['mudou_durante_a_confirmacao']
    t.situacao, t.motivo, t.resposta = 'cancelada', None, None
    assert t.vista()['texto'] == tt.TEXTOS_POR_TAREFA['aprovar']['cancelada']


# ------------------------------------------------------------------ (5) e (6) pelo ato de render de verdade
def _mexer(monkeypatch, s, *, mudam=(), fora=(), falha=None, cancelar_em=None):
    """Depois do pedido: o contrato de mudam muda (como o R6), a familia de fora cai (como test_familia_que_cai_
    depois_do_pedido), o render de falha para com o motivo, e o Cancelar chega quando o render de cancelar_em comeca."""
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
@pytest.mark.parametrize('pedidos,mexer,texto', [
    (['mesma'], dict(mudam=['mesma']), MUDOU_SO),
    (['mesma', 'perto'], dict(mudam=['mesma']), MUDOU_E_RENDERIZADO),
    (['mesma', 'largo'], dict(mudam=['mesma'], fora=['largo']), MUDOU_E_SEM_ARTE),
    (['mesma', 'perto', 'largo'], dict(mudam=['mesma'], fora=['largo']), MUDOU_SEM_ARTE_E_RENDERIZADO),
    (['mesma', 'perto', 'largo'], dict(mudam=['mesma', 'perto'], fora=['largo']), DOIS_MUDARAM_E_SEM_ARTE),
], ids=['so-mudou', 'mudou-e-renderizado', 'mudou-e-sem-arte', 'mudou-sem-arte-e-renderizado',
        'dois-mudaram-e-sem-arte'])
def test_5_pelo_ato_de_render(job_render, monkeypatch, pedidos, mexer, texto):
    fim = _ato(job_render, monkeypatch, pedidos, **mexer)
    assert fim['situacao'] == 'parou' and fim['motivo'] == 'contrato_mudou', fim
    assert fim['texto'] == texto
    aren_proibidos(fim['texto'])


@aren.RENDER
@pytest.mark.parametrize('pedidos,mexer,situacao,texto', [
    (['mesma', 'perto'], dict(mudam=['mesma'], falha={'perto': 'texto_editado_cortado'}), 'parou',
     PAROU_CORTADO + ' ' + TAMBEM_UM),
    (['mesma', 'perto'], dict(mudam=['mesma'], falha={'perto': 'chromium'}), 'parou', PAROU_GERAL + ' ' + TAMBEM_UM),
    (['mesma', 'largo', 'perto'], dict(mudam=['mesma', 'largo'], falha={'perto': 'chromium'}), 'parou',
     PAROU_GERAL + ' ' + TAMBEM_DOIS),
    (['mesma', 'perto'], dict(mudam=['mesma'], cancelar_em='perto'), 'cancelada',
     CANCELADO_SEM_PRONTOS + ' ' + TAMBEM_UM),
    (['perto', 'mesma', 'largo'], dict(mudam=['mesma'], cancelar_em='largo'), 'cancelada',
     CANCELADO + ' ' + TAMBEM_UM),
    (['mesma', 'largo', 'perto'], dict(mudam=['mesma'], fora=['largo'], falha={'perto': 'texto_editado_cortado'}),
     'parou', SEM_ARTE_SEM_RENDER + ' ' + PAROU_CORTADO + ' ' + TAMBEM_UM),
    (['mesma', 'largo', 'perto'], dict(mudam=['mesma'], fora=['largo'], falha={'perto': 'chromium'}),
     'parou', SEM_ARTE_INTEIRO + ' ' + PAROU_GERAL + ' ' + TAMBEM_UM),
], ids=['cortado-e-mudou', 'geral-e-mudou', 'geral-e-dois-mudaram', 'cancelar-sem-pronto-e-mudou',
        'cancelar-com-pronto-e-mudou', 'sem-arte-parada-e-mudanca', 'sem-arte-geral-e-mudanca'])
def test_6_pelo_ato_de_render(job_render, monkeypatch, pedidos, mexer, situacao, texto):
    fim = _ato(job_render, monkeypatch, pedidos, **mexer)
    assert fim['situacao'] == situacao, fim
    assert fim['texto'] == texto
    aren_proibidos(fim['texto'])


def aren_proibidos(texto):
    """Nada de comando, arquivo nem travessao no texto do fim (a Trezion so na frase geral, que ja a citava)."""
    for p in aren.PROIBIDOS:
        if p == 'Trezion' and 'chame a Trezion' in texto:
            continue
        assert p not in texto, (p, texto)


# ------------------------------------------------------------------ (6) a pagina mostra o texto do render como vem
@SO_WINDOWS
@pytest.mark.parametrize('nome,motivo,resposta,fim', [
    ('render', 'texto_editado_cortado', {'feitos': [], 'mudaram': [MESMA], 'pararam': {PERTO: 'texto_editado_cortado'},
                                         'tempos_s': {}, 'nomes': {MESMA: '640x320', PERTO: '400x240'}}, None),
    ('render', 'chromium', {'feitos': [], 'mudaram': [MESMA], 'pararam': {PERTO: 'chromium'}, 'tempos_s': {},
                            'nomes': {MESMA: '640x320', PERTO: '400x240'}}, None),
    ('preparo', 'formato_bloqueado', {'bloqueados': [PERTO]}, ' Formato: 400x240.'),
], ids=['render-cortado', 'render-geral', 'preparo-com-o-nome'])
def test_6_pagina_mostra_o_fim_do_render_como_vem(renderizado, nome, motivo, resposta, fim):
    """(6) a pagina deixa de juntar "Formato: X." no fim do render; o preparo segue com o nome do formato bloqueado."""
    t = tt.Tarefa(nome, [PERTO, MESMA])
    t.situacao, t.motivo, t.resposta = 'parou', motivo, resposta
    vista = t.vista()
    rotas = [('**/api/ato/pedir', lambda r: _json(r, {'tarefa': 't-f11'}, 202)),  # numero-neutro: codigo HTTP
             ('**/api/tarefa/t-f11', lambda r: _json(r, vista))]
    with _pagina(renderizado, (1440, 900), 'formatos', rotas=rotas) as p:
        pg = p.pg
        pg.evaluate(JS_ABRIR_FORMATO, PERTO)
        apag.esperar(pg, JS_QUADRO_PRONTO)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "parou" ? "1" : ""')
        msg = pg.evaluate(JS_PAINEL)['texto']
    assert msg == vista['texto'] + (fim or '')
    if nome == 'render':
        assert 'Formato:' not in msg and msg.endswith(TAMBEM_UM), msg


def _vista_render(ident, situacao, texto, resposta=None, motivo=None):
    return {'id': ident, 'nome': 'render', 'situacao': situacao, 'etapa': 'texto' if situacao == 'rodando' else None,
            'etapa_texto': tt.ETAPAS['texto'] if situacao == 'rodando' else None, 'formato': None,
            'formatos': [PERTO, MESMA], 'feitos': [], 'faltam': [PERTO, MESMA], 'decorrido_s': 1.0, 'texto': texto,
            'motivo': motivo, 'resposta': resposta}


RESPOSTA_PAROU = {'feitos': [], 'mudaram': [MESMA], 'pararam': {PERTO: 'chromium'}, 'tempos_s': {},
                  'nomes': {MESMA: '640x320', PERTO: '400x240'}}


@SO_WINDOWS
def test_6_pagina_mostra_o_fim_do_render_depois_do_confirmar(copia):
    """revisao da 0.38.0 (teste1): o fim do render que chega depois do Confirmar da janela (o caminho de uso) tambem
    vem como o servidor manda, sem "Formato:"."""
    t = tt.Tarefa('render', [PERTO, MESMA])
    t.situacao, t.motivo, t.resposta = 'parou', 'chromium', RESPOSTA_PAROU
    fim = dict(t.vista(), id='t-r6')
    preparo = {'id': 't-p6', 'nome': tt.TAREFA_PREPARO, 'situacao': 'feita', 'etapa': None, 'etapa_texto': None,
               'formato': None, 'formatos': [], 'feitos': [], 'faltam': [], 'decorrido_s': 1.0, 'texto': '',
               'motivo': None,
               'resposta': {'pedido': 'p6', 'titulo': 'Aprovar', 'texto': 'Aprovar o formato.', 'sim': 'Aprovar',
                            'nao': 'Cancelar', 'formatos': [{'id': PERTO, 'nome': NOMES_APROVAR[PERTO]}]}}
    presos = []
    rotas = [('**/api/ato/pedir', lambda r: _json(r, {'tarefa': 't-p6'}, 202)),  # numero-neutro: codigo HTTP
             ('**/api/tarefa/t-p6', lambda r: _json(r, preparo)),
             ('**/api/ato/confirmar', lambda r: _json(r, {'tarefa': 't-r6'}, 202)),  # numero-neutro: codigo HTTP
             ('**/api/tarefa/t-r6', lambda r: _json(r, fim)),
             # o preparo e do teste, sem arquivo final: o pedido da imagem fica sem resposta (o Confirmar fica ligado)
             ('**/final/**', lambda r: presos.append(r))]
    with _pagina(copia, (1440, 900), 'formatos', rotas=rotas) as p:
        pg = p.pg
        pg.evaluate(JS_ABRIR_FORMATO, PERTO)
        apag.esperar(pg, JS_QUADRO_PRONTO)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""', teto_s=30)
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "parou" ? "1" : ""', teto_s=30)
        msg = pg.evaluate(JS_PAINEL)
    assert msg['texto'] == fim['texto'] == PAROU_GERAL + ' ' + TAMBEM_UM, msg
    assert msg['tipo'] == 'parou' and 'Formato:' not in msg['texto'], msg


@SO_WINDOWS
def test_6_pagina_mostra_o_fim_da_tarefa_retomada(copia):
    """revisao da 0.38.0 (teste1): a tarefa de render que ja rodava quando a pagina abriu (retomarTarefa) termina com o
    mesmo texto do servidor."""
    t = tt.Tarefa('render', [PERTO, MESMA])
    t.situacao, t.motivo, t.resposta = 'parou', 'chromium', RESPOSTA_PAROU
    fim = dict(t.vista(), id='t-r7')
    rodando = _vista_render('t-r7', 'rodando', tt.TEXTOS_POR_TAREFA['render']['rodando'])
    leituras = []

    def estado(route):
        r = route.fetch()
        dados = json.loads(r.text())
        leituras.append(1)
        if len(leituras) == 1:  # so a abertura: o estado depois do fim ja nao tem a tarefa viva
            dados['tarefa'] = rodando
        route.fulfill(response=r, body=json.dumps(dados).encode('utf-8'))
    rotas = [('**/api/estado', estado), ('**/api/tarefa/t-r7', lambda r: _json(r, fim))]
    with _pagina(copia, (1440, 900), rotas=rotas) as p:
        pg = p.pg
        apag.esperar(pg, '() => document.getElementById("painel-mensagem").hidden ? "" : "1"', teto_s=30)
        msg = pg.evaluate(JS_PAINEL)
    assert msg['texto'] == PAROU_GERAL + ' ' + TAMBEM_UM and msg['tipo'] == 'parou', msg


# ------------------------------------------------------------------ (1) a gravacao que falha
def _rota_rascunho(estado):
    def tratar(route):
        if route.request.method != 'POST' or estado['modo'] == 'ok':
            return route.continue_()
        estado['gravacoes'] = estado.get('gravacoes', 0) + 1
        return route.fulfill(status=500, body='')  # numero-neutro: HTTP
    return tratar


@SO_WINDOWS
def test_1_confirmar_familia_aponta_para_a_frase_do_rodape(modelo_derivado, tmp_path):
    """(1) passo 4: a gravacao falhou; esperar nao resolve, e o title leva a frase do rodape."""
    job = aest.derivado(modelo_derivado, tmp_path)
    estado = {'modo': 'ok'}
    with _pagina(job, (1440, 900), 'pecas', rotas=[('**/api/rascunho', _rota_rascunho(estado))],
                 erros_aceitos=True) as p:
        pg = p.pg
        if pg.evaluate('() => !document.getElementById("dica-ir").hidden'):
            pg.evaluate('() => document.getElementById("dica-ir").click()')
            apag.esperar(pg, apag.SINAL_DO_PASSO['pecas'][0])
        apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
        apag.esperar(pg, '() => document.getElementById("confirmar-familia").disabled ? "" : "1"')
        estado['modo'] = 'falhar'
        eid = pg.evaluate('''() => { const r = Array.from(document.querySelectorAll('#palco .rotulo[data-elemento]'));
            const a = r.find(e => !/fundo/i.test(e.textContent)) || r[0]; return a.dataset.elemento; }''')
        apag.focar(pg, eid)
        pg.keyboard.press('ArrowRight')
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "erro" ? "1" : ""')
        apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
        b = pg.evaluate('''() => { const b = document.getElementById("confirmar-familia");
            return [b.disabled, b.title, document.getElementById("selo").textContent]; }''')
    assert b[0] is True and b[1] == FAMILIA_SEM_GRAVAR, b
    assert 'Espere' not in b[1] and b[2], b


def _painel_falha_e_depois_salva(job, nome):
    """(1) passo 5: a mudanca do passo 2 nao grava, o clique no ato nao pede nada e o painel diz por que; depois o
    rascunho grava sozinho (a nova tentativa do Vapt) e a caixa vira nota neutra."""
    estado = {'modo': 'falhar'}
    with _pagina(job, (1440, 900), 'formatos', rotas=[('**/api/rascunho', _rota_rascunho(estado))],
                 erros_aceitos=True) as p:
        pg = p.pg
        p.passo('funcoes')
        pg.wait_for_selector('#arvore button[data-camada]', state='attached')
        pg.evaluate('() => document.querySelector("#arvore button[data-camada]").click()')
        pg.wait_for_selector('#detalhe button[data-funcao]', state='attached')
        pg.evaluate('''() => Array.from(document.querySelectorAll("#detalhe button[data-funcao]"))
            .find(b => b.getAttribute("aria-pressed") !== "true").click()''')
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "erro" ? "1" : ""')
        p.passo('formatos')
        if nome == 'aprovar':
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
        depois = pg.evaluate(JS_PAINEL)
        fundo_neutro = pg.evaluate('''() => { const n = document.createElement("p"); n.className = "painel-mensagem";
            document.body.appendChild(n); const c = getComputedStyle(n).backgroundColor; n.remove(); return c; }''')
    return antes, depois, fundo_neutro


@SO_WINDOWS
def test_1_painel_do_render_aponta_para_o_rodape_e_vira_nota_quando_salva(job_render):
    antes, depois, neutro = _painel_falha_e_depois_salva(job_render, 'render')
    assert antes['texto'] == PAINEL_SEM_GRAVAR and antes['tipo'] == 'parou', antes
    assert 'Salve' not in antes['texto']
    assert depois['texto'] == PAINEL_SALVOU['render'] and depois['tipo'] == '' and depois['fundo'] == neutro, depois


@SO_WINDOWS
def test_1_painel_do_aprovar_vira_nota_que_nomeia_o_aprovar(copia):
    antes, depois, neutro = _painel_falha_e_depois_salva(copia, 'aprovar')
    assert antes['texto'] == PAINEL_SEM_GRAVAR and antes['tipo'] == 'parou', antes
    assert depois['texto'] == PAINEL_SALVOU['aprovar'] and depois['tipo'] == '' and depois['fundo'] == neutro, depois


# ------------------------------------------------------------------ (2) previa e palco que nao vem
@SO_WINDOWS
def test_2_area_segura_diz_que_a_previa_nao_veio(job_f7):
    conteudo = _rascunho_f7(job_f7)
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo, erros_aceitos=True) as p:
            pg = p.pg
            pg.route('**/api/familia/previa', lambda r: r.fulfill(status=500, body=''))  # numero-neutro: HTTP
            _clicar_familia(pg, conteudo['estado'], alei.familia_de(conteudo, EM_PE))
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "erro" ? "1" : ""')
            sem_previa = pg.evaluate('() => { const b = document.getElementById("ed-ref-segura"); '
                                     'return [b.title, b.disabled]; }')
            # a previa que chega sem area segura fica com a frase de sempre
            pg.unroute('**/api/familia/previa')
            apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, SEM_GALERIA))
            com_previa = pg.evaluate('() => document.getElementById("ed-ref-segura").title')
    finally:
        ajob.limpar_rascunho(job_f7['job'])
    assert sem_previa == [SEGURA_SEM_PREVIA, True], sem_previa
    assert com_previa == SEGURA_SEM


@SO_WINDOWS
def test_2_palco_que_nao_vem_esconde_a_barra_os_cartoes_e_a_galeria(job_f7):
    conteudo = _rascunho_f7(job_f7)
    estado = conteudo['estado']
    falhar = {'sim': False}

    def palco(route):
        if falhar['sim']:
            return route.fulfill(status=500, body='')  # numero-neutro: HTTP
        return route.continue_()
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo, rotas=[('**/api/previa/**', palco)],
                     erros_aceitos=True) as p:
            pg = p.pg
            # a familia com galeria e cartoes, inteira
            apag.abrir_familia(pg, estado, alei.familia_de(conteudo, EM_PE))
            apag.esperar(pg, '() => document.getElementById("barra-edicao").hidden ? "" : "1"')
            antes = pg.evaluate(JS_ESCONDIDOS)
            # o palco da familia nova nao vem
            falhar['sim'] = True
            _clicar_familia(pg, estado, alei.familia_de(conteudo, QUADRADO))
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto', 'erro')
            apag.quadros(pg, 2)
            no_erro = pg.evaluate(JS_ESCONDIDOS)
            conf = pg.evaluate('''() => { const b = document.getElementById("confirmar-familia");
                return {desligado: b.disabled, familia: JSON.parse(b.dataset.dados || "{}").familia}; }''')
            # o Tentar de novo traz o palco, e a barra volta com ele
            falhar['sim'] = False
            pg.evaluate('() => document.getElementById("espera-palco-tentar").click()')
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto')
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            apag.quadros(pg, 2)
            de_novo = pg.evaluate(JS_ESCONDIDOS)
            # e a familia com galeria volta inteira
            apag.abrir_familia(pg, estado, alei.familia_de(conteudo, EM_PE))
            apag.esperar(pg, '() => document.getElementById("barra-edicao").hidden ? "" : "1"')
            volta = pg.evaluate(JS_ESCONDIDOS)
    finally:
        ajob.limpar_rascunho(job_f7['job'])
    assert antes == [False, False, False], antes
    assert no_erro == [True, True, True], no_erro
    assert de_novo[0] is False, de_novo
    assert volta == [False, False, False], volta
    assert conf['desligado'] is True and conf['familia'] == alei.familia_de(conteudo, QUADRADO), conf


JS_CONFIRMAR = '''() => { const b = document.getElementById("confirmar-familia");
  const c = document.querySelector("#passo-pecas .controles");
  return {desligado: b.disabled, familia: JSON.parse(b.dataset.dados || "{}").familia || null, titulo: b.title,
          medida: document.getElementById("medida-palco").textContent, controles: c.getClientRects().length > 0}; }'''


@SO_WINDOWS
def test_2_confirmar_familia_segue_a_familia_aberta_sem_palco(job_f7):
    """revisao da 0.38.0 (js1, fidelidade1, fidelidade7): vindo de uma familia que pode ser confirmada, o "Confirmar
    família" deixa a familia de antes ja no clique na familia nova. Fica desligado enquanto o palco dela monta e depois
    que ele falha; a medida e os botoes da vista do desenho de antes saem; o Tentar de novo traz tudo de volta."""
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
            # o Tentar de novo traz o palco, o botao e os botoes da vista
            modo['palco'] = 'ok'
            pg.evaluate('() => document.getElementById("espera-palco-tentar").click()')
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto')
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            apag.quadros(pg, 2)
            de_novo = pg.evaluate(JS_CONFIRMAR)
            # o mesmo botao que a familia nova tem quando o palco dela vem na primeira vez
            apag.abrir_familia(pg, estado, ga)
            apag.abrir_familia(pg, estado, gb)
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            apag.quadros(pg, 2)
            sempre = pg.evaluate(JS_CONFIRMAR)
    finally:
        ajob.limpar_rascunho(job_f7['job'])
    assert antes['desligado'] is False and antes['familia'] == ga and antes['controles'], antes
    # 0.39.0 (n 249 (7)): o botao desligado sem o palco diz por que
    assert montando['desligado'] is True and montando['familia'] == gb, montando
    assert montando['titulo'] == 'Espere o palco desta família abrir.', montando
    assert no_erro == {'desligado': True, 'familia': gb,
                       'titulo': 'A prévia desta família não veio. Clique em Tentar de novo no palco.', 'medida': '',
                       'controles': False}, no_erro
    assert de_novo == sempre and de_novo['familia'] == gb and de_novo['controles'] and de_novo['medida'], (
        de_novo, sempre)


@SO_WINDOWS
def test_2_previa_em_voo_da_familia_de_antes_fica_de_fora(job_f7):
    """revisao da 0.38.0 (js2): a previa da familia de antes, ainda em voo quando o DA troca de familia, chega depois
    que o palco da familia nova falhou. Ela fica de fora: os cartoes da familia de antes nao voltam."""
    conteudo = _rascunho_f7(job_f7)
    estado = conteudo['estado']
    falhar = {'sim': False}
    segurar = {'sim': False, 'presas': []}

    def palco(route):
        if falhar['sim']:
            return route.fulfill(status=500, body='')  # numero-neutro: HTTP
        return route.continue_()

    def previa(route):
        if segurar['sim']:
            segurar['presas'].append(route)
            return None
        return route.continue_()
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo,
                     rotas=[('**/api/previa/**', palco), ('**/api/familia/previa', previa)],
                     erros_aceitos=True) as p:
            pg = p.pg
            apag.abrir_familia(pg, estado, alei.familia_de(conteudo, EM_PE))
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            segurar['sim'] = True
            eid = pg.evaluate('''() => {
                const r = Array.from(document.querySelectorAll('#palco .rotulo[data-elemento]'));
                const a = r.find(e => !/fundo/i.test(e.textContent)) || r[0]; return a.dataset.elemento; }''')
            apag.focar(pg, eid)
            pg.keyboard.press('ArrowRight')
            apag.esperar_com_pagina(pg, lambda: segurar['presas'])
            falhar['sim'] = True
            _clicar_familia(pg, estado, alei.familia_de(conteudo, QUADRADO))
            apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto', 'erro')
            apag.quadros(pg, 2)
            no_erro = pg.evaluate(JS_ESCONDIDOS)
            segurar['sim'] = False
            with pg.expect_response('**/api/familia/previa'):
                for r in segurar['presas']:
                    r.continue_()
            apag.quadros(pg, 5)
            depois = pg.evaluate(JS_ESCONDIDOS)
            cartoes = pg.evaluate('() => document.querySelectorAll("#membros-lista .membro").length')
            previa_agora = pg.evaluate('() => document.documentElement.dataset.previa')
    finally:
        ajob.limpar_rascunho(job_f7['job'])
    assert no_erro == [True, True, True], no_erro
    assert depois == [True, True, True], (depois, cartoes)
    assert previa_agora != 'pronta', previa_agora


# ------------------------------------------------------------------ (3) o selo do topo abaixo de 1280 px
def _medir_selo(pg):
    linhas = {}
    for janela in JANELAS:
        apag.redimensionar(pg, *janela)
        apag.quadros(pg, 3)
        linhas[janela] = pg.evaluate(JS_SELO)
    return linhas


def _conferir_selo(medidas, texto):
    for janela, s in medidas.items():
        assert (s['texto'] == texto if isinstance(texto, str) else texto.match(s['texto'])), (janela, s)
        assert s['title'] == s['texto'] and not s['cortado'] and s['dentro'], (janela, s)
        if janela[0] < 1280:
            # o nome sai do topo, o selo cabe em ate duas linhas, e a faixa do topo fica na altura de antes
            assert not s['nome'] and 1 <= s['linhas'] <= 2 and s['topo'] == 42, (janela, s)  # numero-neutro: px
        else:
            # de 1280 para cima, como antes: o nome a vista, o selo numa linha, sem quebra
            assert s['nome'] and s['quebra'] == 'nowrap' and s['altura'] == 22, (janela, s)  # numero-neutro: px


@SO_WINDOWS
def test_3_selo_inteiro_abaixo_de_1280_e_nada_muda_acima(job_f7):
    conteudo = _rascunho_f7(job_f7)
    el = job_f7['el']
    medidas = {}
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo) as p:
            pg = p.pg
            apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, SEM_GALERIA))
            medidas['proposta'] = _medir_selo(pg)
            apag.redimensionar(pg, 1440, 900)
            apag.abrir_familia(pg, conteudo['estado'], alei.familia_de(conteudo, EM_PE))
            medidas['versao'] = _medir_selo(pg)
            apag.redimensionar(pg, 1440, 900)
            apag.focar(pg, el['icone2'])
            pg.keyboard.press('Delete')
            apag.esperar_salvo(pg)
            medidas['edicoes'] = _medir_selo(pg)
    finally:
        ajob.limpar_rascunho(job_f7['job'])
    print('selo e palco:', json.dumps({k: {'%dx%d' % j: [round(s['largura'], 1), round(s['altura'], 1), s['linhas'],
                                                         round(s['palco'])] for j, s in v.items()}
                                       for k, v in medidas.items()}))
    _conferir_selo(medidas['proposta'], SELO_PROPOSTA)
    _conferir_selo(medidas['versao'], SELO_VERSAO)
    _conferir_selo(medidas['edicoes'], SELO_EDICOES)


# ------------------------------------------------------------------ (4) a nota dos cartoes da faixa
def _rota_avisos(cena):
    """A previa da familia com os avisos da cena nos arquivos que nao sao o de edicao (so no teste)."""
    def mexer(no):
        if isinstance(no, dict):
            if isinstance(no.get('membros'), list):
                for m in no['membros']:
                    if not m.get('arquivo_de_edicao') and cena['avisos'] is not None:
                        m['avisos'] = [{'codigo': 'aviso_do_teste', 'texto': t} for t in cena['avisos']]
            for v in no.values():
                mexer(v)
        elif isinstance(no, list):
            for v in no:
                mexer(v)

    def tratar(route):
        resp = route.fetch(headers=dict(route.request.all_headers(), **{'sec-fetch-site': 'same-origin'}))
        try:
            corpo = resp.json()
        except ValueError:
            return route.fulfill(response=resp)
        mexer(corpo)
        return route.fulfill(response=resp, json=corpo)
    return tratar


@SO_WINDOWS
def test_4_nota_da_faixa_em_duas_linhas_e_inteira_no_title_e_no_ver_grande(job_f7):
    conteudo = _rascunho_f7(job_f7)
    estado = conteudo['estado']
    cena = {'avisos': AVISOS['longa']}
    medidas = {}
    try:
        with _pagina(job_f7['job'], (1440, 900), 'pecas', conteudo=conteudo,
                     rotas=[('**/api/familia/previa', _rota_avisos(cena))]) as p:
            pg = p.pg
            gid = alei.familia_de(conteudo, EM_PE)
            for nome in ('longa', 'pior'):
                cena['avisos'] = AVISOS[nome]
                apag.abrir_familia(pg, estado, alei.familia_de(conteudo, SEM_GALERIA))
                apag.abrir_familia(pg, estado, gid)
                for janela in JANELAS:
                    apag.redimensionar(pg, *janela)
                    apag.quadros(pg, 3)
                    medidas[(nome, janela)] = {'notas': pg.evaluate(JS_NOTAS), 'palco': pg.evaluate(JS_PALCO)}
                apag.redimensionar(pg, 1440, 900)
            # o Ver grande de um arquivo: um item por aviso, sem o repetido
            pg.evaluate('() => document.querySelector("#membros-lista button.membro").click()')
            apag.esperar(pg, '() => document.getElementById("ver-grande").open ? "1" : ""')
            ver_grande = pg.evaluate('''() => Array.from(document.querySelectorAll("#ver-grande-frases .frase-aviso"))
                .map(n => n.textContent)''')
            pg.keyboard.press('Escape')
            # fora da faixa (a janela Conferir e o Ver grande), a nota fica inteira
            fora = pg.evaluate('''() => ["confirmacao-extra", "ver-grande"].map(i => {
                const n = document.createElement("p"); n.className = "selo-nota";
                document.getElementById(i).appendChild(n); const c = getComputedStyle(n).webkitLineClamp;
                n.remove(); return c; })''')
    finally:
        ajob.limpar_rascunho(job_f7['job'])
    print('palco com a nota:', {'%s %dx%d' % (k[0], k[1][0], k[1][1]): round(v['palco']) for k, v in medidas.items()})
    for (nome, janela), m in medidas.items():
        inteiro = ' '.join(dict.fromkeys(AVISOS[nome]))
        assert m['notas'], (nome, janela)
        for n in m['notas']:
            assert n['linhas'] <= 2 and n['title'] == n['texto'] == inteiro, (nome, janela, n)
    # a nota mais longa nao tira mais altura do palco que a longa: as duas ficam em duas linhas
    for janela in JANELAS:
        assert abs(medidas[('pior', janela)]['palco'] - medidas[('longa', janela)]['palco']) <= 1, janela
    assert ver_grande == list(dict.fromkeys(AVISOS['pior'])), ver_grande
    assert fora == ['none', 'none'], fora


# ------------------------------------------------------------------ (7) a imagem que nao abre
def _rota_que_falha(estado):
    def tratar(route):
        if estado['falhar'] and any(route.request.url.endswith('/' + f) for f in estado['falhar']):
            return route.fulfill(status=404, body='')  # numero-neutro: HTTP
        return route.continue_()
    return tratar


def _marcar(pg, fid):
    pg.evaluate('''f => document.querySelector('#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-marca')
      .click()''', fid)


@SO_WINDOWS
def test_7_visor_do_arquivo_final_tenta_de_novo(copia):
    estado = {'falhar': []}
    with _pagina(copia, (1280, 720), 'formatos', rotas=[('**/final/**', _rota_que_falha(estado))]) as p:
        pg = p.pg
        _marcar(pg, MESMA)
        pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""', teto_s=120)
        apag.esperar(pg, '''() => { const i = document.querySelector("#confirmacao .final img");
          return i && i.complete && i.naturalWidth > 0 ? "1" : ""; }''', teto_s=60)
        estado['falhar'] = [MESMA]
        pg.click('#confirmacao .final-caixa')
        apag.esperar(pg, '() => document.getElementById("visor-escala").textContent', TENTAR, teto_s=10)
        primeira = pg.evaluate(JS_VISOR)
        # a segunda falha diz a mesma frase
        pg.click('#visor-escala')
        apag.esperar(pg, '() => document.getElementById("visor-escala").disabled ? "" : "1"', teto_s=10)
        segunda = pg.evaluate(JS_VISOR)
        # a imagem que volta segue o caminho de sempre
        estado['falhar'] = []
        pg.click('#visor-escala')
        apag.esperar(pg, '''() => { const i = document.querySelector("#visor-area img");
          return i && i.complete && i.naturalWidth > 0 &&
            document.getElementById("visor-nota").textContent ? "1" : ""; }''',
                     teto_s=10)
        terceira = pg.evaluate(JS_VISOR)
        pg.keyboard.press('Escape')
        apag.quadros(pg, 2)
        janela = pg.evaluate(JS_JANELA)
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=nao]").click()')
    falhou = {'aberto': True, 'nota': VISOR_FINAL_NAO_ABRIU, 'botao': TENTAR, 'desligado': False, 'imagem': False,
              'carregou': False}
    assert primeira == falhou and segunda == falhou, (primeira, segunda)
    assert terceira['aberto'] and terceira['nota'].startswith('Tamanho real,') and terceira['botao'] == CABER, terceira
    assert terceira['carregou'] and not terceira['desligado'], terceira
    assert janela['aberta'] and janela['sim'] is False and janela['aviso'] is None, janela


@SO_WINDOWS
def test_7_visor_do_render_tenta_de_novo_e_o_painel_nao_finge_previa(copia):
    estado = {'falhar': []}
    with _pagina(copia, (1280, 720), 'formatos', rotas=[('**/render/**', _rota_que_falha(estado))]) as p:
        pg = p.pg
        pg.evaluate(JS_ABRIR_FORMATO, MESMA)
        apag.esperar(pg, JS_QUADRO_PRONTO)
        estado['falhar'] = [MESMA]
        pg.click('#formato-detalhe .ad-quadro')
        apag.esperar(pg, '() => document.getElementById("visor-escala").textContent', TENTAR, teto_s=10)
        visor = pg.evaluate(JS_VISOR)
        pg.keyboard.press('Escape')
        apag.quadros(pg, 2)
        # o render em dia que nao abre no painel
        estado['falhar'] = [PERTO]
        pg.evaluate(JS_ABRIR_FORMATO, PERTO)
        apag.esperar(pg, JS_QUADRO_PRONTO)
        apag.quadros(pg, 2)
        painel = pg.evaluate('''() => { const q = document.querySelector("#formato-detalhe .ad-quadro");
          return {legenda: document.querySelector("#formato-detalhe .ad-origem").textContent,
                  img: !!q.querySelector("img"),
                  previa: !!q.querySelector(".ad-previa"), visivel: q.classList.contains("visivel-grande")}; }''')
    assert visor == {'aberto': True, 'nota': VISOR_RENDER_NAO_ABRIU, 'botao': TENTAR, 'desligado': False,
                     'imagem': False, 'carregou': False}, visor
    assert painel == {'legenda': RENDER_NAO_ABRIU, 'img': False, 'previa': False, 'visivel': False}, painel
    assert PREVIA_DO_LAYOUT not in painel['legenda']


@SO_WINDOWS
def test_7_janela_de_aprovar_desliga_o_confirmar_quando_o_final_nao_abre(copia):
    estado = {'falhar': [MESMA]}
    with _pagina(copia, (1280, 720), 'formatos', rotas=[('**/final/**', _rota_que_falha(estado))]) as p:
        pg = p.pg
        _marcar(pg, PERTO)
        _marcar(pg, MESMA)
        pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""', teto_s=120)
        apag.esperar(pg, '() => document.getElementById("confirmacao-aviso").hidden ? "" : "1"', teto_s=30)
        apag.esperar(pg, '''() => { const i = document.querySelector("#confirmacao .final img");
          return i && i.complete && i.naturalWidth > 0 ? "1" : ""; }''', teto_s=60)
        janela = pg.evaluate(JS_JANELA)
        # a caixa que falhou nao abre o visor
        pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao .final"))
          .find(f => f.querySelector(".final-nome").textContent === "640x320").querySelector(".final-caixa").click()''')
        apag.quadros(pg, 3)
        visor = pg.evaluate('() => document.getElementById("visor").open')
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=nao]").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "cancelado" ? "1" : ""')
        # a janela seguinte, com o arquivo que abre, comeca com o Confirmar ligado e sem o aviso
        estado['falhar'] = []
        pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""', teto_s=120)
        apag.esperar(pg, '''() => { const is = document.querySelectorAll("#confirmacao .final img");
          return is.length === 2 && Array.from(is).every(i => i.complete && i.naturalWidth > 0) ? "1" : ""; }''',
                     teto_s=60)
        de_novo = pg.evaluate(JS_JANELA)
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=nao]").click()')
    caixas = {c['nome']: c for c in janela['caixas']}
    assert caixas['640x320'] == {'nome': '640x320', 'img': False, 'carregando': False, 'clicavel': False, 'papel': None,
                                 'texto': FINAL_NAO_ABRIU}, caixas
    assert caixas['400x240']['img'] and caixas['400x240']['clicavel'], caixas
    assert janela['sim'] is True and janela['aviso'] == UM_FINAL_NAO_ABRIU and janela['aviso_embaixo'], janela
    assert visor is False
    assert de_novo['sim'] is False and de_novo['aviso'] is None and all(c['img'] for c in de_novo['caixas']), de_novo
    assert janela['dica'] is True and de_novo['dica'] is True, (janela, de_novo)


@SO_WINDOWS
def test_7_janela_sem_arquivo_que_abre_tira_a_dica_do_clique(copia):
    """revisao da 0.38.0 (fidelidade6): com o unico arquivo final da janela sem abrir, a dica "Clique num arquivo para
    ver em tamanho real." sai (nenhuma caixa abre o visor); a caixa e o aviso dizem o que fazer."""
    estado = {'falhar': [MESMA]}
    with _pagina(copia, (1280, 720), 'formatos', rotas=[('**/final/**', _rota_que_falha(estado))]) as p:
        pg = p.pg
        _marcar(pg, MESMA)
        pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""', teto_s=120)
        apag.esperar(pg, '() => document.getElementById("confirmacao-aviso").hidden ? "" : "1"', teto_s=30)
        janela = pg.evaluate(JS_JANELA)
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=nao]").click()')
    assert janela['sim'] is True and janela['aviso'] == UM_FINAL_NAO_ABRIU, janela
    assert [c['texto'] for c in janela['caixas']] == [FINAL_NAO_ABRIU], janela
    assert janela['dica'] is False, janela
