# -*- coding: utf-8 -*-
"""O id da familia da tela preso aos formatos dela (revisao do M7b, fase A): o id deixa de ser a posicao do grupo
na aba (vapt.tela.estado.abas). Cada grupo novo fica com o id ja conhecido no job (o rascunho da tela e o briefing
gravado, cada um com os formatos dele) com que divide mais formatos, e o grupo sem formato em comum com nenhum id
conhecido ganha o menor '<orientacao>-<n>' livre.

Criterios cobertos aqui:
  - o job novo, sem rascunho nem briefing, numera como antes (a posicao do grupo);
  - o formato mais largo que entra no passo 1 nao renumera as familias que ja existiam, e o salvar depois dele guarda
    a derivacao dos outros formatos;
  - a familia que se divide: a parte que divide mais formatos fica com o id e as edicoes, a outra parte ganha id novo
    e parte da proposta; a que se junta: o id que fica guarda as edicoes, e as do outro id continuam no rascunho;
  - o formato que sai do job, e a edicao que nunca passa para um grupo sem formato em comum com o de quando foi feita;
  - o job velho, com os ids de posicao no rascunho ou no briefing, continua valendo;
  - a familia que muda de formatos perde a confirmacao, e a tela diz ao DA o que entrou ou saiu;
  - o formato que vai para outra familia, e mexido la, e volta: entrou de novo, mesmo na lista velha da familia
    (cedidos no rascunho), e a confirmacao velha nao vale;
  - a frase so fala de edicao quando a outra familia tem edicao;
  - a frase e a marca saem do estado e da pagina quando o DA confirma a familia, e a pagina deixa de contar a
    confirmacao que o servidor nao conta mais (o formato que entra com a tela aberta).
Tudo sintetico: as derivacoes em memoria inventadas aqui e o job de test_tela_salvar (o PSD de test_tela_palco e a
fonte de autoteste do motor)."""
import json

import pytest
from apoio import derivacao as ap
from apoio import leitura as alei
from apoio.derivacao import ROT0
from apoio import confirmacao as aconf
from apoio import familia_estavel as afes
from apoio import kv_hostil as ahos
from apoio import pagina as apag
from apoio import servidor as asrv
from vapt import arquivos, contratos
from vapt.briefing import historico as bh
from vapt.briefing import modelo as mb
from vapt.briefing import salvar as bs
from vapt.derivacao import nucleo as nd
from vapt.tela import estado as te
from vapt.tela import rascunho as tr


@pytest.fixture
def job(job_hostil):
    return job_hostil


@pytest.fixture(scope='module')
def modelo(modelo_hostil):
    return modelo_hostil


# ------------------------------------------------------------------ abas com derivacoes inventadas


# horizontais de proporcao 2,0, 2,07, 2,13, 3,0 e 5,0: os tres primeiros cabem num grupo so (amplitude 0,13)
A, A2, A3 = ('a', 600, 300), ('a2', 620, 300), ('a3', 640, 300)
B, C, D = ('b', 900, 300), ('c', 1500, 300), ('d', 610, 300)
V, Q = ('v', 300, 600), ('q', 300, 300)


def test_job_novo_numera_pela_posicao_como_antes():
    esperado = [('horizontal-1', ['b'], ''), ('horizontal-2', ['a'], ''), ('quadrado-1', ['q'], ''),
                ('vertical-1', ['v'], '')]
    assert afes.grupos(afes.abas([A, B, V, Q])) == esperado
    assert afes.grupos(afes.abas([A, B, V, Q], conhecidas={})) == esperado


def test_formato_mais_largo_nao_renumera_as_familias_conhecidas():
    # pela posicao, c (o mais largo) tomaria horizontal-1 e empurraria b e a
    assert afes.ids(afes.abas([A, B, C])) == {'horizontal-1': ['c'], 'horizontal-2': ['b'], 'horizontal-3': ['a']}
    abas = afes.abas([A, B, C], conhecidas={'horizontal-1': ['b'], 'horizontal-2': ['a']})
    assert afes.ids(abas) == {'horizontal-1': ['b'], 'horizontal-2': ['a'], 'horizontal-3': ['c']}
    # a ordem das abas continua pela proporcao; so o id fica
    assert [gid for gid, _f, _a in afes.grupos(abas)] == ['horizontal-3', 'horizontal-1', 'horizontal-2']
    assert set(afes.avisos(abas).values()) == {''}


