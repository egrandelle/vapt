# -*- coding: utf-8 -*-
"""As entradas da paridade da linha guia do arraste com o encaixe do motor (test_tela_espelho).
  - normalizar: os 500 casos do gerador da foto (test_edicao_geometria_foto, grupo normalizar), copiados aqui sem
    mudar uma chamada ao rng. O arquivo da foto nao pode ser importado (test_apoio_dos_testes); a copia fica presa a
    ele pelo sha de FOTOS['normalizar'], lido do texto dele por AST (foto_protegida). Se a foto mudar, a copia falha;
  - linha igual: os ramos que o gerador da foto nao alcanca, o par que ja divide uma linha (ate IGUAL) e o mexido que
    divide uma linha com um terceiro alinhado no KV (linha_do_kv);
  - cadeia: edicoes de partida e depois um arraste perto da linha de um vizinho, para conferir as entradas que a
    previa manda (entradas_do_encaixe) mais o arraste do espelho contra editar inteiro.
Tudo sintetico."""
import ast
import random
from pathlib import Path

from apoio.foto import ou_erro
from vapt import limites
from vapt.layout import edicao

PASTA = Path(__file__).resolve().parent.parent
ARQUIVO_DA_FOTO = PASTA / 'test_edicao_geometria_foto.py'

# a copia do gerador: os mesmos numeros do arquivo da foto
CASOS = 500  # numero-neutro: casos do gerador da foto
SEMENTE = 20261215  # numero-neutro: semente do gerador da foto
SEMENTE_NORMALIZAR = SEMENTE + 6  # numero-neutro: o grupo normalizar no gerador da foto
IDS = ['el1', 'el2', 'el3', 'el4', 'el5']
TAMANHOS = [(1080, 1920), (1920, 1080), (300.0, 600.0), (880, 400), (2048.0, 720.0)]  # numero-neutro: medidas
SEMENTE_LINHA_IGUAL = 20261224  # numero-neutro: semente dos casos de linha igual
SEMENTE_CADEIA = 20261223  # numero-neutro: semente da cadeia
CASOS_CADEIA = 1500  # numero-neutro: arrastes da cadeia
EIXOS = ('x', 'y')


def foto_protegida(nome):
    """O sha do grupo nome em FOTOS do arquivo da foto, lido do texto, sem importar."""
    arvore = ast.parse(ARQUIVO_DA_FOTO.read_text(encoding='utf-8'))
    for no in arvore.body:
        if isinstance(no, ast.Assign) and any(getattr(t, 'id', None) == 'FOTOS' for t in no.targets):
            return ast.literal_eval(no.value)[nome]
    raise KeyError('FOTOS')


def _num(rng, lo, hi):
    x = lo + (hi - lo) * rng.random()
    tipo = rng.randrange(3)
    if tipo == 0:
        return int(round(x))
    if tipo == 1:
        return round(x, rng.randrange(1, 7))
    return x


def _caixa(rng, W=1000, H=1000):  # numero-neutro: a peca padrao do gerador
    x0, y0 = _num(rng, -0.1 * W, 0.9 * W), _num(rng, -0.1 * H, 0.9 * H)  # numero-neutro: faixa do gerador
    w, h = abs(_num(rng, 1, 0.5 * W)), abs(_num(rng, 1, 0.5 * H))  # numero-neutro: faixa do gerador
    return [x0, y0, x0 + w, y0 + h]


def _tamanho(rng):
    return rng.choice(TAMANHOS)


def _caixas(rng, W, H):
    return {k: _caixa(rng, W, H) for k in IDS}


def entradas_de_normalizar(rng):
    """Os argumentos de uma chamada de normalizar, na ordem dela (o _normalizar do gerador da foto)."""
    W, H = _tamanho(rng)
    caixas = _caixas(rng, W, H)
    tol = edicao.tolerancia(W, H)
    ref = caixas['el1']
    for k in IDS[1:]:
        if rng.randrange(2):
            d = rng.uniform(-tol, tol)
            c = caixas[k]
            caixas[k] = [ref[0] + d, c[1], ref[0] + d + (c[2] - c[0]), c[3]] if rng.randrange(2) else \
                [c[0], ref[1] + d, c[2], ref[1] + d + (c[3] - c[1])]
    mexidos = rng.sample(IDS, 1 + rng.randrange(2))
    kv = {k: [v + rng.choice([0, 0.5 * tol]) for v in c] for k, c in caixas.items()} if rng.randrange(2) else None  # numero-neutro: o deslocamento do KV no gerador
    grupos = [rng.sample(IDS, 2)] if rng.randrange(2) else ()  # numero-neutro: um par
    acompanham = {'el9': _caixa(rng, W, H)} if grupos and rng.randrange(2) else None
    if acompanham:
        grupos = [list(grupos[0]) + ['el9']]
    presos = {(rng.choice(mexidos), rng.choice('xy'))} if rng.randrange(3) == 0 else ()  # numero-neutro: um em tres
    antes = {k: [v - rng.choice([1, -1, 0]) * tol for v in caixas[k]] for k in mexidos} if rng.randrange(2) else None
    return caixas, mexidos, W, H, kv, (W, H) if kv else None, grupos, acompanham, presos, antes


