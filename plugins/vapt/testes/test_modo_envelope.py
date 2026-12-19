# -*- coding: utf-8 -*-
"""O modo envelope mora em vapt.modo_envelope, na camada 0, e a CLI e o humano o leem de la.

Cada fase do job roda como "python -I -B -m vapt --envelope ..." num processo novo, e humano recusa render, aprovar e
entregar nesse modo. Guardas:
  - o estado: desligado num processo novo, definir grava ligado e desligado, ativo devolve sempre um bool;
  - humano._modo_envelope devolve o que o modulo diz; console_interativo, ambiente_da_tela, exigir e os atos
    recusam com 'modo_envelope' quando ligado e deixam de recusar por esse motivo quando desligado;
  - a CLI grava o valor em cada chamada, e o analisador so levanta no modo envelope;
  - o conftest leva o modo a desligado no inicio e no fim de cada teste, e o reset do fim vale para um fixture de
    modulo (sessao do pytest a parte);
  - nenhuma segunda definicao nem acesso pela classe da CLI (AST), e humano, specs/modelo e job nao importam a CLI nem
    a sugestao (AST, qualquer forma de import), com o detector provado numa arvore plantada;
  - o modulo importa so a biblioteca padrao, e em processo novo nao carrega a CLI, o humano, os contratos nem o
    jsonschema;
  - o portao inteiro, num processo novo: o ato recusado e o comando liberado.
"""
import ast
import json
import os
import subprocess
import sys
import types
from pathlib import Path

import pytest

from apoio.disparo import ambiente_limpo
from apoio.job import PASTA_MOTOR, PASTA_PACOTE
from vapt import cli, humano, modo_envelope
from vapt.resultado import Codigo, Resultado


class _Tty:
    def isatty(self):
        return True


def _console_de_pessoa(mp):
    """Um console de verdade de uma pessoa: sem variavel do Claude nem marca do painel, console do sistema ok, isatty
    nos dois e cadeia de pais sem o Claude."""
    ambiente_limpo(mp)
    mp.setattr(humano, '_console_do_sistema', lambda: (True, None))
    mp.setattr(humano, '_ancestrais', lambda: ('powershell.exe', 'explorer.exe'))
    mp.setattr(humano, 'sys', types.SimpleNamespace(stdin=_Tty(), stdout=_Tty()))


def _com_comando_teste(monkeypatch, executar):
    analisador_original = cli.montar_analisador

    def montar():
        p = analisador_original()
        sub = next(a for a in p._actions if a.dest == 'comando')
        sub.add_parser('teste').set_defaults(executar=executar, nome_comando='teste')
        return p
    monkeypatch.setattr(cli, 'montar_analisador', montar)


# ------------------------------------------------------------------ o estado
SONDA = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from vapt import modo_envelope
padrao = modo_envelope.ativo()
modo_envelope.definir(True)
ligado = modo_envelope.ativo()
modo_envelope.definir(False)
print(json.dumps({'padrao': padrao, 'ligado': ligado, 'desligado': modo_envelope.ativo(),
                  'modulos': sorted(n for n in sys.modules if n == 'vapt' or n.startswith(('vapt.', 'jsonschema')))}))
