# -*- coding: utf-8 -*-
"""Item 7, decisao 222: achatar e esticar um elemento no render (frente B), escrito antes do resto.

Criterios de pronto cobertos aqui (secao 7.2 da spec do item 7, itens 10 a 12):
  - colocar_transformada vai por eixo (sx em x, sy em y): a caixa do alfa no canvas e a esperada, o lado que sangra
    fica sem franja transparente, e sem sx e sy o canvas sai igual ao da funcao de antes, valor por valor;
  - o render completo do packshot com o circulo esticado 1,5 na largura: no master, a caixa dos pixels laranja e a da
    derivacao, a altura nao muda, e fora da caixa velha e da nova os pixels sao os do render sem a edicao;
  - as defesas do render (caixa_fora_da_escala e texto_esticado) so com derivacao forjada; nas derivacoes do oraculo,
    todo elemento sem sx e sy passa na mesma conferencia (o elemento antigo e proporcional).
Tudo sintetico: o PSD do packshot de test_tela_grupo, gerado na hora, e a fonte de autoteste do motor."""
import json
import math
import sys

import pytest

from apoio import derivacao as ap
from apoio import confirmacao as aconf
from apoio import leitura as alei
from apoio import job as ajob
from apoio import grupo as agru
from apoio import material as amat
from apoio import disparo as adis
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.render import derivado
from vapt.render import filho

LARANJA = (200, 90, 40)  # a cor do disco do packshot sintetico (test_tela_grupo._psd_packshot)
PERTO_DA_COR = 40  # numero-neutro: soma das diferencas por canal para o pixel contar como da cor
FOLGA_REAMOSTRAGEM = 3  # numero-neutro: px em volta das caixas que o filtro de reamostragem pode tocar


# ------------------------------------------------------------------ 10. colocar_transformada
def _colocar_antiga(canvas, img, caixa_asset, tr):
    """A funcao de antes da 0.20.0, copiada aqui (s nos dois eixos)."""
    import numpy as np
    from PIL import Image
    s = float(tr['s'])
    ox, oy = (float(v) for v in tr['origem_doc'])
    dx, dy = (float(v) for v in tr['destino'])
    r = tr['recorte_doc']
    sx0, sy0 = max(int(r[0]), int(caixa_asset[0])), max(int(r[1]), int(caixa_asset[1]))
    sx1, sy1 = min(int(math.ceil(r[2])), int(caixa_asset[2])), min(int(math.ceil(r[3])), int(caixa_asset[3]))
    if sx1 <= sx0 or sy1 <= sy0:
        return 0
    recorte = img.crop((sx0 - caixa_asset[0], sy0 - caixa_asset[1], sx1 - caixa_asset[0], sy1 - caixa_asset[1]))
    folga = int(math.ceil(filho.PIXELS_DE_FOLGA / min(s, 1.0)))
    arr = np.pad(np.asarray(recorte), ((folga, folga), (folga, folga), (0, 0)), mode='edge')
    sangra = tr.get('sangra') or {}
    if not sangra.get('topo'):
        arr[:folga] = 0
    if not sangra.get('base'):
        arr[arr.shape[0] - folga:] = 0
    if not sangra.get('esq'):
        arr[:, :folga] = 0
    if not sangra.get('dir'):
        arr[:, arr.shape[1] - folga:] = 0
    base = Image.fromarray(np.ascontiguousarray(arr), 'RGBA')
    X0, Y0 = s * (sx0 - ox) + dx, s * (sy0 - oy) + dy
    X1, Y1 = s * (sx1 - ox) + dx, s * (sy1 - oy) + dy
    cx0, cy0 = max(int(math.floor(X0)), 0), max(int(math.floor(Y0)), 0)
    cx1, cy1 = min(int(math.ceil(X1)), canvas.w), min(int(math.ceil(Y1)), canvas.h)
    if cx1 <= cx0 or cy1 <= cy0:
        return 0
    caixa = ((cx0 - dx) / s + ox - sx0 + folga, (cy0 - dy) / s + oy - sy0 + folga,
             (cx1 - dx) / s + ox - sx0 + folga, (cy1 - dy) / s + oy - sy0 + folga)
    caixa = (max(caixa[0], 0.0), max(caixa[1], 0.0), min(caixa[2], float(base.width)), min(caixa[3], float(base.height)))
    feito = base.convert('RGBa').resize((cx1 - cx0, cy1 - cy0), Image.Resampling.LANCZOS, box=caixa).convert('RGBA')
    return canvas.sobre(np.asarray(feito), cx0, cy0)


