# -*- coding: utf-8 -*-
"""So leitura. Diz se uma mudanca no repositorio do Vapt mexeu so em comentarios e docstrings, e lista as guardas
que leem a fonte como texto e quebrariam mesmo com o codigo igual.

Uso (com o python do .venv do Vapt):
  dev/so_comentarios.py [--repo PASTA] [--base REV] [--alvo REV] [--esperados A,B,C] [--json ARQ]
  dev/so_comentarios.py --pasta-base PASTA --pasta-alvo PASTA [--esperados A,B,C] [--json ARQ]
  dev/so_comentarios.py --autoteste
Exemplos:
  dev/so_comentarios.py --base HEAD~1 --alvo HEAD       # o ultimo commit
  dev/so_comentarios.py --base HEAD                     # a arvore de trabalho contra o HEAD
  dev/so_comentarios.py --base HEAD --esperados CHANGELOG.md,testes/test_documentos.py
  dev/so_comentarios.py --pasta-base copia --pasta-alvo arvore

O repositorio padrao e a pasta acima de dev/. Sem --alvo, o alvo e a arvore de trabalho, com os arquivos que o
.gitignore nao exclui.

--esperados: os arquivos que a entrega pode mudar fora de comentario, separados por virgula. Um item vale pelo
caminho a partir da raiz, pelo fim do caminho (testes/test_x.py acha plugins/vapt/testes/test_x.py), por pasta
(com / no fim) ou por padrao com * e ?. Um arquivo esperado pode mudar o codigo, entrar ou sair sem contar contra.
Qualquer outro arquivo com codigo mudado conta contra o veredito. O esperado que nao mudou so aparece no resumo.

--pasta-base e --pasta-alvo: compara duas pastas com a mesma raiz, byte a byte, sem git. Servem para uma copia sem
.git. Ficam de fora as pastas .git, .venv, __pycache__ e .pytest_cache e os arquivos .pyc e .pyo.

Como mede:
  .py         os tokens do tokenize sem COMMENT, NL e ENCODING, com cada docstring (o primeiro texto do modulo, da
              classe e da funcao, achado pelo ast) e o NEWLINE dela tirados. Tokens iguais: so comentario ou
              docstring. Tokens diferentes e ast igual (sem docstrings): so formato do codigo (quebra de linha,
              espaco). O resto: codigo. O comentario de codificacao das duas primeiras linhas (coding: X) conta
              como codigo, porque muda como o Python le o arquivo; sem ele, vale utf-8.
  .js, .mjs   um lexer pequeno (texto, template, regex, comentario) e os tokens sem comentario e sem espaco. Uma
              quebra de linha entre dois tokens vira um marcador so (a insercao automatica de ponto e virgula
              depende dela). Depois de ) e ], a barra e divisao, menos no ) de if, while, for e with, depois do
              qual vem um comando e a barra abre regex.
  .css        tira os comentarios /* */ fora de texto entre aspas. O comentario sai sem deixar espaco no lugar,
              como no leitor de CSS.
  .html       tira os comentarios <!-- -->. Le a pagina como ela e: sem script nem style dentro dela.
              No css e no html, cada sequencia de espacos vira um espaco so e o resto se compara como codigo. O
              espaco conta inteiro onde ele aparece na peca: no texto entre aspas do css e, no html, no valor de
              atributo e dentro de pre, textarea, script e style. Resto igual com algum comentario trocado: so
              comentario. Resto igual so com espaco trocado: so formato.
  outros      os demais arquivos que mudaram aparecem em "outros" e contam contra, menos os esperados.
O fim de linha se normaliza para LF antes de comparar, e a troca aparece no detalhe do arquivo.

Alem do veredito, lista os alertas das guardas que leem o texto da fonte com os comentarios: marcas numero-neutro,
varreduras de texto do motor, do tela.js, do tela.html e do tela.css, a Ajuda do palco no tela.html (o trecho de
ed-ajuda-painel nunca cita Alt), o detector de import em texto dos testes e o vocabulario da regressao
(regressao/executar.vocabulario_do_motor junta as palavras das constantes de texto do motor, docstrings incluidas).
Do vocabulario saem duas listas: as palavras que entram e as que saem. Os alertas de estilo avisam de palavra de
historia e de letra fora do ASCII no comentario que mudou.

Nunca escreve no repositorio nem nas pastas: usa so git diff, git show, git ls-files e git ls-tree, e le os
arquivos. O autoteste monta as pastas dele numa pasta temporaria do sistema.
Saida: um resumo em texto e, com --json ARQ, o detalhe em JSON (fora do repositorio e das pastas). Codigo de saida 0
quando so comentarios e docstrings mudaram fora dos esperados e nenhuma guarda quebra, 1 quando o codigo mudou ou ha
outros arquivos fora dos esperados, 2 quando so ha alerta de guarda que quebra.
"""
import argparse
import ast
import codecs
import fnmatch
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import tokenize
from pathlib import Path

REPO_PADRAO = Path(__file__).resolve().parents[1]
MOTOR = 'plugins/vapt/motor/vapt/'
TESTES = 'plugins/vapt/testes/'
TELA_JS = 'plugins/vapt/tela/tela.js'
TELA_HTML = 'plugins/vapt/tela/tela.html'
TELA_CSS = 'plugins/vapt/tela/tela.css'
# o que o modo das pastas nunca le: o git, o ambiente e o que o python e o pytest gravam ao rodar
PASTAS_IGNORADAS = frozenset({'.git', '.venv', '__pycache__', '.pytest_cache'})
SUFIXOS_IGNORADOS = ('.pyc', '.pyo')


# ------------------------------------------------------------------ de onde vem o texto
def _decodificar(dados):
    """Texto com o fim de linha normalizado para LF, e se o arquivo tinha CRLF."""
    return dados.decode('utf-8').replace('\r\n', '\n'), b'\r\n' in dados


def git(repo, *args):
    r = subprocess.run(['git', '-C', str(repo)] + list(args), capture_output=True)
    if r.returncode != 0:
        raise RuntimeError('git %s: %s' % (' '.join(args), r.stderr.decode('utf-8', 'replace').strip()))
    return r.stdout


class FonteGit:
    """Duas revisoes do repositorio, ou uma revisao e a arvore de trabalho (alvo None). So leitura."""

    def __init__(self, repo, base, alvo):
        self.repo, self.base, self.alvo = Path(repo), base, alvo
        self.rotulos = (base, alvo or 'arvore')
        self.protegidas = [self.repo]

    def _rev(self, lado):
        return self.base if lado == 'base' else self.alvo

    def mudados(self):
        """[(situacao, caminho)] com A, D ou M, sem renomeacao."""
        args = ['diff', '--name-status', '--no-renames', '-z', self.base] + ([self.alvo] if self.alvo else [])
        partes = [p for p in git(self.repo, *args).decode('utf-8').split('\0') if p]
        saida = [(partes[i][0], partes[i + 1]) for i in range(0, len(partes), 2)]
        if self.alvo is None:
            soltos = git(self.repo, 'ls-files', '--others', '--exclude-standard', '-z').decode('utf-8').split('\0')
            saida += [('A', p) for p in soltos if p]
        return saida

    def texto(self, lado, caminho):
        rev = self._rev(lado)
        if rev is None:
            return _decodificar((self.repo / caminho).read_bytes())
        return _decodificar(git(self.repo, 'show', '%s:%s' % (rev, caminho)))

    def arquivos(self, lado, prefixo):
        rev = self._rev(lado)
        if rev is None:
            bruto = git(self.repo, 'ls-files', '-z', '--cached', '--others', '--exclude-standard', prefixo)
            return [p for p in bruto.decode('utf-8').split('\0') if p and (self.repo / p).exists()]
        bruto = git(self.repo, 'ls-tree', '-r', '--name-only', '-z', rev, prefixo)
        return [p for p in bruto.decode('utf-8').split('\0') if p]


class FontePastas:
    """Duas pastas com a mesma raiz, sem git. Um arquivo so numa delas entrou ou saiu; nas duas, mudou se os bytes
    diferem."""

    def __init__(self, base, alvo):
        self.raizes = {'base': Path(base), 'alvo': Path(alvo)}
        for lado, raiz in self.raizes.items():
            if not raiz.is_dir():
                raise SystemExit('a pasta %s nao existe: %s' % (lado, raiz))
        self.rotulos = (str(base), str(alvo))
        self.protegidas = list(self.raizes.values())
        self._listas = {}

    def _todos(self, lado):
        if lado not in self._listas:
            raiz, achados = self.raizes[lado], []
            for pasta, subpastas, arquivos in os.walk(raiz):
                subpastas[:] = sorted(s for s in subpastas if s not in PASTAS_IGNORADAS)
                for nome in arquivos:
                    if not nome.endswith(SUFIXOS_IGNORADOS):
                        achados.append((Path(pasta) / nome).relative_to(raiz).as_posix())
            self._listas[lado] = sorted(achados)
        return self._listas[lado]

    def mudados(self):
        base, alvo = set(self._todos('base')), set(self._todos('alvo'))
        saida = []
        for caminho in sorted(base | alvo):
            if caminho not in alvo:
                saida.append(('D', caminho))
            elif caminho not in base:
                saida.append(('A', caminho))
            elif (self.raizes['base'] / caminho).read_bytes() != (self.raizes['alvo'] / caminho).read_bytes():
                saida.append(('M', caminho))
        return saida

    def texto(self, lado, caminho):
        return _decodificar((self.raizes[lado] / caminho).read_bytes())

    def arquivos(self, lado, prefixo):
        return [p for p in self._todos(lado) if p.startswith(prefixo)]


