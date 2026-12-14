# -*- coding: utf-8 -*-
"""0.37.0 (decisao 247), "Aprovar vendo a peça": a maquete de 13/12 aprovada pelo Duda, no Chromium sem janela (modo
de teste) e no servidor.

Uma trava por decisao (os itens da maquete):
  - R1: a janela de aprovar larga (ate 1180 px), com o arquivo final grande (um ocupa a janela; varios lado a lado),
    bem maior que os 148 px de antes em 1280 x 720 e 1440 x 900; a dica "Clique num arquivo para ver em tamanho
    real."; o visor abre por cima em tamanho real, "Caber na janela" mostra a peca inteira e diz a escala, Esc e Voltar
    fecham so o visor e devolvem o foco ao arquivo, com a janela de aprovar aberta;
  - R2: a legenda do render do painel diz a escala ("mostrado a N% do tamanho real"), refeita quando a janela muda, e
    o clique na imagem abre o mesmo visor;
  - R3 (servidor): o motivo do formato renderizado;
  - R4: sem nada marcado e com formato para aprovar, o topo do painel diz "Marque na lista os formatos que você quer
    aprovar."; o detalhe do formato aberto tem "Aprovar este formato", que abre a janela de aprovar so com ele;
  - R5: durante o render, cada linha do lote diz "Renderizado", "Renderizando" (contorno e ponto que pisca, parado
    com o movimento reduzido) ou "Na fila" (cinza), com a frase da linha;
  - R6 (servidor): a frase do render que parou porque formatos mudaram depois da confirmacao, no singular e no
    plural, com os nomes; a pagina mostra a frase como vem, sem "Formatos:";
  - R7: com todos aprovados, a faixa verde do fim e o rodape dizem que tudo esta aprovado, e a faixa "O render
    terminou." sai;
  - R8: o selo "1 mudança" some quando a unica mudanca e a entrada do formato no job;
  - R10: a caixa de marcar desligada e vazia fica invisivel, e a coluna guarda o lugar.
Tudo sintetico: o job renderizado de apoio.aprovar (400x240, 640x320 e o 320x640 girado) e o job de duas linhas de
apoio.ato_render. O estado e a tarefa mexidos pela rota imitam o que o servidor mandaria. Nenhum job real.
"""
import contextlib
import json
import math
import re
import sys

import pytest

from apoio import ato_render as aren
from apoio import job as ajob
from apoio import pagina as apag
from apoio import servidor as asrv
from vapt.render import execucao
from vapt.tela import estado as te
from vapt.tela import tarefas as tt


SO_WINDOWS = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')

# as frases aprovadas na maquete (tela.js, estado.py e tarefas.py)
DICA_FINAL = 'Clique num arquivo para ver em tamanho real.'
CABER, REAL = 'Caber na janela', 'Tamanho real'
LEGENDA = re.compile(r'^Último render, mostrado a (\d+)% do tamanho real\. Clique na imagem para ver em tamanho '
                     r'real\.$')
NOTA_REAL = 'Tamanho real, {} x {} pixels. Role para ver a peça inteira.'
NOTA_CABER = re.compile(r'^A peça inteira, a (\d+)% do tamanho real\.$')
MOTIVO_RENDERIZADO = 'O render está em dia. Ao aprovar, a janela mostra o arquivo final para você conferir.'
MARQUE = 'Marque na lista os formatos que você quer aprovar.'
APROVAR_ESTE = 'Aprovar este formato'
FIM = 'Todos os formatos estão aprovados. O trabalho na tela terminou. Pode fechar esta janela.'
RODAPE_FIM = 'Todos os formatos estão aprovados.'
RENDER_TERMINOU = 'O render terminou.'
LINHAS_DO_RENDER = {'Renderizado': 'O render deste formato saiu. Confira quando o lote terminar.',
                    'Renderizando': 'O Vapt está renderizando este formato.',
                    'Na fila': 'Espera a vez dele no render.'}
MUDOU_UM = ('O formato 300x600 mudou depois da sua confirmação e ficou sem render. Os outros ficaram renderizados. '
            'Peça o render de novo.')
MUDARAM_COM_OUTROS = ('Os formatos 300x600 e 1920x1080 mudaram depois da sua confirmação e ficaram sem render. Os '
                      'outros ficaram renderizados. Peça o render de novo.')
MUDARAM_TODOS = ('Os formatos 1080x1920, 300x600 e 1920x1080 mudaram depois da sua confirmação. Nenhum foi '
                 'renderizado. Peça o render de novo.')
NOMES_MAQUETE = {'f1080x1920': '1080x1920', 'f300x600': '300x600', 'f1920x1080': '1920x1080'}

ANTES_PX = 170  # numero-neutro: a figura final de antes (148 px de caixa) com folga; a de agora passa bem disso
GRANDE_PX = 200  # numero-neutro: "bem maior" que a de antes, nos jobs medidos
JANELA_LARGA_PX = 1100  # numero-neutro: a janela de aprovar de 1180 px, menos a folga, contra os 760 de antes
CONTRASTE_MINIMO = 4.5  # numero-neutro: WCAG AA, texto normal
JANELAS = [(1280, 720), (1440, 900)]
PERTO, MESMA, GIRO = 'perto', 'mesma', 'giro'
NOMES = {PERTO: '400x240', MESMA: '640x320', GIRO: '320x640'}
MEDIDAS = {PERTO: (400, 240), MESMA: (640, 320)}  # numero-neutro: as medidas dos formatos de apoio.aprovar


# ------------------------------------------------------------------ o que a pagina mede
JS_FINAIS = '''() => Array.from(document.querySelectorAll('#confirmacao .final')).map(f => {
  const c = f.querySelector('.final-caixa').getBoundingClientRect(); const i = f.querySelector('img');
  const r = i.getBoundingClientRect();
  return {nome: f.querySelector('.final-nome').textContent, caixa: [c.width, c.height, c.top],
          imagem: [r.width, r.height], natural: [i.naturalWidth, i.naturalHeight]}; })'''
JS_FINAIS_PRONTOS = '''n => { const is = Array.from(document.querySelectorAll('#confirmacao .final img'));
  return is.length === n && is.every(i => i.complete && i.naturalWidth > 0) ? "1" : ""; }'''
