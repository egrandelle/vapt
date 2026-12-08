# -*- coding: utf-8 -*-
"""O rastro das falhas engolidas no nucleo e na periferia do motor (0.23.1): job.nucleo, doctor, cli, arquivos,
chromium.aberto, chromium.navegador, cor e ds.silhueta.

Cada teste forca a excecao por monkeypatch e confere tres coisas: o retorno ou o efeito e o de antes (quando da, pela
mesma chamada com o rastro trocado por uma funcao que nao faz nada), a linha de rastro e que o texto sentinela da
mensagem, assim como o caminho absoluto, nunca chega ao arquivo. Nenhum teste abre o Chromium."""
import importlib.metadata
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from apoio.leitura import linhas_do_rastro, rastro_do_job
from vapt import __version__, rastro
from vapt.resultado import Codigo

SENTINELA = 'TEXTO-DA-PECA-123'
ARQUIVO_SEM_JOB = 'rastro.jsonl'
# o 'onde' de uma excecao pega neste arquivo segue a regra do rastro: __spec__.name, ou __name__ na falta dele
MODULO_DO_TESTE = getattr(globals().get('__spec__'), 'name', None) or __name__


# ------------------------------------------------------------------ apoio
def _job(tmp_path, nome='job'):
    """Pasta com estado.json: o rastro grava no log do job."""
    pasta = tmp_path / nome
    pasta.mkdir(parents=True)
    (pasta / 'estado.json').write_text('{}', encoding='utf-8')
    return pasta


def _sem_rastro(monkeypatch, funcao, *args, **kwargs):
    """A mesma chamada com o rastro desligado: o resultado de antes da 0.23.1."""
    with monkeypatch.context() as m:
        m.setattr(rastro, 'registrar', lambda *a, **k: None)
        return funcao(*args, **kwargs)


def _lancar(erro):
    def lancar(*args, **kwargs):
        raise erro
    return lancar


def _do_evento(linhas, evento):
    return [linha for linha in linhas if linha.get('evento') == evento]


def _uma(linhas, evento):
    achadas = _do_evento(linhas, evento)
    assert len(achadas) == 1, linhas
    return achadas[0]


def _todas(arquivo):
    """Todas as linhas JSON do arquivo, sem filtro (a linha sem traceback tem a lista de quadros vazia)."""
    arquivo = Path(arquivo)
    if not arquivo.is_file():
        return []
    return [json.loads(t) for t in arquivo.read_text(encoding='utf-8').splitlines() if t.strip()]


def _confere(linha, evento, onde, tipo, quadro_em=None):
    assert linha['evento'] == evento
    assert linha['onde'] == onde
    assert linha['tipo'] == tipo
    assert list(linha)[:4] == ['quando', 'evento', 'onde', 'tipo']
    assert list(linha)[-2:] == ['quadros', 'motor']
    quadros = linha['quadros']
    assert quadros
    assert all(isinstance(q, list) and len(q) == 3 and isinstance(q[0], str) and isinstance(q[1], int)
               and isinstance(q[2], str) for q in quadros)
    assert not any(Path(q[0]).is_absolute() for q in quadros)
    if quadro_em:
        assert any(q[0].startswith(quadro_em) for q in quadros), quadros


def _limpo(arquivo, *caminhos):
    """O sentinela e os caminhos absolutos nunca chegam ao arquivo (nem com as barras escapadas do JSON)."""
    arquivo = Path(arquivo)
    if not arquivo.is_file():
        return
    texto = arquivo.read_text(encoding='utf-8')
    assert SENTINELA not in texto
    for c in caminhos:
        assert str(c) not in texto
        assert json.dumps(str(c))[1:-1] not in texto


