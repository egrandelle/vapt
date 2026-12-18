# -*- coding: utf-8 -*-
"""A invalidacao da entrega: o que acontece quando uma entrada do job muda, e onde isso mora.

Duas partes.

A primeira descreve o comportamento com os nomes publicos do motor (validar.invalidar, validar._pasta_anterior,
nucleo._invalidar_entrega, nucleo.invalidar_render). Ela nao toca no modulo dono, e por isso nao depende de onde o
codigo mora:
  - sem entrega, nada e criado; com ela, o relatorio, os aprovados, os reprovados e o manifesto da raiz vao para
    entrega/anteriores/<carimbo>-invalidada/, nesta ordem, e a raiz fica sem eles;
  - a pasta leva o carimbo do relatorio, ou o da hora da troca com -sem-relatorio, e nunca sobrescreve uma que existe;
  - passo que falha desfaz os feitos, tira as pastas vazias que criou e deixa o OSError subir;
  - a previa e a aprovacao sao apagadas (arquivo somente leitura inclusive); arquivo impossivel de apagar vira ErroJob.

A segunda guarda onde as coisas moram (vapt.arquivos_da_entrega): os nomes de validar e de aprovacao sao os mesmos
objetos do dono, o dono e a unica definicao e o unico lugar dos literais, o job nao importa a entrega, e o dono
importa so a biblioteca padrao e a camada 0.
"""
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import vapt
from vapt import arquivos
from vapt.entrega import aprovacao, validar
from vapt.job import nucleo
from vapt.resultado import Codigo

RAIZ_DO_MOTOR = Path(vapt.__file__).resolve().parent
CARIMBO = '20261104T100000-0300'
NOME_SEM_RELATORIO = re.compile(r'^[0-9]{8}T[0-9]{6}[+-][0-9]{4}-sem-relatorio-invalidada$')
TEXTO_DO_ERRO = ('Um arquivo de entrega/ está aberto em outro programa: a entrega atual não pôde ser guardada em '
                 'entrega/anteriores/ e nada mudou no job.')
O_QUE_FAZER_DO_ERRO = ('Feche os arquivos de entrega/ (e o manifesto-licenca.json) e peça ao Claude para tentar de '
                       'novo.')
ORDEM_DOS_PASSOS = ['relatorio-entrega.json', 'aprovados', 'reprovados', 'manifesto-licenca.json']


def _entrega(pasta, relatorio=json.dumps({'carimbo': CARIMBO}), com_anteriores=True):
    """Uma entrega completa na pasta: o relatorio (texto dado, ou None para nao ter), aprovados, reprovados, o
    manifesto da raiz, a previa, a aprovacao e uma entrega anterior."""
    pasta = Path(pasta)
    corpos = {'entrega/aprovados/a.jpg': b'aprovado', 'entrega/reprovados/b.jpg': b'reprovado',
              'manifesto-licenca.json': b'{"m": 1}', 'entrega/previa/a.png': b'previa',
              'entrega/previa/sub/c.png': b'previa 2', 'briefing/aprovacao.json': b'{"a": 1}'}
    if relatorio is not None:
        corpos['entrega/relatorio-entrega.json'] = relatorio.encode('utf-8')
    if com_anteriores:
        corpos['entrega/anteriores/2026-11-01/a.jpg'] = b'velha'
    for rel, dados in corpos.items():
        (pasta / rel).parent.mkdir(parents=True, exist_ok=True)
        (pasta / rel).write_bytes(dados)
    return pasta


def _foto(pasta):
    return {p.relative_to(pasta).as_posix(): (p.read_bytes() if p.is_file() else None)
            for p in sorted(Path(pasta).rglob('*'))}


