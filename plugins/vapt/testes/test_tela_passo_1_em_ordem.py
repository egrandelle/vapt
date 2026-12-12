# -*- coding: utf-8 -*-
"""F6 da critica da tela de 10/12 (0.34.0), "Passo 1 em ordem", no Chromium. Cada decisao aprovada em 12/12:

- 1.1 a prancheta: o DA escolhe sempre, mesmo com uma so; o cartao e o botao com data-quadro, o circulo e a frase
  "Usar esta prancheta" ou "Prancheta escolhida"; a oculta no PSD tem o veu (so quando nao escolhida), o contorno
  tracejado e o selo, e segue clicavel; a nota do bloco diz uma ou varias; so para ver, sem circulo nem frase;
- 1.2 a frase do topo no lugar dos contadores, com o numero do lote (o mesmo do "Confirmar os N"); "Ver na tabela"
  leva o foco ao "Confirmar os N"; a leitura diferente e o formato com duas medidas com as frases aprovadas;
- 1.3 a tabela antes da caixa dos formatos sem folha; o link abre, o "Fechar" fecha e o texto fica; sem formato, a
  caixa aberta e em destaque; o "Ir" que leva a caixa a abre;
- 1.4 os valores a vista na linha; o "Confirmar" da linha abre a janela so com os valores dela; "Confirmar os N" com
  o lote inteiro; o foco segue para o "Confirmar" da linha seguinte; os cabecalhos;
- 1.5 o giro com o desenho, os textos, o nome falado, nada marcado e o sentido pedido no 90°;
- 1.6 as dicas do rodape sem "no passo 1" com o passo 1 aberto, e com ele nos outros passos;
- 1.7 a fonte sem o nome tecnico e a amostra so com as letras da fonte, com a nota do que falta;
- 1.8 a etiqueta numa linha, a 1280 e a 1000, sem rolagem lateral.
Revisao da F6: o nome falado fixo do cartao; a previa que segue a janela; a borda no alto contraste; os botoes da
spec que cabem na celula a 1000; o foco depois do "Confirmar" da linha (a de cima, o chip, a linha que some); sem
lote, o "Ver na tabela" no valor de escolha; a medida inteira na frase; o foco no "Fechar" sem escrita e no link
depois do Remover; as frases raras do topo e da fonte; o job sem folha com um formato escrito.
Tudo sintetico. Os estados que nenhum job sintetico monta (uma prancheta so, a etiqueta com as tres faltas, o "Ir"
para a caixa com formatos no job, a fonte sem familia) mudam so o que a pagina recebe, pela rota do Chromium."""
import contextlib
import json
import re
import sys

import pytest

from apoio import fontes as fap
from apoio import job as ajob
from apoio import jobs_da_tela as ajt
from apoio import material as amat
from apoio import pagina as apag
from apoio import partida as apar
from apoio import specs as sap
from vapt import contratos
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')

JANELA = (1440, 900)  # numero-neutro: janela do teste, em px


@pytest.fixture(scope='module')
def base(base_da_tela):
    return base_da_tela


@pytest.fixture(autouse=True)
def _como_o_da(ambiente_limpo):  # noqa: F811
    """O servidor fora do modo de teste (os atos gravam como os do DA) pede o ambiente sem as marcas do Claude."""
    yield


@contextlib.contextmanager
def _tela(pw, job, janela=JANELA, rotas=()):
    """O servidor da tela (escritas de verdade, como o DA) e a pagina no passo 1. Devolve (srv, estado, pg)."""
    conteudo = te.montar(job)
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=False,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv:
        nav = apag.lancar(pw)
        try:
            p = apag.Pagina.abrir(nav, srv, janela=janela, passo=None, rotas=list(rotas))
            yield srv, conteudo['estado'], p.pg
        finally:
            nav.close()


def _servido(muda):
    """A rota que muda o /api/estado antes de a pagina ler: so a pagina ve a mudanca."""
    def tratar(route):
        r = route.fetch()
        dados = json.loads(r.text())
        muda(dados)
        cab = dict(r.headers)
        cab.pop('content-length', None)
        route.fulfill(status=r.status, body=json.dumps(dados).encode('utf-8'), headers=cab)
    return ('**/api/estado', tratar)


def _sem_escrita(route):
    """A pagina servida sem o token CSRF: a janela que so mostra (SO_PARA_VER)."""
    r = route.fetch()
    corpo = re.sub(r'<meta name="dsd-csrf" content="[^"]*">', '<meta name="dsd-csrf" content="">', r.text(), count=1)
    cab = dict(r.headers)
    cab.pop('content-length', None)
    route.fulfill(status=r.status, body=corpo.encode('utf-8'), headers=cab)


PAGINA_SEM_ESCRITA = (re.compile(r'^http://127\.0\.0\.1:\d+/$'), _sem_escrita)


def _janela_sim(pg):
    apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
    pg.evaluate('() => document.querySelector("#confirmacao button[data-resposta=sim]").click()')
    apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
    pg.evaluate('() => { document.documentElement.dataset.estadoAto = ""; }')
    apag.rede_ociosa(pg)


def _itens_da_janela(pg):
    apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
    return pg.evaluate('() => Array.from(document.querySelectorAll("#confirmacao-extra .spec-lista-janela li"))'
                       '.map(li => li.textContent)')


def _gravado(job):
    arq = job / tr.ARQUIVO
    return json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else {}


def _salvo(pg):
    apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""')


# ------------------------------------------------------------------ jobs sinteticos
@pytest.fixture
def job_diverg(tmp_path):
    """Tres folhas da Globo de teste: um valor com mais de uma leitura e a linha "Valores gerais da folha"."""
    folhas = {'globo/meia.html': sap.html_meia_pagina(), 'globo/vertical.html': sap.html_vertical(),
              'globo/orientacoes.html': sap.html_orientacoes()}
    return apar.criar(tmp_path, folhas=folhas)[0]


CSV_SO_MEDIDA = 'Formato\n1080x1920\n300x600\n'  # o job_csv de test_tela_formatos_job.py


@pytest.fixture
def job_csv(tmp_path):
    return apar.criar(tmp_path, folhas={'portal/folha.csv': CSV_SO_MEDIDA})[0]


EMAIL_D2 = ('Formato: 640x320\nPeso máximo: 250 KB\nMedida da arte 300x600\n'
            'Formato: 300x600\nPeso máximo: 150 KB\n')  # o job_d2 de test_tela_medida_divergente_tela.py


@pytest.fixture
def job_d2(tmp_path):
    from vapt.job import nucleo
    from vapt.render import autoteste
    fontes = tmp_path / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    specs = tmp_path / 'origem-specs'
    (specs / 'e').mkdir(parents=True)
    (specs / 'e' / 'email.txt').write_text(EMAIL_D2, encoding='utf-8')
    job = tmp_path / 'job'
    nucleo.criar(job, amat.psd_hostil(tmp_path / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes],
                 specs=specs)
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    doc = contratos.ler(job / 'specs' / 'rascunho.json', 'spec/1')
    primeiro = next(f for f in doc['formatos'] if f['id'].endswith('-e01'))
    t = next((f['id'], t['id']) for f in doc['folhas'] for t in f['trechos'] if 'Medida da arte' in t['texto'])
    contratos.gravar(job / 'sugestoes' / 'mapeamento-specs.json',
                     {'esquema': 'mapeamento-specs/1',
                      'propostas': [{'folha': t[0], 'trecho': t[1], 'campo': 'dimensao', 'alvo': primeiro['id']}]},
                     'mapeamento-specs/1')
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    return job


