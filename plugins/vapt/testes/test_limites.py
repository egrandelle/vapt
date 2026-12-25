# -*- coding: utf-8 -*-
"""Registro de limites e a regra "nenhum numero de regra sem fonte".

Convencao (tambem em vapt/limites.py e docs/contrato.md, 6): fora de vapt/limites.py, no pacote
vapt, sao proibidos
  1. constante numerica como operando direto de comparacao, inclusive dentro de tupla, lista ou conjunto
     comparado (x > 24, n in (2, 3));
  2. atribuicao a nome em MAIUSCULAS no nivel do modulo ou de classe com constante numerica no valor
     (LIMIAR = 24, ORCAMENTO = 512 * MB);
exceto os numeros neutros 0, 1, -1, os membros de classes Enum (codigos de protocolo) e as linhas com o
comentario "# numero-neutro: <motivo>". Todo outro numero de regra vem de limites.valor('<id>').

A marca vale para a declaracao inteira (a comparacao ou a atribuicao, mesmo em varias linhas) e so existe onde a guarda
a pede. Falha a marca que sobra:
  - a que esta numa linha fora de toda declaracao com numero que a guarda confere (numa conta, num round, num argumento
    de chamada, ou ao lado de um 0, 1 ou -1): o porque que ela guarda vira comentario comum, sem a etiqueta;
  - a segunda da mesma declaracao: uma fica, com o motivo das duas.
So conta como marca a que esta num comentario. O texto de codigo e a docstring que citam a convencao nao contam.
"""
import ast
import io
import json
import re
import tokenize

import pytest

from apoio.job import PASTA_PACOTE
from vapt import limites
from vapt.limites import ErroLimite, Limite

NEUTROS = {0, 1, -1}
MARCA = re.compile(r'#\s*numero-neutro:\s*\S')
NOME_MAIUSCULO = re.compile(r'^_?[A-Z][A-Z0-9_]*$')
ISENTOS = {'limites.py'}


def _numero(no):
    """Valor numerico de uma constante (aceita o sinal de menos), ou None."""
    if isinstance(no, ast.UnaryOp) and isinstance(no.op, (ast.USub, ast.UAdd)):
        v = _numero(no.operand)
        return None if v is None else (-v if isinstance(no.op, ast.USub) else v)
    if isinstance(no, ast.Constant) and isinstance(no.value, (int, float, complex)) and not isinstance(no.value, bool):
        return no.value
    return None


def _numeros_diretos(no):
    """Constantes numericas do no ou de uma tupla/lista/conjunto literal."""
    if isinstance(no, (ast.Tuple, ast.List, ast.Set)):
        for e in no.elts:
            yield from _numeros_diretos(e)
        return
    v = _numero(no)
    if v is not None:
        yield no, v


def _numeros_em(no):
    for filho in ast.walk(no):
        v = _numero(filho)
        if v is not None and not (isinstance(filho, ast.Constant) and _eh_operando_de_sinal(filho, no)):
            yield filho, v


def _eh_operando_de_sinal(constante, raiz):
    for n in ast.walk(raiz):
        if isinstance(n, ast.UnaryOp) and n.operand is constante:
            return True
    return False


def _eh_enum(classe):
    for base in classe.bases:
        nome = base.id if isinstance(base, ast.Name) else base.attr if isinstance(base, ast.Attribute) else ''
        if nome.endswith('Enum') or nome in ('IntFlag', 'Flag'):
            return True
    return False


