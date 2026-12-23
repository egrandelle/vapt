# -*- coding: utf-8 -*-
"""A pilha da galeria (galeria.PILHA e galeria.PASSOS_DA_VERSAO_A_MAIS), a admissao da regular e da de fundo em
galeria.TIPOS e a rede dos KVs deitados com sujeito em que a ordem da pilha decide a galeria.

A rede da galeria (test_rede_da_galeria) grava KVs com sujeito, mas nenhum deles passa pela gemea de fundo que sai em
_finais, pela volta do fundo nem pela regular com falha que sai em _galeria_com, e nenhum muda com a nota da n 217 (2)
posta antes da volta. Aqui:
  - a ordem e os nomes dos passos contra o valor escrito a mao, e que cada passo chama a funcao dele pelo nome (a
    troca por monkeypatch vale em toda chamada, tambem dentro de outro passo);
  - a ordem da nota da n 217 (2) e da volta do fundo decide a versao a mais, num caso montado a mao;
  - o laco da volta do fundo, volta a volta, com roteiros: nenhum KV conhecido passa pela 2a volta, pela parada sem de
    fundo que volte, pela de fundo que repete a versao a mais nem pela regular com falha que sai so pelo minimo;
  - a admissao da regular e da de fundo lida de TIPOS: cada coluna trocada muda a galeria de algum KV;
  - a rede da pilha: a galeria de seis KVs deitados com sujeito, limites 1 a 4, gravada campo a campo em
    sinteticos/rede-da-pilha-com-sujeito.json. Cada KV passa pelo ramo dito ao lado dele (contado com uma galeria
    instrumentada). Os KVs sao copiados e fixos aqui: mudar um deles pede regravar.
A rede so se regrava com o numero da decisao do Duda:
  python test_pilha_da_galeria.py --gravar <numero da decisao>
Tudo sintetico, em memoria."""
import json
import os
import re
import sys
from pathlib import Path

import pytest

from apoio import derivacao as ap
from apoio import galeria as agal
from apoio.foto import sha
from vapt import limites, rastro
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.derivacao import solver as ms

ARQUIVO = Path(__file__).resolve().parent / 'sinteticos' / 'rede-da-pilha-com-sujeito.json'
CASAS_DO_SHA = 12  # numero-neutro: algarismos hexadecimais de cada sha
KW = {'specs': {}, 'arquivo_specs': None, 'params': None}
LIMITES = (1, 2, 3, 4)
CAMPOS = ('chaves', 'ordem', 'descricao', 'elementos', 'avisos', 'falhas_obrigatorias', 'estrutura', 'a_mais',
          'situacao', 'escala_do_conteudo', 'nota', 'tirados')

# ------------------------------------------------------------------ os KVs da rede da pilha
REGRAS = {'fundo': 'raiz_area', 'sujeito': 'altura', 'titulo': 'altura', 'texto_de_apoio': 'altura', 'cta': 'altura',
          'grafismo': 'altura', 'logo_principal': 'altura', 'texto_legal': 'altura'}
REGRAS_H = dict(REGRAS, informacao_de_evento='altura', logo_de_parceiro='altura', url_ou_contato='altura')
REGRAS_BASE = dict(REGRAS, destaque_numerico='altura')

# o KV A com a foto estreita no meio: a de fundo sai em _finais para a gemea com banda, o teto tira a gemea e a de
# fundo volta (a volta que muda a galeria), com a versao a mais depois dela
FUNCOES_A = {1: 'fundo', 2: 'sujeito', 3: 'titulo', 4: 'texto_de_apoio', 5: 'grafismo', 6: 'grafismo', 7: 'grafismo',
             8: 'cta', 9: 'logo_principal'}
ANCORAS_A = {'fundo': ('centro', 'meio'), 'sujeito': ('direita', 'base'), 'titulo': ('esquerda', 'topo'),
             'texto_de_apoio': ('esquerda', 'meio'), 'grafismo': ('esquerda', 'meio'), 'cta': ('esquerda', 'meio'),
             'logo_principal': ('esquerda', 'base')}
CAMADAS_A = [(1, 'pixel', [0, 0, 1920, 1080], None), (2, 'pixel', [760, 400, 1160, 1080], None),
             (3, 'texto', [120, 160, 1020, 420], 120), (4, 'texto', [120, 470, 940, 560], 40),
             (5, 'pixel', [120, 620, 300, 760], None), (6, 'pixel', [340, 620, 520, 760], None),
             (7, 'pixel', [560, 620, 740, 760], None), (8, 'texto', [120, 820, 480, 900], 44),
             (9, 'pixel', [120, 940, 420, 1020], None)]
# o KV deitado com a chamada colada a base e o destaque ao lado dela, com a foto por cima na pilha: na direita, a de
# fundo gemea sai para a com banda em _finais e a nota da versao a mais (n 217, 2) recusa; a foto larga no meio faz
# _galeria_com tirar a regular com falha que ja nao completa o minimo
CAMADAS_BASE = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                (4, 'texto', [120, 700, 300, 800], 100), (5, 'texto', [320, 720, 600, 780], 40),
                (6, 'texto', [120, 900, 560, 1030], 60), (7, 'pixel', [1500, 80, 1800, 200], None)]
FUNCOES_BASE = {1: 'fundo', 2: 'sujeito', 3: 'titulo', 4: 'destaque_numerico', 5: 'texto_de_apoio', 6: 'cta',
                7: 'logo_principal'}
ANCORAS_BASE = {'fundo': ('centro', 'meio'), 'titulo': ('esquerda', 'topo'),
                'destaque_numerico': ('esquerda', 'meio'), 'texto_de_apoio': ('esquerda', 'meio'),
                'cta': ('esquerda', 'base'), 'logo_principal': ('direita', 'topo')}
