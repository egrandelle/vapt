# -*- coding: utf-8 -*-
"""O que o DA nao mexeu fica parado: com o apoio maior, movido, apagado ou alinhado, o titulo e o fundo ficam onde
estavam, na previa e no Salvar."""
import inspect

import pytest

from apoio import nao_mexido as anm
from apoio import previa as apre
from vapt.derivacao import galeria as mg
from vapt.derivacao import proposta
from vapt.tela import edicao as ed
from vapt.tela import estado as te
from sinteticos import kv_a_b as kv


def _confere_parados(antes, depois, mexidos, apagados=()):
    """Cada elemento que o DA nao mexeu fica com a caixa de antes, em todo membro."""
    ca, cd = anm.caixas(antes), anm.caixas(depois)
    assert sorted(ca) == sorted(cd)
    for fid, caixas in cd.items():
        assert sorted(caixas) == sorted(k for k in ca[fid] if k not in apagados), fid
        for k, c in caixas.items():
            if k in mexidos:
                continue
            assert c == pytest.approx(ca[fid][k], abs=anm.TOL), (fid, k, ca[fid][k], c)


def _apoio_maior(j, fator=3.0):
    # o apoio cresce em volta do meio dele, contra o titulo e para o lado do packshot. Na 0.9.4, o encaixe refeito
    # empurrava a assinatura e os produtos para a direita no 970x250, sem o DA mexer neles
    return [{'elemento': anm.el(j, 'apoio'), 'acao': 'escalar', 'fator': fator, 'fx': 0.5, 'fy': 0.5}]


def _avisos(previa, fid=anm.F970):
    m = next(x for x in previa['membros'] if x['formato'] == fid)
    codigos = [f['codigo'] for f in m['falhas']] + [d['codigo'] for d in m['decisoes_do_da']]
    # nada culpa o solver: sem encaixe refeito, o membro e a proposta com as edicoes do DA
    assert m['situacao'] == 'proposta'
    assert 'solver_nao_fecha' not in codigos
    assert 'não fecham' not in ' '.join(f['texto'] for f in m['falhas'])
    return m, codigos


def _mover(j):
    return [{'elemento': anm.el(j, 'apoio'), 'acao': 'mover', 'dx': 0.0, 'dy': -0.12}]


def _apagar(j):
    return [{'elemento': anm.el(j, 'apoio'), 'acao': 'apagar'}]


def _alinhar(j):
    return [{'elemento': anm.el(j, 'apoio'), 'acao': 'alinhar', 'alvo': 'topo', 'referencia': 'margem'}]


def _texto(j):
    return [{'elemento': anm.el(j, 'titulo'), 'acao': 'texto', 'texto': 'HOAX HOAX'}]


def _mover_o_grupo(j):
    ids = [anm.el(j, 'titulo'), anm.el(j, 'apoio')]
    return [{'elemento': ids[0], 'elementos': ids, 'acao': 'mover', 'dx': 0.05, 'dy': 0.0}]


def _grupo_na_margem_direita(j):
    ids = [anm.el(j, 'titulo'), anm.el(j, 'apoio')]
    return [{'elemento': ids[0], 'elementos': ids, 'acao': 'alinhar', 'alvo': 'margem_direita',
             'referencia': 'margem'}]


def test_apoio_maior_deixa_o_titulo_e_o_fundo_onde_estavam(job95, conteudo95):
    antes = anm.previa(conteudo95, [])
    depois = anm.previa(conteudo95, _apoio_maior(job95))
    apoio = anm.el(job95, 'apoio')
    _confere_parados(antes, depois, [apoio])
    ca, cd = anm.caixas(antes)[anm.F970], anm.caixas(depois)[anm.F970]
    for papel in ('titulo', 'fundo'):
        assert cd[anm.el(job95, papel)] == pytest.approx(ca[anm.el(job95, papel)], abs=anm.TOL), papel
    for papel in kv.PACKSHOT + ('assinatura',):
        assert cd[anm.el(job95, papel)] == pytest.approx(ca[anm.el(job95, papel)], abs=anm.TOL), papel
    # o apoio cresceu 3 vezes (a intencao de alinhamento pode encaixar so ele numa linha vizinha, decisao 185)
    a0, a1 = ca[apoio], cd[apoio]
    assert a1[2] - a1[0] == pytest.approx(3.0 * (a0[2] - a0[0]), abs=anm.TOL)


def test_apoio_maior_que_passa_da_borda_avisa_e_nada_culpa_o_solver(job95, conteudo95):
    depois = anm.previa(conteudo95, _apoio_maior(job95))
    a = anm.caixas(depois)[anm.F970][anm.el(job95, 'apoio')]
    assert a[0] < 0, a  # o apoio 3 vezes maior passa da borda esquerda do 970x250
    m, codigos = _avisos(depois)
    # o texto nunca sangra: a tela avisa que ele saiu do formato, e o DA decide
    assert 'fora_do_quadro' in codigos or 'validacao_reprova' in codigos, (m['falhas'], m['decisoes_do_da'])


def test_apoio_movido_sobre_o_titulo_avisa(job95, conteudo95):
    eds = [{'elemento': anm.el(job95, 'apoio'), 'acao': 'mover', 'dx': 0.0, 'dy': -0.2}]
    depois = anm.previa(conteudo95, eds)
    c = anm.caixas(depois)[anm.F970]
    a, t = c[anm.el(job95, 'apoio')], c[anm.el(job95, 'titulo')]
    assert min(a[2], t[2]) > max(a[0], t[0]) and min(a[3], t[3]) > max(a[1], t[1]), (a, t)
    m, codigos = _avisos(depois)
    # a sobreposicao que a edicao do DA criou aparece para ele decidir, citando o par titulo e texto de apoio
    avisos = m['falhas'] + m['decisoes_do_da']
    assert any(x['codigo'] == 'sobreposicao_nova' and 'título' in x['texto'] and 'texto' in x['texto']
               for x in avisos), avisos