def violacoes(fonte, nome_arquivo='<codigo>'):
    """Lista de (arquivo, linha, numero, motivo) que fere a convencao."""
    arvore = ast.parse(fonte)
    linhas = fonte.splitlines()
    achados = []

    def marcada(no):
        fim = getattr(no, 'end_lineno', no.lineno)
        return any(MARCA.search(linhas[i - 1]) for i in range(no.lineno, fim + 1) if i - 1 < len(linhas))

    def registrar(no, v, motivo, alvo=None):
        if v in NEUTROS or marcada(alvo or no):
            return
        achados.append((nome_arquivo, no.lineno, v, motivo))

    for no in ast.walk(arvore):
        if isinstance(no, ast.Compare):
            for operando in [no.left, *no.comparators]:
                for c, v in _numeros_diretos(operando):
                    registrar(c, v, 'numero em comparacao', alvo=no)

    def atribuicoes(corpo, em_enum=False):
        for no in corpo:
            if isinstance(no, ast.ClassDef):
                atribuicoes(no.body, em_enum=_eh_enum(no))
                continue
            if em_enum:
                continue
            alvos, valor = [], None
            if isinstance(no, ast.Assign):
                alvos, valor = no.targets, no.value
            elif isinstance(no, ast.AnnAssign) and no.value is not None:
                alvos, valor = [no.target], no.value
            nomes = [a.id for a in alvos if isinstance(a, ast.Name)]
            if valor is not None and any(NOME_MAIUSCULO.match(n) for n in nomes):
                for c, v in _numeros_em(valor):
                    registrar(c, v, 'numero em constante maiuscula', alvo=no)
            if isinstance(no, (ast.If, ast.Try, ast.With)):
                for bloco in ('body', 'orelse', 'finalbody'):
                    atribuicoes(getattr(no, bloco, []) or [], em_enum)
                for h in getattr(no, 'handlers', []) or []:
                    atribuicoes(h.body, em_enum)

    atribuicoes(arvore.body)
    return achados


def _declaracoes_conferidas(arvore):
    """[(no, [(linha, numero)])] de cada comparacao e de cada atribuicao em MAIUSCULAS com numero que violacoes()
    confere, com ou sem a marca. Os numeros neutros nao pedem marca e ficam de fora."""
    saida = []

    def guardar(no, numeros):
        numeros = [(c.lineno, v) for c, v in numeros if v not in NEUTROS]
        if numeros:
            saida.append((no, numeros))

    def atribuicoes(corpo, em_enum=False):
        for no in corpo:
            if isinstance(no, ast.ClassDef):
                atribuicoes(no.body, em_enum=_eh_enum(no))
            elif em_enum:
                continue
            elif isinstance(no, (ast.If, ast.Try, ast.With)):
                for bloco in ('body', 'orelse', 'finalbody'):
                    atribuicoes(getattr(no, bloco, []))
                for h in getattr(no, 'handlers', []):
                    atribuicoes(h.body)
            elif isinstance(no, (ast.Assign, ast.AnnAssign)) and no.value is not None:
                alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
                if any(isinstance(a, ast.Name) and NOME_MAIUSCULO.match(a.id) for a in alvos):
                    guardar(no, _numeros_em(no.value))

    for no in ast.walk(arvore):
        if isinstance(no, ast.Compare):
            guardar(no, [par for operando in (no.left, *no.comparators) for par in _numeros_diretos(operando)])
    atribuicoes(arvore.body)
    return saida


# a etiqueta num comentario, com motivo ou sem ele
ETIQUETA = re.compile(r'#\s*numero-neutro\b')
FORA = 'fora de toda declaracao com numero que a guarda confere; tire a etiqueta (o porque pode ficar como comentario)'
REPETIDA = 'segunda marca da mesma declaracao; deixe uma, com o motivo das duas'


def marcas_que_sobram(fonte, nome_arquivo='<codigo>'):
    """Lista de (arquivo, linha, motivo) de cada marca que a guarda nao pede. Das repetidas, a primeira fica."""
    marcas = [t.start[0] for t in tokenize.generate_tokens(io.StringIO(fonte).readline)
              if t.type == tokenize.COMMENT and ETIQUETA.search(t.string)]
    if not marcas:
        return []
    faixas = [range(no.lineno, no.end_lineno + 1) for no, _numeros in _declaracoes_conferidas(ast.parse(fonte))]
    achados = []
    ficam = set(marcas)
    for linha in reversed(marcas):
        servidas = [f for f in faixas if linha in f]
        # sobra quando cada declaracao a que ela serve tem outra marca
        if all(any(outra in f for outra in ficam if outra != linha) for f in servidas):
            ficam.discard(linha)
            achados.append((nome_arquivo, linha, REPETIDA if servidas else FORA))
    return achados[::-1]


