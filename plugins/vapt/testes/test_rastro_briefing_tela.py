# -*- coding: utf-8 -*-
"""0.23.1: o rastro das falhas engolidas no briefing e na tela (vapt.rastro).

Cada falha que o motor engole em briefing/salvar.py e em tela/ deixa uma linha de rastro, e nada mais muda: o
retorno, o evento e a ordem dos efeitos sao os de antes. Cada teste forca a falha por monkeypatch e confere:
  - o retorno ou o efeito de antes;
  - a linha de rastro (evento, onde, tipo e quadros) no log do job;
  - o texto da mensagem da excecao fora do log;
  - nada novo na saida padrao nem no erro padrao.
As falhas que sao fluxo esperado (o arquivo que outro processo ja apagou, o ErroContrato da situacao do briefing, o
OSError do cronometro) nao deixam linha. Nenhum teste abre o Chromium: as funcoes e os metodos sao chamados direto,
com objetos minimos. So o 500 do ato sobe o servidor da tela de verdade, sem navegador.
"""
import json
import os
import subprocess
import types
from pathlib import Path

import pytest

from conftest import linhas_do_rastro, rastro_do_job
import vapt
from vapt import contratos, rastro
from vapt.resultado import Codigo

SENTINELA = 'TEXTO-DA-PECA-123'
CHAVES = ['quando', 'evento', 'onde', 'tipo', 'quadros', 'motor']
QUANDO_DO_MARCADOR = '2026-11-09T10:00:00-03:00'


def _job(tmp_path):
    """Pasta com estado.json (o destino do rastro e o log do job) e o laudo que o servidor da tela le."""
    j = tmp_path / 'job'
    (j / 'laudo').mkdir(parents=True)
    (j / 'laudo' / 'laudo.json').write_text('{"laudo": "sintetico"}', encoding='utf-8')
    (j / 'estado.json').write_text('{}', encoding='utf-8')
    return j


def _log(job):
    arq = Path(job) / 'log' / 'eventos.jsonl'
    if not arq.is_file():
        return []
    return [json.loads(t) for t in arq.read_text(encoding='utf-8').splitlines() if t.strip()]


def _linha(job, evento, onde, tipo, pasta_do_codigo):
    """A unica linha de rastro do evento no log do job, conferida."""
    linhas = [x for x in rastro_do_job(job) if x['evento'] == evento]
    assert len(linhas) == 1, linhas
    x = linhas[0]
    assert [k for k in x if k != 'causa'] == CHAVES
    assert x['onde'] == onde, x['onde']
    assert x['tipo'] == tipo, x['tipo']
    assert x['motor'] == vapt.__version__
    assert x['quadros']
    for q in x['quadros']:
        assert isinstance(q, list) and len(q) == 3, q
        assert isinstance(q[0], str) and isinstance(q[1], int) and isinstance(q[2], str), q
        assert not os.path.isabs(q[0]), q
    assert any(q[0].startswith(pasta_do_codigo) for q in x['quadros']), x['quadros']
    _sem_sentinela(job)
    return x


def _sem_sentinela(job):
    arq = Path(job) / 'log' / 'eventos.jsonl'
    if arq.is_file():
        assert SENTINELA not in arq.read_text(encoding='utf-8')


def _sem_linha(job, sem_job):
    """Nenhuma linha de rastro, nem no log do job nem no destino sem job."""
    assert rastro_do_job(job) == []
    assert linhas_do_rastro(sem_job / rastro.ARQUIVO_SEM_JOB) == []


def _sem_saida(capsys):
    saida = capsys.readouterr()
    assert saida.out == '' and saida.err == ''


def _unlink_que_falha(monkeypatch, nome, erro):
    """Path.unlink lanca erro so no arquivo de nome dado; os outros saem como antes."""
    real = Path.unlink

    def unlink(self, *a, **k):
        if self.name == nome:
            raise erro
        return real(self, *a, **k)
    monkeypatch.setattr(Path, 'unlink', unlink)