# ------------------------------------------------------------------ 1.1 a prancheta
JS_CARTOES = '''() => Array.from(document.querySelectorAll("#lido-quadros [data-quadro]")).map(b => {
  const previa = b.querySelector(".quadro-previa"), circ = b.querySelector(".quadro-circulo");
  const acao = b.querySelector(".quadro-acao"), vis = n => !!n && n.getClientRects().length > 0;
  return {id: b.dataset.quadro, tag: b.tagName, pressed: b.getAttribute("aria-pressed"), desligado: b.disabled,
          oculta: b.classList.contains("oculta"), selo: (b.querySelector(".selo-oculta") || {}).textContent || "",
          acao: acao ? acao.textContent : "", acaoVisivel: vis(acao), circulo: vis(circ),
          marca: circ ? getComputedStyle(circ, "::after").content : "none",
          veu: getComputedStyle(previa, "::after").content, contorno: getComputedStyle(previa).outlineStyle,
          medida: (b.querySelector(".quadro-medida") || {}).textContent || "",
          pecas: b.querySelectorAll(".peca").length,
          primeiro: document.querySelector('[data-quadro="' + b.dataset.quadro + '"]') === b};
})'''
NOTA_VARIAS = ('Cada cartão é uma prancheta do PSD ou uma pasta do topo dele. Escolha de qual a peça sai. '
               'As outras ficam de fora.')
NOTA_UMA = 'O PSD tem uma prancheta. Clique no cartão para a peça sair dela.'


def _nota_dos_quadros(pg):
    return pg.evaluate('() => document.querySelector("#bloco-quadros .bloco-nota").textContent')


def _nomes_falados(pg, qs):
    """O nome falado de cada cartao (a arvore de acessibilidade do Chromium) e o aria-hidden da previa e da frase."""
    nomes = {}
    for q in qs:
        cartao = pg.locator('#lido-quadros [data-quadro="%s"]' % q['id'])
        m = re.search(r'button "([^"]*)"', cartao.aria_snapshot())
        ocultos = cartao.evaluate('b => [b.querySelector(".quadro-previa").getAttribute("aria-hidden"), '
                                  'b.querySelector(".quadro-texto").getAttribute("aria-hidden")]')
        nomes[q['id']] = (m.group(1) if m else None, ocultos)
    return nomes


def _nome_esperado(q):
    return '%s, %dx%d' % (q['nome'] or 'Prancheta sem nome', q['largura'], q['altura']) + \
        ('' if q['visivel'] else ', oculta no PSD')


def test_prancheta_com_circulo_frase_e_a_oculta_clicavel(base, pw, tmp_path):
    job, _ids = ajt.copia(base, 'relato', tmp_path)
    with _tela(pw, job) as (_srv, e, pg):
        qs = e['lido']['quadros']
        oculta = next(q for q in qs if not q['visivel'])
        visivel = next(q for q in qs if q['visivel'])
        assert len(qs) == 2, qs
        assert _nota_dos_quadros(pg) == NOTA_VARIAS
        assert pg.evaluate('() => document.getElementById("lido-quadros").classList.contains("um")') is False
        cartoes = {c['id']: c for c in pg.evaluate(JS_CARTOES)}
        assert set(cartoes) == {q['id'] for q in qs}
        for q in qs:
            c = cartoes[q['id']]
            # o cartao inteiro e o botao, o primeiro com o data-quadro, com a previa dentro; nada vem marcado
            assert c['tag'] == 'BUTTON' and c['primeiro'] and c['pecas'] > 0, c
            assert c['pressed'] == 'false' and not c['desligado'], c
            assert c['circulo'] and c['marca'] == 'none' and c['acao'] == 'Usar esta prancheta' and c['acaoVisivel'], c
            assert c['medida'] == '%s, %dx%d' % (q['nome'] or 'Prancheta sem nome', q['largura'], q['altura']), c
        assert cartoes[oculta['id']]['oculta'] and cartoes[oculta['id']]['selo'] == 'oculta no PSD'
        assert cartoes[oculta['id']]['veu'] != 'none' and cartoes[oculta['id']]['contorno'] == 'dashed'
        assert not cartoes[visivel['id']]['oculta'] and cartoes[visivel['id']]['selo'] == ''
        assert cartoes[visivel['id']]['veu'] == 'none' and cartoes[visivel['id']]['contorno'] == 'none'
        # revisao da F6: o nome falado e a prancheta e a medida (e o selo na oculta), sem o texto do desenho nem a
        # frase da escolha, e nao muda com o clique (o estado vem do aria-pressed)
        esperado = {q['id']: (_nome_esperado(q), ['true', 'true']) for q in qs}
        assert _nomes_falados(pg, qs) == esperado
        # a oculta e escolhida com um clique: a previa inteira (sem veu), o selo fica, o circulo cheio
        pg.evaluate('q => document.querySelector(\'[data-quadro="\' + q + \'"]\').click()', oculta['id'])
        _salvo(pg)
        assert _gravado(job)['quadro'] == oculta['id']
        cartoes = {c['id']: c for c in pg.evaluate(JS_CARTOES)}
        c = cartoes[oculta['id']]
        assert c['pressed'] == 'true' and c['acao'] == 'Prancheta escolhida' and '✓' in c['marca'], c
        assert c['veu'] == 'none' and c['selo'] == 'oculta no PSD', c
        assert cartoes[visivel['id']]['pressed'] == 'false' and cartoes[visivel['id']]['acao'] == 'Usar esta prancheta'
        assert pg.evaluate('() => document.activeElement.dataset.quadro') == oculta['id']
        assert _nomes_falados(pg, qs) == esperado


def _so_a_primeira_prancheta(dados):
    lido = dados.get('lido') or {}
    lido['quadros'] = (lido.get('quadros') or [])[:1]


def test_prancheta_unica_pede_a_escolha_e_so_para_ver_sem_circulo(base, pw, tmp_path):
    job, _ids = ajt.copia(base, 'relato', tmp_path)
    # uma prancheta so: nada marcado, a nota de uma, o cartao deitado
    with _tela(pw, job, rotas=[_servido(_so_a_primeira_prancheta)]) as (_srv, _e, pg):
        assert _nota_dos_quadros(pg) == NOTA_UMA
        assert pg.evaluate('() => document.getElementById("lido-quadros").classList.contains("um")') is True
        cartoes = pg.evaluate(JS_CARTOES)
        assert len(cartoes) == 1 and cartoes[0]['pressed'] == 'false' and cartoes[0]['circulo'], cartoes
        assert cartoes[0]['acao'] == 'Usar esta prancheta' and cartoes[0]['acaoVisivel'], cartoes
    # so para ver: os cartoes desligados, sem o circulo nem a frase da escolha, com a nota de sempre
    with _tela(pw, job, rotas=[PAGINA_SEM_ESCRITA]) as (_srv, _e, pg):
        cartoes = pg.evaluate(JS_CARTOES)
        assert len(cartoes) == 2 and all(c['desligado'] and c['pecas'] > 0 for c in cartoes), cartoes
        assert not any(c['circulo'] or c['acaoVisivel'] for c in cartoes), cartoes
        texto = pg.evaluate('() => document.getElementById("lido-quadros").innerText')
        assert 'Usar esta prancheta' not in texto and 'Nesta janela a tela só mostra.' in texto, texto
        # revisao da F6: o link abre a caixa, com o campo desligado; o foco vai ao Fechar, nunca ao corpo da pagina
        assert pg.evaluate(JS_CAIXA)['link']
        pg.evaluate('() => { const a = document.getElementById("digitados-abrir"); a.focus(); a.click(); }')
        c = pg.evaluate(JS_CAIXA)
        assert c['aberta'] and c['foco'] == 'digitados-fechar', c
        assert pg.evaluate('() => document.getElementById("digitados-campo").disabled') is True