def casos_de_normalizar():
    """[(argumentos, saida)] dos 500 casos, na ordem da foto."""
    rng = random.Random(SEMENTE_NORMALIZAR)
    casos = []
    for _ in range(CASOS):
        a = entradas_de_normalizar(rng)
        casos.append((a, ou_erro(edicao.normalizar, *a)))
    return casos


def _levar(c, eixo, d):
    return [c[0] + d, c[1], c[2] + d, c[3]] if eixo == 'x' else [c[0], c[1] + d, c[2], c[3] + d]


def casos_de_linha_igual():
    """[(argumentos, saida)]: cada caso parte de um caso do gerador, com um vizinho fora do grupo levado ate uma linha
    do mexido, na peca e no KV (o KV aparece em metade dos casos que nao o tinham). Assim o par que ja divide a linha
    fica (IGUAL) e o mexido que divide uma linha do KV com um terceiro nao sai dela (linha_do_kv)."""
    rng = random.Random(SEMENTE_LINHA_IGUAL)
    casos = []
    for _ in range(CASOS):
        caixas, mexidos, W, H, kv, kvt, grupos, acompanham, presos, antes = entradas_de_normalizar(rng)
        m = mexidos[0]
        fora = sorted(k for k in caixas if k not in mexidos and not any(k in g for g in grupos))
        if fora:
            x, eixo = rng.choice(fora), rng.choice(EIXOS)
            nome = rng.choice([n for n, _i, _j in edicao.LINHAS[eixo]])
            caixas[x] = _levar(caixas[x], eixo, edicao._linha(caixas[m], eixo, nome) - edicao._linha(caixas[x], eixo,
                                                                                                    nome))
            if kv is None and rng.randrange(2):
                kv, kvt = {k: list(c) for k, c in caixas.items()}, (W, H)
            if kv is not None:
                kv[x] = _levar(kv[x], eixo, edicao._linha(kv[m], eixo, nome) - edicao._linha(kv[x], eixo, nome))
        a = (caixas, mexidos, W, H, kv, kvt, grupos, acompanham, presos, antes)
        casos.append((a, ou_erro(edicao.normalizar, *a)))
    return casos


def para_js(caixas, mexidos, W, H, kv, kv_tamanho, grupos, acompanham, presos, antes):
    """Os argumentos pelo nome, como o espelho os le (argumentosDoEncaixe), em JSON: o conjunto vira lista."""
    return {'caixas': caixas, 'mexidos': list(mexidos), 'W': W, 'H': H,
            'tolerancia': float(limites.valor('derivacao.alinhamento_intencao_tolerancia')), 'kv_caixas': kv,
            'kv_tamanho': list(kv_tamanho) if kv_tamanho else None, 'grupos': [list(g) for g in grupos],
            'acompanham': acompanham, 'presos': sorted([list(p) for p in presos]), 'antes': antes}


# ------------------------------------------------------------------ a cadeia
def visivel(k, c):
    """A caixa das linhas do texto editado: deslocada e mais estreita; el3 sem a medida."""
    if k == 'el3':
        return None
    return [c[0] + 1.5, c[1] + 0.5, c[0] + 0.7 * (c[2] - c[0]), c[3]]  # numero-neutro: a tinta sintetica


def _quadros(rng, W, H):
    m = _num(rng, 0, 0.1 * min(W, H))  # numero-neutro: margem sintetica
    return {'margem': [m, m, W - m, H - m]}