JS_JANELA = '''() => { const d = document.getElementById('confirmacao'); const r = d.getBoundingClientRect();
  const dica = d.querySelector('.finais-dica');
  return {aberta: d.open, largura: r.width, cabe: r.top >= 0 && r.bottom <= innerHeight,
          dica: dica ? dica.textContent : null}; }'''
JS_VISOR = '''() => { const d = document.getElementById('visor'); const i = document.querySelector('#visor-area img');
  const r = i ? i.getBoundingClientRect() : null; const b = document.getElementById('visor-escala');
  return {aberto: d.open, titulo: document.getElementById('visor-titulo').textContent,
          nota: document.getElementById('visor-nota').textContent, botao: b.textContent,
          apertado: b.getAttribute('aria-pressed'), desligado: b.disabled,
          vivo: document.getElementById('visor-nota').getAttribute('role'), imagem: r ? [r.width, r.height] : null,
          natural: i ? [i.naturalWidth, i.naturalHeight] : null,
          foco: document.activeElement ? document.activeElement.id : null}; }'''
JS_VISOR_FECHADO = '''() => [document.getElementById("visor").open,
  document.getElementById("confirmacao").open, document.activeElement.classList.contains("final-caixa")]'''
JS_VISOR_PRONTO = '''() => { const i = document.querySelector('#visor-area img');
  return document.getElementById('visor').open && i && i.complete && i.naturalWidth > 0 &&
    document.getElementById('visor-nota').textContent ? "1" : ""; }'''
JS_LINHAS = r'''() => Array.from(document.querySelectorAll('#lista-formatos .linha-formato')).map(l => {
  const c = l.querySelector('.linha-marcas .chip'); const m = l.querySelector('.linha-marca');
  const r = m.getBoundingClientRect(); const a = l.querySelector('.linha-abrir').getBoundingClientRect();
  const selo = l.querySelector('.conta-mudancas');
  return {id: l.dataset.formato, chip: c.textContent, classe: c.className, title: c.title,
          motivo: l.querySelector('.linha-motivo').textContent,
          leitor: Array.from(l.querySelectorAll('.visualmente-oculto')).map(n => n.textContent),
          fundo: getComputedStyle(c).backgroundColor, cor: getComputedStyle(c).color,
          sombra: getComputedStyle(c).boxShadow, pisca: getComputedStyle(c, '::before').animationName,
          selo: selo ? selo.textContent : null,
          caixa: {visivel: getComputedStyle(m).visibility, desligada: m.disabled, marcada: m.checked,
                  medida: [r.left, r.width, r.height]}, abrir: a.left}; })'''
JS_COR = '''v => { const n = document.createElement("span"); n.style.color = "var(" + v + ")";
  document.body.appendChild(n); const c = getComputedStyle(n).color; n.remove(); return c; }'''
JS_FUNDO = '''v => { const n = document.createElement("span"); n.style.backgroundColor = "var(" + v + ")";
  document.body.appendChild(n); const c = getComputedStyle(n).backgroundColor; n.remove(); return c; }'''
JS_PAINEL = '''() => { const v = id => { const n = document.getElementById(id);
    return n.hidden ? null : n.textContent; };
  return {motivo: v('painel-motivo'), fim: v('painel-fim'), mensagem: v('painel-mensagem'), salvo: v('salvo')}; }'''
JS_ABRIR = '''f => document.querySelector(
  '#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-abrir').click()'''
JS_QUADRO_PRONTO = ('() => { const q = document.querySelector("#formato-detalhe .ad-quadro"); '
                    'return q && q.dataset.pronto ? "1" : ""; }')
JS_LEGENDA = '''() => { const q = document.querySelector('#formato-detalhe .ad-quadro');
  return {legenda: document.querySelector('#formato-detalhe .ad-origem').textContent,
          largura: q.getBoundingClientRect().width}; }'''
JS_CONTRASTE = r'''id => {
  const rgb = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (m) return m[1].split(',').map(x => parseFloat(x));
    const k = c.match(/color\(srgb ([^)]+)\)/); if (!k) return null;
    const p = k[1].replace('/', ' ').split(/\s+/).filter(Boolean).map(parseFloat);
    return [p[0] * 255, p[1] * 255, p[2] * 255].concat(p.length > 3 ? [p[3]] : []); };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 :
    Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  // o fundo com a transparencia composta sobre o dos pais
  const fundo = n => { while (n) { const b = rgb(getComputedStyle(n).backgroundColor);
    if (b && (b.length < 4 || b[3] > 0.99)) return b;
    if (b && b[3] > 0) { const atras = fundo(n.parentElement) || [255, 255, 255];
      return b.slice(0, 3).map((x, i) => x * b[3] + atras[i] * (1 - b[3])); }
    n = n.parentElement; } return [255, 255, 255]; };
  const n = document.getElementById(id);
  const a = lum(rgb(getComputedStyle(n).color)), b = lum(fundo(n));
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); }'''


@pytest.fixture
def copia(renderizado, tmp_path):
    """Uma copia do job renderizado por teste: o preparo do aprovar grava as previas da entrega."""
    return ajob.copiar_job(renderizado, tmp_path)