def _asset(cor=(220, 30, 30, 255)):
    from PIL import Image
    return Image.new('RGBA', (40, 20), cor)


def _tr(s, destino, sangra=None, **extra):
    t = {'s': s, 'origem_doc': [100.0, 50.0], 'destino': list(destino), 'recorte_doc': [100.0, 50.0, 140.0, 70.0],
         'sangra': dict({'esq': False, 'topo': False, 'dir': False, 'base': False}, **(sangra or {}))}
    t.update(extra)
    return t


def _caixa_do_alfa(canvas, limiar=0.5):
    import numpy as np
    ys, xs = np.nonzero(canvas.A > limiar)
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]


def test_colocar_transformada_vai_por_eixo():
    canvas = filho.Canvas(200, 100)
    filho.colocar_transformada(canvas, _asset(), [100, 50, 140, 70], _tr(1.0, (10.0, 10.0), sx=2.0, sy=1.0))
    assert _caixa_do_alfa(canvas) == pytest.approx([10, 10, 90, 30], abs=1)


def test_colocar_transformada_sem_franja_no_lado_que_sangra():
    canvas = filho.Canvas(200, 100)
    tr = _tr(0.3, (0.0, 0.0), sangra={'esq': True, 'topo': True}, sx=0.3, sy=2.0)
    filho.colocar_transformada(canvas, _asset(), [100, 50, 140, 70], tr)
    assert _caixa_do_alfa(canvas) == pytest.approx([0, 0, 12, 40], abs=1)
    # a borda que sangra (a esquerda e a de cima) fica com o alfa cheio, sem a franja transparente do filtro
    assert float(canvas.A[0:35, 0].min()) == pytest.approx(1.0, abs=1e-6)
    # (na linha de cima, longe da borda direita, que nao sangra e tem a franja)
    assert float(canvas.A[0, 0:6].min()) == pytest.approx(1.0, abs=1e-6)


@pytest.mark.parametrize('s', [0.137, 0.5, 1.0, 1.75, 2.2, 3.333])
@pytest.mark.parametrize('sangra', [{}, {'esq': True, 'base': True}, {'topo': True, 'dir': True}])
def test_colocar_transformada_sem_sx_e_a_de_antes(s, sangra):
    import numpy as np
    from PIL import Image
    rgba = np.zeros((20, 40, 4), np.uint8)
    rgba[..., 0] = np.arange(40, dtype=np.uint8)[None, :] * 6
    rgba[..., 1] = np.arange(20, dtype=np.uint8)[:, None] * 12
    rgba[..., 3] = 255
    rgba[5:9, 10:30, 3] = 90
    img = Image.fromarray(rgba, 'RGBA')
    for destino in ((3.25, 7.5), (-11.0, 0.0), (50.4, 33.3)):
        tr = _tr(s, destino, sangra=sangra)
        novo, velho = filho.Canvas(160, 90), filho.Canvas(160, 90)
        assert filho.colocar_transformada(novo, img, [100, 50, 140, 70], tr) == \
            _colocar_antiga(velho, img, [100, 50, 140, 70], tr)
        assert np.array_equal(novo.C, velho.C) and np.array_equal(novo.A, velho.A)
        # com sx e sy iguais ao s, o mesmo canvas
        dos = filho.Canvas(160, 90)
        filho.colocar_transformada(dos, img, [100, 50, 140, 70], dict(tr, sx=s, sy=s))
        assert np.array_equal(dos.C, velho.C) and np.array_equal(dos.A, velho.A)