# ------------------------------------------------------------------ python
def _nos_com_docstring(arvore):
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.body:
            p = no.body[0]
            if isinstance(p, ast.Expr) and isinstance(p.value, ast.Constant) and isinstance(p.value.value, str):
                yield no, p.value


def docstrings(arvore):
    """{nome qualificado: texto} das docstrings."""
    nomes = {}

    def andar(no, prefixo):
        for filho in ast.iter_child_nodes(no):
            if isinstance(filho, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                nomes[id(filho)] = prefixo + filho.name
                andar(filho, prefixo + filho.name + '.')
            else:
                andar(filho, prefixo)
    andar(arvore, '')
    saida = {}
    for no, const in _nos_com_docstring(arvore):
        chave = '<modulo>' if isinstance(no, ast.Module) else nomes.get(id(no), '?')
        while chave in saida:
            chave += "'"
        saida[chave] = const.value
    return saida


def _faixas_de_docstring(arvore):
    return [((c.lineno, c.col_offset), (c.end_lineno, c.end_col_offset)) for _no, c in _nos_com_docstring(arvore)]


def tokens_py(texto):
    """[(tipo, texto)] sem comentario, sem NL e sem docstring; e a lista dos comentarios."""
    arvore = ast.parse(texto)
    faixas = _faixas_de_docstring(arvore)
    saida, comentarios = [], []
    tirar_newline = False
    for t in tokenize.generate_tokens(io.StringIO(texto).readline):
        if t.type == tokenize.COMMENT:
            comentarios.append((t.start[0], t.string))
            continue
        if t.type in (tokenize.NL, tokenize.ENCODING):
            continue
        if t.type == tokenize.STRING and any(a <= t.start and t.end <= b for a, b in faixas):
            tirar_newline = True
            continue
        if tirar_newline and t.type == tokenize.NEWLINE:
            tirar_newline = False
            continue
        tirar_newline = False
        saida.append((tokenize.tok_name[t.type], t.string))
    return saida, comentarios


class _SemDocstring(ast.NodeTransformer):
    def _tirar(self, no):
        self.generic_visit(no)
        if no.body and isinstance(no.body[0], ast.Expr) and isinstance(no.body[0].value, ast.Constant) \
                and isinstance(no.body[0].value.value, str):
            no.body = no.body[1:] or [ast.Pass()]
        return no

    visit_Module = visit_ClassDef = visit_FunctionDef = visit_AsyncFunctionDef = _tirar


def ast_sem_docstring(texto):
    return ast.dump(_SemDocstring().visit(ast.parse(texto)), include_attributes=False)


def _primeira_diferenca(tv, tn, contexto=False):
    for i, (a, b) in enumerate(zip(tv, tn)):
        if a != b:
            saida = {'indice': i, 'antes': a, 'depois': b}
            if contexto:
                saida['contexto_depois'] = [t[1] for t in tn[max(0, i - 4):i + 4]]
            return saida
    return {'indice': min(len(tv), len(tn)), 'antes': tv[len(tn):][:1], 'depois': tn[len(tv):][:1]}


_COOKIE = re.compile(r'^[ \t\f]*#.*?coding[:=][ \t]*([-\w.]+)')


def codificacao_py(texto):
    """A codificacao que o Python usa para ler o arquivo: a do comentario coding das duas primeiras linhas, ou
    utf-8. O nome sai normalizado pelo codecs, para utf8 e utf-8 serem a mesma."""
    for linha in texto.split('\n')[:2]:
        m = _COOKIE.match(linha)
        if m:
            try:
                return codecs.lookup(m.group(1)).name
            except LookupError:
                return m.group(1)
    return codecs.lookup('utf-8').name


def comparar_py(velho, novo):
    tv, cv = tokens_py(velho)
    tn, cn = tokens_py(novo)
    dv, dn = docstrings(ast.parse(velho)), docstrings(ast.parse(novo))
    docs_mudadas = sorted(k for k in set(dv) | set(dn) if dv.get(k) != dn.get(k))
    com_v, com_n = [c for _l, c in cv], [c for _l, c in cn]
    # o comentario coding muda como o Python le o arquivo: conta como codigo
    cod_v, cod_n = codificacao_py(velho), codificacao_py(novo)
    if cod_v != cod_n:
        tipo = 'codigo'
    elif tv == tn:
        tipo = 'so_comentario_e_docstring'
    elif ast_sem_docstring(velho) == ast_sem_docstring(novo):
        tipo = 'so_formato'
    else:
        tipo = 'codigo'
    if tipo == 'so_comentario_e_docstring':
        diferenca = None
    elif cod_v != cod_n:
        diferenca = {'indice': 0, 'antes': ('CODIFICACAO', cod_v), 'depois': ('CODIFICACAO', cod_n)}
    else:
        diferenca = _primeira_diferenca(tv, tn)
    return {'tipo': tipo, 'docstrings_mudadas': docs_mudadas,
            'comentarios': {'antes': len(com_v), 'depois': len(com_n),
                            'tirados': len(set(com_v) - set(com_n)), 'postos': len(set(com_n) - set(com_v))},
            'primeira_diferenca': diferenca,
            'comentarios_novos': sorted(set(com_n) - set(com_v)),
            'docstrings_novas': {k: dn[k] for k in docs_mudadas if k in dn}}


def textos_py(novo):
    """Os comentarios e as docstrings de um arquivo que entrou, para os alertas."""
    _t, com = tokens_py(novo)
    return {'comentarios_novos': sorted({c for _l, c in com}), 'docstrings_novas': docstrings(ast.parse(novo))}


# ------------------------------------------------------------------ javascript
_PALAVRAS_ANTES_DE_REGEX = {'return', 'typeof', 'case', 'do', 'else', 'in', 'of', 'new', 'delete', 'void', 'throw',
                            'instanceof', 'yield', 'await'}
_PONTUACAO_ANTES_DE_REGEX = set('(,=:[!&|?{};+-*%<>~^')
_PONTUACAO = ['>>>=', '...', '===', '!==', '**=', '<<=', '>>=', '>>>', '&&=', '||=', '??=', '=>', '==', '!=', '<=',
              '>=', '&&', '||', '??', '?.', '++', '--', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<', '>>',
              '**']
_ID = re.compile(r'[A-Za-z_$\u00c0-\uffff][\w$\u00c0-\uffff]*')
_NUM = re.compile(r'0[xX][0-9a-fA-F_]+n?|0[bB][01_]+n?|0[oO][0-7_]+n?|(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?n?')


_PALAVRAS_DE_CONTROLE = {'if', 'while', 'for', 'with'}


class ErroLexer(Exception):
    pass


def _antes_do_parentese(saida):
    """O nome logo antes do ( que o ultimo ) de saida fecha, ou None quando antes dele nao vem um nome."""
    fundo = 0
    for k in range(len(saida) - 1, -1, -1):
        tipo, valor = saida[k]
        if tipo != 'P' or valor not in '()':
            continue
        fundo += 1 if valor == ')' else -1
        if fundo == 0:
            for t in reversed(saida[:k]):
                if t[0] != 'NL':
                    return t[1] if t[0] == 'ID' else None
            return None
    return None


def tokens_js(texto):
    """([(tipo, texto)] sem comentario e sem espaco, com 'NL' onde havia quebra de linha), [comentarios]."""
    saida, comentarios = [], []
    i, n = 0, len(texto)
    pilha = []  # profundidade de chaves de cada ${ aberto num template
    quebra = False

    def ultimo():
        for t in reversed(saida):
            if t[0] != 'NL':
                return t
        return None

    def por(tipo, valor):
        nonlocal quebra
        if quebra and saida:
            saida.append(('NL', ''))
        quebra = False
        saida.append((tipo, valor))

    def ler_template(j):
        """Le de j (logo depois de ` ou de }) ate o fim do pedaco; devolve (pedaco, j, abriu_expr)."""
        k = j
        while k < n:
            c = texto[k]
            if c == '\\':
                k += 2
                continue
            if c == '`':
                return texto[j:k + 1], k + 1, False
            if c == '$' and k + 1 < n and texto[k + 1] == '{':
                return texto[j:k + 2], k + 2, True
            k += 1
        raise ErroLexer('template sem fim')

    while i < n:
        c = texto[i]
        if c in ' \t\r\ufeff\u00a0':
            i += 1
            continue
        if c == '\n' or c in '\u2028\u2029':
            quebra = True
            i += 1
            continue
        if texto.startswith('//', i):
            j = texto.find('\n', i)
            j = n if j < 0 else j
            comentarios.append(texto[i:j])
            i = j
            continue
        if texto.startswith('/*', i):
            j = texto.find('*/', i + 2)
            if j < 0:
                raise ErroLexer('comentario sem fim')
            corpo = texto[i:j + 2]
            comentarios.append(corpo)
            if '\n' in corpo:
                quebra = True
            i = j + 2
            continue
        if c in '\'"':
            j = i + 1
            while j < n and texto[j] != c:
                if texto[j] == '\\':
                    j += 1
                elif texto[j] == '\n':
                    raise ErroLexer('texto sem fim na posicao %d' % i)
                j += 1
            por('STR', texto[i:j + 1])
            i = j + 1
            continue
        if c == '`':
            pedaco, i, abriu = ler_template(i + 1)
            por('TPL', '`' + pedaco)
            if abriu:
                pilha.append(0)
            continue
        if c == '}' and pilha and pilha[-1] == 0:
            pilha.pop()
            pedaco, i, abriu = ler_template(i + 1)
            por('TPL', '}' + pedaco)
            if abriu:
                pilha.append(0)
            continue
        if c == '/':
            u = ultimo()
            eh_regex = (u is None or (u[0] == 'P' and u[1] in _PONTUACAO_ANTES_DE_REGEX | {'=>', '&&', '||', '??',
                                                                                          '===', '!==', '==', '!='})
                        or (u[0] == 'ID' and u[1] in _PALAVRAS_ANTES_DE_REGEX)
                        or (u[0] == 'P' and u[1].endswith('=')))
            if u is not None and u[0] == 'P' and u[1] in (')', ']'):
                # depois do ) de if, while, for e with vem um comando, e a barra abre regex; no resto e divisao
                eh_regex = u[1] == ')' and _antes_do_parentese(saida) in _PALAVRAS_DE_CONTROLE
            if eh_regex:
                j, classe = i + 1, False
                while j < n:
                    d = texto[j]
                    if d == '\\':
                        j += 2
                        continue
                    if d == '\n':
                        raise ErroLexer('regex sem fim na posicao %d' % i)
                    if d == '[':
                        classe = True
                    elif d == ']':
                        classe = False
                    elif d == '/' and not classe:
                        break
                    j += 1
                j += 1
                m = re.compile(r'[a-z]*').match(texto, j)
                por('RE', texto[i:m.end()])
                i = m.end()
                continue
        m = _ID.match(texto, i)
        if m:
            por('ID', m.group(0))
            i = m.end()
            continue
        m = _NUM.match(texto, i)
        if m and m.group(0):
            por('NUM', m.group(0))
            i = m.end()
            continue
        for p in _PONTUACAO:
            if texto.startswith(p, i):
                por('P', p)
                i += len(p)
                break
        else:
            if c == '{' and pilha:
                pilha[-1] += 1
            elif c == '}' and pilha:
                pilha[-1] -= 1
            por('P', c)
            i += 1
    if pilha:
        raise ErroLexer('template aberto no fim')
    return saida, comentarios


def comparar_js(velho, novo):
    tv, cv = tokens_js(velho)
    tn, cn = tokens_js(novo)
    tipo = 'so_comentario' if tv == tn else 'codigo'
    return {'tipo': tipo, 'comentarios': {'antes': len(cv), 'depois': len(cn), 'tirados': len(set(cv) - set(cn)),
                                          'postos': len(set(cn) - set(cv))},
            'primeira_diferenca': None if tipo == 'so_comentario' else _primeira_diferenca(tv, tn, contexto=True),
            'comentarios_novos': sorted(set(cn) - set(cv))}


def textos_js(novo):
    return {'comentarios_novos': sorted(set(tokens_js(novo)[1]))}


# ------------------------------------------------------------------ css e html
def sem_comentario_css(texto):
    """(o texto sem os comentarios /* */, [comentarios]). Texto entre aspas fica inteiro, mesmo com /* dentro."""
    partes, comentarios = [], []
    i, n, inicio = 0, len(texto), 0
    while i < n:
        c = texto[i]
        if c in '\'"':
            j = i + 1
            while j < n and texto[j] != c:
                if texto[j] == '\\':
                    j += 1
                elif texto[j] == '\n':
                    raise ErroLexer('texto sem fim no css na posicao %d' % i)
                j += 1
            i = j + 1
            continue
        if texto.startswith('/*', i):
            j = texto.find('*/', i + 2)
            if j < 0:
                raise ErroLexer('comentario sem fim no css')
            partes.append(texto[inicio:i])
            comentarios.append(texto[i:j + 2])
            i = inicio = j + 2
            continue
        i += 1
    partes.append(texto[inicio:])
    return ''.join(partes), comentarios


def sem_comentario_html(texto):
    """(o texto sem os comentarios <!-- -->, [comentarios])."""
    partes, comentarios = [], []
    i = 0
    while True:
        j = texto.find('<!--', i)
        if j < 0:
            partes.append(texto[i:])
            return ''.join(partes), comentarios
        k = texto.find('-->', j + 4)
        if k < 0:
            raise ErroLexer('comentario sem fim no html')
        partes.append(texto[i:j])
        comentarios.append(texto[j:k + 3])
        i = k + 3


def _partes_css(texto):
    """[(livre, pedaco)] do css sem comentario: o texto entre aspas fica preso, porque o espaco dele aparece."""
    partes, i, n, inicio = [], 0, len(texto), 0
    while i < n:
        c = texto[i]
        if c not in '\'"':
            i += 1
            continue
        j = i + 1
        while j < n and texto[j] != c:
            if texto[j] == '\\':
                j += 1
            elif texto[j] == '\n':
                raise ErroLexer('texto sem fim no css na posicao %d' % i)
            j += 1
        partes += [(True, texto[inicio:i]), (False, texto[i:j + 1])]
        i = inicio = j + 1
    partes.append((True, texto[inicio:]))
    return partes


_TAG_HTML = re.compile(r'<(/?)([A-Za-z][\w-]*)')
_CRUS_HTML = ('pre', 'textarea', 'script', 'style')


def _partes_html(texto):
    """[(livre, pedaco)] do html sem comentario: o valor de atributo entre aspas e o miolo de pre, textarea, script
    e style ficam presos, porque o espaco deles aparece na pagina ou muda o codigo."""
    partes, i, n, inicio = [], 0, len(texto), 0
    while i < n:
        m = _TAG_HTML.match(texto, i) if texto[i] == '<' else None
        if m is None:
            i += 1
            continue
        j = m.end()
        while j < n and texto[j] != '>':
            if texto[j] in '\'"':
                k = texto.find(texto[j], j + 1)
                if k < 0:
                    raise ErroLexer('valor de atributo sem fim no html na posicao %d' % j)
                partes += [(True, texto[inicio:j]), (False, texto[j:k + 1])]
                inicio = j = k + 1
                continue
            j += 1
        j = min(j + 1, n)
        nome = m.group(2).lower()
        if not m.group(1) and nome in _CRUS_HTML:
            fim = re.compile(r'</' + nome + r'\b', re.I).search(texto, j)
            k = n if fim is None else fim.start()
            partes += [(True, texto[inicio:j]), (False, texto[j:k])]
            inicio = j = k
        i = j
    partes.append((True, texto[inicio:]))
    return partes


def _juntar_espacos(partes):
    """Junta cada sequencia de espacos num espaco so, mas so nas partes livres."""
    return ''.join(re.sub(r'\s+', ' ', p) if livre else p for livre, p in partes).strip()


def _comparar_marcado(velho, novo, tirar, partes):
    """O css e o html: o resto sem comentario, com os espacos juntados fora do que aparece na peca, e igual ou
    nao."""
    rv, cv = tirar(velho)
    rn, cn = tirar(novo)
    jv, jn = _juntar_espacos(partes(rv)), _juntar_espacos(partes(rn))
    if jv != jn:
        tipo = 'codigo'
    elif cv != cn or rv == rn:
        tipo = 'so_comentario'
    else:
        tipo = 'so_formato'
    primeiro = None
    if tipo == 'codigo':
        i = next((k for k, (a, b) in enumerate(zip(jv, jn)) if a != b), min(len(jv), len(jn)))
        primeiro = {'indice': i, 'antes': jv[max(0, i - 40):i + 40], 'depois': jn[max(0, i - 40):i + 40]}
    return {'tipo': tipo, 'comentarios': {'antes': len(cv), 'depois': len(cn), 'tirados': len(set(cv) - set(cn)),
                                          'postos': len(set(cn) - set(cv))},
            'primeira_diferenca': primeiro, 'comentarios_novos': sorted(set(cn) - set(cv))}


def comparar_css(velho, novo):
    return _comparar_marcado(velho, novo, sem_comentario_css, _partes_css)


def comparar_html(velho, novo):
    return _comparar_marcado(velho, novo, sem_comentario_html, _partes_html)


def textos_css(novo):
    return {'comentarios_novos': sorted(set(sem_comentario_css(novo)[1]))}


def textos_html(novo):
    return {'comentarios_novos': sorted(set(sem_comentario_html(novo)[1]))}


# ------------------------------------------------------------------ alertas das guardas que leem a fonte como texto
NUMERO_NEUTRO = re.compile(r'#\s*numero-neutro:\s*\S')
NEUTROS = {0, 1, -1}
NOME_MAIUSCULO = re.compile(r'^_?[A-Z][A-Z0-9_]*$')


def _numero(no):
    if isinstance(no, ast.UnaryOp) and isinstance(no.op, (ast.USub, ast.UAdd)):
        v = _numero(no.operand)
        return None if v is None else (-v if isinstance(no.op, ast.USub) else v)
    if isinstance(no, ast.Constant) and isinstance(no.value, (int, float, complex)) and not isinstance(no.value, bool):
        return no.value
    return None


def violacoes_numero(fonte):
    """Copia do detector de testes/test_limites.py (numero de regra sem fonte e sem a marca numero-neutro)."""
    arvore = ast.parse(fonte)
    linhas = fonte.splitlines()
    achados = []

    def marcada(no):
        fim = getattr(no, 'end_lineno', no.lineno)
        return any(NUMERO_NEUTRO.search(linhas[i - 1]) for i in range(no.lineno, fim + 1) if i - 1 < len(linhas))

    def diretos(no):
        if isinstance(no, (ast.Tuple, ast.List, ast.Set)):
            for e in no.elts:
                yield from diretos(e)
            return
        v = _numero(no)
        if v is not None:
            yield no, v

    def de_sinal(c, raiz):
        return any(isinstance(x, ast.UnaryOp) and x.operand is c for x in ast.walk(raiz))

    def registrar(no, v, alvo):
        if v not in NEUTROS and not marcada(alvo):
            achados.append((no.lineno, v))

    for no in ast.walk(arvore):
        if isinstance(no, ast.Compare):
            for op in [no.left, *no.comparators]:
                for c, v in diretos(op):
                    registrar(c, v, no)

    def eh_enum(classe):
        for b in classe.bases:
            nome = b.id if isinstance(b, ast.Name) else b.attr if isinstance(b, ast.Attribute) else ''
            if nome.endswith('Enum') or nome in ('IntFlag', 'Flag'):
                return True
        return False

    def atribs(corpo, em_enum=False):
        for no in corpo:
            if isinstance(no, ast.ClassDef):
                atribs(no.body, eh_enum(no))
                continue
            if em_enum:
                continue
            alvos, valor = [], None
            if isinstance(no, ast.Assign):
                alvos, valor = no.targets, no.value
            elif isinstance(no, ast.AnnAssign) and no.value is not None:
                alvos, valor = [no.target], no.value
            nomes = [a.id for a in alvos if isinstance(a, ast.Name)]
            if valor is not None and any(NOME_MAIUSCULO.match(x) for x in nomes):
                for f in ast.walk(valor):
                    v = _numero(f)
                    if v is not None and not (isinstance(f, ast.Constant) and de_sinal(f, valor)):
                        registrar(f, v, no)
            if isinstance(no, (ast.If, ast.Try, ast.With)):
                for bloco in ('body', 'orelse', 'finalbody'):
                    atribs(getattr(no, bloco, []) or [], em_enum)
                for h in getattr(no, 'handlers', []) or []:
                    atribs(h.body, em_enum)
    atribs(arvore.body)
    return achados


# (arquivo ou prefixo, regex proibida no texto inteiro, teste que le). O texto inteiro inclui comentario e docstring.
PROIBIDOS_NO_TEXTO_PY = [
    (MOTOR, re.compile(r'wintypes'), 'test_plataforma_windows::test_wintypes_so_no_isolador (fora de plataforma/windows.py)'),
    (MOTOR, re.compile(r'ficam instaladas na máquina|nunca recebe nem guarda arquivo de fonte|instale a fonte|'
                       r'instalar a fonte|não lê arquivo de fonte', re.I),
     'test_fontes::test_mensagens_do_motor_nao_mandam_instalar_fonte'),
    (MOTOR + 'derivacao/nucleo.py', re.compile(r'rascunho\.json|tela\.rascunho'),
     'test_tela_escrita::test_preparar_da_derivacao_le_so_o_briefing_confirmado (inspect.getsource)'),
    (MOTOR + 'derivacao/familia.py', re.compile(r'open\(|pathlib|subprocess|socket|contratos\.|json\.load|smart_object'),
     'test_familia_transferencia::test_o_modulo_e_puro'),
    (MOTOR + 'derivacao/silhueta.py', re.compile(r'psd_tools|smart_object'), 'test_silhueta (fonte lida como texto)'),
    (MOTOR + 'ds/silhueta_filho.py', re.compile(r'psd_tools|smart_object'), 'test_silhueta (fonte lida como texto)'),
    (MOTOR + 'ds/silhueta.py', re.compile(r'psd_tools|smart_object'), 'test_silhueta (fonte lida como texto)'),
    (MOTOR + 'tela/atos.py', re.compile(r"'entregar'|'parametros-entrega'"),
     'test_humano_textos_da::test_atos_sem_botao_sao_os_que_a_tela_nao_tem (inspect.getsource)'),
    (MOTOR + 'briefing/modelo.py', re.compile(r"_erro\('[a-z_]+'"),
     'test_tela_espera_das_familias::_codigos_da_conferencia (le _erro(...) do texto, so aviso se o numero mudar)'),
]
# (arquivo, funcao, regex proibida no texto da funcao com comentario e docstring, teste)
PROIBIDOS_NA_FUNCAO = [
    (MOTOR + 'chromium/navegador.py', 'imprimir', re.compile(r'pg\.pdf\(|path='), 'test_render::test_pdf_nunca_tem_caminho_de_arquivo'),
    (MOTOR + 'chromium/navegador.py', 'imprimir_pdf', re.compile(r'pg\.pdf\(|path='), 'test_render::test_pdf_nunca_tem_caminho_de_arquivo'),
    (MOTOR + 'derivacao/proposta.py', 'layout_do_membro', re.compile(r'_resolver|reencaixar'),
     'test_tela_nao_mexido_fica_parado (inspect.getsource)'),
]
# (arquivo, textos que a docstring do modulo precisa ter, teste)
EXIGIDOS_NA_DOCSTRING = [
    (MOTOR + 'cor/__init__.py', ('smart object', 'revista em 31/10'),
     'test_regressao::test_textos_da_regressao_e_da_cor_atualizados (le cor.__doc__)'),
]
# o texto inteiro do tela.js: (regex, maximo de ocorrencias ou None para "nenhuma", teste)
TELA_JS_CONTAGENS = [
    (re.compile('[—–]'), 0, 'test_fonte_da_tela::test_textos_da_tela_sem_travessao_e_sem_html_de_cliente'),
    (re.compile(r'não é [^,.]{1,40}, é '), 0, 'idem (nao e X, e Y)'),
    (re.compile(r'https?://|//[a-z0-9]'), 0, 'idem (URL ou // colado: comentario sem espaco; sem http://www.w3.org)'),
    (re.compile(r'local\('), 0, 'idem'),
    (re.compile(r'innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function|setAttribute\(\'on|srcdoc|'
                r"method:'POST'"), 0, 'idem (proibidos, tambem em comentario)'),
    (re.compile(r"method: 'POST'"), 1, 'idem (exatamente 1)'),
    (re.compile(r'fetch\('), 2, 'idem (exatamente 2)'),
    (re.compile(r'volta ao DA', re.I), 0, 'test_tela_nao_diz_volta_ao_da_e_da_nome_a_toda_funcao'),
    (re.compile(r'Faltam confirmar'), 0, 'test_texto_da_tela_nao_fala_em_motor'),
    (re.compile(r'function alvoDoLido|function comAlvo|indexOf\(\'medida em pixels\'\)|e\.message === \'rota 403\''), 0,
     'test_pagina_decide_pelo_codigo_da_recusa_e_pelo_alvo_do_servidor'),
    (re.compile(r"titulo: 'título'"), 0, 'test_tela_nao_diz_volta_ao_da...'),
    (re.compile(r'Escreva os formatos'), 0, 'test_job_sem_formato_diz_a_mesma_frase_nos_tres_textos'),
    (re.compile(r"'apoio de desenho, não gravado'"), 1, 'test_rotulo_do_elemento_fantasma_sem_o_aviso_repetido (exatamente 1)'),
    (re.compile(r"textContent = 'Faltam ' \+ lista\.length"), 0, 'test_contador_concorda_com_o_numero'),
    (re.compile(r"confirmada['\"]?\]?\s*=\s*false"), 1, 'test_so_tirar_confirmacao_tira_a_confirmacao_na_pagina (1, dentro de tirarConfirmacao)'),
    (re.compile(r"delete\s+[\w.\[\]'\"]+\.confirmacao\b"), 1, 'idem'),
    (re.compile(r'sugest[aã]o acerto'), 0, 'test_sugestao_acerto::test_acerto_nao_e_ato_do_da_nem_aparece_na_tela'),
    (re.compile(r'Versões do briefing|Nenhuma versão salva ainda\.|Cada versão diz quando foi salva|'
                r"'Falta o tipo de arquivo'|etiqueta-painel|A tela perdeu a conexão|o Vapt tenta salvar de novo sozinho|"
                r'Faça uma mudança para salvar de novo'), 0, 'test_tela_passo5_e_acabamento::test_frases_e_letra_minima_na_fonte_da_pagina'),
    (re.compile(r'// ESPELHO, comeco'), 1, 'test_tela_espelho e test_fonte_da_tela (marca do bloco, exatamente 1)'),
    (re.compile(r'// ESPELHO, fim'), 1, 'idem'),
    (re.compile(r"'(?:spec_por_confirmar|mestre_por_confirmar|familia_sem_confirmacao|formato_devolvido|quebra_sem_medida|"
                r"quadro_sem_escolha|passo_2_incompleto|sem_formatos|sem_derivacao|falta_sentido|feita|aprovado|preparo|"
                r"na_fila|rodando)'"), 0, 'test_tela_js_le_a_meta_e_sai_sem_ela (literal entre aspas, tambem em comentario)'),
]
TELA_JS_EXATAS = [(re.compile(r'// ESPELHO, comeco'), 1), (re.compile(r'// ESPELHO, fim'), 1),
                  (re.compile(r"method: 'POST'"), 1), (re.compile(r'fetch\('), 2),
                  (re.compile(r"'apoio de desenho, não gravado'"), 1),
                  (re.compile(r"confirmada['\"]?\]?\s*=\s*false"), 1),
                  (re.compile(r"delete\s+[\w.\[\]'\"]+\.confirmacao\b"), 1)]
# o texto inteiro do tela.html e do tela.css, comentario incluido: (regex, teste). Nenhuma ocorrencia vale.
DA_PAGINA_PROIBIDOS = [
    (re.compile('[—–]'), 'test_fonte_da_tela::test_textos_da_tela_sem_travessao_e_sem_html_de_cliente'),
    (re.compile(r'não é [^,.]{1,40}, é '), 'idem (nao e X, e Y)'),
    (re.compile(r'https?://|//[a-z0-9]'), 'idem (URL ou // colado; sem http://www.w3.org)'),
    (re.compile(r'local\('), 'idem'),
]
TELA_HTML_PROIBIDOS = [
    (re.compile(r'<style'), 'test_fonte_da_tela::test_textos_da_tela_sem_travessao_e_sem_html_de_cliente (sem <style)'),
    (re.compile(r'<[^>]+\son[a-z]+='), 'idem (sem atributo on...=, tambem dentro de comentario)'),
    (re.compile(r'data:,'), 'test_texto_da_tela_nao_fala_em_motor e test_icone_da_aba_vem_do_servidor_sem_quebrar_a_csp'),
    (re.compile(r'sugest[aã]o acerto'), 'test_sugestao_acerto::test_acerto_nao_e_ato_do_da_nem_aparece_na_tela'),
    (re.compile(r'Versões do briefing|Nenhuma versão salva ainda\.|Cada versão diz quando foi salva'),
     'test_tela_passo5_e_acabamento::test_frases_e_letra_minima_na_fonte_da_pagina'),
]
# metas que os testes contam no tela.html servido: o numero de ocorrencias nao muda
TELA_HTML_CONTADOS = [('<meta name="vapt-vocabulario"', 'test_tela_vocabulario::test_tabela_nao_tem_rota_e_o_tela_html_leva_a_meta_vazia'),
                      ('<meta name="dsd-csrf"', 'idem (a meta do token vem antes da do vocabulario)')]
# o trecho da Ajuda do palco que o test_tela_esticar_pagina::test_ajuda_fala_da_barrinha le, comentario incluido
AJUDA_INICIO, AJUDA_FIM = 'id="ed-ajuda-painel"', 'id="ed-ajuda-fechar"'
AJUDA_EXIGIDOS = ('meio de uma borda', 'aproxime o palco', 'novo 100%', 'Voltar à proporção', 'linha do Escolhido',
                  'ícone de CTA', 'passo 2')
AJUDA_PROIBIDOS = ('Alt', 'embaixo do Tamanho')
AJUDA_TESTE = 'test_tela_esticar_pagina::test_ajuda_fala_da_barrinha'
# a cor de cada classe no tela.css: o test_tela_vocabulario le as regras pelo texto, comentario incluido
COR_DA_CLASSE_CSS = re.compile(r'((?:\[data-classe="[a-z_]+"\](?:,\s*)?)+)\s*\{\s*--cor-classe:\s*var\((--[a-z-]+)\)')
IMPORT_EM_TEXTO = re.compile(r'^\s*(?:import\s+([\w.]+)|from\s+([\w.]+)\s+import\s+([\w.]+))', re.M)
HISTORIA = re.compile(r'\b(?:C\d{1,2}|M\d[a-c]?\d?|F\d{1,2})\b|\b0\.\d{1,2}\.\d{1,2}\b|\b(?:hoje|agora|conserto|bug)\b|'
                      r'\bpass(?:a|ou) a\b|\bnov[oa]s?\b', re.I)


def _alertas_de_estilo(comentarios, docstrings_=()):
    saida = []
    hist = sorted({m.group(0) for t in list(comentarios) + list(docstrings_) for m in HISTORIA.finditer(t)})
    nao_ascii = sorted({ch for t in comentarios for ch in t if ord(ch) > 127})
    if hist:
        saida.append({'guarda': 'estilo: palavra de historia no comentario ou docstring que mudou', 'quebra': False,
                      'detalhe': hist[:20]})
    if nao_ascii:
        saida.append({'guarda': 'estilo: comentario fora do ASCII', 'quebra': False, 'detalhe': ''.join(nao_ascii[:20])})
    return saida


def alertas_py(caminho, velho, novo, res):
    saida = []
    if caminho.startswith(MOTOR) and not caminho.endswith('/limites.py'):
        antes = len(violacoes_numero(velho)) if velho is not None else 0
        depois = violacoes_numero(novo)
        if len(depois) > antes or (depois and velho is None):
            saida.append({'guarda': 'test_limites::test_nenhum_numero_de_regra_sem_fonte_no_pacote',
                          'quebra': True, 'detalhe': 'numeros sem a marca numero-neutro: %s' % depois[:8]})
    if velho is not None:
        mv, mn = len(NUMERO_NEUTRO.findall(velho)), len(NUMERO_NEUTRO.findall(novo))
        if mv != mn:
            saida.append({'guarda': 'marca numero-neutro', 'quebra': False,
                          'detalhe': 'marcas %d -> %d (no motor a test_limites decide; nos testes e so convencao)' % (mv, mn)})
    for prefixo, rx, teste in PROIBIDOS_NO_TEXTO_PY:
        if not caminho.startswith(prefixo):
            continue
        if 'wintypes' in rx.pattern and caminho.endswith('plataforma/windows.py'):
            continue
        alvo = novo.casefold() if teste.startswith('test_fontes') else novo
        if '_erro' in rx.pattern:
            if velho is not None and len(rx.findall(velho)) != len(rx.findall(novo)):
                saida.append({'guarda': teste, 'quebra': False, 'detalhe': '_erro(...) %d -> %d' % (
                    len(rx.findall(velho)), len(rx.findall(novo)))})
            continue
        if rx.search(alvo):
            saida.append({'guarda': teste, 'quebra': True, 'detalhe': 'texto proibido: %r' % rx.search(alvo).group(0)})
    arvore = ast.parse(novo)
    for arq, funcao, rx, teste in PROIBIDOS_NA_FUNCAO:
        if caminho != arq:
            continue
        for no in ast.walk(arvore):
            if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)) and no.name == funcao:
                trecho = '\n'.join(novo.split('\n')[no.lineno - 1 - len(no.decorator_list):no.end_lineno])
                if rx.search(trecho):
                    saida.append({'guarda': teste, 'quebra': True,
                                  'detalhe': '%s tem %r' % (funcao, rx.search(trecho).group(0))})
    if caminho == MOTOR + 'vocabulario/__init__.py' and novo != '':
        saida.append({'guarda': 'test_vocabulario::test_os_donos_so_importam_typing (o arquivo tem de ser vazio)',
                      'quebra': True, 'detalhe': '%d caracteres' % len(novo)})
    for arq, textos, teste in EXIGIDOS_NA_DOCSTRING:
        if caminho == arq:
            doc = ast.get_docstring(arvore, clean=False) or ''
            faltam = [t for t in textos if t not in doc]
            if faltam:
                saida.append({'guarda': teste, 'quebra': True, 'detalhe': 'a docstring do modulo perdeu %s' % faltam})
    if caminho.startswith(TESTES):
        for nome, doc in res.get('docstrings_novas', {}).items():
            for m in IMPORT_EM_TEXTO.finditer(doc):
                mod = m.group(1) or m.group(2)
                partes = (mod or '').split('.') + ([m.group(3)] if m.group(3) else [])
                if any(x.startswith('test_') or x == 'conftest' for x in partes):
                    saida.append({'guarda': 'test_apoio_dos_testes (import em texto)', 'quebra': True,
                                  'detalhe': '%s: %r' % (nome, m.group(0))})
    return saida + _alertas_de_estilo(res.get('comentarios_novos', []), res.get('docstrings_novas', {}).values())


