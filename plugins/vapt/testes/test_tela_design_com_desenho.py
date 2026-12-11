# -*- coding: utf-8 -*-
"""F4 da critica da tela de 10/12 (0.32.0), "Design system com previa".

- Cada botao de Tamanho tem um desenho: cada peca da funcao num formato estreito, em pe (1:3, 2/3 da area do KV), e
  num largo, deitado (3:1, 3/2 da area). A escala da regra e a conta do motor (vapt.derivacao.escala.escala), e o
  desenho segue as forcas do solver (decisao do Duda em 11/12): o lado que nao sangra fica dentro da peca, o que sangra
  continua passando da borda, o conteudo fica com pelo menos a fracao forte da regra, a ancora e a margem do KV seguram
  a imagem e o grafismo soltos no tamanho de contain, e o tracejado mostra que a regra pedia mais (3.1 e 3.2; revisoes
  da 0.32.0). A imagem e o grafismo com parte solta levam a nota do limite.
- Os 8 tamanhos ficam a vista. A explicacao de qualquer um aparece ao passar o mouse ou o foco, entre o titulo e a
  grade; fora deles, a da regra escolhida. As explicacoes sao as novas do servidor (S11, sim do Duda em 11/12).
- Um cartao aberto por vez, com o que falta dito no cartao fechado (3.3). O foco volta ao botao escolhido quando a
  lista e refeita, e a grade nao pula ao passar o mouse.
- A frase da ancora aparece uma vez, no alto do passo, e nao mais em cada cartao (3.4).
Tudo sintetico: o KV da diagonal (sinteticos.kv_diagonal), com o titulo pronto, o texto de apoio so com a regra e as
outras funcoes sem nada.
"""
import math
import re
from pathlib import Path

import pytest

from apoio import diagonal as adia
from apoio import estado_da_tela as aest
from apoio import jobs_da_tela as ajt
from apoio import job as ajob
from apoio import pagina as apag
from sinteticos import kv_diagonal as KD
from vapt import limites
from vapt.briefing import modelo as mb
from vapt.chromium import navegador
from vapt.derivacao import elementos as el_motor
from vapt.derivacao import escala as esc
from vapt.derivacao import solver
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts
from vapt.vocabulario import funcoes_de_camada as vf
from vapt.vocabulario import regras_de_escala as vreg

TELA_JS = Path(__file__).resolve().parents[1] / 'tela' / 'tela.js'
PROIBIDOS = ('—', '–', '_', 'grupo', 'raiz', 'contain', 'cover', 'motor')
ANCORA = 'A âncora é o ponto do elemento que fica preso quando o formato muda. O lugar dele já vem do KV.'
LEGENDA = ('Os desenhos mostram o elemento num formato estreito e menor que o KV, em pé, e num largo e maior, '
           'deitado. Quando o elemento fica menor que a regra, o tracejado mostra que ela pedia mais.')
NOTA = 'A parte que não encosta na borda do KV não passa do tamanho de Cabe inteiro na peça.'
ESCOLHA = 'Escolha uma regra. Passe o mouse num desenho para ler o que ela faz.'
# os quadros do desenho: (largura / altura, area / area do KV)
QUADROS = ((1 / 3, 2 / 3), (3, 3 / 2))

CARTOES = '''() => Array.from(document.querySelectorAll("#resumo-design .funcao-ds")).map(a => ({
    chave: a.dataset.chave, aberto: a.querySelector(".funcao-ds-topo").getAttribute("aria-expanded"),
    corpo: !a.querySelector(".funcao-ds-corpo").hidden, estado: a.querySelector(".decisao-estado").textContent}))'''
# os dois quadros e os dois elementos de cada desenho, em unidades do KV (o viewBox do svg)
DESENHOS = '''(k) => { const a = document.querySelector('#resumo-design [data-chave="' + k + '"]');
    const n = r => ["x", "y", "width", "height"].map(c => Number(r.getAttribute(c)));
    return Array.from(a.querySelectorAll("button[data-regra]")).map(b => ({
        regra: b.dataset.regra, nome: b.querySelector(".regra-nome").textContent,
        pressionado: b.getAttribute("aria-pressed"),
        descrito: (document.getElementById(b.getAttribute("aria-describedby")) || {}).textContent,
        title: b.title,
        quadros: Array.from(b.querySelectorAll("rect.desenho-quadro")).map(n),
        elementos: Array.from(b.querySelectorAll("rect.desenho-elemento")).map(n),
        pedidos: Array.from(b.querySelectorAll("rect.desenho-pedido")).map(n)})); }'''