# ------------------------------------------------------------------ job.nucleo
def test_desfazer_criacao_que_nao_apaga_vai_ao_rastro_sem_job(tmp_path, rastro_sem_job, monkeypatch):
    from vapt.job import nucleo
    pasta = _job(tmp_path)
    (pasta / ('%s.psd' % SENTINELA)).write_bytes(b'8BPS')
    unlink_real = type(pasta).unlink

    def unlink(self, *a, **k):
        if pasta in self.parents:
            raise PermissionError(13, 'negado: %s' % SENTINELA, str(self))
        return unlink_real(self, *a, **k)
    monkeypatch.setattr(type(pasta), 'unlink', unlink)

    assert nucleo._desfazer_criacao(pasta, existia=False) is None
    # o efeito de antes: o que nao saiu fica, e a pasta tambem
    assert (pasta / 'estado.json').is_file() and (pasta / ('%s.psd' % SENTINELA)).is_file()
    # a pasta tem estado.json, mas o rastro recebe pasta None: o log do job some junto com ele
    assert not (pasta / 'log').exists()
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    linhas = linhas_do_rastro(arq)
    restos = _do_evento(linhas, 'resto_do_job_desfeito')
    assert len(restos) == 2
    for linha in restos:
        _confere(linha, 'resto_do_job_desfeito', 'vapt.job.nucleo:_desfazer_criacao', 'PermissionError',
                 'vapt/job/nucleo.py')
    # o rmdir da pasta que nao ficou vazia
    _confere(_uma(linhas, 'pasta_do_job_desfeito_ficou'), 'pasta_do_job_desfeito_ficou',
             'vapt.job.nucleo:_desfazer_criacao', 'OSError', 'vapt/job/nucleo.py')
    _limpo(arq, pasta, tmp_path)


def test_envelope_da_fase_ilegivel_vai_ao_log_do_job(tmp_path):
    from vapt.job import nucleo
    job = _job(tmp_path)
    saida = ('{ruim %s\n' % SENTINELA).encode('utf-8')
    assert nucleo.envelope_da_saida(saida, pasta=job) is None
    linha = _uma(rastro_do_job(job), 'envelope_da_fase_ilegivel')
    _confere(linha, 'envelope_da_fase_ilegivel', 'vapt.job.nucleo:envelope_da_saida', 'json.decoder.JSONDecodeError',
             'vapt/job/nucleo.py')
    _limpo(job / 'log' / 'eventos.jsonl', job, tmp_path)


def test_proxima_passa_a_pasta_do_job_ao_envelope_ilegivel(tmp_path, kv_psd, rastro_sem_job):
    from vapt.job import nucleo
    from vapt.job.fases import FASES_M1
    job = tmp_path / 'job'
    nucleo.criar(job, kv_psd, fases=FASES_M1)

    def executor(argv, pasta):
        for rel in FASES_M1[0].saidas:
            (pasta / rel).parent.mkdir(parents=True, exist_ok=True)
            (pasta / rel).write_text('{}', encoding='utf-8')
        return 0, ('linha solta\n{ruim %s\n' % SENTINELA).encode('utf-8'), b''
    r = nucleo.proxima(job, fases=FASES_M1, executor=executor)
    assert r.codigo == Codigo.OK
    linha = _uma(rastro_do_job(job), 'envelope_da_fase_ilegivel')
    _confere(linha, 'envelope_da_fase_ilegivel', 'vapt.job.nucleo:envelope_da_saida', 'json.decoder.JSONDecodeError',
             'vapt/job/nucleo.py')
    assert not _todas(rastro_sem_job / ARQUIVO_SEM_JOB)
    _limpo(job / 'log' / 'eventos.jsonl', job, tmp_path)


def test_envelope_da_saida_sem_pasta_continua_como_antes(tmp_path, rastro_sem_job):
    from vapt.job import nucleo
    envelope = {'esquema': 'envelope/1', 'comando': 'ler', 'codigo': 0}
    assert nucleo.envelope_da_saida((json.dumps(envelope) + '\n').encode('utf-8')) == envelope
    assert nucleo.envelope_da_saida(b'lixo\n{"esquema": "outro/1"}\n') is None
    assert not _todas(rastro_sem_job / ARQUIVO_SEM_JOB)
    # sem pasta, a linha ilegivel vai ao rastro sem job
    assert nucleo.envelope_da_saida(('{ruim %s\n' % SENTINELA).encode('utf-8')) is None
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    _uma(linhas_do_rastro(arq), 'envelope_da_fase_ilegivel')
    _limpo(arq, tmp_path)


