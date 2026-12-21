# -*- coding: utf-8 -*-
"""Rede da troca e da remocao de entrada: o que cai no job quando uma entrada congelada muda.

Pelas funcoes publicas do job (trocar_entrada e remover_entrada de vapt.job.nucleo) e pelo que fica gravado, num
job com todas as fases em dia, masters de render e uma entrega completa:
  - o estado.json leva a entrada nova (ou perde a removida), marca invalidada so a fase cuja entrada mudou, com o
    motivo, e a proxima aponta para ela; as fases seguintes caem pela dependencia e ficam com o registro delas;
  - master.png e render.json de cada formato somem; contrato.json e os outros arquivos do render ficam;
  - a previa e a aprovacao somem; o relatorio, aprovados, reprovados e o manifesto vao para
    entrega/anteriores/<carimbo>-invalidada/ com os mesmos bytes; as entregas anteriores ficam;
  - o log ganha um evento so, entrada_trocada ou entrada_removida, com as fases invalidas e os masters que cairam;
    o evento entra depois que o estado.json foi gravado: com o gravar falhando, o log fica como estava;
  - com um arquivo da entrega aberto em outro programa, a recusa e ErroJob com o texto do motor, e nada mudou: a
    entrada, o estado, o log, os masters, a previa, a aprovacao e a entrega ficam como estavam;
  - com um master aberto em outro programa, o erro do sistema sobe cru depois que a entrada ja foi copiada (na troca)
    ou apagada (na remocao): o caso fica descrito como esta no motor.
No Windows, o arquivo aberto e um arquivo aberto de verdade: o Python abre sem deixar apagar nem renomear.
Tudo sintetico: as folhas, o PSD e a fonte de autoteste de apoio.partida.
"""
import json
import sys

import pytest

from apoio import job as ajob
from apoio import partida as apar
from apoio import specs as sap
from vapt import arquivos, caminhos_do_job
from vapt.job import nucleo
from sinteticos import kv_a_b as kv

SO_WINDOWS = pytest.mark.skipif(sys.platform != 'win32', reason='o arquivo aberto so trava o apagar no Windows')
CARIMBO = '20261104T100000-0300'
FOLHA = 'entrada/specs/globo/mesma.html'
FONTE = 'entrada/fontes/autoteste.ttf'
FASES_DA_FONTE = ['ds', 'fontes', 'laudo-fontes']
# render/<formato>: dois com master e render.json, e um so com o contrato
RENDER = {'f1': ('master.png', 'render.json', 'contrato.json', 'pilha/a001.png'),
          'f2': ('master.png', 'render.json', 'contrato.json'),
          'f3': ('contrato.json',)}
MASTERS = 2  # numero-neutro: os formatos de RENDER com master
ENTREGA = {'entrega/relatorio-entrega.json': json.dumps({'carimbo': CARIMBO}).encode('utf-8'),
           'entrega/aprovados/a.jpg': b'aprovado', 'entrega/reprovados/b.jpg': b'reprovado',
           'manifesto-licenca.json': b'{"m": 1}', 'entrega/previa/a.png': b'previa',
           'briefing/aprovacao.json': b'{"a": 1}', 'entrega/anteriores/2026-11-01/a.jpg': b'velha'}
GUARDADOS = {'relatorio-entrega.json': 'entrega/relatorio-entrega.json', 'aprovados/a.jpg': 'entrega/aprovados/a.jpg',
             'reprovados/b.jpg': 'entrega/reprovados/b.jpg', 'manifesto-licenca.json': 'manifesto-licenca.json'}
TEXTO_DO_ERRO = ('Um arquivo de entrega/ está aberto em outro programa: a entrega atual não pôde ser guardada em '
                 'entrega/anteriores/ e nada mudou no job.')
# o bloqueio posto a mao na fase cuja entrada muda: so ele mostra que a fase invalidada perde o bloqueio velho
BLOQUEIO = {'situacao': 'bloqueado', 'o_que_fazer': 'Bloqueio posto pelo teste.', 'contagens': {'n': 1}}


# ------------------------------------------------------------------ apoio
@pytest.fixture(scope='module')
def base(tmp_path_factory):
    job, _funcoes = apar.criar(tmp_path_factory.mktemp('rede-troca'))
    assert nucleo.fases_invalidas(job) == set()
    return job


@pytest.fixture
def job(base, tmp_path):
    """O job em dia, com o render de RENDER e a entrega de ENTREGA gravados como o motor os deixa."""
    job = ajob.copiar_job(base, tmp_path)
    for fid, nomes in RENDER.items():
        for nome in nomes:
            ajob.gravar(job / caminhos_do_job.render_do_formato(fid), nome, ('%s %s' % (fid, nome)).encode('utf-8'))
    for rel, dados in ENTREGA.items():
        ajob.gravar(job, rel, dados)
    return job