# ------------------------------------------------------------------ 1.2 e 1.4 a frase do topo e a tabela
def _resumo_esperado(specs):
    """As frases aprovadas de #lido-specs, pela lista que o servidor manda."""
    lista = specs.get('lista') or []
    lote = sum(1 for v in lista if v['em_lote'])
    dif = [v for v in lista if not v['em_lote'] and v['leituras']]
    outros = [v for v in lista if not v['em_lote'] and not v['leituras']]
    if not (lote or dif or outros):
        return ['Nenhum valor de spec espera a sua confirmação.']
    saida = []
    if lote:
        saida.append('1 valor de spec espera a sua confirmação.' if lote == 1 else
                     '%d valores de spec esperam a sua confirmação.' % lote)
    if dif:
        linha = None
        if len(dif) == 1 and dif[0]['grupo'] != 'geral':
            linha = next(x for x in specs['linhas'] if x['grupo'] == dif[0]['grupo'])
        onde = 'Escolha o que vale na linha do %s.' % linha['nome'] if linha else 'Escolha o que vale na tabela.'
        t = ('1 valor tem mais de uma leitura. ' if len(dif) == 1 else
             '%d valores têm mais de uma leitura. ' % len(dif)) + onde
        saida.append(('Mais ' if lote else '') + t)
    if outros:
        n = len(outros)
        de = 'de um formato' if len({v['grupo'] for v in outros}) == 1 else 'de formatos'
        t = ('1 valor depende %s com duas medidas. Escolha a medida na tabela, depois confirme o valor.' % de if n == 1
             else '%d valores dependem %s com duas medidas. Escolha a medida na tabela, depois confirme os valores.'
             % (n, de))
        saida.append(('Mais ' if lote or dif else '') + t)
    return saida


JS_RESUMO = '''() => ({linhas: Array.from(document.querySelectorAll("#lido-specs .resumo-linha"))
    .map(n => (n.querySelector(".resumo-aviso-texto") || n).textContent),
  numeros: document.querySelectorAll("#lido-specs .numeros, #lido-specs .numero-bloco").length,
  texto: document.getElementById("lido-specs").innerText,
  ir: (document.getElementById("resumo-spec-ir") || {}).textContent || ""})'''


def test_frase_do_topo_e_confirmar_da_linha_e_do_lote(base, pw, tmp_path):
    from vapt.specs import importar
    job, _f = ajt.copia(base, 'novo', tmp_path)
    with _tela(pw, job) as (srv, e, pg):
        specs = e['lido']['specs']
        lote = [v for v in specs['lista'] if v['em_lote']]
        n = len(lote)
        assert n >= 4, specs['lista']  # numero-neutro: dimensao e peso de cada formato das folhas de teste
        # 1.2: a frase no lugar dos contadores, com o numero do lote
        r = pg.evaluate(JS_RESUMO)
        assert r['linhas'] == _resumo_esperado(specs) and r['linhas'][0] == \
            '%d valores de spec esperam a sua confirmação.' % n, r
        assert r['numeros'] == 0 and r['ir'] == 'Ver na tabela', r
        assert not any(x in r['texto'] for x in ('em rascunho', 'só registro', 'divergentes', 'confirmados')), r
        # o "Confirmar os N" no alto da tabela tem o mesmo numero e leva os valores do lote
        conf = pg.evaluate('''() => { const b = document.getElementById("spec-lote-confirmar");
            return [b.textContent, b.getAttribute("aria-label"), JSON.parse(b.dataset.dados).valor_ids]; }''')
        assert conf[0] == 'Confirmar os %d' % n and conf[1] == 'Confirmar os %d, %d valores de spec' % (n, n), conf
        assert sorted(conf[2]) == sorted(v['valor_id'] for v in lote)
        pg.evaluate('() => document.getElementById("resumo-spec-ir").click()')
        assert pg.evaluate('() => document.activeElement.id') == 'spec-lote-confirmar'
        # 1.4: os cabecalhos so dizem o que e cada coluna
        assert pg.evaluate('() => Array.from(document.querySelectorAll("#lido-formatos th[scope=col]"))'
                           '.map(t => t.textContent)') == ['Formato', 'Spec', 'Tipo de arquivo', 'Giro', 'Estado']
        # os valores a vista na linha, o nome do campo e o valor da folha, sem caixa de marcar nem "ver os N"
        na_linha = pg.evaluate('''() => Array.from(document.querySelectorAll(
            "#lido-formatos li.spec-valor[data-valor]")).map(li => [li.dataset.valor, li.textContent,
            li.getClientRects().length > 0 && li.getBoundingClientRect().height > 0])''')
        por_id = {v['valor_id']: v for v in lote}
        assert sorted(x[0] for x in na_linha) == sorted(por_id), na_linha
        assert all(t == por_id[i]['campo'] + ': ' + por_id[i]['descricao'] and visto for i, t, visto in na_linha), \
            na_linha
        tabela = pg.evaluate('''() => ({texto: document.getElementById("lido-formatos").innerText,
            caixas: document.querySelectorAll("#lido-formatos input[type=checkbox]").length,
            ver: document.querySelectorAll("#lido-formatos .ver-valores, #lido-formatos .linha-valores").length,
            todos: !!document.getElementById("spec-lote-todos"),
            tipo: Array.from(document.querySelectorAll("#lido-formatos .cel-tipo .cel-nota"))
              .map(n => n.textContent)})''')
        assert tabela['caixas'] == 0 and tabela['ver'] == 0 and not tabela['todos'], tabela
        assert not re.search(r'\bver os? ', tabela['texto']) and 'Marcar todos' not in tabela['texto'], tabela
        assert 'Confirme a spec antes.' in tabela['tipo'] and 'depois da spec' not in tabela['tipo'], tabela
        # o "Confirmar" da primeira linha: a janela so com os valores dela
        linha = pg.evaluate('''() => {
            const bs = Array.from(document.querySelectorAll("#lido-formatos button.spec-confirmar-linha"));
            const b = bs[0], tr = b.closest("tr"), trs = Array.from(tr.parentNode.children);
            return {ids: JSON.parse(b.dataset.dados).valor_ids, texto: b.textContent,
                    nome: b.getAttribute("aria-label"),
                    daLinha: Array.from(tr.querySelectorAll("li.spec-valor")).map(li => li.dataset.valor),
                    formato: tr.querySelector(".formato-nome").textContent, indice: trs.indexOf(tr),
                    seguinte: trs.indexOf(bs[1].closest("tr"))}; }''')
        k = len(linha['ids'])
        assert sorted(linha['ids']) == sorted(linha['daLinha']) and 0 < k < n, linha
        assert linha['texto'] == 'Confirmar', linha
        assert linha['nome'] == ('Confirmar o valor de ' if k == 1 else 'Confirmar os %d valores de ' % k) + \
            linha['formato'], linha
        pg.evaluate('() => document.querySelector("#lido-formatos button.spec-confirmar-linha").click()')
        itens = _itens_da_janela(pg)
        da_linha = sorted(por_id[i]['campo'] + ': ' + por_id[i]['descricao'] for i in linha['ids'])
        assert sorted(itens) == da_linha, (itens, da_linha)
        _janela_sim(pg)
        assert srv.contagem['ato_confirmar'] == 1
        assert sorted(a['valor_id'] for a in importar.ler_confirmacoes(job)['acoes']) == sorted(linha['ids'])
        # o foco segue para o "Confirmar" da linha seguinte, e nao volta ao titulo da tabela
        foco = pg.evaluate('''() => { const a = document.activeElement, tr = a.closest("tr");
            const i = tr ? Array.from(tr.parentNode.children).indexOf(tr) : -1;
            return [a.classList.contains("spec-confirmar-linha"), i]; }''')
        assert foco == [True, linha['seguinte']], (foco, linha)
        # o resto pelo "Confirmar os N": o numero e o do lote que sobrou, numa janela so
        resto = n - k
        assert pg.evaluate('() => document.getElementById("spec-lote-confirmar").textContent') == \
            ('Confirmar o valor' if resto == 1 else 'Confirmar os %d' % resto)
        assert pg.evaluate(JS_RESUMO)['linhas'][0] == ('1 valor de spec espera a sua confirmação.' if resto == 1 else
                                                       '%d valores de spec esperam a sua confirmação.' % resto)
        pg.evaluate('() => document.getElementById("spec-lote-confirmar").click()')
        assert len(_itens_da_janela(pg)) == resto
        _janela_sim(pg)
        assert srv.contagem['ato_confirmar'] == 2 and srv.contagem['csrf_recusado'] == 0
        assert sorted(a['valor_id'] for a in importar.ler_confirmacoes(job)['acoes']) == sorted(por_id)
        assert pg.evaluate('() => document.activeElement.id') == 't-formatos-job'
        if len(r['linhas']) == 1:
            # sem leitura diferente nem formato com duas medidas, nada mais espera o DA
            assert pg.evaluate(JS_RESUMO)['linhas'] == ['Nenhum valor de spec espera a sua confirmação.']


