# -*- coding: utf-8 -*-
"""Foto, por semente, da geometria pura da edicao em tela/edicao.py: as funcoes que nao leem job nem tela.

Cada grupo recebe 500 entradas de semente fixa, com numeros inteiros e floats, com e sem esticado, com a caixa do
documento diferente da mestre e com o lado zero. A foto e o sha do repr das saidas, com o tipo de cada numero. O erro
de uma entrada entra na foto como saida (apoio.foto.ou_erro).
  - transformacao: _transformacao e _eixos_da_caixa, direto;
  - caixa_copiada: a caixa copiada com a mestre de agora (None, a mesma e outra), por igual e por eixo;
  - conferir_copia: o layout copiado contra o derivado, igual e com uma diferenca sorteada;
  - aplicar e editar: listas de edicoes com mover, escalar, alinhar, esticar, caixa, apagar, texto e alinhar_texto,
    sozinhas e em grupo, com quadros, borda, a caixa visivel do texto editado e a mestre de agora;
  - normalizar: os ramos do encaixe (do KV, com grupo, presos, acompanham e antes);
  - edicoes: grupos, escalas, escalas_xy, os passos, esticados, escala_fora, intencoes, ids_conferem, copiados,
    fundo_copiado e membros;
  - quadro: firmar, caixa_da_linha, quadro_da_referencia, no_quadro, vistas, sangria_do_da, fora_da_peca e
    tolerancia;
  - esticar: recusa_do_esticar.

Os shas de FOTOS ficam fixos. So se regravam com o numero de uma decisao do Duda, citado no commit que os troca."""
import random

import pytest

from apoio.foto import ou_erro, sha_das_saidas
from vapt.tela import edicao

CASOS = 500
SEMENTE = 20261215
IDS = ['el1', 'el2', 'el3', 'el4', 'el5']
TAMANHOS = [(1080, 1920), (1920, 1080), (300.0, 600.0), (880, 400), (2048.0, 720.0)]
FUNCOES = ['fundo', 'grafismo', 'sujeito', 'titulo', 'texto_de_apoio', 'logo_principal', 'icone_de_cta',
           'indeterminado', 'ajuste_global']

# A foto fixa. So se regrava com o numero de uma decisao do Duda.
FOTOS = {
    'transformacao': '38f144e5c215749276ae1ffe72a922cfea853b3470498ac5665136f7600a5395',
    'caixa_copiada': 'fc4a5f1e89ef65e20766f05ca5c12d53c0073ad7a6497a41342cc9cd7cf6b701',
    'conferir_copia': 'fb6339983768d1667e6b35692a9c2e8b04e7f2defe4915c97983606e435240d7',
    'aplicar': '41857382dab7acbc9bf42336ba5106316f5f5731af74af544aa7cfe8c1d060c2',
    'editar': '36ee74c303b57eeea10935be98d23404f730a252451fa4bebd0ce71a499d596b',
    'normalizar': '686dc03c71ca8cf8785dccc83a6d5938370fc3247c7846e4d1a52843fcef1cb1',
    'edicoes': '2d2230f3850728b29c103245384a4a8e35fb94e6a5c9dc00b948b169c64935c7',
    'quadro': 'f5c1ac0d07fead332292dd76c65c0657153016cae05192dd26f2a35187df9313',
    'esticar': '84b639cbb8194de5973883d0f3070f5d498d0a03331de66f6de8d02c3887d202',
}


# ------------------------------------------------------------------ as entradas
def _num(rng, lo, hi):
    """Um terco inteiro, um terco float com poucas casas, um terco float cheio."""
    x = lo + (hi - lo) * rng.random()
    tipo = rng.randrange(3)
    if tipo == 0:
        return int(round(x))
    if tipo == 1:
        return round(x, rng.randrange(1, 7))
    return x


def _caixa(rng, W=1000, H=1000, lado_zero=False):
    x0, y0 = _num(rng, -0.1 * W, 0.9 * W), _num(rng, -0.1 * H, 0.9 * H)
    w, h = abs(_num(rng, 1, 0.5 * W)), abs(_num(rng, 1, 0.5 * H))
    if lado_zero:
        z = rng.randrange(3)
        w = 0 if z in (0, 2) else w
        h = 0 if z in (1, 2) else h
    return [x0, y0, x0 + w, y0 + h]