EXPLICA = '(k) => document.querySelector(\'#resumo-design [data-chave="\' + k + \'"] .explica-regra\').textContent'


def _fonte(nome):
    m = re.search(r'\n  function %s\(.*?\n  }\n' % nome, TELA_JS.read_text(encoding='utf-8'), re.S)
    assert m, nome
    return m.group(0)


def test_escala_do_desenho_e_a_conta_do_motor(pw):
    """A pagina refaz a conta de cada regra so para o desenho. Ela tem de bater com a do motor, regra por regra."""
    src = _fonte('escalaDaRegra')
    assert re.findall(r"regra === '(\w+)'", src) == list(vreg.IDS)
    mestres = ((1080, 1920), (1920, 1080), (1000, 1000), (540, 960))
    alvos = ((300, 600), (970, 250), (1080, 1080), (160, 600), (1920, 1080), (623.5, 1870.6))
    casos = [[r, m, f] for r in vreg.IDS for m in mestres for f in alvos]
    navegador.apontar_playwright()
    nav = apag.lancar(pw)
    try:
        pg = nav.new_page()
        feito = pg.evaluate('([src, casos]) => { const f = new Function(src + "; return escalaDaRegra;")();'
                            ' return casos.map(c => f(c[0], c[1][0], c[1][1], c[2][0], c[2][1])); }', [src, casos])
        # a regra que a pagina nao conhece nao desenha nada
        assert pg.evaluate('(src) => new Function(src + "; return escalaDaRegra;")()("outra", 1, 1, 1, 1)', src) is None
    finally:
        nav.close()
    for (r, m, f), g in zip(casos, feito):
        assert math.isclose(g, esc.escala(r, m, f), rel_tol=1e-12), (r, m, f, g)


def test_listas_do_desenho_sao_as_do_motor():
    """O desenho acha o que nao sangra e o que e conteudo com listas escritas no tela.js: elas tem de dar o mesmo que
    o motor (elementos.CLASSES_SEM_SANGRIA e solver.conteudo_da_derivacao), funcao por funcao."""
    fonte = TELA_JS.read_text(encoding='utf-8')
    lista = lambda nome: re.findall(r"'(\w+)'", re.search(r'const %s = \[(.*?)\];' % nome, fonte).group(1))  # noqa
    sem, de_conteudo = lista('CLASSES_SEM_SANGRIA'), lista('FUNCOES_DE_CONTEUDO')
    assert tuple(sem) == tuple(el_motor.CLASSES_SEM_SANGRIA)
    for f in vf.IDS:
        classe = mb.CLASSES.get(f)
        assert (classe in sem or f in de_conteudo) == solver.conteudo_da_derivacao({'classe': classe, 'funcao': f}), f


@pytest.fixture(scope='module')
def modelo_diagonal(tmp_path_factory):
    aest.sem_isolador()
    with aest.hora_parada():
        j = KD.criar_job(tmp_path_factory.mktemp('design-desenho'), aest.FORMATOS)
    return j


def _design_pela_metade(funcoes):
    """O titulo pronto, o texto de apoio so com a regra, as outras funcoes sem nada."""
    p2 = adia.passo_2_diagonal(funcoes)
    titulo = p2['design']['titulo']
    p2['design'] = {'titulo': titulo, 'texto_de_apoio': {'regra': 'raiz_area', 'x': None, 'y': None}}
    return p2


def _elementos(palco, camadas, funcao, tol):
    """Os elementos da funcao no KV como o motor os ve: a caixa cortada no quadro do KV e os lados que sangram
    (vapt.derivacao.elementos; texto e marca nunca sangram). No KV da diagonal cada camada e a raiz dela, entao cada
    camada e um elemento. conteudo: solver.conteudo_da_derivacao."""
    W, H = palco['largura'], palco['altura']
    classe = mb.CLASSES.get(funcao)
    sem = classe in el_motor.CLASSES_SEM_SANGRIA
    out = []
    for p in palco['pecas']:
        if p['camada'] not in camadas or not p.get('caixa'):
            continue
        rc = p.get('recorte') or [0, 0, W, H]
        k = [max(p['caixa'][0], rc[0], 0), max(p['caixa'][1], rc[1], 0), min(p['caixa'][2], rc[2], W),
             min(p['caixa'][3], rc[3], H)]
        if k[2] <= k[0] or k[3] <= k[1]:
            continue
        sg = {'esq': k[0] <= tol, 'topo': k[1] <= tol, 'dir': k[2] >= W - tol, 'base': k[3] >= H - tol}
        out.append((k, {lado: v and not sem for lado, v in sg.items()}))
    return out, solver.conteudo_da_derivacao({'classe': classe, 'funcao': funcao})