def test_leitura_diferente_e_a_linha_geral(job_diverg, pw):
    with _tela(pw, job_diverg) as (_srv, e, pg):
        specs = e['lido']['specs']
        dif = [v for v in specs['lista'] if not v['em_lote'] and v['leituras']]
        lote = [v for v in specs['lista'] if v['em_lote']]
        assert len(dif) == 1 and lote, specs['lista']
        r = pg.evaluate(JS_RESUMO)
        assert r['linhas'] == _resumo_esperado(specs), r
        # o numero da frase e o do lote, nunca o da lista inteira, e a leitura diferente vem depois, com "Mais"
        assert r['linhas'][0] == '%d valores de spec esperam a sua confirmação.' % len(lote), r
        assert r['linhas'][1].startswith('Mais 1 valor tem mais de uma leitura. Escolha o que vale na linha do '), r
        # "Ir até o valor" leva ao valor, com o foco no "Usar este valor"
        pg.evaluate('() => document.querySelector("#lido-specs .resumo-ir-valor").click()')
        foco = pg.evaluate('() => [document.activeElement.dataset.ato, document.activeElement.textContent, '
                           '(document.activeElement.closest(".spec-avulso") || {}).id]')
        assert foco == ['spec_valor', 'Usar este valor', 'spec-avulso-' + dif[0]['valor_id']], foco
        avulso = pg.evaluate('''i => { const c = document.getElementById("spec-avulso-" + i), tr = c.closest("tr");
            const b = tr.querySelector("button.spec-confirmar-linha");
            return [c.querySelector(".cel-nota").textContent, b ? b.textContent : "",
                    b ? JSON.parse(b.dataset.dados).valor_ids.length : 0]; }''', dif[0]['valor_id'])
        assert avulso[0] == 'Este valor tem mais de uma leitura. Escolha o que vale.', avulso
        # com valor fora do lote na linha, o botao diz quantos confirma
        assert avulso[2] and avulso[1] == ('Confirmar o valor' if avulso[2] == 1 else 'Confirmar os %d' % avulso[2])
        geral = pg.evaluate('''() => { const tr = Array.from(document.querySelectorAll("#lido-formatos tbody > tr"))
            .find(t => t.querySelector(".formato-nome").textContent === "Valores gerais da folha");
            if (!tr) return null; const b = tr.querySelector("button.spec-confirmar-linha");
            return [Array.from(tr.querySelectorAll(".formato-origem")).map(n => n.textContent),
                    b ? b.getAttribute("aria-label") : "", b ? JSON.parse(b.dataset.dados).valor_ids.length : 0]; }''')
        assert geral is not None and 'Valores que a folha dá para todos os formatos.' in geral[0], geral
        assert geral[1] == ('Confirmar o valor geral da folha' if geral[2] == 1 else
                            'Confirmar os %d valores gerais da folha' % geral[2]), geral
        # revisao da F6: a medida do nome da linha nao parte na frase do topo ("300 x" numa linha, "600." na outra)
        nome = next(x['nome'] for x in specs['linhas'] if x['grupo'] == dif[0]['grupo'])
        medidas = re.findall(r'\d+ x \d+(?: px)?', nome)
        assert medidas, nome
        assert pg.evaluate('() => Array.from(document.querySelectorAll("#lido-specs .resumo-aviso-texto .resumo-nome"))'
                           '.map(n => [n.textContent, getComputedStyle(n).whiteSpace])') == \
            [[m, 'nowrap'] for m in medidas]
        # revisao da F6: sem valor no lote, "Ver na tabela" leva o foco ao valor de escolha, nunca ao giro em lote
        pg.evaluate('() => document.getElementById("spec-lote-confirmar").click()')
        _janela_sim(pg)
        assert pg.evaluate('() => !document.getElementById("spec-lote-confirmar")')
        assert pg.evaluate(JS_RESUMO)['linhas'][0].startswith('1 valor tem mais de uma leitura.')
        pg.evaluate('() => { const b = document.getElementById("resumo-spec-ir"); b.focus(); b.click(); }')
        foco = pg.evaluate('() => [document.activeElement.id, document.activeElement.textContent, '
                           '(document.activeElement.closest(".spec-avulso") || {}).id]')
        assert foco == ['', 'Usar este valor', 'spec-avulso-' + dif[0]['valor_id']], foco


def test_formato_com_duas_medidas_na_frase(job_d2, pw):
    with _tela(pw, job_d2) as (_srv, e, pg):
        specs = e['lido']['specs']
        assert any(not v['em_lote'] and not v['leituras'] for v in specs['lista']), specs['lista']
        r = pg.evaluate(JS_RESUMO)
        assert r['linhas'] == _resumo_esperado(specs), r
        assert any(t.startswith('Mais ') and 'depende de um formato com duas medidas. Escolha a medida na tabela, '
                   'depois confirme o valor.' in t or 'dependem de um formato com duas medidas. Escolha a medida na '
                   'tabela, depois confirme os valores.' in t for t in r['linhas']), r