def ids_referenciados(fonte):
    """ids passados como texto literal para limites.valor / obter / efeito."""
    ids = set()
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.Call) and no.args and isinstance(no.args[0], ast.Constant) and isinstance(no.args[0].value, str):
            f = no.func
            nome = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ''
            dono = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else ''
            if nome in ('valor', 'obter', 'efeito') and dono in ('limites', ''):
                ids.add(no.args[0].value)
    return ids


def _arquivos_do_pacote():
    return sorted(p for p in PASTA_PACOTE.rglob('*.py') if p.name not in ISENTOS)


# ------------------------------------------------------------------ o detector funciona
@pytest.mark.parametrize('codigo, esperado', [
    ('if x > 24:\n    pass\n', [24]),
    ('ok = n in (2, 3)\n', [2, 3]),
    ('LIMIAR = 24\n', [24]),
    ('ORCAMENTO = 512 * MB\n', [512]),
    ('class C:\n    TETO = 0.95\n', [0.95]),
    ('y = -5 < x\n', [-5]),
    ('if x == 0 or x != -1 or x >= 1:\n    pass\n', []),
    ('class Codigo(IntEnum):\n    PORTAO = 10\n', []),
    ('TAMANHO = 26  # numero-neutro: cabecalho do PSD tem 26 bytes\n', []),
    ('TAMANHO = 26  # numero-neutro:\n', [26]),
    ('def f(a):\n    return a[:8]\n', []),
    ('nome = "LIMIAR"\nlimiar = 24\n', []),
    ('if x > limites.valor("prova_pixel.limiar_diferenca"):\n    pass\n', []),
])
def test_detector_de_numeros(codigo, esperado):
    assert [v for _a, _l, v, _m in violacoes(codigo)] == esperado


# ------------------------------------------------------------------ o pacote segue a convencao
def test_nenhum_numero_de_regra_sem_fonte_no_pacote():
    achados = []
    for arq in _arquivos_do_pacote():
        achados += violacoes(arq.read_text(encoding='utf-8'), arq.relative_to(PASTA_PACOTE).as_posix())
    assert not achados, 'numeros de regra fora de fontes-de-limites.json:\n' + '\n'.join(
        '%s:%d  %r  (%s)' % a for a in achados)