# ------------------------------------------------------------------ briefing/salvar.py
@pytest.mark.parametrize('como', ['lanca', 'sem_ao_salvar'])
def test_medida_da_sugestao_que_falha_deixa_rastro_e_o_salvar_segue(tmp_path, monkeypatch, capsys, como):
    from vapt.briefing import salvar as bs
    from vapt.sugestao import acerto
    job = _job(tmp_path)
    if como == 'lanca':
        def quebra(pasta, b, conteudo):
            raise RuntimeError(SENTINELA)
        monkeypatch.setattr(acerto, 'ao_salvar', quebra)
    else:
        monkeypatch.delattr(acerto, 'ao_salvar')
    assert bs._medir_sugestao(job, {}, {}) is None
    _linha(job, 'medida_da_sugestao_nao_carregou', 'vapt.briefing.salvar:_medir_sugestao',
           'RuntimeError' if como == 'lanca' else 'AttributeError', 'vapt/briefing/salvar.py')
    _sem_saida(capsys)


class _Disparo:
    origem = 'fixture_de_teste'
    meio = 'medicao'

    def registro(self):
        return {'usuario': None, 'maquina': None, 'quando': QUANDO_DO_MARCADOR}


def test_derivacao_que_quebra_no_salvar_da_o_motivo_de_antes_e_deixa_rastro(tmp_path, monkeypatch, capsys):
    from vapt.briefing import modelo as mb
    from vapt.briefing import salvar as bs
    from vapt.derivacao import nucleo as nd
    job = _job(tmp_path)
    b = {'composicoes': [], 'formatos': []}
    monkeypatch.setattr(bs, 'pendencias', lambda pasta, conteudo, origem: [])
    monkeypatch.setattr(bs, '_rascunho', lambda pasta: ({}, False))
    monkeypatch.setattr(bs, 'montar', lambda *a, **k: b)
    monkeypatch.setattr(contratos, 'validar', lambda *a, **k: None)
    monkeypatch.setattr(bs, '_base_das_mudancas', lambda pasta, briefing: None)
    monkeypatch.setattr(mb, 'gravar_com_historico', lambda *a, **k: 'guardada')
    monkeypatch.setattr(bs, '_medir_sugestao', lambda pasta, briefing, conteudo: None)

    def quebra(pasta, so=None):
        raise RuntimeError(SENTINELA)
    monkeypatch.setattr(nd, 'derivar', quebra)
    r = bs._salvar(job, {}, _Disparo())
    assert r == {'briefing': b, 'historico': 'guardada', 'derivado': False, 'motivo': 'erro_no_motor:RuntimeError',
                 'devolucoes': None, 'afetados': None, 'sem_layout': []}
    _linha(job, 'derivacao_quebrou_no_salvar', 'vapt.briefing.salvar:_salvar', 'RuntimeError',
           'vapt/briefing/salvar.py')
    # a ordem dos efeitos e a de antes: a falha da derivacao vem antes do evento briefing_confirmado, que segue igual
    eventos = [x['evento'] for x in _log(job)]
    assert eventos == ['derivacao_quebrou_no_salvar', 'briefing_confirmado']
    confirmado = _log(job)[-1]
    assert confirmado['derivado'] is False and confirmado['motivo'] == 'erro_no_motor:RuntimeError'
    assert not (job / '.vapt.trava').exists()
    _sem_saida(capsys)


def _situacao_ate_o_montar(monkeypatch, erro):
    """situacao_na_tela com tudo de antes do montar passando, e o montar lancando erro."""
    from vapt.briefing import modelo as mb
    from vapt.briefing import salvar as bs
    from vapt.derivacao import galeria as mg
    gravado = {'composicoes': [{'familia': 'g1', 'formatos': ['f1'], 'confirmada': True, 'confirmacao': {}}],
               'cabecalho': {'origem': bs.ORIGEM_DA, 'meio': 'tela', 'quando': QUANDO_DO_MARCADOR}}
    monkeypatch.setattr(mb, 'ler', lambda pasta: gravado)
    monkeypatch.setattr(mb, 'desatualizado', lambda pasta, b: False)
    monkeypatch.setattr(bs, '_rascunho', lambda pasta: ({'familias': {'g1': {'confirmada': True,
                                                                              'confirmacao': {}}}}, False))
    monkeypatch.setattr(mg, 'confirmacao_da_galeria_de_agora', lambda c: True)
    monkeypatch.setattr(bs, '_com_a_estrutura', lambda *a: {})

    def quebra(*a, **k):
        raise erro
    monkeypatch.setattr(bs, 'montar', quebra)
    return bs