'''


def _sonda():
    r = subprocess.run([sys.executable, '-I', '-B', '-c', SONDA, str(PASTA_MOTOR)], capture_output=True, text=True,
                       encoding='utf-8', timeout=120)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout.strip().splitlines()[-1])


def test_num_processo_novo_o_modo_comeca_desligado_e_grava_os_dois_valores():
    sonda = _sonda()
    assert (sonda['padrao'], sonda['ligado'], sonda['desligado']) == (False, True, False)


def test_importar_o_modulo_nao_carrega_cli_humano_contratos_nem_jsonschema():
    assert _sonda()['modulos'] == ['vapt', 'vapt.modo_envelope']


def test_definir_grava_o_valor_ligado_ou_desligado():
    assert modo_envelope.ativo() is False
    modo_envelope.definir(True)
    assert modo_envelope.ativo() is True
    modo_envelope.definir(False)
    assert modo_envelope.ativo() is False
    modo_envelope.definir(True)
    modo_envelope.definir(True)
    assert modo_envelope.ativo() is True


@pytest.mark.parametrize('valor, esperado', [(1, True), ('x', True), (0, False), ('', False), (None, False)])
def test_ativo_devolve_sempre_um_bool(valor, esperado):
    modo_envelope.definir(valor)
    assert modo_envelope.ativo() is esperado


def test_o_conftest_deixa_o_modo_desligado_no_comeco_do_teste_seguinte_a_um_que_ligou():
    """Este teste liga o modo e nao desliga. O seguinte, por ordem do arquivo, tem de o achar desligado."""
    modo_envelope.definir(True)


def test_o_teste_depois_do_que_ligou_o_modo_comeca_com_ele_desligado():
    assert modo_envelope.ativo() is False


PASTA_TESTES = Path(__file__).resolve().parent

TESTE_DE_FIXTURE_DE_MODULO = """
import pytest

from vapt import modo_envelope


@pytest.fixture(scope='module')
def modo_visto_pelo_fixture_de_modulo():
    return modo_envelope.ativo()


def test_a_liga_o_modo_e_nao_desliga():
    modo_envelope.definir(True)


def test_b_o_fixture_de_modulo_acha_o_modo_desligado(modo_visto_pelo_fixture_de_modulo):
    assert modo_visto_pelo_fixture_de_modulo is False
"""


def test_o_fixture_de_modulo_acha_o_modo_desligado_depois_de_um_teste_que_o_ligou(tmp_path):
    """O fixture de modulo monta primeiro, e o fixture de funcao do conftest so roda em seguida: o que ele ve e o que
    o teste anterior deixou, e so o reset ao fim do teste o desliga. O conftest real roda como plugin numa sessao do
    pytest a parte."""
    (tmp_path / 'test_ordem.py').write_text(TESTE_DE_FIXTURE_DE_MODULO, encoding='utf-8')
    ambiente = dict(os.environ, PYTHONPATH=os.pathsep.join([str(PASTA_MOTOR), str(PASTA_TESTES)]))
    r = subprocess.run([sys.executable, '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-p', 'conftest',
                        '--rootdir', str(tmp_path), '--confcutdir', str(tmp_path), str(tmp_path / 'test_ordem.py')],
                       capture_output=True, text=True, encoding='utf-8', timeout=300, env=ambiente,
                       cwd=str(tmp_path))
    assert r.returncode == 0, r.stdout + r.stderr
    assert '2 passed' in r.stdout, r.stdout


# ------------------------------------------------------------------ humano
def test_humano_le_o_modo_do_modulo():
    assert humano._modo_envelope() is False
    modo_envelope.definir(True)
    assert humano._modo_envelope() is True
    modo_envelope.definir(False)
    assert humano._modo_envelope() is False


def test_console_interativo_e_ambiente_da_tela_recusam_o_modo_envelope(monkeypatch):
    _console_de_pessoa(monkeypatch)
    modo_envelope.definir(True)
    assert humano.console_interativo() == (False, 'modo_envelope')
    assert humano.ambiente_da_tela() == (False, 'modo_envelope')


def test_console_interativo_e_ambiente_da_tela_nao_recusam_por_envelope_com_o_modo_desligado(monkeypatch):
    _console_de_pessoa(monkeypatch)
    assert humano.console_interativo() == (True, None)
    assert humano.ambiente_da_tela() == (True, None)


def test_o_motivo_modo_envelope_so_vem_do_modo(monkeypatch):
    """Com o modo desligado, o console real do teste pode recusar por outro motivo, nunca por este."""
    ambiente_limpo(monkeypatch)
    assert humano.console_interativo()[1] != 'modo_envelope'
    assert humano.ambiente_da_tela()[1] != 'modo_envelope'


def test_exigir_e_a_sessao_da_tela_recusam_com_o_motivo_do_modo(monkeypatch):
    _console_de_pessoa(monkeypatch)
    modo_envelope.definir(True)
    for comando in humano.COMANDOS:
        with pytest.raises(humano.ErroHumano) as e:
            humano.exigir(comando)
        assert str(e.value) == 'modo_envelope', comando
    with pytest.raises(humano.ErroHumano) as e:
        humano.abrir_sessao_tela()
    assert str(e.value) == 'modo_envelope'
    modo_envelope.definir(False)
    assert humano.exigir('render').comando == 'render'


def test_o_ato_pelo_analisador_recusa_sem_gravar_quando_o_modo_esta_ligado(tmp_path, monkeypatch):
    _console_de_pessoa(monkeypatch)
    perguntas = []
    monkeypatch.setattr(humano, 'ler', lambda p: perguntas.append(p) or 'sim')
    (tmp_path / 'estado.json').write_text('{}', encoding='utf-8')
    modo_envelope.definir(True)
    args = cli.montar_analisador().parse_args(['render', '--job', str(tmp_path)])
    r = args.executar(args)
    assert r.codigo == int(Codigo.RECUSADO) and r.contagens == {'recusa_modo_envelope': 1}
    assert perguntas == [] and sorted(p.name for p in tmp_path.rglob('*')) == ['estado.json']


# ------------------------------------------------------------------ a CLI
def test_a_cli_liga_o_modo_com_envelope_e_desliga_na_chamada_sem_ele(capsys, monkeypatch):
    vistos = []

    def comando(args):
        vistos.append(modo_envelope.ativo())
        return Resultado(comando='teste')
    _com_comando_teste(monkeypatch, comando)
    assert cli.principal(['--envelope', 'teste']) == 0
    assert modo_envelope.ativo() is True
    assert cli.principal(['teste']) == 0
    assert modo_envelope.ativo() is False
    assert cli.principal(['--envelope', 'teste']) == 0
    assert vistos == [True, False, True]
    capsys.readouterr()


def test_a_cli_grava_o_modo_antes_de_montar_o_analisador(capsys, monkeypatch):
    _com_comando_teste(monkeypatch, lambda args: Resultado(comando='teste'))
    montar_com_teste = cli.montar_analisador
    vistos = []

    def montar():
        vistos.append(modo_envelope.ativo())
        return montar_com_teste()
    monkeypatch.setattr(cli, 'montar_analisador', montar)
    modo_envelope.definir(False)
    cli.principal(['--envelope', 'teste'])
    modo_envelope.definir(True)
    cli.principal(['teste'])
    assert vistos == [True, False]
    capsys.readouterr()


def test_o_analisador_levanta_no_modo_envelope_e_sai_normal_fora_dele(capsys):
    modo_envelope.definir(True)
    with pytest.raises(cli._ErroArgumento):
        cli.montar_analisador().parse_args(['--opcao-que-nao-existe'])
    assert capsys.readouterr().err == ''
    modo_envelope.definir(False)
    with pytest.raises(SystemExit) as erro:
        cli.montar_analisador().parse_args(['--opcao-que-nao-existe'])
    assert erro.value.code == 2
    assert 'usage' in capsys.readouterr().err


def test_o_analisador_nao_guarda_o_modo_na_classe():
    assert not hasattr(cli._Analisador, 'modo_envelope')


# ------------------------------------------------------------------ o portao inteiro, em processo novo
def _rodar(*argumentos):
    r = subprocess.run([sys.executable, '-I', '-B', '-m', 'vapt', *argumentos], capture_output=True, timeout=120)
    return r.returncode, r.stdout.decode('utf-8'), r.stderr.decode('utf-8')


@pytest.mark.parametrize('ato', [['render', '--job'], ['aprovar', '--formato', 'a', '--job'], ['entregar', '--job']])
def test_o_ato_do_da_com_envelope_sai_recusado_e_nao_grava(tmp_path, ato):
    (tmp_path / 'estado.json').write_text('{}', encoding='utf-8')
    codigo, saida, _erro = _rodar('--envelope', *ato, str(tmp_path))
    env = json.loads(saida.strip().splitlines()[-1])
    assert codigo == int(Codigo.RECUSADO) == env['codigo'] and env['situacao'] == 'recusado'
    assert env['contagens'] == {'recusa_modo_envelope': 1}
    assert sorted(p.name for p in tmp_path.rglob('*')) == ['estado.json']


def test_o_comando_liberado_com_envelope_sai_ok():
    codigo, saida, _erro = _rodar('--envelope', 'limites')
    env = json.loads(saida.strip().splitlines()[-1])
    assert codigo == 0 == env['codigo'] and env['situacao'] == 'ok'


# ------------------------------------------------------------------ nenhuma segunda definicao nem acesso pela classe
def _fontes(raiz):
    for p in sorted(raiz.rglob('*.py')):
        if '__pycache__' not in p.parts:
            yield p.relative_to(raiz).as_posix(), p.read_text(encoding='utf-8')


def definicoes_do_modo(raiz):
    """['arquivo:linha ...'] de cada definicao ou atribuicao do nome modo_envelope (def, classe, variavel ou atributo)
    e de cada acesso a ele por atributo de outro objeto, e das definicoes de _modo_envelope fora de humano.py. O
    import do modulo (from vapt import modo_envelope) e a chamada modo_envelope.ativo() nao contam."""
    achados = []
    for rel, fonte in _fontes(raiz):
        for no in ast.walk(ast.parse(fonte)):
            if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if no.name == 'modo_envelope' or (no.name == '_modo_envelope' and rel != 'humano.py'):
                    achados.append('%s:%d def %s' % (rel, no.lineno, no.name))
            elif isinstance(no, ast.Attribute) and no.attr == 'modo_envelope':
                if not (isinstance(no.value, ast.Name) and no.value.id == 'vapt'):
                    achados.append('%s:%d atributo modo_envelope' % (rel, no.lineno))
            elif isinstance(no, ast.Name) and isinstance(no.ctx, ast.Store) and no.id == 'modo_envelope':
                achados.append('%s:%d variavel modo_envelope' % (rel, no.lineno))
    return sorted(achados)


def test_o_modo_tem_uma_definicao_so_e_ninguem_o_le_pela_classe():
    assert definicoes_do_modo(PASTA_PACOTE) == []


def test_humano_define_o_modo_envelope_uma_vez():
    achadas = [no for no in ast.walk(ast.parse((PASTA_PACOTE / 'humano.py').read_text(encoding='utf-8')))
               if isinstance(no, ast.FunctionDef) and no.name == '_modo_envelope']
    assert len(achadas) == 1


def test_a_guarda_de_definicoes_acha_a_copia_e_o_atributo(tmp_path):
    (tmp_path / 'cli.py').write_text(
        'class _Analisador:\n'
        '    modo_envelope = False\n'
        'def f():\n'
        '    return _Analisador.modo_envelope\n'
        'def g(x):\n'
        '    x.modo_envelope = True\n', encoding='utf-8')
    (tmp_path / 'humano.py').write_text('def _modo_envelope():\n    return 1\n', encoding='utf-8')
    (tmp_path / 'outro.py').write_text('def _modo_envelope():\n    return 1\n'
                                       'def modo_envelope():\n    return 2\n'
                                       'from vapt import modo_envelope\n'
                                       'def h():\n    return modo_envelope.ativo()\n', encoding='utf-8')
    assert definicoes_do_modo(tmp_path) == [
        'cli.py:2 variavel modo_envelope', 'cli.py:4 atributo modo_envelope', 'cli.py:6 atributo modo_envelope',
        'outro.py:1 def _modo_envelope', 'outro.py:3 def modo_envelope']


# ------------------------------------------------------------------ quem nao importa a CLI nem a sugestao
PROIBIDOS = ('cli', 'sugestao')
SEM_CLI_NEM_SUGESTAO = ('humano.py', 'specs/modelo.py', 'job')


def _nomes_importados(no, pacote):
    """Os nomes de modulo que o no importa, com o relativo resolvido a partir de pacote (lista de partes)."""
    if isinstance(no, ast.Import):
        return [a.name for a in no.names]
    if not isinstance(no, ast.ImportFrom):
        return []
    if no.level:
        origem = '.'.join(pacote[:len(pacote) - no.level + 1] + ([no.module] if no.module else []))
    else:
        origem = no.module or ''
    return [origem + '.' + a.name for a in no.names]


def imports_proibidos(raiz, alvos=SEM_CLI_NEM_SUGESTAO, proibidos=PROIBIDOS):
    """['arquivo:linha nome'] de cada import de vapt.<proibido> (ou de um modulo dele) nos alvos de raiz (um arquivo ou
    um pacote inteiro): o do topo e o de dentro de funcao, absoluto e relativo."""
    achados = []
    for alvo in alvos:
        caminho = raiz / alvo
        arquivos = [caminho] if caminho.is_file() else sorted(caminho.rglob('*.py')) if caminho.is_dir() else []
        for p in arquivos:
            if '__pycache__' in p.parts:
                continue
            rel = p.relative_to(raiz)
            pacote = ['vapt'] + list(rel.with_suffix('').parts)[:-1]
            for no in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
                for nome in _nomes_importados(no, pacote):
                    if any(nome == 'vapt.' + x or nome.startswith('vapt.' + x + '.') for x in proibidos):
                        achados.append('%s:%d %s' % (rel.as_posix(), no.lineno, nome))
    return sorted(achados)


def test_humano_specs_modelo_e_job_nao_importam_a_cli_nem_a_sugestao():
    assert imports_proibidos(PASTA_PACOTE) == []


def test_o_detector_acha_todo_jeito_de_importar_a_cli_e_a_sugestao(tmp_path):
    (tmp_path / 'job').mkdir()
    (tmp_path / 'specs').mkdir()
    (tmp_path / 'humano.py').write_text(
        '"""import vapt.cli no texto nao conta"""\n'
        'TEXTO = "from vapt import cli"\n'
        'def f():\n'
        '    from vapt import cli\n'
        '    import vapt.sugestao.segredos\n'
        '    from vapt.sugestao import envelope\n'
        '    from . import cli as c\n'
        '    from vapt import clip, sugestoes\n', encoding='utf-8')
    (tmp_path / 'specs' / 'modelo.py').write_text('from ..sugestao import segredos\nfrom .. import cli\n',
                                                  encoding='utf-8')
    (tmp_path / 'job' / '__init__.py').write_text('', encoding='utf-8')
    (tmp_path / 'job' / 'fases.py').write_text('from vapt.cli import principal\nimport vapt.sugestao\n',
                                               encoding='utf-8')
    (tmp_path / 'job' / 'sub').mkdir()
    (tmp_path / 'job' / 'sub' / 'x.py').write_text('from ... import sugestao\n', encoding='utf-8')
    (tmp_path / 'outro.py').write_text('from vapt import cli\n', encoding='utf-8')
    assert imports_proibidos(tmp_path) == [
        'humano.py:4 vapt.cli', 'humano.py:5 vapt.sugestao.segredos', 'humano.py:6 vapt.sugestao.envelope',
        'humano.py:7 vapt.cli', 'job/fases.py:1 vapt.cli.principal', 'job/fases.py:2 vapt.sugestao',
        'job/sub/x.py:1 vapt.sugestao', 'specs/modelo.py:1 vapt.sugestao.segredos', 'specs/modelo.py:2 vapt.cli']
    assert imports_proibidos(tmp_path, ('outro.py',)) == ['outro.py:1 vapt.cli']
    assert imports_proibidos(tmp_path, ('nao_existe.py',)) == []


# ------------------------------------------------------------------ o modulo e de camada 0
def test_o_modulo_nao_importa_nada():
    fonte = (PASTA_PACOTE / 'modo_envelope.py').read_text(encoding='utf-8')
    nomes = [n for no in ast.walk(ast.parse(fonte)) for n in _nomes_importados(no, ['vapt'])]
    assert nomes == []