# ------------------------------------------------------------------ a marca que sobra
@pytest.mark.parametrize('codigo, esperado', [
    # a marca pedida fica
    ('TAMANHO = 26  # numero-neutro: cabecalho do PSD tem 26 bytes\n', []),
    ('if len(p) == 3:  # numero-neutro: a rota tem 3 partes\n    pass\n', []),
    ('class C:\n    TETO: float = 0.95  # numero-neutro: folga\n', []),
    ('if x:\n    LADO = 2  # numero-neutro: par\n', []),
    ('try:\n    A = 2  # numero-neutro: par\nexcept E:\n    B = 3  # numero-neutro: trio\n', []),
    ('PAR = (2,\n       3)  # numero-neutro: largura e altura\n', []),
    ('ok = (a > 24 and  # numero-neutro: piso\n      b < 30)  # numero-neutro: teto\n', []),
    # fora de declaracao com numero que a guarda confere
    ('meio = (a + b) / 2.0  # numero-neutro: centro\n', [(1, FORA)]),
    ('v = round(v, 4)  # numero-neutro: casas do px\n', [(1, FORA)]),
    ('def f():\n    LADO = 2  # numero-neutro: par\n', [(2, FORA)]),
    ('if x > 0:  # numero-neutro: vazio\n    pass\n', [(1, FORA)]),
    ('UM = 1  # numero-neutro: escala do KV\n', [(1, FORA)]),
    ('class Codigo(IntEnum):\n    PORTAO = 10  # numero-neutro: codigo\n', [(2, FORA)]),
    ('# numero-neutro: cabecalho\nTAMANHO = 26  # numero-neutro: 26 bytes\n', [(1, FORA)]),
    ('if x > 24:  # numero-neutro: piso\n    y = 8  # numero-neutro: bits\n', [(2, FORA)]),
    ('y = 8  # numero-neutro\n', [(1, FORA)]),
    ('y = 8  # noqa  # numero-neutro: bits\n', [(1, FORA)]),
    # a segunda da mesma declaracao
    ('PAR = (2,  # numero-neutro: largura\n       3)  # numero-neutro: altura\n', [(2, REPETIDA)]),
    ('T = {\n    1: 2,  # numero-neutro: a\n    2: 3,  # numero-neutro: b\n    3: 4,  # numero-neutro: c\n}\n',
     [(3, REPETIDA), (4, REPETIDA)]),
    ('ok = n in (2,  # numero-neutro: par\n           3)  # numero-neutro: trio\n', [(2, REPETIDA)]),
    # a de dentro serve a comparacao e a atribuicao; a de fora so repete
    ('A = [2,  # numero-neutro: par\n     x > 24]  # numero-neutro: piso\n', [(1, REPETIDA)]),
    # so o comentario conta
    ('def f():\n    """Use # numero-neutro: motivo."""\n    return "# numero-neutro: x"\n', []),
    ('TEXTO = """\n# numero-neutro: x\n"""\n', []),
])
def test_detector_da_marca_que_sobra(codigo, esperado):
    assert [(linha, motivo) for _a, linha, motivo in marcas_que_sobram(codigo)] == esperado


def test_a_marca_que_fica_basta_para_a_guarda():
    """Sem as marcas que sobram, violacoes() nao acha nada novo: a recusa nunca pede para tirar uma marca pedida."""
    codigo = ('T = {1: 2,  # numero-neutro: a\n     2: x > 5}  # numero-neutro: b\n'
              'ok = (a > 24 and  # numero-neutro: c\n      b < 30)  # numero-neutro: d\n'
              'c = d / 2  # numero-neutro: e\n')
    assert violacoes(codigo) == []
    linhas = codigo.splitlines()
    sobram = [linha for _a, linha, _m in marcas_que_sobram(codigo)]
    assert sobram == [1, 5]
    for linha in sobram:
        linhas[linha - 1] = linhas[linha - 1].split('#')[0]
    assert violacoes('\n'.join(linhas)) == [] and marcas_que_sobram('\n'.join(linhas)) == []


def test_as_declaracoes_da_marca_sao_as_que_a_guarda_confere():
    """_declaracoes_conferidas anda como violacoes(): sem marca nenhuma, as duas acham os mesmos numeros no pacote."""
    fontes = {arq.relative_to(PASTA_PACOTE).as_posix(): arq.read_text(encoding='utf-8')
              for arq in _arquivos_do_pacote()}
    fontes['plantado'] = ('class E(IntEnum):\n    A = 2\n    class C:\n        B = -3\n    if x:\n        D = 4\n'
                          'try:\n    F = 5\nexcept X:\n    G = 6\nelse:\n    H: int = 7\nfinally:\n    I = J = {1: 8}\n'
                          'with a:\n    class K:\n        L = (0, 9)\ndef f():\n    M = 10\n    return 11 < x < 1\n'
                          'n, O = 12, 13\nP: int\nQ = [y for y in z if y != 14]\nR += 15\n')
    for nome, fonte in fontes.items():
        fonte = MARCA.sub('#', fonte)
        pedidos = sorted((linha, v) for _a, linha, v, _m in violacoes(fonte))
        assert sorted(n for _no, ns in _declaracoes_conferidas(ast.parse(fonte)) for n in ns) == pedidos, nome
        assert nome != 'plantado' or {v for _l, v in pedidos} == {-3, 5, 6, 7, 8, 9, 11, 14}