# ------------------------------------------------------------------ 1.3 a caixa dos formatos sem folha
JS_CAIXA = '''() => { const d = document.getElementById("digitados"), a = document.getElementById("digitados-abrir");
  const f = document.getElementById("digitados-fechar"), lista = document.getElementById("digitados-lista-bloco");
  const tabela = document.getElementById("lido-formatos");
  return {aberta: !d.hidden && d.getClientRects().length > 0, link: !a.hidden && a.getClientRects().length > 0,
          textoLink: a.textContent, fechar: !f.hidden, destaque: d.classList.contains("em-destaque"),
          tabelaAntes: !!(tabela.compareDocumentPosition(d) & Node.DOCUMENT_POSITION_FOLLOWING),
          linkDepois: !!(tabela.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING),
          listaFora: !d.contains(lista), listaVisivel: !lista.hidden && lista.getClientRects().length > 0,
          listaAntesDoLink: !!(lista.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING),
          campo: document.getElementById("digitados-campo").value, foco: document.activeElement.id}; }'''


def _ir_do_giro_para_a_caixa(dados):
    for f in dados.get('faltam') or []:
        if f.get('texto') == te.GIRO_SEM_ESCOLHA:
            f['ir'] = {'passo': 'lido', 'alvo': 'digitados', 'foco': 'digitados-campo'}


def test_tabela_antes_da_caixa_que_abre_e_fecha(base, pw, tmp_path):
    job, _f = ajt.copia(base, 'novo', tmp_path)
    with _tela(pw, job) as (_srv, _e, pg):
        c = pg.evaluate(JS_CAIXA)
        assert c['tabelaAntes'] and c['linkDepois'] and c['listaFora'], c
        assert c['link'] and not c['aberta'] and c['textoLink'] == 'Acrescentar formato sem folha de spec', c
        assert pg.evaluate('() => document.getElementById("digitados-abrir").getAttribute("aria-expanded")') == 'false'
        pg.evaluate('() => document.getElementById("digitados-abrir").click()')
        c = pg.evaluate(JS_CAIXA)
        assert c['aberta'] and not c['link'] and c['fechar'] and c['foco'] == 'digitados-campo', c
        assert pg.evaluate('() => document.getElementById("digitados-fechar").textContent') == 'Fechar'
        apag.valor(pg, '#digitados-campo', '300x250, 160x600')
        pg.evaluate('() => document.getElementById("digitados-fechar").click()')
        c = pg.evaluate(JS_CAIXA)
        assert not c['aberta'] and c['link'] and c['foco'] == 'digitados-abrir', c
        pg.evaluate('() => document.getElementById("digitados-abrir").click()')
        c = pg.evaluate(JS_CAIXA)
        assert c['aberta'] and c['campo'] == '300x250, 160x600', c
        # um formato escrito: "Formatos que você escreveu" fica a vista, fora da caixa, entre a tabela e o link
        apag.valor(pg, '#digitados-campo', '728x90')
        pg.evaluate('() => document.getElementById("digitados-acrescentar").click()')
        _janela_sim(pg)
        pg.evaluate('() => document.getElementById("digitados-fechar").click()')
        c = pg.evaluate(JS_CAIXA)
        assert not c['aberta'] and c['listaVisivel'] and c['listaFora'] and c['listaAntesDoLink'], c
        assert pg.evaluate('() => document.querySelector("#digitados-lista-bloco h4").textContent') == \
            'Formatos que você escreveu'
        # o Remover do unico escrito com a caixa fechada: o foco vai ao link que a abre, nunca ao campo escondido
        pg.evaluate('() => { const b = document.querySelector("#digitados-lista button[data-ato]"); b.focus(); '
                    'b.click(); }')
        _janela_sim(pg)
        c = pg.evaluate(JS_CAIXA)
        assert not c['aberta'] and not c['listaVisivel'] and c['link'] and c['foco'] == 'digitados-abrir', c
    # o "Ir" que leva a caixa a abre, mesmo com formatos no job (a caixa estava fechada)
    with _tela(pw, job, rotas=[_servido(_ir_do_giro_para_a_caixa)]) as (_srv, _e, pg):
        assert not pg.evaluate(JS_CAIXA)['aberta']
        pg.evaluate('() => document.getElementById("faltam").click()')
        indice = pg.evaluate('''t => Array.from(document.querySelectorAll("#itens-faltam li"))
            .findIndex(li => (li.querySelector(".texto-item") || {}).textContent === t)''', te.GIRO_SEM_ESCOLHA)
        assert indice >= 0
        pg.evaluate('i => document.querySelectorAll("#itens-faltam li")[i].querySelector("button").click()', indice)
        c = pg.evaluate(JS_CAIXA)
        assert c['aberta'] and c['foco'] == 'digitados-campo', c


def test_sem_formato_a_caixa_fica_aberta_e_em_destaque(base, pw, tmp_path):
    job, _f = ajt.copia(base, 'sem-folha', tmp_path)
    with _tela(pw, job) as (_srv, _e, pg):
        c = pg.evaluate(JS_CAIXA)
        assert c['aberta'] and c['destaque'] and not c['link'] and not c['fechar'], c
        assert pg.evaluate('() => document.querySelectorAll("#faixa-lido button").length') == 0
        assert 'Escrever os formatos' not in pg.evaluate('() => document.getElementById("faixa-lido").innerText')


# ------------------------------------------------------------------ 1.5 o giro
JS_GIROS = '''() => Array.from(document.querySelectorAll("#lido-formatos tr[data-formato]")).map(tr => {
  const seg = tr.querySelector(".giro-seg:not(.giro-sentido)");
  return Array.from(seg.querySelectorAll("button[data-giro]")).map(b => {
    const svg = b.querySelector("svg.giro-desenho"), peca = svg && svg.querySelector(".giro-peca");
    const arco = svg && svg.querySelector(".giro-arco");
    return {giro: b.dataset.giro, texto: (b.querySelector(".giro-texto") || {}).textContent || "",
            nome: b.getAttribute("aria-label"), pressed: b.getAttribute("aria-pressed"),
            oculto: svg ? svg.getAttribute("aria-hidden") : "", w: peca ? Number(peca.getAttribute("width")) + 1 : 0,
            h: peca ? Number(peca.getAttribute("height")) + 1 : 0, arco: arco ? arco.getAttribute("d") : "",
            alto: !!(svg && svg.querySelector(".giro-alto")), ponta: !!(svg && svg.querySelector(".giro-ponta"))};
  });
})'''


