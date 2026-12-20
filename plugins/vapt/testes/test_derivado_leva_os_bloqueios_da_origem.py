# -*- coding: utf-8 -*-
"""O contrato do formato derivado leva os bloqueios do contrato da origem (vapt.render.derivado.montar).

O que cada teste confere, pelo contrato de execucao.montar_contrato e, onde cabe, pelo render:
  - o linkado nunca confirmado num formato derivado bloqueia com linkado_sem_confirmacao, e o render nao grava master;
  - os bloqueios do job inteiro (o formato digitado e a spec confirmados no modo de teste) chegam ao derivado;
  - o linkado que esta fora do formato (camada sem elemento nele) nao bloqueia o derivado;
  - no texto que o DA editou no formato, o fonte_bloqueante perde os motivos de conteudo do texto do KV
    (glifo_faltando, fallback e face_cdp_divergente): so com eles o bloqueio sai, e com um motivo da face ele fica,
    so com os motivos da face (ou com face_com_bloqueio, a face do arquivo bloqueante); a mesma camada sem edicao,
    no formato de outra familia, bloqueia com todos; na camada com dois itens na conferencia (um por face), cada
    fonte_bloqueante e visto sozinho;
  - o derivado que para no meio da montagem (texto_editado_fora_da_fonte e texto_esticado) devolve junto os bloqueios
    da origem.
Tudo sintetico: o PSD com linkado de apoio.render com um fundo de pixels por baixo, e o job de duas linhas de
apoio.texto_editado com a fonte de autoteste do motor. Os motivos da conferencia de fontes sao escritos no arquivo
dela, com as fases que ela alimenta renovadas e a derivacao refeita, como o motor deixa o job.
"""
import json
import sys

import pytest
from PIL import Image
from psd_tools import PSDImage
from psd_tools.constants import Tag

from apoio import cadeia as acad
from apoio import derivacao as ap
from apoio import disparo as adis
from apoio import job as ajob
from apoio import render as rap
from apoio import texto_editado as atex
from vapt import contratos, humano
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.fontes import conferencia
from vapt.job import nucleo
from vapt.render import contrato as mc
from vapt.render import derivado, execucao, linkados
from vapt.specs import digitados, importar
from vapt.vocabulario import origem_do_disparo as vori

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')

FUNDO, LINKADO = 'fundo-sintetico', 'so-sintetico'
UID_LINKADO = 'uuid-linkado-sintetico'
ARQUIVO_LINKADO = 'entrada/campanha/arte-linkada.png'
LADO_PSD = (80, 60)  # numero-neutro: o canvas do PSD com linkado de sinteticos
COR_FUNDO = (200, 30, 30, 255)  # numero-neutro: uma cor qualquer
ID_FUNDO = 2  # numero-neutro: o linkado de sinteticos ja tem o layer_id 1
FORMATO = 'q160'
MEDIDA = (160, 120)  # numero-neutro: um formato derivado qualquer, maior que o KV
DIGITADO = (640, 320)  # numero-neutro: a medida do formato digitado, dentro dos limites do motor
# as fases que a conferencia de fontes alimenta, na ordem da esteira
FASES_DA_CONFERENCIA = ('fontes', 'laudo-fontes', 'ds')
EDITADO = 'HAH\nHOX'
# o C cedilha: a fonte de autoteste nao tem o glifo
FORA_DA_FONTE = 'HA\u00c7\nHOX'


# ------------------------------------------------------------------ apoio
def _codigos(bloqueios):
    return [b['codigo'] for b in bloqueios]


def _do_derivado(job, formato):
    return execucao.montar_contrato(job, formato)[1]


def _da_origem(job):
    return mc.montar(job)[1]


def _renderizar_do_da(job, formato):
    with adis.console_do_da():
        return execucao.renderizar(job, disparo=humano.exigir('render'), formato=formato)


def _psd_fundo_e_linkado(pasta):
    """O PSD com linkado de apoio.render com um fundo de pixels por baixo, e a pasta da campanha com o arquivo."""
    psd, campanha, _dados = rap.linkado_com_campanha(pasta)
    p = PSDImage.open(psd)
    fundo = p.create_pixel_layer(Image.new('RGBA', LADO_PSD, COR_FUNDO), name=FUNDO)
    p.remove(fundo)
    p.insert(0, fundo)
    fundo.tagged_blocks.set_data(Tag.LAYER_ID, ID_FUNDO)
    return rap.salvar_psd(p, pasta / 'fundo-e-linkado.psd'), campanha


