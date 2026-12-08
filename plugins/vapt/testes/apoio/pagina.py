# -*- coding: utf-8 -*-
"""A pagina da tela no Chromium sem janela: abrir, andar e esperar pelo sinal que a pagina publica."""
import contextlib
import fnmatch
import json
import os
import re
import time
import weakref
from pathlib import Path

from apoio import job as ajob
from apoio import leitura as alei
from sinteticos import kv_a_b as kv
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts


JS_PRONTO = '() => document.documentElement.dataset.pronto || ""'


def esperar(pg, expressao, valor='1', teto_s=60):
    """Espera a expressao devolver valor. O Chromium confere a cada quadro (wait_for_function), sem sono do teste;
    'erro' para logo, com o texto da pagina."""
    from playwright.sync_api import Error as ErroPw
    teste = '() => { const v = (%s)(); return (v === %s || v === "erro") ? {v: v} : null; }' % (
        expressao, json.dumps(valor))
    try:
        v = pg.wait_for_function(teste, timeout=teto_s * 1000).json_value()['v']
    except ErroPw:
        v = pg.evaluate(expressao)
    if v != valor:
        raise AssertionError('a pagina nao ficou pronta: %r %r' % (v, pg.evaluate('() => document.body.innerText')))


# o KV do passo desenhado (desenharPalco): o mundo ja tem a escala; o tela.js nao marca data-pronto nesses palcos
JS_KV_DESENHADO = ('() => { const m = document.querySelector("#%s .mundo"); '
                   'return m && m.style.transform.indexOf("scale(") === 0 ? "1" : ""; }')
# o sinal que cada passo publica depois do clique (tela.js, mostrarPasso); o lido e sincrono
SINAL_DO_PASSO = {
    'lido': None,
    'funcoes': (JS_KV_DESENHADO % 'palco-kv', '1'),
    'design': (JS_KV_DESENHADO % 'palco-ds', '1'),
    'pecas': ('() => document.getElementById("palco").dataset.pronto || ""', '1'),
    'formatos': ('() => document.documentElement.dataset.painel || ""', 'pronto'),
}
SALVO_E_PRONTO = 'html[data-rascunho="salvo"][data-previa="pronta"]'
QUADROS = 'n => new Promise(r => { let i = 0; const f = () => (++i >= n ? r(i) : requestAnimationFrame(f)); ' \
          'requestAnimationFrame(f); })'
# cada Pagina aberta, pela pg do Playwright: as funcoes soltas (rede_ociosa) acham os pedidos que ela ouve
_PAGINAS = weakref.WeakKeyDictionary()


def quadros(pg, n=2):
    """Barreira de n quadros de animacao: o que a pagina agendou para o proximo quadro (ResizeObserver, rAF) ja
    rodou."""
    return pg.evaluate(QUADROS, n)


def ate_que(pg, condicao, teto_s=30):
    """Condicao do Python que depende de um evento do Playwright (a rota presa, o pedido contado). O Playwright so
    entrega os eventos dentro de uma chamada: cada volta passa um quadro na pagina."""
    fim = time.monotonic() + teto_s
    while True:
        v = condicao()
        if v:
            return v
        if time.monotonic() > fim:
            raise AssertionError('a condicao nao chegou em %s s' % teto_s)
        quadros(pg, 1)


def rede_ociosa(pg, padrao='**/api/**', *, teto_s=30):
    """Espera nenhum pedido aberto no padrao, duas vezes seguidas com um quadro no meio: a resposta que pede outro
    pedido (o estado depois do rascunho, o rascunho depois da recusa) tem tempo de pedir."""
    p = _PAGINAS[pg]
    fim = time.monotonic() + teto_s
    vazias = 0
    while vazias < 2:
        quadros(pg, 1)
        if [u for u in p.em_voo if fnmatch.fnmatch(u, padrao)]:
            vazias = 0
            if time.monotonic() > fim:
                raise AssertionError('pedidos sem resposta: %r' % p.em_voo)
        else:
            vazias += 1


# um temporizador da pagina agendado agora, com mais que a espera do rascunho, so dispara depois da gravacao que a
# acao agendou (tela.js, mudouRascunho: setTimeout de tela.rascunho_espera_ms). A ordem e a dos temporizadores da
# pagina: a negativa ve tambem a gravacao que sai pela espera sem marcar "pendente" (a janela de um ato aberta, por
# exemplo, nao marca)
JS_DEPOIS_DE = 'ms => new Promise(r => setTimeout(r, ms))'


def espera_do_rascunho_ms(pg):
    """A espera do rascunho que o servidor da pagina mandou (srv.espera_rascunho_ms)."""
    p = _PAGINAS.get(pg)
    if p is not None and p.srv is not None:
        return int(p.srv.espera_rascunho_ms)
    from vapt import limites
    return int(limites.valor('tela.rascunho_espera_ms'))