def _partida(rng):
    """Edicoes de partida: mover, escalar, alinhar, apagar e texto, sozinhas e em grupo."""
    eds = []
    for _ in range(rng.randrange(6)):  # numero-neutro: ate cinco edicoes
        a = rng.choice(IDS)
        acao = rng.choice(['mover', 'mover', 'escalar', 'alinhar', 'alinhar', 'apagar', 'texto'])
        ed = {'elemento': a, 'acao': acao}
        if acao in edicao.ACOES_DO_GRUPO and rng.randrange(2):
            ed['elementos'] = [a] + [k for k in rng.sample(IDS, 3) if k != a][:2]  # numero-neutro: grupo de ate 3
        if acao == 'mover':
            ed['dx'], ed['dy'] = rng.choice([0, _num(rng, -0.2, 0.2)]), rng.choice([0, _num(rng, -0.2, 0.2)])  # numero-neutro: faixa sintetica
        elif acao == 'escalar':
            ed['fator'] = rng.choice([0.5, 2, round(0.4 + 1.8 * rng.random(), 6)])  # numero-neutro: fatores
        elif acao == 'alinhar':
            ed['alvo'] = rng.choice(sorted(edicao.ALVOS))
            ed['referencia'] = 'margem'
        elif acao == 'texto':
            ed['texto'] = 'HOAX'
        eds.append(ed)
    return eds


def cadeia(rng):
    """Um arraste: {'partida': (caixas, edicoes, W, H, quadros, conteudo, kv, kv_tamanho, visivel), 'ent', 'ids',
    'fx', 'fy'}. O arraste leva o primeiro de ids ate perto (a menos de 1,2 tolerancia) de uma linha de um vizinho, em
    fracao com as 6 casas da pagina; o outro eixo fica parado ou anda um pouco. None sem vizinho."""
    W, H = _tamanho(rng)
    caixas = _caixas(rng, W, H)
    tol = edicao.tolerancia(W, H)
    eds = _partida(rng)
    conteudo = set(IDS[:3 + rng.randrange(3)]) if rng.randrange(2) else None  # numero-neutro: 3 a 5 de conteudo
    kv = {k: [v + rng.choice([0, 0.5 * tol]) for v in c] for k, c in caixas.items()} if rng.randrange(2) else None  # numero-neutro: o deslocamento do KV
    kvt = (W, H) if kv else None
    vis = visivel if rng.randrange(2) else None
    quadros = _quadros(rng, W, H)
    atual, _ap, textos, _mx, _al = edicao.editar(caixas, eds, W, H, quadros, (), conteudo, kv, kvt, vis)
    vivos = sorted(atual)
    if len(vivos) < 2:  # numero-neutro: o arraste pede um vizinho
        return None
    ent = edicao.entradas_do_encaixe(atual, W, H, conteudo, kv, kvt, vis, textos)
    a = rng.choice(vivos)
    ids = [a] + ([x for x in rng.sample(vivos, len(vivos)) if x != a][:rng.randrange(1, 3)]  # numero-neutro: grupo
                 if rng.randrange(3) == 0 else [])  # numero-neutro: um em tres em grupo
    o = rng.choice([x for x in vivos if x not in ids] or vivos)
    eixo = rng.choice(EIXOS)
    n = rng.choice([nome for nome, _i, _j in edicao.LINHAS[eixo]])
    c = ent['caixas']
    alvo = edicao._linha(c[o], eixo, n) - edicao._linha(c[a], eixo, n) + rng.uniform(-1.2 * tol, 1.2 * tol)  # numero-neutro: perto da tolerancia
    outro = rng.choice([0, rng.uniform(-3 * tol, 3 * tol)])  # numero-neutro: o outro eixo
    dx, dy = (alvo, outro) if eixo == 'x' else (outro, alvo)
    return {'partida': (caixas, eds, W, H, quadros, conteudo, kv, kvt, vis), 'ent': ent, 'ids': ids,
            'fx': round(dx / W, 6), 'fy': round(dy / H, 6)}  # numero-neutro: as 6 casas da fracao da pagina


def mover(ids, fx, fy):
    ed = {'elemento': ids[0], 'acao': 'mover', 'dx': fx, 'dy': fy}
    if len(ids) > 1:
        ed['elementos'] = list(ids)
    return ed


def cadeias():
    rng = random.Random(SEMENTE_CADEIA)
    return [c for c in (cadeia(rng) for _ in range(CASOS_CADEIA)) if c is not None]


def ent_em_json(ent):
    """As entradas como a previa as manda: kv_tamanho em lista."""
    return dict(ent, kv_tamanho=list(ent['kv_tamanho']) if ent['kv_tamanho'] else None)