def _job_do_linkado(base, funcao_do_linkado):
    """O job do PSD de fundo e linkado (o linkado nunca confirmado), o briefing do DA com a funcao dada ao linkado e
    um formato derivado, e a derivacao gravada."""
    psd, campanha = _psd_fundo_e_linkado(base / 'origem')
    job = rap.job_revisao(base, psd, campanha=campanha, fontes=False)
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    b = ap.briefing(funcoes={ids[FUNDO]: 'fundo', ids[LINKADO]: funcao_do_linkado},
                    formatos=[ap.formato(FORMATO, *MEDIDA, rotacao=ap.ROT0)])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture-linkado.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    acad.mexer_briefing(job, lambda x: x['cabecalho'].update(origem=vori.ORIGEM_DA, meio=vori.MEIO_TERMINAL))
    nd.derivar(job)
    return job


def _em_dia(job, fases):
    """As fases dadas renovadas, o cabecalho do briefing com os hashes dos arquivos e a derivacao refeita: o job sem
    fase desatualizada, para so o bloqueio escrito no arquivo chegar ao contrato."""
    for fase in fases:
        nucleo.renovar_fase(job, fase)
    acad.mexer_briefing(job, lambda b: b['cabecalho'].update(mb.hashes_atuais(job)))
    assert nucleo.fases_invalidas(job) == set()
    nd.derivar(job)


def _gravar(job, rel, dados, esquema):
    (job / rel).parent.mkdir(parents=True, exist_ok=True)
    contratos.gravar(job / rel, dados, esquema)


def _digitado_de_teste(job):
    largura, altura = DIGITADO
    return {'esquema': digitados.ESQUEMA, 'job_id': nucleo.ler_estado(job)['job_id'],
            'formatos': [{'largura': largura, 'altura': altura, 'origem': vori.ORIGEM_FIXTURE,
                          'decidido_por': adis.registro(meio=vori.MEIO_TELA)}],
            'historico': []}


def _spec_de_teste():
    return {'esquema': importar.ESQUEMA_CONFIRMACOES,
            'acoes': [{'n': 1, 'acao': 'escolher_tipos', 'formato': FORMATO, 'tipos': ['png'],
                       'por': vori.ORIGEM_FIXTURE, 'meio': vori.MEIO_TELA, 'em': adis.QUANDO}]}


def _itens_na_conferencia(job, layer_id, *codigos_por_item):
    """No lugar do item da camada em fontes/conferencia.json, um item para cada lista de motivos bloqueantes dada (a
    camada com mais de uma face tem um item por face), cada um com os motivos que o item ja tinha, e o job em dia."""
    conf = contratos.ler(job / conferencia.ARQUIVO, conferencia.ESQUEMA)
    itens = [item for item in conf['camadas'] if item['layer_id'] == layer_id]
    assert len(itens) == 1
    pos = conf['camadas'].index(itens[0])
    novos = []
    for codigos in codigos_por_item:
        item = json.loads(json.dumps(itens[0]))
        item['situacao'] = 'bloqueante'
        item['motivos'] = item['motivos'] + [conferencia._motivo(c, 'bloqueante') for c in codigos]
        novos.append(item)
    conf['camadas'][pos:pos + 1] = novos
    _gravar(job, conferencia.ARQUIVO, conf, conferencia.ESQUEMA)
    _em_dia(job, FASES_DA_CONFERENCIA)


def _motivos_na_conferencia(job, layer_id, codigos):
    """Os motivos bloqueantes dados no item da camada em fontes/conferencia.json, com o job em dia."""
    _itens_na_conferencia(job, layer_id, codigos)


def _fonte_bloqueante(bloqueios):
    return [b['medidas'] for b in bloqueios if b['codigo'] == 'fonte_bloqueante']


# ------------------------------------------------------------------ jobs
@pytest.fixture(scope='module')
def base_linkado(tmp_path_factory):
    """O linkado nunca confirmado, com a funcao imagem: entra no formato derivado."""
    return _job_do_linkado(tmp_path_factory.mktemp('derivado-linkado'), 'imagem')


@pytest.fixture(scope='module')
def base_linkado_fora(tmp_path_factory):
    """O linkado nunca confirmado, fora da peca: nenhum elemento do formato derivado tem a camada dele."""
    return _job_do_linkado(tmp_path_factory.mktemp('derivado-linkado-fora'), mb.FUNCAO_FORA)


@pytest.fixture
def job_linkado(base_linkado, tmp_path):
    return ajob.copiar_job(base_linkado, tmp_path)


@pytest.fixture
def job_linkado_fora(base_linkado_fora, tmp_path):
    return ajob.copiar_job(base_linkado_fora, tmp_path)


@pytest.fixture
def job_editado(job_duas_linhas_copia):
    return job_duas_linhas_copia