def test_giro_desenhado_sem_nada_marcado_e_o_sentido_no_quarto_de_volta(base, pw, tmp_path):
    job, _f = ajt.copia(base, 'novo', tmp_path)
    with _tela(pw, job) as (_srv, e, pg):
        formatos = {f['chave']: f for f in e['lido']['specs']['formatos']}
        linhas = pg.evaluate(JS_GIROS)
        assert len(linhas) == len(formatos) >= 2
        for bs in linhas:
            f = formatos[bs[0]['giro'].rsplit('|', 2)[0]]
            assert [b['giro'] for b in bs] == ['%s|%d|' % (f['chave'], g) for g in (0, 90, 180, 270)], bs
            assert [b['texto'] for b in bs] == ['Sem giro', '90°', '180°', '270°'], bs
            assert [b['nome'] for b in bs] == ['Sem giro', 'Girar 90°', 'Girar 180°', 'Girar 270°'], bs
            assert all(b['pressed'] == 'false' and b['oculto'] == 'true' for b in bs), bs
            # o desenho na proporcao do formato, deitado no quarto de volta
            for b, deitado in zip(bs, (False, True, False, True)):
                larg, alt = (f['altura'], f['largura']) if deitado else (f['largura'], f['altura'])
                assert abs(b['w'] / b['h'] - larg / alt) < 0.25 * max(larg / alt, 1), (b, f)
                if larg != alt:
                    assert (b['w'] > b['h']) == (larg > alt), (b, f)
            # o arco do quanto gira: nenhum em Sem giro, e os quatro desenhos diferentes
            assert bs[0]['arco'] == '' and all(b['arco'] for b in bs[1:]), bs
            assert len({b['arco'] for b in bs}) == 4, bs
            # o alto da peca e a ponta da seta: no quarto de volta so com o sentido escolhido
            assert [b['alto'] for b in bs] == [True, False, True, False] and not any(b['ponta'] for b in bs), bs
        # o 90° pede o sentido; sem ele, nada do giro vai ao rascunho
        chave = linhas[0][0]['giro'].rsplit('|', 2)[0]
        pg.evaluate('g => document.querySelector(\'button[data-giro="\' + g + \'"]\').click()', chave + '|90|')
        apag.rede_ociosa(pg)
        sentido = pg.evaluate('''() => { const s = document.querySelector("#lido-formatos .giro-sentido");
            return s ? [Array.from(s.querySelectorAll("button")).map(b => [b.textContent, !!b.querySelector("svg"),
                b.getAttribute("aria-pressed")]), s.parentNode.querySelector(".cel-aviso").textContent] : null; }''')
        assert sentido == [[['Horário', True, 'false'], ['Anti-horário', True, 'false']],
                           'Escolha o sentido, como o veículo pede.'], sentido
        b90 = next(b for b in pg.evaluate(JS_GIROS)[0] if b['giro'] == chave + '|90|')
        assert b90['pressed'] == 'true' and not b90['ponta'] and not b90['alto'], b90
        apag.parado(pg)
        assert chave not in (_gravado(job).get('rotacoes') or {})
        pg.evaluate('g => document.querySelector(\'button[data-giro="\' + g + \'"]\').click()', chave + '|90|horario')
        _salvo(pg)
        assert _gravado(job)['rotacoes'][chave] == {'graus': 90, 'sentido': 'horario'}
        b90 = next(b for b in pg.evaluate(JS_GIROS)[0] if b['giro'] == chave + '|90|')
        assert b90['pressed'] == 'true' and b90['ponta'] and b90['alto'], b90


# ------------------------------------------------------------------ 1.6 as dicas do rodape
def _dica_em(pg, passo):
    return pg.evaluate('p => { document.querySelector("#passos [data-passo=" + p + "]").click(); '
                       'return document.getElementById("dica-acoes").textContent; }', passo)


SEM_FORMATOS = 'O job ainda não tem formato com medida em pixels. Escreva os formatos%s em Valores de spec.'


@pytest.mark.parametrize('nome, no_passo_1, fora', [
    ('novo', 'Escolha o giro de cada formato.', ta.MOTIVOS_DO_SALVAR['rotacao_sem_escolha']),
    ('relato', 'Escolha a prancheta da peça.', 'Escolha a prancheta da peça no passo 1.'),
    ('sem-folha', SEM_FORMATOS % '', ta.motivo_do_salvar([{'codigo': 'sem_formatos'}])),
])
def test_dica_sem_no_passo_1_com_o_passo_1_aberto(base, pw, tmp_path, nome, no_passo_1, fora):
    # as frases do servidor ficam iguais: so a pagina tira " no passo 1" com o passo 1 aberto
    assert ta.MOTIVOS_DO_SALVAR['rotacao_sem_escolha'] == 'Escolha o giro de cada formato no passo 1.'
    assert ta.motivo_do_salvar([{'codigo': 'sem_formatos'}]) == SEM_FORMATOS % ' no passo 1,'
    job, _f = ajt.copia(base, nome, tmp_path)
    with _tela(pw, job) as (_srv, _e, pg):
        assert _dica_em(pg, 'lido') == no_passo_1
        # nos outros passos a frase fica como era, com "no passo 1"
        assert _dica_em(pg, 'pecas') == fora
        assert _dica_em(pg, 'lido') == no_passo_1


def test_dica_da_medida_sem_no_passo_1(job_d2, pw):
    with _tela(pw, job_d2) as (_srv, _e, pg):
        assert _dica_em(pg, 'lido') == 'Escolha a medida do formato com duas medidas.'
        assert _dica_em(pg, 'pecas') == 'Escolha a medida do formato com duas medidas no passo 1.'


# ------------------------------------------------------------------ 1.7 a fonte
JS_FONTE = '''() => Array.from(document.querySelectorAll("#fontes .especime")).filter(c => c.querySelector(".amostra"))
  .map(c => ({titulo: (c.querySelector(".nome-fonte") || {}).textContent || "",
              rotulos: c.querySelectorAll(".rotulo-fonte").length, texto: c.innerText,
              amostra: c.querySelector(".amostra").textContent, id: c.querySelector(".amostra").id,
              notas: Array.from(c.querySelectorAll(".amostra-nota")).map(n => n.textContent)}))'''


def _faces(pg, seletor):
    """As faces que desenham a amostra (CDP): True quando a face e a da fonte do job."""
    cdp = pg.context.new_cdp_session(pg)
    cdp.send('DOM.enable')
    cdp.send('CSS.enable')
    raiz = cdp.send('DOM.getDocument', {'depth': -1})['root']['nodeId']
    no = cdp.send('DOM.querySelector', {'nodeId': raiz, 'selector': seletor})['nodeId']
    return [bool(f.get('isCustomFont')) for f in cdp.send('CSS.getPlatformFontsForNode', {'nodeId': no})['fonts']]


def _servir_fonte(dados):
    return ('**/fonte/*', lambda route: route.fulfill(status=200, body=dados, headers={'content-type': 'font/ttf'}))


def _fonte_sem_familia(dados):
    for f in (dados.get('lido') or {}).get('fontes') or []:
        f['familia'], f['estilo'], f['nome_ps'] = '', '', 'Inventada-Bold'