def test_nenhuma_marca_sobra_no_pacote():
    achados = []
    for arq in _arquivos_do_pacote():
        achados += marcas_que_sobram(arq.read_text(encoding='utf-8'), arq.relative_to(PASTA_PACOTE).as_posix())
    assert not achados, '%d marcas numero-neutro que sobram:\n' % len(achados) + '\n'.join(
        '%s:%d  %s' % a for a in achados)


def test_todo_id_usado_no_codigo_existe_no_registro():
    registro = limites.carregar()
    faltando = []
    for arq in _arquivos_do_pacote():
        for lid in ids_referenciados(arq.read_text(encoding='utf-8')):
            if lid not in registro:
                faltando.append('%s: %s' % (arq.name, lid))
    assert not faltando, 'ids usados no codigo sem entrada no registro: %s' % faltando


# ------------------------------------------------------------------ o registro
def test_registro_carrega_e_respeita_as_regras():
    registro = limites.carregar()
    assert registro
    for lim in registro.values():
        assert lim.efeito_efetivo in ('reprova', 'avisa', 'registra')
        if lim.situacao == 'a_calibrar':
            assert lim.efeito_efetivo != 'reprova'
        else:
            assert lim.fonte and lim.valor is not None
        if lim.situacao == 'decidido':
            assert lim.fonte['arquivo'] == 'decisoes-v1.md'
        if lim.situacao == 'medido':
            assert lim.fonte['arquivo'].startswith('pesquisa/')


def test_valores_usados_no_m1():
    assert limites.valor('prova_pixel.limiar_diferenca') == 24
    assert limites.obter('coberta_no_kv.ocupa_canvas_fracao').situacao == 'a_calibrar'
    assert limites.efeito('segredos.padroes') == 'reprova'
    citacao = limites.obter('prova_pixel.limiar_diferenca').citacao()
    assert citacao['limite_id'] == 'prova_pixel.limiar_diferenca' and citacao['fonte']['arquivo'] == 'pesquisa/corpus-testes.md'
    with pytest.raises(ErroLimite):
        limites.valor('prova_pixel.fracao_reprova')  # a calibrar, sem valor
    with pytest.raises(ErroLimite):
        limites.obter('nao.existe')


def test_a_calibrar_nunca_reprova():
    lim = Limite(id='x.y', valor=1, unidade='u', fonte=None, situacao='a_calibrar', efeito='reprova')
    assert lim.efeito_efetivo == 'avisa'


def _gravar_registro(tmp_path, itens):
    caminho = tmp_path / 'registro.json'
    caminho.write_text(json.dumps({'esquema': 'fontes-de-limites/1', 'limites': itens}), encoding='utf-8')
    return caminho


def test_carregador_recusa_registro_errado(tmp_path):
    base = {'id': 'a.b', 'valor': 3, 'unidade': 'px', 'fonte': None, 'situacao': 'medido', 'efeito': 'registra'}
    for item in (base, dict(base, situacao='a_calibrar', efeito='reprova'),
                 dict(base, situacao='decidido', fonte={'arquivo': 'pesquisa/x.md'}),
                 dict(base, situacao='medido', valor=None, fonte={'arquivo': 'pesquisa/x.md'})):
        with pytest.raises(Exception):
            limites.carregar(_gravar_registro(tmp_path, [item]))
        limites.carregar.cache_clear()
    repetido = dict(base, situacao='a_calibrar')
    with pytest.raises(ErroLimite, match='repetido'):
        limites.carregar(_gravar_registro(tmp_path, [repetido, repetido]))
    limites.carregar.cache_clear()


