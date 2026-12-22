# -*- coding: utf-8 -*-
"""Guarda das camadas do motor: quais pacotes nao importam quais, lido por AST, sem importar nada.

Conta cada import do pacote de origem que aponta direto para o pacote de destino: o import do topo e o de dentro de
uma funcao, o absoluto (import vapt.tela, from vapt.tela import x, from vapt import tela) e o relativo. So a aresta
direta entre os dois pacotes; o caminho por um terceiro pacote fica fora. Docstring e texto nao contam.

Tres tipos de guarda:
  - o par limpo: a aresta nao existe e o teste passa (fontes nao importa tela nem render; derivacao nao importa tela
    nem render; render nao importa tela);
  - o pacote do nucleo (layout/ e texto/): nao importa derivacao, render, tela nem briefing, valendo desde que o
    pacote exista;
  - a ordem de todas as camadas (ORDEM): toda unidade do motor tem camada, e nenhum import aponta para uma camada
    mais alta, fora os de CONHECIDAS, que so podem diminuir.
So o import escrito no codigo conta: importlib.import_module nao e visto.
A linha de cada import vai na mensagem do teste."""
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


# ------------------------------------------------------------------ os demais pares
def test_derivacao_nao_importa_tela():
    assert arestas('derivacao', 'tela') == []


def test_render_nao_importa_tela():
    assert arestas('render', 'tela') == []


def test_fontes_nao_importa_derivacao():
    assert arestas('fontes', 'derivacao') == []


def test_derivacao_nao_importa_render():
    assert arestas('derivacao', 'render') == []


# ------------------------------------------------------------------ a ordem de todas as camadas
# De baixo para cima. Cada lista e uma camada: o que esta numa camada pode importar a mesma e as de baixo, nunca as
# de cima. Unidade e o primeiro nome depois de vapt: o pacote (pasta com __init__.py) ou o modulo solto (limites.py).
ORDEM = [
    # 0: a base, que nao depende de ninguem acima dela
    ['base', 'limites', 'vocabulario', 'plataforma', 'rastro', 'resultado', 'caminhos_do_job', 'arquivos',
     'arquivos_do_job', 'arquivos_da_entrega', 'estado_do_job', 'modo_envelope', 'segredos', 'contratos', 'humano',
     'chromium', 'cor', 'texto', 'layout'],
    # 1: leem o que vem de fora
    ['leitor', 'fontes', 'specs', 'laudo', 'ds'],
    # 2: o job, que guarda o estado e monta a esteira com as fases das unidades de baixo
    ['job'],
    # 3: o briefing e a derivacao
    ['derivacao', 'briefing'],
    # 4: a peca desenhada em arquivo
    ['render'],
    # 5: a entrega do job pronto
    ['entrega'],
    # 6: o que o DA toca e os pontos de entrada
    ['tela', 'sugestao', 'doctor', 'regressao', 'cli', '__main__'],
]
CAMADAS = {nome: n for n, nomes in enumerate(ORDEM) for nome in nomes}

# Os imports que apontam para uma camada mais alta, por (arquivo de origem, unidade de destino): quantos sao.
# Sem numero de linha, para editar o arquivo nao quebrar o teste. A lista so encolhe: import contrario novo ou a mais
# falha, e a quantidade a menos obriga a baixar o numero ou tirar a linha.
CONHECIDAS = {
    # import dentro da funcao: o pacote de cima so carrega quando a chamada acontece
    ('briefing/__init__.py', 'tela'): 1,  # o comando da CLI que grava o briefing
    ('briefing/salvar.py', 'tela'): 6,  # rascunho, estado, funcoes e a previa gravada, lidos ao montar
    ('briefing/salvar.py', 'sugestao'): 1,  # a medicao do acerto, que falha sem parar o salvar
    ('fontes/__init__.py', 'sugestao'): 1,  # o comando que le o laudo e grava o pacote do modelo
    ('leitor/__init__.py', 'sugestao'): 2,  # grava o pacote do modelo e monta o conteudo do resultado
    ('render/execucao.py', 'entrega'): 1,  # o portao da entrega, dentro da funcao
    ('specs/importar.py', 'sugestao'): 1,  # grava o pacote de specs para o modelo
    # processo filho: importa depois que o isolador de memoria libera
    ('cor/filho.py', 'leitor'): 1,
}


def _origem(arquivo):
    """A unidade de um arquivo relativo a raiz: a pasta de cima do pacote ou o nome do modulo solto."""
    partes = arquivo.split('/')
    return partes[0] if len(partes) > 1 else partes[0][:-3]


def unidades(raiz=RAIZ):
    """Os nomes das unidades de raiz: cada pacote (pasta com __init__.py) e cada modulo solto."""
    nomes = {p.name for p in raiz.iterdir() if p.is_dir() and (p / '__init__.py').is_file()}
    nomes |= {p.stem for p in raiz.glob('*.py') if p.stem != '__init__'}
    return nomes