def _fator(rng):
    return rng.choice([1, 2, 0.5, round(0.4 + 1.8 * rng.random(), 6), 0.4 + 1.8 * rng.random()])


def _tamanho(rng):
    return rng.choice(TAMANHOS)


def _caixas(rng, W, H):
    return {k: _caixa(rng, W, H) for k in IDS}


def _quadros(rng, W, H):
    if rng.randrange(4) == 0:
        return None
    m = _num(rng, 0, 0.1 * min(W, H))
    q = {'margem': [m, m, W - m, H - m]}
    if rng.randrange(2):
        s = _num(rng, 0, 0.2 * min(W, H))
        q['area_segura'] = [s, 2 * s, W - s, H - 2 * s]
    return q


def visivel(k, c):
    """A caixa das linhas do texto editado: deslocada e mais estreita; el3 sem a medida."""
    if k == 'el3':
        return None
    return [c[0] + 1.5, c[1] + 0.5, c[0] + 0.7 * (c[2] - c[0]), c[3]]


def _grupo(rng, a):
    outros = [k for k in IDS if k != a]
    rng.shuffle(outros)
    return [a] + outros[:1 + rng.randrange(3)]


def _edicao(rng, W, H):
    a = rng.choice(IDS)
    acao = rng.choice(['mover', 'mover', 'escalar', 'alinhar', 'alinhar', 'esticar', 'caixa', 'apagar', 'texto',
                       'alinhar_texto'])
    ed = {'elemento': a, 'acao': acao}
    if acao in edicao.ACOES_DO_GRUPO and rng.randrange(2):
        ed['elementos'] = _grupo(rng, a)
    if acao == 'mover':
        ed['dx'], ed['dy'] = rng.choice([0, _num(rng, -0.2, 0.2)]), rng.choice([0, _num(rng, -0.2, 0.2)])
    elif acao == 'escalar':
        ed['fator'] = _fator(rng)
        if rng.randrange(2):
            ed['fx'], ed['fy'] = rng.choice([0, 0.5, 1, 0.25]), rng.choice([0, 0.5, 1.0, 0.75])
    elif acao == 'alinhar':
        ed['alvo'] = rng.choice(sorted(edicao.ALVOS))
        ed['referencia'] = rng.choice(edicao.REFERENCIAS)
    elif acao == 'esticar':
        ed['fator_x'], ed['fator_y'] = _fator(rng), rng.choice([1, _fator(rng)])
        if rng.randrange(2):
            ed['fx'], ed['fy'] = rng.choice([0, 0.5, 1]), rng.choice([0, 0.5, 1])
    elif acao == 'caixa':
        c = _caixa(rng, W, H)
        ed.update({'arquivo': 'f', 'medida': [W, H], 'caixa': [c[0] / W, c[1] / H, c[2] / W, c[3] / H],
                   'doc': _caixa(rng, lado_zero=rng.randrange(5) == 0),
                   'sangra': {x: bool(rng.randrange(2)) for x in ('esq', 'topo', 'dir', 'base')}})
        if rng.randrange(2):
            ed['esticado'] = True
        if rng.randrange(3) == 0:
            ed['do_da'] = True
        if rng.randrange(3) == 0:
            ed['fundo'] = True
    elif acao == 'texto':
        ed['texto'] = rng.choice(['HOAX', 'VOX AH\nHOAX'])
    elif acao == 'alinhar_texto':
        ed['alinhamento'] = rng.choice(['esquerda', 'centro', 'direita'])
    return ed


def _edicoes(rng, W, H, n=None):
    return [_edicao(rng, W, H) for _ in range(n or 1 + rng.randrange(6))]


def _mestres(rng, caixas, edicoes):
    """{id: caixa na mestre de agora} do elemento copiado: None, a doc da edicao ou outra caixa."""
    saida = {}
    for ed in edicoes:
        if ed['acao'] == 'caixa':
            escolha = rng.randrange(3)
            if escolha == 1:
                saida[ed['elemento']] = list(ed['doc'])
            elif escolha == 2:
                saida[ed['elemento']] = _caixa(rng, lado_zero=rng.randrange(6) == 0)
    return saida