def passar_a_espera(pg):
    """Barreira da negativa: a gravacao que a acao agendou ja saiu (o "salvando" marcado e o POST contado)."""
    pg.evaluate(JS_DEPOIS_DE, espera_do_rascunho_ms(pg) + 1)
    quadros(pg, 1)


# o reajuste da janela no tela.js espera 100 ms depois do ultimo resize; o marcador abaixo usa a mesma espera e e
# ligado depois do tratador da pagina, entao conta so depois dele
JS_MARCAR_REAJUSTE = '''() => {
  if (!("vaptReajustes" in window)) {
    window.vaptReajustes = 0;
    let t = null;
    addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => { window.vaptReajustes += 1; }, 100); });
  }
  return window.vaptReajustes;
}'''


def redimensionar(pg, largura, altura):
    """Muda a janela e espera o reajuste da pagina terminar (o palco e os paineis com a medida nova)."""
    if pg.evaluate('() => [innerWidth, innerHeight]') == [largura, altura]:
        return
    antes = pg.evaluate(JS_MARCAR_REAJUSTE)
    pg.set_viewport_size({'width': largura, 'height': altura})
    esperar(pg, '() => window.vaptReajustes > %d ? "1" : ""' % antes)


class Pagina:
    """A pagina da tela num contexto novo do Chromium. Entra pelo cookie (ctx.request na entrada de uso unico), abre
    com movimento reduzido e espera sempre por um sinal da pagina, nunca por tempo."""

    def __init__(self, ctx, pg, srv=None, conferir_servidor=False):
        self.ctx, self.pg, self.srv = ctx, pg, srv
        self.conferir_servidor = conferir_servidor
        self.urls = []
        self.posts = []
        self.em_voo = []
        _PAGINAS[pg] = self

    @classmethod
    def abrir(cls, nav, srv, *, janela=(1600, 1000), passo='pecas', cookie=None, tema=None, movimento='reduce',
              relogio=False, rotas=(), ouvir_pedidos=True, escala=1, conferir_servidor=False):
        """janela em px; escala=None deixa o device_scale_factor do Chromium; cookie 'nome=valor' quando o teste ja
        usou a entrada; rotas [(padrao, tratador)] antes do goto; passo=None fica no passo 1 so com o pronto."""
        opc = {'viewport': {'width': janela[0], 'height': janela[1]}}
        if escala is not None:
            opc['device_scale_factor'] = escala
        if tema:
            opc['color_scheme'] = tema
        if movimento:
            opc['reduced_motion'] = movimento
        ctx = nav.new_context(**opc)
        if cookie:
            nome, _, valor = cookie.partition('=')
            ctx.add_cookies([{'name': nome, 'value': valor, 'url': srv.origem + '/'}])
        else:
            entrar(ctx, srv)
        pg = ctx.new_page()
        p = cls(ctx, pg, srv, conferir_servidor)
        if ouvir_pedidos:
            pg.on('request', p._saiu)
            pg.on('requestfinished', p._voltou)
            pg.on('requestfailed', p._voltou)
        for padrao, tratador in rotas:
            pg.route(padrao, tratador)
        if relogio:
            pg.clock.install()
        pg.goto(srv.url_pagina, wait_until='load')
        p.esperar_js(JS_PRONTO)
        if passo:
            p.passo(passo)
        return p

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.ctx.close()
        if self.conferir_servidor and exc[0] is None:
            c = self.srv.contagem
            if c['proibido'] or c['csrf_recusado'] or c['dado_recusado']:
                raise AssertionError('o servidor recusou pedidos da pagina: %r' % dict(c))

    def _saiu(self, pedido):
        self.urls.append(pedido.url)
        if pedido.method == 'POST':
            self.posts.append(pedido.url)
        self.em_voo.append(pedido.url)

    def _voltou(self, pedido):
        if pedido.url in self.em_voo:
            self.em_voo.remove(pedido.url)

    # ---------------------------------------------------------------- andar
    def passo(self, nome):
        self.pg.evaluate('p => document.querySelector("#passos [data-passo=" + p + "]").click()', nome)
        sinal = SINAL_DO_PASSO[nome]
        if sinal:
            self.esperar_js(*sinal)

    def abrir_familia(self, estado, alvo):
        """alvo e o id da familia ou de um formato dela; espera o palco e a previa."""
        gid = alvo if any(g['id'] == alvo for o in estado['orientacoes'] for g in o['grupos']) else None
        if gid is None:
            gid = next(g['id'] for o in estado['orientacoes'] for g in o['grupos']
                       for co in g['composicoes'] for x in co['formatos'] if x['id'] == alvo)
        abrir_familia(self.pg, estado, gid)
        self.esperar_js('() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')

    def clicar(self, seletor, *, esperar=None):
        self.pg.evaluate('s => document.querySelector(s).click()', seletor)
        if esperar:
            self.esperar(esperar)

    def tecla(self, tecla, *, foco=None, esperar=None):
        if foco:
            self.pg.focus(foco)
        self.pg.keyboard.press(tecla)
        if esperar:
            self.esperar(esperar)

    def digitar(self, seletor, texto):
        valor(self.pg, seletor, texto)

    # ---------------------------------------------------------------- esperar (nunca por tempo)
    def esperar(self, seletor, *, teto_s=60):
        self.pg.wait_for_selector(seletor, state='attached', timeout=teto_s * 1000)

    def esperar_js(self, expressao, valor='1', *, teto_s=60):
        """Espera a expressao devolver valor; 'erro' para logo, com o texto da pagina."""
        from playwright.sync_api import Error as ErroPw
        teste = '() => { const v = (%s)(); return (v === %s || v === "erro") ? String(v) : ""; }' % (
            expressao, json.dumps(valor))
        try:
            v = self.pg.wait_for_function(teste, timeout=teto_s * 1000).json_value()
        except ErroPw:
            v = self.pg.evaluate(expressao)
        if v != valor:
            raise AssertionError('a pagina nao ficou pronta: %r %r' % (
                v, self.pg.evaluate('() => document.body.innerText')))

    @staticmethod
    def esperar_ate(condicao, *, teto_s=None):
        """Condicao do Python (disco, processo, rotas presas)."""
        return esperar_ate(condicao, teto_s if teto_s is not None else ESPERA_S)

    def salvo(self):
        self.esperar(SALVO_E_PRONTO)

    def ato(self, fim=('feito',)):
        self.esperar(', '.join('html[data-estado-ato="%s"]' % f for f in fim))

    def quadros(self, n=2):
        return quadros(self.pg, n)

    def rede_ociosa(self, padrao='**/api/**', *, teto_s=30):
        rede_ociosa(self.pg, padrao, teto_s=teto_s)

    def pedidos(self, padrao, metodo=None):
        """Quantos pedidos da pagina no padrao; metodo='POST' conta so as gravacoes."""
        urls = self.posts if metodo == 'POST' else self.urls
        return len([u for u in urls if fnmatch.fnmatch(u, padrao)])

    def contar(self, padroes):
        return [self.pedidos(x) for x in padroes]

    def _rascunho(self):
        return self.pg.evaluate('() => document.documentElement.dataset.rascunho || ""')

    def sem_gravacao(self, acao, *, logo=False):
        """Negativa: a acao nao grava o rascunho. So o POST conta: o GET do rascunho (tela.js,
        sincronizarConfirmacoes) pode cair na mesma janela. Com logo, o "pendente" e conferido tambem logo depois da
        acao (mudouRascunho o marca na hora)."""
        antes = self.pedidos('**/api/rascunho', 'POST')
        acao()
        if logo and self._rascunho() == 'pendente':
            raise AssertionError('o rascunho ficou pendente')
        self.rede_ociosa()
        if self._rascunho() == 'pendente':
            raise AssertionError('o rascunho ficou pendente')
        # a gravacao agendada sem "pendente" sai na espera do rascunho
        passar_a_espera(self.pg)
        self.rede_ociosa()
        if self._rascunho() in ('pendente', 'salvando') or self.pedidos('**/api/rascunho', 'POST') != antes:
            raise AssertionError('a acao gravou o rascunho')

    def nada_mais_grava(self):
        """Negativa depois do ato ou do salvo: sem pedido em voo, nada espera a gravacao e nenhuma gravacao saiu."""
        self.sem_gravacao(lambda: None)

    def sem_gravacao_logo(self, acao):
        """Negativa com um pedido preso pelo teste (a rede nao fica ociosa): logo depois da acao, nada espera a
        gravacao do rascunho e nenhuma gravacao saiu."""
        antes = self.pedidos('**/api/rascunho', 'POST')
        acao()
        self.quadros()
        situacao = self._rascunho()
        if situacao in ('pendente', 'salvando') or self.pedidos('**/api/rascunho', 'POST') != antes:
            raise AssertionError('a acao mexeu no rascunho: %s' % situacao)
        # a gravacao agendada sem "pendente" sai na espera do rascunho
        passar_a_espera(self.pg)
        situacao = self._rascunho()
        if situacao in ('pendente', 'salvando') or self.pedidos('**/api/rascunho', 'POST') != antes:
            raise AssertionError('a acao mexeu no rascunho: %s' % situacao)

    def nada_saiu(self, padroes, antes):
        """Negativa: depois dos pedidos em voo, nenhum pedido dos padroes saiu desde a contagem antes (contar), nada
        pede previa e nada espera a gravacao."""
        self.rede_ociosa()
        situacao = self.ler('() => [document.documentElement.dataset.previa || "", '
                            'document.documentElement.dataset.rascunho || ""]')
        if situacao[0] == 'pedindo' or situacao[1] == 'pendente' or self.contar(padroes) != antes:
            raise AssertionError('a acao pediu previa ou gravou: %r' % situacao)
        # a gravacao agendada sem "pendente" sai na espera do rascunho
        passar_a_espera(self.pg)
        self.rede_ociosa()
        if self.contar(padroes) != antes:
            raise AssertionError('a acao gravou depois da espera do rascunho')

    def avancar(self, ms):
        self.pg.clock.run_for(ms)

    # ---------------------------------------------------------------- ler
    def ler(self, expressao, arg=None):
        return self.pg.evaluate(expressao, arg)

    def texto(self, seletor):
        return self.pg.evaluate('s => { const n = document.querySelector(s); return n ? n.textContent : null; }',
                                seletor)

    def atributo(self, seletor, nome):
        return self.pg.evaluate('([s, a]) => { const n = document.querySelector(s); '
                                'return n ? n.getAttribute(a) : null; }', [seletor, nome])

    def visivel(self, seletor):
        return self.pg.is_visible(seletor)

    def foto(self, nome, *, seletor=None, variavel='VAPT_FOTOS'):
        """Grava nome.png na pasta da variavel de ambiente, quando ela existe; sem espera (movimento reduzido)."""
        pasta = os.environ.get(variavel)
        if not pasta:
            return None
        destino = Path(pasta) / ('%s.png' % nome)
        alvo = self.pg.locator(seletor) if seletor else self.pg
        alvo.screenshot(path=str(destino))
        return destino