def _eixo(c0, e, total, f, fr, a, b):
    """Os limites de um eixo com o ponto da ancora preso: as obrigatorias (a peca e a sangria), a margem do KV (media)
    e o que cabe sem a ancora."""
    P = (c0 + fr * e) / total * f
    lim = {'min': 0.0, 'max': math.inf, 'margem': math.inf, 'cabe': math.inf if (a or b) else f / e, 'P': P}
    for ativo, t, sangra in ((fr > 0, P / fr / e if fr > 0 else 0, a), (fr < 1, (f - P) / (1 - fr) / e if fr < 1 else 0, b)):
        if not ativo:
            continue
        if sangra:
            lim['min'] = max(lim['min'], t)
        else:
            lim['max'] = min(lim['max'], t)
            lim['margem'] = min(lim['margem'], f / total)
    return lim


def _inicio(lim, tam, f, fr, a, b):
    lo = max(-math.inf if a else 0.0, f - tam if b else -math.inf)
    hi = min(0.0 if a else math.inf, math.inf if b else f - tam)
    x = lim['P'] - fr * tam
    return lo if lo > hi else min(hi, max(lo, x))


def _esperado(palco, elementos, conteudo, regra, fx, fy):
    """O desenho de uma regra, calculado aqui sem a pagina: os dois quadros, cada elemento e o tracejado."""
    W, H = palco['largura'], palco['altura']
    forte = limites.valor('derivacao.escala_conteudo_forte_da_regra')
    lado = math.sqrt(W * H)
    qs = [(lado * math.sqrt(a * r), lado * math.sqrt(a / r)) for r, a in QUADROS]
    vao, alto = lado * 0.22, max(q[1] for q in qs)
    quadros, saida, pedidos, x = [], [], [], 0.0
    for wf, hf in qs:
        y = (alto - hf) / 2
        quadros.append([x, y, wf, hf])
        sr = esc.escala(regra, (W, H), (wf, hf))
        for c, sg in elementos:
            ew, eh = c[2] - c[0], c[3] - c[1]
            lx = _eixo(c[0], ew, W, wf, fx, sg['esq'], sg['dir'])
            ly = _eixo(c[1], eh, H, hf, fy, sg['topo'], sg['base'])
            mn, mx = max(lx['min'], ly['min']), min(lx['max'], ly['max'])
            s = min(sr, lx['margem'], ly['margem'])
            if conteudo:
                s = max(s, forte * sr)
            s = max(s, mn)
            if s > mx:
                s = max(mn, min(s, lx['cabe'], ly['cabe'])) if conteudo else max(mn, mx)
            saida.append([x + _inicio(lx, ew * s, wf, fx, sg['esq'], sg['dir']),
                          y + _inicio(ly, eh * s, hf, fy, sg['topo'], sg['base']), ew * s, eh * s])
            if s < sr * (1 - 1e-9):
                pedidos.append([x + lx['P'] - fx * ew * sr, y + ly['P'] - fy * eh * sr, ew * sr, eh * sr])
        x += wf + vao
    return quadros, saida, pedidos


def _perto(a, b):
    return len(a) == len(b) and all(math.isclose(u, v, rel_tol=1e-7, abs_tol=1e-6) for x, y in zip(a, b)
                                     for u, v in zip(x, y))


def _confere_desenhos(ds, palco, elementos, conteudo, fx, fy):
    for d in ds:
        q, e, p = _esperado(palco, elementos, conteudo, d['regra'], fx, fy)
        assert _perto(d['quadros'], q), (d['regra'], d['quadros'], q)
        assert _perto(d['elementos'], e), (d['regra'], d['elementos'], e)
        assert _perto(d['pedidos'], p), (d['regra'], d['pedidos'], p)