def _cf(rng, caixas):
    els = []
    for k in caixas:
        e = {'id': k, 'caixa': _caixa(rng, lado_zero=rng.randrange(5) == 0), 'caixa_doc': _caixa(rng),
             'sangra': {x: bool(rng.randrange(2)) for x in ('esq', 'topo', 'dir', 'base')}}
        if rng.randrange(2):
            e['escala_na_mestre'] = _fator(rng)
        els.append(e)
    return {'kv': {'elementos': els}}


# ------------------------------------------------------------------ os grupos
def _transformacao(rng):
    W, H = _tamanho(rng)
    caixas = _caixas(rng, W, H)
    cf = _cf(rng, caixas)
    k = rng.choice(IDS)
    m = next(e['caixa'] for e in cf['kv']['elementos'] if e['id'] == k)
    return (edicao._eixos_da_caixa(caixas[k], m), edicao._eixos_da_caixa(_caixa(rng, lado_zero=True), m),
            ou_erro(edicao._transformacao, cf, caixas, k), ou_erro(edicao._transformacao, cf, caixas, k, True))


def _caixa_copiada(rng):
    W, H = _tamanho(rng)
    while True:
        ed = _edicao(rng, W, H)
        if ed['acao'] == 'caixa':
            break
    escolha = rng.randrange(4)
    mestre = [None, list(ed['doc']), _caixa(rng), _caixa(rng, lado_zero=True)][escolha]
    return (ou_erro(edicao.caixa_copiada, ed, W, H, mestre),
            ou_erro(edicao.caixa_copiada, dict(ed, esticado=not ed.get('esticado')), W, H, mestre))


def _layout(rng, caixas, cf):
    return {'cf': cf, 'caixas': caixas, 'esticados': [k for k in caixas if rng.randrange(4) == 0],
            'caixas_visiveis': {k: list(v) for k, v in caixas.items()},
            'sangra': {k: {'esq': False, 'topo': False, 'dir': False, 'base': False} for k in caixas},
            'textos': {}, 'alinhamentos': {}, 'apagados': [], 'figura_de_fundo': None,
            'copiados': sorted(caixas), 'copia_sem_efeito': False}


def _conferir_copia(rng):
    W, H = _tamanho(rng)
    caixas = _caixas(rng, W, H)
    cf = _cf(rng, caixas)
    lay_t = _layout(rng, caixas, cf)
    lay_d = _layout(random.Random(0), {k: list(v) for k, v in caixas.items()}, cf)
    lay_d['esticados'] = list(lay_t['esticados'])
    mudanca = rng.randrange(6)
    k = rng.choice(IDS)
    if mudanca == 1:
        lay_d['caixas'][k] = [v + 0.01 for v in lay_d['caixas'][k]]
    elif mudanca == 2:
        lay_d['caixas_visiveis'][k] = [v + 0.01 for v in lay_d['caixas_visiveis'][k]]
    elif mudanca == 3:
        lay_d['sangra'][k] = {'esq': True}
    elif mudanca == 4:
        lay_d['apagados'] = [k]
        lay_d['textos'] = {k: 'HOAX'}
    elif mudanca == 5:
        lay_d['copiados'] = sorted(caixas)[1:]
    return ou_erro(edicao.conferir_copia, lay_t, lay_d)


def _aplicar(rng):
    W, H = _tamanho(rng)
    caixas = _caixas(rng, W, H)
    eds = _edicoes(rng, W, H)
    borda = {(rng.choice(IDS), rng.choice(['esq', 'topo', 'dir', 'base']))} if rng.randrange(2) else ()
    vis = visivel if rng.randrange(2) else None
    editados = [rng.choice(IDS)] if vis else ()
    return ou_erro(edicao.aplicar, caixas, eds, W, H, _quadros(rng, W, H), borda, vis, editados,
                   _mestres(rng, caixas, eds))