@pytest.mark.parametrize('erro', [KeyError(SENTINELA), TypeError(SENTINELA), ValueError(SENTINELA)],
                         ids=['KeyError', 'TypeError', 'ValueError'])
def test_briefing_que_nao_monta_na_tela_deixa_rastro(tmp_path, monkeypatch, capsys, erro):
    job = _job(tmp_path)
    bs = _situacao_ate_o_montar(monkeypatch, erro)
    assert bs.situacao_na_tela(job, {'g1': ['f1']}) == {'salvo': False, 'em': None}
    _linha(job, 'briefing_nao_montou_na_tela', 'vapt.briefing.salvar:situacao_na_tela', type(erro).__name__,
           'vapt/briefing/salvar.py')
    _sem_saida(capsys)


def test_briefing_fora_do_contrato_na_tela_nao_deixa_rastro(tmp_path, monkeypatch, capsys, rastro_sem_job):
    job = _job(tmp_path)
    bs = _situacao_ate_o_montar(monkeypatch, contratos.ErroContrato('briefing/1', SENTINELA))
    assert bs.situacao_na_tela(job, {'g1': ['f1']}) == {'salvo': False, 'em': None}
    _sem_linha(job, rastro_sem_job)
    _sem_saida(capsys)


# ------------------------------------------------------------------ tela/estado.py
def test_linkados_ilegiveis_na_tela_deixam_rastro(tmp_path, monkeypatch, capsys):
    from vapt.render import contrato as mod_contrato
    from vapt.tela import estado as te
    job = _job(tmp_path)

    def quebra(*a, **k):
        raise RuntimeError(SENTINELA)
    monkeypatch.setattr(mod_contrato, 'linkados_confirmados', quebra)
    # o nome da camada e texto de peca: vai a tela, nunca ao log
    laudo = {'origem': {'sha256': 'x'},
             'camadas': [{'tipo': 'smart_linkado', 'identidade': {'layer_id': 7}, 'nome': SENTINELA,
                          'smart_object': {'unique_id': 'u1'}}]}
    assert te.linkados_na_tela(job, laudo) == [{'camada': 7, 'nome': SENTINELA, 'unique_id': 'u1',
                                                'confirmado': False, 'arquivo': None, 'candidatos': []}]
    _linha(job, 'linkados_ilegiveis_na_tela', 'vapt.tela.estado:linkados_na_tela', 'RuntimeError',
           'vapt/tela/estado.py')
    _sem_saida(capsys)


def test_contrato_do_render_que_nao_monta_nas_paradas_deixa_rastro(tmp_path, monkeypatch, capsys):
    from vapt.render import contrato as mod_contrato
    from vapt.tela import estado as te
    job = _job(tmp_path)

    def quebra(pasta, **k):
        raise RuntimeError(SENTINELA)
    monkeypatch.setattr(mod_contrato, 'montar', quebra)
    assert te.paradas(job, {'camadas': [], 'recusas': []}) == []
    _linha(job, 'contrato_do_render_nao_montou', 'vapt.tela.estado:paradas', 'RuntimeError', 'vapt/tela/estado.py')
    _sem_saida(capsys)


def test_paradas_com_arquivo_ausente_nao_deixam_rastro(tmp_path, monkeypatch, capsys, rastro_sem_job):
    from vapt.render import contrato as mod_contrato
    from vapt.tela import estado as te
    job = _job(tmp_path)

    def ausente(pasta, **k):
        raise FileNotFoundError(SENTINELA)
    monkeypatch.setattr(mod_contrato, 'montar', ausente)
    assert te.paradas(job, {'camadas': [], 'recusas': []}) == []
    _sem_linha(job, rastro_sem_job)
    _sem_saida(capsys)


def _palco_que_quebra(monkeypatch):
    from vapt.tela import estado as te

    def quebra(d, kv, laudo, base):
        raise KeyError(SENTINELA)
    monkeypatch.setattr(te, 'palco', quebra)
    return te


def test_palco_salvo_que_quebra_deixa_rastro_no_job(tmp_path, monkeypatch, capsys):
    job = _job(tmp_path)
    te = _palco_que_quebra(monkeypatch)
    derivacoes = {'f1': {'situacao': 'derivado'}, 'f2': None}
    assert te.palcos_salvos(derivacoes, {}, {}, {}, pasta=job) == {'f1': None, 'f2': None}
    _linha(job, 'palco_salvo_quebrou', 'vapt.tela.estado:palcos_salvos', 'KeyError', 'vapt/tela/estado.py')
    _sem_saida(capsys)


