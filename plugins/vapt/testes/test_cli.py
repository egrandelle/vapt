# -*- coding: utf-8 -*-
"""CLI: subcomandos registrados pelos componentes, modo humano e envelope de saida."""
import json
import subprocess
import sys

import pytest

from vapt import cli, contratos
from vapt.resultado import PEDIDOS, Codigo, Resultado


def rodar(*argumentos, cwd=None):
    proc = subprocess.run([sys.executable, '-I', '-B', '-m', 'vapt', *argumentos], capture_output=True, cwd=cwd)
    return proc.returncode, proc.stdout.decode('utf-8'), proc.stderr.decode('utf-8')


def envelope_de(saida):
    linhas = saida.strip().splitlines()
    assert len(linhas) == 1, 'o envelope tem de ser uma linha so: %r' % saida
    dados = json.loads(linhas[0])
    contratos.validar(dados, 'envelope/1')
    return dados


class _ArgsDoComando:
    """Os argumentos que a CLI entrega a _executar: o nome do comando e o handler. Sem pasta do job, a conferencia dos
    pacotes nao roda."""

    def __init__(self, nome, executar):
        self.nome_comando = nome
        self.executar = executar


def test_a_cli_grava_o_pacote_do_modelo_so_depois_do_ler_do_job(tmp_path, monkeypatch):
    from vapt.sugestao import pacote
    gravados = []
    monkeypatch.setattr(pacote, 'gravar_pacote', lambda pasta: gravados.append(pasta))
    do_job = Resultado(comando='ler', fase='ler', pasta_job=tmp_path)
    assert cli._executar(_ArgsDoComando('ler', lambda a: do_job)) is do_job
    assert gravados == [tmp_path]
    # a leitura avulsa e a recusa da entrada nao tem fase; o job proxima repassa a fase ler da leitura e nao grava
    for nome, r in (('ler', Resultado(comando='ler')),
                    ('ler', Resultado(comando='ler', codigo=int(Codigo.RECUSADO), situacao='recusado')),
                    ('job proxima', do_job)):
        cli._executar(_ArgsDoComando(nome, lambda a, r=r: r))
    assert gravados == [tmp_path]


def test_o_ler_que_levanta_nao_grava_e_a_falha_do_pacote_derruba_o_ler(tmp_path, monkeypatch):
    from vapt.sugestao import pacote
    conferidas, gravados = [], []
    monkeypatch.setattr(cli, '_conferir_pacotes', lambda a: conferidas.append(a.nome_comando))
    monkeypatch.setattr(pacote, 'gravar_pacote', lambda pasta: gravados.append(pasta))

    def levanta(_a):
        raise ValueError('leitura')
    with pytest.raises(ValueError):
        cli._executar(_ArgsDoComando('ler', levanta))
    assert gravados == [] and conferidas == ['ler', 'ler']

    def quebra(_pasta):
        raise RuntimeError('pacote')
    monkeypatch.setattr(pacote, 'gravar_pacote', quebra)
    with pytest.raises(RuntimeError):
        cli._executar(_ArgsDoComando('ler', lambda a: Resultado(comando='ler', fase='ler', pasta_job=tmp_path)))
    # a conferencia do fim roda mesmo com a falha, como em todo comando
    assert conferidas == ['ler', 'ler', 'ler', 'ler']


def test_o_pacote_do_modelo_e_gravado_antes_da_conferencia_do_fim(tmp_path, monkeypatch):
    """A conferencia do fim olha o pacote que o ler acabou de gravar: confere, le, grava, confere."""
    from vapt.sugestao import pacote
    passos = []
    monkeypatch.setattr(cli, '_conferir_pacotes', lambda a: passos.append('confere'))
    monkeypatch.setattr(pacote, 'gravar_pacote', lambda pasta: passos.append('grava'))

    def ler(_a):
        passos.append('le')
        return Resultado(comando='ler', fase='ler', pasta_job=tmp_path)
    cli._executar(_ArgsDoComando('ler', ler))
    assert passos == ['confere', 'le', 'grava', 'confere']


def test_versao_e_ajuda():
    codigo, saida, _ = rodar('--version')
    assert codigo == 0 and saida.startswith('vapt ')
    codigo, saida, _ = rodar('--help')
    assert codigo == 0
    for comando in ('job', 'ler', 'regressao', 'doctor', 'limites', 'fontes'):
        assert comando in saida