def _editar(rng):
    W, H = _tamanho(rng)
    caixas = _caixas(rng, W, H)
    eds = _edicoes(rng, W, H, 2 + rng.randrange(6))
    borda = {(rng.choice(IDS), rng.choice(['esq', 'topo', 'dir', 'base']))} if rng.randrange(2) else ()
    conteudo = set(IDS[:3 + rng.randrange(3)]) if rng.randrange(2) else None
    kv = _caixas(rng, W, H) if rng.randrange(3) else None
    kv_tamanho = (W, H) if kv else None
    return ou_erro(edicao.editar, caixas, eds, W, H, _quadros(rng, W, H), borda, conteudo, kv, kv_tamanho,
                   visivel if rng.randrange(2) else None, _mestres(rng, caixas, eds))


def _normalizar(rng):
    W, H = _tamanho(rng)
    caixas = _caixas(rng, W, H)
    tol = edicao.tolerancia(W, H)
    # vizinhos perto das linhas uns dos outros, para o encaixe achar par
    ref = caixas['el1']
    for k in IDS[1:]:
        if rng.randrange(2):
            d = rng.uniform(-tol, tol)
            c = caixas[k]
            caixas[k] = [ref[0] + d, c[1], ref[0] + d + (c[2] - c[0]), c[3]] if rng.randrange(2) else \
                [c[0], ref[1] + d, c[2], ref[1] + d + (c[3] - c[1])]
    mexidos = rng.sample(IDS, 1 + rng.randrange(2))
    kv = {k: [v + rng.choice([0, 0.5 * tol]) for v in c] for k, c in caixas.items()} if rng.randrange(2) else None
    grupos = [rng.sample(IDS, 2)] if rng.randrange(2) else ()
    acompanham = {'el9': _caixa(rng, W, H)} if grupos and rng.randrange(2) else None
    if acompanham:
        grupos = [list(grupos[0]) + ['el9']]
    presos = {(rng.choice(mexidos), rng.choice('xy'))} if rng.randrange(3) == 0 else ()
    antes = {k: [v - rng.choice([1, -1, 0]) * tol for v in caixas[k]] for k in mexidos} if rng.randrange(2) else None
    return ou_erro(edicao.normalizar, caixas, mexidos, W, H, kv, (W, H) if kv else None, grupos, acompanham, presos,
                   antes)


def _sobre_edicoes(rng):
    W, H = _tamanho(rng)
    eds = _edicoes(rng, W, H, 1 + rng.randrange(8))
    antes = _edicoes(rng, W, H) if rng.randrange(2) else None
    return {'grupos': ou_erro(edicao.grupos, eds), 'escalas': ou_erro(edicao.escalas, eds),
            'escalas_xy': ou_erro(edicao.escalas_xy, eds), 'passos': ou_erro(edicao._passos, eds),
            'passos_xy': ou_erro(edicao._passos_xy, eds), 'esticados': ou_erro(edicao.esticados, eds),
            'escala_fora': ou_erro(edicao.escala_fora, eds, antes), 'intencoes': ou_erro(edicao.intencoes, eds),
            'ids': (edicao.ids_conferem(eds, None), edicao.ids_conferem(eds, IDS[:4])),
            'copiados': edicao.copiados(eds), 'do_da': edicao.copiados_do_da(eds),
            'fundo': edicao.fundo_copiado(eds), 'caixas_de': edicao.caixas_de(eds),
            'membros': [edicao.membros(e) for e in eds]}


def _quadro(rng):
    W, H = _tamanho(rng)
    caixas = _caixas(rng, W, H)
    quadros = _quadros(rng, W, H)
    eds = [e for e in _edicoes(rng, W, H, 6) if e['acao'] == 'alinhar'] or \
        [{'elemento': 'el1', 'acao': 'alinhar', 'alvo': 'base', 'referencia': 'margem'}]
    borda = {(rng.choice(IDS), rng.choice(['esq', 'topo', 'dir', 'base']))} if rng.randrange(2) else ()
    editados = [rng.choice(IDS)]
    ids = rng.sample(IDS, 1 + rng.randrange(3))
    alvo, ref = rng.choice(sorted(edicao.ALVOS)), rng.choice(edicao.REFERENCIAS)
    q = edicao.quadro_da_referencia(quadros, ref, W, H)
    u = edicao.caixa_da_linha(caixas, ids, alvo, W, H, borda)
    mexidos = rng.sample(IDS, 3)
    tol = rng.choice([0.5, edicao.tolerancia(W, H)])
    return {'firmar': ou_erro(edicao.firmar, caixas, edicao.intencoes(eds), quadros, W, H, borda, visivel, editados),
            'quadro': q, 'linha': u, 'no_quadro': edicao.no_quadro(u, alvo, q),
            'vistas': edicao.vistas(caixas, visivel, editados),
            'sangria': edicao.sangria_do_da(caixas, mexidos, W, H, tol, sem_sangria=ids[:1]),
            'fora': edicao.fora_da_peca(caixas, mexidos, W, H, tol), 'tolerancia': edicao.tolerancia(W, H)}


