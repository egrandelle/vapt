# -*- coding: utf-8 -*-
"""A escala da copia do layout entre familias (decisao 242; passo 1 do plano da F10, so testes).

A rede antes de mexer: mede o tamanho de cada elemento de conteudo na copia, nos dois sentidos, em pecas de
proporcao igual ou parecida e tamanho muito diferente.
  - do maior para o menor: cada conteudo diminui pela escala unica da copia (proposta.escala_da_copia), que e a
    razao entre os dois arquivos no eixo que aperta mais. O teste do Duda (10/12) viu essa copia fora de escala na
    tela; a conta do motor nao reproduz, e esta rede trava a conta;
  - do menor para o maior: hoje o conteudo fica do tamanho que tinha (s = 1, nº199, 1, e nº215, 3). A decisao 242
    tira esse teto so na copia: os testes de "hoje" travam o que existe, e os de "decisao 242" ficam como xfail
    estrito ate o passo 2 da F10 (0.28.0).
A figura que cresce para continuar sangrando (a base com crescimento, nº199, 2) fica de fora da medida.
Tudo sintetico: os KVs de apoio.galeria, montados a mao."""
import pytest

from apoio import copia_familias as acop
from apoio import galeria as agal
from vapt.derivacao import galeria as mg
from vapt.derivacao import proposta

REL = 1e-6  # numero-neutro: a razao de tamanho sai da mesma conta, so com o erro do ponto flutuante
CASAS_S = 1e-6  # numero-neutro: o registro da copia guarda s com 6 casas (proposta._arredondar)

EM_PE = [('v540x960', 540, 960), ('v1080x1920', 1080, 1920), ('v2160x3840', 2160, 3840),
         ('v1080x1350', 1080, 1350), ('v300x600', 300, 600), ('v320x480', 320, 480)]
DEITADOS = [('h640x360', 640, 360), ('h1920x1080', 1920, 1080), ('h3840x2160', 3840, 2160),
            ('h1200x628', 1200, 628), ('h300x250', 300, 250)]


@pytest.fixture(scope='module')
def em_pe():
    # o KV em pe da galeria (agal.kv_a): todos os formatos verticais usam a galeria
    return acop.kv(agal.kv_a(), EM_PE)


@pytest.fixture(scope='module')
def deitado():
    return acop.kv(agal.kv_a(), DEITADOS)


def _largura(c):
    return float(c[2]) - float(c[0])


def _razoes(lay_o, lay_t, lay_d):
    """{elemento: largura no destino / largura na origem} dos conteudos que a copia nao fez crescer para sangrar."""
    crescem = {k for k, g in (lay_t['transferencia'].get('crescimento') or {}).items() if g != 1.0}
    saida = {}
    for k, c in lay_d['caixas'].items():
        if k in crescem or k not in lay_o['caixas'] or _largura(lay_o['caixas'][k]) <= 0:
            continue
        saida[k] = _largura(c) / _largura(lay_o['caixas'][k])
    assert saida, 'nenhum conteudo medido'
    return saida


def _quadros(j, de, para):
    q = {}
    for f in (de, para):
        m = proposta.mestre_do_membro(j['ctx'], j['kv'], j['formatos'][f], j['derivados'][f])
        q[f] = proposta.quadros_do_membro(mg.contexto_do_formato(j['ctx'], m, j['formatos'][f], **acop.KW))
    return q[de], q[para]


def _escala_da_copia(j, de, para):
    return proposta.escala_da_copia(*_quadros(j, de, para))


def _razao_das_margens(j, de, para):
    """A razao entre as margens dos dois arquivos no eixo que aperta mais, sem teto: a escala que a decisao 242 pede
    (a nº199, 1, tira so o teto de 1; a escala continua vindo dos quadros, nunca da medida da peca)."""
    qo, qd = _quadros(j, de, para)
    mo, md = qo['margem'], qd['margem']
    return min((md[2] - md[0]) / (mo[2] - mo[0]), (md[3] - md[1]) / (mo[3] - mo[1]))


def _copia(j, de, para, edicoes):
    lay_o, lay_t, _eds, lay_d = acop.copiar(j, de, para, edicoes)
    return lay_o, lay_t, lay_d


# ------------------------------------------------------------------ do maior para o menor: a escala unica