# ------------------------------------------------------------------ 12. as defesas, sem job
def _el(eid, caixa, mestre, **tr):
    return {'id': eid, 'caixa': caixa, 'caixa_mestre': mestre, 'transformacao': dict({'s': 1.0}, **tr)}


def test_caixas_conferem_so_no_esticado():
    d = {'elementos': [_el('el1', [0, 0, 300, 100], [0, 0, 100, 100], sx=3.0, sy=1.0),
                       _el('el2', [0, 0, 300, 100], [0, 0, 100, 100])]}
    assert derivado._caixas_conferem(d) == []
    d['elementos'][0]['transformacao']['sy'] = 2.0
    assert derivado._caixas_conferem(d) == ['el1']
    # um pixel de folga (o arredondamento da caixa e da escala)
    d['elementos'][0]['transformacao']['sy'] = 1.0
    d['elementos'][0]['caixa'] = [0, 0, 300, 100.9]
    assert derivado._caixas_conferem(d) == []
    assert 'caixa_fora_da_escala' in derivado.DESCRICOES and 'texto_esticado' in derivado.DESCRICOES


def test_ponto_sem_sx_e_o_de_antes():
    tr = {'s': 1.37, 'origem_doc': [12.5, -3.0], 'destino': [40.25, 7.75]}
    for x, y in ((0.0, 0.0), (113.3, 57.9), (-20.0, 400.0)):
        s = tr['s']
        assert derivado._ponto(tr, x, y) == (s * (x - 12.5) + 40.25, s * (y + 3.0) + 7.75)
    assert derivado._ponto(dict(tr, sx=2.0, sy=0.5), 12.5, -1.0) == (40.25, 8.75)


def test_diagnostico_o_elemento_sem_sx_e_sy_e_proporcional():
    """Nas derivacoes das fixtures do oraculo (test_tela_grupo._derivar com as quatro listas), todo elemento sem sx e
    sy passaria na conferencia da caixa do esticado com sx = sy = s: a premissa de que o elemento antigo e
    proporcional."""
    import oraculo_item7 as oi
    listas = oi._listas(agru.GRUPO, 'el%d' % amat.GARRAFA, 'el%d' % amat.CIRCULO)
    for nome, eds in sorted(listas.items()):
        for fid, d in sorted(agru.derivar(eds).items()):
            assert all('sx' not in e['transformacao'] for e in d['elementos'])
            forjado = {'elementos': [dict(e, transformacao=dict(e['transformacao'], sx=e['transformacao']['s'],
                                                               sy=e['transformacao']['s']))
                                     for e in d['elementos']]}
            assert derivado._caixas_conferem(forjado) == [], (nome, fid)


# ------------------------------------------------------------------ 11 e 12. o job sintetico do packshot
@pytest.fixture(scope='module')
def job_render(tmp_path_factory):
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('esticar-render')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, amat.psd_packshot(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    n = amat.NOMES
    funcoes = {ids[n['fundo']]: 'fundo', ids[n['titulo']]: 'titulo', ids[n['circulo']]: 'grafismo',
               ids[n['garrafa']]: 'sujeito', ids[n['copo']]: 'sujeito'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h) for i, w, h in agru.HORIZONTAIS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'el': {k: 'el%d' % ids[n[k]] for k in n}}


def _confirmar(job, edicoes):
    """A familia horizontal confirmada com as edicoes, gravada no briefing, e a derivacao do job."""
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['composicoes'] = [{'familia': 'horizontal-1', 'formatos': [i for i, _w, _h in agru.HORIZONTAIS], 'versao': None,
                         'edicoes': list(edicoes), 'confirmada': True,
                         'confirmacao': aconf.confirmacao(em='2026-11-11T10:00:00-03:00')}]
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    nd.derivar(job)
    d = contratos.ler(job / nd.PASTA / 'h1.json', nd.ESQUEMA)
    assert d['situacao'] == 'derivado', d.get('devolucao')
    return d