def _unidade_do_nome(nome, existentes):
    """A unidade de um nome importado, ou None se o nome nao e de vapt ou e um valor do vapt/__init__.py."""
    partes = nome.split('.')
    if partes[0] != 'vapt' or len(partes) < 2 or partes[1] not in existentes:
        return None
    return partes[1]


def importacoes_entre_unidades(raiz=RAIZ):
    """[(arquivo, linha, nome, origem, destino)] de todo import de uma unidade para outra, em ordem de arquivo e
    linha. O arquivo e relativo a raiz. Import da unidade nela mesma e import do vapt/__init__.py ficam de fora."""
    existentes = unidades(raiz)
    saida = []
    for p in sorted(raiz.rglob('*.py')):
        rel = p.relative_to(raiz)
        if '__pycache__' in rel.parts or (len(rel.parts) == 1 and rel.name == '__init__.py'):
            continue
        origem = _origem(rel.as_posix())
        for linha, nome in alvos(p.read_text(encoding='utf-8'), _modulo(p, raiz), p.name == '__init__.py'):
            destino = _unidade_do_nome(nome, existentes)
            if destino and destino != origem:
                saida.append((rel.as_posix(), linha, nome, origem, destino))
    return sorted(saida)


def problemas_de_declaracao(raiz=RAIZ, camadas=None):
    """Mensagens das unidades sem camada e das camadas de unidade que nao existe."""
    camadas = CAMADAS if camadas is None else camadas
    existentes = unidades(raiz)
    problemas = ['a unidade %r existe em vapt e nao tem camada: ponha o nome na ORDEM de test_camadas_do_motor.py'
                 % u for u in sorted(existentes - set(camadas))]
    problemas += ['a ORDEM declara %r e essa unidade nao existe em vapt: tire ou corrija o nome' % u
                  for u in sorted(set(camadas) - existentes)]
    return problemas


def problemas_de_imports_contrarios(raiz=RAIZ, camadas=None, conhecidas=None):
    """Mensagens dos imports que apontam para uma camada mais alta e nao estao em conhecidas, e das linhas de
    conhecidas que ficaram velhas. Unidade sem camada fica para problemas_de_declaracao."""
    camadas = CAMADAS if camadas is None else camadas
    conhecidas = CONHECIDAS if conhecidas is None else conhecidas
    achados = {}
    for arquivo, linha, nome, origem, destino in importacoes_entre_unidades(raiz):
        if origem in camadas and destino in camadas and camadas[destino] > camadas[origem]:
            achados.setdefault((arquivo, destino), []).append('%s:%d %s' % (arquivo, linha, nome))
    problemas = []
    for chave in sorted(set(achados) | set(conhecidas)):
        tem, devia = len(achados.get(chave, [])), conhecidas.get(chave, 0)
        arquivo, destino = chave
        if tem > devia:
            problemas.append(
                '%s importa %s, de camada mais alta (%d, a origem e %d), %d vez(es) e a lista aceita %d. '
                'Chame por um pacote de baixo ou mude a funcao de lugar; para aceitar de proposito, suba a quantidade '
                'em CONHECIDAS. Imports: %s' % (arquivo, destino, camadas[destino], camadas[_origem(arquivo)], tem,
                                                  devia, ', '.join(achados[chave])))
        elif tem < devia:
            problemas.append(
                '%s importa %s %d vez(es) e CONHECIDAS registra %d: baixe a quantidade para %d%s'
                % (arquivo, destino, tem, devia, tem, ', isto e, tire a linha' if tem == 0 else ''))
    return problemas


def test_toda_unidade_tem_camada_e_toda_camada_tem_unidade():
    assert problemas_de_declaracao() == []


def test_nenhum_nome_em_duas_camadas():
    nomes = [n for nomes in ORDEM for n in nomes]
    assert len(nomes) == len(set(nomes)), sorted(n for n in set(nomes) if nomes.count(n) > 1)


def test_nenhum_import_contrario_alem_dos_conhecidos():
    assert problemas_de_imports_contrarios() == []


def test_o_job_fica_acima_de_cada_unidade_que_ele_importa():
    """Na mesma camada, um import de volta para o job passaria pela guarda. Com o job acima de tudo o que ele
    importa, esse import e acusado como contrario."""
    destinos = {d for _a, _l, _n, o, d in importacoes_entre_unidades() if o == 'job'}
    assert destinos, 'o job nao importa nenhuma unidade: confira o detector'
    assert sorted(d for d in destinos if CAMADAS[d] >= CAMADAS['job']) == []


# ------------------------------------------------------------------ o detector das camadas, com arvore plantada
def _plantar(raiz, arquivos):
    for nome, texto in arquivos.items():
        p = raiz / nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding='utf-8')
    return raiz


# tres pacotes em camadas 0, 1 e 2 e um modulo solto na camada 0
_CAMADAS_PLANTADAS = {'base': 0, 'meio': 1, 'topo': 2, 'solto': 0}