def _falhar_no_passo(monkeypatch, n):
    """Troca o os.replace do processo: o passo de numero n (a partir de 1) levanta PermissionError e todos os passos
    vao para uma lista (o nome de quem sai). Os passos de depois de n, os da volta, passam."""
    real = os.replace
    passos = []

    def replace(de, para):
        passos.append(Path(de).name)
        if len(passos) == n:
            raise PermissionError('arquivo aberto')
        return real(de, para)
    monkeypatch.setattr(os, 'replace', replace)
    return passos


def _nao_apagar(monkeypatch, nome):
    """Path.unlink do arquivo de nome dado levanta PermissionError (arquivo aberto em outro programa)."""
    real = type(Path()).unlink

    def unlink(self, *a, **k):
        if self.name == nome:
            raise PermissionError('arquivo aberto')
        return real(self, *a, **k)
    monkeypatch.setattr(type(Path()), 'unlink', unlink)


# ------------------------------------------------------------------ validar.invalidar
def test_sem_entrega_devolve_none_e_nao_cria_nada(tmp_path):
    assert validar.invalidar(tmp_path) is None
    assert list(tmp_path.rglob('*')) == []
    (tmp_path / 'entrega' / 'anteriores' / '2026-11-01').mkdir(parents=True)
    (tmp_path / 'entrega' / 'previa').mkdir()
    antes = _foto(tmp_path)
    assert validar.invalidar(tmp_path) is None
    assert _foto(tmp_path) == antes


def test_a_entrega_inteira_vai_para_anteriores_e_a_raiz_fica_sem_ela(tmp_path):
    _entrega(tmp_path)
    antes = _foto(tmp_path)
    guardada = validar.invalidar(tmp_path)
    assert guardada == tmp_path / 'entrega' / 'anteriores' / ('%s-invalidada' % CARIMBO)
    assert sorted(p.relative_to(guardada).as_posix() for p in guardada.rglob('*') if p.is_file()) == [
        'aprovados/a.jpg', 'manifesto-licenca.json', 'relatorio-entrega.json', 'reprovados/b.jpg']
    for nome, de in (('relatorio-entrega.json', 'entrega/relatorio-entrega.json'),
                     ('aprovados/a.jpg', 'entrega/aprovados/a.jpg'), ('reprovados/b.jpg', 'entrega/reprovados/b.jpg'),
                     ('manifesto-licenca.json', 'manifesto-licenca.json')):
        assert (guardada / nome).read_bytes() == antes[de], nome
    assert not (tmp_path / 'manifesto-licenca.json').exists()
    assert sorted(p.name for p in (tmp_path / 'entrega').iterdir()) == ['anteriores', 'previa']
    # o que nao e da entrega ficou onde estava, e a entrega anterior tambem
    assert (tmp_path / 'entrega' / 'previa' / 'a.png').read_bytes() == b'previa'
    assert (tmp_path / 'briefing' / 'aprovacao.json').read_bytes() == b'{"a": 1}'
    assert (tmp_path / 'entrega' / 'anteriores' / '2026-11-01' / 'a.jpg').read_bytes() == b'velha'


def test_a_ordem_dos_passos_poe_o_relatorio_primeiro(monkeypatch, tmp_path):
    _entrega(tmp_path)
    passos = _falhar_no_passo(monkeypatch, 99)
    validar.invalidar(tmp_path)
    assert passos == ORDEM_DOS_PASSOS


def test_so_o_que_existe_e_movido(monkeypatch, tmp_path):
    _entrega(tmp_path)
    (tmp_path / 'manifesto-licenca.json').unlink()
    (tmp_path / 'entrega' / 'reprovados' / 'b.jpg').unlink()
    (tmp_path / 'entrega' / 'reprovados').rmdir()
    passos = _falhar_no_passo(monkeypatch, 99)
    guardada = validar.invalidar(tmp_path)
    assert passos == ['relatorio-entrega.json', 'aprovados']
    assert sorted(p.name for p in guardada.iterdir()) == ['aprovados', 'relatorio-entrega.json']