def test_apoio_maior_e_menor_de_novo_volta_ao_tamanho_e_o_titulo_nunca_andou(job95, conteudo95):
    antes = anm.previa(conteudo95, [])
    ida = _apoio_maior(job95)
    volta = ida + [dict(ida[0], fator=1.0 / 3.0)]
    depois = anm.previa(conteudo95, volta)
    # o apoio e o mexido (a intencao de alinhamento pode encaixar so ele, decisao 185); o resto nunca andou
    _confere_parados(antes, depois, [anm.el(job95, 'apoio')])


@pytest.mark.parametrize('edicoes, mexidos, apagados', [
    (_mover, ['apoio'], []),
    (_apagar, [], ['apoio']),
    (_alinhar, ['apoio'], []),
    # 0.9.6 (decisao 196): o titulo com texto editado tem a caixa das linhas do DA, entao a caixa dele muda com o texto
    # (antes ficava a de 4 linhas); ele conta como mexido, e os outros continuam parados
    (_texto, ['titulo'], []),
    (_mover_o_grupo, ['titulo', 'apoio'], []),
], ids=['mover', 'apagar', 'alinhar', 'texto', 'mover_o_grupo'])
def test_cada_edicao_deixa_os_nao_mexidos_parados(job95, conteudo95, edicoes, mexidos, apagados):
    antes = anm.previa(conteudo95, [])
    depois = anm.previa(conteudo95, edicoes(job95))
    _confere_parados(antes, depois, [anm.el(job95, p) for p in mexidos], [anm.el(job95, p) for p in apagados])


@pytest.mark.parametrize('segunda', ['apagar', 'mover', 'escalar'])
def test_mexer_num_membro_do_grupo_alinhado_deixa_o_outro_parado(job95, conteudo95, segunda):
    # revisao da 0.9.5: o DA alinha o titulo e o apoio juntos na margem direita (a linha e a direita do apoio) e depois
    # mexe so no apoio. O titulo fica onde o alinhamento do grupo o deixou: o motor nao recalcula a linha so com ele
    tit, apo = anm.el(job95, 'titulo'), anm.el(job95, 'apoio')
    e1 = _grupo_na_margem_direita(job95)
    e2 = {'apagar': {'elemento': apo, 'acao': 'apagar'},
          'mover': {'elemento': apo, 'acao': 'mover', 'dx': -0.01, 'dy': 0.0},
          'escalar': {'elemento': apo, 'acao': 'escalar', 'fator': 0.9, 'fx': 0.5, 'fy': 0.5}}[segunda]
    antes = anm.previa(conteudo95, e1)
    depois = anm.previa(conteudo95, e1 + [e2])
    _confere_parados(antes, depois, [apo], [apo] if segunda == 'apagar' else [])
    assert ed.intencoes(e1 + [e2]) == []


def test_alinhar_um_membro_sozinho_tira_o_grupo_daquele_eixo(job95):
    tit = anm.el(job95, 'titulo')
    e1 = _grupo_na_margem_direita(job95)
    e2 = {'elemento': tit, 'acao': 'alinhar', 'alvo': 'margem_esquerda', 'referencia': 'margem'}
    assert [i['elementos'] for i in ed.intencoes(e1 + [e2])] == [[tit]]
    # o outro eixo de um grupo continua valendo
    e3 = {'elemento': tit, 'acao': 'alinhar', 'alvo': 'topo', 'referencia': 'margem'}
    assert [(i['elementos'], i['eixo']) for i in ed.intencoes(e1 + [e3])] == [
        ([tit, anm.el(job95, 'apoio')], 'x'), ([tit], 'y')]


def test_sem_encaixe_refeito_no_motor():
    # o encaixe refeito pelo solver depois da edicao do DA saiu (decisao do Duda em 17/11): nada o chama mais
    assert not hasattr(mg, 'reencaixar')
    assert 'do_solver' not in inspect.signature(mg.decisoes_do_da).parameters
    assert not hasattr(proposta, 'TEXTO_SOLVER')
    fonte = inspect.getsource(proposta.layout_do_membro)
    assert '_resolver' not in fonte and 'reencaixar' not in fonte


def test_previa_e_salvar_dao_o_mesmo_layout_com_o_apoio_maior(tmp_path):
    j = anm.job(tmp_path)
    conteudo = te.montar(j['job'])
    gid = anm.gid(conteudo)
    eds = _apoio_maior(j)
    esc = apre.escolhas(conteudo, gid)
    esc[gid]['edicoes'] = eds
    previa = anm.previa(conteudo, eds)
    partida = anm.caixas(anm.previa(conteudo, []))
    with pytest.MonkeyPatch.context() as m:
        m.setattr(kv, 'FORMATOS', anm.FORMATOS)
        gravadas = apre.salvar(j, conteudo, esc)
    for membro in previa['membros']:
        d = gravadas[membro['formato']]
        caixas = {e['id']: [float(x) for x in e['caixa']] for e in membro['palco']['elementos']}
        gravada = {e['id']: [float(x) for x in e['caixa']] for e in d['elementos']}
        assert sorted(caixas) == sorted(gravada)
        for k, c in caixas.items():
            assert gravada[k] == pytest.approx(c, abs=anm.TOL), (membro['formato'], k)
            if k != anm.el(j, 'apoio'):
                # o que o DA nao mexeu fica com a caixa da versao de partida
                assert c == pytest.approx(partida[membro['formato']][k], abs=anm.TOL), (membro['formato'], k)
