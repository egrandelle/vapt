# -*- coding: utf-8 -*-
"""Guarda das camadas do motor: quais pacotes nao importam quais, lido por AST, sem importar nada.

Conta cada import do pacote de origem que aponta direto para o pacote de destino: o import do topo e o de dentro de
uma funcao, o absoluto (import vapt.tela, from vapt.tela import x, from vapt import tela) e o relativo. So a aresta
direta entre os dois pacotes; o caminho por um terceiro pacote fica fora. Docstring e texto nao contam.

Tres tipos de guarda:
  - o par limpo: a aresta nao existe e o teste passa (fontes nao importa tela nem render);
  - o pacote do nucleo (layout/ e texto/): nao importa derivacao, render, tela nem briefing, valendo desde que o
    pacote exista;
  - a aresta conhecida: um teste de falha esperada estrita, com quem importa no motivo, e outro que passa e fixa a
    lista conhecida (arquivo, modulo importado e quantas vezes). Um import a mais na aresta quebra o segundo. Tirar a
    aresta pede tirar o xfail do primeiro e esvaziar a lista do segundo.
A linha de cada import vai no motivo e na mensagem, e fica fora da lista fixa: a linha anda quando o arquivo muda,
sem import a mais."""
import ast
from pathlib import Path

import pytest

import vapt

RAIZ = Path(vapt.__file__).resolve().parent


def _modulo(p, raiz):
    partes = ('vapt',) + p.relative_to(raiz).with_suffix('').parts
    return '.'.join(partes[:-1] if partes[-1] == '__init__' else partes)