def alertas_js(caminho, velho, novo, res):
    saida = []
    velho = velho or ''
    if caminho == TELA_JS:
        for rx, maximo, teste in TELA_JS_CONTAGENS:
            n = len(rx.findall(novo.replace('http://www.w3.org', '') if 'w3.org' in teste else novo))
            exata = any(rx.pattern == r.pattern for r, _m in TELA_JS_EXATAS)
            if (exata and n != maximo) or (not exata and n > maximo):
                saida.append({'guarda': teste, 'quebra': True, 'detalhe': '%r: %d ocorrencias (quer %s%d)' % (
                    rx.pattern[:60], n, '' if exata else 'ate ', maximo)})
        if novo.count('// ESPELHO, comeco') == 1 and novo.count('// ESPELHO, fim') == 1:
            bloco = novo[novo.index('// ESPELHO, comeco'):novo.index('// ESPELHO, fim')]
            fora = novo.replace(bloco, '')
            for texto, quer in (('ESPELHO.naFaixa(', 5), ('ESPELHO.guiaDoArraste(', 1),
                                ('ESPELHO.guiaComLeve(ESPELHO.guiaDoArraste(', 1), ('guiaDoMotor(', 2),
                                ('const DIGITADOS_BRANCO', 0), ('const DIGITADOS_MEDIDA', 0), ('function chaveDesign(', 0)):
                if fora.count(texto) != quer:
                    saida.append({'guarda': 'test_tela_espelho::test_bloco_recebe_tudo_por_parametro_e_a_pagina_so_chama_o_bloco',
                                  'quebra': True, 'detalhe': '%r fora do bloco: %d (quer %d; conta comentario)' % (
                                      texto, fora.count(texto), quer)})
        m = re.search(r'const CLASSES_DO_TIPO = \{(.*?)\};', novo, re.S)
        if m and len(re.findall(r'(\w+): \[([^\]]*)\]', m.group(1))) != m.group(1).count(':'):
            saida.append({'guarda': 'test_tela_funcoes_rapidas::test_mapa_dos_grupos_por_tipo_de_camada_e_o_do_laudo',
                          'quebra': True, 'detalhe': 'um ":" a mais dentro do CLASSES_DO_TIPO (comentario conta)'})
        for nome in ('ESCALA_PADRAO', 'KEEPALIVE_MAX', 'ESPERA_QUEBRA_MS', 'FOLGA_ESCALA'):
            if ('const %s = ' % nome) in velho and ('const %s = ' % nome) not in novo:
                saida.append({'guarda': 'regex const %s (test_fonte_da_tela, test_tela_foto_da_copia)' % nome,
                              'quebra': True, 'detalhe': 'a linha da constante sumiu'})
        i_meta = novo.find('meta[name="vapt-vocabulario"]')
        m_v = re.search(r'\bV\.[a-z]', novo)
        if i_meta < 0 or (m_v and m_v.start() < i_meta):
            saida.append({'guarda': 'test_fonte_da_tela::test_tela_js_le_a_meta_e_sai_sem_ela', 'quebra': True,
                          'detalhe': 'um V.x (tambem em comentario) antes da leitura da meta'})
    return saida + _alertas_de_estilo(res.get('comentarios_novos', []))