def test_laudo_fora_do_contrato_no_preparo_deixa_rastro_e_o_resultado_igual(tmp_path, monkeypatch):
    from vapt.job import nucleo
    job = _job(tmp_path)
    (job / 'laudo').mkdir()
    (job / 'laudo' / 'laudo.json').write_text(json.dumps({'esquema': 'laudo/1', 'nome': SENTINELA}),
                                              encoding='utf-8')
    estado = {'fases': {}, 'job_id': 'ab' * 16, 'proxima': {'tipo': 'fim', 'fase': None, 'o_que_fazer': 'Pronto.'}}

    def chamar():
        return nucleo._resultado(json.loads(json.dumps(estado)), job, 'concluido', 0, None, [], [])
    antes = _sem_rastro(monkeypatch, chamar)
    assert not (job / 'log').exists()
    depois = chamar()
    assert depois == antes
    assert not any(k.startswith('preparo_') for k in depois.contagens)
    linha = _uma(rastro_do_job(job), 'laudo_fora_do_contrato_no_preparo')
    _confere(linha, 'laudo_fora_do_contrato_no_preparo', 'vapt.job.nucleo:_resultado', 'vapt.contratos.ErroContrato',
             'vapt/job/nucleo.py')
    _limpo(job / 'log' / 'eventos.jsonl', job, tmp_path)


# ------------------------------------------------------------------ doctor
def test_verificacao_que_quebrou_deixa_rastro_com_o_onde_do_try(tmp_path, rastro_sem_job, monkeypatch):
    from vapt import doctor
    try:
        raise RuntimeError('%s em %s' % (SENTINELA, tmp_path))
    except RuntimeError as e:
        erro = e
    antes = _sem_rastro(monkeypatch, doctor._quebrou, 'x', erro)
    depois = doctor._quebrou('x', erro)
    assert depois == antes and depois.situacao == 'falha' and 'RuntimeError' in depois.detalhe
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    linha = _uma(linhas_do_rastro(arq), 'verificacao_quebrou')
    nome = test_verificacao_que_quebrou_deixa_rastro_com_o_onde_do_try.__qualname__
    _confere(linha, 'verificacao_quebrou', '%s:%s' % (MODULO_DO_TESTE, nome), 'RuntimeError')
    assert linha['quadros'][0][2] == nome
    assert linha['motor'] == __version__
    _limpo(arq, tmp_path)


def test_verificacao_com_erro_nunca_lancado_usa_o_frame_do_quebrou(rastro_sem_job):
    from vapt import doctor
    v = doctor._quebrou('x', RuntimeError())
    assert v.situacao == 'falha'
    linha = _uma(_todas(rastro_sem_job / ARQUIVO_SEM_JOB), 'verificacao_quebrou')
    assert linha['onde'] == 'vapt.doctor:_quebrou'
    assert linha['tipo'] == 'RuntimeError'
    assert linha['quadros'] == []


# ------------------------------------------------------------------ cli
def _cli_com_comando_que_quebra(monkeypatch):
    from vapt import cli

    def comando_que_quebra(args):
        raise RuntimeError(SENTINELA)
    original = cli.montar_analisador

    def montar():
        p = original()
        sub = next(a for a in p._actions if a.dest == 'comando')
        t = sub.add_parser('teste-rastro')
        t.add_argument('--job', default=None)
        t.set_defaults(executar=comando_que_quebra, nome_comando='teste-rastro')
        return p
    monkeypatch.setattr(cli, 'montar_analisador', montar)
    return cli


def test_erro_interno_do_comando_vai_ao_log_do_job_e_o_envelope_fica_igual(tmp_path, capsys, monkeypatch):
    cli = _cli_com_comando_que_quebra(monkeypatch)
    job = _job(tmp_path)
    argv = ['--envelope', 'teste-rastro', '--job', str(job)]
    codigo_antes = _sem_rastro(monkeypatch, cli.principal, list(argv))
    antes = capsys.readouterr()
    assert not (job / 'log').exists()
    codigo = cli.principal(list(argv))
    depois = capsys.readouterr()
    assert codigo == codigo_antes == int(Codigo.ERRO_INTERNO)
    assert depois.out == antes.out and depois.err == antes.err == ''
    linhas = depois.out.strip().splitlines()
    assert len(linhas) == 1
    env = json.loads(linhas[0])
    assert env['codigo'] == int(Codigo.ERRO_INTERNO) and env['situacao'] == 'erro'
    assert env['o_que_fazer'] == ('Erro interno do motor (RuntimeError). Peça ao Claude para conferir a instalação '
                                  'do Vapt (/vapt:doctor); se o erro voltar, avise a Trezion.')
    assert SENTINELA not in depois.out
    linha = _uma(rastro_do_job(job), 'erro_interno_do_comando')
    _confere(linha, 'erro_interno_do_comando', 'vapt.cli:principal', 'RuntimeError', 'vapt/cli.py')
    _limpo(job / 'log' / 'eventos.jsonl', job, tmp_path)