def test_familia_dividida_fica_com_a_parte_maior():
    abas = afes.abas([A, A2, B], conhecidas={'horizontal-1': ['a', 'a2', 'b']})
    assert afes.ids(abas) == {'horizontal-1': ['a', 'a2'], 'horizontal-2': ['b']}
    av = afes.avisos(abas)
    # revisao da 0.10.0: a frase diz o arquivo pela medida (b e o 900x300), e nunca pelo id interno
    assert 'saiu o formato 900x300' in av['horizontal-1'] and 'confirme' in av['horizontal-1']
    assert '900x300' in av['horizontal-2'] and 'outra família' in av['horizontal-2']
    assert 'proposta do Vapt' in av['horizontal-2']


def test_familias_juntadas_ficam_com_o_id_que_divide_mais():
    abas = afes.abas([A, A2, A3, B], conhecidas={'horizontal-1': ['a', 'a2'], 'horizontal-3': ['a3'],
                                             'horizontal-2': ['b']}, editadas={'horizontal-3'})
    assert afes.ids(abas) == {'horizontal-1': ['a', 'a2', 'a3'], 'horizontal-2': ['b']}
    av = afes.avisos(abas)
    assert 'entrou o formato 640x300' in av['horizontal-1'] and 'outra família' in av['horizontal-1']
    assert av['horizontal-2'] == ''
    # o id que sumiu continua reservado: o formato novo nunca herda as edicoes dele
    abas = afes.abas([A, A2, A3, D, B, C], conhecidas={'horizontal-1': ['a', 'a2'], 'horizontal-3': ['a3'],
                                                   'horizontal-2': ['b']})
    assert afes.ids(abas)['horizontal-4'] == ['c']


def test_empate_no_juntar_e_decidido_sempre_igual():
    um = afes.ids(afes.abas([A, A2], conhecidas={'horizontal-1': ['a'], 'horizontal-2': ['a2']}))
    outro = afes.ids(afes.abas([A, A2], conhecidas={'horizontal-2': ['a2'], 'horizontal-1': ['a']}))
    assert um == outro == {'horizontal-1': ['a', 'a2']}


def test_formato_que_saiu_do_job():
    abas = afes.abas([A, B], conhecidas={'horizontal-1': ['a', 'a2'], 'horizontal-2': ['b']})
    assert afes.ids(abas) == {'horizontal-1': ['a'], 'horizontal-2': ['b']}
    av = afes.avisos(abas)
    # a2 saiu do job: sem a medida dele, a frase fica com o id
    assert 'saiu o formato a2' in av['horizontal-1']
    assert av['horizontal-2'] == ''


def test_edicao_nunca_vai_para_grupo_sem_formato_em_comum():
    # a saiu e d entrou na mesma posicao: d nao fica com horizontal-1, que era de a
    abas = afes.abas([D, B], conhecidas={'horizontal-1': ['a'], 'horizontal-2': ['b']})
    assert afes.ids(abas) == {'horizontal-2': ['b'], 'horizontal-3': ['d']}
    # o id de outra orientacao nunca vai para o grupo desta: o formato girado parte da proposta
    abas = afes.abas([V], conhecidas={'horizontal-1': ['v']})
    assert afes.ids(abas) == {'vertical-1': ['v']}
    # o id que nao diz orientacao (o briefing de teste) segue os formatos
    assert afes.ids(afes.abas([V], conhecidas={'familia-v': ['v']})) == {'familia-v': ['v']}


def test_job_velho_com_ids_de_posicao_sem_formatos():
    # o rascunho de antes desta revisao nao guarda os formatos da familia sem confirmacao: o id fica com o grupo da
    # mesma posicao, como antes
    abas = afes.abas([A, B], conhecidas={'horizontal-1': None, 'horizontal-2': None})
    assert afes.ids(abas) == {'horizontal-1': ['b'], 'horizontal-2': ['a']}
    assert set(afes.avisos(abas).values()) == {''}