def test_job_criar_e_proxima_pela_cli(tmp_path, kv_psd):
    job = tmp_path / 'job'
    codigo, saida, _ = rodar('job', 'criar', str(job), '--psd', str(kv_psd))
    assert codigo == 0 and 'O QUE FAZER' in saida
    codigo, saida, _ = rodar('--envelope', 'job', 'estado', str(job))
    env = envelope_de(saida)
    assert 'modo_dados' not in env and env['fase'] == 'ler' and codigo == 0
    assert len(env['ids']['job_id']) == 32


def test_job_criar_sem_modo_nem_teto(tmp_path, kv_psd):
    """Decisão 229: o job criar não tem modo nem teto. O envelope não traz modo_dados e o estado não guarda os
    campos de modo."""
    job = tmp_path / 'job'
    codigo, saida, _ = rodar('--envelope', 'job', 'criar', str(job), '--kv', str(kv_psd))
    env = envelope_de(saida)
    assert codigo == 0 and env['codigo'] == 0 and 'modo_dados' not in env
    estado = contratos.ler(job / 'estado.json', 'estado/1')
    assert 'modo_dados' not in estado and 'teto_modo_dados' not in estado
    args = cli.montar_analisador().parse_args(['job', 'criar', 'p', '--kv', 'x.psd'])
    assert not hasattr(args, 'modo_dados') and not hasattr(args, 'teto_modo_dados')


def test_envelope_nao_ecoa_argumentos_nem_traceback(tmp_path):
    marcador = 'NOME-DE-CLIENTE-NO-CAMINHO'
    codigo, saida, erro = rodar('--envelope', 'job', 'criar', str(tmp_path / marcador))
    env = envelope_de(saida)
    assert codigo == Codigo.USO and env['situacao'] == 'erro'
    assert marcador not in saida and marcador not in erro
    codigo, saida, erro = rodar('--envelope', 'job', 'estado', str(tmp_path / marcador))
    env = envelope_de(saida)
    assert env['codigo'] == Codigo.RECUSADO and marcador not in saida + erro
    codigo, saida, _ = rodar('--envelope', 'comando-que-nao-existe')
    assert envelope_de(saida)['codigo'] == Codigo.USO


def test_envelope_sem_job_corta_conteudo(capsys, monkeypatch):
    def comando_falso(args):
        return Resultado(comando='teste', conteudo={'camadas': [{'layer_id': 1, 'nome': 'NOME-SECRETO'}]},
                         contagens={'camadas': 1})
    analisador_original = cli.montar_analisador

    def montar():
        p = analisador_original()
        sub = next(a for a in p._actions if a.dest == 'comando')
        sub.add_parser('teste').set_defaults(executar=comando_falso, nome_comando='teste')
        return p
    monkeypatch.setattr(cli, 'montar_analisador', montar)
    codigo = cli.principal(['--envelope', 'teste'])
    saida = capsys.readouterr().out
    env = envelope_de(saida)
    assert codigo == 0 and 'modo_dados' not in env and 'conteudo' not in env
    assert 'NOME-SECRETO' not in saida


def test_envelope_minimo_sem_modo_e_sem_conteudo(tmp_path):
    """O envelope de quando o módulo de envelope falta não tem modo_dados nem conteúdo, mesmo com job."""
    r = Resultado(comando='teste', pasta_job=tmp_path, conteudo={'camadas': [{'layer_id': 1, 'nome': 'NOME-SECRETO'}]},
                  contagens={'camadas': 1})
    env = cli.envelope_minimo(r)
    contratos.validar(env, 'envelope/1')
    assert 'modo_dados' not in env and 'conteudo' not in env
    assert 'NOME-SECRETO' not in json.dumps(env)
    assert not hasattr(cli, '_modo_do_resultado') and not hasattr(cli, 'CONFEREM_O_MODO')
    assert cli.CONFEREM_OS_PACOTES['ler'] == ('job',)


def test_envelope_minimo_leva_pede_como_o_modulo_de_envelope():
    from vapt.sugestao import envelope
    for pede in PEDIDOS:
        r = Resultado(comando='teste', pede=pede)
        env = cli.envelope_minimo(r)
        contratos.validar(env, 'envelope/1')
        assert list(env)[-2:] == ['segredos_bloqueados', 'pede'] and env['pede'] == pede
        assert env == envelope.campos_fixos(r)
    r = Resultado(comando='teste')
    assert 'pede' not in cli.envelope_minimo(r)
    r.pede = 'x'  # trocado depois do construtor, que recusa
    assert 'pede' not in cli.envelope_minimo(r)