def test_so_o_manifesto_na_raiz_ja_vai_para_anteriores(tmp_path):
    (tmp_path / 'manifesto-licenca.json').write_bytes(b'{"m": 1}')
    guardada = validar.invalidar(tmp_path)
    assert guardada is not None
    assert guardada.parent == tmp_path / 'entrega' / 'anteriores'
    assert guardada.name.endswith('-sem-relatorio-invalidada')
    assert NOME_SEM_RELATORIO.match(guardada.name), guardada.name
    assert [p.name for p in guardada.iterdir()] == ['manifesto-licenca.json']
    assert (guardada / 'manifesto-licenca.json').read_bytes() == b'{"m": 1}'
    assert not (tmp_path / 'manifesto-licenca.json').exists()


@pytest.mark.parametrize('relatorio', [None, 'isto nao e json', '[1, 2]', '{"carimbo": "ontem"}', '{"carimbo": 5}',
                                       '{"carimbo": "20261104T100000-0300-x"}'], ids=[
    'sem_relatorio', 'texto_solto', 'json_que_nao_e_objeto', 'carimbo_fora_do_formato', 'carimbo_que_nao_e_texto',
    'carimbo_com_resto'])
def test_sem_relatorio_legivel_a_pasta_leva_o_carimbo_da_troca_e_o_sufixo(tmp_path, relatorio):
    _entrega(tmp_path, relatorio=relatorio)
    guardada = validar.invalidar(tmp_path)
    assert NOME_SEM_RELATORIO.match(guardada.name), guardada.name
    assert guardada.parent == tmp_path / 'entrega' / 'anteriores'
    assert (guardada / 'aprovados' / 'a.jpg').is_file()
    assert ((guardada / 'relatorio-entrega.json').is_file()) == (relatorio is not None)


def test_pasta_que_ja_existe_nunca_e_sobrescrita(tmp_path):
    nomes = []
    for k in range(3):
        _entrega(tmp_path, com_anteriores=False)
        (tmp_path / 'entrega' / 'aprovados' / 'a.jpg').write_bytes(b'rodada %d' % k)
        nomes.append(validar.invalidar(tmp_path).name)
    base = '%s-invalidada' % CARIMBO
    assert nomes == [base, base + '-2', base + '-3']
    anteriores = tmp_path / 'entrega' / 'anteriores'
    assert [(anteriores / n / 'aprovados' / 'a.jpg').read_bytes() for n in nomes] == [b'rodada 0', b'rodada 1',
                                                                                         b'rodada 2']


def test_pasta_anterior_dos_dois_jeitos_de_chamar(tmp_path):
    raiz = tmp_path / 'entrega'
    raiz.mkdir()
    novo = '20261201T090000-0300'
    sem = validar._pasta_anterior(raiz, novo)
    assert sem == raiz / 'anteriores' / ('%s-sem-relatorio' % novo) and not sem.exists()
    assert validar._pasta_anterior(raiz, novo, '-x') == raiz / 'anteriores' / ('%s-sem-relatorio-x' % novo)
    (raiz / 'relatorio-entrega.json').write_text(json.dumps({'carimbo': CARIMBO}), encoding='utf-8')
    com = validar._pasta_anterior(raiz, novo)
    assert com == raiz / 'anteriores' / CARIMBO
    com.mkdir(parents=True)
    assert validar._pasta_anterior(raiz, novo) == raiz / 'anteriores' / (CARIMBO + '-2')
    (raiz / 'anteriores' / (CARIMBO + '-2')).mkdir()
    assert validar._pasta_anterior(raiz, novo) == raiz / 'anteriores' / (CARIMBO + '-3')