def test_aviso_sem_travessao_e_com_artigo():
    abas = afes.abas([A, A2, A3], conhecidas={'horizontal-1': ['a', 'a2', 'b', 'c'], 'horizontal-2': ['a3']})
    texto = afes.avisos(abas)['horizontal-1']
    # a3 pela medida; b e c sairam do job e ficam com o id
    assert 'entrou o formato 640x300' in texto and 'saíram os formatos b e c' in texto
    assert not any(t in texto for t in afes.TRAVESSOES)


def test_formato_que_volta_de_outra_familia_avisa_mesmo_na_lista_velha():
    # horizontal-1 era [a, a2] e foi confirmada; a2 saiu para horizontal-2, que o DA editou depois (a2 ficou cedido
    # por horizontal-1, que nao foi tocada e guarda a lista velha). a2 volta: a familia mudou desde a ultima vez
    conhecidas = {'horizontal-1': ['a', 'a2'], 'horizontal-2': ['a2']}
    abas = afes.abas([A, A2], conhecidas=conhecidas, editadas={'horizontal-2'}, cedidos={'horizontal-1': ['a2']})
    assert afes.ids(abas) == {'horizontal-1': ['a', 'a2']}
    texto = afes.avisos(abas)['horizontal-1']
    assert 'entrou o formato 620x300' in texto and 'confirme' in texto, texto
    assert 'O que você editou para o formato 620x300 em outra família' in texto, texto
    # enquanto a2 esta na outra familia, horizontal-1 diz que ele saiu, e horizontal-2 nao muda de frase
    abas = afes.abas([A, ('a2', 900, 300)], conhecidas=conhecidas, editadas={'horizontal-2'},
                 cedidos={'horizontal-1': ['a2']})
    assert afes.ids(abas) == {'horizontal-1': ['a'], 'horizontal-2': ['a2']}
    assert 'saiu o formato 900x300' in afes.avisos(abas)['horizontal-1'] and afes.avisos(abas)['horizontal-2'] == ''


def test_frase_so_fala_de_edicao_que_existe():
    # as duas familias se juntam, e a outra nunca teve edicao (so a versao escolhida, ou so o briefing gravado)
    texto = afes.avisos(afes.abas([A, A2], conhecidas={'horizontal-1': ['a'], 'horizontal-2': ['a2']}))['horizontal-1']
    assert 'entrou o formato 620x300' in texto and 'confirme' in texto, texto
    assert 'editou' not in texto and 'edições' not in texto, texto
    # a parte que sai de uma familia sem edicao: nova, da proposta, sem falar das edicoes de la
    texto = afes.avisos(afes.abas([A, B], conhecidas={'horizontal-1': ['a', 'b']}))['horizontal-2']
    assert 'outra família' in texto and 'proposta do Vapt' in texto, texto
    assert 'edições' not in texto, texto
    # com edicao na familia de onde ele saiu, a frase diz que elas ficam la
    texto = afes.avisos(afes.abas([A, B], conhecidas={'horizontal-1': ['a', 'b']},
                                  editadas={'horizontal-1'}))['horizontal-2']
    assert 'sem as edições de lá' in texto, texto


# ------------------------------------------------------------------ o rascunho guarda os formatos de cada familia
LAUDO = '1' * 64
JOB = 'a' * 32


def _gravar(pasta, familias, tela):
    # tela: {id: [formatos]}; o servidor manda o registro de cada familia (vapt.tela.forma.Familia)
    return tr.gravar(pasta, {'job_id': JOB, 'laudo_sha256': LAUDO, 'familias': familias}, job_id=JOB,
                     laudo_atual=LAUDO, origem='rascunho',
                     familias_da_tela={g: {'formatos': fs} for g, fs in tela.items()})


def _fam(edicoes=(), **extra):
    return dict({'versao': None, 'confirmada': False, 'edicoes': list(edicoes)}, **extra)