def _com_comando_teste(monkeypatch, executar):
    analisador_original = cli.montar_analisador

    def montar():
        p = analisador_original()
        sub = next(a for a in p._actions if a.dest == 'comando')
        sub.add_parser('teste').set_defaults(executar=executar, nome_comando='teste')
        return p
    monkeypatch.setattr(cli, 'montar_analisador', montar)


def test_erro_interno_pede_doctor_e_o_erro_de_argumento_sai_sem_pede(capsys, monkeypatch):
    def quebra(args):
        raise RuntimeError('quebrou')
    _com_comando_teste(monkeypatch, quebra)
    codigo = cli.principal(['--envelope', 'teste'])
    env = envelope_de(capsys.readouterr().out)
    assert codigo == int(Codigo.ERRO_INTERNO) == env['codigo'] and env['situacao'] == 'erro'
    assert env['pede'] == 'doctor' and list(env)[-1] == 'pede'
    assert env['o_que_fazer'].startswith('Erro interno do motor (RuntimeError).')
    for argv in (['--envelope', 'teste', '--opcao-que-nao-existe'], ['--envelope', 'comando-que-nao-existe']):
        codigo = cli.principal(argv)
        env = envelope_de(capsys.readouterr().out)
        assert codigo == int(Codigo.USO) == env['codigo'] and 'pede' not in env
    codigo = cli.principal(['--envelope', '--help'])
    env = envelope_de(capsys.readouterr().out)
    assert codigo == 0 == env['codigo'] and 'pede' not in env


def test_pede_da_recusa_da_tela_segue_o_texto(tmp_path):
    """O pede de cada motivo bate com o que o texto ao DA pede: seguir o job ou conferir a instalacao (doctor)."""
    from vapt import tela
    assert set(tela.PEDE_DA_RECUSA) <= set(tela.O_QUE_FAZER_RECUSA)
    for motivo, texto in tela.O_QUE_FAZER_RECUSA.items():
        if tela._SEGUIR_E_REABRIR in texto:
            esperado = 'seguir_job'
        elif tela._DOCTOR in texto:
            esperado = 'doctor'
        else:
            esperado = None
        assert tela.PEDE_DA_RECUSA.get(motivo) == esperado, motivo
        r = tela._recusa(tmp_path, motivo)
        assert r.pede == esperado and r.o_que_fazer == texto and r.contagens == {'recusa_%s' % motivo: 1}
    for sem_pede in ('nao_e_job', 'job_ocupado', 'briefing_invalido', 'entrada_alterada_fora_do_motor', 'uso'):
        assert sem_pede not in tela.PEDE_DA_RECUSA
    # o motivo que o fundo nao conhece vale como erro_interno, como o texto
    r = tela._recusa(tmp_path, 'motivo_que_nao_existe')
    assert r.pede == 'doctor' and r.o_que_fazer == tela.O_QUE_FAZER_RECUSA['erro_interno']


def test_tela_abrir_sem_job_sai_sem_pede_e_sem_janela_pede_doctor(tmp_path, capsys, monkeypatch):
    from vapt import tela

    def soltar(argv):
        raise AssertionError('o fundo nao pode ser solto')
    monkeypatch.setattr(tela, '_soltar', soltar)
    codigo = cli.principal(['--envelope', 'tela', 'abrir', '--job', str(tmp_path)])
    env = envelope_de(capsys.readouterr().out)
    assert codigo == int(Codigo.USO) == env['codigo'] and 'pede' not in env
    assert env['o_que_fazer'] == tela.O_QUE_FAZER_RECUSA['nao_e_job']
    job = tmp_path / 'job'
    job.mkdir()
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    monkeypatch.setattr(tela, '_janela_presente', lambda: False)
    codigo = cli.principal(['--envelope', 'tela', 'abrir', '--job', str(job)])
    env = envelope_de(capsys.readouterr().out)
    assert codigo == int(Codigo.RECUSADO) == env['codigo'] and env['pede'] == 'doctor'
    assert env['contagens'] == {'recusa_sem_chromium_com_janela': 1}