def test_palco_salvo_sem_pasta_vai_ao_rastro_sem_job(tmp_path, monkeypatch, capsys, rastro_sem_job):
    # o chamador de antes, sem o kwarg novo, segue valendo
    te = _palco_que_quebra(monkeypatch)
    assert te.palcos_salvos({'f1': {'situacao': 'derivado'}}, {}, {}, {}) == {'f1': None}
    arq = rastro_sem_job / rastro.ARQUIVO_SEM_JOB
    linhas = linhas_do_rastro(arq)
    assert [(x['evento'], x['onde'], x['tipo']) for x in linhas] == [
        ('palco_salvo_quebrou', 'vapt.tela.estado:palcos_salvos', 'KeyError')]
    assert SENTINELA not in arq.read_text(encoding='utf-8')
    _sem_saida(capsys)


# ------------------------------------------------------------------ tela/servidor.py
def _servidor_sem_start(job):
    from vapt.tela import servidor as ts
    s = object.__new__(ts.ServidorTela)
    s.pasta = Path(job)
    return s


def test_sugestoes_que_nao_se_leem_deixam_rastro(tmp_path, capsys):
    from vapt.tela import servidor as ts
    job = _job(tmp_path)
    s = _servidor_sem_start(job)

    def quebra():
        raise RuntimeError(SENTINELA)
    s._conteudo = {'sugestoes': quebra}
    corpo, mime = s._sugestoes_lidas()
    assert json.loads(corpo.decode('utf-8')) == {'sha256': None, 'sugestoes': []} and mime == ts.MIME_JSON
    _linha(job, 'sugestoes_nao_lidas', 'vapt.tela.servidor:ServidorTela._sugestoes_lidas', 'RuntimeError',
           'vapt/tela/servidor.py')
    _sem_saida(capsys)


def test_cronometro_que_nao_confirma_depois_do_ato_deixa_rastro(tmp_path, capsys):
    from vapt.tela import rascunho
    job = _job(tmp_path)
    s = _servidor_sem_start(job)

    class Cronometro:
        def confirmar(self, familia):
            raise RuntimeError(SENTINELA)
    s.cronometro = Cronometro()
    ato = types.SimpleNamespace(comando=rascunho.COMANDO_FAMILIA)
    assert s._cronometro_depois_do_ato(ato, {'confirmada': True, 'familia': 'g1'}) is None
    _linha(job, 'cronometro_nao_confirmou', 'vapt.tela.servidor:ServidorTela._cronometro_depois_do_ato',
           'RuntimeError', 'vapt/tela/servidor.py')
    _sem_saida(capsys)


def test_ato_que_quebra_responde_500_e_deixa_rastro(tmp_path, monkeypatch, capsys):
    import test_tela_servidor as tts
    from vapt.tela import servidor as ts
    job = _job(tmp_path)
    s = ts.ServidorTela(tts._conteudo(), pasta=job, modo_teste=True).iniciar()
    try:
        def quebra(chave, dados):
            raise RuntimeError(SENTINELA)
        monkeypatch.setattr(s, '_escrever', quebra)
        biscoito = tts._entrar(s)
        cab = [('Origin', s.origem), ('Sec-Fetch-Site', 'same-origin'), ('Content-Type', 'application/json'),
               (ts.CABECALHO_CSRF, s.csrf)]
        codigo, _cab, corpo = tts._pedir(s, '/api/rascunho', metodo='POST', cookie=biscoito, extra=cab,
                                         corpo=json.dumps({'job_id': 'x'}).encode('utf-8'))
        contagem = s.contagem['erro_do_ato']
    finally:
        s.parar()
    assert codigo == 500 and SENTINELA.encode('utf-8') not in corpo  # numero-neutro: codigo HTTP
    assert contagem == 1
    x = [y for y in rastro_do_job(job) if y['evento'] == 'ato_quebrou']
    assert len(x) == 1, x
    assert x[0]['onde'] == 'vapt.tela.servidor:ServidorTela.iniciar.<locals>.Tratador._tratar_escrita'
    assert x[0]['tipo'] == 'RuntimeError'
    assert any(q[0] == 'vapt/tela/servidor.py' for q in x[0]['quadros'])
    _sem_sentinela(job)
    _sem_saida(capsys)