def test_rascunho_guarda_os_formatos_que_a_tela_mostrava(tmp_path):
    mover = {'elemento': 'el1', 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}
    # os formatos sao do servidor: o que a pagina manda e jogado fora
    g = _gravar(tmp_path, {'horizontal-1': _fam(formatos=['x'])}, {'horizontal-1': ['a', 'b']})
    assert g['familias']['horizontal-1']['formatos'] == ['a', 'b']
    # a familia que nao mudou guarda os formatos de quando o DA mexeu nela, mesmo com outros formatos na tela agora
    g = _gravar(tmp_path, {'horizontal-1': _fam(), 'horizontal-2': _fam([mover])},
                {'horizontal-1': ['a', 'b', 'c'], 'horizontal-2': ['d']})
    assert g['familias']['horizontal-1']['formatos'] == ['a', 'b']
    assert g['familias']['horizontal-2']['formatos'] == ['d']
    # a edicao nova leva os formatos de agora; a familia que a tela nao mostra mais fica como estava
    g = _gravar(tmp_path, {'horizontal-1': _fam([mover]), 'horizontal-2': _fam([mover])},
                {'horizontal-1': ['a', 'b', 'c']})
    assert g['familias']['horizontal-1']['formatos'] == ['a', 'b', 'c']
    assert g['familias']['horizontal-2'] == dict(_fam([mover]), formatos=['d'])
    contratos.validar(json.loads((tmp_path / tr.ARQUIVO).read_text(encoding='utf-8')), tr.ESQUEMA)


def test_rascunho_marca_o_formato_que_outra_familia_levou(tmp_path):
    mover = {'elemento': 'el1', 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}
    _gravar(tmp_path, {'horizontal-1': _fam()}, {'horizontal-1': ['a', 'b']})
    # b vai para horizontal-2 e o DA mexe nela; horizontal-1 nao foi tocada e guarda a lista de quando foi
    g = _gravar(tmp_path, {'horizontal-1': _fam(), 'horizontal-2': _fam([mover])},
                {'horizontal-1': ['a'], 'horizontal-2': ['b']})
    assert g['familias']['horizontal-1']['formatos'] == ['a', 'b']
    assert g['familias']['horizontal-1']['cedidos'] == ['b']
    assert 'cedidos' not in g['familias']['horizontal-2']
    # o que a pagina manda nesse campo e jogado fora, e a marca fica ate o DA mexer de novo em horizontal-1
    g = _gravar(tmp_path, {'horizontal-1': _fam(cedidos=[]), 'horizontal-2': _fam([mover])},
                {'horizontal-1': ['a', 'b']})
    assert g['familias']['horizontal-1']['cedidos'] == ['b']
    # a confirmacao velha de horizontal-1 (feita com a e b) nao vale quando b volta
    conf = aconf.confirmacao_do_da(em='x', formatos=['a', 'b'])
    f = dict(g['familias']['horizontal-1'], confirmada=True, confirmacao=conf)
    assert tr.confirmada_para(f, ['a', 'b']) is False
    assert tr.confirmada_para(dict(f, cedidos=[]), ['a', 'b']) is True
    # mexer em horizontal-1 tira a marca, e a familia passa a ser dos formatos de agora
    g = _gravar(tmp_path, {'horizontal-1': _fam([mover]), 'horizontal-2': _fam([mover])},
                {'horizontal-1': ['a', 'b']})
    assert g['familias']['horizontal-1']['formatos'] == ['a', 'b']
    assert 'cedidos' not in g['familias']['horizontal-1']
    assert g['familias']['horizontal-2']['cedidos'] == ['b']
    contratos.validar(json.loads((tmp_path / tr.ARQUIVO).read_text(encoding='utf-8')), tr.ESQUEMA)


# ------------------------------------------------------------------ o job sintetico da tela


def _por_formato(conteudo):
    return {fid: gid for gid, f in conteudo['familias'].items() for fid in f['formatos']}


def _shas(job, fids):
    return {fid: arquivos.sha256_arquivo(job / nd.PASTA / ('%s.json' % fid)) for fid in fids}