def _master(job, monkeypatch, formato='h1'):
    import numpy as np
    from PIL import Image

    from vapt import humano
    from vapt.render import execucao
    contrato, bloqueios, confirmar = derivado.montar(job, formato)
    assert contrato is not None and bloqueios == [], bloqueios
    adis.simular_console(monkeypatch)
    execucao.renderizar(job, disparo=humano.exigir('render'), formato=formato,
                        aceites=tuple(c['codigo'] for c in confirmar))
    return np.asarray(Image.open(job / 'render' / formato / 'master.png').convert('RGB')).astype(int)


def _caixa_da_cor(img, cor, faixa=4):
    import numpy as np
    m = np.abs(img - np.asarray(cor)).sum(axis=2) <= PERTO_DA_COR
    xs, ys = np.nonzero(m.sum(axis=0) >= faixa)[0], np.nonzero(m.sum(axis=1) >= faixa)[0]
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]


def _filho_e_deste_motor():
    """True quando o processo filho do render (python -I -m vapt.render.filho) importa este mesmo motor. Num git
    worktree com o vapt instalado em modo editavel apontando para outra pasta, o filho isolado le o filho.py de la."""
    import subprocess
    r = subprocess.run([sys.executable, '-I', '-B', '-c', 'import vapt.render.filho as f; print(f.__file__)'],
                       capture_output=True, text=True, check=False)
    from pathlib import Path
    return r.returncode == 0 and Path(r.stdout.strip()).resolve() == Path(filho.__file__).resolve()


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_composicao_do_circulo_esticado_com_as_pilhas_do_render(job_render):
    """A pilha do circulo esticado, do contrato do render (render.derivado.montar) e do cache das pilhas, posta no
    canvas por colocar_transformada neste processo: a caixa do alfa e a da derivacao. A conta proporcional de antes
    (copiada aqui) da outra caixa: o teste guarda a mudanca."""
    from PIL import Image

    from vapt import plataforma
    from vapt.render import execucao
    job, circulo = job_render['job'], job_render['el']['circulo']
    try:
        d = _confirmar(job, [alei.esticar(circulo, 1.5, 1, fx=0, fy=0.5)])
        contrato, bloqueios, _conf = derivado.montar(job, 'h1')
        assert contrato is not None and bloqueios == [], bloqueios
        mapa, _n = execucao.resolver_pilhas(job, contrato, plataforma.obter())
        W, H = contrato['formato']['largura'], contrato['formato']['altura']
        es = [e for e in contrato['entradas'] if e['tipo'] == 'pilha' and e['elemento'] == circulo]
        assert es and all('sx' in e['transformacao'] for e in es)
        novo, velho = filho.Canvas(W, H), filho.Canvas(W, H)
        for e in es:
            with Image.open(mapa[e['id']]['arquivo']) as im:
                filho.colocar_transformada(novo, im.convert('RGBA'), mapa[e['id']]['caixa'], e['transformacao'])
                _colocar_antiga(velho, im.convert('RGBA'), mapa[e['id']]['caixa'], e['transformacao'])
        c = [float(v) for v in next(x for x in d['elementos'] if x['id'] == circulo)['caixa']]
        alvo = [max(c[0], 0.0), max(c[1], 0.0), min(c[2], float(W)), min(c[3], float(H))]
        assert _caixa_do_alfa(novo) == pytest.approx(alvo, abs=1.0)
        assert _caixa_do_alfa(velho) != pytest.approx(alvo, abs=1.0)
    finally:
        _confirmar(job, [])


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_render_estica_o_circulo_no_master(job_render, monkeypatch):
    import numpy as np
    if not _filho_e_deste_motor():
        pytest.skip('o processo filho do render importa o vapt de outra pasta (instalação editável fora deste '
                    'worktree): o master sairia do filho.py de lá')
    job, circulo = job_render['job'], job_render['el']['circulo']
    d0 = _confirmar(job, [])
    antes = _master(job, monkeypatch)
    d1 = _confirmar(job, [alei.esticar(circulo, 1.5, 1, fx=0, fy=0.5)])
    tr = next(e for e in d1['elementos'] if e['id'] == circulo)['transformacao']
    assert tr['sx'] == pytest.approx(1.5 * tr['sy'], abs=1e-4)
    depois = _master(job, monkeypatch)
    c0 = [float(v) for v in next(e for e in d0['elementos'] if e['id'] == circulo)['caixa']]
    c1 = [float(v) for v in next(e for e in d1['elementos'] if e['id'] == circulo)['caixa']]
    H, W = depois.shape[:2]
    alvo = [max(c1[0], 0.0), max(c1[1], 0.0), min(c1[2], float(W)), min(c1[3], float(H))]
    assert _caixa_da_cor(depois, LARANJA) == pytest.approx(alvo, abs=1.0)
    # a altura nao muda: a do render sem a edicao
    a0, a1 = _caixa_da_cor(antes, LARANJA), _caixa_da_cor(depois, LARANJA)
    assert a1[3] - a1[1] == pytest.approx(a0[3] - a0[1], abs=1.0)
    assert a1[2] - a1[0] > a0[2] - a0[0]
    # fora da caixa velha e da nova, o master e o mesmo do render sem a edicao
    f = FOLGA_REAMOSTRAGEM
    u = [int(math.floor(min(c0[0], c1[0]))) - f, int(math.floor(min(c0[1], c1[1]))) - f,
         int(math.ceil(max(c0[2], c1[2]))) + f, int(math.ceil(max(c0[3], c1[3]))) + f]
    fora = np.ones((H, W), bool)
    fora[max(u[1], 0):min(u[3], H), max(u[0], 0):min(u[2], W)] = False
    assert np.array_equal(antes[fora], depois[fora])