def test_padroes_de_segredo_compilam_e_pegam_exemplos_sinteticos():
    padroes = [re.compile(p['regex']) for p in limites.valor('segredos.padroes')]
    exemplos = ['AIza' + 'A' * 35, 'AKIA' + 'B' * 16, 'ghp_' + 'c' * 36, 'sk-ant-' + 'd' * 24,
                '-----BEGIN RSA ' + 'PRIVATE KEY-----', 'xoxb-' + '1' * 12]
    for ex in exemplos:
        assert any(p.search('texto %s fim' % ex) for p in padroes), ex
    assert not any(p.search('LIQUIDA 2026 PROMO 50% OFF') for p in padroes)


def test_limites_que_decidem_o_codigo_declaram_o_efeito_real():
    """O registro nao pode dizer "registra" para um numero que recusa o arquivo ou para o filho; e um limite a
    calibrar nunca reprova: a parada pede confirmacao do DA."""
    from vapt import leitor
    lims = [limites.obter(i) for i in leitor.LIMITES_QUE_DECIDEM_CODIGO]
    for lim in lims:
        assert lim.efeito != 'registra', lim.id
        if lim.situacao == 'a_calibrar':
            assert lim.efeito_efetivo != 'reprova', lim.id
    rec = leitor.anotar_limites({'tipo': 'orcamento', 'etapa': 'cabecalho', 'motivo': 'x'})
    esperado = 'pede_confirmacao_do_da' if any(l.situacao == 'a_calibrar' for l in lims) else 'reprova'
    assert rec['decisao'] == esperado


def test_limiar_de_quadro_decidido_pelo_corpus():
    lim = limites.obter('quadros.fracao_canvas_grupo_topo')
    assert lim.situacao == 'decidido' and lim.valor == 0.5
    assert lim.fonte['arquivo'] == 'decisoes-v1.md'


# ------------------------------------------------------------------ correcoes da revisao do M2
def test_novos_limites_da_cor_tem_fonte():
    for lid in ('cor.fator_abertura_max', 'cor.tempo_max_s'):
        assert limites.obter(lid).fonte is not None


def test_limites_do_chromium_tem_fonte_e_nota_de_origem():
    for lid in ('chromium.corpo_medicao_px', 'chromium.tempo_max_s'):
        lim = limites.obter(lid)
        assert lim.fonte is not None and lim.situacao == 'a_calibrar' and 'Origem:' in lim.nota


# ------------------------------------------------------------------ limites da entrega (M6)
def test_limites_da_entrega_tem_fonte_sao_usados_e_o_relatorio_cita_todos():
    """Cada entrega.* do registro tem fonte nas decisoes do M6, e usado pelo id no codigo do pacote e e citado no
    relatorio da entrega; a calibrar so avisa ou registra."""
    from vapt.entrega import relatorio
    ids = sorted(i for i in limites.carregar() if i.startswith('entrega.'))
    assert ids
    usados = set()
    for arq in _arquivos_do_pacote():
        fonte = arq.read_text(encoding='utf-8')
        # pelo limites.valor/obter/efeito ou por um ajudante que recebe o id (codificar._sim)
        usados |= ids_referenciados(fonte) | {no.value for no in ast.walk(ast.parse(fonte))
                                              if isinstance(no, ast.Constant) and no.value in ids}
    assert [i for i in ids if i not in usados] == []
    for i in ids:
        lim = limites.obter(i)
        assert lim.fonte['arquivo'] == 'decisoes-v1.md' and 'M6' in lim.fonte['secao'], i
        if lim.situacao == 'a_calibrar':
            assert lim.efeito_efetivo in ('avisa', 'registra'), i
    assert {c['limite_id'] for c in relatorio.citacoes_da_entrega()} >= set(ids)
    assert limites.efeito('entrega.peso_reprova_acima_da_leitura_decimal') == 'reprova'
    assert limites.efeito('entrega.tolerancia_area_px') == 'reprova' and limites.valor('entrega.tolerancia_area_px') == 0