# ------------------------------------------------------------------ a) o linkado nunca confirmado
def test_linkado_nunca_confirmado_bloqueia_o_formato_derivado_e_o_render_nao_grava_master(job_linkado):
    assert _codigos(_da_origem(job_linkado)) == ['linkado_sem_confirmacao']
    bloqueios = _do_derivado(job_linkado, FORMATO)
    assert _codigos(bloqueios) == ['linkado_sem_confirmacao']
    assert bloqueios[0]['medidas'] == _da_origem(job_linkado)[0]['medidas']
    with pytest.raises(execucao.ErroRender) as erro:
        _renderizar_do_da(job_linkado, FORMATO)
    assert erro.value.motivo == 'bloqueio'
    assert _codigos(erro.value.medidas['bloqueios']) == ['linkado_sem_confirmacao']
    assert not (job_linkado / 'render' / FORMATO / 'master.png').exists()


# ------------------------------------------------------------------ b) os bloqueios do job inteiro
def test_formato_digitado_e_spec_do_modo_de_teste_chegam_ao_formato_derivado(job_linkado):
    linkados.confirmar(job_linkado, UID_LINKADO, ARQUIVO_LINKADO, disparo=adis.disparo('linkado confirmar'))
    assert _do_derivado(job_linkado, FORMATO) == []
    _gravar(job_linkado, digitados.ARQUIVO, _digitado_de_teste(job_linkado), digitados.ESQUEMA)
    _em_dia(job_linkado, ('specs',))
    assert _codigos(_da_origem(job_linkado)) == ['formato_digitado_no_modo_de_teste']
    assert _codigos(_do_derivado(job_linkado, FORMATO)) == ['formato_digitado_no_modo_de_teste']
    (job_linkado / digitados.ARQUIVO).unlink()
    _gravar(job_linkado, importar.ARQUIVO_CONFIRMACOES, _spec_de_teste(), importar.ESQUEMA_CONFIRMACOES)
    _em_dia(job_linkado, ('specs',))
    assert _codigos(_da_origem(job_linkado)) == ['spec_confirmada_no_modo_de_teste']
    assert _codigos(_do_derivado(job_linkado, FORMATO)) == ['spec_confirmada_no_modo_de_teste']


# ------------------------------------------------------------------ c) o linkado fora do formato
def test_linkado_fora_do_formato_nao_bloqueia_o_derivado(job_linkado_fora):
    assert _codigos(_da_origem(job_linkado_fora)) == ['linkado_sem_confirmacao']
    deriv = contratos.ler(job_linkado_fora / nd.PASTA / ('%s.json' % FORMATO), nd.ESQUEMA)
    laudo = contratos.ler(job_linkado_fora / mb.ARQUIVO_LAUDO, 'laudo/1')
    lid = next(c['identidade']['layer_id'] for c in laudo['camadas'] if c['nome'] == LINKADO)
    assert not any(lid in e['layer_ids'] for e in deriv['elementos'])
    contrato, bloqueios, _c = execucao.montar_contrato(job_linkado_fora, FORMATO)
    assert bloqueios == []
    assert lid in contrato['fora_da_peca']
    _renderizar_do_da(job_linkado_fora, FORMATO)
    assert (job_linkado_fora / 'render' / FORMATO / 'master.png').is_file()


# ------------------------------------------------------------------ d) e e) o texto editado pelo DA
def test_glifo_faltando_no_texto_editado_nao_bloqueia_e_o_mesmo_layer_sem_edicao_bloqueia(job_editado,
                                                                                         modelo_duas_linhas):
    lid = modelo_duas_linhas['layer_id']
    atex.editar(job_editado, EDITADO)
    _motivos_na_conferencia(job_editado, lid, ['glifo_faltando'])
    assert _fonte_bloqueante(_da_origem(job_editado)) == [{'layer_id': lid, 'motivos': ['glifo_faltando']}]
    # mesma: o formato da familia em que o DA editou o titulo; perto: o formato de outra familia, com o texto do KV
    assert _do_derivado(job_editado, 'mesma') == []
    assert _fonte_bloqueante(_do_derivado(job_editado, 'perto')) == [{'layer_id': lid, 'motivos': ['glifo_faltando']}]


def test_motivo_da_face_no_texto_editado_continua_bloqueando_sem_os_motivos_de_conteudo(job_editado,
                                                                                       modelo_duas_linhas):
    lid = modelo_duas_linhas['layer_id']
    atex.editar(job_editado, EDITADO)
    _motivos_na_conferencia(job_editado, lid, ['glifo_faltando', 'fallback', 'face_cdp_divergente',
                                                'face_nao_carregou'])
    todos = ['face_cdp_divergente', 'face_nao_carregou', 'fallback', 'glifo_faltando']
    assert _fonte_bloqueante(_da_origem(job_editado)) == [{'layer_id': lid, 'motivos': todos}]
    assert _codigos(_do_derivado(job_editado, 'mesma')) == ['fonte_bloqueante']
    assert _fonte_bloqueante(_do_derivado(job_editado, 'mesma')) == [{'layer_id': lid,
                                                                       'motivos': ['face_nao_carregou']}]
    assert _fonte_bloqueante(_do_derivado(job_editado, 'perto')) == [{'layer_id': lid, 'motivos': todos}]


