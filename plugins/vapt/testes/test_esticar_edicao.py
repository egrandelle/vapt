# -*- coding: utf-8 -*-
"""Item 7, decisao 222: achatar e esticar um elemento (frente A: o motor de edicoes, os esquemas, os limites, o Salvar
e o palco do servidor), escrito antes do resto.

Criterios de pronto cobertos aqui (secao 7.1 da spec do item 7):
  - os esquemas rascunho-tela/1 e briefing/1 aceitam a edicao esticar (fator_x, fator_y, fx e fy opcionais) so de um
    elemento, e a caixa copiada com esticado;
  - aplicar estica cada eixo em volta do ponto fixo; o escalar depois mantem a deformacao;
  - escalas_xy, escala_fora por eixo e esticados; escalas() continua o de antes;
  - o esticar nao encaixa (185), tira so a intencao do eixo que mudou e nao tira o elemento do grupo do DA;
  - quem pode esticar (recusa_do_esticar) para cada funcao do enum, com a frase de quem nao pode;
  - a caixa copiada com esticado e a conferencia da copia (215) por eixo;
  - a previa estica o circulo do packshot e recusa o esticar do titulo; o estado manda quem pode; o rascunho recusa
    o esticar fora dos limites; o palco mapeia a caixa por eixo;
  - o "Salvar e seguir" nao confunde o esticar recusado com o texto sem caractere.
Tudo sintetico."""
import copy
import json
import math
import random

import pytest

from apoio import derivacao as ap
from apoio import leitura as alei
from apoio import job as ajob
from apoio import grupo as agru
from apoio import kv_hostil as ahos
from apoio import material as amat
from apoio import servidor as asrv
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.tela import edicao as ed
from vapt.tela import rascunho as tr

EXATO = 1e-9  # numero-neutro: folga do float nas contas exatas


# ------------------------------------------------------------------ 1. os esquemas
def _rascunho(edicoes):
    return {'esquema': tr.ESQUEMA, 'job_id': '0' * 32, 'laudo_sha256': '0' * 64, 'origem': 'rascunho',
            'atualizado_em': '2026-12-01T10:00:00', 'familias': {'h-1': {'versao': None, 'confirmada': False,
                                                                       'edicoes': edicoes}}}


def _briefing(edicoes):
    b = ap.briefing(funcoes={1: 'fundo'}, formatos=[ap.formato('h1', 800, 400)])
    b['composicoes'] = [{'familia': 'horizontal-1', 'formatos': ['h1'], 'versao': None, 'edicoes': list(edicoes),
                         'confirmada': False, 'confirmacao': None}]
    return b


def _passa(dado, esquema):
    try:
        contratos.validar(dado, esquema)
        return True
    except contratos.ErroContrato:
        return False


CAIXA = {'elemento': 'el41', 'acao': 'caixa', 'caixa': [0.1, 0.1, 0.3, 0.2], 'doc': [10, 10, 30, 20], 'arquivo': 'h1',
         'medida': [800, 400], 'sangra': {'esq': False, 'topo': False, 'dir': False, 'base': False}}


@pytest.mark.parametrize('edicao, vale', [
    (alei.esticar('el41', 1.5, 1), True),
    (alei.esticar('el41', 1.5, 1, fx=0, fy=0.5), True),
    (alei.esticar('el41', 1, 0.3, fx=0.5, fy=1), True),
    ({'elemento': 'el41', 'acao': 'esticar', 'fator_y': 1}, False),
    ({'elemento': 'el41', 'acao': 'esticar', 'fator_x': 1.5}, False),
    (alei.esticar('el41', 0, 1), False),
    (alei.esticar('el41', -1, 1), False),
    (alei.esticar('el41', 1.5, 1, elementos=['el41', 'el42']), False),
    (alei.esticar('el41', 1.5, 1, fator=2), False),
    ({'elemento': 'el41', 'acao': 'escalar', 'fator': 2, 'fator_x': 2}, False),
    ({'elemento': 'el41', 'acao': 'mover', 'dx': 0.1, 'dy': 0, 'fator_y': 2}, False),
    ({'elemento': 'el41', 'acao': 'escalar', 'fator': 2, 'esticado': True}, False),
    (alei.esticar('el41', 1.5, 1, esticado=True), False),
    (dict(CAIXA, esticado=True), True),
    (dict(CAIXA), True),
])
def test_esquemas_aceitam_o_esticar_so_de_um_elemento(edicao, vale):
    assert _passa(_rascunho([edicao]), tr.ESQUEMA) is vale
    assert _passa(_briefing([edicao]), mb.ESQUEMA) is vale


