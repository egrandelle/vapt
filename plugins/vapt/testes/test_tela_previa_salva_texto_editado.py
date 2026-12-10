# -*- coding: utf-8 -*-
"""F9 (relato do Duda, 10/12): a previa do passo 5 ("Render e aprovacao") do formato salvo sem render em dia
(estado.palcos_salvos) mostrava o texto do PSD no lugar do texto editado pelo DA. No job do teste, o titulo de duas
cores "Um KV. / Todos os formatos. / Num vapt." quebrado com Enter em "Todos os / formatos." aparecia sem a quebra. A
derivacao gravada estava certa; so a previa do passo 5 lia as linhas do PSD.

Criterios de pronto cobertos aqui:
  - o elemento com texto_editado na derivacao gravada sai na previa do passo 5 nas linhas do texto editado, com a cor
    de cada trecho do KV (a mesma regra do palco do passo 4, edicao.trocar_texto, e do render);
  - a quebra da familia sobre o texto editado vale tambem ali (derivacao.quebras.linhas_editadas);
  - o alinhamento das linhas escolhido pelo DA (alinhamento_do_da) chega a previa do passo 5;
  - o elemento sem edicao fica como antes.
Tudo sintetico: o laudo de apoio.derivacao com os trechos do titulo do relato na camada 40."""
import copy

import pytest

from apoio import derivacao as ap
from vapt.derivacao import nucleo as nd
from vapt.derivacao import quebras as mq
from vapt.tela import estado as te

PRETO, AZUL = '#000000', '#0000FF'
FACES = {'X': 'fx'}
CAMADA = 40
EDITADO = 'Um KV.\nTodos os\nformatos.\nNum vapt.'


def _run(inicio, texto, cor):
    return {'inicio': inicio, 'fim': inicio + len(texto), 'texto': texto, 'tem_tinta': bool(texto.strip()),
            'fonte_ps': 'X', 'cor_hex': cor, 'corpo_efetivo': 20.0, 'corpo_espaco_texto': 10.0,
            'autoleading': True, 'tracking': 0, 'kerning': None}


@pytest.fixture(scope='module')
def kv_do_relato():
    b, laudo = ap.briefing(), ap.laudo()
    runs = [_run(0, 'Um KV.\rTodos os formatos.\r', PRETO), _run(26, 'Num vapt.', AZUL)]
    conteudo = ''.join(r['texto'] for r in runs)
    camada = next(c for c in laudo['camadas'] if c['identidade']['layer_id'] == CAMADA)
    camada['texto'] = dict(camada.get('texto') or {}, conteudo=conteudo, runs=runs,
                           matriz=[1.0, 0.0, 0.0, 1.0, 0.0, 0.0],
                           paragrafos=[{'inicio': 0, 'fim': len(conteudo) + 1, 'justificacao': 'LEFT',
                                        'auto_leading_fator': 1.2}])
    r = nd.derivar_em_memoria(nd.contexto(laudo, b))
    base = te.pecas_base(laudo, {}, FACES.get)
    assert base[CAMADA]['tipo'] == 'texto'
    el = next(e for e in r['formatos']['perto']['elementos'] if CAMADA in (e.get('layer_ids') or []))
    return {'r': r, 'laudo': laudo, 'base': base, 'el': el['id']}


def _salvo(kv, **mudar):
    d = copy.deepcopy(kv['r']['formatos']['perto'])
    el = next(e for e in d['elementos'] if e['id'] == kv['el'])
    el.update(mudar)
    return te.palcos_salvos({'perto': d}, kv['r']['kv'], kv['laudo'], kv['base'])['perto']


def _peca(palco, kv):
    return next(p for p in palco['pecas'] if p.get('camada') == CAMADA)


def _linhas(p):
    return [''.join(t['texto'] for t in ln['trechos']) for ln in p['linhas']]


def _cores(p):
    return [sorted({t['cor'] for t in ln['trechos'] if t['texto'].strip()}) for ln in p['linhas']]


def test_sem_edicao_a_previa_salva_tem_as_linhas_do_psd(kv_do_relato):
    p = _peca(_salvo(kv_do_relato), kv_do_relato)
    assert _linhas(p) == ['Um KV.', 'Todos os formatos.', 'Num vapt.']
    assert not p.get('texto_editado')


def test_texto_editado_com_enter_sai_na_previa_do_passo_5_com_as_cores(kv_do_relato):
    p = _peca(_salvo(kv_do_relato, texto_editado=EDITADO, quebras='do_texto_editado'), kv_do_relato)
    assert _linhas(p) == ['Um KV.', 'Todos os', 'formatos.', 'Num vapt.']
    assert _cores(p) == [[PRETO], [PRETO], [PRETO], [AZUL]]
    assert p.get('texto_editado') is True


def test_quebra_da_familia_sobre_o_texto_editado_vale_na_previa_do_passo_5(kv_do_relato):
    # a familia junta "Todos os" e "formatos." de volta (fica a primeira e a terceira quebra do texto editado)
    item = {'layer_id': CAMADA, 'aprovadas': [0, 2], 'inseridas': []}
    p = _peca(_salvo(kv_do_relato, texto_editado=EDITADO, quebras={'familia': [item]}), kv_do_relato)
    assert _linhas(p) == mq.linhas_editadas(EDITADO, item) == ['Um KV.', 'Todos os formatos.', 'Num vapt.']
    assert _cores(p)[-1] == [AZUL]


def test_alinhamento_do_da_chega_a_previa_do_passo_5(kv_do_relato):
    alinhado = {'camadas': [{'layer_id': CAMADA, 'justificacao': 'CENTER', 'desvio': 0.0}]}
    p = _peca(_salvo(kv_do_relato, texto_editado=EDITADO, quebras='do_texto_editado', alinhamento_do_da=alinhado),
              kv_do_relato)
    assert p['alinhamento'] == 'centro' and p['alinhamento_kv'] == 'esquerda'
    so_alinhado = _peca(_salvo(kv_do_relato, alinhamento_do_da=alinhado), kv_do_relato)
    assert so_alinhado['alinhamento'] == 'centro'
    assert _linhas(so_alinhado) == ['Um KV.', 'Todos os formatos.', 'Num vapt.']


def test_os_outros_elementos_ficam_como_antes(kv_do_relato):
    antes = te.palco(kv_do_relato['r']['formatos']['perto'], kv_do_relato['r']['kv'], kv_do_relato['laudo'],
                     kv_do_relato['base'])
    depois = _salvo(kv_do_relato, texto_editado=EDITADO, quebras='do_texto_editado')
    assert [p for p in depois['pecas'] if p.get('camada') != CAMADA] == \
        [p for p in antes['pecas'] if p.get('camada') != CAMADA]