def entrar(ctx, srv):
    """A entrada de uso unico pelo cookie: o pedido sai pelo contexto do Chromium (ctx.request), que guarda o
    cookie para a pagina. A navegacao ate a entrada nao completa (204) e nao entra mais."""
    resposta = ctx.request.get(srv.url_entrada)
    if resposta.status != 204:  # numero-neutro: codigo HTTP da entrada
        raise AssertionError('a entrada da tela respondeu %s' % resposta.status)


def lancar(pw):
    """O Chromium sem janela com os argumentos do Vapt."""
    from vapt.chromium import navegador
    return pw.chromium.launch(headless=True, args=list(navegador.ARGUMENTOS))


def textos(pg, seletor):
    return pg.evaluate('s => Array.from(document.querySelectorAll(s)).map(e => e.textContent)', seletor)


def clicar_aba(pg, nivel, inicio):
    pg.evaluate('([n, t]) => Array.from(document.querySelectorAll("#" + n + " [role=tab]"))'
                '.find(b => b.textContent.startsWith(t)).click()', [nivel, inicio])
    esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')


def clicar_grupo(pg, gid):
    pg.evaluate('g => document.querySelector(\'#composicoes [data-grupo="\' + g + \'"]\').click()', gid)
    esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')


def no_palco(pg):
    return pg.evaluate('() => document.getElementById("palco").dataset.formato || ""')