@pytest.mark.parametrize('passo', [1, 2, 3, 4])
@pytest.mark.parametrize('com_anteriores', [True, False])
def test_passo_que_falha_desfaz_os_feitos_e_o_oserror_sobe(monkeypatch, tmp_path, passo, com_anteriores):
    _entrega(tmp_path, com_anteriores=com_anteriores)
    antes = _foto(tmp_path)
    passos = _falhar_no_passo(monkeypatch, passo)
    with pytest.raises(OSError):
        validar.invalidar(tmp_path)
    # o passo que falha e depois os da volta, em ordem inversa dos feitos
    assert passos == ORDEM_DOS_PASSOS[:passo] + list(reversed(ORDEM_DOS_PASSOS[:passo - 1]))
    assert _foto(tmp_path) == antes
    assert (tmp_path / 'entrega' / 'anteriores').exists() == com_anteriores


# ------------------------------------------------------------------ nucleo._invalidar_entrega e invalidar_render
def test_a_entrega_aberta_vira_erro_do_job_com_o_texto_do_da_e_nada_muda(monkeypatch, tmp_path):
    _entrega(tmp_path)
    antes = _foto(tmp_path)
    _falhar_no_passo(monkeypatch, 3)
    with pytest.raises(nucleo.ErroJob) as e:
        nucleo._invalidar_entrega(tmp_path)
    assert str(e.value) == TEXTO_DO_ERRO
    assert e.value.o_que_fazer == O_QUE_FAZER_DO_ERRO
    assert (e.value.codigo, e.value.situacao) == (Codigo.RECUSADO, 'recusado')
    assert e.value.__suppress_context__ is True
    assert _foto(tmp_path) == antes


def test_sem_nada_a_invalidar_nada_e_criado(tmp_path):
    assert nucleo._invalidar_entrega(tmp_path) is None
    assert list(tmp_path.rglob('*')) == []


def test_a_previa_e_a_aprovacao_sao_apagadas_e_as_entregas_anteriores_ficam(tmp_path):
    _entrega(tmp_path)
    arquivos.tornar_somente_leitura(tmp_path / 'entrega' / 'previa' / 'sub' / 'c.png')
    arquivos.tornar_somente_leitura(tmp_path / 'briefing' / 'aprovacao.json')
    nucleo._invalidar_entrega(tmp_path)
    assert not (tmp_path / 'entrega' / 'previa').exists()
    assert not (tmp_path / 'briefing' / 'aprovacao.json').exists()
    assert (tmp_path / 'briefing').is_dir()
    assert (tmp_path / 'entrega' / 'anteriores' / '2026-11-01' / 'a.jpg').read_bytes() == b'velha'
    assert (tmp_path / 'entrega' / 'anteriores' / ('%s-invalidada' % CARIMBO) / 'aprovados' / 'a.jpg').is_file()
    assert sorted(p.name for p in (tmp_path / 'entrega').iterdir()) == ['anteriores']


def test_so_a_aprovacao_ou_so_a_previa_tambem_caem(tmp_path):
    (tmp_path / 'briefing').mkdir()
    (tmp_path / 'briefing' / 'aprovacao.json').write_text('{}', encoding='utf-8')
    nucleo._invalidar_entrega(tmp_path)
    assert not (tmp_path / 'briefing' / 'aprovacao.json').exists()
    (tmp_path / 'entrega' / 'previa').mkdir(parents=True)
    (tmp_path / 'entrega' / 'previa' / 'a.png').write_bytes(b'x')
    nucleo._invalidar_entrega(tmp_path)
    assert not (tmp_path / 'entrega' / 'previa').exists()
    assert (tmp_path / 'entrega').is_dir()


def test_previa_impossivel_de_apagar_vira_erro_do_job_depois_da_entrega_guardada(monkeypatch, tmp_path):
    """A entrega e guardada primeiro; o arquivo aberto da previa recusa depois, e a aprovacao fica."""
    _entrega(tmp_path)
    _nao_apagar(monkeypatch, 'c.png')
    with pytest.raises(nucleo.ErroJob) as e:
        nucleo._invalidar_entrega(tmp_path)
    assert (str(e.value), e.value.o_que_fazer) == (TEXTO_DO_ERRO, O_QUE_FAZER_DO_ERRO)
    assert e.value.__suppress_context__ is True
    assert (tmp_path / 'entrega' / 'previa' / 'sub' / 'c.png').is_file()
    assert (tmp_path / 'briefing' / 'aprovacao.json').is_file()
    assert (tmp_path / 'entrega' / 'anteriores' / ('%s-invalidada' % CARIMBO) / 'aprovados' / 'a.jpg').is_file()
    assert not (tmp_path / 'entrega' / 'aprovados').exists()