def _proibidos_da_pagina(novo, tabela):
    saida = []
    for rx, teste in tabela:
        m = rx.search(novo.replace('http://www.w3.org', '') if 'w3.org' in teste else novo)
        if m:
            saida.append({'guarda': teste, 'quebra': True, 'detalhe': 'texto proibido: %r' % m.group(0)})
    return saida


def alerta_da_ajuda(novo):
    """O que o test_ajuda_fala_da_barrinha veria no trecho de ed-ajuda-painel, com os comentarios."""
    if AJUDA_INICIO not in novo or AJUDA_FIM not in novo:
        return [{'guarda': AJUDA_TESTE, 'quebra': True, 'detalhe': 'sumiu %s ou %s' % (AJUDA_INICIO, AJUDA_FIM)}]
    trecho = novo[novo.index(AJUDA_INICIO):novo.index(AJUDA_FIM)]
    comentarios = sem_comentario_html(trecho)[1] if trecho.count('<!--') == trecho.count('-->') else []
    saida = []
    for texto in AJUDA_PROIBIDOS:
        if texto in trecho:
            onde = 'num comentario' if any(texto in c for c in comentarios) else 'no texto'
            saida.append({'guarda': AJUDA_TESTE, 'quebra': True, 'detalhe': '%r %s da Ajuda' % (texto, onde)})
    faltam = [t for t in AJUDA_EXIGIDOS if t not in trecho]
    if faltam:
        saida.append({'guarda': AJUDA_TESTE, 'quebra': True, 'detalhe': 'a Ajuda perdeu %s' % faltam})
    return saida