def _arvore(tmp_path, **textos):
    """Os pacotes base, meio e topo e o modulo solto, com o texto do a.py de cada um (vazio quando falta)."""
    arquivos = {'__init__.py': 'PASTA = 1\n', 'solto.py': textos.get('solto', '')}
    for pacote in ('base', 'meio', 'topo'):
        arquivos[pacote + '/__init__.py'] = ''
        arquivos[pacote + '/a.py'] = textos.get(pacote, '')
    return _plantar(tmp_path, arquivos)


def test_camadas_import_para_camada_mais_alta_e_acusado(tmp_path):
    raiz = _arvore(tmp_path, base='def f():\n    from vapt.topo import b\n    return b\n')
    assert problemas_de_declaracao(raiz, _CAMADAS_PLANTADAS) == []
    problemas = problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {})
    assert len(problemas) == 1
    assert 'base/a.py:2 vapt.topo.b' in problemas[0] and 'topo' in problemas[0]


def test_camadas_import_relativo_e_do_modulo_solto_tambem_contam(tmp_path):
    raiz = _arvore(tmp_path, base='from .. import topo\n', solto='import vapt.meio.a\n')
    problemas = problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {})
    assert len(problemas) == 2
    assert 'base/a.py:1 vapt.topo' in problemas[0]
    assert 'solto.py:1 vapt.meio.a' in problemas[1]


def test_camadas_mesma_camada_e_camada_de_baixo_passam(tmp_path):
    raiz = _arvore(tmp_path, base='from vapt import solto\n', solto='from vapt.base import a\n',
                   meio='from vapt.base import a\nfrom . import b\n', topo='from vapt import meio, base\n')
    assert problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {}) == []


def test_camadas_valor_do_init_do_vapt_nao_e_unidade(tmp_path):
    raiz = _arvore(tmp_path, base='from vapt import PASTA\nimport vapt\nfrom vapt import __version__\n')
    assert problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {}) == []
    assert unidades(raiz) == {'base', 'meio', 'topo', 'solto'}


def test_camadas_unidade_sem_camada_e_acusada(tmp_path):
    raiz = _arvore(tmp_path)
    _plantar(raiz, {'novo/__init__.py': '', 'novo_solto.py': ''})
    problemas = problemas_de_declaracao(raiz, _CAMADAS_PLANTADAS)
    assert len(problemas) == 2
    assert "'novo'" in problemas[0] and 'ORDEM' in problemas[0]
    assert "'novo_solto'" in problemas[1]


def test_camadas_nome_velho_na_ordem_e_acusado(tmp_path):
    raiz = _arvore(tmp_path)
    problemas = problemas_de_declaracao(raiz, dict(_CAMADAS_PLANTADAS, antigo=1))
    assert len(problemas) == 1 and "'antigo'" in problemas[0] and 'nao existe' in problemas[0]


def test_camadas_pasta_sem_init_nao_e_unidade(tmp_path):
    raiz = _arvore(tmp_path)
    _plantar(raiz, {'dados/lista.py': ''})
    assert unidades(raiz) == {'base', 'meio', 'topo', 'solto'}


def test_camadas_conhecida_com_a_quantidade_certa_passa(tmp_path):
    raiz = _arvore(tmp_path, base='def f():\n    from vapt.topo import b\n    from vapt.topo import c\n')
    assert problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {('base/a.py', 'topo'): 2}) == []


def test_camadas_conhecida_a_mais_no_arquivo_e_acusada(tmp_path):
    raiz = _arvore(tmp_path, base='def f():\n    from vapt.topo import b\n    from vapt.topo import c\n')
    problemas = problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {('base/a.py', 'topo'): 1})
    assert len(problemas) == 1
    assert '2 vez(es)' in problemas[0] and 'aceita 1' in problemas[0]
    assert 'base/a.py:2 vapt.topo.b' in problemas[0] and 'base/a.py:3 vapt.topo.c' in problemas[0]


def test_camadas_conhecida_com_quantidade_a_menos_no_arquivo_e_acusada(tmp_path):
    raiz = _arvore(tmp_path, base='def f():\n    from vapt.topo import b\n')
    problemas = problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {('base/a.py', 'topo'): 2})
    assert len(problemas) == 1
    assert 'registra 2' in problemas[0] and 'baixe a quantidade para 1' in problemas[0]


def test_camadas_entrada_velha_na_conhecidas_e_acusada(tmp_path):
    raiz = _arvore(tmp_path)
    problemas = problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {('base/a.py', 'topo'): 1})
    assert len(problemas) == 1
    assert 'registra 1' in problemas[0] and 'tire a linha' in problemas[0]


def test_camadas_conhecida_so_vale_para_o_arquivo_e_o_destino_dela(tmp_path):
    raiz = _arvore(tmp_path, base='from vapt.topo import b\n', meio='from vapt.topo import b\n')
    problemas = problemas_de_imports_contrarios(raiz, _CAMADAS_PLANTADAS, {('base/a.py', 'topo'): 1})
    assert len(problemas) == 1 and problemas[0].startswith('meio/a.py importa topo')