def test_formato_mais_largo_no_passo_1_nao_renumera_e_o_salvar_guarda_os_outros(job, modelo):
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    antes = _por_formato(conteudo)
    velhos = sorted(antes)
    shas = _shas(job, velhos)
    afes.mexer_formatos(job, lambda fs: fs.append(ap.formato('largo', 1600, 320, rotacao=ROT0)))
    novo = te.montar(job)
    depois = _por_formato(novo)
    # pela posicao, o grupo de largo (o mais largo) tomaria o id do grupo de mesma
    b = mb.ler(job)
    ds = {fid: contratos.ler(job / nd.PASTA / ('%s.json' % fid), nd.ESQUEMA) for fid in velhos}
    ds['largo'] = dict(ds['mesma'], formato=dict(ds['mesma']['formato'], composicao=[1600, 320]))
    pela_posicao = {x['id']: g['id'] for o in te.abas(None, b, ds) for g in o['grupos']
                    for co in g['composicoes'] for x in co['formatos']}
    assert pela_posicao['mesma'] != antes['mesma']
    assert {fid: depois[fid] for fid in velhos} == antes
    assert depois['largo'] not in antes.values()
    # as familias de antes continuam confirmadas; so a nova pede a confirmacao
    pend = bs.pendencias(job, novo)
    assert pend == [{'codigo': 'familia_sem_confirmacao', 'familia': depois['largo']}], pend
    assert {g['aviso'] for o in novo['estado']['orientacoes'] for g in o['grupos']} == {''}
    s = asrv.servidor_tela(job, novo)
    try:
        biscoito = asrv.entrar(s)
        f = novo['familias'][depois['largo']]
        versao = f['versoes'][0] if f['versoes'] else None
        familias = dict(tr.ler(job, s.laudo_sha256)[0]['familias'],
                        **{depois['largo']: {'versao': versao, 'confirmada': False, 'edicoes': []}})
        assert asrv.gravar_rascunho(s, biscoito, familias, ahos.passo_2_do_da(modelo['funcoes'])) == 200
        assert asrv.ato(s, biscoito, 'familia', {'familia': depois['largo'], 'versao': versao,
                                                 'edicoes': []})[1] == 200
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    assert bh.ler(job)['entradas'][-1]['formatos_afetados'] == ['largo']
    assert _shas(job, velhos) == shas
    from vapt.render import derivado
    for fid in velhos:
        assert derivado.montar(job, fid)[1] == [], fid


def test_formato_que_entra_na_familia_tira_a_confirmacao_e_a_tela_avisa(job, modelo):
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
    finally:
        s.parar()
    familias = {g: f['formatos'] for g, f in conteudo['familias'].items()}
    assert te.familias_confirmadas(job, familias) == set(familias)
    afes.mexer_formatos(job, lambda fs: fs.append(ap.formato('v4', 182, 320, rotacao=ROT0)))
    novo = te.montar(job)
    assert _por_formato(novo) == dict(_por_formato(conteudo), v4=gv)
    agora = {g: f['formatos'] for g, f in novo['familias'].items()}
    pecas = {g: f['pecas'] for g, f in novo['familias'].items()}
    # a confirmacao foi feita sobre outros formatos e outras pecas: nao conta, e as outras familias continuam
    assert novo['familias'][gv]['pecas'] != conteudo['familias'][gv]['pecas']
    assert te.familias_confirmadas(job, agora, (), pecas) == set(agora) - {gv}
    assert bs.pendencias(job, novo) == [{'codigo': 'familia_sem_confirmacao', 'familia': gv}]
    # a frase da tela, so no grupo do estado: o registro da familia nao a leva
    aviso = afes.grupo(novo['estado'], gv)['aviso']
    assert 'entrou o formato 182x320' in aviso and 'confirme' in aviso, aviso
    assert not any(t in aviso for t in afes.TRAVESSOES)
    assert 'aviso' not in novo['familias'][gv]
    assert {g['aviso'] for o in novo['estado']['orientacoes'] for g in o['grupos'] if g['id'] != gv} == {''}
    # F2 (11/12): o detalhe da familia diz a medida do formato novo, como a aba, e nunca o id do Vapt
    assert any(x['texto'] == te.FAMILIA_SEM_CONFIRMACAO and '182x320' in x['detalhe'] and 'v4' not in x['detalhe']
               for x in novo['estado']['faltam'])