def alertas_html(caminho, velho, novo, res):
    saida = []
    if caminho == TELA_HTML:
        saida += _proibidos_da_pagina(novo, DA_PAGINA_PROIBIDOS + TELA_HTML_PROIBIDOS)
        for texto, teste in TELA_HTML_CONTADOS:
            if velho is not None and velho.count(texto) != novo.count(texto):
                saida.append({'guarda': teste, 'quebra': True, 'detalhe': '%r %d -> %d (comentario conta)' % (
                    texto, velho.count(texto), novo.count(texto))})
        saida += alerta_da_ajuda(novo)
    return saida + _alertas_de_estilo(res.get('comentarios_novos', []))


def alertas_css(caminho, velho, novo, res):
    saida = []
    if caminho == TELA_CSS:
        saida += _proibidos_da_pagina(novo, DA_PAGINA_PROIBIDOS)
        if velho is not None and COR_DA_CLASSE_CSS.findall(velho) != COR_DA_CLASSE_CSS.findall(novo):
            saida.append({'guarda': 'test_tela_vocabulario::test_cor_da_classe_cobre_as_classes_do_dono',
                          'quebra': True, 'detalhe': 'as regras [data-classe] lidas pelo texto mudaram (comentario conta)'})
    return saida + _alertas_de_estilo(res.get('comentarios_novos', []))