# ------------------------------------------------------------------ 2 e 3. aplicar
C = [100.0, 50.0, 200.0, 150.0]


@pytest.mark.parametrize('alca, edicao, esperado', [
    ('e', alei.esticar('a', 1.5, 1, fx=0, fy=0.5), [100.0, 50.0, 250.0, 150.0]),
    ('w', alei.esticar('a', 1.5, 1, fx=1, fy=0.5), [50.0, 50.0, 200.0, 150.0]),
    ('s', alei.esticar('a', 1, 0.5, fx=0.5, fy=0), [100.0, 50.0, 200.0, 100.0]),
    ('n', alei.esticar('a', 1, 2, fx=0.5, fy=1), [100.0, -50.0, 200.0, 150.0]),
    ('meio', alei.esticar('a', 2, 0.5), [50.0, 75.0, 250.0, 125.0]),
])
def test_aplicar_estica_em_volta_do_ponto_fixo(alca, edicao, esperado):
    depois, apagados, _t, mexidos = ed.aplicar({'a': list(C), 'b': [0.0, 0.0, 10.0, 10.0]}, [edicao], 400, 200)
    assert depois['a'] == pytest.approx(esperado, abs=EXATO), alca
    assert depois['b'] == [0.0, 0.0, 10.0, 10.0] and apagados == [] and mexidos == ['a']


def test_aplicar_recusa_acao_desconhecida():
    with pytest.raises(ValueError):
        ed.aplicar({'a': list(C)}, [{'elemento': 'a', 'acao': 'girar', 'fator': 2}], 400, 200)


def test_escalar_depois_do_esticar_mantem_a_deformacao():
    eds = [alei.esticar('a', 1.5, 1, fx=0, fy=0.5), {'elemento': 'a', 'acao': 'escalar', 'fator': 2.0}]
    c = ed.aplicar({'a': list(C)}, eds, 400, 200)[0]['a']
    assert c[2] - c[0] == pytest.approx(3 * (C[2] - C[0]), abs=EXATO)
    assert c[3] - c[1] == pytest.approx(2 * (C[3] - C[1]), abs=EXATO)
    assert (c[2] - c[0]) / (c[3] - c[1]) == pytest.approx(1.5 * (C[2] - C[0]) / (C[3] - C[1]), abs=EXATO)
    assert ed.escalas_xy(eds) == {'a': (pytest.approx(3.0), pytest.approx(2.0))}


# ------------------------------------------------------------------ 4 e 5. o tamanho por eixo e os limites
def test_escalas_xy_e_escalas():
    eds = [{'elemento': 'a', 'acao': 'escalar', 'fator': 2.0}, alei.esticar('a', 1.5, 0.5),
           {'elemento': 'a', 'elementos': ['a', 'b'], 'acao': 'escalar', 'fator': 0.5}, alei.esticar('c', 1, 3)]
    assert ed.escalas_xy(eds) == {'a': pytest.approx((1.5, 0.5)), 'b': pytest.approx((0.5, 0.5)),
                                  'c': pytest.approx((1.0, 3.0))}
    # escalas() e o de antes: o tamanho proporcional, sem o esticar
    assert ed.escalas(eds) == {'a': pytest.approx(1.0), 'b': pytest.approx(0.5)}
    # apagar e caixa voltam a (1, 1) e tiram o elemento
    assert ed.escalas_xy(eds + [{'elemento': 'a', 'acao': 'apagar'}, dict(CAIXA, elemento='c')]) == {
        'b': pytest.approx((0.5, 0.5))}
    # sem esticar, os dois eixos sao o mesmo produto, na mesma ordem
    so = [{'elemento': 'a', 'acao': 'escalar', 'fator': f} for f in (0.7, 1.3, 1.1, 0.9)]
    sx, sy = ed.escalas_xy(so)['a']
    assert sx == sy == ed.escalas(so)['a']