def test_aprovacao_impossivel_de_apagar_vira_erro_do_job(monkeypatch, tmp_path):
    _entrega(tmp_path)
    _nao_apagar(monkeypatch, 'aprovacao.json')
    with pytest.raises(nucleo.ErroJob) as e:
        nucleo._invalidar_entrega(tmp_path)
    assert (str(e.value), e.value.o_que_fazer) == (TEXTO_DO_ERRO, O_QUE_FAZER_DO_ERRO)
    assert (tmp_path / 'briefing' / 'aprovacao.json').is_file()
    assert not (tmp_path / 'entrega' / 'previa').exists()


def test_invalidar_render_guarda_a_entrega_e_conta_os_masters(tmp_path):
    _entrega(tmp_path)
    for f in ('a', 'b'):
        (tmp_path / 'render' / f).mkdir(parents=True)
        (tmp_path / 'render' / f / 'master.png').write_bytes(b'master')
        (tmp_path / 'render' / f / 'render.json').write_text('{}', encoding='utf-8')
    assert nucleo.invalidar_render(tmp_path) == 2
    assert not list((tmp_path / 'render').rglob('master.png'))
    assert not (tmp_path / 'briefing' / 'aprovacao.json').exists()
    assert sorted(p.name for p in (tmp_path / 'entrega').iterdir()) == ['anteriores']
    assert (tmp_path / 'entrega' / 'anteriores' / ('%s-invalidada' % CARIMBO) / 'relatorio-entrega.json').is_file()


def test_invalidar_render_com_a_entrega_aberta_recusa_antes_de_apagar_a_previa(monkeypatch, tmp_path):
    _entrega(tmp_path)
    _falhar_no_passo(monkeypatch, 1)
    with pytest.raises(nucleo.ErroJob):
        nucleo.invalidar_render(tmp_path)
    assert (tmp_path / 'entrega' / 'previa' / 'a.png').is_file()
    assert (tmp_path / 'briefing' / 'aprovacao.json').is_file()


# ------------------------------------------------------------------ o dono: os mesmos objetos
APELIDOS_DE_VALIDAR = [('PASTA_ENTREGA', 'PASTA_ENTREGA'), ('PASTA_ANTERIORES', 'PASTA_ANTERIORES'),
                       ('ARQUIVO_RELATORIO', 'ARQUIVO_RELATORIO'), ('APROVADOS', 'APROVADOS'),
                       ('REPROVADOS', 'REPROVADOS'), ('ITENS_DA_ENTREGA', 'ITENS_DA_ENTREGA'),
                       ('SUFIXO_INVALIDADA', 'SUFIXO_INVALIDADA'), ('CARIMBO', 'CARIMBO'),
                       ('invalidar', 'invalidar'), ('_pasta_anterior', 'pasta_anterior')]
APELIDOS_DE_APROVACAO = [('ARQUIVO', 'ARQUIVO_APROVACAO'), ('PASTA_ENTREGA', 'PASTA_ENTREGA'),
                         ('PASTA_ANTERIORES', 'PASTA_ANTERIORES'), ('PASTA_PREVIA', 'PASTA_PREVIA')]


ITENS_ESPERADOS = ('relatorio-entrega.json', 'aprovados', 'reprovados')


def _dono():
    from vapt import arquivos_da_entrega
    return arquivos_da_entrega