def test_passo_3_com_desenho_e_um_cartao_por_vez(pw, modelo_diagonal, tmp_path):
    job = ajob.copiar_job(modelo_diagonal, tmp_path)
    conteudo = te.montar(job)
    srv = ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo))
    srv.__enter__()
    try:
        fams = {gid: {'versao': None, 'confirmada': False, 'edicoes': []} for gid in conteudo['familias']}
        corpo = dict({'job_id': srv.job_id, 'laudo_sha256': srv.laudo_sha256, 'familias': fams},
                     **_design_pela_metade(modelo_diagonal['funcoes']))
        tr.gravar(job, corpo, job_id=srv.job_id, laudo_atual=srv.laudo_sha256, origem=srv.origem_rascunho)
        srv.estado = conteudo['recarregar']()
        navegador.apontar_playwright()
        nav = apag.lancar(pw)
        try:
            pg = apag.Pagina.abrir(nav, srv, janela=(1280, 800), passo='design').pg
            # um cartao aberto (aria-expanded), o corpo dos outros escondido, e o que falta dito no fechado (3.3)
            cartoes = {c['chave']: c for c in pg.evaluate(CARTOES)}
            assert [c['aberto'] for c in cartoes.values()].count('true') == 1, cartoes
            assert all((c['aberto'] == 'true') == c['corpo'] for c in cartoes.values()), cartoes
            assert cartoes['ftitulo']['estado'] == '1 camada, pronta', cartoes
            assert cartoes['ftexto_de_apoio']['estado'] == '1 camada, falta a âncora', cartoes
            assert cartoes['ffundo']['estado'].endswith(', faltam o tamanho e a âncora'), cartoes
            # a frase da ancora e a legenda dos desenhos, uma vez so, no alto do passo (3.4)
            texto = pg.evaluate('() => document.getElementById("resumo-design").innerText')
            assert texto.count(ANCORA) == 1 and texto.count(LEGENDA) == 1, texto
            assert not pg.evaluate('() => document.querySelector("#resumo-design .ancora-explica")')
            assert not any(x in texto for x in PROIBIDOS), texto
            # abre o titulo: ele fica aberto, o de antes fecha, o foco fica no topo e o cartao fica a vista
            apag.clicar(pg, '#resumo-design [data-chave="ftitulo"] .funcao-ds-topo')
            cartoes = {c['chave']: c for c in pg.evaluate(CARTOES)}
            assert [k for k, c in cartoes.items() if c['aberto'] == 'true'] == ['ftitulo'], cartoes
            assert [k for k, c in cartoes.items() if c['corpo']] == ['ftitulo'], cartoes
            assert pg.evaluate('() => document.activeElement.closest("[data-chave]").dataset.chave') == 'ftitulo'
            assert pg.evaluate('''() => { const l = document.getElementById("resumo-design").getBoundingClientRect();
                const c = document.querySelector('[data-chave="ftitulo"]').getBoundingClientRect();
                return c.top >= l.top - 1 && c.bottom <= l.bottom + 1; }'''), 'o cartao aberto fica a vista'
            # os 8 tamanhos a vista, cada um com o desenho dos dois quadros (3.2)
            ds = pg.evaluate(DESENHOS, 'ftitulo')
            assert [d['regra'] for d in ds] == list(vreg.IDS)
            assert [d['nome'] for d in ds] == [vreg.ROTULO[r][0].upper() + vreg.ROTULO[r][1:] for r in vreg.IDS]
            assert [d['pressionado'] for d in ds].count('true') == 1
            assert {d['regra'] for d in ds if d['pressionado'] == 'true'} == {KD.USADAS['titulo'][0]}
            palco = srv.estado['funcoes']['palco_kv']
            tol = limites.valor('derivacao.enquadramento_tolerancia_px')
            W, H = palco['largura'], palco['altura']
            camadas = lambda f: {int(k) for k, v in modelo_diagonal['funcoes'].items() if v == f}  # noqa: E731
            els_titulo, conteudo = _elementos(palco, camadas('titulo'), 'titulo', tol)
            assert len(els_titulo) == 1 and conteudo
            # o titulo (texto, preso pela esquerda e pelo topo): o desenho e o calculado aqui, elemento por elemento
            _confere_desenhos(ds, palco, els_titulo, conteudo, 0, 0)
            por = {d['regra']: d for d in ds}
            # o conteudo fica com pelo menos a fracao forte da regra quando cabe, e o tracejado aparece (cover no
            # estreito: a margem do KV pediria menos)
            forte = limites.valor('derivacao.escala_conteudo_forte_da_regra')
            ew = els_titulo[0][0][2] - els_titulo[0][0][0]
            for d in ds:
                for q, e in zip(d['quadros'], d['elementos']):
                    sr = esc.escala(d['regra'], (W, H), (q[2], q[3]))
                    assert e[2] / ew >= forte * sr - 1e-9 or e[2] / ew >= q[2] / ew - 1e-9, d
            assert por['cover']['pedidos'], por['cover']
            # o titulo e conteudo: sem a nota do limite
            assert not pg.evaluate('() => document.querySelector(\'[data-chave="ftitulo"] .nota-parte-solta\')')
            for d in ds:
                assert len(d['quadros']) == 2 and len(d['elementos']) == 2, d
                (qe, ql) = d['quadros']
                # os quadros: estreito em pe (1:3) com 2/3 da area do KV, largo deitado (3:1) com 3/2 da area
                assert math.isclose(qe[3] / qe[2], 3, rel_tol=1e-9) and math.isclose(ql[2] / ql[3], 3, rel_tol=1e-9)
                assert math.isclose(qe[2] * qe[3], W * H * 2 / 3, rel_tol=1e-9)
                assert math.isclose(ql[2] * ql[3], W * H * 3 / 2, rel_tol=1e-9)
                # o texto nunca passa da peca: cada elemento fica dentro do quadro dele
                for q, e in zip(d['quadros'], d['elementos']):
                    assert e[0] >= q[0] - 1e-6 and e[1] >= q[1] - 1e-6, d
                    assert e[0] + e[2] <= q[0] + q[2] + 1e-6 and e[1] + e[3] <= q[1] + q[3] + 1e-6, d
                # a explicacao de cada botao esta ligada a ele (aria-describedby), sem title repetido
                assert d['descrito'] == vreg.TEXTO[d['regra']] and not d['title'], d
            # pela area e tamanho fixo ja nao saem iguais
            assert not _perto(por['raiz_area']['elementos'] + por['raiz_area']['pedidos'],
                              por['constante']['elementos'] + por['constante']['pedidos'])
            # o grafismo (duas camadas que sangram) e o fundo (sangra dos quatro lados), sem ancora: a sugerida
            for f, chave in (('grafismo', 'fgrafismo'), ('fundo', 'ffundo')):
                apag.clicar(pg, '#resumo-design [data-chave="%s"] .funcao-ds-topo' % chave)
                sx, sy = pg.evaluate('(k) => { const b = document.querySelector(\'[data-chave="\' + k + \'"] '
                                     '.ponto.sugerido\'); return b ? [b.dataset.x, b.dataset.y] : null; }', chave)
                fr = {'esquerda': 0, 'centro': 0.5, 'direita': 1, 'topo': 0, 'meio': 0.5, 'base': 1}
                els, conteudo = _elementos(palco, camadas(f), f, tol)
                assert els and any(any(sg.values()) for _c, sg in els) and not conteudo, els
                dsf = pg.evaluate(DESENHOS, chave)
                _confere_desenhos(dsf, palco, els, conteudo, fr[sx], fr[sy])
                # a nota do limite: no grafismo, com lado solto; no fundo, que sangra dos quatro lados, nao
                nota = pg.evaluate('(k) => { const n = document.querySelector(\'[data-chave="\' + k + \'"] '
                                   '.nota-parte-solta\'); return n && !n.closest("[hidden]") ? n.textContent : null; }',
                                   chave)
                assert nota == (NOTA if f == 'grafismo' else None), (f, nota)
                # as obrigatorias, sem a conta da pagina: o lado que nao sangra fica dentro do quadro, o que sangra
                # chega na borda ou passa dela (os elementos vem quadro a quadro, na ordem dos elementos)
                for d in dsf:
                    for i, e in enumerate(d['elementos']):
                        q, (_c, sg) = d['quadros'][i // len(els)], els[i % len(els)]
                        for lado, dentro, borda in (('esq', e[0] >= q[0] - 1e-6, e[0] <= q[0] + 1e-6),
                                                    ('topo', e[1] >= q[1] - 1e-6, e[1] <= q[1] + 1e-6),
                                                    ('dir', e[0] + e[2] <= q[0] + q[2] + 1e-6,
                                                     e[0] + e[2] >= q[0] + q[2] - 1e-6),
                                                    ('base', e[1] + e[3] <= q[1] + q[3] + 1e-6,
                                                     e[1] + e[3] >= q[1] + q[3] - 1e-6)):
                            assert (borda if sg[lado] else dentro), (f, d['regra'], i, lado, e, q)
                if f == 'fundo':
                    # o fundo cobre os dois quadros em qualquer regra, como no motor (a sangria e obrigatoria)
                    for d in dsf:
                        for q, e in zip(d['quadros'], d['elementos']):
                            assert e[0] <= q[0] + 1e-6 and e[1] <= q[1] + 1e-6, d
                            assert e[0] + e[2] >= q[0] + q[2] - 1e-6 and e[1] + e[3] >= q[1] + q[3] - 1e-6, d
            apag.clicar(pg, '#resumo-design [data-chave="ftitulo"] .funcao-ds-topo')
            # a grade nao pula ao passar o mouse nas 8 regras, a 1280 e a 1024
            for janela in ((1280, 800), (1024, 768)):
                pg.set_viewport_size({'width': janela[0], 'height': janela[1]})
                topo_da_grade = '() => document.querySelector(\'[data-chave="ftitulo"] .regras\').getBoundingClientRect().top'
                antes = pg.evaluate(topo_da_grade)
                for r in vreg.IDS:
                    pg.hover('#resumo-design [data-chave="ftitulo"] button[data-regra="%s"]' % r)
                    assert pg.evaluate(EXPLICA, 'ftitulo') == vreg.TEXTO[r]
                    assert abs(pg.evaluate(topo_da_grade) - antes) < 0.5, (janela, r)
                pg.mouse.move(2, 2)
            pg.set_viewport_size({'width': 1280, 'height': 800})
            # a explicacao: a da regra escolhida; ao passar o mouse ou o foco, a do botao; depois volta (S11)
            assert pg.evaluate(EXPLICA, 'ftitulo') == vreg.TEXTO[KD.USADAS['titulo'][0]]
            pg.hover('#resumo-design [data-chave="ftitulo"] button[data-regra="largura"]')
            assert pg.evaluate(EXPLICA, 'ftitulo') == vreg.TEXTO['largura']
            pg.mouse.move(2, 2)
            assert pg.evaluate(EXPLICA, 'ftitulo') == vreg.TEXTO[KD.USADAS['titulo'][0]]
            pg.focus('#resumo-design [data-chave="ftitulo"] button[data-regra="cover"]')
            assert pg.evaluate(EXPLICA, 'ftitulo') == vreg.TEXTO['cover']
            # com o foco num botao, o mouse que passa por outro e sai devolve a explicacao do botao com foco
            pg.hover('#resumo-design [data-chave="ftitulo"] button[data-regra="altura"]')
            assert pg.evaluate(EXPLICA, 'ftitulo') == vreg.TEXTO['altura']
            pg.mouse.move(2, 2)
            assert pg.evaluate(EXPLICA, 'ftitulo') == vreg.TEXTO['cover']
            # o topo do cartao aberto nao fecha nada
            assert pg.evaluate('() => document.querySelector(\'[data-chave="ftitulo"] .funcao-ds-topo\')'
                               '.getAttribute("aria-disabled")') == 'true'
            # a funcao sem regra pede a escolha; a regra escolhida grava, o cartao segue aberto e diz o que falta
            apag.clicar(pg, '#resumo-design [data-chave="ffundo"] .funcao-ds-topo')
            assert pg.evaluate(EXPLICA, 'ffundo') == ESCOLHA
            # pelo teclado: o foco no botao, a barra de espaco escolhe, e o foco fica no botao depois da gravacao e
            # da resposta do servidor (a lista e refeita)
            pg.focus('#resumo-design [data-chave="ffundo"] button[data-regra="cover"]')
            pg.keyboard.press('Space')
            ajt.esperar_gravado(pg)
            apag.esperar(pg, '() => document.activeElement && document.activeElement.dataset.regra === "cover"'
                             ' && document.activeElement.getAttribute("aria-pressed") === "true" ? "1" : ""')
            assert tr.ler(job, tr.laudo_sha256(job))[0]['design']['fundo']['regra'] == 'cover'
            cartoes = {c['chave']: c for c in pg.evaluate(CARTOES)}
            assert cartoes['ffundo']['aberto'] == 'true' and cartoes['ffundo']['corpo'], cartoes
            assert cartoes['ffundo']['estado'].endswith(', falta a âncora'), cartoes
            assert pg.evaluate(EXPLICA, 'ffundo') == vreg.TEXTO['cover']
        finally:
            nav.close()
    finally:
        srv.__exit__(None, None, None)