def test_edicao_da_familia_nao_passa_para_o_formato_que_tomou_o_lugar(job, modelo):
    conteudo = te.montar(job)
    gh = alei.familia_de(conteudo, 'mesma')
    apagar = [{'elemento': ahos.logo(conteudo, gh), 'acao': 'apagar'}]
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.escolhas_do_da(conteudo)
        escolhas[gh] = dict(escolhas[gh], edicoes=apagar)
        assert asrv.gravar_rascunho(s, biscoito, escolhas, ahos.passo_2_do_da(modelo['funcoes'])) == 200
    finally:
        s.parar()

    def trocar(fs):
        fs[:] = [f for f in fs if f['id'] != 'mesma'] + [ap.formato('largo', 1600, 320, rotacao=ROT0)]
    afes.mexer_formatos(job, trocar)
    novo = te.montar(job)
    assert _por_formato(novo)['largo'] != gh
    assert gh not in novo['familias']
    # as edicoes de mesma continuam no rascunho, guardadas para quando ela voltar
    assert tr.ler(job, tr.laudo_sha256(job))[0]['familias'][gh]['edicoes'] == apagar
    afes.mexer_formatos(job, lambda fs: fs.append(ap.formato('mesma', 640, 320, rotacao=ROT0)))
    assert _por_formato(te.montar(job))['mesma'] == gh


def test_job_velho_com_ids_de_posicao(job, modelo):
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    antes = _por_formato(conteudo)
    # o rascunho de antes desta revisao: sem os formatos da familia nem na confirmacao; so o briefing gravado sabe
    dados = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
    for f in dados['familias'].values():
        f.pop('formatos', None)
        (f.get('confirmacao') or {}).pop('formatos', None)
    contratos.gravar(job / tr.ARQUIVO, dados, tr.ESQUEMA)
    assert _por_formato(te.montar(job)) == antes
    afes.mexer_formatos(job, lambda fs: fs.append(ap.formato('largo', 1600, 320, rotacao=ROT0)))
    depois = _por_formato(te.montar(job))
    assert {fid: depois[fid] for fid in antes} == antes


def _remedir(job, fid, largura, altura):
    def mexer(fs):
        for f in fs:
            if f['id'] == fid:
                f.clear()
                f.update(ap.formato(fid, largura, altura, rotacao=ROT0))
    afes.mexer_formatos(job, mexer)


def _mexer_e_confirmar(job, modelo, conteudo, gid, edicoes, versao=None):
    """O DA escolhe a versao da familia (a primeira da galeria, sem versao), faz estas edicoes e confirma, pelo
    servidor de teste (sem render)."""
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        f = conteudo['familias'][gid]
        versao = versao or (f['versoes'][0] if f['versoes'] else None)
        familias = dict(tr.ler(job, s.laudo_sha256)[0]['familias'],
                        **{gid: {'versao': versao, 'confirmada': False, 'edicoes': edicoes}})
        assert asrv.gravar_rascunho(s, biscoito, familias, ahos.passo_2_do_da(modelo['funcoes'])) == 200
        assert asrv.ato(s, biscoito, 'familia', {'familia': gid, 'versao': versao, 'edicoes': edicoes})[1] == 200
    finally:
        s.parar()


def test_formato_que_volta_para_a_familia_velha_tira_a_confirmacao_e_avisa(job, modelo):
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
    finally:
        s.parar()
    assert sorted(conteudo['familias'][gv]['formatos']) == ['v1', 'v2', 'v3']
    # v3 fica mais estreito no passo 1 e sai da familia; o DA edita e confirma a familia nova dele, e gv fica parada
    _remedir(job, 'v3', 240, 320)
    meio = te.montar(job)
    gn = _por_formato(meio)['v3']
    assert gn != gv and _por_formato(meio)['v1'] == gv
    edicoes = [{'elemento': alei.titulo(meio, gn), 'acao': 'mover', 'dx': 0.0, 'dy': 0.08}]
    _mexer_e_confirmar(job, modelo, meio, gn, edicoes)
    # v3 volta para a medida de antes, e as familias se juntam em gv
    _remedir(job, 'v3', 172, 320)
    novo = te.montar(job)
    assert _por_formato(novo)['v3'] == gv and gn not in novo['familias']
    aviso = afes.grupo(novo['estado'], gv)['aviso']
    assert 'entrou o formato 172x320' in aviso and 'confirme' in aviso, aviso
    assert 'O que você editou para o formato 172x320 em outra família' in aviso, aviso
    # a confirmacao velha de gv (feita com v3, antes das edicoes de gn) nao vale, e as edicoes de gn ficam guardadas
    assert {'codigo': 'familia_sem_confirmacao', 'familia': gv} in bs.pendencias(job, novo)
    assert tr.ler(job, tr.laudo_sha256(job))[0]['familias'][gn]['edicoes'] == edicoes