def test_conferencia_dos_pacotes_que_quebra_deixa_rastro_sem_derrubar(tmp_path, monkeypatch):
    from vapt import cli
    from vapt.sugestao import pacote
    job = _job(tmp_path)
    monkeypatch.setattr(pacote, 'conferir_pacotes', _lancar(RuntimeError(SENTINELA)))
    args = SimpleNamespace(nome_comando='job proxima', pasta_job=str(job), pasta=None)
    assert cli._conferir_pacotes(args) is None
    linha = _uma(rastro_do_job(job), 'conferencia_dos_pacotes_quebrou')
    _confere(linha, 'conferencia_dos_pacotes_quebrou', 'vapt.cli:_conferir_pacotes', 'RuntimeError', 'vapt/cli.py')
    _limpo(job / 'log' / 'eventos.jsonl', job, tmp_path)


# ------------------------------------------------------------------ arquivos
def test_arquivo_que_nao_abre_na_conferencia_de_fonte_deixa_rastro(tmp_path, rastro_sem_job, monkeypatch):
    from vapt import arquivos
    caminho = tmp_path / ('%s.bin' % SENTINELA)
    caminho.write_bytes(b'\x00' * 64)

    def abrir(arquivo, *a, **k):
        raise PermissionError(13, 'negado: %s' % SENTINELA, str(arquivo))
    monkeypatch.setattr(arquivos, 'open', abrir, raising=False)
    assert arquivos.eh_arquivo_de_fonte(caminho) is False
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    linha = _uma(linhas_do_rastro(arq), 'arquivo_nao_abriu_na_conferencia_de_fonte')
    _confere(linha, 'arquivo_nao_abriu_na_conferencia_de_fonte', 'vapt.arquivos:eh_arquivo_de_fonte',
             'PermissionError', 'vapt/arquivos.py')
    _limpo(arq, caminho, tmp_path)


def test_arquivo_que_nao_existe_na_conferencia_de_fonte_nao_deixa_rastro(tmp_path, rastro_sem_job):
    from vapt import arquivos
    assert arquivos.eh_arquivo_de_fonte(tmp_path / 'nao-existe.bin') is False
    assert not _todas(rastro_sem_job / ARQUIVO_SEM_JOB)


# ------------------------------------------------------------------ chromium.aberto (sem Chromium)
# Os falsos de test_medida_quebras_aberto.py abrem o Chromium de verdade. Aqui o dono, o Playwright e o contexto sao
# falsos minimos: o fio roda no proprio teste (run chamado direto, sem start), e nada abre processo.
def _dono(chamadas):
    return SimpleNamespace(amarrar=lambda: True, pasta_temp=None,
                           _contar=lambda chave: chamadas.append(('contar', chave)),
                           _falhou_abertura=lambda: chamadas.append('falhou_abertura'),
                           _abriu=lambda: chamadas.append('abriu'),
                           _desligar=lambda: chamadas.append('desligar'),
                           _registrar_fecho=lambda *a: chamadas.append('fecho'))


def _rodar_no_fio(fio, funcao):
    from vapt.chromium import aberto as ab
    pedido = ab._Pedido(funcao)
    fio.fila.put(pedido)
    fio.fila.put(None)
    fio.run()
    assert pedido.feito.is_set()
    return pedido


def test_pedido_do_aberto_que_quebra_deixa_rastro_e_volta_o_erro(tmp_path, rastro_sem_job):
    from vapt.chromium import aberto as ab
    erro = ValueError(SENTINELA)
    pedido = _rodar_no_fio(ab._Fio(_dono([])), _lancar(erro))
    assert pedido.erro is erro and pedido.resposta is None
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    linha = _uma(linhas_do_rastro(arq), 'pedido_do_aberto_quebrou')
    _confere(linha, 'pedido_do_aberto_quebrou', 'vapt.chromium.aberto:_Fio.run', 'ValueError',
             'vapt/chromium/aberto.py')
    _limpo(arq, tmp_path)


def test_pedido_do_aberto_com_erro_do_navegador_nao_registra_de_novo(rastro_sem_job):
    from vapt.chromium import aberto as ab
    from vapt.chromium import navegador
    erro = navegador.ErroNavegador(SENTINELA)
    pedido = _rodar_no_fio(ab._Fio(_dono([])), _lancar(erro))
    assert pedido.erro is erro
    assert not _do_evento(_todas(rastro_sem_job / ARQUIVO_SEM_JOB), 'pedido_do_aberto_quebrou')