@contextlib.contextmanager
def _pagina(job, janela, *, passo='formatos', tema=None, rotas=(), movimento='reduce'):
    """O servidor da tela no modo de teste e a pagina; os erros de script da pagina fazem o teste falhar."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    navegador.apontar_playwright()
    erros = []
    srv = asrv.servidor_tela(job, te.montar(job))
    try:
        with sync_playwright() as pw:
            nav = apag.lancar(pw)
            try:
                p = apag.Pagina.abrir(nav, srv, janela=janela, passo=None, tema=tema, rotas=list(rotas),
                                      movimento=movimento)
                p.pg.on('pageerror', lambda e: erros.append(str(e)))
                if passo:
                    p.passo(passo)
                yield p
            finally:
                nav.close()
    finally:
        srv.parar()
    assert not erros, erros


def _abrir_formato(pg, fid):
    pg.evaluate(JS_ABRIR, fid)
    apag.esperar(pg, JS_QUADRO_PRONTO)
    apag.quadros(pg, 3)


def _marcar(pg, fid):
    pg.evaluate('''f => document.querySelector('#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-marca')
      .click()''', fid)


def _esperar_janela(pg, n):
    apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""',
                 teto_s=120)  # numero-neutro: teto do preparo
    apag.esperar_ate(lambda: pg.evaluate(JS_FINAIS_PRONTOS, n) == '1', teto_s=60)  # numero-neutro: teto do teste
    apag.quadros(pg, 3)


def _cancelar_janela(pg):
    pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=nao]").click()')
    apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "cancelado" ? "1" : ""')


def _rota_estado(mexer):
    """A rota do estado com o conteudo mexido como o servidor o mandaria (mexer(dados) muda o dicionario)."""
    def tratar(route):
        r = route.fetch()
        dados = json.loads(r.text())
        mexer(dados)
        route.fulfill(response=r, body=json.dumps(dados).encode('utf-8'))
    return ('**/api/estado', tratar)


def _json(route, dados, status=200):  # numero-neutro: codigo HTTP
    route.fulfill(status=status, content_type='application/json', body=json.dumps(dados).encode('utf-8'))


def _vista(ident, situacao, formatos, *, feitos=(), formato=None, texto='', motivo=None, resposta=None):
    """A vista de uma tarefa de render como tarefas.Tarefa.vista a monta."""
    rodando = situacao == 'rodando'
    return {'id': ident, 'nome': 'render', 'situacao': situacao, 'etapa': 'texto' if rodando else None,
            'etapa_texto': tt.ETAPAS['texto'] if rodando else None, 'formato': formato, 'formatos': list(formatos),
            'feitos': list(feitos), 'faltam': [f for f in formatos if f not in feitos], 'decorrido_s': 1.0,
            'texto': texto or tt.TEXTOS_POR_TAREFA['render'][situacao], 'motivo': motivo, 'resposta': resposta}


def _aprovado(f):
    f.update(situacao=te.SITUACAO_APROVADO, rotulo=te.ROTULOS_DA_SITUACAO[te.SITUACAO_APROVADO],
             motivo=te.MOTIVOS_DO_PAINEL[te.SITUACAO_APROVADO], pode_aprovar=False, pede_render=False)


def _por_cento(parte, todo):
    """A porcentagem como o Math.round da pagina (a metade sobe)."""
    return math.floor(100 * parte / todo + 0.5)  # numero-neutro: porcentagem e meio


def _formatos(dados):
    return {f['id']: f for f in dados['painel']['formatos']}


# ------------------------------------------------------------------ R3 e R6, no servidor
def test_frase_do_formato_renderizado():
    """R3: a frase do servidor para o formato com o render em dia."""
    assert te.MOTIVOS_DO_PAINEL['renderizado'] == MOTIVO_RENDERIZADO


@pytest.mark.parametrize('resposta,texto', [
    ({'feitos': ['f1080x1920', 'f1920x1080'], 'mudaram': ['f300x600'], 'pararam': {}}, MUDOU_UM),
    ({'feitos': ['f1080x1920'], 'mudaram': ['f300x600', 'f1920x1080'], 'pararam': {}}, MUDARAM_COM_OUTROS),
    ({'feitos': [], 'mudaram': ['f1080x1920', 'f300x600', 'f1920x1080'], 'pararam': {}}, MUDARAM_TODOS),
], ids=['um', 'varios-com-outros', 'todos'])
def test_tres_frases_do_formato_que_mudou_com_os_nomes(resposta, texto):
    """R6: as tres frases da maquete, palavra por palavra, com os nomes que a tela mostra; sem "Formatos:"."""
    r = dict(resposta, tempos_s={f: 1.0 for f in resposta['feitos']},
             nomes={f: NOMES_MAQUETE[f] for f in resposta['mudaram']})
    assert tt.texto_do_motivo('contrato_mudou', r) == texto
    t = tt.Tarefa('render', resposta['feitos'] + resposta['mudaram'])
    t.situacao, t.motivo, t.resposta = 'parou', 'contrato_mudou', r
    assert t.vista()['texto'] == texto and 'Formatos:' not in texto and 'Formato:' not in texto
    # um formato so, sem nenhum outro renderizado: a frase dos outros sai
    so = dict(r, feitos=[], tempos_s={}, mudaram=['f300x600'])
    assert tt.texto_do_motivo('contrato_mudou', so) == ('O formato 300x600 mudou depois da sua confirmação e ficou '
                                                       'sem render. Peça o render de novo.')


@pytest.fixture
def job(modelo_ato_render, tmp_path):
    return ajob.copiar_job(modelo_ato_render, tmp_path)


@pytest.fixture
def srv(srv_imagens):
    return srv_imagens


def _mudar(monkeypatch, mudam):
    """O contrato dos formatos em mudam muda depois da confirmacao do DA (como em test_tela_ato_render)."""
    original = execucao.montar_contrato

    def mudar(pasta, formato='origem', funcoes=None):
        contrato, bloqueios, confirmar = original(pasta, formato, funcoes)
        if formato in mudam and contrato is not None:
            contrato = dict(contrato, fora_da_peca=list(contrato['fora_da_peca']) + ['mudou-depois'])
        return contrato, bloqueios, confirmar
    monkeypatch.setattr(execucao, 'montar_contrato', mudar)


@aren.RENDER
@pytest.mark.parametrize('pedidos,mudam,texto', [
    (['mesma', 'perto'], ['mesma'], 'O formato 640x320 mudou depois da sua confirmação e ficou sem render. Os outros '
                                    'ficaram renderizados. Peça o render de novo.'),
    (['mesma', 'perto', 'largo'], ['mesma', 'largo'], 'Os formatos 640x320 e 2048x720 mudaram depois da sua '
                                                      'confirmação e ficaram sem render. Os outros ficaram '
                                                      'renderizados. Peça o render de novo.'),
    (['mesma', 'perto'], ['mesma', 'perto'], 'Os formatos 640x320 e 400x240 mudaram depois da sua confirmação. '
                                             'Nenhum foi renderizado. Peça o render de novo.'),
], ids=['um', 'varios-com-outros', 'todos'])
def test_render_que_parou_manda_os_nomes_e_a_frase(srv, job, monkeypatch, pedidos, mudam, texto):
    """R6: o ato de render de verdade. A resposta leva o nome de cada formato que mudou, e a frase vem pronta."""
    biscoito = asrv.entrar(srv)
    _c, v = aren.pedir(srv, biscoito, pedidos)
    _mudar(monkeypatch, mudam)
    _codigo, fim = aren.confirmar(srv, biscoito, v['resposta']['pedido'])
    assert fim['situacao'] == 'parou' and fim['motivo'] == 'contrato_mudou', fim
    assert fim['resposta']['mudaram'] == mudam
    assert {f: fim['resposta']['nomes'][f] for f in mudam} == {f: n for f, n in
                                                              {'mesma': '640x320', 'perto': '400x240',
                                                               'largo': '2048x720'}.items() if f in mudam}
    assert fim['texto'] == texto


# ------------------------------------------------------------------ R1: a janela de aprovar
@SO_WINDOWS
@pytest.mark.parametrize('janela', JANELAS, ids=['1280x720', '1440x900'])
def test_janela_de_aprovar_mostra_o_arquivo_final_grande(copia, janela):
    """R1: um formato ocupa a janela, e varios ficam lado a lado; a figura final passa bem dos 170 px de antes."""
    with _pagina(copia, janela) as p:
        pg = p.pg
        _abrir_formato(pg, PERTO)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        _esperar_janela(pg, 1)
        j = pg.evaluate(JS_JANELA)
        assert j['aberta'] and j['cabe'] and j['largura'] >= JANELA_LARGA_PX and j['dica'] == DICA_FINAL, j
        um = pg.evaluate(JS_FINAIS)
        assert [x['nome'] for x in um] == [NOMES[PERTO]], um
        caixa, imagem = um[0]['caixa'], um[0]['imagem']
        assert caixa[0] >= JANELA_LARGA_PX - 100 and caixa[1] > GRANDE_PX, um  # numero-neutro: o respiro da janela
        assert min(imagem) > GRANDE_PX > ANTES_PX, um
        _cancelar_janela(pg)
        # varios: os marcados pelo Aprovar
        for fid in (PERTO, MESMA):
            _marcar(pg, fid)
        pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
        _esperar_janela(pg, 2)  # numero-neutro: os dois marcados
        j = pg.evaluate(JS_JANELA)
        assert j['cabe'] and j['largura'] >= JANELA_LARGA_PX and j['dica'] == DICA_FINAL, j
        dois = pg.evaluate(JS_FINAIS)
        assert [x['nome'] for x in dois] == [NOMES[PERTO], NOMES[MESMA]], dois
        # lado a lado, na mesma altura, cada um bem maior que antes
        assert dois[0]['caixa'][2] == dois[1]['caixa'][2], dois
        assert all(x['caixa'][1] > GRANDE_PX and x['imagem'][1] > GRANDE_PX and x['imagem'][0] > ANTES_PX
                   for x in dois), dois
        _cancelar_janela(pg)


@SO_WINDOWS
def test_visor_abre_em_tamanho_real_cabe_na_janela_e_devolve_o_foco(copia):
    """R1: o arquivo final abre no visor em tamanho real; "Caber na janela" diz a escala; Esc e Voltar fecham so o
    visor, a janela de aprovar segue aberta e o foco volta ao arquivo."""
    with _pagina(copia, (1440, 900)) as p:
        pg = p.pg
        _abrir_formato(pg, MESMA)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        _esperar_janela(pg, 1)
        # pelo teclado: o arquivo e um botao
        pg.focus('#confirmacao .final-caixa')
        pg.keyboard.press('Enter')
        apag.esperar(pg, JS_VISOR_PRONTO)
        apag.quadros(pg, 3)
        v = pg.evaluate(JS_VISOR)
        w, h = MEDIDAS[MESMA]
        assert v['titulo'].startswith('640x320, arquivo final, ') and v['foco'] == 'visor-titulo', v
        assert v['imagem'] == [w, h] and v['natural'] == [w, h], v
        assert v['nota'] == NOTA_REAL.format(w, h) and v['botao'] == CABER and v['apertado'] is None, v
        # o botao troca o nome e nao diz "pressionado"; a nota da escala e lida quando muda
        assert v['vivo'] == 'status', v
        # numa janela estreita, a peca inteira cabe e a escala e a da imagem
        apag.redimensionar(pg, 560, 520)  # numero-neutro: menor que a peca de 640 px
        pg.click('#visor-escala')
        apag.quadros(pg, 4)
        v = pg.evaluate(JS_VISOR)
        k = NOTA_CABER.match(v['nota'])
        assert k and int(k.group(1)) == _por_cento(v['imagem'][0], w) < 100, v  # numero-neutro: porcentagem
        assert v['botao'] == REAL and v['apertado'] is None, v
        pg.click('#visor-escala')
        apag.quadros(pg, 3)
        assert pg.evaluate(JS_VISOR)['imagem'] == [w, h]
        apag.redimensionar(pg, 1440, 900)
        # Esc fecha so o visor, e o foco volta ao arquivo
        pg.keyboard.press('Escape')
        apag.quadros(pg, 3)
        estado = pg.evaluate(JS_VISOR_FECHADO)
        assert estado == [False, True, True], estado
        # Voltar faz o mesmo
        pg.click('#confirmacao .final-caixa')
        apag.esperar(pg, JS_VISOR_PRONTO)
        pg.click('#visor-voltar')
        apag.quadros(pg, 3)
        estado = pg.evaluate(JS_VISOR_FECHADO)
        assert estado == [False, True, True], estado
        _cancelar_janela(pg)


# ------------------------------------------------------------------ R2: a legenda do render
@SO_WINDOWS
def test_legenda_do_render_diz_a_escala_e_o_clique_abre_o_visor(copia):
    with _pagina(copia, (1440, 900)) as p:
        pg = p.pg
        _abrir_formato(pg, MESMA)
        escalas = []
        for janela in ((1440, 900), (1280, 720)):
            apag.redimensionar(pg, *janela)
            apag.quadros(pg, 3)
            x = pg.evaluate(JS_LEGENDA)
            k = LEGENDA.match(x['legenda'])
            assert k and int(k.group(1)) == _por_cento(x['largura'], MEDIDAS[MESMA][0]), x  # numero-neutro: %
            escalas.append(int(k.group(1)))
        assert escalas[0] != escalas[1], escalas
        pg.focus('#formato-detalhe .ad-quadro')
        pg.keyboard.press('Enter')
        apag.esperar(pg, JS_VISOR_PRONTO)
        v = pg.evaluate(JS_VISOR)
        assert v['titulo'] == '640x320, último render' and v['natural'] == list(MEDIDAS[MESMA]), v
        assert v['imagem'] == list(MEDIDAS[MESMA]), v
        pg.keyboard.press('Escape')
        apag.quadros(pg, 3)
        assert pg.evaluate('''() => [document.getElementById("visor").open,
          document.activeElement.classList.contains("ad-quadro")]''') == [False, True]


# ------------------------------------------------------------------ R3 e R4: o motivo, a nota e o botao do detalhe
@SO_WINDOWS
def test_nota_do_aprovar_e_o_botao_do_formato_aberto(copia):
    with _pagina(copia, (1440, 900)) as p:
        pg = p.pg
        corpos = []
        pg.on('request', lambda r: corpos.append(json.loads(r.post_data)) if r.url.endswith('/api/ato/pedir') else None)
        _abrir_formato(pg, PERTO)
        assert pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-motivo").textContent') == \
            MOTIVO_RENDERIZADO
        assert all(x['motivo'] == MOTIVO_RENDERIZADO for x in pg.evaluate(JS_LINHAS) if x['id'] != GIRO)
        assert pg.evaluate(JS_PAINEL)['motivo'] == MARQUE
        b = pg.evaluate('''() => { const b = document.querySelector("#formato-detalhe .detalhe-aprovar");
          return b ? [b.textContent, b.classList.contains("botao-primario"), b.disabled] : null; }''')
        assert b == [APROVAR_ESTE, True, False], b
        # com um formato marcado, a nota sai; desmarcado, volta
        _marcar(pg, MESMA)
        assert pg.evaluate(JS_PAINEL)['motivo'] is None
        _marcar(pg, MESMA)
        assert pg.evaluate(JS_PAINEL)['motivo'] == MARQUE
        # o botao do detalhe aprova so o formato aberto, mesmo com outro marcado
        _marcar(pg, MESMA)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        _esperar_janela(pg, 1)
        assert apag.textos(pg, '#confirmacao-extra .final-nome') == [NOMES[PERTO]]
        assert corpos == [{'ato': 'aprovar', 'dados': {'formatos': [PERTO]}}], corpos
        _cancelar_janela(pg)


# ------------------------------------------------------------------ R5: as linhas durante o render
@SO_WINDOWS
@pytest.mark.parametrize('movimento,pisca', [('no-preference', 'piscar'), ('reduce', 'none')],
                         ids=['com-movimento', 'movimento-reduzido'])
def test_linhas_acompanham_o_render(renderizado, movimento, pisca):
    lote = [PERTO, MESMA, GIRO]
    rodando = _vista('t-r5', 'rodando', lote, feitos=[PERTO], formato=MESMA)

    def mexer(dados):
        dados['tarefa'] = rodando

    rotas = [_rota_estado(mexer), ('**/api/tarefa/t-r5', lambda r: _json(r, rodando))]
    with _pagina(renderizado, (1440, 900), rotas=rotas, movimento=movimento) as p:
        pg = p.pg
        apag.esperar(pg, '() => document.querySelector("#lista-formatos .chip-rodando") ? "1" : ""')
        linhas = {x['id']: x for x in pg.evaluate(JS_LINHAS)}
        esperado = {PERTO: ('Renderizado', 'chip-renderizado'), MESMA: ('Renderizando', 'chip-rodando'),
                    GIRO: ('Na fila', 'chip-fila')}
        for fid, (rotulo, classe) in esperado.items():
            x = linhas[fid]
            assert x['chip'] == rotulo and classe in x['classe'].split(), x
            assert x['motivo'] == LINHAS_DO_RENDER[rotulo] and x['title'] == '' and x['leitor'] == [], x
        # "Renderizando" com contorno e o ponto que pisca (parado com o movimento reduzido); "Na fila" em cinza
        assert 'inset' in linhas[MESMA]['sombra'] and linhas[MESMA]['pisca'] == pisca, linhas[MESMA]
        assert linhas[GIRO]['fundo'] == pg.evaluate(JS_FUNDO, '--chip'), linhas[GIRO]
        assert linhas[GIRO]['cor'] == pg.evaluate(JS_COR, '--text2-sobre-chip'), linhas[GIRO]
        assert linhas[PERTO]['pisca'] == 'none' and linhas[GIRO]['pisca'] == 'none'
        # o detalhe aberto acompanha a linha dele
        aberto = pg.evaluate('() => document.getElementById("formato-detalhe").dataset.formato')
        rotulo = esperado[aberto][0]
        assert pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-formato-topo .chip").textContent') \
            == rotulo
        assert pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-motivo").textContent') == \
            LINHAS_DO_RENDER[rotulo]


# ------------------------------------------------------------------ R6: a pagina mostra a frase como vem
@SO_WINDOWS
@pytest.mark.parametrize('feitos,mudaram', [([PERTO, GIRO], [MESMA]), ([PERTO], [MESMA, GIRO]),
                                            ([], [PERTO, MESMA, GIRO])],
                         ids=['um', 'varios-com-outros', 'todos'])
def test_pagina_mostra_a_frase_do_servidor_sem_formatos_no_fim(renderizado, feitos, mudaram):
    resposta = {'feitos': feitos, 'mudaram': mudaram, 'pararam': {}, 'tempos_s': {f: 1.0 for f in feitos},
                'nomes': {f: NOMES[f] for f in mudaram}}
    texto = tt.texto_do_motivo('contrato_mudou', resposta)
    fim = _vista('t-r6', 'parou', feitos + mudaram, feitos=feitos, texto=texto, motivo='contrato_mudou',
                 resposta=resposta)
    rotas = [('**/api/ato/pedir', lambda r: _json(r, {'tarefa': 't-r6'}, 202)),  # numero-neutro: codigo HTTP
             ('**/api/tarefa/t-r6', lambda r: _json(r, fim))]
    with _pagina(renderizado, (1440, 900), rotas=rotas) as p:
        pg = p.pg
        _abrir_formato(pg, PERTO)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "parou" ? "1" : ""')
        msg = pg.evaluate(JS_PAINEL)['mensagem']
        assert msg == texto and 'Formatos:' not in msg and 'Formato:' not in msg, msg
        assert all(NOMES[f] in msg for f in mudaram), msg


# ------------------------------------------------------------------ R7: o fim com tudo aprovado
@SO_WINDOWS
@pytest.mark.parametrize('todos', [True, False], ids=['todos-aprovados', 'um-ainda-por-aprovar'])
def test_fechamento_com_todos_aprovados(renderizado, todos):
    lote = [PERTO, MESMA, GIRO]
    fase = {'fim': False}

    def mexer(dados):
        dados['briefing'] = dict(dados.get('briefing') or {}, salvo=True)
        if not fase['fim']:
            dados['tarefa'] = _vista('t-r7', 'rodando', lote, formato=PERTO)
            return
        dados['tarefa'] = None
        for fid, f in _formatos(dados).items():
            if todos or fid != GIRO:
                _aprovado(f)

    def tarefa(route):
        fase['fim'] = True
        _json(route, _vista('t-r7', 'feita', lote, feitos=lote))

    rotas = [_rota_estado(mexer), ('**/api/tarefa/t-r7', tarefa)]
    for tema in ('light', 'dark'):
        fase['fim'] = False
        with _pagina(renderizado, (1440, 900), rotas=rotas, tema=tema) as p:
            pg = p.pg
            apag.esperar(pg, '() => document.getElementById("tarefa-painel").hidden && '
                             'document.querySelectorAll("#lista-formatos .chip-aprovado").length >= 2 ? "1" : ""')
            apag.quadros(pg, 3)
            v = pg.evaluate(JS_PAINEL)
            if todos:
                assert v == {'motivo': None, 'fim': FIM, 'mensagem': None, 'salvo': RODAPE_FIM}, v
                assert pg.evaluate('() => getComputedStyle(document.getElementById("painel-fim")).backgroundColor') == \
                    pg.evaluate(JS_FUNDO, '--ok-bg')
                assert pg.evaluate(JS_CONTRASTE, 'painel-fim') >= CONTRASTE_MINIMO, tema
            else:
                assert v['fim'] is None and v['mensagem'] == RENDER_TERMINOU and v['motivo'] == MARQUE, v
                assert v['salvo'].startswith('O briefing está salvo.'), v


# ------------------------------------------------------------------ R8 e R10: o selo e a caixa de marcar
@SO_WINDOWS
def test_selo_de_mudanca_so_quando_importa(renderizado):
    entrou = {'tipo': 'formato_novo', 'elemento': None, 'frase': 'O formato entrou no job.'}
    regra = {'tipo': 'entrada', 'elemento': None, 'frase': 'A regra do tamanho mudou.'}

    def mexer(dados):
        fs = _formatos(dados)
        for fid, itens in ((PERTO, [entrou]), (MESMA, [regra]), (GIRO, [entrou, regra])):
            fs[fid]['mudou'] = {'versao': 2, 'quando': None, 'quando_texto': None, 'itens': itens}  # numero-neutro

    with _pagina(renderizado, (1440, 900), rotas=[_rota_estado(mexer)]) as p:
        pg = p.pg
        selos = {x['id']: x['selo'] for x in pg.evaluate(JS_LINHAS)}
        assert selos == {PERTO: None, MESMA: '1 mudança', GIRO: '2 mudanças'}, selos
        # o detalhe segue com o item
        _abrir_formato(pg, PERTO)
        assert apag.textos(pg, '#formato-detalhe .mudou-item') == ['O formato entrou no job.']


@SO_WINDOWS
def test_caixa_que_nao_se_marca_fica_invisivel_e_guarda_o_lugar(renderizado):
    def mexer(dados):
        _aprovado(_formatos(dados)[GIRO])

    presos = []
    rotas = [_rota_estado(mexer), ('**/api/ato/pedir', lambda r: presos.append(r))]
    with _pagina(renderizado, (1440, 900), rotas=rotas) as p:
        pg = p.pg
        linhas = {x['id']: x for x in pg.evaluate(JS_LINHAS)}
        assert linhas[GIRO]['caixa']['visivel'] == 'hidden' and linhas[GIRO]['caixa']['desligada'], linhas[GIRO]
        assert all(linhas[f]['caixa']['visivel'] == 'visible' for f in (PERTO, MESMA)), linhas
        # a coluna guarda o lugar: a caixa invisivel tem a medida das outras, e os nomes comecam no mesmo x
        assert len({tuple(x['caixa']['medida']) for x in linhas.values()}) == 1, linhas
        assert len({x['abrir'] for x in linhas.values()}) == 1, linhas
        # a caixa marcada e desligada durante um trabalho fica a vista; a vazia some
        _marcar(pg, PERTO)
        pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
        # o pedido fica preso na rota: o painel espera o trabalho, com as caixas desligadas
        apag.esperar(pg, '''() => document.querySelector('#lista-formatos .linha-formato[data-formato="perto"]'
          + ' .linha-marca').disabled ? "1" : ""''')
        apag.quadros(pg, 3)
        linhas = {x['id']: x for x in pg.evaluate(JS_LINHAS)}
        assert linhas[PERTO]['caixa'] == dict(linhas[PERTO]['caixa'], visivel='visible', desligada=True,
                                              marcada=True), linhas[PERTO]
        assert linhas[MESMA]['caixa']['visivel'] == 'hidden' and linhas[MESMA]['caixa']['desligada'], linhas[MESMA]
        assert len(presos) == 1, presos
        presos[0].abort()


# ------------------------------------------------------------------ correcoes da revisao da 0.37.0
PODE_APROVAR = 'Pode aprovar'
ERRO_TAREFA = 'A tela perdeu o andamento do trabalho. Confira os formatos de novo.'
JS_MARCADO = '''f => document.querySelector('#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-marca')
  .checked'''
JS_DETALHE_AGORA = '''f => {
  document.querySelector('#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-abrir').click();
  const a = document.getElementById('formato-detalhe');
  return {formato: a.dataset.formato, chip: a.querySelector('.detalhe-formato-topo .chip').textContent,
          motivo: a.querySelector('.detalhe-motivo').textContent,
          leitor: Array.from(a.querySelectorAll('.detalhe-formato-topo .visualmente-oculto')).map(n => n.textContent)};
}'''
JS_VISOR_NO_TOPO = '''() => { const r = document.getElementById('visor-area').getBoundingClientRect();
  const n = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  return [!!(n && n.closest('#visor')), document.activeElement.id]; }'''


@SO_WINDOWS
def test_aprovar_este_formato_guarda_as_marcas_dos_outros(copia):
    """js1: o aprovar pelo botao do detalhe tira so a marca do formato aprovado; a dos outros fica."""
    with _pagina(copia, (1440, 900)) as p:
        pg = p.pg
        _marcar(pg, PERTO)
        _marcar(pg, MESMA)
        _abrir_formato(pg, PERTO)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        _esperar_janela(pg, 1)
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""',
                     teto_s=300)  # numero-neutro: teto da aprovacao
        apag.quadros(pg, 3)
        assert pg.evaluate(JS_MARCADO, MESMA) is True
        assert pg.evaluate(JS_MARCADO, PERTO) is False
        rotulo = pg.evaluate('() => document.getElementById("aprovar-marcados").getAttribute("aria-label")')
        assert rotulo == 'Aprovar, 1 formato marcado', rotulo


@SO_WINDOWS
def test_fim_espera_o_briefing_salvo(renderizado):
    """js2: com todos aprovados e uma mudanca da tela sem "Salvar e seguir", a faixa do fim nao diz que o trabalho
    terminou."""
    def mexer(dados):
        dados['briefing'] = dict(dados.get('briefing') or {}, salvo=False)
        dados['tarefa'] = None
        for f in _formatos(dados).values():
            _aprovado(f)

    with _pagina(renderizado, (1440, 900), rotas=[_rota_estado(mexer)]) as p:
        pg = p.pg
        apag.esperar(pg, '() => document.querySelectorAll("#lista-formatos .chip-aprovado").length === 3 ? "1" : ""')
        apag.quadros(pg, 3)
        v = pg.evaluate(JS_PAINEL)
        assert v['fim'] is None, v
        assert v['salvo'] != RODAPE_FIM, v


@SO_WINDOWS
def test_visor_aberto_no_preparo_vai_para_cima_da_janela_de_aprovar(copia):
    """js3: o visor aberto durante o preparo do aprovar; a janela de aprovar abre por cima. O clique no arquivo final
    traz o visor para cima dela, com o foco no titulo e um so ouvinte em cada botao."""
    with _pagina(copia, (1440, 900)) as p:
        pg = p.pg
        _abrir_formato(pg, MESMA)
        pg.evaluate('''() => { document.querySelector("#formato-detalhe .detalhe-aprovar").click();
          document.querySelector("#formato-detalhe .ad-quadro").click(); }''')
        _esperar_janela(pg, 1)
        assert pg.evaluate('() => document.getElementById("visor").open') is True
        pg.click('#confirmacao .final-caixa')
        apag.esperar(pg, JS_VISOR_PRONTO)
        apag.quadros(pg, 3)
        assert pg.evaluate(JS_VISOR)['titulo'].startswith('640x320, arquivo final'), pg.evaluate(JS_VISOR)
        assert pg.evaluate(JS_VISOR_NO_TOPO) == [True, 'visor-titulo']
        apag.redimensionar(pg, 560, 520)  # numero-neutro: menor que a peca de 640 px
        pg.click('#visor-escala')
        apag.quadros(pg, 4)
        assert pg.evaluate(JS_VISOR)['botao'] == REAL
        apag.redimensionar(pg, 1440, 900)
        pg.keyboard.press('Escape')
        apag.quadros(pg, 3)
        assert pg.evaluate(JS_VISOR_FECHADO) == [False, True, True]
        _cancelar_janela(pg)


@SO_WINDOWS
def test_linha_que_o_render_ja_passou_volta_ao_motivo_do_servidor(renderizado):
    """js4: o formato que o render passou sem renderizar (mudou, parou ou ficou sem arte) nao diz "Na fila" nem fica
    em "Renderizando"; a linha volta ao chip e ao motivo do servidor."""
    lote = [PERTO, MESMA, GIRO]
    vistas = [_vista('t-js4', 'rodando', lote, formato=PERTO), _vista('t-js4', 'rodando', lote, formato=MESMA)]
    lidas = []

    def mexer(dados):
        dados['tarefa'] = vistas[0]

    def tarefa(route):
        lidas.append(1)
        _json(route, vistas[0] if len(lidas) == 1 else vistas[1])

    rotas = [_rota_estado(mexer), ('**/api/tarefa/t-js4', tarefa)]
    with _pagina(renderizado, (1440, 900), rotas=rotas) as p:
        pg = p.pg
        apag.esperar(pg, '''() => document.querySelector('#lista-formatos .linha-formato[data-formato="mesma"]'
          + ' .chip-rodando') ? "1" : ""''')
        linhas = {x['id']: x for x in pg.evaluate(JS_LINHAS)}
        x = linhas[PERTO]
        # o chip do servidor ("Renderizado", azul de quem pode ser aprovado) com o title e o texto do leitor de tela
        assert 'chip-pode' in x['classe'].split() and x['title'] == PODE_APROVAR and x['leitor'] == [PODE_APROVAR], x
        assert x['motivo'] == MOTIVO_RENDERIZADO, x
        assert linhas[GIRO]['chip'] == 'Na fila', linhas[GIRO]
        d = pg.evaluate(JS_DETALHE_AGORA, PERTO)
        assert d['leitor'] == [PODE_APROVAR] and d['motivo'] == MOTIVO_RENDERIZADO, d


@SO_WINDOWS
def test_detalhe_aberto_no_render_ja_nasce_com_a_linha_do_render(renderizado):
    """fidelidade1: o detalhe aberto durante o render ja nasce com o chip e a frase do render, sem esperar a proxima
    leitura da tarefa."""
    lote = [PERTO, MESMA, GIRO]
    rodando = _vista('t-f1', 'rodando', lote, feitos=[PERTO], formato=MESMA)

    def mexer(dados):
        dados['tarefa'] = rodando

    rotas = [_rota_estado(mexer), ('**/api/tarefa/t-f1', lambda r: _json(r, rodando))]
    with _pagina(renderizado, (1440, 900), rotas=rotas) as p:
        pg = p.pg
        apag.esperar(pg, '() => document.querySelector("#lista-formatos .chip-rodando") ? "1" : ""')
        for fid, rotulo in ((GIRO, 'Na fila'), (MESMA, 'Renderizando'), (PERTO, 'Renderizado')):
            d = pg.evaluate(JS_DETALHE_AGORA, fid)
            assert d == {'formato': fid, 'chip': rotulo, 'motivo': LINHAS_DO_RENDER[rotulo], 'leitor': []}, d


@SO_WINDOWS
def test_erro_no_andamento_do_render_devolve_as_linhas_do_servidor(copia):
    """js5: a leitura da tarefa que falha no meio do render; o painel volta ao estado do servidor, sem linha presa em
    "Renderizando" ou "Na fila"."""
    lote = [PERTO, MESMA, GIRO]
    preparo = {'id': 't-p5', 'nome': tt.TAREFA_PREPARO, 'situacao': 'feita', 'etapa': None, 'etapa_texto': None,
               'formato': None, 'formatos': [], 'feitos': [], 'faltam': [], 'decorrido_s': 1.0, 'texto': '',
               'motivo': None,
               'resposta': {'pedido': 'p5', 'titulo': 'Aprovar', 'texto': 'Aprovar o formato.', 'sim': 'Aprovar',
                            'nao': 'Cancelar', 'formatos': [{'id': PERTO, 'nome': NOMES[PERTO]}]}}
    lidas = []

    def tarefa(route):
        lidas.append(1)
        if len(lidas) == 1:
            _json(route, _vista('t-r5', 'rodando', lote, formato=MESMA))
        else:
            _json(route, {}, 500)  # numero-neutro: codigo HTTP

    rotas = [('**/api/ato/pedir', lambda r: _json(r, {'tarefa': 't-p5'}, 202)),  # numero-neutro: codigo HTTP
             ('**/api/tarefa/t-p5', lambda r: _json(r, preparo)),
             ('**/api/ato/confirmar', lambda r: _json(r, {'tarefa': 't-r5'}, 202)),  # numero-neutro: codigo HTTP
             ('**/api/tarefa/t-r5', tarefa),
             # o preparo e do teste, sem arquivo final: o pedido da imagem fica sem resposta (0.38.0, n 248 (7): o
             # arquivo final que nao abre desliga o Confirmar)
             ('**/final/**', lambda r: presos.append(r))]
    presos = []
    with _pagina(copia, (1440, 900), rotas=rotas) as p:
        pg = p.pg
        _abrir_formato(pg, PERTO)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "erro" ? "1" : ""')
        apag.esperar(pg, '''() => document.querySelector("#lista-formatos .chip-rodando, #lista-formatos .chip-fila")
          ? "" : "1"''', teto_s=10)  # numero-neutro: teto do teste
        assert pg.evaluate(JS_PAINEL)['mensagem'] == ERRO_TAREFA
        assert all(x['motivo'] not in LINHAS_DO_RENDER.values() for x in pg.evaluate(JS_LINHAS))


@SO_WINDOWS
def test_visor_novo_nao_leva_a_nota_da_peca_de_antes_e_a_falha_desliga_a_escala(copia):
    """js6: ao abrir, a nota e o botao da escala voltam ao comeco. A imagem que nao vem: 0.38.0 (n 248 (7)) diz qual
    imagem nao abriu, e o botao vira "Tentar de novo" (test_tela_sobras_f11 traz a imagem de volta)."""
    falhar = {'sim': False}

    def final(route):
        if falhar['sim']:
            route.abort()
        else:
            route.continue_()

    with _pagina(copia, (1440, 900), rotas=[('**/final/**', final)]) as p:
        pg = p.pg
        _marcar(pg, PERTO)
        _marcar(pg, MESMA)
        pg.evaluate('() => document.getElementById("aprovar-marcados").click()')
        _esperar_janela(pg, 2)
        apag.redimensionar(pg, 560, 520)  # numero-neutro: menor que a peca de 640 px
        pg.click('#confirmacao .final:nth-child(2) .final-caixa')
        apag.esperar(pg, JS_VISOR_PRONTO)
        pg.click('#visor-escala')
        apag.quadros(pg, 4)
        assert NOTA_CABER.match(pg.evaluate(JS_VISOR)['nota']), pg.evaluate(JS_VISOR)
        pg.keyboard.press('Escape')
        apag.quadros(pg, 3)
        # o outro arquivo: logo ao abrir, nada da peca de antes
        v = pg.evaluate('''() => { document.querySelector("#confirmacao .final:nth-child(1) .final-caixa").click();
          const b = document.getElementById("visor-escala");
          return [document.getElementById("visor-nota").textContent, b.textContent, b.disabled]; }''')
        assert v == ['', CABER, True], v
        apag.esperar(pg, JS_VISOR_PRONTO)
        v = pg.evaluate(JS_VISOR)
        assert v['nota'].startswith('Tamanho real,') and v['botao'] == CABER and v['desligado'] is False, v
        pg.keyboard.press('Escape')
        apag.quadros(pg, 3)
        # a imagem que nao vem: a nota diz qual imagem nao abriu, e o botao tenta de novo
        falhar['sim'] = True
        pg.click('#confirmacao .final:nth-child(2) .final-caixa')
        apag.esperar(pg, '() => document.getElementById("visor-escala").textContent', 'Tentar de novo',
                     teto_s=10)  # numero-neutro: teto
        v = pg.evaluate(JS_VISOR)
        assert v['aberto'] and v['nota'] == 'O arquivo final não abriu. Tente de novo.' and v['desligado'] is False, v
        pg.keyboard.press('Escape')
        apag.quadros(pg, 3)
        apag.redimensionar(pg, 1440, 900)
        _cancelar_janela(pg)


@SO_WINDOWS
def test_visor_devolve_o_foco_ao_quadro_novo_quando_o_detalhe_mudou(copia):
    """js9: o detalhe remontado com o visor aberto; ao fechar, o foco vai para o quadro novo do detalhe."""
    with _pagina(copia, (1440, 900)) as p:
        pg = p.pg
        _abrir_formato(pg, MESMA)
        pg.focus('#formato-detalhe .ad-quadro')
        pg.keyboard.press('Enter')
        apag.esperar(pg, JS_VISOR_PRONTO)
        # o detalhe refeito por baixo do visor (como no fim de um lote)
        pg.evaluate(JS_ABRIR, MESMA)
        apag.esperar(pg, JS_QUADRO_PRONTO)
        pg.keyboard.press('Escape')
        apag.quadros(pg, 3)
        assert pg.evaluate('''() => [document.getElementById("visor").open, document.activeElement.isConnected &&
          document.activeElement.classList.contains("ad-quadro") &&
          !!document.activeElement.closest("#formato-detalhe")]''') == [False, True]