def test_dividir_e_juntar_sem_edicao_na_outra_familia(job, modelo):
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
    finally:
        s.parar()
    _remedir(job, 'v3', 100, 320)
    meio = te.montar(job)
    gn = _por_formato(meio)['v3']
    # a familia nova de v3 so tem a versao escolhida e a confirmacao; gv e confirmada de novo sem v3
    _mexer_e_confirmar(job, modelo, meio, gn, [])
    _mexer_e_confirmar(job, modelo, meio, gv, tr.edicoes_gravadas(job, gv), tr.versao_gravada(job, gv))
    _remedir(job, 'v3', 172, 320)
    novo = te.montar(job)
    assert _por_formato(novo)['v3'] == gv
    aviso = afes.grupo(novo['estado'], gv)['aviso']
    assert 'entrou o formato 172x320' in aviso and 'confirme' in aviso, aviso
    assert 'editou' not in aviso and 'edições' not in aviso, aviso
    assert {'codigo': 'familia_sem_confirmacao', 'familia': gv} in bs.pendencias(job, novo)


def test_aviso_sai_do_estado_depois_de_confirmar(job, modelo):
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
    finally:
        s.parar()
    afes.mexer_formatos(job, lambda fs: fs.append(ap.formato('v4', 182, 320, rotacao=ROT0)))
    novo = te.montar(job)
    gv = alei.familia_de(novo, 'v1')
    s = asrv.servidor_tela(job, novo)
    try:
        biscoito = asrv.entrar(s)
        assert afes.grupo(asrv.estado_servido(s, biscoito), gv)['aviso']
        registros = json.loads(json.dumps(novo['familias']))
        f = tr.ler(job, s.laudo_sha256)[0]['familias'][gv]
        assert asrv.ato(s, biscoito, 'familia', {'familia': gv, 'versao': f['versao'],
                                                 'edicoes': f['edicoes']})[1] == 200
        # o estado depois do ato (e o da pagina recarregada) ja nao pede a confirmacao nem diz que a familia mudou
        e = asrv.estado_servido(s, biscoito)
        assert not any(x['texto'] == te.FAMILIA_SEM_CONFIRMACAO for x in e['faltam'])
        assert afes.grupo(e, gv)['aviso'] == ''
        # o recarregar refaz a frase so no estado: o registro das familias que os atos leem nao muda
        assert novo['familias'] == registros
        # os ids e os formatos das familias sao os mesmos: so a frase mudou
        assert {g['id']: g['composicoes'] for o in e['orientacoes'] for g in o['grupos']} == \
            {g['id']: g['composicoes'] for o in novo['estado']['orientacoes'] for g in o['grupos']}
    finally:
        s.parar()


# ------------------------------------------------------------------ a frase na pagina
def test_aviso_da_familia_aparece_na_pagina(job, modelo):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
    finally:
        s.parar()
    afes.mexer_formatos(job, lambda fs: fs.append(ap.formato('v4', 182, 320, rotacao=ROT0)))
    novo = te.montar(job)
    gv = alei.familia_de(novo, 'v1')
    navegador.apontar_playwright()
    with ts.ServidorTela(novo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=novo)) as srv, \
            sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 2048, 720)  # numero-neutro: a tela do Duda (decisao 157)
        try:
            apag.abrir(pg, novo['estado'], 'mesma')
            assert pg.evaluate('() => document.getElementById("aviso-familia").hidden') is True
            apag.abrir(pg, novo['estado'], 'v1')
            assert pg.evaluate('() => document.getElementById("aviso-familia").hidden') is False
            texto = pg.evaluate('() => document.getElementById("aviso-familia").textContent')
            assert texto == afes.grupo(novo['estado'], gv)['aviso']
            marca = pg.evaluate('g => document.querySelector(\'#composicoes [data-grupo="\' + g + \'"]\')'
                                '.classList.contains("mudou")', gv)
            assert marca is True
        finally:
            nav.close()


BOTAO_DA_FAMILIA = ('() => [document.getElementById("confirmar-familia").textContent, '
                    'document.getElementById("confirmar-familia").disabled]')