def onde(estado, fid):
    """(orientacao, grupo, composicao) do formato `fid` no modelo das abas."""
    for o in estado['orientacoes']:
        for g in o['grupos']:
            for co in g['composicoes']:
                if any(x['id'] == fid for x in co['formatos']):
                    return o, g, co
    raise AssertionError(fid)


# texto da moldura que o DA le: textContent, aria-label e title, fora o texto do cliente (nomes de camada, nome de
# arquivo e de fonte, o texto do PSD no palco), que e dado
JS_TEXTO_DA_MOLDURA = """() => {
  const fora = new Set(['nome', 'trecho', 'etiqueta', 'ficha-nome', 'nome-palco', 'nome-formato', 'rotulo-fonte',
                        'nome-fonte', 'detalhe-item']);
  const partes = [];
  const andar = (no) => {
    if (no.nodeType === 3) { partes.push(no.nodeValue); return; }
    if (no.nodeType !== 1) return;
    if (Array.from(no.classList).some(c => fora.has(c))) return;
    if (no.tagName === 'SCRIPT') return;
    for (const a of ['aria-label', 'title']) if (no.getAttribute(a)) partes.push(no.getAttribute(a));
    no.childNodes.forEach(andar);
  };
  andar(document.body);
  return partes.join(' ');
}"""


IDENTIFICADOR = re.compile(r'[a-z]+_[a-z]+|layer|\bel\d+\b|\bf\d\d\b|\b(?:contain|cover)\b', re.IGNORECASE)


def abrir_formato(pg, estado, fid):
    o, g, _co = onde(estado, fid)
    clicar_aba(pg, 'orientacoes', o['rotulo'])
    clicar_grupo(pg, g['id'])
    # 0.10.0 (decisao 199): a familia abre sempre no arquivo de edicao, e as fichas sairam
    esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')
    ref = g.get('arquivo_de_edicao') or fid
    assert no_palco(pg) == ref
    return ref