def test_aberto_que_nao_abre_registra_a_excecao_original(tmp_path, rastro_sem_job, monkeypatch):
    from vapt.chromium import aberto as ab
    from vapt.chromium import navegador
    chamadas, parado = [], []
    monkeypatch.setattr(ab, 'apontar_playwright', lambda: None)
    monkeypatch.setattr(navegador, 'perfil_tela', _lancar(RuntimeError(SENTINELA)))
    fio = ab._Fio(_dono(chamadas))
    fio.pw = SimpleNamespace(stop=lambda: parado.append(True))
    with pytest.raises(navegador.ErroNavegador) as info:
        fio._abrir()
    # o efeito de antes: a mensagem fixa, sem a causa, o fio sai e conta a abertura que falhou
    assert str(info.value) == 'O Chromium aberto da tela não abriu.'
    assert info.value.__cause__ is None and info.value.__suppress_context__
    assert fio.sair and fio.pw is None and parado == [True] and chamadas == ['falhou_abertura']
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    linha = _uma(linhas_do_rastro(arq), 'aberto_nao_abriu')
    _confere(linha, 'aberto_nao_abriu', 'vapt.chromium.aberto:_Fio._abrir', 'RuntimeError', 'vapt/chromium/aberto.py')
    _limpo(arq, tmp_path)


def test_aberto_que_nao_mede_registra_uma_vez_so(tmp_path, rastro_sem_job):
    from vapt.chromium import aberto as ab
    from vapt.chromium import navegador
    chamadas = []
    fio = ab._Fio(_dono(chamadas))
    fio.ctx = SimpleNamespace(browser=SimpleNamespace(new_context=_lancar(RuntimeError(SENTINELA))),
                              close=lambda: chamadas.append('ctx_fechado'))
    pedido = ab._Pedido(lambda f: f.medir('http://127.0.0.1:1/', [], [], []))
    fio.fila.put(pedido)
    fio.run()  # o fio que caiu sai do laco sozinho
    assert isinstance(pedido.erro, navegador.ErroNavegador)
    assert str(pedido.erro) == 'O Chromium aberto da tela não mediu.'
    assert fio.caiu and ('contar', 'quedas') in chamadas and 'ctx_fechado' in chamadas
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    linhas = linhas_do_rastro(arq)
    _confere(_uma(linhas, 'aberto_nao_mediu'), 'aberto_nao_mediu', 'vapt.chromium.aberto:_Fio.medir', 'RuntimeError',
             'vapt/chromium/aberto.py')
    assert not _do_evento(linhas, 'pedido_do_aberto_quebrou')
    _limpo(arq, tmp_path)


# ------------------------------------------------------------------ chromium.navegador
def test_versao_do_playwright_ilegivel_deixa_rastro(rastro_sem_job, monkeypatch):
    from vapt.chromium import navegador
    monkeypatch.setattr(importlib.metadata, 'version', _lancar(RuntimeError(SENTINELA)))
    assert navegador.versao_playwright() is None
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    _confere(_uma(linhas_do_rastro(arq), 'versao_do_playwright_ilegivel'), 'versao_do_playwright_ilegivel',
             'vapt.chromium.navegador:versao_playwright', 'RuntimeError', 'vapt/chromium/navegador.py')
    _limpo(arq)


def test_pasta_temporaria_que_nao_lista_deixa_rastro(tmp_path, rastro_sem_job, monkeypatch):
    from vapt.chromium import navegador
    base = tmp_path / 'temp'
    base.mkdir()
    monkeypatch.setattr(type(base), 'glob', _lancar(OSError(SENTINELA)))
    assert navegador.varrer_orfaos(base) == {'removidas': 0, 'nao_removidas': 0, 'mantidas': 0}
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    _confere(_uma(linhas_do_rastro(arq), 'pasta_temporaria_nao_listada'), 'pasta_temporaria_nao_listada',
             'vapt.chromium.navegador:varrer_orfaos', 'OSError', 'vapt/chromium/navegador.py')
    _limpo(arq, base, tmp_path)


# ------------------------------------------------------------------ cor
def test_versao_do_littlecms_ilegivel_deixa_rastro(rastro_sem_job, monkeypatch):
    from vapt import cor
    monkeypatch.setattr(cor.features, 'version', _lancar(RuntimeError(SENTINELA)))
    assert cor.versao_lcms() is None
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    _confere(_uma(linhas_do_rastro(arq), 'versao_do_littlecms_ilegivel'), 'versao_do_littlecms_ilegivel',
             'vapt.cor:versao_lcms', 'RuntimeError', 'vapt/cor/__init__.py')
    _limpo(arq)