@pytest.mark.parametrize('eds, fora', [
    ([alei.esticar('a', 11, 1)], ['a']),
    ([alei.esticar('a', 0.2, 1)], ['a']),
    ([alei.esticar('a', 1, 0.2)], ['a']),
    ([alei.esticar('a', 4, 1), {'elemento': 'a', 'acao': 'escalar', 'fator': 3}], ['a']),
    ([alei.esticar('a', 0.3, 0.3), {'elemento': 'a', 'acao': 'escalar', 'fator': 6}], []),
    ([alei.esticar('a', 10, 0.25)], []),
    ([alei.esticar('a', 1e308, 1), alei.esticar('a', 1e-308, 1)], ['a']),
    ([alei.esticar('a', 1, 1e-308), alei.esticar('a', 1, 1e308)], ['a']),
    ([alei.esticar('a', 3, 1), alei.esticar('b', 0.5, 2)], []),
])
def test_escala_fora_confere_cada_eixo(eds, fora):
    assert ed.escala_fora(eds) == fora


def test_escala_fora_por_eixo_passa_o_que_ja_estava_gravado_fora():
    # o eixo ja gravado fora do limite passa enquanto nao vai mais longe dele; o outro eixo segue a regra
    antes = [alei.esticar('a', 0.2, 1)]
    assert ed.escala_fora(antes) == ['a']
    assert ed.escala_fora(antes, antes) == []
    assert ed.escala_fora(antes + [alei.esticar('a', 1.1, 1.5)], antes) == []
    assert ed.escala_fora(antes + [alei.esticar('a', 0.9, 1)], antes) == ['a']
    assert ed.escala_fora(antes + [alei.esticar('a', 1, 11)], antes) == ['a']


def test_escala_fora_sem_esticar_e_a_de_antes():
    # a conta de antes, copiada da 0.19.7, contra a nova, com escalares aleatorios de semente fixa
    def antiga(edicoes, antes=None):
        menor, maior = ed.limites_da_escala()
        baixo, alto = menor * (1 - ed.FOLGA_ESCALA), maior * (1 + ed.FOLGA_ESCALA)
        piso, teto = baixo * menor / maior, alto * maior / menor
        velho = ed.escalas(antes or [])
        passos = ed._passos(edicoes)
        fora = []
        for eid, s in ed.escalas(edicoes).items():
            if not all(math.isfinite(p) and piso <= p <= teto for p in passos.get(eid, ())):
                fora.append(eid)
                continue
            if baixo <= s <= alto:
                continue
            v = velho.get(eid)
            if v is not None and ((s < baixo and v < baixo and s >= v * (1 - ed.FOLGA_ESCALA)) or
                                  (s > alto and v > alto and s <= v * (1 + ed.FOLGA_ESCALA))):
                continue
            fora.append(eid)
        return sorted(fora)
    sorte = random.Random(222)  # numero-neutro: semente
    for _n in range(300):  # numero-neutro: casos
        eds = []
        for _k in range(sorte.randint(1, 6)):  # numero-neutro: edicoes por caso
            eid = sorte.choice(['a', 'b', 'c'])
            r = sorte.random()
            if r < 0.15:  # numero-neutro: chance de apagar
                eds.append({'elemento': eid, 'acao': 'apagar'})
            elif r < 0.3:  # numero-neutro: chance do grupo
                eds.append({'elemento': 'a', 'elementos': ['a', 'b'], 'acao': 'escalar',
                            'fator': round(sorte.uniform(0.05, 12), 6)})
            else:
                eds.append({'elemento': eid, 'acao': 'escalar', 'fator': round(sorte.uniform(0.05, 12), 6)})
        corte = sorte.randint(0, len(eds))
        assert ed.escala_fora(eds) == antiga(eds)
        assert ed.escala_fora(eds, eds[:corte]) == antiga(eds, eds[:corte])


# ------------------------------------------------------------------ 6, 7 e 8. encaixe, intencao e grupo
def test_esticar_nao_encaixa_a_borda_que_anda():
    W, H = 1920, 1080
    tol = ed.tolerancia(W, H)
    a = [100.0, 100.0, 200.0, 150.0]
    # a direita do vizinho fica 3 px alem de onde a borda direita do a vai parar (250), abaixo da tolerancia
    b = [203.0, 500.0, 253.0, 550.0]
    assert 3 < tol
    caixas = {'a': list(a), 'b': list(b)}
    novas, _ap, _t, mexidos, alinhados = ed.editar(caixas, [alei.esticar('a', 1.5, 1, fx=0, fy=0.5)], W, H)
    assert novas['a'] == pytest.approx([100.0, 100.0, 250.0, 150.0], abs=EXATO)
    assert novas['b'] == b and alinhados == [] and mexidos == ['a']
    # o mover ate o mesmo lugar encaixa na linha do vizinho (o encaixe da 185 continua no mover)
    mover = {'elemento': 'a', 'acao': 'mover', 'dx': 50.0 / W, 'dy': 0.0}
    novas_m, _ap, _t, _m, alinhados_m = ed.editar({'a': [150.0, 100.0, 200.0, 150.0], 'b': list(b)}, [mover], W, H)
    assert novas_m['a'][2] == pytest.approx(253.0) and alinhados_m