# extensao: (comparar, textos de um arquivo que entrou, alertas)
LEITORES = {
    '.py': (comparar_py, textos_py, alertas_py),
    '.js': (comparar_js, textos_js, alertas_js),
    '.mjs': (comparar_js, textos_js, alertas_js),
    '.css': (comparar_css, textos_css, alertas_css),
    '.html': (comparar_html, textos_html, alertas_html),
}
NAO_LEU = (SyntaxError, ValueError, ErroLexer, tokenize.TokenError, UnicodeDecodeError)


def vocabulario_do_motor(fonte, lado):
    """As palavras das constantes de texto do motor (docstrings incluidas), como regressao/executar.vocabulario_do_motor."""
    palavras = set()
    for p in fonte.arquivos(lado, MOTOR):
        if not p.endswith('.py'):
            continue
        try:
            arvore = ast.parse(fonte.texto(lado, p)[0])
        except (SyntaxError, ValueError, RuntimeError, UnicodeDecodeError):
            continue
        for no in ast.walk(arvore):
            if isinstance(no, ast.Constant) and isinstance(no.value, str):
                palavras.update(re.findall(r'\w+', no.value.casefold()))
    return palavras


# ------------------------------------------------------------------ o veredito
def casa_esperado(caminho, item):
    """O caminho (a partir da raiz) bate com o item do --esperados: inteiro, pelo fim, por pasta ou por padrao."""
    item = item.strip().replace('\\', '/')
    while item.startswith('./'):
        item = item[2:]
    if not item:
        return False
    if item.endswith('/'):
        return ('/' + item) in ('/' + caminho)
    return fnmatch.fnmatchcase(caminho, item) or fnmatch.fnmatchcase(caminho, '*/' + item)


def avaliar(fonte, esperados=()):
    esperados = [e.strip() for e in esperados if e.strip()]
    base, alvo = fonte.rotulos
    resultado = {'base': base, 'alvo': alvo, 'esperados': esperados, 'arquivos': [], 'outros': [], 'alertas': []}
    usados, motor_mudou = set(), False
    for situacao, caminho in fonte.mudados():
        itens = [e for e in esperados if casa_esperado(caminho, e)]
        usados.update(itens)
        ext = Path(caminho).suffix.lower()
        if ext not in LEITORES:
            resultado['outros'].append({'caminho': caminho, 'situacao': situacao, 'esperado': bool(itens)})
            continue
        if caminho.startswith(MOTOR) and ext == '.py':
            motor_mudou = True
        comparar, textos, alertas = LEITORES[ext]
        velho = novo = None
        res = {}
        try:
            if situacao != 'A':
                velho, crlf_v = fonte.texto('base', caminho)
            if situacao != 'D':
                novo, crlf_n = fonte.texto('alvo', caminho)
            if situacao == 'A':
                res = {'tipo': 'codigo', 'motivo': 'arquivo acrescentado'}
                res.update(textos(novo))
            elif situacao == 'D':
                res = {'tipo': 'codigo', 'motivo': 'arquivo apagado'}
            else:
                res = comparar(velho, novo)
                if crlf_v != crlf_n:
                    res['fim_de_linha'] = 'CRLF' if crlf_n else 'LF'
            lido = True
        except NAO_LEU as e:
            res = {'tipo': 'codigo', 'motivo': 'nao leu: %s' % e}
            lido = False
        res.update({'caminho': caminho, 'situacao': situacao, 'esperado': bool(itens)})
        if lido and novo is not None:
            for a in alertas(caminho, velho, novo, res):
                a['caminho'] = caminho
                resultado['alertas'].append(a)
        resultado['arquivos'].append(res)
    if motor_mudou:
        antes, depois = vocabulario_do_motor(fonte, 'base'), vocabulario_do_motor(fonte, 'alvo')
        resultado['vocabulario'] = {'entram': sorted(depois - antes), 'saem': sorted(antes - depois)}
        for sentido, lista in (('entram', resultado['vocabulario']['entram']),
                               ('saem', resultado['vocabulario']['saem'])):
            if lista:
                resultado['alertas'].append({
                    'guarda': 'regressao/executar.vocabulario_do_motor (le docstrings)', 'quebra': False,
                    'caminho': MOTOR, 'detalhe': '%d palavras que %s: %s' % (len(lista), sentido, lista[:30])})
    cont = {}
    for a in resultado['arquivos']:
        cont[a['tipo']] = cont.get(a['tipo'], 0) + 1
    resultado['contagem'] = cont
    resultado['esperados_sem_mudanca'] = [e for e in esperados if e not in usados]
    resultado['quebras'] = sum(1 for a in resultado['alertas'] if a['quebra'])
    contra = sum(1 for a in resultado['arquivos'] if a['tipo'] in ('codigo', 'so_formato') and not a['esperado'])
    contra += sum(1 for o in resultado['outros'] if not o['esperado'])
    resultado['contra'] = contra
    resultado['veredito'] = ('codigo_mudou' if contra else 'guarda_quebra' if resultado['quebras'] else
                             'so_comentarios_e_docstrings')
    return resultado