def alvos(fonte, modulo, pacote_init=False):
    """[(linha, nome importado)] de todo import do codigo, com o relativo resolvido a partir de modulo. pacote_init:
    o arquivo e o __init__ do pacote modulo."""
    pacote = modulo.split('.') if pacote_init else modulo.split('.')[:-1]
    saida = []
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.Import):
            saida += [(no.lineno, a.name) for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            if no.level:
                base = pacote[:len(pacote) - no.level + 1]
                origem = '.'.join(base + ([no.module] if no.module else []))
            else:
                origem = no.module or ''
            saida += [(no.lineno, origem + '.' + a.name) for a in no.names]
    return saida


def _do_destino(nome, destino):
    alvo = 'vapt.' + destino
    return nome == alvo or nome.startswith(alvo + '.')


def arestas(origem, destino, raiz=RAIZ):
    """['arquivo:linha nome'] de cada import de vapt.<origem> que aponta direto para vapt.<destino>, em ordem de
    arquivo e linha. Sem o pacote de origem, a lista vazia."""
    achados = []
    for p in sorted((raiz / origem).rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        for linha, nome in alvos(p.read_text(encoding='utf-8'), _modulo(p, raiz), p.name == '__init__.py'):
            if _do_destino(nome, destino):
                achados.append((p.relative_to(raiz).as_posix(), linha, nome))
    return ['%s:%d %s' % a for a in sorted(achados)]


def sem_linha(lista):
    """A lista de arestas sem a linha, em ordem: ['arquivo nome'], com a repeticao."""
    return sorted('%s %s' % (a.split(':')[0], a.split(' ', 1)[1]) for a in lista)


def test_detector_acha_todo_jeito_de_importar(tmp_path):
    """Um pacote plantado com cada forma de import, a docstring e o texto que nao contam."""
    pasta = tmp_path / 'derivacao'
    pasta.mkdir()
    (pasta / '__init__.py').write_text('from ..tela import edicao\n', encoding='utf-8')
    (pasta / 'a.py').write_text(
        '"""import vapt.tela no texto nao conta"""\n'
        'import vapt.tela.estado\n'
        'from vapt.tela import rascunho\n'
        'from vapt import tela\n'
        'from vapt import telas\n'
        'TEXTO = "from vapt.tela import x"\n'
        'def f():\n'
        '    from vapt.tela import atos\n'
        '    from .. import tela as t\n'
        '    from ..render import texto\n'
        '    return atos, t, texto\n', encoding='utf-8')
    (pasta / 'sub').mkdir()
    (pasta / 'sub' / 'b.py').write_text('from ...tela.edicao import _levar\n', encoding='utf-8')
    assert arestas('derivacao', 'tela', tmp_path) == [
        'derivacao/__init__.py:1 vapt.tela.edicao', 'derivacao/a.py:2 vapt.tela.estado',
        'derivacao/a.py:3 vapt.tela.rascunho', 'derivacao/a.py:4 vapt.tela', 'derivacao/a.py:8 vapt.tela.atos',
        'derivacao/a.py:9 vapt.tela', 'derivacao/sub/b.py:1 vapt.tela.edicao._levar']
    assert arestas('derivacao', 'render', tmp_path) == ['derivacao/a.py:10 vapt.render.texto']


def test_lista_sem_linha_guarda_a_repeticao():
    assert sem_linha(['b.py:9 vapt.x', 'a.py:30 vapt.y', 'a.py:4 vapt.y']) == [
        'a.py vapt.y', 'a.py vapt.y', 'b.py vapt.x']


def test_os_pacotes_existem():
    for p in ('derivacao', 'render', 'fontes', 'tela'):
        assert (RAIZ / p / '__init__.py').is_file(), p


# ------------------------------------------------------------------ os pares limpos
@pytest.mark.parametrize('origem, destino', [('fontes', 'tela'), ('fontes', 'render')])
def test_par_limpo(origem, destino):
    assert arestas(origem, destino) == [], (origem, destino)


# ------------------------------------------------------------------ os pacotes do nucleo
@pytest.mark.parametrize('destino', ['derivacao', 'render', 'tela', 'briefing'])
@pytest.mark.parametrize('origem', ['layout', 'texto'])
def test_pacote_do_nucleo_nao_importa_quem_depende_dele(origem, destino):
    """Vale desde que o pacote exista. Sem o pacote, a lista e vazia."""
    assert arestas(origem, destino) == [], (origem, destino)


def test_guarda_do_pacote_novo_acha_o_import(tmp_path):
    (tmp_path / 'layout').mkdir()
    (tmp_path / 'layout' / '__init__.py').write_text('', encoding='utf-8')
    (tmp_path / 'layout' / 'edicao.py').write_text('def f():\n    from ..tela import estado\n', encoding='utf-8')
    assert arestas('layout', 'tela', tmp_path) == ['layout/edicao.py:2 vapt.tela.estado']
    assert arestas('texto', 'tela', tmp_path) == []


# ------------------------------------------------------------------ as arestas conhecidas
# A lista conhecida, sem a linha. Um import a mais numa aresta quebra o teste dela.
CONHECIDAS = {
    ('derivacao', 'render'): ['derivacao/quebras.py vapt.render.texto'] * 4,
    ('derivacao', 'tela'): ['derivacao/proposta.py vapt.tela.edicao'] * 4,
    ('fontes', 'derivacao'): ['fontes/medicao.py vapt.derivacao.quebras'],
    ('render', 'tela'): ['render/__init__.py vapt.tela.tarefas', 'render/derivado.py vapt.tela.edicao'],
}


@pytest.mark.parametrize('origem, destino', sorted(CONHECIDAS))
def test_aresta_conhecida_nao_cresce(origem, destino):
    achadas = arestas(origem, destino)
    assert sem_linha(achadas) == CONHECIDAS[(origem, destino)], achadas


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason='derivacao importa tela: proposta.py:340, 483, 698 e 755 (vapt.tela.edicao, dentro de '
                          'funcao)')
def test_derivacao_nao_importa_tela():
    assert arestas('derivacao', 'tela') == []


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason='render importa tela: derivado.py:357 (vapt.tela.edicao, caracteres_que_faltam) e '
                          '__init__.py:97 (vapt.tela.tarefas)')
def test_render_nao_importa_tela():
    assert arestas('render', 'tela') == []


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason='fontes importa derivacao: medicao.py:219 (vapt.derivacao.quebras, em bloco_das_linhas)')
def test_fontes_nao_importa_derivacao():
    assert arestas('fontes', 'derivacao') == []


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason='derivacao importa render: quebras.py:153, 188, 457 e 645 (vapt.render.texto, dentro de '
                          'funcao)')
def test_derivacao_nao_importa_render():
    assert arestas('derivacao', 'render') == []