def test_esticar_tira_so_a_intencao_do_eixo_que_mudou():
    alinhar = [{'elemento': 'a', 'acao': 'alinhar', 'alvo': 'margem_esquerda', 'referencia': 'margem'},
               {'elemento': 'a', 'acao': 'alinhar', 'alvo': 'topo', 'referencia': 'margem'}]
    assert {i['eixo'] for i in ed.intencoes(alinhar)} == {'x', 'y'}
    assert [i['eixo'] for i in ed.intencoes(alinhar + [alei.esticar('a', 1.5, 1, fx=0, fy=0.5)])] == ['y']
    assert [i['eixo'] for i in ed.intencoes(alinhar + [alei.esticar('a', 1, 0.8, fx=0.5, fy=0)])] == ['x']
    assert ed.intencoes(alinhar + [alei.esticar('a', 1.2, 0.8)]) == []
    assert len(ed.intencoes(alinhar + [alei.esticar('a', 1, 1)])) == 2


def test_esticar_nao_tira_o_elemento_do_grupo():
    g = [{'elemento': 'a', 'elementos': ['a', 'b', 'c'], 'acao': 'mover', 'dx': 0.0, 'dy': 0.1}]
    assert ed.grupos(g + [alei.esticar('b', 1.5, 1, fx=0, fy=0.5)]) == ed.grupos(g) == [['a', 'b', 'c']]