AVISO_NA_PAGINA = ('() => [document.getElementById("aviso-familia").hidden, '
                   'Array.from(document.querySelectorAll("#composicoes .mini-mudou")).length]')
JS_BOTAO_DA_FAMILIA = '''(d) => { const b = document.createElement("button"); b.type = "button";
    b.id = "ato-de-teste"; b.textContent = "Confirmar família"; b.dataset.ato = "familia";
    b.dataset.dados = JSON.stringify(d); document.body.appendChild(b); }'''


def test_na_pagina_o_aviso_sai_depois_de_confirmar(job, modelo):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
    finally:
        s.parar()
    afes.mexer_formatos(job, lambda fs: fs.append(ap.formato('v4', 182, 320, rotacao=ROT0)))
    novo = te.montar(job)
    navegador.apontar_playwright()
    with ts.ServidorTela(novo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=novo)) as srv, \
            sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 2048, 720)  # numero-neutro: a tela do Duda (decisao 157)
        try:
            apag.abrir(pg, novo['estado'], 'v1')
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            assert pg.evaluate(AVISO_NA_PAGINA) == [False, 1]
            assert pg.evaluate(BOTAO_DA_FAMILIA) == ['Confirmar família', False]
            apag.confirmar_na_pagina(pg, '#confirmar-familia')
            # a familia confirmada sai da lista do que falta, e a frase e a marca saem junto, sem a tela sair do lugar
            assert pg.evaluate(BOTAO_DA_FAMILIA) == ['Família confirmada', True]
            assert pg.evaluate(AVISO_NA_PAGINA) == [True, 0]
            assert pg.evaluate(apag.SALVAR_DESABILITADO) is False
        finally:
            nav.close()


def test_na_pagina_a_confirmacao_velha_cai_quando_o_formato_entra_com_a_tela_aberta(job, modelo):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
    finally:
        s.parar()
    conteudo = te.montar(job)
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 2048, 720)  # numero-neutro: a tela do Duda (decisao 157)
        try:
            apag.esperar(pg, '() => document.getElementById("salvar-seguir").disabled ? "" : "1"')
            # o passo 1 muda com a tela aberta (como depois do ato de spec): v4 entra na familia vertical, e a tela e
            # montada de novo no proximo pedido do estado, pelo mesmo gancho do servidor
            afes.mexer_formatos(job, lambda fs: fs.append(ap.formato('v4', 182, 320, rotacao=ROT0)))
            feito = []

            def remontar():
                if feito:
                    return None
                feito.append(1)
                return te.montar(job)
            srv._conteudo['atualizar'] = remontar
            # um ato qualquer da pagina traz o estado novo (recarregarEstado e aplicarEstado): aqui, a familia
            # quadrada, que o v4 nao muda, confirmada de novo por um botao de ato posto pelo teste
            gq = alei.familia_de(conteudo, 'quadrado')
            versao = tr.ler(job, tr.laudo_sha256(job))[0]['familias'][gq]['versao']
            pg.evaluate(JS_BOTAO_DA_FAMILIA, {'familia': gq, 'versao': versao})
            apag.confirmar_na_pagina(pg, '#ato-de-teste')
            e = srv.estado
            gv = next(g['id'] for o in e['orientacoes'] for g in o['grupos']
                      if any(x['id'] == 'v4' for co in g['composicoes'] for x in co['formatos']))
            assert afes.grupo(e, gv)['aviso'] and any(x['texto'] == te.FAMILIA_SEM_CONFIRMACAO for x in e['faltam'])
            apag.abrir(pg, e, 'v1')
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            # a pagina deixa de contar a confirmacao velha: o DA pode confirmar, e Salvar e seguir espera
            assert pg.evaluate(AVISO_NA_PAGINA)[0] is False
            assert pg.evaluate(BOTAO_DA_FAMILIA) == ['Confirmar família', False]
            assert pg.evaluate(apag.SALVAR_DESABILITADO) is True
            apag.confirmar_na_pagina(pg, '#confirmar-familia')
            assert pg.evaluate(BOTAO_DA_FAMILIA) == ['Família confirmada', True]
            assert pg.evaluate(AVISO_NA_PAGINA) == [True, 0]
            assert pg.evaluate(apag.SALVAR_DESABILITADO) is False
        finally:
            nav.close()