MAIOR_PARA_MENOR = [
    ('em_pe', 'v2160x3840', 'v540x960'),  # 4x, proporcao igual
    ('em_pe', 'v1080x1920', 'v540x960'),  # 2x
    ('em_pe', 'v1080x1920', 'v300x600'),  # proporcao parecida: aperta na largura
    ('em_pe', 'v1080x1920', 'v320x480'),  # proporcao parecida: aperta na altura
    ('deitado', 'h1920x1080', 'h640x360'),  # 3x
    ('deitado', 'h3840x2160', 'h1920x1080'),
    ('deitado', 'h1920x1080', 'h1200x628'),
    ('deitado', 'h1200x628', 'h300x250'),
]


@pytest.mark.parametrize('kv,de,para', MAIOR_PARA_MENOR)
@pytest.mark.parametrize('edicoes', [[], acop.EDICOES_O], ids=['sem_edicao', 'com_edicao'])
def test_do_maior_para_o_menor_cada_conteudo_diminui_pela_escala_da_copia(request, kv, de, para, edicoes):
    j = request.getfixturevalue(kv)
    lay_o, lay_t, lay_d = _copia(j, de, para, edicoes)
    s = _escala_da_copia(j, de, para)
    assert lay_t['transferencia']['s'] == pytest.approx(s, abs=CASAS_S)
    assert s == pytest.approx(_razao_das_margens(j, de, para), rel=REL) and s < 1.0
    for k, r in _razoes(lay_o, lay_t, lay_d).items():
        assert r == pytest.approx(s, rel=REL), (k, r, s)


# ------------------------------------------------------------------ do menor para o maior

MENOR_PARA_MAIOR = [
    ('em_pe', 'v540x960', 'v1080x1920'),  # 2x
    ('em_pe', 'v540x960', 'v2160x3840'),  # 4x
    ('deitado', 'h640x360', 'h1920x1080'),  # 3x
    ('deitado', 'h1920x1080', 'h3840x2160'),  # 2x
]


@pytest.mark.parametrize('kv,de,para', MENOR_PARA_MAIOR)
def test_hoje_do_menor_para_o_maior_o_conteudo_fica_do_tamanho_da_origem(request, kv, de, para):
    # nº199, 1, e nº215, 3: s nunca passa de 1. A decisao 242 muda isto no passo 2 da F10
    j = request.getfixturevalue(kv)
    lay_o, lay_t, lay_d = _copia(j, de, para, [])
    assert lay_t['transferencia']['s'] == 1.0
    assert _escala_da_copia(j, de, para) == 1.0
    for k, r in _razoes(lay_o, lay_t, lay_d).items():
        assert r == pytest.approx(1.0, rel=REL), (k, r)


@pytest.mark.xfail(strict=True, reason='decisao 242: a escala da copia passa de 1 no passo 2 da F10 (0.28.0)')
@pytest.mark.parametrize('kv,de,para', MENOR_PARA_MAIOR)
def test_decisao_242_do_menor_para_o_maior_cada_conteudo_cresce_pela_razao_dos_arquivos(request, kv, de, para):
    j = request.getfixturevalue(kv)
    lay_o, lay_t, lay_d = _copia(j, de, para, [])
    alvo = _razao_das_margens(j, de, para)
    assert alvo > 1.0
    assert lay_t['transferencia']['s'] == pytest.approx(alvo, abs=CASAS_S)
    for k, r in _razoes(lay_o, lay_t, lay_d).items():
        assert r == pytest.approx(alvo, rel=REL), (k, r, alvo)


def test_ida_e_volta_entre_tamanhos_hoje_nao_volta_ao_tamanho_de_partida(em_pe):
    # do 1080x1920 ao 540x960 e de volta: hoje o conteudo volta com metade do tamanho de partida. Com a decisao 242
    # (passo 2 da F10) ele volta ao tamanho de partida, e este teste muda
    j = em_pe
    lay_a, _t1, lay_b = _copia(j, 'v1080x1920', 'v540x960', [])
    lay_bt = proposta.copia_entre_familias(j['ctx'], j['kv'], lay_b, j['formatos']['v1080x1920'], **acop.KW)
    assert lay_bt['transferencia']['s'] == 1.0
    crescem = {k for k, g in (lay_bt['transferencia'].get('crescimento') or {}).items() if g != 1.0}
    medidos = [k for k in lay_bt['caixas'] if k in lay_a['caixas'] and k not in crescem
               and _largura(lay_a['caixas'][k]) > 0]
    assert medidos
    for k in medidos:
        assert _largura(lay_bt['caixas'][k]) / _largura(lay_a['caixas'][k]) == pytest.approx(0.5, rel=REL), k