# o mesmo KV sem a foto (copiado de test_galeria_versao_a_mais, o KV da chamada colada a base): no 970 x 250 a versao
# a mais entra, e nao ha gemea
CHAMADA_NA_BASE = (CAMADAS_BASE, {k: f for k, f in FUNCOES_BASE.items() if f != 'sujeito'}, REGRAS_BASE, ANCORAS_BASE)
# o KV deitado com o fundo, a foto e o conteudo a esquerda: a foto no meio faz o laco da volta rodar e muitas de fundo
# esperarem a vaga (galeria_fundo_max); em banda e quase o KV todo, a passada so da imagem livre
CONTEUDO_H = [(3, 'texto', [120, 160, 1000, 420], 120), (4, 'texto', [120, 470, 900, 560], 40),
              (5, 'pixel', [120, 900, 420, 1000], None)]
FUNCOES_H = {1: 'fundo', 2: 'sujeito', 3: 'titulo', 4: 'texto_de_apoio', 5: 'logo_principal'}
ANCORAS_H = {'fundo': ('centro', 'meio'), 'titulo': ('esquerda', 'topo'), 'texto_de_apoio': ('esquerda', 'meio'),
             'logo_principal': ('esquerda', 'base')}


def _h(caixa, lado):
    return ([(1, 'pixel', [0, 0, 1920, 1080], None), (2, 'pixel', caixa, None)] + CONTEUDO_H, FUNCOES_H, REGRAS_H,
            dict(ANCORAS_H, sujeito=(lado, 'base')))


# (nome, (camadas, funcoes, regras, ancoras), formatos)
KVS = [
    ('kv_a_foto_estreita', (CAMADAS_A, FUNCOES_A, REGRAS, ANCORAS_A),
     [('v1080x1920', 1080, 1920), ('m300x600', 300, 600)]),
    ('foto_no_topo', (CAMADAS_BASE + [(2, 'pixel', [1250, 250, 1900, 1080], None)], FUNCOES_BASE, REGRAS_BASE,
                      ANCORAS_BASE),
     [('s160x600', 160, 600), ('v300x1050', 300, 1050), ('s120x600', 120, 600), ('b728x90', 728, 90),
      ('r300x250', 300, 250), ('w970x250', 970, 250)]),
    ('foto_larga_no_topo', (CAMADAS_BASE + [(2, 'pixel', [700, 0, 1300, 1080], None)], FUNCOES_BASE, REGRAS_BASE,
                            dict(ANCORAS_BASE, sujeito=('direita', 'base'))),
     [('q1080', 1080, 1080), ('q250', 250, 250)]),
    ('foto_no_meio', _h([760, 200, 1160, 1080], 'centro'),
     [('v1080x1920', 1080, 1920), ('m300x600', 300, 600), ('q1080', 1080, 1080), ('v1080x1350', 1080, 1350)]),
    ('foto_em_banda', _h([1200, 0, 1700, 1080], 'direita'),
     [('v1080x1920', 1080, 1920), ('s160x600', 160, 600), ('q1080', 1080, 1080)]),
    ('foto_quase_toda', _h([0, 60, 1920, 1080], 'direita'),
     [('v1080x1350', 1080, 1350), ('w970x250', 970, 250), ('h1280x720', 1280, 720)]),
]


def _derivado(camadas, funcoes, regras, ancoras, formatos):
    laudo = ap.laudo(1920, 1080, [ap.camada(lid, tipo, c, corpo=corpo) for lid, tipo, c, corpo in camadas])
    return _do_laudo(laudo, funcoes, regras, ancoras, formatos)