# ------------------------------------------------------------------ 9. quem pode esticar
def _elementos_por_funcao():
    """Os elementos da mestre de um laudo sintetico com uma camada por funcao que desenha (a de texto ora de texto,
    ora de pixel)."""
    from vapt.derivacao import elementos as me
    from vapt.derivacao import nucleo as nd
    funcs = [f for f in mb.CLASSES if mb.CLASSES[f] not in ed.CLASSES_SEM_DESENHO]
    camadas, funcoes = [], {}
    for n, f in enumerate(funcs):
        lid = 100 + n  # numero-neutro: ids das camadas
        x, y = 10 + (n % 6) * 60, 10 + (n // 6) * 45  # numero-neutro: grade das camadas
        tipo = 'texto' if mb.CLASSES[f] == 'texto' and n % 2 == 0 else 'pixel'
        camadas.append(ap.camada(lid, tipo, [x, y, x + 40, y + 30]))
        funcoes[lid] = f
    regras, ancoras = dict(ap.REGRAS), dict(ap.ANCORAS)
    for f in funcs:
        regras.setdefault(f, 'raiz_area')
        ancoras.setdefault(f, ('centro', 'meio'))
    laudo = ap.laudo(400, 200, camadas)
    b = ap.briefing(funcoes=funcoes, regras=regras, ancoras=ancoras,
                    indeterminado={k: 'raiz_area' for k, v in funcoes.items() if v == 'indeterminado'})
    assert mb.conferir(laudo, b) == []
    ctx = nd.contexto(laudo, b)
    m = me.montar(ctx['laudo'], ctx['resolvidas'], ctx['info']['quadro'], ctx['ds'])
    return {e['funcao']: e for e in m['elementos']}


def test_quem_pode_esticar_em_cada_funcao_do_enum():
    els = _elementos_por_funcao()
    esperado = {}
    for f, classe in mb.CLASSES.items():
        if classe in ed.CLASSES_SEM_DESENHO:
            continue
        if classe == 'base':
            esperado[f] = None
        elif classe == 'texto':
            esperado[f] = ed.TEXTO_ESTICAR_TEXTO
        elif f == 'icone_de_cta':
            esperado[f] = ed.TEXTO_ESTICAR_ICONE
        elif classe == 'marca':
            esperado[f] = ed.TEXTO_ESTICAR_MARCA
        else:
            esperado[f] = ed.TEXTO_ESTICAR_SEM_FUNCAO
    assert sorted(els) == sorted(esperado)
    for f, e in els.items():
        assert ed.recusa_do_esticar(e) == esperado[f], f
        assert ed.pode_esticar(e) is (esperado[f] is None)
    assert {f for f, v in esperado.items() if v is None} == {'fundo', 'imagem', 'sujeito', 'veu_de_legibilidade',
                                                             'grafismo'}


@pytest.mark.parametrize('el, frase', [
    ({'id': 'el1', 'funcao': 'imagem', 'membros_funcoes': {1: 'logo_principal', 2: 'imagem'}}, 'MARCA'),
    ({'id': 'el1', 'funcao': 'imagem', 'membros_funcoes': {1: 'icone_de_cta', 2: 'imagem'}}, 'ICONE'),
    ({'id': 'el1', 'funcao': 'imagem', 'membros_funcoes': {1: 'icone_de_cta', 2: 'selo'}}, 'MARCA'),
    ({'id': 'el1', 'funcao': 'imagem', 'texto_como_imagem': [3]}, 'TEXTO'),
    ({'id': 'el1', 'funcao': 'indeterminado', 'texto': True}, 'TEXTO'),
    ({'id': 'el1', 'funcao': 'indeterminado', 'membros_funcoes': {1: 'indeterminado', 2: 'imagem'}}, 'SEM_FUNCAO'),
    ({'id': 'el1', 'funcao': 'sujeito', 'membros_funcoes': {1: 'sujeito', 2: 'ajuste_global'}}, None),
    ({'id': 'el1', 'funcao': 'fundo', 'membros_funcoes': {1: 'fundo', 2: 'ajuste_global'}}, None),
    ({'id': 'el1', 'funcao': 'grafismo', 'membros_funcoes': {1: 'grafismo', 2: 'estrutura', 3: 'imagem'}}, None),
    ({'id': 'el1', 'funcao': 'ajuste_global', 'membros_funcoes': {1: 'ajuste_global', 2: 'fora_da_peca'}}, 'OUTRO'),
    ({'id': 'el1', 'funcao': None}, 'OUTRO'),
])
def test_quem_pode_esticar_no_bloco(el, frase):
    assert ed.recusa_do_esticar(el) == (None if frase is None else getattr(ed, 'TEXTO_ESTICAR_' + frase))


# ------------------------------------------------------------------ 10 e 11. esticados e a caixa copiada
def test_esticados():
    assert ed.esticados([]) == []
    assert ed.esticados([alei.esticar('b', 1.5, 1), alei.esticar('a', 1, 2)]) == ['a', 'b']
    assert ed.esticados([alei.esticar('a', 1.5, 1), dict(CAIXA, elemento='a')]) == []
    assert ed.esticados([dict(CAIXA, elemento='a', esticado=True)]) == ['a']
    assert ed.esticados([alei.esticar('a', 1.5, 1), {'elemento': 'a', 'acao': 'apagar'}]) == []
    assert ed.esticados([alei.esticar('a', 1.5, 1), {'elemento': 'a', 'acao': 'escalar', 'fator': 2}]) == ['a']
    assert ed.esticados([{'elemento': 'a', 'acao': 'escalar', 'fator': 2}]) == []


def test_caixa_copiada_esticada_vai_por_eixo_a_mestre_de_agora():
    W, H = 1000.0, 500.0
    doc = [100.0, 200.0, 300.0, 300.0]
    c = [50.0, 40.0, 350.0, 90.0]  # sx = 300 / 200 = 1,5; sy = 50 / 100 = 0,5
    caixa = {'elemento': 'el1', 'acao': 'caixa', 'arquivo': 'f', 'medida': [W, H], 'doc': list(doc),
             'caixa': [c[0] / W, c[1] / H, c[2] / W, c[3] / H],
             'sangra': {'esq': False, 'topo': False, 'dir': False, 'base': False}}
    m = [80.0, 180.0, 340.0, 340.0]
    nova = ed.caixa_copiada(dict(caixa, esticado=True), W, H, m)
    assert nova == pytest.approx([c[0] + 1.5 * (m[0] - doc[0]), c[1] + 0.5 * (m[1] - doc[1]),
                                  c[0] + 1.5 * (m[2] - doc[0]), c[1] + 0.5 * (m[3] - doc[1])], abs=EXATO)
    # sem o campo, a conta de antes (s pela largura nos dois eixos)
    s = 1.5
    assert ed.caixa_copiada(caixa, W, H, m) == pytest.approx(
        [c[0] + s * (m[0] - doc[0]), c[1] + s * (m[1] - doc[1]), c[0] + s * (m[2] - doc[0]),
         c[1] + s * (m[3] - doc[1])], abs=EXATO)
    # a mesma mestre: a propria caixa, com ou sem o campo
    assert ed.caixa_copiada(dict(caixa, esticado=True), W, H, doc) == pytest.approx(c, abs=EXATO)


# ------------------------------------------------------------------ 12. a conferencia da copia por eixo
def _lay(caixa, esticados=()):
    kv = {'elementos': [{'id': 'el1', 'caixa': [10.0, 20.0, 50.0, 40.0], 'caixa_doc': [100.0, 200.0, 140.0, 220.0],
                         'escala_na_mestre': 1.0, 'sangra': {'esq': False, 'topo': False, 'dir': False,
                                                             'base': False}}]}
    lay = {'cf': {'kv': kv}, 'caixas': {'el1': list(caixa)}, 'caixas_visiveis': {'el1': list(caixa)},
           'sangra': {'el1': dict(kv['elementos'][0]['sangra'])},
           'apagados': [], 'textos': {}, 'alinhamentos': {}, 'copiados': ['el1']}
    if esticados:
        lay['esticados'] = list(esticados)
    return lay


def test_conferir_copia_mede_a_altura_do_esticado():
    esticada = [20.0, 30.0, 80.0, 40.0]  # 1,5 na largura e 0,5 na altura
    assert ed.conferir_copia(_lay(esticada, ['el1']), _lay(esticada, ['el1'])) == []
    errada = [20.0, 30.0, 80.0, 42.0]  # 2 px de erro no y de baixo do destino
    detalhe = ed.conferir_copia(_lay(esticada, ['el1']), _lay(errada, ['el1']))
    assert any(d.startswith('transformacao el1') for d in detalhe), detalhe
    # a conta de antes (s pela largura) nao via o erro da altura na transformacao
    detalhe_antes = ed.conferir_copia(_lay(esticada), _lay(errada))
    assert not any(d.startswith('transformacao el1') for d in detalhe_antes), detalhe_antes


def test_transformacao_da_copia_sem_esticado_e_a_de_antes():
    def antiga(cf, caixas, k):
        e = next(x for x in cf['kv']['elementos'] if x['id'] == k)
        c, m = [float(v) for v in caixas[k]], [float(v) for v in e['caixa']]
        if m[2] > m[0]:
            s = (c[2] - c[0]) / (m[2] - m[0])
        else:
            s = (c[3] - c[1]) / (m[3] - m[1]) if m[3] > m[1] else 1.0
        s *= float(e.get('escala_na_mestre') or 1.0)
        return s, [float(v) for v in e['caixa_doc'][:2]], c[:2], [float(v) for v in e['caixa_doc']]

    def levar_antigo(t, b):
        s, o, d = t[0], t[1], t[2]
        return [s * (b[0] - o[0]) + d[0], s * (b[1] - o[1]) + d[1], s * (b[2] - o[0]) + d[0],
                s * (b[3] - o[1]) + d[1]]
    sorte = random.Random(215)  # numero-neutro: semente
    for _n in range(200):  # numero-neutro: casos
        m = [sorte.uniform(-50, 50) for _i in range(2)]
        largura = sorte.choice([0.0, sorte.uniform(1, 300)])
        altura = sorte.choice([0.0, sorte.uniform(1, 300)])
        mestre = [m[0], m[1], m[0] + largura, m[1] + altura]
        doc = [sorte.uniform(0, 900) for _i in range(2)]
        doc = doc + [doc[0] + sorte.uniform(1, 400), doc[1] + sorte.uniform(1, 400)]
        cf = {'kv': {'elementos': [{'id': 'el1', 'caixa': mestre, 'caixa_doc': doc,
                                    'escala_na_mestre': sorte.choice([None, sorte.uniform(0.2, 3)])}]}}
        c = [sorte.uniform(-100, 900) for _i in range(2)]
        caixas = {'el1': [c[0], c[1], c[0] + sorte.uniform(0, 500), c[1] + sorte.uniform(0, 500)]}
        velho, novo = antiga(cf, caixas, 'el1'), ed._transformacao(cf, caixas, 'el1')
        assert novo[0] == novo[1] == velho[0] and novo[2:] == velho[1:]
        b = [sorte.uniform(-500, 500) for _i in range(4)]
        assert ed._levar(novo, b) == levar_antigo(velho, b)


# ------------------------------------------------------------------ 13 e 14. a previa e o estado no job sintetico
def _ids(conteudo):
    """{'titulo', 'circulo', 'fundo', 'garrafa', 'copo'}: os ids dos elementos do packshot sintetico."""
    els = conteudo['estado']['funcoes']['palco_kv']['elementos']
    por_nome = {e['nome']: e['id'] for e in els}
    return {k: por_nome[v] for k, v in amat.NOMES.items()}


def test_previa_estica_o_circulo_e_os_outros_arquivos_seguem(job_grupo, conteudo_grupo):  # noqa: F811
    gid = agru.familia(conteudo_grupo)
    circulo = _ids(conteudo_grupo)['circulo']
    antes = alei.caixas_da_previa(conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': []}))
    r = conteudo_grupo['editar']({'familia': gid, 'versao': None,
                                  'edicoes': [alei.esticar(circulo, 1.5, 1, fx=0, fy=0.5)]})
    assert r is not None and r['recusas'] == []
    depois = alei.caixas_da_previa(r)
    a, d = antes[agru.REF][circulo], depois[agru.REF][circulo]
    assert d[2] - d[0] == pytest.approx(1.5 * (a[2] - a[0]), abs=0.01)
    assert d[3] - d[1] == pytest.approx(a[3] - a[1], abs=0.01)
    assert d[0] == pytest.approx(a[0], abs=0.01)
    razao = (d[2] - d[0]) / (d[3] - d[1])
    for fid, _w, _h in agru.HORIZONTAIS:
        if fid != agru.REF:
            c = depois[fid][circulo]
            assert (c[2] - c[0]) / (c[3] - c[1]) == pytest.approx(razao, abs=1e-3), fid


def test_previa_estica_a_peca_do_circulo_junto(job_grupo, conteudo_grupo):  # noqa: F811
    gid = agru.familia(conteudo_grupo)
    circulo = _ids(conteudo_grupo)['circulo']
    r = conteudo_grupo['editar']({'familia': gid, 'versao': None,
                                  'edicoes': [alei.esticar(circulo, 1.5, 1, fx=0, fy=0.5)]})
    m = next(x for x in r['membros'] if x['formato'] == agru.REF)
    el = next(e for e in m['palco']['elementos'] if e['id'] == circulo)
    pecas = [p for p in m['palco']['pecas'] if p['elemento'] == circulo]
    assert pecas
    for p in pecas:
        assert p['caixa'] == pytest.approx(el['caixa'], abs=0.01)


def test_previa_recusa_o_esticar_do_titulo(job_grupo, conteudo_grupo):  # noqa: F811
    gid = agru.familia(conteudo_grupo)
    titulo = _ids(conteudo_grupo)['titulo']
    sem = conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': []})
    r = conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': [alei.esticar(titulo, 1.5, 1)]})
    assert r['recusas'] == [{'elemento': titulo, 'acao': 'esticar', 'texto': ed.TEXTO_ESTICAR_TEXTO}]
    assert ed.hash_dos_layouts(r) == ed.hash_dos_layouts(sem)


def test_estado_manda_quem_pode_esticar(conteudo_grupo):  # noqa: F811
    ids = _ids(conteudo_grupo)
    esticar = conteudo_grupo['estado']['edicao']['esticar']
    assert sorted(esticar['pode']) == sorted(ids[k] for k in ('fundo', 'circulo', 'garrafa', 'copo'))
    assert esticar['frases'] == {ids['titulo']: ed.TEXTO_ESTICAR_TEXTO}
    # fora do palco: o hash dos layouts nao depende dele
    assert 'esticar' not in json.dumps(conteudo_grupo['estado']['funcoes']['palco_kv'])


# ------------------------------------------------------------------ 15. o rascunho e o Editor.conferir
def test_rascunho_e_previa_recusam_o_esticar_fora(job_grupo, conteudo_grupo):  # noqa: F811
    job = job_grupo['job']
    gid = agru.familia(conteudo_grupo)
    circulo = _ids(conteudo_grupo)['circulo']
    laudo = tr.laudo_sha256(job)
    job_id = conteudo_grupo['estado']['job_id']

    def mandar(edicoes):
        return {'job_id': job_id, 'laudo_sha256': laudo,
                'familias': {gid: {'versao': None, 'confirmada': False, 'edicoes': edicoes}}}
    try:
        with pytest.raises(tr.ErroRascunho) as erro:
            tr.gravar(job, mandar([alei.esticar(circulo, 11.0, 1)]), job_id=job_id, laudo_atual=laudo,
                      origem='rascunho')
        assert erro.value.motivo == 'escala'
        assert not (job / tr.ARQUIVO).exists()
        gravado = tr.gravar(job, mandar([alei.esticar(circulo, 10.0, 0.25, fx=0, fy=0.5)]), job_id=job_id,
                            laudo_atual=laudo, origem='rascunho')
        assert gravado['familias'][gid]['edicoes'][0]['fator_x'] == 10.0
    finally:
        ajob.limpar_rascunho(job)
    garrafa = _ids(conteudo_grupo)['garrafa']
    grupo = alei.esticar(circulo, 1.5, 1, elementos=[circulo, garrafa])
    assert conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': [grupo]}) is None
    assert conteudo_grupo['editar']({'familia': gid, 'versao': None,
                                     'edicoes': [alei.esticar(circulo, 0.1, 1)]}) is None


# ------------------------------------------------------------------ 16. o palco por eixo
def test_mapear_vai_por_eixo():
    from vapt.tela import estado as te

    def antiga(caixa, tr_):
        s, (ox, oy), (dx, dy) = float(tr_['s']), tr_['origem_doc'], tr_['destino']
        return [te._arred(dx + (caixa[0] - ox) * s), te._arred(dy + (caixa[1] - oy) * s),
                te._arred(dx + (caixa[2] - ox) * s), te._arred(dy + (caixa[3] - oy) * s)]
    sorte = random.Random(16)  # numero-neutro: semente
    for _n in range(200):  # numero-neutro: casos
        t = {'s': sorte.uniform(0.01, 5), 'origem_doc': [sorte.uniform(-90, 90), sorte.uniform(-90, 90)],
             'destino': [sorte.uniform(-90, 90), sorte.uniform(-90, 90)], 'recorte_doc': [0, 0, 1, 1]}
        caixa = [sorte.uniform(-500, 500) for _i in range(4)]
        assert te._mapear(caixa, t) == antiga(caixa, t)
    t = {'s': 0.5, 'sx': 2.0, 'sy': 0.5, 'origem_doc': [10.0, 20.0], 'destino': [1.0, 2.0], 'recorte_doc': [0, 0, 1, 1]}
    assert te._mapear([10.0, 20.0, 30.0, 60.0], t) == [1.0, 2.0, 41.0, 22.0]


# ------------------------------------------------------------------ 17. o Salvar e seguir
def test_salvar_nao_confunde_o_esticar_recusado_com_o_texto(tmp_path):
    import shutil

    from vapt.briefing import salvar as bs
    from vapt.tela import estado as te
    modelo = _modelo_salvar(tmp_path)
    job = tmp_path / 'job-salvar'
    shutil.copytree(modelo['job'], job)
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    titulo = alei.titulo(conteudo, gv)
    base = conteudo['editar']({'familia': gv, 'versao': None, 'edicoes': []})
    apoio = next(e['id'] for e in base['membros'][0]['palco']['elementos'] if e['funcao'] == 'texto_de_apoio')
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert bs.pendencias(job, conteudo) == []
    finally:
        s.parar()
    arq = job / tr.ARQUIVO
    gravado = json.loads(arq.read_text(encoding='utf-8'))
    # o arquivo forjado: um esticar no titulo da familia confirmada, sem passar pela tela
    forjado = copy.deepcopy(gravado)
    forjado['familias'][gv]['edicoes'].append(alei.esticar(titulo, 1.5, 1, fx=0, fy=0.5))
    arq.write_text(json.dumps(forjado), encoding='utf-8')
    codigos = [p for p in bs.pendencias(job, conteudo) if p.get('familia') == gv]
    assert not [p for p in codigos if p['codigo'] == 'texto_sem_caractere'], codigos
    # a previa tira o esticar: o layout e o confirmado, e a familia sai sem nada
    assert codigos == []
    # com um texto de fato sem caractere na mesma familia, a frase do texto continua
    forjado['familias'][gv]['edicoes'].append({'elemento': apoio, 'acao': 'texto', 'texto': 'AÇÃO'})
    arq.write_text(json.dumps(forjado), encoding='utf-8')
    assert {'codigo': 'texto_sem_caractere', 'familia': gv} in bs.pendencias(job, conteudo)


def _modelo_salvar(tmp_path):
    """O job do test_tela_salvar (o fixture modelo, de escopo de modulo la), montado aqui."""
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path / 'modelo'
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, amat.psd_hostil(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids[amat.NOME_FORM]: 'titulo',
               ids['quadrado-sintetico']: 'logo_principal',
               ids[amat.NOME_APOIO]: 'texto_de_apoio', ids['solto-sintetico']: 'fora_da_peca'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h, rotacao={'graus': 0, 'sentido': None})
                                               for i, w, h in ahos.FORMATOS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'funcoes': funcoes}