@pytest.mark.parametrize('apelido, nome', APELIDOS_DE_VALIDAR)
def test_validar_expoe_o_mesmo_objeto_do_dono(apelido, nome):
    assert getattr(validar, apelido) is getattr(_dono(), nome), apelido


@pytest.mark.parametrize('apelido, nome', APELIDOS_DE_APROVACAO)
def test_aprovacao_expoe_o_mesmo_objeto_do_dono(apelido, nome):
    assert getattr(aprovacao, apelido) is getattr(_dono(), nome), apelido


def test_as_funcoes_nascem_no_dono():
    dono = _dono()
    assert dono.invalidar.__module__ == dono.pasta_anterior.__module__ == 'vapt.arquivos_da_entrega'
    assert dono.apagar_previa_e_aprovacao.__module__ == 'vapt.arquivos_da_entrega'
    assert Path(dono.__file__).resolve().parent == RAIZ_DO_MOTOR


def test_os_valores_do_dono():
    dono = _dono()
    assert dono.PASTA_ENTREGA == Path('entrega') and dono.PASTA_PREVIA == Path('entrega') / 'previa'
    assert dono.ARQUIVO_APROVACAO == Path('briefing') / 'aprovacao.json'
    assert dono.PASTA_ANTERIORES == 'anteriores' and dono.SUFIXO_INVALIDADA == '-invalidada'
    assert dono.ITENS_DA_ENTREGA == ('relatorio-entrega.json', 'aprovados', 'reprovados')
    assert (dono.ARQUIVO_RELATORIO, dono.APROVADOS, dono.REPROVADOS) == ITENS_ESPERADOS
    assert dono.CARIMBO.match(CARIMBO) and not dono.CARIMBO.match(CARIMBO + 'x')



# ------------------------------------------------------------------ o dono: unica definicao e unico lugar dos literais
NOMES_DEFINIDOS = ('invalidar', 'pasta_anterior', '_pasta_anterior', 'apagar_previa_e_aprovacao')
LITERAIS = ('anteriores', 'aprovacao.json')
DONO = 'arquivos_da_entrega.py'


def _docstrings(arvore):
    docs = set()
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.body:
            primeiro = no.body[0]
            if (isinstance(primeiro, ast.Expr) and isinstance(primeiro.value, ast.Constant)
                    and isinstance(primeiro.value.value, str)):
                docs.add(id(primeiro.value))
    return docs