def test_componente_ausente_vira_nao_disponivel(capsys, monkeypatch):
    monkeypatch.setattr(cli, 'COMPONENTES', cli.COMPONENTES + (('vapt.componente_inexistente', ('fantasma',)),))
    codigo = cli.principal(['fantasma'])
    assert codigo == Codigo.NAO_DISPONIVEL
    assert 'não está disponível' in capsys.readouterr().out


def test_fase_ler_sem_o_leitor_falha_com_codigo_de_fase(tmp_path, kv_psd, monkeypatch):
    """Sem o modulo do leitor, "ler --job" responde 9 (e a fase do job, que exige codigo 0, falha)."""
    monkeypatch.setattr(cli, 'COMPONENTES', tuple(c for c in cli.COMPONENTES if c[0] != 'vapt.leitor')
                        + (('vapt.leitor_inexistente', ('ler',)),))
    assert cli.principal(['ler', '--job', str(tmp_path)]) == Codigo.NAO_DISPONIVEL


def test_job_criar_aceita_kv(tmp_path, kv_psd):
    """--kv e sinonimo de --psd."""
    args = cli.montar_analisador().parse_args(['job', 'criar', 'p', '--kv', 'x.psd'])
    assert args.psd == 'x.psd'
    args = cli.montar_analisador().parse_args(['job', 'criar', 'p', '--psd', 'x.psd'])
    assert args.psd == 'x.psd'


def test_opcoes_de_modo_e_de_teto_sairam_e_dao_erro_de_uso(tmp_path, kv_psd):
    """Decisão 229: --teto-modo-dados e job criar --modo-dados saíram. Quem ainda passa as opções recebe o erro de
    uso, sem conteúdo e sem criar a pasta do job."""
    job = tmp_path / 'p'
    chamadas = (('--envelope', '--teto-modo-dados', 'a', 'doctor'),
                ('--envelope', 'job', 'criar', str(job), '--kv', str(kv_psd), '--modo-dados', 'c'),
                ('--envelope', '--teto-modo-dados', 'b', 'job', 'criar', str(job), '--kv', str(kv_psd)),
                ('--envelope', 'job', 'criar', str(job), '--kv', str(kv_psd), '--teto-modo-dados', 'c'))
    for argumentos in chamadas:
        codigo, saida, _ = rodar(*argumentos)
        env = envelope_de(saida)
        assert codigo == int(Codigo.USO) == env['codigo'] and env['situacao'] == 'erro'
        assert 'conteudo' not in env and 'modo_dados' not in env
        assert not job.exists()


def test_job_proxima_repassa_o_envelope_da_fase(tmp_path, kv_psd):
    """A fase roda com --envelope, e o job proxima repassa contagens, ids, numeros e conteudo dela."""
    from vapt.job import nucleo
    job = tmp_path / 'job'
    nucleo.criar(job, kv_psd)
    linha = json.dumps({'esquema': 'envelope/1', 'comando': 'ler', 'fase': 'ler',
                        'situacao': 'ok', 'codigo': 0, 'o_que_fazer': None, 'contagens': {'camadas': 2},
                        'ids': {'arquivo_sha256': 'ab' * 32}, 'numeros': {'tempo_s': 1.5},
                        'conteudo': {'camadas': [{'layer_id': 1, 'nome': 'n', 'tipo': 'texto', 'situacao': 'lida',
                                                  'textos': ['t']}]}, 'segredos_bloqueados': 0})

    def executor(argv, pasta):
        assert '--envelope' in argv and argv.index('--envelope') < argv.index('ler')
        for saida in ('laudo/laudo.json', 'sugestoes/pacote-modelo.json'):
            (pasta / saida).parent.mkdir(parents=True, exist_ok=True)
            (pasta / saida).write_text('{}', encoding='utf-8')
        return 0, (linha + '\n').encode('utf-8'), b''
    r = nucleo.proxima(job, executor=executor)
    assert r.codigo == 0 and r.contagens['camadas'] == 2 and r.contagens['codigo_da_fase'] == 0
    assert r.ids['arquivo_sha256'] == 'ab' * 32 and r.ids['job_id']
    assert r.numeros['tempo_s'] == 1.5 and r.conteudo['camadas'][0]['layer_id'] == 1
    assert nucleo.envelope_da_saida(b'lixo\n{"esquema": "outro/1"}\n') is None