def resumo(r):
    linhas = ['base %s, alvo %s' % (r['base'], r['alvo']),
              'veredito: %s' % r['veredito'],
              'arquivos lidos (.py .js .mjs .css .html): %s' % (r['contagem'] or 'nenhum'),
              'outros arquivos: %d' % len(r['outros']),
              'contra o veredito: %d' % r['contra']]
    if r['esperados']:
        linhas.append('esperados: %s' % ', '.join(r['esperados']))
    if r['esperados_sem_mudanca']:
        linhas.append('esperados sem mudanca: %s' % ', '.join(r['esperados_sem_mudanca']))
    for a in r['arquivos']:
        if a['tipo'] in ('codigo', 'so_formato'):
            linhas.append('  %s%s  %s  %s' % ('esperado ' if a['esperado'] else '', a['tipo'], a['caminho'],
                                              a.get('motivo') or a.get('primeira_diferenca')))
    fora = [o for o in r['outros'] if not o['esperado']]
    for o in [o for o in r['outros'] if o['esperado']] + fora[:20]:
        linhas.append('  %s %s %s' % ('esperado' if o['esperado'] else 'outro', o['situacao'], o['caminho']))
    if len(fora) > 20:
        linhas.append('  e mais %d outros' % (len(fora) - 20))
    if 'vocabulario' in r:
        linhas.append('vocabulario da regressao: entram %d, saem %d' % (len(r['vocabulario']['entram']),
                                                                       len(r['vocabulario']['saem'])))
    for a in r['alertas']:
        linhas.append('  alerta%s %s: %s (%s)' % (' QUEBRA' if a['quebra'] else '', a['caminho'], a['guarda'],
                                                  a['detalhe']))
    return '\n'.join(linhas)


# ------------------------------------------------------------------ autoteste
def _gravar(raiz, arquivos):
    for caminho, texto in arquivos.items():
        destino = Path(raiz) / caminho
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(texto.encode('utf-8'))


def _autoteste_pastas(falhas):
    """Duas pastas montadas numa pasta temporaria, comparadas pelo modo das pastas. Devolve o numero de casos."""
    html = ('<!doctype html>\n<html lang="pt-BR">\n<head>\n  <meta name="dsd-csrf" content="">\n'
            '  <meta name="vapt-vocabulario" content="">\n</head>\n<body>\n'
            '  <div id="ed-ajuda-painel" hidden>\n    <!-- a vista: so os gestos sem botao -->\n'
            '    <p>Puxe a barrinha no meio de uma borda. Se for pequeno, aproxime o palco.</p>\n'
            '    <p>Voltar à proporção, na linha do Escolhido. O tamanho copiado é o novo 100%.</p>\n'
            '    <p>O ícone de CTA fica sem barrinha; a função se escolhe no passo 2.</p>\n'
            '    <button id="ed-ajuda-fechar">Fechar</button>\n  </div>\n</body>\n</html>\n')
    css = ('/* a moldura neutra */\n.palco { color: red; }\n'
           '[data-classe="titulo"] { --cor-classe: var(--cor-titulo); }\n')
    motor = '"""Texto da base sobre o palco."""\nMENSAGEM = \'ola\'\n'
    base = {MOTOR + 'modulo.py': motor, TELA_HTML: html, TELA_CSS: css,
            TESTES + 'test_a.py': 'def test_a():\n    assert True\n', 'CHANGELOG.md': '# Changelog\n'}
    so_comentario = dict(base)
    so_comentario[MOTOR + 'modulo.py'] = motor.replace('da base', 'do alvo')
    so_comentario[TELA_HTML] = html.replace('so os gestos sem botao', 'os gestos que nao tem botao')
    so_comentario[TELA_CSS] = css.replace('a moldura neutra', 'a moldura cinza')
    com_codigo = dict(so_comentario)
    com_codigo[TESTES + 'test_a.py'] = 'def test_a():\n    assert 1\n'
    com_codigo['CHANGELOG.md'] = '# Changelog\n\n## entrada\n'
    com_alt = dict(base)
    com_alt[TELA_HTML] = html.replace('so os gestos sem botao', 'o teclado com Alt nao estica')
    casos = [
        ('pastas iguais', base, (), 'so_comentarios_e_docstrings', None),
        ('so comentarios', so_comentario, (), 'so_comentarios_e_docstrings', {'entram': ['alvo', 'do'],
                                                                             'saem': ['base', 'da']}),
        ('codigo fora dos esperados', com_codigo, (), 'codigo_mudou', None),
        ('codigo nos esperados', com_codigo, ('CHANGELOG.md', 'testes/test_a.py'), 'so_comentarios_e_docstrings', None),
        ('esperado em parte', com_codigo, ('CHANGELOG.md',), 'codigo_mudou', None),
        ('Alt na Ajuda', com_alt, (), 'guarda_quebra', None),
    ]
    with tempfile.TemporaryDirectory(prefix='so-comentarios-') as tmp:
        raiz_base = Path(tmp) / 'base'
        _gravar(raiz_base, base)
        _gravar(raiz_base, {'__pycache__/x.cpython.pyc': 'ignorado', 'motor.pyc': 'ignorado'})
        for i, (nome, alvo, esperados, quer, vocab) in enumerate(casos):
            raiz_alvo = Path(tmp) / ('alvo%d' % i)
            _gravar(raiz_alvo, alvo)
            r = avaliar(FontePastas(raiz_base, raiz_alvo), esperados)
            if r['veredito'] != quer:
                falhas.append('pastas %s: %s != %s %s' % (nome, r['veredito'], quer, resumo(r)))
            if vocab is not None and r.get('vocabulario') != vocab:
                falhas.append('pastas %s: vocabulario %s != %s' % (nome, r.get('vocabulario'), vocab))
            if nome == 'Alt na Ajuda' and not any('num comentario' in str(a['detalhe']) for a in r['alertas']):
                falhas.append('pastas %s: o alerta nao diz que o Alt esta num comentario' % nome)
    return len(casos)