# ------------------------------------------------------------------ tela/cronometro.py
def _cronometro(job):
    from vapt.tela import cronometro
    instante = 1_800_000_000.0  # numero-neutro: relogio falso, um instante qualquer em segundos
    return cronometro.Cronometro(job, 'job-teste', origem='da', relogio=lambda: instante,
                                 confirmada=lambda familia: False)


def test_medicao_fora_do_contrato_deixa_rastro(tmp_path, monkeypatch, capsys):
    from vapt.tela import cronometro
    job = _job(tmp_path)
    cron = _cronometro(job)

    def quebra(arq, dados, esquema):
        raise contratos.ErroContrato(cronometro.ESQUEMA, SENTINELA)
    monkeypatch.setattr(contratos, 'gravar', quebra)
    assert cron._gravar() is None
    assert not (job / cronometro.ARQUIVO).exists()
    _linha(job, 'medicao_fora_do_contrato', 'vapt.tela.cronometro:Cronometro._gravar', 'vapt.contratos.ErroContrato',
           'vapt/tela/cronometro.py')
    _sem_saida(capsys)


def test_medicao_que_nao_grava_por_disco_nao_deixa_rastro(tmp_path, monkeypatch, capsys, rastro_sem_job):
    from vapt.tela import cronometro
    job = _job(tmp_path)
    cron = _cronometro(job)

    def preso(arq, dados, esquema):
        raise OSError(SENTINELA)
    monkeypatch.setattr(contratos, 'gravar', preso)
    assert cron._gravar() is None
    assert not (job / cronometro.ARQUIVO).exists()
    _sem_linha(job, rastro_sem_job)
    _sem_saida(capsys)


def test_copia_da_medicao_ilegivel_que_nao_grava_deixa_rastro(tmp_path, monkeypatch, capsys):
    from vapt import arquivos
    from vapt.tela import cronometro
    job = _job(tmp_path)
    (job / cronometro.ARQUIVO).parent.mkdir(parents=True)
    (job / cronometro.ARQUIVO).write_text('{}', encoding='utf-8')
    cron = _cronometro(job)

    def quebra(arq, dados):
        raise PermissionError(SENTINELA)
    monkeypatch.setattr(arquivos, 'gravar_bytes_atomico', quebra)
    assert cron._gravadas() == []
    assert not (job / cronometro.ARQUIVO_ILEGIVEL).exists()
    _linha(job, 'copia_da_medicao_nao_gravada', 'vapt.tela.cronometro:Cronometro._gravadas', 'PermissionError',
           'vapt/tela/cronometro.py')
    assert len(rastro_do_job(job)) == 1
    _sem_saida(capsys)


# ------------------------------------------------------------------ tela/tarefas.py
def _marcador_do_morto(job, monkeypatch):
    """O marcador de um render parado por um processo que morreu, com a trava dele no job."""
    from vapt import arquivos
    from vapt.chromium import processos
    from vapt.job import nucleo
    from vapt.tela import tarefas as tt
    pid = 4242 if os.getpid() != 4242 else 4243  # numero-neutro: PID de outro processo
    (job / tt.ARQUIVO_MARCADOR).parent.mkdir(parents=True, exist_ok=True)
    arquivos.gravar_json_atomico(job / tt.ARQUIVO_MARCADOR, {
        'esquema': tt.ESQUEMA_MARCADOR, 'tarefa': 'render', 'pid': pid, 'inicio': None,
        'quando': QUANDO_DO_MARCADOR, 'formatos': ['f1', 'f2'], 'feitos': ['f1'], 'situacao': 'parada'})
    (job / nucleo.ARQUIVO_TRAVA).write_text(str(pid), encoding='ascii')
    monkeypatch.setattr(processos, 'vivo', lambda pid, inicio=None: False)
    return tt, nucleo


AVISO_DO_MORTO = {'formatos': ['f2'], 'quando': QUANDO_DO_MARCADOR}
SITIOS_DA_REABERTURA = {'trava': ('.vapt.trava', 'trava_do_morto_nao_saiu'),
                        'marcador': ('em-andamento.json', 'marcador_nao_saiu')}