def pagina_da_tela(pw, srv, largura, altura):
    """O Chromium e a pagina no passo das pecas; devolve (nav, pg), e quem chama fecha o nav."""
    nav = lancar(pw)
    return nav, Pagina.abrir(nav, srv, janela=(largura, altura)).pg


def escala_do_palco(pg):
    return pg.evaluate('() => { const m = document.querySelector("#palco .mundo");'
                       ' const t = /scale\\(([0-9.e-]+)\\)/.exec(m.style.transform);'
                       ' return t ? parseFloat(t[1]) : 1; }')


def abrir(pg, estado, fid):
    o, g, _co = onde(estado, fid)
    clicar_aba(pg, 'orientacoes', o['rotulo'])
    clicar_grupo(pg, g['id'])
    # 0.10.0 (decisao 199): a familia abre sempre no arquivo de edicao, e as fichas sairam. O formato pedido que nao e
    # o arquivo de edicao fica na faixa "Como fica em cada arquivo"; o palco e o do arquivo de edicao da familia
    esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')
    # revisao da 0.10.0: o cabecalho diz a medida para o DA; o id do arquivo fica no data-atributo
    ref = pg.evaluate('() => document.querySelector("#cabecalho-familia .cabecalho-arquivo").dataset.formato')
    assert no_palco(pg) == ref and fid in [x['id'] for c in g['composicoes'] for x in c['formatos']]
    return ref


def variante_no_palco(pg):
    return pg.evaluate('() => document.getElementById("palco").dataset.variante || ""')


def esperar_salvo(pg):
    esperar(pg, '() => (document.documentElement.dataset.rascunho === "salvo"'
                    ' && document.documentElement.dataset.previa === "pronta") ? "1" : ""')


def focar(pg, eid):
    pg.evaluate('i => document.querySelector(\'#palco .rotulo[data-elemento="\' + i + \'"]\').focus()', eid)


def quantos_no_palco(pg, eid):
    return pg.evaluate('i => document.querySelectorAll(\'#palco .rotulo[data-elemento="\' + i + \'"]\').length', eid)


JS_PONTO = """i => {
  const r = document.querySelector('#palco .rotulo[data-elemento="' + i + '"]').getBoundingClientRect();
  for (let fy = 0.1; fy < 1; fy += 0.1) {
    for (let fx = 0.1; fx < 1; fx += 0.1) {
      const x = r.left + fx * r.width, y = r.top + fy * r.height;
      const no = document.elementFromPoint(x, y);
      const rot = no && no.closest('.rotulo');
      if (rot && rot.dataset.elemento === i) return [x, y];
    }
  }
  return null;
}"""


JS_ESCOLHIDOS = """() => Array.from(document.querySelectorAll('#palco .rotulo.selecionado')).map(r => r.dataset.elemento)
  .sort()"""


def ponto(pg, eid):
    p = pg.evaluate(JS_PONTO, eid)
    assert p, eid
    return p


def shift_clique(pg, eid):
    x, y = ponto(pg, eid)
    pg.keyboard.down('Shift')
    pg.mouse.click(x, y)
    pg.keyboard.up('Shift')


ESPERA_S = 30  # teto do teste para cada espera de estado da tarefa


def esperar_ate(condicao, teto_s=ESPERA_S, intervalo=0.02):  # numero-neutro: intervalo do teste, em s
    """intervalo maior para a condicao cara (a que enumera os processos da maquina)."""
    fim = time.monotonic() + teto_s
    while time.monotonic() < fim:
        v = condicao()
        if v:
            return v
        time.sleep(intervalo)
    raise AssertionError('a condicao nao chegou em %s s' % teto_s)


TELA = (1600, 1000)  # numero-neutro: janela do teste do Chromium, em px


def pagina(pw, srv, tela=TELA):
    return pagina_da_tela(pw, srv, *tela)


def abrir_familia(pg, estado, gid):
    o = next(o for o in estado['orientacoes'] if any(g['id'] == gid for g in o['grupos']))
    clicar_aba(pg, 'orientacoes', o['rotulo'])
    clicar_grupo(pg, gid)
    esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
    esperar(pg, '() => Array.from(document.querySelectorAll("#membros-lista .mini-palco"))'
                    '.every(m => m.querySelector(".peca")) ? "1" : ""')