def definicoes_e_literais(raiz):
    """(['arquivo:linha def|classe nome'], ['arquivo:linha literal']) dos .py de raiz fora do dono: cada funcao ou
    classe com um dos NOMES_DEFINIDOS e cada texto igual a um dos LITERAIS, fora das docstrings."""
    definicoes, literais = [], []
    for p in sorted(Path(raiz).rglob('*.py')):
        rel = p.relative_to(raiz).as_posix()
        if '__pycache__' in p.parts or rel == DONO:
            continue
        arvore = ast.parse(p.read_text(encoding='utf-8'))
        docs = _docstrings(arvore)
        for no in ast.walk(arvore):
            if isinstance(no, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.name in NOMES_DEFINIDOS:
                definicoes.append('%s:%d %s %s' % (rel, no.lineno, 'classe' if isinstance(no, ast.ClassDef) else 'def',
                                                   no.name))
            elif (isinstance(no, ast.Constant) and isinstance(no.value, str) and id(no) not in docs
                  and no.value in LITERAIS):
                literais.append('%s:%d %r' % (rel, no.lineno, no.value))
    return definicoes, literais


def test_o_dono_e_a_unica_definicao_e_o_unico_lugar_dos_literais():
    assert (RAIZ_DO_MOTOR / DONO).is_file()
    assert definicoes_e_literais(RAIZ_DO_MOTOR) == ([], [])
    arvore = ast.parse((RAIZ_DO_MOTOR / DONO).read_text(encoding='utf-8'))
    docs = _docstrings(arvore)
    do_dono = [no.value for no in ast.walk(arvore) if isinstance(no, ast.Constant) and isinstance(no.value, str)
               and id(no) not in docs and no.value in LITERAIS]
    assert sorted(do_dono) == sorted(LITERAIS)
    nomes = sorted(no.name for no in ast.walk(arvore) if isinstance(no, ast.FunctionDef))
    assert nomes == ['apagar_previa_e_aprovacao', 'invalidar', 'pasta_anterior']


def test_a_guarda_de_definicoes_acha_a_copia_e_o_literal(tmp_path):
    (tmp_path / 'entrega').mkdir()
    (tmp_path / 'entrega' / 'validar.py').write_text(
        '"""anteriores no texto da docstring nao conta"""\n'
        'ANTES = "anteriores"\n'
        'MSG = "briefing/aprovacao.json esta aberto"\n'
        'def invalidar(p):\n'
        '    return "aprovacao.json"\n'
        'class Outra:\n'
        '    def _pasta_anterior(self):\n'
        '        pass\n'
        'from vapt.arquivos_da_entrega import pasta_anterior as _pasta_anterior\n', encoding='utf-8')
    (tmp_path / DONO).write_text('def invalidar(p):\n    return "anteriores"\n', encoding='utf-8')
    assert definicoes_e_literais(tmp_path) == (
        ['entrega/validar.py:4 def invalidar', 'entrega/validar.py:7 def _pasta_anterior'],
        ["entrega/validar.py:2 'anteriores'", "entrega/validar.py:5 'aprovacao.json'"])


# ------------------------------------------------------------------ o job nao importa a entrega
def imports_da_entrega(raiz, pacote='job'):
    """['arquivo:linha nome'] de cada import de vapt.entrega (ou de um modulo dela) no pacote de raiz: o do topo e o
    de dentro de funcao, absoluto (import vapt.entrega.x, from vapt.entrega import x, from vapt import entrega) e
    relativo."""
    achados = []
    for p in sorted((Path(raiz) / pacote).rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        do_arquivo = ['vapt'] + list(p.relative_to(raiz).with_suffix('').parts)[:-1]
        rel = p.relative_to(raiz).as_posix()
        for no in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            for nome in _nomes_importados(no, do_arquivo):
                if nome == 'vapt.entrega' or nome.startswith('vapt.entrega.'):
                    achados.append('%s:%d %s' % (rel, no.lineno, nome))
    return sorted(achados)


def _nomes_importados(no, pacote):
    if isinstance(no, ast.Import):
        return [a.name for a in no.names]
    if not isinstance(no, ast.ImportFrom):
        return []
    if no.level:
        origem = '.'.join(pacote[:len(pacote) - no.level + 1] + ([no.module] if no.module else []))
    else:
        origem = no.module or ''
    return [origem + '.' + a.name for a in no.names]


def test_nenhum_arquivo_do_job_importa_a_entrega():
    assert (RAIZ_DO_MOTOR / 'job' / 'nucleo.py').is_file()
    assert imports_da_entrega(RAIZ_DO_MOTOR) == []


def test_o_detector_acha_todo_jeito_de_importar_a_entrega(tmp_path):
    (tmp_path / 'job').mkdir()
    (tmp_path / 'job' / '__init__.py').write_text(
        '"""import vapt.entrega no texto nao conta"""\n'
        'TEXTO = "from vapt.entrega import x"\n'
        'def f():\n'
        '    from vapt.entrega import aprovacao, validar\n'
        '    from .. import entrega\n', encoding='utf-8')
    (tmp_path / 'job' / 'a.py').write_text(
        'import vapt.entrega.validar\n'
        'from vapt import entrega\n'
        'from vapt import entregas\n'
        'from vapt import estado_do_job, arquivos_da_entrega\n'
        'from ..entrega import validar\n'
        'from ..entrega.aprovacao import ARQUIVO\n', encoding='utf-8')
    (tmp_path / 'job' / 'sub').mkdir()
    (tmp_path / 'job' / 'sub' / 'b.py').write_text('from ...entrega import x\nimport vapt.entregue\n',
                                                   encoding='utf-8')
    (tmp_path / 'ds').mkdir()
    (tmp_path / 'ds' / '__init__.py').write_text('from vapt.entrega import x\n', encoding='utf-8')
    assert imports_da_entrega(tmp_path) == [
        'job/__init__.py:4 vapt.entrega.aprovacao', 'job/__init__.py:4 vapt.entrega.validar',
        'job/__init__.py:5 vapt.entrega', 'job/a.py:1 vapt.entrega.validar', 'job/a.py:2 vapt.entrega',
        'job/a.py:5 vapt.entrega.validar', 'job/a.py:6 vapt.entrega.aprovacao.ARQUIVO',
        'job/sub/b.py:1 vapt.entrega.x']
    assert imports_da_entrega(tmp_path, 'ds') == ['ds/__init__.py:1 vapt.entrega.x']


# ------------------------------------------------------------------ o dono e de camada 0
PERMITIDOS_DA_CAMADA_0 = ('vapt.arquivos', 'vapt.caminhos_do_job')


def imports_fora_da_camada_0(fonte):
    """['linha nome'] de cada import que nao e da biblioteca padrao nem de um dos modulos de camada 0 permitidos."""
    achados = []
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.Import):
            nomes = [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            if no.level:
                nomes = ['.' * no.level + (no.module or '')]
            else:
                origem = no.module or ''
                nomes = [origem + '.' + a.name if origem == 'vapt' else origem for a in no.names]
        else:
            continue
        achados += ['%d %s' % (no.lineno, n) for n in nomes
                    if n.split('.')[0] not in sys.stdlib_module_names and n not in PERMITIDOS_DA_CAMADA_0]
    return achados


def test_o_dono_importa_so_a_biblioteca_padrao_e_a_camada_0():
    fonte = (RAIZ_DO_MOTOR / DONO).read_text(encoding='utf-8')
    assert imports_fora_da_camada_0(fonte) == []


def test_a_guarda_de_camada_0_acha_o_job_a_entrega_os_contratos_e_o_relativo():
    fonte = ('import os\n'
             'from pathlib import Path\n'
             'from vapt import arquivos, caminhos_do_job\n'
             'from vapt.arquivos import ler_json\n'
             'from vapt import job\n'
             'from vapt.entrega import validar\n'
             'from vapt.contratos import ler\n'
             'import jsonschema\n'
             'from . import resultado\n'
             'def f():\n'
             '    from vapt.job import nucleo\n')
    assert imports_fora_da_camada_0(fonte) == [
        '5 vapt.job', '6 vapt.entrega', '7 vapt.contratos', '8 jsonschema', '9 .', '11 vapt.job']


SONDA = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import importlib
importlib.import_module(sys.argv[2])
print(json.dumps(sorted(n for n in sys.modules if n == 'vapt' or n.startswith(('vapt.', 'jsonschema')))))
'''


def test_importar_o_dono_em_processo_novo_nao_carrega_job_entrega_contratos_nem_jsonschema():
    r = subprocess.run([sys.executable, '-I', '-B', '-c', SONDA, str(RAIZ_DO_MOTOR.parent),
                        'vapt.arquivos_da_entrega'], capture_output=True, text=True, encoding='utf-8', timeout=120)
    assert r.returncode == 0, r.stderr
    carregados = set(json.loads(r.stdout.strip().splitlines()[-1]))
    assert not [n for n in carregados if n.startswith(('vapt.job', 'vapt.entrega', 'vapt.contratos', 'jsonschema'))]
    assert carregados == {'vapt', 'vapt.arquivos', 'vapt.caminhos_do_job', 'vapt.rastro', 'vapt.arquivos_da_entrega'}