def test_fonte_sem_nome_tecnico_e_amostra_so_com_as_letras_dela(base, pw, tmp_path):
    job, _f = ajt.copia(base, 'novo', tmp_path)
    # a fonte do job (o autoteste do Vapt): so A, H, O, V e X, sem minusculas nem numeros
    with _tela(pw, job) as (_srv, e, pg):
        f = e['lido']['fontes'][0]
        cartoes = pg.evaluate(JS_FONTE)
        assert len(cartoes) == len(e['lido']['fontes']) == 1, cartoes
        c = cartoes[0]
        titulo = ' '.join(x for x in (f['familia'], f['estilo']) if x) or f['nome_ps']
        assert c['titulo'] == titulo and c['rotulos'] == 0, c
        if f['nome_ps'] and f['nome_ps'] != titulo:
            assert f['nome_ps'] not in c['texto'], c
        assert c['amostra'] == 'AHOVX', c
        assert c['notas'] == ['Esta fonte não tem letras minúsculas nem números.'], c
        faces = _faces(pg, '#' + c['id'])
        assert faces and all(faces), faces
    # uma fonte com todas as letras e numeros: a amostra de sempre, sem nota
    with _tela(pw, job, rotas=[_servir_fonte(fap.fonte())]) as (_srv, _e, pg):
        c = pg.evaluate(JS_FONTE)[0]
        assert c['amostra'] == 'Aa Bb Cc 0123' and c['notas'] == [], c
        faces = _faces(pg, '#' + c['id'])
        assert faces and all(faces), faces
    # sem numeros e sem familia nem estilo: o nome tecnico vira o titulo, uma vez so
    sem = fap.CARACTERES.replace('0123456789', '')
    rotas = [_servir_fonte(fap.fonte(ps='Inventada-Bold', caracteres=sem)), _servido(_fonte_sem_familia)]
    with _tela(pw, job, rotas=rotas) as (_srv, _e, pg):
        c = pg.evaluate(JS_FONTE)[0]
        assert c['titulo'] == 'Inventada-Bold' and c['texto'].count('Inventada-Bold') == 1 and c['rotulos'] == 0, c
        assert c['amostra'] == 'Aa Bb Cc' and c['notas'] == ['Esta fonte não tem números.'], c
        faces = _faces(pg, '#' + c['id'])
        assert faces and all(faces), faces


# ------------------------------------------------------------------ 1.8 a etiqueta
JS_SEM_ROLAGEM = '''() => { const n = document.getElementById("lido-formatos"), t = n.querySelector(".formatos-tabela");
    return [n.scrollWidth, n.clientWidth, t ? t.scrollWidth : 0, t ? t.clientWidth : 0,
            document.documentElement.scrollWidth, window.innerWidth]; }'''
JS_ETIQUETAS = '''() => Array.from(document.querySelectorAll("#lido-formatos .cel-estado .chip")).map(c => {
  const td = c.closest("td"), r = c.getBoundingClientRect(), q = td.getBoundingClientRect();
  return {texto: c.textContent, linhas: c.getClientRects().length, alto: r.height,
          linha: parseFloat(getComputedStyle(c).lineHeight),
          cabe: r.right <= q.right && c.scrollWidth <= c.clientWidth};
})'''


def _tres_faltas(dados):
    """A etiqueta mais longa: spec, tipo e giro na mesma linha (a pagina poe o giro)."""
    linhas = ((dados.get('lido') or {}).get('specs') or {}).get('linhas') or []
    linhas[0]['faltam'] = ['spec', 'tipo']


@pytest.mark.parametrize('largura', [1280, 1000])
def test_etiqueta_numa_linha_sem_rolagem_lateral(job_csv, pw, largura):
    for rotas in ([], [_servido(_tres_faltas)]):
        with _tela(pw, job_csv, janela=(largura, 800), rotas=rotas) as (_srv, _e, pg):
            etiquetas = pg.evaluate(JS_ETIQUETAS)
            assert etiquetas and all(x['texto'].startswith('Falta: spec') for x in etiquetas), etiquetas
            if rotas:
                assert etiquetas[0]['texto'] == 'Falta: spec, tipo, giro', etiquetas
            assert all(x['cabe'] and x['alto'] < 2 * x['linha'] for x in etiquetas), etiquetas
            larguras = pg.evaluate(JS_SEM_ROLAGEM)
            assert larguras[0] <= larguras[1] and larguras[2] <= larguras[3] and larguras[4] <= larguras[5], larguras


# ------------------------------------------------------------------ revisao da F6
JS_TRANSBORDO = '''() => Array.from(document.querySelectorAll("#lido-formatos td.cel-spec")).flatMap(td => {
  const borda = td.getBoundingClientRect().right;
  return Array.from(td.querySelectorAll("*")).filter(n => n.getClientRects().length > 0)
    .map(n => [n.className || n.tagName, n.textContent.slice(0, 40), n.getBoundingClientRect().right - borda])
    .filter(x => x[2] > 0.5);
})'''


@pytest.mark.parametrize('largura', [1280, 1000])
def test_valor_com_leituras_cabe_na_celula_da_spec(job_diverg, pw, largura):
    # a 1000 px a Spec tem 88 px: os botoes da linha com valor de escolha quebram a linha e cabem na celula
    with _tela(pw, job_diverg, janela=(largura, 800)) as (_srv, _e, pg):
        assert pg.evaluate('() => document.querySelectorAll("#lido-formatos td.cel-spec .spec-avulso button").length')
        assert pg.evaluate(JS_TRANSBORDO) == []
        larguras = pg.evaluate(JS_SEM_ROLAGEM)
        assert larguras[0] <= larguras[1] and larguras[2] <= larguras[3] and larguras[4] <= larguras[5], larguras


JS_LINHAS_COM_BOTAO = '''() => Array.from(document.querySelectorAll("#lido-formatos tbody > tr"))
  .map(tr => [tr.dataset.grupo, !!tr.querySelector("button.spec-confirmar-linha:not(:disabled)")])'''
JS_FOCO_NA_TABELA = '''() => { const a = document.activeElement, tr = a.closest("#lido-formatos tbody > tr");
  return [a.classList.contains("spec-confirmar-linha") ? "confirmar" : a.classList.contains("chip") ? "chip" : a.id,
          tr ? tr.dataset.grupo : null]; }'''


def _confirmar_da_linha(pg, grupo):
    pg.evaluate('''g => { const tr = Array.from(document.querySelectorAll("#lido-formatos tbody > tr"))
        .find(t => t.dataset.grupo === g); const b = tr.querySelector("button.spec-confirmar-linha");
        b.focus(); b.click(); }''', grupo)
    _janela_sim(pg)


def _so_as_linhas_com_spec(dados):
    """Como o servidor faz com a linha do formato da folha fora do briefing: confirmada, ela some da tabela."""
    specs = (dados.get('lido') or {}).get('specs') or {}
    specs['linhas'] = [x for x in specs.get('linhas') or [] if (x.get('spec') or {}).get('a_confirmar')]


def test_foco_depois_do_confirmar_da_linha(base, pw, tmp_path):
    job, _f = ajt.copia(base, 'novo', tmp_path)
    # a ultima linha com "Confirmar": o foco vai ao "Confirmar" de uma linha de cima; na ultima que sobra, a etiqueta
    with _tela(pw, job) as (_srv, _e, pg):
        linhas = pg.evaluate(JS_LINHAS_COM_BOTAO)
        assert sum(1 for _g, b in linhas if b) >= 2, linhas
        while True:
            linhas = pg.evaluate(JS_LINHAS_COM_BOTAO)
            com = [g for g, b in linhas if b]
            if not com:
                break
            grupo = com[-1]
            _confirmar_da_linha(pg, grupo)
            foco = pg.evaluate(JS_FOCO_NA_TABELA)
            if len(com) > 1:
                grupos = [g for g, _b in linhas]
                assert foco[0] == 'confirmar' and grupos.index(foco[1]) < grupos.index(grupo), (foco, linhas)
            else:
                assert foco == ['chip', grupo], (foco, linhas)
    # a linha confirmada que some da tabela: o foco vai ao "Confirmar" da linha que vinha logo depois dela
    job2, _f = ajt.copia(base, 'novo', tmp_path / 'some')
    with _tela(pw, job2, rotas=[_servido(_so_as_linhas_com_spec)]) as (_srv, _e, pg):
        linhas = pg.evaluate(JS_LINHAS_COM_BOTAO)
        com = [g for g, b in linhas if b]
        assert len(com) >= 2 and linhas[0] == [com[0], True], linhas
        _confirmar_da_linha(pg, com[0])
        assert com[0] not in [g for g, _b in pg.evaluate(JS_LINHAS_COM_BOTAO)]
        assert pg.evaluate(JS_FOCO_NA_TABELA) == ['confirmar', com[1]]