def confirmar_na_pagina(pg, seletor):
    pg.evaluate('s => document.querySelector(s).click()', seletor)
    esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
    pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao button"))
        .find(b => b.textContent === "Confirmar").click()''')
    esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')


SALVAR_DESABILITADO = '() => document.getElementById("salvar-seguir").disabled'


JS_LINHAS = ('i => Array.from(document.querySelectorAll(\'#palco .recorte[data-elemento="\' + i + \'"]'
             ' .texto .linha\')).map(l => l.textContent.trim())')


JS_LINHAS_DO_CONTROLE = ('() => Array.from(document.querySelectorAll("#quebra-linhas .quebra-linha")).map(l => '
                         'Array.from(l.querySelectorAll(".quebra-palavra")).map(p => p.textContent).join(" "))')


def escolher(pg, eid):
    pg.evaluate('i => { const r = document.querySelector(\'#palco .rotulo[data-elemento="\' + i + \'"]\');'
                ' r.focus(); r.dispatchEvent(new KeyboardEvent("keydown", {key: "Enter", bubbles: true})); }', eid)


def abrir_controle(pg, eid):
    escolher(pg, eid)
    pg.evaluate('() => document.getElementById("ed-quebra").click()')
    esperar(pg, '() => document.getElementById("editor-quebra").hidden ? "" : "1"')


def do_elemento(dados, gid, eid):
    return [q for q in dados['familias'][gid].get('quebras') or [] if q['elemento'] == eid]


LARGURA, ALTURA = 1280, 800  # numero-neutro: a checagem de largura do plano (B5) e uma altura de notebook


JS_ATO = ('() => { const v = document.documentElement.dataset.estadoAto || "";'
          ' return ["parou", "erro", "cancelado"].includes(v) ? "erro" : v; }')


def abrir_painel(pw, srv, cookie=None):
    """A pagina no passo 5; cookie 'nome=valor' quando o teste ja usou a entrada. Devolve (nav, pg)."""
    nav = lancar(pw)
    return nav, Pagina.abrir(nav, srv, janela=(LARGURA, ALTURA), passo='formatos', cookie=cookie).pg


def situacoes_na_tela(pg):
    return pg.evaluate('() => Array.from(document.querySelectorAll("#lista-formatos .linha-formato"))'
                       '.map(l => [l.dataset.formato, l.dataset.situacao])')


class Tela:
    """O servidor da tela em modo de teste e a pagina no Chromium. rascunho_kv: as funcoes do KV sintetico com o passo
    2 e o Design system ja feitos."""

    def __init__(self, pw, job, largura=1366, altura=768, rascunho_kv=None, movimento='reduce'):
        conteudo = te.montar(job)
        self.srv = ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo))
        self.srv.__enter__()
        if rascunho_kv:
            fams = {gid: {'versao': None, 'confirmada': False, 'edicoes': []} for gid in conteudo['familias']}
            corpo = dict({'job_id': self.srv.job_id, 'laudo_sha256': self.srv.laudo_sha256, 'familias': fams},
                         **kv.passo_2(rascunho_kv))
            tr.gravar(job, corpo, job_id=self.srv.job_id, laudo_atual=self.srv.laudo_sha256,
                      origem=self.srv.origem_rascunho)
            self.srv.estado = conteudo['recarregar']()
        self.nav = lancar(pw)
        # o pronto e o fim do inicio da pagina (tela.js); com o movimento reduzido nada mais anda depois dele
        self.pg = Pagina.abrir(self.nav, self.srv, janela=(largura, altura), passo=None, movimento=movimento).pg

    def __enter__(self):
        return self.pg

    def __exit__(self, *exc):
        self.nav.close()
        self.srv.__exit__(None, None, None)


def passo(pg, passo):
    pg.evaluate('p => document.querySelector("#passos [data-passo=" + p + "]").click()', passo)
    sinal = SINAL_DO_PASSO[passo]
    if sinal:
        esperar(pg, *sinal)


def valor(pg, seletor, texto):
    pg.evaluate('([s, t]) => { const c = document.querySelector(s); c.value = t; '
                'c.dispatchEvent(new Event("input", {bubbles: true})); }', [seletor, texto])


PAGINA = '''() => {
  const t = id => (document.getElementById(id) || {}).textContent || "";
  const vis = id => { const n = document.getElementById(id); return !!n && !n.hidden && n.getClientRects().length > 0; };
  return {
    selo: t("selo"), rascunho: document.documentElement.dataset.rascunho,
    salvar: { texto: t("salvar-seguir"), desligado: document.getElementById("salvar-seguir").disabled,
              dica: t("dica-acoes") },
    aviso: vis("aviso-acoes") ? t("aviso-acoes") : "",
    espera: { visivel: vis("espera-familias"), texto: t("espera-texto"),
              feitos: document.querySelectorAll("#espera-checklist .espera-item.feito").length,
              faltando: Array.from(document.querySelectorAll("#espera-checklist .espera-item.falta")).map(n => n.innerText),
              botao: vis("espera-ir") ? t("espera-ir") : null },
    familias: document.querySelectorAll("#orientacoes [role=tab]").length,
    faltam: t("faltam")
  };
}'''


def clicar(pg, seletor):
    assert pg.evaluate('s => { const b = document.querySelector(s); if (!b) return false; b.click(); return true; }',
                       seletor), seletor


def confirmar_dialogo(pg):
    pg.wait_for_selector('#confirmacao[open]', timeout=60000)
    pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')


def confirmar_familias(pg, teto=8):
    """Cada familia que falta pelo "Ir até lá" do rodape, com o "Confirmar família" e a janela."""
    for _ in range(teto):
        if not pg.evaluate('() => document.getElementById("salvar-seguir").disabled'):
            return
        if pg.evaluate('() => !document.getElementById("dica-ir").hidden'):
            clicar(pg, '#dica-ir')
            esperar(pg, SINAL_DO_PASSO['pecas'][0], teto_s=60)
        # a familia com versoes do Vapt pede a escolha de uma antes da confirmacao
        if pg.evaluate('() => !document.getElementById("galeria").hidden && '
                       '!document.querySelector("#variantes .variante[aria-selected=true]")'):
            clicar(pg, '#variantes .variante')
            esperar(pg, SINAL_DO_PASSO['pecas'][0], teto_s=60)
        esperar(pg, '() => document.getElementById("confirmar-familia").disabled ? "" : "1"', teto_s=60)
        clicar(pg, '#confirmar-familia')
        confirmar_dialogo(pg)
        # o "feito" vem depois do estado recarregado (tela.js, pedirAto)
        esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""', teto_s=60)
    assert not pg.evaluate('() => document.getElementById("salvar-seguir").disabled'), pg.evaluate(PAGINA)


def legivel_perto_do_salvar(pg):
    """O aviso do rodape: visivel na janela, em letra de 12 px ou mais, sem corte, e na mesma faixa do botao."""
    return pg.evaluate('''() => { const n = document.getElementById("aviso-acoes"), b = document.getElementById("salvar-seguir");
      if (!n || n.hidden) return "escondido";
      const s = getComputedStyle(n), r = n.getBoundingClientRect(), rb = b.getBoundingClientRect();
      if (parseFloat(s.fontSize) < 12) return "letra " + s.fontSize;
      if (r.width < 120 || r.height < 12) return "pequeno " + r.width + "x" + r.height;
      if (r.left < 0 || r.right > innerWidth + 1 || r.top < 0 || r.bottom > innerHeight + 1) return "fora da janela";
      if (n.scrollWidth > n.clientWidth + 2) return "cortado";
      if (s.visibility === "hidden" || s.display === "none" || parseFloat(s.opacity) < 0.5) return "invisivel";
      if (Math.abs((r.top + r.bottom) / 2 - (rb.top + rb.bottom) / 2) > 90) return "longe do botao";
      return "ok"; }''')


# ================================================================== ajuste depois das revisoes adversariais da 0.9.3
MOTIVO_DE_TESTE = 'O PSD foi lido de novo com esta janela aberta.'


def recusar_rascunho(r, motivo=MOTIVO_DE_TESTE):
    return r.fulfill(status=403, content_type='application/json; charset=utf-8',
                     body=json.dumps({'motivo': motivo}, ensure_ascii=False))


SALVO = '() => (document.documentElement.dataset.rascunho === "salvo" && ' \
        'document.documentElement.dataset.previa === "pronta") ? "1" : ""'


@contextlib.contextmanager
def tela(conteudo, job, largura, altura):
    """O servidor da tela no modo de teste e a pagina aberta no h1, com o rascunho limpo; devolve (srv, pg, gid)."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    ajob.limpar_rascunho(job)
    gid = next(g for g, f in conteudo['familias'].items() if 'h1' in f['formatos'])
    # decisao 199: a pagina abre no arquivo de edicao da familia (o maior), o unico palco em que o DA edita
    ref = next(g['arquivo_de_edicao'] for o in conteudo['estado']['orientacoes'] for g in o['grupos'] if g['id'] == gid)
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = pagina_da_tela(pw, srv, largura, altura)
        try:
            abrir(pg, conteudo['estado'], ref)
            esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            yield srv, pg, gid
        finally:
            nav.close()
        c = srv.contagem
        assert c['proibido'] == 0 and c['csrf_recusado'] == 0 and c['dado_recusado'] == 0, dict(c)
    ajob.limpar_rascunho(job)


MSG = '() => document.getElementById("ed-mensagem").textContent'
CAMPO = '() => document.getElementById("ed-tamanho").value'


def esperar_edicoes(pg, job, gid, n, *, ao_menos=False):
    """Espera o rascunho com n edicoes da familia (mais ou menos que antes) e a pagina pronta. Com ao_menos, basta ter
    n ou mais: os testes que conferem so as primeiras edicoes seguem assim que elas chegam."""
    import time

    fim = time.monotonic() + 30  # numero-neutro: segundos de teto do teste
    while (len(alei.edicoes(job, gid)) < n) if ao_menos else (len(alei.edicoes(job, gid)) != n):
        assert time.monotonic() < fim, alei.edicoes(job, gid)
        quadros(pg, 1)  # a pagina anda um quadro, e o Playwright entrega os eventos
    esperar(pg, SALVO)
    return alei.edicoes(job, gid)


def tamanho(pg, valor):
    pg.fill('#ed-tamanho', valor)
    pg.press('#ed-tamanho', 'Enter')


# ================================================================== negativas, rotas presas e o espiao de fetch
def pagina_contada(pw, srv, **opcoes):
    """O Chromium e a pagina no passo das pecas, com os pedidos contados (Pagina); devolve (nav, p, pg)."""
    nav = lancar(pw)
    try:
        p = Pagina.abrir(nav, srv, janela=TELA, **opcoes)
    except BaseException:
        nav.close()
        raise
    return nav, p, p.pg


PARADO = '() => ["pendente", "salvando"].includes(document.documentElement.dataset.rascunho) ? "" : "1"'


def parado(pg):
    """Negativa: dois quadros deixam o tratador do gesto terminar. A mudanca marca "pendente" na hora (tela.js,
    mudouRascunho); com uma gravacao marcada, a espera vai ate o "salvo", e o disco mostra o que ela gravou. Depois
    da espera do rascunho, a gravacao agendada sem "pendente" tambem ja chegou ao disco."""
    quadros(pg, 2)  # numero-neutro: quadros
    esperar(pg, PARADO)
    passar_a_espera(pg)
    esperar(pg, PARADO)


def nada_espera_gravar(pg):
    """Negativa: depois dos pedidos em voo, nada espera a gravacao do rascunho (o "pendente" sai na hora da
    mudanca, e a gravacao que saiu ja voltou para o disco)."""
    rede_ociosa(pg)
    situacao = pg.evaluate('() => document.documentElement.dataset.rascunho || ""')
    if situacao in ('pendente', 'salvando'):
        raise AssertionError('a acao mexeu no rascunho: %s' % situacao)
    # a gravacao agendada sem "pendente" sai na espera do rascunho
    p = _PAGINAS[pg]
    antes = p.pedidos('**/api/rascunho', 'POST')
    passar_a_espera(pg)
    rede_ociosa(pg)
    if p.pedidos('**/api/rascunho', 'POST') != antes:
        raise AssertionError('a acao gravou o rascunho depois da espera')


def esperar_com_pagina(pg, condicao, teto_s=ESPERA_S):
    """Condicao do lado do teste que depende de uma rota (as rotas so andam dentro de uma chamada ao Playwright):
    cada olhada passa pela pagina antes de ler a condicao. Serve com o relogio do Playwright instalado."""
    return esperar_ate(lambda: pg.evaluate('() => true') and condicao(), teto_s)


# a pagina assentada depois da mexida: o palco pronto e nenhuma previa pedida
JS_ASSENTADA = ('() => document.documentElement.dataset.previa !== "pedindo" && '
                'document.getElementById("palco").dataset.pronto === "1" ? "1" : ""')


def prender(pg, padrao):
    """Prende na rota os pedidos do padrao; devolve a lista dos presos."""
    presos = []
    pg.route(padrao, lambda r: presos.append(r))
    return presos


def esperar_preso(pg, presos):
    """Espera o pedido chegar a rota presa."""
    esperar_com_pagina(pg, lambda: presos)


def soltar(pg, presos, padrao, assentada=JS_ASSENTADA):
    """Solta os pedidos presos depois que a pagina assenta, e tira a rota."""
    esperar(pg, assentada)
    esperar_preso(pg, presos)
    for r in presos:
        r.continue_()
    pg.unroute(padrao)


# cada fetch da pagina, na hora da chamada ([url, metodo]): a negativa ve o pedido que saiu antes de ele chegar a rota
JS_ESPIAR_PEDIDOS = '''() => { const f0 = window.fetch; window.__saidas = [];
    window.fetch = (u, o) => { window.__saidas.push([String(u), (o && o.method) || "GET"]); return f0(u, o); }; }'''
JS_SAIDAS = '() => window.__saidas.length'


def nada_sai(pg, ms, *, rascunho=True):
    """Negativa com o relogio do Playwright e o espiao (JS_ESPIAR_PEDIDOS): a pagina anda ms no relogio dela e nenhum
    pedido do ato sai; com rascunho, nenhuma gravacao sai tambem."""
    antes = pg.evaluate(JS_SAIDAS)
    pg.clock.run_for(ms)
    saidas = pg.evaluate('n => window.__saidas.slice(n)', antes)
    if any('/api/ato/pedir' in u or (rascunho and '/api/rascunho' in u and m == 'POST') for u, m in saidas):
        raise AssertionError('saiu pedido na espera: %r' % saidas)


# as imagens carregadas ja decodificadas, prontas para o canvas da leitura dos pixels
JS_DECODIFICADAS = '''(sel) => Promise.all(Array.from(document.querySelectorAll(sel)).map(
    i => i.decode().catch(() => null))).then(() => true)'''