def _folha_nova(tmp_path):
    arq = tmp_path / 'nova' / 'mesma.html'
    arq.parent.mkdir(parents=True)
    arq.write_text(sap.html_ficha('Mesma Exemplo', [('dimensão', '970x250'), ('peso (hosted)', 'até 150KB')]),
                   encoding='utf-8')
    return arq


def _foto(job):
    return {p.relative_to(job).as_posix(): p.read_bytes() for p in sorted(job.rglob('*')) if p.is_file()}


def _linhas(job):
    return [json.loads(x) for x in (job / caminhos_do_job.LOG).read_text(encoding='utf-8').splitlines() if x.strip()]


def _sem_hora(eventos):
    return [{k: v for k, v in e.items() if k != 'quando'} for e in eventos]


def _render_que_fica():
    """Os arquivos que ficam em render/ depois da cascata: tudo menos master.png e render.json."""
    return {fid: tuple(n for n in nomes if n not in (caminhos_do_job.NOME_MASTER, caminhos_do_job.NOME_RENDER))
            for fid, nomes in RENDER.items()}


def _conferir_render(job):
    for fid, nomes in _render_que_fica().items():
        pasta = job / caminhos_do_job.render_do_formato(fid)
        achados = sorted(p.relative_to(pasta).as_posix() for p in pasta.rglob('*') if p.is_file())
        assert achados == sorted(nomes), fid
        for nome in nomes:
            assert (pasta / nome).read_bytes() == ('%s %s' % (fid, nome)).encode('utf-8'), (fid, nome)


def _conferir_entrega_guardada(job):
    raiz = job / 'entrega'
    assert sorted(p.name for p in raiz.iterdir()) == ['anteriores']
    guardada = raiz / 'anteriores' / ('%s-invalidada' % CARIMBO)
    achados = sorted(p.relative_to(guardada).as_posix() for p in guardada.rglob('*') if p.is_file())
    assert achados == sorted(GUARDADOS)
    for nome, de in GUARDADOS.items():
        assert (guardada / nome).read_bytes() == ENTREGA[de], nome
    assert (raiz / 'anteriores' / '2026-11-01' / 'a.jpg').read_bytes() == b'velha'
    assert not (job / 'manifesto-licenca.json').exists()
    assert not (job / 'entrega' / 'previa').exists() and not (job / 'briefing' / 'aprovacao.json').exists()


def _bloqueio_na_fase(job, fase):
    estado = nucleo.ler_estado(job)
    estado['fases'][fase]['bloqueio'] = dict(BLOQUEIO)
    nucleo.gravar_estado(job, estado)
    assert nucleo.fases_invalidas(job) == set()


def _cascata(job, estado_inicio, avaliacao, padrao, direta, invalidadas):
    """O estado gravado e o devolvido depois da cascata: a fase direta invalidada com o motivo (o padrao da entrada
    que mudou) e sem o bloqueio que tinha, as que caem pela dependencia com o registro intacto, a proxima na fase
    direta."""
    assert estado_inicio['fases'][direta]['bloqueio'] == BLOQUEIO
    estado = nucleo.ler_estado(job)
    assert estado['fases'][direta]['situacao'] == 'invalidada'
    assert estado['fases'][direta]['motivo'] == 'entradas mudaram: %s' % padrao
    assert 'bloqueio' not in estado['fases'][direta]
    for f, reg in estado_inicio['fases'].items():
        if f != direta:
            assert estado['fases'][f] == reg, f
    assert estado['proxima']['tipo'] == 'fase' and estado['proxima']['fase'] == direta
    assert sorted(k for k, (valida, _m) in avaliacao.items() if not valida) == invalidadas
    assert nucleo.fases_invalidas(job) == set(invalidadas)
    return estado


# ------------------------------------------------------------------ trocar_entrada
def test_trocar_entrada_derruba_a_fase_o_render_e_a_entrega(job, tmp_path):
    """g: a folha trocada marca specs invalidada, apaga os masters, guarda a entrega e grava um evento so."""
    novo = _folha_nova(tmp_path)
    _bloqueio_na_fase(job, 'specs')
    estado_inicio = nucleo.ler_estado(job)
    marca = len(_linhas(job))
    estado, avaliacao = nucleo.trocar_entrada(job, FOLHA, novo)
    assert estado == nucleo.ler_estado(job)
    gravado = _cascata(job, estado_inicio, avaliacao, caminhos_do_job.ENTRADA_SPECS, 'specs', ['specs'])
    assert gravado['entradas'][FOLHA]['sha256'] == arquivos.sha256_arquivo(novo)
    assert (job / FOLHA).read_bytes() == novo.read_bytes()
    assert set(gravado['entradas']) == set(estado_inicio['entradas'])
    _conferir_render(job)
    _conferir_entrega_guardada(job)
    assert _sem_hora(_linhas(job)[marca:]) == [
        {'evento': 'entrada_trocada', 'invalidadas': ['specs'], 'masters_invalidados': MASTERS}]