JS_PREVIAS = '''() => Array.from(document.querySelectorAll("#lido-quadros .quadro-previa")).map(c => {
  const m = c.querySelector(".mini-palco"); return [m.getBoundingClientRect().height, c.clientHeight]; })'''


def test_previa_da_prancheta_segue_a_janela_e_o_alto_contraste(base, pw, tmp_path):
    job, _ids = ajt.copia(base, 'relato', tmp_path)
    with _tela(pw, job) as (_srv, _e, pg):
        previas = pg.evaluate(JS_PREVIAS)
        assert previas and all(m <= c + 0.5 for m, c in previas) and max(m for m, _c in previas) > 120, previas
        pg.evaluate('() => document.querySelector("#lido-quadros [data-quadro]").focus()')
        quadro = pg.evaluate('() => document.activeElement.dataset.quadro')
        # a janela mais estreita: a caixa fica com 120 px, e a previa cabe nela
        pg.set_viewport_size({'width': 1280, 'height': 800})
        apag.esperar(pg, '() => { const c = document.querySelector("#lido-quadros .quadro-previa"); '
                         'return c && c.clientHeight <= 120 ? "1" : ""; }')
        apag.esperar(pg, '() => Array.from(document.querySelectorAll("#lido-quadros .quadro-previa")).every(c => '
                         'c.querySelector(".mini-palco").getBoundingClientRect().height <= c.clientHeight + 0.5) '
                         '? "1" : ""')
        assert pg.evaluate('() => document.activeElement.dataset.quadro') == quadro
        # e larga de novo: a previa volta a crescer
        pg.set_viewport_size({'width': JANELA[0], 'height': JANELA[1]})
        apag.esperar(pg, '() => Math.max(...Array.from(document.querySelectorAll("#lido-quadros .mini-palco"))'
                         '.map(m => m.getBoundingClientRect().height)) > 120 ? "1" : ""')
        previas = pg.evaluate(JS_PREVIAS)
        assert all(m <= c + 0.5 for m, c in previas), previas
        # o alto contraste tira a sombra: o cartao, a caixa da frase do topo e a lista dos escritos ganham a borda
        pg.emulate_media(forced_colors='active')
        bordas = pg.evaluate('''() => [document.querySelector("#lido-quadros .quadro"),
            document.querySelector("#lido-specs .resumo-spec"), document.getElementById("digitados-lista-bloco")]
            .map(n => n ? getComputedStyle(n).borderTopStyle : "falta")''')
        assert bordas == ['solid', 'solid', 'solid'], bordas


def _sem_spec_nem_tipo(dados):
    """A linha sem valor de spec nem tipo a escolher (o formato de teste do job sem folha): so a pagina ve."""
    for x in ((dados.get('lido') or {}).get('specs') or {}).get('linhas') or []:
        x['spec'] = {'lote': [], 'avulsos': [], 'a_confirmar': 0, 'confirmados': 0}
        x['tipo'] = {'escolhe': False, 'tipos': [], 'texto': '', 'da_folha': False}
        x['faltam'] = [f for f in x.get('faltam') or [] if f not in (te.FALTA_SPEC, te.FALTA_TIPO)]


def test_job_sem_folha_com_formato_escrito(base, pw, tmp_path):
    job, _f = ajt.copia(base, 'sem-folha', tmp_path)
    with _tela(pw, job, rotas=[_servido(_sem_spec_nem_tipo)]) as (_srv, _e, pg):
        apag.valor(pg, '#digitados-campo', '728x90')
        pg.evaluate('() => document.getElementById("digitados-acrescentar").click()')
        _janela_sim(pg)
        r = pg.evaluate('''() => ({topo: document.getElementById("lido-specs").innerText.trim(),
            linhas: document.querySelectorAll("#lido-formatos tbody > tr").length,
            spec: Array.from(document.querySelectorAll("#lido-formatos td.cel-spec")).map(td => td.textContent),
            tipo: Array.from(document.querySelectorAll("#lido-formatos td.cel-tipo")).map(td => td.textContent)})''')
        # sem folha, a frase do topo diz; a celula da spec fica vazia e a do tipo diz que nao ha escolha
        assert r['topo'] == 'O job não tem folha de spec.' and r['linhas'] == 1, r
        assert r['spec'] == [''] and r['tipo'] == ['Nada a escolher'], r


def _duas_leituras_e_um_no_lote(dados):
    """Dois valores com mais de uma leitura e um so no lote (os outros do lote passam a esperar a medida)."""
    lista = dados['lido']['specs']['lista']
    dif = next(v for v in lista if not v['em_lote'] and v['leituras'])
    lote = [v for v in lista if v['em_lote']]
    lote[0]['em_lote'], lote[0]['leituras'] = False, [dict(x) for x in dif['leituras']]
    for v in lote[2:]:
        v['em_lote'] = False


def _leitura_na_linha_geral(dados):
    lista = dados['lido']['specs']['lista']
    next(v for v in lista if not v['em_lote'] and v['leituras'])['grupo'] = 'geral'


def test_frases_do_topo_no_plural_na_linha_geral_e_com_um_valor(job_diverg, pw):
    with _tela(pw, job_diverg, rotas=[_servido(_duas_leituras_e_um_no_lote)]) as (_srv, _e, pg):
        r = pg.evaluate(JS_RESUMO)
        assert r['linhas'][:2] == ['1 valor de spec espera a sua confirmação.',
                                   'Mais 2 valores têm mais de uma leitura. Escolha o que vale na tabela.'], r
        assert pg.evaluate('() => { const b = document.getElementById("spec-lote-confirmar"); '
                           'return [b.textContent, b.getAttribute("aria-label")]; }') == \
            ['Confirmar o valor', 'Confirmar o valor, 1 valor de spec']
    with _tela(pw, job_diverg, rotas=[_servido(_leitura_na_linha_geral)]) as (_srv, _e, pg):
        r = pg.evaluate(JS_RESUMO)
        assert r['linhas'][1] == 'Mais 1 valor tem mais de uma leitura. Escolha o que vale na tabela.', r


def test_fonte_sem_letras_e_sem_maiusculas(base, pw, tmp_path):
    job, _f = ajt.copia(base, 'novo', tmp_path)
    for caracteres, amostra, nota in (('0123456789 .,', '0123', 'Esta fonte não tem letras.'),
                                       ('abcdefghijklmnopqrstuvwxyz0123456789 .,', 'abcde 0123',
                                        'Esta fonte não tem letras maiúsculas.')):
        with _tela(pw, job, rotas=[_servir_fonte(fap.fonte(caracteres=caracteres))]) as (_srv, _e, pg):
            c = pg.evaluate(JS_FONTE)[0]
            assert c['amostra'] == amostra and c['notas'] == [nota], c