def test_render_recusa_a_derivacao_forjada(job_render, monkeypatch):
    job, el = job_render['job'], job_render['el']
    d = _confirmar(job, [])
    arq = job / nd.PASTA / 'h1.json'
    # o render refaz a derivacao e recusa o arquivo mexido (derivacao_desatualizada); aqui a defesa de depois dela
    monkeypatch.setattr(derivado, '_derivacao_confere', lambda *_a, **_k: True)
    monkeypatch.setattr(nd, 'impressao_de_agora', lambda _p, dd, _b: dd['impressao_formato'])
    try:
        # o texto com sx e sy: texto_esticado
        forjada = json.loads(json.dumps(d))
        for e in forjada['elementos']:
            if e['id'] == el['titulo']:
                e['transformacao']['sx'] = e['transformacao']['sy'] = e['transformacao']['s']
        contratos.gravar(arq, forjada, nd.ESQUEMA)
        contrato, bloqueios, _c = derivado.montar(job, 'h1')
        assert contrato is None and [b['codigo'] for b in bloqueios] == ['texto_esticado']
        assert bloqueios[0]['medidas']['elementos'] == [el['titulo']]
        # o circulo com sy incoerente com a caixa: caixa_fora_da_escala
        forjada = json.loads(json.dumps(d))
        for e in forjada['elementos']:
            if e['id'] == el['circulo']:
                s = e['transformacao']['s']
                e['transformacao']['sx'], e['transformacao']['sy'] = s, 2 * s
        contratos.gravar(arq, forjada, nd.ESQUEMA)
        contrato, bloqueios, _c = derivado.montar(job, 'h1')
        assert contrato is None and [b['codigo'] for b in bloqueios] == ['caixa_fora_da_escala']
        assert bloqueios[0]['medidas']['elementos'] == [el['circulo']]
        # a derivacao de verdade passa (nenhum bloqueio novo no elemento sem sx e sy)
        contratos.gravar(arq, d, nd.ESQUEMA)
        contrato, bloqueios, _c = derivado.montar(job, 'h1')
        assert contrato is not None and bloqueios == []
    finally:
        _confirmar(job, [])