def _esticar(rng):
    el = {'id': 'el1'}
    if rng.randrange(2):
        el['membros_funcoes'] = {str(i): rng.choice(FUNCOES) for i in range(1 + rng.randrange(3))}
    else:
        el['funcao'] = rng.choice(FUNCOES)
    if rng.randrange(5) == 0:
        el['texto'] = True
    if rng.randrange(7) == 0:
        el['texto_como_imagem'] = True
    return edicao.recusa_do_esticar(el), edicao.pode_esticar(el)


GRUPOS = {
    'transformacao': (SEMENTE + 1, _transformacao),
    'caixa_copiada': (SEMENTE + 2, _caixa_copiada),
    'conferir_copia': (SEMENTE + 3, _conferir_copia),
    'aplicar': (SEMENTE + 4, _aplicar),
    'editar': (SEMENTE + 5, _editar),
    'normalizar': (SEMENTE + 6, _normalizar),
    'edicoes': (SEMENTE + 7, _sobre_edicoes),
    'quadro': (SEMENTE + 8, _quadro),
    'esticar': (SEMENTE + 9, _esticar),
}


def saidas_do_grupo(nome):
    semente, gerar = GRUPOS[nome]
    rng = random.Random(semente)
    return [gerar(rng) for _ in range(CASOS)]


def foto_do_grupo(nome):
    return sha_das_saidas(saidas_do_grupo(nome))


@pytest.mark.parametrize('nome', sorted(GRUPOS))
def test_foto_da_geometria(nome):
    assert foto_do_grupo(nome) == FOTOS.get(nome), nome


def _erros(saidas):
    return sum(1 for s in saidas if isinstance(s, tuple) and s[:1] == ('erro',))


def test_as_entradas_exercitam_os_ramos():
    """Quase toda entrada da saida de verdade, e cada ramo que a foto guarda aparece."""
    tr = saidas_do_grupo('transformacao')
    assert _erros([t[2] for t in tr]) == 0 and _erros([t[3] for t in tr]) == 0
    # por igual sx == sy; por eixo a altura sai da altura
    assert all(t[2][0] == t[2][1] for t in tr) and sum(1 for t in tr if t[2][1] != t[3][1]) > CASOS // 2
    cc = saidas_do_grupo('caixa_copiada')
    assert _erros([c for par in cc for c in par]) == 0
    assert sum(1 for a, b in cc if a != b) > CASOS // 3
    cp = saidas_do_grupo('conferir_copia')
    assert _erros(cp) == 0 and sum(1 for d in cp if d == []) > CASOS // 10 and sum(1 for d in cp if d) > CASOS // 2
    for nome in ('aplicar', 'editar', 'normalizar'):
        s = saidas_do_grupo(nome)
        assert _erros(s) < CASOS // 20, (nome, _erros(s))
    ed = saidas_do_grupo('editar')
    assert sum(1 for s in ed if not isinstance(s[0], str) and s[4]) > CASOS // 20
    nm = saidas_do_grupo('normalizar')
    assert sum(1 for s in nm if not isinstance(s[0], str) and s[1]) > CASOS // 5
    q = saidas_do_grupo('quadro')
    assert sum(1 for s in q if s['sangria']) > 10 and sum(1 for s in q if s['fora']) > 10
    est = saidas_do_grupo('esticar')
    assert len({r for r, _p in est}) >= 5