@pytest.mark.parametrize('sitio', sorted(SITIOS_DA_REABERTURA))
def test_reabertura_com_arquivo_preso_deixa_rastro(tmp_path, monkeypatch, capsys, sitio):
    job = _job(tmp_path)
    tt, nucleo = _marcador_do_morto(job, monkeypatch)
    nome, evento = SITIOS_DA_REABERTURA[sitio]
    _unlink_que_falha(monkeypatch, nome, PermissionError(SENTINELA))
    aviso = tt.recuperar(job)
    assert aviso == dict(AVISO_DO_MORTO, texto=tt.AVISO_INACABADO)
    # o arquivo preso fica; o outro sai, como antes
    assert (job / nucleo.ARQUIVO_TRAVA).exists() is (sitio == 'trava')
    assert (job / tt.ARQUIVO_MARCADOR).exists() is (sitio == 'marcador')
    _linha(job, evento, 'vapt.tela.tarefas:recuperar', 'PermissionError', 'vapt/tela/tarefas.py')
    # a ordem dos efeitos e a de antes: o rastro vem antes do evento render_inacabado, que segue igual
    eventos = _log(job)
    assert [x['evento'] for x in eventos] == [evento, 'render_inacabado']
    assert eventos[-1]['trava_removida'] is (sitio == 'marcador')
    _sem_saida(capsys)


@pytest.mark.parametrize('sitio', sorted(SITIOS_DA_REABERTURA))
def test_reabertura_com_arquivo_ja_apagado_nao_deixa_rastro(tmp_path, monkeypatch, capsys, rastro_sem_job, sitio):
    job = _job(tmp_path)
    tt, _nucleo = _marcador_do_morto(job, monkeypatch)
    nome, _evento = SITIOS_DA_REABERTURA[sitio]
    _unlink_que_falha(monkeypatch, nome, FileNotFoundError(SENTINELA))
    assert tt.recuperar(job) == dict(AVISO_DO_MORTO, texto=tt.AVISO_INACABADO)
    _sem_linha(job, rastro_sem_job)
    assert [x['evento'] for x in _log(job)] == ['render_inacabado']
    _sem_saida(capsys)


# ------------------------------------------------------------------ tela/__init__.py
def test_trava_dos_mortos_presa_deixa_rastro(tmp_path, monkeypatch, capsys):
    from vapt import tela
    from vapt.job import nucleo
    job = _job(tmp_path)
    (job / nucleo.ARQUIVO_TRAVA).write_text('123', encoding='ascii')
    _unlink_que_falha(monkeypatch, nucleo.ARQUIVO_TRAVA, PermissionError(SENTINELA))
    assert tela._tirar_trava_dos_mortos(job, {123}) is None  # numero-neutro: PID do morto
    assert (job / nucleo.ARQUIVO_TRAVA).exists()
    _linha(job, 'trava_dos_mortos_nao_saiu', 'vapt.tela:_tirar_trava_dos_mortos', 'PermissionError',
           'vapt/tela/__init__.py')
    _sem_saida(capsys)


def test_trava_dos_mortos_ja_apagada_nao_deixa_rastro(tmp_path, monkeypatch, capsys, rastro_sem_job):
    from vapt import tela
    from vapt.job import nucleo
    job = _job(tmp_path)
    (job / nucleo.ARQUIVO_TRAVA).write_text('123', encoding='ascii')
    _unlink_que_falha(monkeypatch, nucleo.ARQUIVO_TRAVA, FileNotFoundError(SENTINELA))
    assert tela._tirar_trava_dos_mortos(job, {123}) is None  # numero-neutro: PID do morto
    _sem_linha(job, rastro_sem_job)
    _sem_saida(capsys)


def test_fundo_que_nao_morre_deixa_rastro(tmp_path, monkeypatch, capsys):
    from vapt import tela
    from vapt.chromium import processos
    from vapt.job import nucleo
    job = _job(tmp_path)
    # a trava de outro processo fica, como antes
    (job / nucleo.ARQUIVO_TRAVA).write_text('1', encoding='ascii')
    monkeypatch.setattr(processos, 'descendentes', lambda pid: [])

    class Proc:
        pid = 999999  # numero-neutro: PID falso

        def poll(self):
            return 0

        def kill(self):
            raise AssertionError('o processo ja saiu')

        def wait(self, timeout=None):
            # o cmd do TimeoutExpired entra no str da excecao e nunca no log
            raise subprocess.TimeoutExpired([SENTINELA], timeout)
    assert tela._encerrar(Proc(), job) is None
    assert (job / nucleo.ARQUIVO_TRAVA).read_text(encoding='ascii') == '1'
    _linha(job, 'fundo_nao_morreu', 'vapt.tela:_encerrar', 'subprocess.TimeoutExpired', 'vapt/tela/__init__.py')
    _sem_saida(capsys)