def test_conversao_da_cor_fora_do_contrato_deixa_rastro_e_vira_perfil_ilegivel(tmp_path, rastro_sem_job):
    from vapt import cor
    icc = tmp_path / ('%s.icc' % SENTINELA)
    icc.write_bytes(b'perfil falso' * 8)
    pasta_trabalho = tmp_path / 't'

    def executar_isolado(cmd, orcamento, tempo_s, trabalho, **k):
        saida = Path(cmd[7])
        (saida / 'conversao.json').write_text(json.dumps({'esquema': SENTINELA, 'perfil': SENTINELA}),
                                              encoding='utf-8')
        return SimpleNamespace(situacao='ok', codigo=0)
    plat = SimpleNamespace(interpretador=lambda: sys.executable, executar_isolado=executar_isolado)
    conv = cor.converter_isolado(icc, cor.parametros(), [{'modelo': 'rgb', 'valores': [10, 20, 30]}],
                                 pasta_trabalho, plat=plat)
    assert conv.tratamento == cor.TRATAMENTO_ILEGIVEL and conv.motivo == cor.MOTIVO_FILHO['bug']
    assert conv.perfil is None and not pasta_trabalho.exists()
    arq = rastro_sem_job / ARQUIVO_SEM_JOB
    _confere(_uma(linhas_do_rastro(arq), 'conversao_da_cor_fora_do_contrato'), 'conversao_da_cor_fora_do_contrato',
             'vapt.cor:converter_isolado', 'vapt.contratos.ErroContrato', 'vapt/cor/__init__.py')
    _limpo(arq, icc, tmp_path)


# ------------------------------------------------------------------ ds.silhueta
def test_silhueta_do_filho_fora_do_contrato_grava_e_a_ausente_nao(tmp_path, monkeypatch):
    from vapt.ds import silhueta
    job = _job(tmp_path)
    ruim, ausente = 'aa' * 32, 'bb' * 32
    assets = job / 'laudo' / 'assets'
    assets.mkdir(parents=True)
    for sha in (ruim, ausente):
        (assets / ('%s.png' % sha)).write_bytes(b'\x89PNG' + b'\x00' * 16)
    pedidas = {sha: {'origem_alfa': silhueta.ORIGEM_ALFA_CAMADA, 'dims': [4, 4],
                     'camadas': [{'layer_id': 1, 'caixa_asset': [0, 0, 4, 4]}]} for sha in (ruim, ausente)}
    monkeypatch.setattr(silhueta, 'candidatas', lambda estrutura: json.loads(json.dumps(pedidas)))

    def executar_isolado(cmd, orcamento, tempo_s, trabalho, **k):
        # o filho deixa um JSON fora do contrato para a primeira e nenhum para a segunda (asset ilegivel no filho)
        saida = Path(cmd[7])
        (saida / ('%s.json' % ruim)).write_text(json.dumps({'esquema': 'silhueta/1', 'sha256': SENTINELA}),
                                                encoding='utf-8')
        return SimpleNamespace(situacao='ok', codigo=0)
    plat = SimpleNamespace(interpretador=lambda: sys.executable, executar_isolado=executar_isolado)
    estrutura = {'origem': {'sha256': 'cc' * 32}, 'camadas': []}
    esperado = {'pedidas': 2, 'gravadas': 0, 'motivo': None,
                'sem_silhueta': [{'sha256': ruim, 'motivo': 'asset ilegível no preparo'},
                                 {'sha256': ausente, 'motivo': 'asset ilegível no preparo'}]}
    assert _sem_rastro(monkeypatch, silhueta.preparar, job, estrutura, plat=plat) == esperado
    assert not (job / 'log').exists()
    assert silhueta.preparar(job, estrutura, plat=plat) == esperado
    assert not (job / 'ds' / '.trabalho-silhueta').exists()
    linhas = rastro_do_job(job)
    _confere(_uma(linhas, 'silhueta_do_filho_fora_do_contrato'), 'silhueta_do_filho_fora_do_contrato',
             'vapt.ds.silhueta:preparar', 'vapt.contratos.ErroContrato', 'vapt/ds/silhueta.py')
    _limpo(job / 'log' / 'eventos.jsonl', job, tmp_path)