def test_face_com_bloqueio_no_texto_editado_continua_bloqueando(job_editado, modelo_duas_linhas):
    # face_com_bloqueio nao e motivo tecnico da camada (fica fora de MOTIVOS_QUE_BLOQUEIAM), mas bloqueia no contrato
    lid = modelo_duas_linhas['layer_id']
    atex.editar(job_editado, EDITADO)
    _motivos_na_conferencia(job_editado, lid, ['glifo_faltando', 'face_com_bloqueio'])
    todos = ['face_com_bloqueio', 'glifo_faltando']
    assert _fonte_bloqueante(_da_origem(job_editado)) == [{'layer_id': lid, 'motivos': todos}]
    assert _fonte_bloqueante(_do_derivado(job_editado, 'mesma')) == [{'layer_id': lid,
                                                                       'motivos': ['face_com_bloqueio']}]
    assert _fonte_bloqueante(_do_derivado(job_editado, 'perto')) == [{'layer_id': lid, 'motivos': todos}]


def test_camada_com_dois_itens_na_conferencia_cada_bloqueio_e_visto_sozinho(job_editado, modelo_duas_linhas):
    lid = modelo_duas_linhas['layer_id']
    atex.editar(job_editado, EDITADO)
    _itens_na_conferencia(job_editado, lid, ['glifo_faltando'], ['face_nao_carregou'])
    dois = [{'layer_id': lid, 'motivos': ['glifo_faltando']}, {'layer_id': lid, 'motivos': ['face_nao_carregou']}]
    assert _fonte_bloqueante(_da_origem(job_editado)) == dois
    assert _fonte_bloqueante(_do_derivado(job_editado, 'mesma')) == [{'layer_id': lid,
                                                                       'motivos': ['face_nao_carregou']}]
    assert _fonte_bloqueante(_do_derivado(job_editado, 'perto')) == dois


# ------------------------------------------------------------------ f) o derivado que para no meio da montagem
def test_texto_editado_fora_da_fonte_traz_junto_os_bloqueios_da_origem(job_editado, modelo_duas_linhas):
    lid = modelo_duas_linhas['layer_id']
    el = atex.editar(job_editado, FORA_DA_FONTE)
    _motivos_na_conferencia(job_editado, lid, ['glifo_faltando', 'face_nao_carregou'])
    contrato, bloqueios, _c = execucao.montar_contrato(job_editado, 'mesma')
    assert contrato is None
    assert _codigos(bloqueios) == ['fonte_bloqueante', 'texto_editado_fora_da_fonte']
    assert bloqueios[0]['medidas'] == {'layer_id': lid, 'motivos': ['face_nao_carregou']}
    assert bloqueios[1]['medidas'] == {'elementos': [el], 'caracteres': ['\u00c7']}
    with pytest.raises(execucao.ErroRender) as erro:
        _renderizar_do_da(job_editado, 'mesma')
    assert _codigos(erro.value.medidas['bloqueios']) == ['fonte_bloqueante', 'texto_editado_fora_da_fonte']


def test_texto_esticado_traz_junto_os_bloqueios_da_origem(job_editado, modelo_duas_linhas, monkeypatch):
    lid = modelo_duas_linhas['layer_id']
    _motivos_na_conferencia(job_editado, lid, ['glifo_faltando'])
    arq = job_editado / nd.PASTA / 'perto.json'
    forjada = contratos.ler(arq, nd.ESQUEMA)
    el = next(e for e in forjada['elementos'] if lid in e['layer_ids'])
    el['transformacao']['sx'] = el['transformacao']['sy'] = el['transformacao']['s']
    # o texto esticado so chega ao render com a derivacao forjada: a conferencia dela fica de fora aqui
    monkeypatch.setattr(derivado, '_derivacao_confere', lambda *_a, **_k: True)
    monkeypatch.setattr(nd, 'impressao_de_agora', lambda _p, dd, _b: dd['impressao_formato'])
    contratos.gravar(arq, forjada, nd.ESQUEMA)
    contrato, bloqueios, _c = derivado.montar(job_editado, 'perto')
    assert contrato is None
    assert _codigos(bloqueios) == ['fonte_bloqueante', 'texto_esticado']
    assert bloqueios[0]['medidas'] == {'layer_id': lid, 'motivos': ['glifo_faltando']}
    assert bloqueios[1]['medidas'] == {'elementos': [el['id']]}