def test_trocar_o_kv_marca_so_ler_e_as_seguintes_caem_pela_dependencia(job, tmp_path):
    """g: o KV trocado marca so a fase ler invalidada; fontes, laudo-fontes e ds caem pela dependencia com o registro
    intacto, specs fica em dia, e o evento lista as quatro fases fora de dia."""
    rel = caminhos_do_job.rel_do_kv(nucleo.ler_estado(job)['entradas'])
    novo = kv.psd(tmp_path / 'novo' / 'kv.psd', 'b', 'FonteInventada-Bold')
    _bloqueio_na_fase(job, 'ler')
    estado_inicio = nucleo.ler_estado(job)
    marca = len(_linhas(job))
    estado, avaliacao = nucleo.trocar_entrada(job, rel, novo)
    assert estado == nucleo.ler_estado(job)
    invalidas = ['ds', 'fontes', 'laudo-fontes', 'ler']
    gravado = _cascata(job, estado_inicio, avaliacao, caminhos_do_job.PADRAO_KV, 'ler', invalidas)
    assert gravado['entradas'][rel]['sha256'] == arquivos.sha256_arquivo(novo)
    _conferir_render(job)
    _conferir_entrega_guardada(job)
    assert _sem_hora(_linhas(job)[marca:]) == [
        {'evento': 'entrada_trocada', 'invalidadas': invalidas, 'masters_invalidados': MASTERS}]


@SO_WINDOWS
def test_trocar_entrada_com_a_entrega_aberta_recusa_com_a_entrada_intacta(job, tmp_path):
    """g: o relatorio da entrega aberto em outro programa. A recusa e ErroJob, e nenhum arquivo do job muda."""
    novo = _folha_nova(tmp_path)
    foto = _foto(job)
    with open(job / 'entrega' / 'relatorio-entrega.json', 'rb'):
        with pytest.raises(nucleo.ErroJob) as e:
            nucleo.trocar_entrada(job, FOLHA, novo)
    assert str(e.value) == TEXTO_DO_ERRO and 'feche' in e.value.o_que_fazer.casefold()
    assert _foto(job) == foto
    assert nucleo.conferir_entradas(job, nucleo.ler_estado(job)) == []


@SO_WINDOWS
def test_trocar_entrada_com_o_master_aberto_sobe_o_erro_cru_com_a_entrada_ja_copiada(job, tmp_path):
    """g, caso descrito como esta: o master aberto em outro programa faz o apagar falhar depois da copia da entrada. O
    erro do sistema sobe sem virar ErroJob, a entrada ja e a nova, o estado.json fica como estava e a entrega ja foi
    guardada. Fixa o que o motor faz com o master preso."""
    novo = _folha_nova(tmp_path)
    estado_inicio = (job / caminhos_do_job.ESTADO).read_bytes()
    marca = len(_linhas(job))
    with open(job / caminhos_do_job.master('f1'), 'rb'):
        with pytest.raises(OSError) as e:
            nucleo.trocar_entrada(job, FOLHA, novo)
    assert not isinstance(e.value, nucleo.ErroJob)
    assert (job / FOLHA).read_bytes() == novo.read_bytes()
    assert (job / caminhos_do_job.ESTADO).read_bytes() == estado_inicio
    assert nucleo.conferir_entradas(job, nucleo.ler_estado(job)) == [FOLHA]
    assert _linhas(job)[marca:] == []
    assert not (job / 'entrega' / 'relatorio-entrega.json').exists()


# ------------------------------------------------------------------ remover_entrada
def test_remover_entrada_derruba_fontes_o_render_e_a_entrega(job):
    """g: a fonte removida marca fontes invalidada; laudo-fontes e ds caem pela dependencia; masters, previa e
    aprovacao somem; a entrega vai para anteriores; um evento entrada_removida."""
    _bloqueio_na_fase(job, 'fontes')
    estado_inicio = nucleo.ler_estado(job)
    marca = len(_linhas(job))
    estado, avaliacao = nucleo.remover_entrada(job, FONTE)
    assert estado == nucleo.ler_estado(job)
    gravado = _cascata(job, estado_inicio, avaliacao, caminhos_do_job.ENTRADA_FONTES, 'fontes',
                       FASES_DA_FONTE)
    assert FONTE not in gravado['entradas'] and not (job / FONTE).exists()
    assert set(gravado['entradas']) == set(estado_inicio['entradas']) - {FONTE}
    _conferir_render(job)
    _conferir_entrega_guardada(job)
    assert _sem_hora(_linhas(job)[marca:]) == [
        {'evento': 'entrada_removida', 'invalidadas': FASES_DA_FONTE, 'masters_invalidados': MASTERS}]