def _do_laudo(laudo, funcoes, regras, ancoras, formatos):
    b = ap.briefing(funcoes=funcoes, regras=regras, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h) for i, w, h in formatos])
    ctx = nd.contexto(laudo, b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r['kv'], {f['id']: f for f in b['formatos']}


def _do_kv(nome):
    """(ctx, kv, {id: formato}) do KV da rede pelo nome, com os formatos dele."""
    kv_def, formatos = next((d, f) for n, d, f in KVS if n == nome)
    return _derivado(*kv_def, formatos)


def _versao(v):
    return [v.get('id')] + [sha(sorted(v) if c == 'chaves' else v.get(c))[:CASAS_DO_SHA] for c in CAMPOS]


# ------------------------------------------------------------------ a ordem e os nomes dos passos
# o nome de cada passo e a funcao que a lambda dele chama pelo nome
CHAMA = {'candidatas': '_candidatas', 'regulares': '_regulares', 'regulares_ate_o_maximo': '_regulares_ate_o_maximo',
         'versao_a_mais': '_com_a_versao_a_mais', 'ordem': '_na_ordem', 'galeria_com': '_galeria_com',
         'volta_do_fundo': '_com_a_de_fundo_de_volta', 'nota_contra_as_tiradas': '_nota_nao_menor'}


def test_a_ordem_dos_passos():
    """As regulares antes da versao a mais, e, em cada candidata a versao a mais, a galeria com ela, a volta do fundo e
    a nota da n 217 (2), por ultimo."""
    assert [p['nome'] for p in mg.PILHA] == ['candidatas', 'regulares', 'regulares_ate_o_maximo', 'versao_a_mais',
                                             'ordem']
    assert [p['nome'] for p in mg.PASSOS_DA_VERSAO_A_MAIS] == ['galeria_com', 'volta_do_fundo',
                                                               'nota_contra_as_tiradas']


def _nomes(codigo):
    """Os nomes globais que o codigo le, tambem nos geradores de dentro dele."""
    saida = set(codigo.co_names)
    for c in codigo.co_consts:
        if hasattr(c, 'co_names'):
            saida |= _nomes(c)
    return saida


def test_cada_passo_chama_pelo_nome():
    """A lambda de cada passo le a funcao no modulo na hora (o nome entre os globais dela, sem closure nem padrao que
    guarde a funcao): a troca por monkeypatch chega ao passo. A funcao existe no modulo."""
    for passo in mg.PILHA + mg.PASSOS_DA_VERSAO_A_MAIS:
        f = passo['faz']
        assert set(passo) == {'nome', 'faz'}, passo
        assert f.__name__ == '<lambda>' and f.__closure__ is None and f.__defaults__ is None, passo['nome']
        assert CHAMA[passo['nome']] in _nomes(f.__code__), (passo['nome'], _nomes(f.__code__))
        assert callable(getattr(mg, CHAMA[passo['nome']])), passo['nome']


# ------------------------------------------------------------------ a troca pelo nome, de ponta a ponta
def _espiar(m, nomes, chamadas):
    """Cada funcao de nomes trocada pelo nome por um espiao que anota [nome, retorno, argumentos] na entrada e chama a
    de verdade."""
    for nome in nomes:
        real = getattr(mg, nome)

        def espiao(*a, _real=real, _nome=nome, **k):
            assert not k, (_nome, k)  # as trocas dos testes sao posicionais
            anotada = [_nome, None, a]
            chamadas.append(anotada)
            anotada[1] = _real(*a)
            return anotada[1]
        m.setattr(mg, nome, espiao)


PILHA_TODA = ('_candidatas', '_regulares', '_finais', '_regulares_ate_o_maximo', '_com_a_versao_a_mais',
              '_galeria_com', '_com_a_de_fundo_de_volta', '_nota_nao_menor', '_na_ordem')
CURTO = {'_candidatas': 'C', '_regulares': 'L', '_finais': 'F', '_regulares_ate_o_maximo': 'R',
         '_com_a_versao_a_mais': 'M', '_galeria_com': 'G', '_com_a_de_fundo_de_volta': 'V', '_nota_nao_menor': 'N',
         '_na_ordem': 'O'}


@pytest.mark.parametrize('limite', [None, 2])
def test_a_troca_por_nome_vale_em_toda_chamada(limite):
    """O KV deitado com a chamada colada a base no 970 x 250 (o fio de test_galeria_versao_a_mais): a versao a mais
    entra. Cada funcao da pilha trocada por um espiao e chamada pelo espiao, na ordem da pilha, e a galeria nao muda.
    Com limite 2, as regulares ate o maximo refazem _finais depois do ultimo lote. O limite e o minimo de variantes
    chegam a cada passo pela posicao: _finais (fora a das regulares ate o maximo, que usa o maximo), a versao a mais e
    a volta do fundo recebem os mesmos. Conferidos aqui porque, neste KV sem gemea, um passo que troque um pelo outro
    nao mudaria a galeria."""
    ctx, kv, fs = _derivado(*CHAMADA_NA_BASE, [('largo', 970, 250)])
    real = mg.variantes(ctx, kv, fs['largo'], limite, **KW)
    chamadas = []
    with pytest.MonkeyPatch.context() as m:
        _espiar(m, PILHA_TODA, chamadas)
        vs = mg.variantes(ctx, kv, fs['largo'], limite, **KW)
    assert vs == real
    assert [v['a_mais'] for v in vs if v['a_mais']] == ['chamada_na_base']
    texto = ''.join(CURTO[n] for n, _x, _a in chamadas)
    # a volta so chama _finais e _galeria_com quando tem gemea; sem gemea neste KV
    assert re.fullmatch(r'CLF+R%sM(GVN)+O' % ('F' if limite is not None else ''), texto), texto
    lim = int(limites.valor('derivacao.galeria_variantes_max') if limite is None else limite)
    minimo = min(int(limites.valor('derivacao.galeria_variantes_min')), lim)
    # o _finais logo depois de R e o das regulares ate o maximo (o espiao anota na entrada)
    do_maximo = texto.index('R') + 1 if limite is not None else None
    argumentos = {
        '_finais': [a[2:4] for n, (c, _x, a) in enumerate(chamadas) if c == '_finais' and n != do_maximo],
        '_com_a_versao_a_mais': [(a[2], a[5]) for c, _x, a in chamadas if c == '_com_a_versao_a_mais'],
        '_com_a_de_fundo_de_volta': [(a[3], a[5]) for c, _x, a in chamadas if c == '_com_a_de_fundo_de_volta']}
    for nome, pares in argumentos.items():
        assert pares and all(p == (lim, minimo) for p in pares), (nome, pares, lim, minimo)


def test_a_nota_recusa_e_a_regular_seguinte_e_tentada():
    """O 728 x 90 do KV com a foto no topo, limite 2: a nota da n 217 (2) recusa uma candidata a versao a mais e a
    seguinte e tentada, sempre com _galeria_com, a volta do fundo e a nota, nesta ordem. A recusa nao encerra a busca:
    depois dela vem outra tentativa inteira (G, a volta e N)."""
    ctx, kv, fs = _do_kv('foto_no_topo')
    chamadas = []
    with pytest.MonkeyPatch.context() as m:
        _espiar(m, PILHA_TODA, chamadas)
        vs = mg.variantes(ctx, kv, fs['b728x90'], 2, **KW)
    texto = ''.join(CURTO[n] for n, _x, _a in chamadas)
    assert re.fullmatch(r'CLF+RFM(G(V|V(FG)+)N)+O', texto), texto
    notas = [x for n, x, _a in chamadas if n == '_nota_nao_menor']
    assert False in notas, texto
    assert notas.index(False) < len(notas) - 1, (texto, notas)
    assert any(v['a_mais'] for v in vs) is (notas[-1] is True), (texto, [v['id'] for v in vs])


def test_a_troca_da_nota_pelo_nome_muda_a_galeria(monkeypatch):
    """A nota da n 217 (2) e um passo com nome: trocada por uma que sempre aceita, a galeria do mesmo caso muda (a
    versao a mais que a nota recusava entra)."""
    ctx, kv, fs = _do_kv('foto_no_topo')
    real = [v['id'] for v in mg.variantes(ctx, kv, fs['b728x90'], 2, **KW)]
    monkeypatch.setattr(mg, '_nota_nao_menor', lambda _a_mais, _tiradas: True)
    sem = [v['id'] for v in mg.variantes(ctx, kv, fs['b728x90'], 2, **KW)]
    assert real != sem, (real, sem)


def test_a_troca_da_versao_a_mais_leva_os_passos_dela():
    """A troca de _com_a_versao_a_mais (test_galeria_versao_a_mais._sem_a_versao_a_mais) tira tambem _galeria_com, a
    volta do fundo e a nota: os passos da versao a mais rodam dentro dela."""
    ctx, kv, fs = _derivado(*CHAMADA_NA_BASE, [('largo', 970, 250)])
    chamadas = []
    with pytest.MonkeyPatch.context() as m:
        _espiar(m, ['_galeria_com', '_com_a_de_fundo_de_volta', '_nota_nao_menor'], chamadas)
        m.setattr(mg, '_com_a_versao_a_mais', lambda _cf, final, *_resto: final)
        vs = mg.variantes(ctx, kv, fs['largo'], **KW)
    assert not chamadas and not [v for v in vs if v['a_mais']]


# o custo: quantas vezes cada passo caro roda em variantes, escrito a mao (contado com a rede da pilha gravada):
# uma pilha que rode os passos da versao a mais em todas as candidatas, ou refaca _finais, fica
# mais lenta sem mudar a galeria, e o relogio de test_galeria_desempenho nao pega. _galeria_com e a volta do fundo
# contam as tentativas de versao a mais, e a conta e exata; gerar, _resolvida e _finais dependem de quantas
# candidatas vao ao solver por lote, e a conta e um teto (rodar menos nao e defeito)
CONTAS_EXATAS = ('_galeria_com', '_com_a_de_fundo_de_volta')
CONTAS = {
    # a nota recusa: cada candidata a versao a mais passa por _galeria_com, pela volta e pela nota
    ('foto_no_topo', 'b728x90', 2): {'_finais': 2, 'gerar': 24, '_resolvida': 14, '_galeria_com': 4,
                                     '_com_a_de_fundo_de_volta': 4},
    # tres lotes ao solver: a de fundo limpa nao conta para o minimo; e _finais mais uma vez com o maximo
    ('foto_no_meio', 'q1080', 2): {'_finais': 4, 'gerar': 24, '_resolvida': 13, '_galeria_com': 0,
                                   '_com_a_de_fundo_de_volta': 0},
    # a volta do fundo efetiva: _finais e _galeria_com mais uma vez dentro dela
    ('kv_a_foto_estreita', 'v1080x1920', 3): {'_finais': 3, 'gerar': 21, '_resolvida': 11, '_galeria_com': 2,
                                              '_com_a_de_fundo_de_volta': 1},
    ('foto_larga_no_topo', 'q1080', 3): {'_finais': 4, 'gerar': 21, '_resolvida': 13, '_galeria_com': 1,
                                         '_com_a_de_fundo_de_volta': 1},
}


def _contar(caso, funcoes):
    """{funcao: quantas vezes rodou} em variantes no caso (kv, formato, limite)."""
    nome, fid, limite = caso
    ctx, kv, fs = _do_kv(nome)
    conta = dict.fromkeys(funcoes, 0)
    with pytest.MonkeyPatch.context() as m:
        for f in conta:
            def contada(*a, _real=getattr(mg, f), _f=f, **k):
                conta[_f] += 1
                return _real(*a, **k)
            m.setattr(mg, f, contada)
        mg.variantes(ctx, kv, fs[fid], limite, **KW)
    return conta


@pytest.mark.parametrize('caso', sorted(CONTAS), ids=['%s|%s|%s' % c for c in sorted(CONTAS)])
def test_o_custo_da_pilha(caso):
    conta = _contar(caso, CONTAS[caso])
    for f, n in CONTAS[caso].items():
        if f in CONTAS_EXATAS:
            assert conta[f] == n, (f, conta[f], n)
        else:
            assert conta[f] <= n, ('%s rodou %d vezes, acima do teto de %d: a pilha ficou mais cara, ou '
                                   'derivacao.galeria_candidatas_ao_solver mudou e as contas pedem recontar'
                                   % (f, conta[f], n))


def test_testemunha_a_de_fundo_nao_conta_no_minimo(monkeypatch):
    """conta_no_minimo da de fundo em TIPOS: contada, a de fundo limpa fecha o minimo antes e vai um lote so ao
    solver (a galeria deste caso nao muda; so o que vai ao solver)."""
    caso = ('foto_no_meio', 'q1080', 2)
    monkeypatch.setitem(mg.TIPO['de_fundo'], 'conta_no_minimo', True)
    assert _contar(caso, ('_finais',))['_finais'] < CONTAS[caso]['_finais']


# ------------------------------------------------------------------ a nota da n 217 (2) contra as tiradas da volta
def _finais_do_kv_a():
    """O contexto e as versoes prontas (candidata, saida) que _finais recebe no 1080 x 1080 do KV A sintetico
    (copiado de test_galeria_versao_a_mais)."""
    cap = {}
    real = mg._finais

    def finais(cf, prontas, limite, minimo):
        cap['cf'], cap['prontas'] = cf, list(prontas)
        return real(cf, prontas, limite, minimo)
    laudo, funcoes, ancoras, _formatos = agal.kv_a()
    ctx, kv, fs = _do_laudo(laudo, funcoes, agal.REGRAS, ancoras, [('q1080', 1080, 1080)])
    with pytest.MonkeyPatch.context() as m:
        m.setattr(mg, '_finais', finais)
        mg.variantes(ctx, kv, fs['q1080'], **KW)
    return cap['cf'], cap['prontas'], kv


def _caso_da_volta(nota_x):
    """O caso de test_versao_de_fundo_volta_quando_o_teto_tira_a_gemea_com_banda (KV A sintetico, 1080 x 1080): A
    (10), F de fundo com o texto de B (9), C (8), D (7) e B (6), todas limpas, e a versao a mais X com a nota dada.
    Em _finais, B tira F; com X, o teto tira B; F volta e empurra D: a volta tira [D, B], e _galeria_com so [B]."""
    cf, prontas, kv = _finais_do_kv_a()
    fig = cf['_figura']['id']
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    por_id = {v['id']: (v, o) for v, o in prontas}
    bandas = [k for k, (v, o) in por_id.items() if not mg._fundo_de(cf, v['p']) and not o['falhas_obrigatorias']]
    fundos = [k for k, (v, _o) in por_id.items() if mg._fundo_de(cf, v['p'])]
    escolhidas = bandas[:1]
    for k in bandas[1:]:
        if all(mg.distancia(cf, por_id[k][0], por_id[j][0]) >= duplicada for j in escolhidas):
            escolhidas.append(k)
    (a, oa), (c, oc), (d, od), (b, ob) = (por_id[k] for k in escolhidas[:4])
    fv, of = por_id[fundos[0]]
    f = dict(fv, caixas=dict(fv['caixas']), nota=9.0)
    for e in kv['elementos']:
        if ms.conteudo_da_derivacao(e) and e['id'] != fig:
            f['caixas'][e['id']] = list(b['caixas'][e['id']])
    A, C, D, B = ((dict(v, nota=n), o) for (v, o), n in (((a, oa), 10.0), ((c, oc), 8.0), ((d, od), 7.0),
                                                          ((b, ob), 6.0)))
    F = (f, dict(of, descricao='a de fundo', falhas_obrigatorias=[]))
    pr = [A, F, C, D, B]
    fin = mg._finais(cf, pr, 4, 3)  # numero-neutro: o limite e o minimo do caso
    x = ({'id': 'x__chamada_na_base', 'nota': nota_x, 'p': {}, 'fundo': ()},
         dict(oa, descricao='a versao a mais', falhas_obrigatorias=[], estrutura={'figura_de_fundo': None}))
    ids = {'A': A[0]['id'], 'F': F[0]['id'], 'C': C[0]['id'], 'D': D[0]['id'], 'B': B[0]['id'], 'X': x[0]['id']}
    return {'cf': cf, 'final': fin, 'a_mais': x, 'limite': 4, 'prontas': pr, 'minimo': 3}, ids


@pytest.mark.parametrize('nota_x, entra', [(9.5, True), (6.5, False)])
def test_a_nota_enfrenta_as_tiradas_da_volta(nota_x, entra):
    """A nota da n 217 (2) vem depois da volta do fundo: com a nota de X entre a de B e a de D, X fica fora pela D que
    a volta tira. Com a nota antes da volta (a pilha trocada), X entraria."""
    e0, ids = _caso_da_volta(nota_x)
    e = mg._pela_pilha(mg.PASSOS_DA_VERSAO_A_MAIS, dict(e0))
    nomes = {v: k for k, v in ids.items()}
    assert [nomes[v['id']] for v, _o in e['saida']] == ['A', 'F', 'X', 'C']
    assert [nomes[v['id']] for v, _o in e['tiradas']] == ['D', 'B']
    assert e['entra'] is entra
    galeria_com, volta, nota = mg.PASSOS_DA_VERSAO_A_MAIS
    assert mg._pela_pilha((galeria_com, nota, volta), dict(e0))['entra'] is True


def test_sem_as_prontas_a_volta_nao_roda():
    """_com_a_versao_a_mais sem as prontas (as chamadas diretas dos testes): a galeria e as tiradas de _galeria_com."""
    e0, ids = _caso_da_volta(9.5)
    e = mg._pela_pilha(mg.PASSOS_DA_VERSAO_A_MAIS, dict(e0, prontas=None))
    nomes = {v: k for k, v in ids.items()}
    assert [nomes[v['id']] for v, _o in e['saida']] == ['A', 'X', 'C', 'D']
    assert [nomes[v['id']] for v, _o in e['tiradas']] == ['B']


@pytest.mark.parametrize('nota_x, tiradas, entra', [
    (6.0, (6.0,), True), (6.0 - 1e-12, (6.0,), True), (5.9, (6.0,), False), (5.9, (), True), (7.0, (6.0, 8.0), False),
])
def test_nota_nao_menor(nota_x, tiradas, entra):
    """A nota da n 217 (2) sozinha: a versao a mais entra com a nota igual (na folga de MESMA_NOTA) ou maior que a de
    cada regular tirada; sem tirada, entra."""
    assert mg._nota_nao_menor(({'nota': nota_x}, {}), [({'nota': n}, {}) for n in tiradas]) is entra


# ------------------------------------------------------------------ o laco da volta do fundo, volta a volta
# Nenhum KV conhecido passa por duas voltas seguidas, pela parada sem de fundo que volte, pela de fundo que repete a
# versao a mais nem pela regular com falha que sai so pelo minimo (os KVs da rede da pilha sairam de uma busca em 192
# KVs). Estes casos fixam o laco de _com_a_de_fundo_de_volta com versoes de mentira: _finais e _galeria_com trocados
# pelo nome por roteiros, e a distancia por uma tabela dos pares perto.
PERTO, LONGE = 0.0, 10.0  # numero-neutro: distancias de mentira, abaixo e acima de qualquer limite da repetida


def _versao_de_mentira(vid, fundo=False, falha=False):
    return ({'id': vid, 'nota': 1.0, 'p': {}, 'fundo': ('foto',) if fundo else ()},
            {'descricao': vid, 'falhas_obrigatorias': [{'codigo': 'teste'}] if falha else [],
             'estrutura': {'figura_de_fundo': 'foto' if fundo else None}})


def _proximo(roteiro, funcao):
    passo = next(roteiro, None)
    assert passo is not None, 'a volta chamou %s mais vezes que o roteiro' % funcao
    return passo


def _volta(monkeypatch, v, final, prontas, perto, bases, galerias, saida_0, tiradas_0, prontas_a_finais,
           repete_a_mais=()):
    """(ids da galeria, ids das regulares que saem) da volta, com _finais e _galeria_com devolvendo, a cada chamada,
    a base e a (galeria, tiradas) seguintes do roteiro (ids). prontas_a_finais: os ids (em ordem alfabetica) das
    prontas que cada chamada de _finais recebe, volta a volta: as gemeas tiradas nas voltas anteriores continuam fora.
    No fim, os dois roteiros foram consumidos inteiros."""
    assert LONGE > limites.valor('derivacao.galeria_duplicada_distancia_max') > PERTO
    pares = {frozenset(p) for p in perto}
    roteiro_f, roteiro_g = iter(bases), iter(galerias)
    recebidas = []

    def finais(_cf, pr, _limite, _minimo):
        recebidas.append(sorted(x[0]['id'] for x in pr))
        return [v[k] for k in _proximo(roteiro_f, '_finais')]
    monkeypatch.setattr(mg, 'distancia', lambda _cf, a, b: PERTO if frozenset((a['id'], b['id'])) in pares else LONGE)
    monkeypatch.setattr(mg, '_distancia_max',
                        lambda _cf, a, b: PERTO if {a['descricao'], b['descricao']} <= set(repete_a_mais) | {'X'}
                        and a['descricao'] != b['descricao'] else LONGE)
    monkeypatch.setattr(mg, '_finais', finais)
    monkeypatch.setattr(mg, '_galeria_com', lambda _final, _a_mais, _limite: tuple(
        [v[k] for k in ks] for ks in _proximo(roteiro_g, '_galeria_com')))
    saida, tiradas = mg._com_a_de_fundo_de_volta(
        {}, [v[k] for k in final], v['X'], 4, [v[k] for k in prontas], 3, [v[k] for k in saida_0],
        [v[k] for k in tiradas_0])
    assert recebidas == prontas_a_finais
    assert next(roteiro_f, None) is None and next(roteiro_g, None) is None, 'o roteiro sobrou'
    return [x[0]['id'] for x in saida], [x[0]['id'] for x in tiradas]


def _vs(**especiais):
    nomes = ('A', 'B', 'C', 'D', 'E', 'X', 'W', 'F1', 'F2')
    return {k: _versao_de_mentira(k, **especiais.get(k, {})) for k in nomes}


FUNDOS = {'F1': {'fundo': True}, 'F2': {'fundo': True}}


def test_a_volta_roda_de_novo_quando_a_galeria_refeita_traz_outra_gemea(monkeypatch):
    """Duas voltas: a 1a traz F1 (gemea de B) e o teto tira D; a 2a traz F2 (gemea de D) e o teto tira C; na 3a, C nao
    tem gemea e o laco para. As regulares que saem sao C, D e B."""
    v = _vs(**FUNDOS)
    galeria, saem = _volta(monkeypatch, v, final='ACDB', prontas=['A', 'F1', 'C', 'D', 'B', 'F2', 'E'],
                           perto=[('B', 'F1'), ('D', 'F2')], bases=[['A', 'F1', 'C', 'D'], ['A', 'F1', 'F2', 'C']],
                           galerias=[(['A', 'F1', 'X', 'C'], ['D']), (['A', 'F1', 'X', 'F2'], ['C'])],
                           saida_0='AXCD', tiradas_0='B',
                           prontas_a_finais=[['A', 'C', 'D', 'E', 'F1', 'F2'], ['A', 'C', 'E', 'F1', 'F2']])
    assert (galeria, saem) == (['A', 'F1', 'X', 'F2'], ['C', 'D', 'B'])


def test_a_volta_para_quando_a_galeria_refeita_nao_traz_de_fundo(monkeypatch):
    """A 2a volta tira a gemea D, mas a galeria refeita nao traz de fundo que nao estava: fica a galeria da 1a volta."""
    v = _vs(**FUNDOS)
    galeria, saem = _volta(monkeypatch, v, final='ACDB', prontas=['A', 'F1', 'C', 'D', 'B', 'F2', 'E'],
                           perto=[('B', 'F1'), ('D', 'F2')], bases=[['A', 'F1', 'C', 'D'], ['A', 'F1', 'C', 'E']],
                           galerias=[(['A', 'F1', 'X', 'C'], ['D']), (['A', 'F1', 'X', 'E'], ['C'])],
                           saida_0='AXCD', tiradas_0='B',
                           prontas_a_finais=[['A', 'C', 'D', 'E', 'F1', 'F2'], ['A', 'C', 'E', 'F1', 'F2']])
    assert (galeria, saem) == (['A', 'F1', 'X', 'C'], ['D', 'B'])


def test_a_volta_recua_quando_a_de_fundo_repete_a_versao_a_mais(monkeypatch):
    """F1 volta, mas repete a versao a mais: fica a galeria de _galeria_com."""
    v = _vs(**FUNDOS)
    galeria, saem = _volta(monkeypatch, v, final='ACDB', prontas=['A', 'F1', 'C', 'D', 'B'],
                           perto=[('B', 'F1')], bases=[['A', 'F1', 'C', 'D']],
                           galerias=[(['A', 'F1', 'X', 'C'], ['D'])], saida_0='AXCD', tiradas_0='B',
                           prontas_a_finais=[['A', 'C', 'D', 'F1']], repete_a_mais=('F1',))
    assert (galeria, saem) == (['A', 'X', 'C', 'D'], ['B'])


def test_a_regular_com_falha_que_sai_so_pelo_minimo_nao_conta(monkeypatch):
    """W, com falha, sai da galeria refeita sem passar pelo teto (o minimo ja fecha com as limpas): ela nao entra nas
    regulares que a nota da versao a mais enfrenta; B, que o teto tirou, entra."""
    v = _vs(W={'falha': True}, **FUNDOS)
    galeria, saem = _volta(monkeypatch, v, final='ACBW', prontas=['A', 'F1', 'C', 'B', 'W'],
                           perto=[('B', 'F1')], bases=[['A', 'F1', 'C', 'W']],
                           galerias=[(['A', 'F1', 'X', 'C'], [])], saida_0='AXC', tiradas_0='B',
                           prontas_a_finais=[['A', 'C', 'F1', 'W']])
    assert (galeria, saem) == (['A', 'F1', 'X', 'C'], ['B'])


def test_a_gemea_que_ja_esta_na_galeria_regular_nao_traz_volta(monkeypatch):
    """D, que o teto tira, fica perto de F1, mas F1 ja esta na galeria regular: F1 nao saiu por causa de D e nao tem
    como voltar. A volta nao roda (nenhuma chamada a _finais nem a _galeria_com) e ficam a galeria e as tiradas de
    _galeria_com."""
    v = _vs(**FUNDOS)
    galeria, saem = _volta(monkeypatch, v, final=['A', 'F1', 'C', 'D'], prontas=['A', 'F1', 'C', 'D', 'B'],
                           perto=[('D', 'F1')], bases=[], galerias=[], saida_0=['A', 'F1', 'X', 'C'],
                           tiradas_0='D', prontas_a_finais=[])
    assert (galeria, saem) == (['A', 'F1', 'X', 'C'], ['D'])


def test_a_tirada_limpa_perto_da_de_fundo_com_falha_nao_traz_volta(monkeypatch):
    """B, limpa, que o teto tira, fica perto de F1, de fundo com falha: em _finais cada passada (as limpas, depois as
    com falha) cede so dentro dela, e F1 nao saiu por causa de B. A volta nao roda."""
    v = _vs(F1={'fundo': True, 'falha': True}, F2={'fundo': True})
    galeria, saem = _volta(monkeypatch, v, final='ACDB', prontas=['A', 'F1', 'C', 'D', 'B'],
                           perto=[('B', 'F1')], bases=[], galerias=[], saida_0='AXCD', tiradas_0='B',
                           prontas_a_finais=[])
    assert (galeria, saem) == (['A', 'X', 'C', 'D'], ['B'])


def test_a_regular_com_falha_que_o_teto_tira_na_volta_conta(monkeypatch):
    """W, com falha, sai pelo teto da galeria refeita na volta (e nao so pelo minimo): ela entra nas regulares que a
    nota da versao a mais enfrenta, junto com B."""
    v = _vs(W={'falha': True}, **FUNDOS)
    galeria, saem = _volta(monkeypatch, v, final='ACBW', prontas=['A', 'F1', 'C', 'B', 'W'],
                           perto=[('B', 'F1')], bases=[['A', 'F1', 'C', 'W']],
                           galerias=[(['A', 'F1', 'X', 'C'], ['W'])], saida_0='AXCW', tiradas_0='B',
                           prontas_a_finais=[['A', 'C', 'F1', 'W']])
    assert (galeria, saem) == (['A', 'F1', 'X', 'C'], ['B', 'W'])


# ------------------------------------------------------------------ a admissao da regular e da de fundo em TIPOS
COLUNAS = ('kv', 'orientacoes', 'abre_a_passada', 'teto', 'cede_a_gemea', 'conta_no_minimo')


def test_admissao_das_regulares_escrita_a_mao():
    assert tuple(mg.TIPO['regular'][c] for c in COLUNAS) == (None, None, True, None, False, True)
    assert tuple(mg.TIPO['de_fundo'][c] for c in COLUNAS) == (('horizontal',), ('vertical', 'quadrado'), False,
                                                              'derivacao.galeria_fundo_max', True, False)
    # a versao a mais entra depois das regulares: sem a admissao delas
    for t in mg.A_MAIS:
        assert tuple(t[c] for c in COLUNAS if c != 'orientacoes') == (None,) * 5, t['nome']
    # o teto e um id do registro (o test_limites so ve o id passado a limites.valor)
    assert int(limites.valor(mg.TIPO['de_fundo']['teto'])) >= 1


def test_tipo_da_candidata():
    cf = {'_figura': {'id': 'el2'}, '_fundo_elegivel': True}
    assert mg._tipo_da_candidata(cf, {'fundo': ('el2',), 'p': {'fig': None}}) is mg.TIPO['de_fundo']
    assert mg._tipo_da_candidata(cf, {'fundo': (), 'p': {'fig': None}}) is mg.TIPO['regular']
    # sem o campo: a conta pelos parametros (figura_de_fundo)
    assert mg._tipo_da_candidata(cf, {'p': {'fig': None}}) is mg.TIPO['de_fundo']
    assert mg._tipo_da_candidata(cf, {'p': {'fig': ('x', 'esq')}}) is mg.TIPO['regular']


def test_fundo_elegivel_le_a_linha_de_fundo(monkeypatch):
    """A orientacao do KV e a do formato da de fundo saem de TIPOS: a linha trocada muda a regra."""
    ctx, kv, fs = agal.kv_a_derivado([('q1080', 1080, 1080), ('w970x250', 970, 250)])

    def elegivel(fid):
        return mg.fundo_elegivel(mg._contexto(ctx, kv, fs[fid]))
    assert elegivel('q1080') and not elegivel('w970x250')
    monkeypatch.setitem(mg.TIPO['de_fundo'], 'orientacoes', ('vertical', 'quadrado', 'horizontal'))
    assert elegivel('q1080') and elegivel('w970x250')
    monkeypatch.setitem(mg.TIPO['de_fundo'], 'kv', ('vertical',))
    assert not elegivel('q1080') and not elegivel('w970x250')


# ------------------------------------------------------------------ a rede da pilha
def medir(so=None):
    """{'kv|formato|limite': [[id, sha de cada campo], ...]}; so: {kv: [formatos]} para medir so uma parte."""
    rede = {}
    for nome, kv_def, formatos in KVS:
        if so is not None and nome not in so:
            continue
        ctx, kv, fs = _derivado(*kv_def, formatos)
        assert mg.figura(kv) is not None and kv['largura'] > kv['altura'], nome
        for fid, _w, _h in formatos:
            if so is not None and fid not in so[nome]:
                continue
            for limite in LIMITES:
                vs = mg.variantes(ctx, kv, fs[fid], limite, **KW)
                rede['%s|%s|%d' % (nome, fid, limite)] = [_versao(v) for v in vs]
    return rede


def gravar(decisao):
    ARQUIVO.write_text(json.dumps({'decisao': decisao, 'rede': medir()}, sort_keys=True, indent=1) + '\n',
                       encoding='utf-8', newline='\n')


def _diferencas(chave, gravado, medido):
    if [x[0] for x in gravado] != [x[0] for x in medido]:
        return ['%s: os ids mudaram: gravado %s, medido %s' % (chave, [x[0] for x in gravado], [x[0] for x in medido])]
    saida = []
    for g, m in zip(gravado, medido):
        for campo, a, b in zip(CAMPOS, g[1:], m[1:]):
            if a != b:
                saida.append('%s, versao %s, campo %s: gravado %s, medido %s' % (chave, g[0], campo, a, b))
    return saida


@pytest.fixture(scope='module')
def gravada():
    g = json.loads(ARQUIVO.read_text(encoding='utf-8'))
    assert g['decisao'] and g['rede'], 'a rede da pilha nao foi gravada'
    return g['rede']


def test_rede_da_pilha(gravada):
    """Cada galeria sai como a gravada, versao a versao e campo a campo. O caso nao e vazio: ha galerias com a de
    fundo e com as duas versoes a mais, e a foto em banda ou quase o KV todo passa pela imagem livre (a passada so
    dela, em _candidatas)."""
    medida = medir()
    assert sorted(medida) == sorted(gravada)
    erros = [d for chave in sorted(medida) for d in _diferencas(chave, gravada[chave], medida[chave])]
    assert not erros, '\n'.join(erros[:40])
    ids = [x[0] for vs in medida.values() for x in vs]
    assert any(i.endswith('__chamada_na_base') for i in ids) and any(i.endswith('__centralizado') for i in ids)
    assert any(x[0].startswith('imagem_livre') for k, vs in medida.items()
               if k.startswith(('foto_em_banda|', 'foto_quase_toda|')) for x in vs)


def _muda(so, gravada):
    """As chaves de so cuja galeria sai diferente da gravada."""
    medida = medir(so)
    return sorted(k for k in medida if medida[k] != gravada[k])


def test_testemunha_a_volta_do_fundo(gravada, monkeypatch):
    """Sem a volta do fundo (a funcao trocada pelo nome por uma que devolve a galeria de _galeria_com), a galeria do KV
    A com a foto estreita muda so nos limites 3 e 4: a rede passa pela volta, e a troca pelo nome chega a ela."""
    monkeypatch.setattr(mg, '_com_a_de_fundo_de_volta',
                        lambda cf, final, a_mais, limite, prontas, minimo, saida, tiradas: (saida, tiradas))
    muda = _muda({'kv_a_foto_estreita': ['v1080x1920', 'm300x600']}, gravada)
    assert muda and all(k.endswith(('|3', '|4')) for k in muda), muda


def test_testemunha_as_tiradas_do_teto(gravada, monkeypatch):
    """Sem as regulares que o teto tira (_galeria_com sem tiradas, como
    test_galeria_versao_a_mais._sem_a_regra_da_nota), a nota da n 217 (2) nao recusa mais a versao a mais da foto no
    topo no 728 x 90."""
    real = mg._galeria_com
    monkeypatch.setattr(mg, '_galeria_com', lambda final, a_mais, limite: (real(final, a_mais, limite)[0], []))
    assert 'foto_no_topo|b728x90|2' in _muda({'foto_no_topo': ['b728x90']}, gravada)


@pytest.mark.parametrize('coluna, valor, so, chave', [
    # a de fundo deixa de sair para a gemea com banda (_finais, _repete e a volta)
    ('cede_a_gemea', False, {'foto_no_topo': ['s160x600']}, 'foto_no_topo|s160x600|4'),
    # sem o teto da de fundo, a segunda de fundo entra antes das com banda
    ('teto', None, {'kv_a_foto_estreita': ['v1080x1920']}, 'kv_a_foto_estreita|v1080x1920|4'),
    # a de fundo que abre a passada toma a 1a versao (a partida de quem nao escolheu)
    ('abre_a_passada', True, {'foto_no_meio': ['q1080']}, 'foto_no_meio|q1080|1'),
])
def test_testemunha_a_admissao_de_fundo_em_tipos(gravada, monkeypatch, coluna, valor, so, chave):
    """A coluna da de fundo em TIPOS trocada muda a galeria: a admissao sai da tabela."""
    monkeypatch.setitem(mg.TIPO['de_fundo'], coluna, valor)
    assert chave in _muda(so, gravada)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != '--gravar' or not re.fullmatch(r'[0-9]+', sys.argv[2]):
        sys.exit('uso: python test_pilha_da_galeria.py --gravar <numero da decisao>')
    numero = int(sys.argv[2])
    if ARQUIVO.exists():
        atual = json.loads(ARQUIVO.read_text(encoding='utf-8')).get('decisao')
        if isinstance(atual, int) and numero <= atual:
            sys.exit('a rede da pilha foi gravada com a decisao %d: regravar pede o numero de uma decisao nova' % atual)
    # fora do pytest o conftest nao desliga o rastro, e uma falha engolida na medida iria para a pasta de dados
    os.environ.setdefault(rastro.VARIAVEL_SEM_JOB, rastro.DESLIGADO)
    gravar(numero)
    print('gravada em', ARQUIVO)