def test_ambiente_do_fundo_leva_a_variavel_do_rastro(tmp_path, monkeypatch):
    from vapt import tela
    assert rastro.VARIAVEL_SEM_JOB in tela.VARIAVEIS_DO_FUNDO
    # o desligamento dos testes chega ao processo de fundo da tela
    assert tela.ambiente_do_fundo()[rastro.VARIAVEL_SEM_JOB] == rastro.DESLIGADO
    monkeypatch.setenv(rastro.VARIAVEL_SEM_JOB, str(tmp_path / 'rastro'))
    assert tela.ambiente_do_fundo()[rastro.VARIAVEL_SEM_JOB] == str(tmp_path / 'rastro')


# ------------------------------------------------------------------ tela/processo.py
def _fundo_sem_janela(monkeypatch):
    from vapt.chromium import navegador
    monkeypatch.setattr(navegador, 'varrer_orfaos',
                        lambda pasta_temp=None: {'removidas': 0, 'nao_removidas': 0, 'mantidas': 0})


def _avisar_que_le_o_log(job, vistos):
    def avisar(linha):
        vistos.append((linha, _log(job)))
    return avisar


def test_tela_que_nao_monta_avisa_erro_interno_depois_do_rastro(tmp_path, monkeypatch, capsys):
    from vapt.tela import estado, processo
    job = _job(tmp_path)
    _fundo_sem_janela(monkeypatch)

    def quebra(pasta):
        raise RuntimeError(SENTINELA)
    monkeypatch.setattr(estado, 'montar', quebra)
    vistos = []
    codigo = processo.executar(job, avisar=_avisar_que_le_o_log(job, vistos))
    assert codigo == int(Codigo.ERRO_INTERNO)
    assert [v[0] for v in vistos] == ['recusado erro_interno']
    # no aviso, o log ja tem a linha de rastro e depois o evento tela_recusou, que continua a ultima linha
    no_aviso = vistos[0][1]
    assert [x['evento'] for x in no_aviso] == ['tela_nao_montou', 'tela_recusou']
    recusa = no_aviso[1]
    assert recusa['motivo'] == 'erro_interno' and recusa['excecao'] == 'RuntimeError' and 'quadros' not in recusa
    assert 'quadros' in no_aviso[0]
    assert _log(job) == no_aviso
    _linha(job, 'tela_nao_montou', 'vapt.tela.processo:_executar', 'RuntimeError', 'vapt/tela/processo.py')
    _sem_saida(capsys)


def test_tela_que_quebra_depois_da_montagem_avisa_erro_interno_depois_do_rastro(tmp_path, monkeypatch, capsys):
    from vapt.tela import estado, processo, servidor
    job = _job(tmp_path)
    _fundo_sem_janela(monkeypatch)
    monkeypatch.setattr(estado, 'montar', lambda pasta: {'previas': {}, 'fontes': {}})
    monkeypatch.setattr(processo, 'opcoes_do_servidor', lambda pasta: {})

    def quebra(conteudo, **k):
        raise ValueError(SENTINELA)
    monkeypatch.setattr(servidor, 'ServidorTela', quebra)
    vistos = []
    codigo = processo.executar(job, avisar=_avisar_que_le_o_log(job, vistos))
    assert codigo == int(Codigo.ERRO_INTERNO)
    assert [v[0] for v in vistos] == ['recusado erro_interno']
    no_aviso = vistos[0][1]
    assert [x['evento'] for x in no_aviso] == ['tela_quebrou', 'tela_recusou']
    assert no_aviso[1]['motivo'] == 'erro_interno' and no_aviso[1]['excecao'] == 'ValueError'
    assert _log(job) == no_aviso
    _linha(job, 'tela_quebrou', 'vapt.tela.processo:_executar', 'ValueError', 'vapt/tela/processo.py')
    _sem_saida(capsys)