def test_modo_humano_mostra_aviso_de_segredo(capsys, monkeypatch):
    chave = 'AKIA' + 'B' * 16

    def comando_falso(args):
        return Resultado(comando='teste', conteudo={'camadas': [{'layer_id': 7, 'nome': chave, 'tipo': 'texto',
                                                                 'situacao': 'lida', 'textos': []}]})
    analisador_original = cli.montar_analisador

    def montar():
        p = analisador_original()
        sub = next(a for a in p._actions if a.dest == 'comando')
        sub.add_parser('teste').set_defaults(executar=comando_falso, nome_comando='teste')
        return p
    monkeypatch.setattr(cli, 'montar_analisador', montar)
    assert cli.principal(['teste']) == 0
    saida = capsys.readouterr().out
    assert chave not in saida and 'A camada 7' in saida


def test_limites_pela_cli():
    codigo, saida, _ = rodar('limites')
    assert codigo == 0 and 'prova_pixel.limiar_diferenca' in saida


# ------------------------------------------------------------------ --biblioteca: saiu na 0.20.1
# A biblioteca da agencia saiu na 0.19.0 (nº213). A opcao global --biblioteca, aceita e ignorada na 0.19.x e na 0.20.0,
# saiu na 0.20.1 (nº213, 3; nº223): a linha antiga de uma skill em cache recebe o erro de uso, sem o valor no envelope.
VALORES_ANTIGOS_DA_BIBLIOTECA = ('C:/agencia/biblioteca-secreta', '', '${user_config.biblioteca_agencia}')


def test_biblioteca_e_opcao_desconhecida_no_analisador(capsys):
    import pytest
    # fora do modo envelope (o conftest o desliga em cada teste), o erro de uso do argparse
    for valor in VALORES_ANTIGOS_DA_BIBLIOTECA:
        with pytest.raises(SystemExit) as erro:
            cli.montar_analisador().parse_args(['--biblioteca', valor, 'doctor'])
        assert erro.value.code == 2
    capsys.readouterr()
    assert '--biblioteca' not in cli.montar_analisador().format_help()


def test_biblioteca_no_envelope_da_erro_de_uso_sem_o_valor(capsys):
    for valor in VALORES_ANTIGOS_DA_BIBLIOTECA:
        codigo = cli.principal(['--envelope', '--biblioteca', valor, 'doctor'])
        linha = capsys.readouterr().out.strip().splitlines()[-1]
        env = envelope_de(linha)
        assert codigo == int(Codigo.USO) == env['codigo'] and env['situacao'] == 'erro'
        assert 'biblioteca-secreta' not in linha and 'user_config' not in linha


def test_comando_do_filho_nao_recebe_biblioteca(tmp_path):
    import inspect

    from vapt import tela
    assert list(inspect.signature(tela.comando_do_filho).parameters) == ['pasta']
    argv = tela.comando_do_filho(tmp_path)
    assert '--biblioteca' not in argv and '--teto' not in argv


def test_tela_abrir_com_biblioteca_e_recusada_sem_soltar_o_fundo(tmp_path, capsys, monkeypatch):
    from vapt import tela
    from vapt.job import nucleo
    job = tmp_path / 'job'
    job.mkdir()
    (job / nucleo.ARQUIVO_ESTADO).write_text('{}', encoding='utf-8')
    pedidos = []

    class Saida:
        def close(self):
            pass

    class Proc:
        stdout = Saida()

    monkeypatch.setattr(tela, '_janela_presente', lambda: True)
    monkeypatch.setattr(tela, '_soltar', lambda argv: pedidos.append(argv) or Proc())
    monkeypatch.setattr(tela, '_ler_aviso', lambda proc, espera: 'pronto')
    codigo = cli.principal(['--envelope', 'tela', 'abrir', '--job', str(job)])
    capsys.readouterr()
    assert codigo == 0 and len(pedidos) == 1
    assert '--biblioteca' not in pedidos[0] and '--teto' not in pedidos[0]
    antiga = ['--biblioteca', str(tmp_path / 'biblioteca-secreta')]
    codigo = cli.principal(['--envelope', *antiga, 'tela', 'abrir', '--job', str(job)])
    linha = capsys.readouterr().out.strip().splitlines()[-1]
    assert codigo == int(Codigo.USO) and 'biblioteca-secreta' not in linha
    assert len(pedidos) == 1