@SO_WINDOWS
def test_remover_entrada_com_o_master_aberto_sobe_o_erro_cru_com_a_fonte_ja_apagada(job):
    """g, caso descrito como esta: o master aberto em outro programa faz o apagar falhar depois que a copia congelada
    da fonte ja foi apagada. O erro do sistema sobe sem virar ErroJob, a fonte some do job, o estado.json fica como
    estava (e ainda lista a fonte) e a entrega ja foi guardada. Fixa o que o motor faz com o master preso."""
    estado_inicio = (job / caminhos_do_job.ESTADO).read_bytes()
    marca = len(_linhas(job))
    with open(job / caminhos_do_job.master('f1'), 'rb'):
        with pytest.raises(OSError) as e:
            nucleo.remover_entrada(job, FONTE)
    assert not isinstance(e.value, nucleo.ErroJob)
    assert not (job / FONTE).exists()
    assert (job / caminhos_do_job.ESTADO).read_bytes() == estado_inicio
    assert nucleo.conferir_entradas(job, nucleo.ler_estado(job)) == [FONTE]
    assert _linhas(job)[marca:] == []
    assert not (job / 'entrega' / 'relatorio-entrega.json').exists()


@SO_WINDOWS
@pytest.mark.parametrize('aberto', ['entrega/relatorio-entrega.json', 'entrega/aprovados/a.jpg'])
def test_remover_entrada_com_a_entrega_aberta_recusa_com_a_fonte_intacta(job, aberto):
    """g: um arquivo da entrega aberto em outro programa. A recusa e ErroJob, e nenhum arquivo do job muda: a fonte
    fica, e o estado, o log, os masters, a previa e a aprovacao tambem."""
    foto = _foto(job)
    with open(job / aberto, 'rb'):
        with pytest.raises(nucleo.ErroJob) as e:
            nucleo.remover_entrada(job, FONTE)
    assert str(e.value) == TEXTO_DO_ERRO
    assert _foto(job) == foto
    assert (job / FONTE).is_file() and nucleo.conferir_entradas(job, nucleo.ler_estado(job)) == []


@SO_WINDOWS
def test_remover_entrada_com_a_aprovacao_aberta_recusa_com_a_fonte_intacta(job):
    """g, caso descrito como esta: a aprovacao aberta em outro programa. A recusa e ErroJob com o mesmo texto, e a
    fonte, o estado, o log e os masters ficam; a entrega ja foi guardada em anteriores e a previa ja foi apagada
    quando o apagar da aprovacao falha."""
    foto = _foto(job)
    with open(job / 'briefing' / 'aprovacao.json', 'rb'):
        with pytest.raises(nucleo.ErroJob) as e:
            nucleo.remover_entrada(job, FONTE)
    assert str(e.value) == TEXTO_DO_ERRO
    depois = _foto(job)
    fora = ('entrega/', 'manifesto-licenca.json')
    assert {k: v for k, v in depois.items() if not k.startswith(fora)} == \
        {k: v for k, v in foto.items() if not k.startswith(fora)}
    assert (job / 'briefing' / 'aprovacao.json').read_bytes() == ENTREGA['briefing/aprovacao.json']
    assert not (job / 'entrega' / 'previa').exists()
    assert (job / 'entrega' / 'anteriores' / ('%s-invalidada' % CARIMBO) / 'relatorio-entrega.json').is_file()
    assert (job / FONTE).is_file() and nucleo.conferir_entradas(job, nucleo.ler_estado(job)) == []


# ------------------------------------------------------------------ a ordem entre o estado e o log
@pytest.mark.parametrize('mudar', ['trocar', 'remover'])
def test_com_o_estado_sem_gravar_o_log_nao_ganha_o_evento(job, tmp_path, monkeypatch, mudar):
    """g: o gravar do estado.json falha (disco cheio, arquivo preso) depois que a entrada mudou. O erro sobe e o log
    fica como estava: o evento so entra no log depois do estado gravado, e o log nunca conta uma troca que o estado
    nao tem."""
    def gravar_que_falha(_pasta, _estado):
        raise OSError('o estado.json nao pode ser gravado')
    marca = len(_linhas(job))
    monkeypatch.setattr(nucleo, 'gravar_estado', gravar_que_falha)
    with pytest.raises(OSError, match='nao pode ser gravado'):
        if mudar == 'trocar':
            nucleo.trocar_entrada(job, FOLHA, _folha_nova(tmp_path))
        else:
            nucleo.remover_entrada(job, FONTE)
    assert _linhas(job)[marca:] == []