def autoteste():
    falhas, n = [], 0
    py = ('# -*- coding: utf-8 -*-\n"""Doc do modulo."""\nimport os\n\nLIMITE = 26  # numero-neutro: cabecalho\n\n\n'
          'def f(a):\n    """Doc de f."""\n    # passo um\n    return a + 1  # soma\n\n\n'
          'class C:\n    """Doc de C."""\n    x = "texto # nao e comentario"\n')
    js = ("(function () {\n  'use strict';\n  // ESPELHO, comeco\n  const A = 'x // y'; /* bloco */\n"
          "  const R = /a\\/\\/b[/]/g;\n  const T = `a ${ {k: 'b'}.k } c ${`d${1}`}`;\n  const D = 4 / 2 / 1;\n"
          "  if (A) { return R; } // fim\n  return\n  T;\n})();\n")
    css = ('/* a moldura */\n.palco {\n  color: red; /* o acento */\n  content: "/* nao e comentario */";\n}\n'
           '.a/**/.b { margin: 0 4px; }\n')
    html = ('<!doctype html>\n<html>\n<body>\n  <!-- o cabecalho -->\n  <p class="nota">Um texto<!-- colado -->'
            ' da pagina.</p>\n  <p title="dica">Outro texto.</p>\n  <input value="a b">\n  <pre>a b</pre>\n'
            '</body>\n</html>\n')
    js_controle = 'function f(a, s) {\n  if (a) /x y/.test(s);\n  return (a) / 2 / 1;\n}\n'
    css_aspas = '/* o seletor */\n[title="a b"] { content: "a b"; white-space: pre; }\n'
    casos = [
        ('.py', py, 'comentario trocado', py.replace('# passo um', '# porque o a vem cru'), 'so_comentario_e_docstring'),
        ('.py', py, 'comentario tirado', py.replace('    # passo um\n', ''), 'so_comentario_e_docstring'),
        ('.py', py, 'docstring trocada', py.replace('Doc de f.', 'O porque de f, em duas\n    linhas.'),
         'so_comentario_e_docstring'),
        ('.py', py, 'docstring tirada', py.replace('    """Doc de f."""\n', ''), 'so_comentario_e_docstring'),
        ('.py', py, 'docstring do modulo tirada', py.replace('"""Doc do modulo."""\n', ''), 'so_comentario_e_docstring'),
        ('.py', py, 'texto do codigo', py.replace('# nao e comentario', '# outro'), 'codigo'),
        ('.py', py, 'numero', py.replace('a + 1', 'a + 2'), 'codigo'),
        ('.py', py, 'formato', py.replace('return a + 1', 'return (a +\n            1)'), 'so_formato'),
        ('.py', py, 'comentario vira codigo', py.replace('# passo um', 'pass'), 'codigo'),
        ('.py', py, 'codificacao trocada', py.replace('coding: utf-8', 'coding: latin-1'), 'codigo'),
        ('.py', py, 'codificacao com outro nome', py.replace('coding: utf-8', 'coding: utf8'),
         'so_comentario_e_docstring'),
        ('.py', py, 'codificacao padrao tirada', py.replace('# -*- coding: utf-8 -*-\n', ''),
         'so_comentario_e_docstring'),
        ('.js', js, 'comentario de linha', js.replace('// fim', '// o porque'), 'so_comentario'),
        ('.js', js, 'comentario de bloco tirado', js.replace(' /* bloco */', ''), 'so_comentario'),
        ('.js', js, 'linha de comentario tirada', js.replace('  // ESPELHO, comeco\n', ''), 'so_comentario'),
        ('.js', js, 'texto com //', js.replace("'x // y'", "'x // z'"), 'codigo'),
        ('.js', js, 'regex', js.replace('[/]/g', '[/]/i'), 'codigo'),
        ('.js', js, 'template', js.replace("'b'}.k", "'c'}.k"), 'codigo'),
        ('.js', js, 'divisao', js.replace('4 / 2', '4 / 3'), 'codigo'),
        ('.js', js, 'quebra que muda o ponto e virgula', js.replace('return\n  T;', 'return T;'), 'codigo'),
        ('.js', js_controle, 'regex depois do ) do if', js_controle.replace('/x y/', '/x  y/'), 'codigo'),
        ('.js', js_controle, 'divisao depois de )', js_controle.replace('/ 2 /', '/ 3 /'), 'codigo'),
        ('.js', js_controle, 'comentario depois do if', js_controle.replace('return (a)', '// o porque\n  return (a)'),
         'so_comentario'),
        ('.mjs', js, 'comentario trocado', js.replace('/* bloco */', '/* o porque\n do bloco */'), 'so_comentario'),
        ('.css', css, 'comentario trocado', css.replace('o acento', 'o azul do acento'), 'so_comentario'),
        ('.css', css, 'linha de comentario tirada', css.replace('/* a moldura */\n', ''), 'so_comentario'),
        ('.css', css, 'valor', css.replace('color: red', 'color: blue'), 'codigo'),
        ('.css', css, 'texto entre aspas com /*', css.replace('nao e comentario', 'outro'), 'codigo'),
        ('.css', css, 'comentario que separava vira espaco', css.replace('.a/**/.b', '.a .b'), 'codigo'),
        ('.css', css, 'so espaco', css.replace('margin: 0 4px', 'margin:  0   4px'), 'so_formato'),
        ('.css', css_aspas, 'espaco no seletor entre aspas, com comentario trocado',
         css_aspas.replace('o seletor', 'a dica').replace('[title="a b"]', '[title="a  b"]'), 'codigo'),
        ('.css', css_aspas, 'espaco no content, com comentario trocado',
         css_aspas.replace('o seletor', 'a dica').replace('content: "a b"', 'content: "a  b"'), 'codigo'),
        ('.css', css_aspas, 'espaco fora das aspas, com comentario trocado',
         css_aspas.replace('o seletor', 'a dica').replace('{ content', '{\n  content'), 'so_comentario'),
        ('.html', html, 'comentario trocado', html.replace('o cabecalho', 'o topo da pagina'), 'so_comentario'),
        ('.html', html, 'linha de comentario tirada', html.replace('  <!-- o cabecalho -->\n', ''), 'so_comentario'),
        ('.html', html, 'comentario colado tirado', html.replace('<!-- colado -->', ''), 'so_comentario'),
        ('.html', html, 'texto', html.replace('Outro texto', 'Outra frase'), 'codigo'),
        ('.html', html, 'atributo', html.replace('title="dica"', 'title="ajuda"'), 'codigo'),
        ('.html', html, 'comentario entre palavras vira nada', html.replace('Um texto<!-- colado --> da',
                                                                           'Um texto<!-- colado -->da'), 'codigo'),
        ('.html', html, 'so espaco', html.replace('<p title', '<p   title'), 'so_formato'),
        ('.html', html, 'espaco no valor de atributo, com comentario trocado',
         html.replace('o cabecalho', 'o topo').replace('value="a b"', 'value="a  b"'), 'codigo'),
        ('.html', html, 'espaco no pre, com comentario trocado',
         html.replace('o cabecalho', 'o topo').replace('<pre>a b</pre>', '<pre>a\n\n b</pre>'), 'codigo'),
        ('.html', html, 'espaco entre tags, com comentario trocado',
         html.replace('o cabecalho', 'o topo').replace('  <input', '\n    <input'), 'so_comentario'),
    ]
    for ext, velho, nome, novo, esperado in casos:
        obtido = LEITORES[ext][0](velho, novo)['tipo']
        if obtido != esperado:
            falhas.append('%s %s: %s != %s' % (ext, nome, obtido, esperado))
    n += len(casos)
    sem_marca = py.replace('  # numero-neutro: cabecalho', '')
    if not violacoes_numero(sem_marca) or violacoes_numero(py):
        falhas.append('py detector numero-neutro')
    n += 1
    esperados = [('plugins/vapt/testes/test_x.py', 'testes/test_x.py', True),
                 ('plugins/vapt/testes/test_xy.py', 'testes/test_x.py', False),
                 ('CHANGELOG.md', 'CHANGELOG.md', True),
                 ('docs/CHANGELOG.md.bak', 'CHANGELOG.md', False),
                 ('docs/contrato.md', 'docs/', True),
                 ('plugins/vapt/docs/a.md', 'docs/', True),
                 ('plugins/vapt/meus-docs/a.md', 'docs/', False),
                 ('docs/historico-tecnico.md', 'docs/*.md', True),
                 ('.claude-plugin/plugin.json', 'plugin.json', True),
                 ('dev/so_comentarios.py', '.\\dev\\so_comentarios.py', True)]
    for caminho, item, quer in esperados:
        if casa_esperado(caminho, item) != quer:
            falhas.append('esperados %s com %s: %s' % (caminho, item, not quer))
    n += len(esperados)
    n += _autoteste_pastas(falhas)
    print('autoteste: %d casos, %d falhas' % (n, len(falhas)))
    for f in falhas:
        print('  ' + f)
    return 1 if falhas else 0


def main():
    ap = argparse.ArgumentParser(description='Diz se so comentarios e docstrings mudaram no repositorio do Vapt.')
    ap.add_argument('--repo', default=str(REPO_PADRAO), help='o repositorio; padrao, a pasta acima de dev/')
    ap.add_argument('--base', default='HEAD')
    ap.add_argument('--alvo', default=None, help='revisao; omitido, a arvore de trabalho')
    ap.add_argument('--pasta-base', default=None, help='compara duas pastas sem git: a de partida')
    ap.add_argument('--pasta-alvo', default=None, help='compara duas pastas sem git: a mudada')
    ap.add_argument('--esperados', default='', help='arquivos que podem mudar fora de comentario, separados por virgula')
    ap.add_argument('--json', default=None, help='arquivo para o detalhe em JSON (fora do repositorio e das pastas)')
    ap.add_argument('--autoteste', action='store_true')
    a = ap.parse_args()
    if a.autoteste:
        return autoteste()
    if (a.pasta_base is None) != (a.pasta_alvo is None):
        ap.error('--pasta-base e --pasta-alvo vao juntas')
    if a.pasta_base is not None:
        fonte = FontePastas(a.pasta_base, a.pasta_alvo)
    else:
        fonte = FonteGit(a.repo, a.base, a.alvo)
    r = avaliar(fonte, a.esperados.split(','))
    print(resumo(r))
    if a.json:
        destino = Path(a.json).resolve()
        if any(Path(p).resolve() in destino.parents for p in fonte.protegidas):
            raise SystemExit('o --json nao pode ficar dentro do repositorio nem das pastas comparadas')
        destino.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    return 0 if r['veredito'] == 'so_comentarios_e_docstrings' else 2 if r['veredito'] == 'guarda_quebra' else 1


if __name__ == '__main__':
    sys.exit(main())
