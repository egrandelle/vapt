# -*- coding: utf-8 -*-
"""0.40.0 (decisao 250), "Pedido de render uma vez só": as respostas do Duda de 14/12 as quatro perguntas deixadas
pela 0.39.0, todas na opcao recomendada, no servidor e no Chromium sem janela (modo de teste).

Uma trava por item, com as frases palavra por palavra:
  - (1) servidor: no Cancelar com formato parado antes do corte e formato sem arte, a frase do sem arte vem antes do
    bloco das paradas, na forma curta quando uma frase de parada depois dela pede o render. A ordem e: a frase do
    Cancelar, os sem arte, as paradas e o "também mudou". O Cancelar sem parada (so o formato do meio) fica como na
    0.39.0;
  - (2) servidor: "peça o render de novo" sai uma vez so por mensagem, na ultima frase que o traz; as de antes dizem
    so o que ajustar ("Volte à família e ajuste o texto.", "Volte à família e confira o texto.", "Confirme a família e
    clique em Salvar e seguir."). As frases que dizem quem "pede render de novo" sao afirmacao e nao mudam. Com a frase
    dos sem arte como unico pedido (o problema geral), ela fica inteira;
  - (3) a redacao "Ele pede render de novo." e "Eles pedem render de novo." fica como na 0.39.0 (as travas de
    test_tela_perguntas_f11.py seguem valendo);
  - (4) o gesto que tira a nota: o botao que abre um formato e o "Ir até lá" da faixa (test_tela_perguntas_f11.py,
    test_5_6_nota_pelo_caminho_ate_o_gesto).
Na pagina, a frase mais longa do Cancelar cabe inteira na caixa do painel do passo 5, em 1280x720 e 1024x768.
Tudo sintetico: o job de duas linhas de apoio.ato_render (o ato de render de verdade, com montar_contrato,
sem_familia_confirmada e renderizar mexidos so no teste) e o job renderizado de apoio.aprovar. Nenhum job real.
"""
import contextlib
import json
import re
import sys

import pytest

from apoio import ato_render as aren
from apoio import job as ajob
from apoio import pagina as apag
from apoio import servidor as asrv
from vapt.render import execucao
from vapt.tela import estado as te
from vapt.tela import tarefas as tt


SO_WINDOWS = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')

# ------------------------------------------------------------------ as frases da decisao 250
# os nomes do job de duas linhas, e um quarto formato so na vista (o job tem tres)
N = {'mesma': '640x320', 'perto': '400x240', 'largo': '2048x720', 'quarto': '300x250'}
C, T, G = 'texto_editado_cortado', 'tinta_fora_da_caixa_validada', 'chromium'
PEDIDO = 'peça o render de novo'
PRONTOS = 'Os formatos prontos ficaram renderizados.'
CANCELADO_SEM = 'O render foi cancelado. O formato que estava no meio pede render de novo.'
CANCELADO_COM = ('O render foi cancelado. Os formatos prontos ficaram renderizados. O formato que estava no meio pede '
                 'render de novo.')
TAMBEM_UM = 'O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação.'
# a frase da borda e a do texto fora do lugar: inteiras (o ultimo pedido) e sem o pedido (as de antes)
BORDA_PERTO = ('O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o '
               'texto e peça o render de novo.')
BORDA_PERTO_SEM_PEDIDO = ('O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família e '
                          'ajuste o texto.')
BORDA_LARGO = ('O render do formato 2048x720 parou porque um texto passou da borda dele. Volte à família, ajuste o '
               'texto e peça o render de novo.')
BORDA_DOIS_SEM_PEDIDO = ('O render dos formatos 400x240 e 2048x720 parou porque um texto passou da borda deles. Volte '
                         'à família e ajuste o texto.')
TINTA_PERTO = ('O render do formato 400x240 parou porque um texto saiu do lugar que a família mostra. Volte à família, '
               'confira o texto e peça o render de novo.')
TINTA_PERTO_SEM_PEDIDO = ('O render do formato 400x240 parou porque um texto saiu do lugar que a família mostra. Volte '
                          'à família e confira o texto.')
TINTA_LARGO = ('O render do formato 2048x720 parou porque um texto saiu do lugar que a família mostra. Volte à '
               'família, confira o texto e peça o render de novo.')
TINTA_MESMA = ('O render do formato 640x320 parou porque um texto saiu do lugar que a família mostra. Volte à família, '
               'confira o texto e peça o render de novo.')
# os sem arte: a forma curta (antes de outro pedido) e a inteira (o unico pedido)
SEM_ARTE_LARGO_CURTA = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a '
                        'família e clique em Salvar e seguir.')
SEM_ARTE_LARGO_INTEIRA = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a '
                          'família, clique em Salvar e seguir e peça o render de novo.')
SEM_ARTE_QUARTO_CURTA = ('O formato 300x250 fica sem arte porque a família dele não está confirmada. Confirme a '
                         'família e clique em Salvar e seguir.')
SEM_ARTE_MESMA_CURTA = ('O formato 640x320 fica sem arte porque a família dele não está confirmada. Confirme a '
                        'família e clique em Salvar e seguir.')
SEM_ARTE_DOIS_CURTA = ('Os formatos 2048x720 e 300x250 ficam sem arte porque não estão numa família confirmada. '
                       'Confirme as famílias deles e clique em Salvar e seguir.')
# o problema geral: no bloco, e sozinho (as frases de antes)
GERAL_NO_BLOCO = ('O render do formato 400x240 parou por um problema. Ele pede render de novo. Se acontecer de novo, '
                  'chame a Trezion.')
GERAL_SEM = ('O render do formato 400x240 parou por um problema. Os outros pedem render de novo. Se acontecer de novo, '
             'chame a Trezion.')

# os dois exemplos da decisao 250, palavra por palavra
EXEMPLO_1 = ('O render foi cancelado. O formato que estava no meio pede render de novo. O formato 2048x720 fica sem '
             'arte porque a família dele não está confirmada. Confirme a família e clique em Salvar e seguir. O '
             'render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e '
             'peça o render de novo. O formato 640x320 também pede render de novo, porque mudou depois da sua '
             'confirmação.')
EXEMPLO_2 = ('O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família e ajuste o '
             'texto. O render do formato 2048x720 parou porque um texto saiu do lugar que a família mostra. Volte à '
             'família, confira o texto e peça o render de novo.')
BORDA_TINTA = BORDA_PERTO_SEM_PEDIDO + ' ' + TINTA_LARGO
TINTA_BORDA = TINTA_PERTO_SEM_PEDIDO + ' ' + BORDA_LARGO
# o que nao muda: as frases da 0.38.0 e da 0.39.0
TRIPLA_PROPRIA = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família e '
                  'clique em Salvar e seguir. O render do formato 400x240 parou porque um texto passou da borda dele. '
                  'Volte à família, ajuste o texto e peça o render de novo. Os formatos prontos ficaram renderizados. '
                  'O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação.')
TRIPLA_GERAL = ('O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família, '
                'clique em Salvar e seguir e peça o render de novo. O render do formato 400x240 parou por um '
                'problema. Os formatos prontos ficaram renderizados. Os outros pedem render de novo. Se acontecer de '
                'novo, chame a Trezion. O formato 640x320 também pede render de novo, porque mudou depois da sua '
                'confirmação.')
TRIPLA_CANCELAR = ('O render foi cancelado. O formato que estava no meio pede render de novo. O formato 640x320 '
                   'também pede render de novo, porque mudou depois da sua confirmação. O formato 2048x720 fica sem '
                   'arte porque a família dele não está confirmada. Confirme a família, clique em Salvar e seguir e '
                   'peça o render de novo.')

# as frases que pedem algo ao DA (o pedido de render so pode estar na ultima delas); "Se acontecer de novo, chame a
# Trezion." e as que dizem quem pede render nao pedem nada para o render
PEDE_ALGO = ('Volte à família', 'Confirme a família', 'Confirme as famílias', 'Peça o render')


def _frases(texto):
    return [f for f in re.split(r'(?<=\.) ', texto) if f]


def _conferir_pedido(texto):
    """(2) "peça o render de novo" no maximo uma vez e, quando aparece, na ultima frase que pede algo ao DA."""
    assert texto.lower().count(PEDIDO) <= 1, texto
    frases = _frases(texto)
    com_pedido = [i for i, f in enumerate(frases) if PEDIDO in f.lower()]
    pedem = [i for i, f in enumerate(frases) if f.startswith(PEDE_ALGO)]
    if com_pedido:
        assert com_pedido[0] == max(pedem), (frases, com_pedido, pedem)


# ------------------------------------------------------------------ pela vista da tarefa
def _vista(situacao, motivo, *, feitos=(), mudaram=(), pararam=None, sem_arte=()):
    """O texto da vista da tarefa de render, com a resposta como o ato de render a monta (pararam na ordem em que os
    formatos pararam)."""
    t = tt.Tarefa('render', list(N))
    t.situacao, t.motivo, t.feitos = situacao, motivo, list(feitos)
    r = {'feitos': list(feitos), 'mudaram': list(mudaram), 'pararam': dict(pararam or {}), 'tempos_s': {}}
    if mudaram or pararam:
        r['nomes'] = {f: N[f] for f in list(pararam or {}) + list(mudaram)}
    if sem_arte:
        r['sem_familia'] = [{'id': f, 'nome': N[f]} for f in sem_arte]
    t.resposta = r
    return t.vista()


def _texto(situacao, motivo, **args):
    return _vista(situacao, motivo, **args)['texto']


PARADAS = [
    # (2) o exemplo da decisao e a borda com a tinta, nas duas ordens, com e sem formato pronto
    ('exemplo-2', dict(pararam={'perto': C, 'largo': T}), EXEMPLO_2),
    ('borda-e-tinta-com-pronto', dict(pararam={'perto': C, 'largo': T}, feitos=['mesma']), BORDA_TINTA + ' ' + PRONTOS),
    ('tinta-e-borda', dict(pararam={'perto': T, 'largo': C}), TINTA_BORDA),
    ('tinta-e-borda-com-pronto', dict(pararam={'perto': T, 'largo': C}, feitos=['mesma']), TINTA_BORDA + ' ' + PRONTOS),
    ('borda-e-tinta-e-mudou', dict(pararam={'perto': C, 'largo': T}, mudaram=['mesma']), BORDA_TINTA + ' ' + TAMBEM_UM),
    ('tinta-e-borda-mudou-e-pronto', dict(pararam={'perto': T, 'largo': C}, mudaram=['mesma'], feitos=['quarto']),
     TINTA_BORDA + ' ' + PRONTOS + ' ' + TAMBEM_UM),
    ('borda-e-tinta-e-sem-arte', dict(pararam={'perto': C, 'largo': T}, sem_arte=['quarto']),
     SEM_ARTE_QUARTO_CURTA + ' ' + BORDA_TINTA),
    ('borda-e-tinta-sem-arte-e-mudou', dict(pararam={'perto': C, 'largo': T}, sem_arte=['quarto'], mudaram=['mesma']),
     SEM_ARTE_QUARTO_CURTA + ' ' + BORDA_TINTA + ' ' + TAMBEM_UM),
    ('tres-em-dois', dict(pararam={'perto': C, 'mesma': T, 'largo': C}), BORDA_DOIS_SEM_PEDIDO + ' ' + TINTA_MESMA),
    # (2) a borda, ou a tinta, com sem arte e sem formato que mudou
    ('borda-e-sem-arte', dict(pararam={'perto': C}, sem_arte=['largo']), SEM_ARTE_LARGO_CURTA + ' ' + BORDA_PERTO),
    ('borda-e-sem-arte-com-pronto', dict(pararam={'perto': C}, sem_arte=['largo'], feitos=['mesma']),
     SEM_ARTE_LARGO_CURTA + ' ' + BORDA_PERTO + ' ' + PRONTOS),
    ('borda-e-dois-sem-arte', dict(pararam={'perto': C}, sem_arte=['largo', 'quarto']),
     SEM_ARTE_DOIS_CURTA + ' ' + BORDA_PERTO),
    ('tinta-e-sem-arte', dict(pararam={'perto': T}, sem_arte=['largo']), SEM_ARTE_LARGO_CURTA + ' ' + TINTA_PERTO),
    # o que nao muda: a tripla da 0.38.0, o problema geral com sem arte (o unico pedido) e um motivo so
    ('tripla-propria', dict(pararam={'perto': C}, mudaram=['mesma'], sem_arte=['largo'], feitos=['quarto']),
     TRIPLA_PROPRIA),
    ('tripla-geral', dict(pararam={'perto': G}, mudaram=['mesma'], sem_arte=['largo'], feitos=['quarto']),
     TRIPLA_GERAL),
    ('geral-e-sem-arte', dict(pararam={'perto': G}, sem_arte=['largo']), SEM_ARTE_LARGO_INTEIRA + ' ' + GERAL_SEM),
    ('so-a-borda', dict(pararam={'perto': C}), BORDA_PERTO),
    ('so-a-tinta', dict(pararam={'perto': T}), TINTA_PERTO),
    ('so-o-geral', dict(pararam={'perto': G}), GERAL_SEM),
]


@pytest.mark.parametrize('args,texto', [c[1:] for c in PARADAS], ids=[c[0] for c in PARADAS])
def test_2_parada_pede_o_render_uma_vez_so(args, texto):
    """(2) na parada, o pedido de render so na ultima frase que o traz; as de antes dizem so o que ajustar."""
    motivo = next(iter(args['pararam'].values()))
    v = _texto('parou', motivo, **args)
    assert v == texto
    _conferir_pedido(v)


CANCELAMENTOS = [
    # (1) o exemplo da decisao: os sem arte antes das paradas, na forma curta
    ('exemplo-1', dict(pararam={'perto': C}, mudaram=['mesma'], sem_arte=['largo']), EXEMPLO_1),
    ('borda-e-sem-arte', dict(pararam={'perto': C}, sem_arte=['largo']),
     ' '.join([CANCELADO_SEM, SEM_ARTE_LARGO_CURTA, BORDA_PERTO])),
    ('borda-e-sem-arte-com-pronto', dict(pararam={'perto': C}, sem_arte=['largo'], feitos=['mesma']),
     ' '.join([CANCELADO_COM, SEM_ARTE_LARGO_CURTA, BORDA_PERTO])),
    ('tinta-e-sem-arte', dict(pararam={'perto': T}, sem_arte=['largo']),
     ' '.join([CANCELADO_SEM, SEM_ARTE_LARGO_CURTA, TINTA_PERTO])),
    # (2) a borda e a tinta no Cancelar
    ('borda-e-tinta', dict(pararam={'perto': C, 'largo': T}), CANCELADO_SEM + ' ' + EXEMPLO_2),
    ('tinta-e-borda-com-pronto', dict(pararam={'perto': T, 'largo': C}, feitos=['mesma']),
     CANCELADO_COM + ' ' + TINTA_BORDA),
    ('borda-tinta-e-sem-arte', dict(pararam={'perto': C, 'largo': T}, sem_arte=['quarto']),
     ' '.join([CANCELADO_SEM, SEM_ARTE_QUARTO_CURTA, EXEMPLO_2])),
    ('borda-tinta-sem-arte-e-mudou', dict(pararam={'perto': C, 'largo': T}, sem_arte=['quarto'], mudaram=['mesma']),
     ' '.join([CANCELADO_SEM, SEM_ARTE_QUARTO_CURTA, EXEMPLO_2, TAMBEM_UM])),
    # (1) e (2): o problema geral com sem arte; a frase dos sem arte e o unico pedido e fica inteira, antes do bloco
    ('geral-e-sem-arte', dict(pararam={'perto': G}, sem_arte=['largo']),
     ' '.join([CANCELADO_SEM, SEM_ARTE_LARGO_INTEIRA, GERAL_NO_BLOCO])),
    # o que nao muda: o Cancelar so com o formato do meio, com sem arte e com mudou (0.39.0)
    ('so-o-corte-e-sem-arte', dict(sem_arte=['largo']), CANCELADO_SEM + ' ' + SEM_ARTE_LARGO_INTEIRA),
    ('so-o-corte-e-sem-arte-com-pronto', dict(sem_arte=['largo'], feitos=['mesma']),
     CANCELADO_COM + ' ' + SEM_ARTE_LARGO_INTEIRA),
    ('so-o-corte-do-motivo-parado-e-sem-arte', dict(pararam={'perto': 'parado'}, sem_arte=['largo']),
     CANCELADO_SEM + ' ' + SEM_ARTE_LARGO_INTEIRA),
    ('tripla-do-cancelar', dict(mudaram=['mesma'], sem_arte=['largo']), TRIPLA_CANCELAR),
    ('so-a-borda', dict(pararam={'perto': C}), CANCELADO_SEM + ' ' + BORDA_PERTO),
    ('borda-e-mudou', dict(pararam={'perto': C}, mudaram=['mesma']), ' '.join([CANCELADO_SEM, BORDA_PERTO, TAMBEM_UM])),
]


@pytest.mark.parametrize('args,texto', [c[1:] for c in CANCELAMENTOS], ids=[c[0] for c in CANCELAMENTOS])
def test_1_2_cancelar_sem_arte_antes_das_paradas(args, texto):
    """(1) no Cancelar com parada antes do corte, a frase do Cancelar, os sem arte, as paradas e o "também mudou";
    (2) o pedido de render uma vez so. Sem parada, a ordem da 0.39.0."""
    v = _texto('cancelada', None, **args)
    assert v == texto
    _conferir_pedido(v)
    paradas = [f for f, m in (args.get('pararam') or {}).items() if m != 'parado']
    if args.get('sem_arte') and paradas:
        # os sem arte entre a frase do Cancelar e a primeira parada
        sem_arte = v.index(N[args['sem_arte'][0]])
        assert sem_arte < min(v.index('O render do formato ' + N[f]) for f in paradas), v
        if args.get('mudaram'):
            assert v.endswith(TAMBEM_UM), v


def test_2_frases_de_um_motivo_so_e_constantes_ficam():
    """(2) as constantes das frases de um motivo so nao mudam: a forma sem o pedido e montada so na mensagem."""
    assert tt.TEXTOS_POR_MOTIVO_COM_FORMATO[C][0].format(formatos='400x240') == BORDA_PERTO + ' ' + PRONTOS
    assert tt.TEXTOS_POR_MOTIVO_COM_FORMATO[T][0].format(formatos='400x240') == TINTA_PERTO + ' ' + PRONTOS
    assert tt.texto_sem_arte(['2048x720']) == SEM_ARTE_LARGO_INTEIRA
    assert tt.texto_sem_arte(['2048x720'], tt.SEM_ARTE_SEM_RENDER) == 'Confirme a família e clique em Salvar e seguir.'
    # a forma sem o pedido, montada na mensagem, e a forma curta dos sem arte, no singular e no plural
    for inteira, curta in zip(tt.SEM_ARTE_PEDIDO, tt.SEM_ARTE_SEM_RENDER):
        assert tt.pedido_uma_vez(inteira + ' ' + BORDA_PERTO) == curta + ' ' + BORDA_PERTO
        assert tt.pedido_uma_vez(inteira) == inteira
    # as afirmacoes de quem pede render nao sao pedido e ficam
    assert tt.PEDE_RENDER_DE_NOVO == ('Ele pede render de novo.', 'Eles pedem render de novo.')
    assert tt.RENDER_CANCELADO_SEM_PRONTOS == CANCELADO_SEM


# ------------------------------------------------------------------ pelo ato de render de verdade
def _mexer(monkeypatch, s, *, mudam=(), fora=(), falha=None, cancelar_em=None):
    """Depois do pedido: o contrato de mudam muda, a familia de fora cai, o render de falha para com o motivo, e o
    Cancelar chega quando o render de cancelar_em comeca (como test_tela_perguntas_f11._mexer)."""
    montar, sem_familia, renderizar = (execucao.montar_contrato, execucao.sem_familia_confirmada,
                                       execucao.renderizar)

    def mudar(pasta, formato='origem', funcoes=None):
        contrato, bloqueios, confirmar = montar(pasta, formato, funcoes)
        if formato in mudam and contrato is not None:
            contrato = dict(contrato, fora_da_peca=list(contrato['fora_da_peca']) + ['mudou-depois'])
        return contrato, bloqueios, confirmar

    def sem(pasta, formato, **k):
        return True if formato in fora else sem_familia(pasta, formato, **k)

    def render(pasta, **k):
        f = k.get('formato')
        if falha and f in falha:
            raise execucao.ErroRender('falha do teste', falha[f])
        if f == cancelar_em:
            s.tarefas.cancelar(s.tarefas.ultima.id)
        return renderizar(pasta, **k)
    monkeypatch.setattr(execucao, 'montar_contrato', mudar)
    monkeypatch.setattr(execucao, 'sem_familia_confirmada', sem)
    monkeypatch.setattr(execucao, 'renderizar', render)


def _ato(job, monkeypatch, pedidos, **mexer):
    s = aren.servidor(job).iniciar()
    try:
        biscoito = asrv.entrar(s)
        _c, v = aren.pedir(s, biscoito, pedidos)
        assert v and v['situacao'] == 'feita', v
        _mexer(monkeypatch, s, **mexer)
        _codigo, fim = aren.confirmar(s, biscoito, v['resposta']['pedido'])
    finally:
        s.parar()
    return fim


@pytest.fixture
def job_render(modelo_ato_render, tmp_path):
    return ajob.copiar_job(modelo_ato_render, tmp_path)


@aren.RENDER
@pytest.mark.parametrize('pedidos,mexer,situacao,texto', [
    (['perto', 'largo'], dict(falha={'perto': C, 'largo': T}), 'parou', EXEMPLO_2),
    (['perto', 'largo'], dict(falha={'perto': T, 'largo': C}), 'parou', TINTA_BORDA),
    (['mesma', 'perto', 'largo'], dict(mudam=['mesma'], falha={'perto': C, 'largo': T}), 'parou',
     BORDA_TINTA + ' ' + TAMBEM_UM),
    (['perto', 'largo', 'mesma'], dict(fora=['mesma'], falha={'perto': C, 'largo': T}), 'parou',
     SEM_ARTE_MESMA_CURTA + ' ' + BORDA_TINTA),
    (['perto', 'largo'], dict(fora=['largo'], falha={'perto': C}), 'parou', SEM_ARTE_LARGO_CURTA + ' ' + BORDA_PERTO),
    (['perto', 'largo'], dict(fora=['largo'], falha={'perto': T}), 'parou', SEM_ARTE_LARGO_CURTA + ' ' + TINTA_PERTO),
    (['perto', 'largo'], dict(fora=['largo'], falha={'perto': G}), 'parou', SEM_ARTE_LARGO_INTEIRA + ' ' + GERAL_SEM),
    (['perto', 'largo', 'mesma'], dict(fora=['largo'], falha={'perto': C}, cancelar_em='mesma'), 'cancelada',
     ' '.join([CANCELADO_SEM, SEM_ARTE_LARGO_CURTA, BORDA_PERTO])),
    (['perto', 'largo', 'mesma'], dict(falha={'perto': C, 'largo': T}, cancelar_em='mesma'), 'cancelada',
     CANCELADO_SEM + ' ' + EXEMPLO_2),
    (['perto', 'largo', 'mesma'], dict(fora=['largo'], falha={'perto': G}, cancelar_em='mesma'), 'cancelada',
     ' '.join([CANCELADO_SEM, SEM_ARTE_LARGO_INTEIRA, GERAL_NO_BLOCO])),
    (['largo', 'mesma'], dict(fora=['largo'], cancelar_em='mesma'), 'cancelada',
     CANCELADO_SEM + ' ' + SEM_ARTE_LARGO_INTEIRA),
], ids=['exemplo-2', 'tinta-e-borda', 'borda-tinta-e-mudou', 'borda-tinta-e-sem-arte', 'borda-e-sem-arte',
        'tinta-e-sem-arte', 'geral-e-sem-arte', 'cancelar-borda-e-sem-arte', 'cancelar-borda-e-tinta',
        'cancelar-geral-e-sem-arte', 'cancelar-so-o-corte-e-sem-arte'])
def test_1_2_pelo_ato_de_render(job_render, monkeypatch, pedidos, mexer, situacao, texto):
    fim = _ato(job_render, monkeypatch, pedidos, **mexer)
    assert fim['situacao'] == situacao, fim
    assert fim['texto'] == texto
    _conferir_pedido(fim['texto'])
    for p in aren.PROIBIDOS:
        if p == 'Trezion' and 'chame a Trezion' in texto:
            continue
        assert p not in fim['texto'], (p, fim['texto'])


# ------------------------------------------------------------------ a frase longa na caixa do painel do passo 5
JS_CAIXA = '''() => { const n = document.getElementById("painel-mensagem"); const r = n.getBoundingClientRect();
  const lado = document.getElementById("passo-formatos").getBoundingClientRect();
  const outros = Array.from(document.querySelectorAll("#passo-formatos button, #passo-formatos h1"))
    .filter(b => b.getClientRects().length && !n.contains(b)).map(b => b.getBoundingClientRect())
    .filter(o => o.left < r.right - 0.5 && o.right > r.left + 0.5 && o.top < r.bottom - 0.5 && o.bottom > r.top + 0.5);
  return {texto: n.hidden ? null : n.textContent, tipo: n.dataset.tipo || "",
          corta: n.scrollWidth > n.clientWidth + 1 || n.scrollHeight > n.clientHeight + 1,
          dentro: r.left >= lado.left - 0.5 && r.right <= Math.min(lado.right, window.innerWidth) + 0.5,
          sobre: outros.length, visivel: r.width > 0 && r.height > 0}; }'''
JS_ABRIR_FORMATO = '''f => document.querySelector(
  '#lista-formatos .linha-formato[data-formato="' + f + '"] .linha-abrir').click()'''
JS_QUADRO_PRONTO = ('() => { const q = document.querySelector("#formato-detalhe .ad-quadro"); '
                    'return q && q.dataset.pronto ? "1" : ""; }')
PERTO = 'perto'  # o job renderizado de apoio.aprovar


def _json(route, dados, status=200):  # numero-neutro: codigo HTTP
    route.fulfill(status=status, content_type='application/json', body=json.dumps(dados).encode('utf-8'))


@contextlib.contextmanager
def _pagina(job, janela, passo=None, *, rotas=()):
    """O servidor da tela no modo de teste e a pagina; os erros de script da pagina fazem o teste falhar."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    conteudo = te.montar(job)
    navegador.apontar_playwright()
    erros = []
    srv = asrv.servidor_tela(job, conteudo)
    try:
        with sync_playwright() as pw:
            nav = apag.lancar(pw)
            try:
                p = apag.Pagina.abrir(nav, srv, janela=janela, passo=None, rotas=list(rotas))
                p.pg.on('pageerror', lambda e: erros.append(str(e)))
                if passo:
                    p.passo(passo)
                yield p
            finally:
                nav.close()
    finally:
        srv.parar()
    assert not erros, erros


@pytest.fixture
def copia(renderizado, tmp_path):
    """Uma copia do job renderizado por teste (o caminho do Confirmar, como test_tela_sobras_f11)."""
    return ajob.copiar_job(renderizado, tmp_path)


@SO_WINDOWS
@pytest.mark.parametrize('janela', [(1280, 720), (1024, 768)], ids=['1280x720', '1024x768'])  # numero-neutro: px
def test_1_2_pagina_mostra_a_frase_longa_inteira(copia, janela):
    """(1) e (2) a frase do exemplo 1 (a mais longa) chega a caixa do painel do passo 5 depois do Confirmar da janela
    (o caminho de uso), como o servidor manda, inteira, dentro do passo e sem cobrir um botao."""
    fim = dict(_vista('cancelada', None, pararam={'perto': C}, mudaram=['mesma'], sem_arte=['largo']), id='t-r13')
    assert fim['texto'] == EXEMPLO_1
    preparo = {'id': 't-p13', 'nome': tt.TAREFA_PREPARO, 'situacao': 'feita', 'etapa': None, 'etapa_texto': None,
               'formato': None, 'formatos': [], 'feitos': [], 'faltam': [], 'decorrido_s': 1.0, 'texto': '',
               'motivo': None,
               'resposta': {'pedido': 'p13', 'titulo': 'Aprovar', 'texto': 'Aprovar o formato.', 'sim': 'Aprovar',
                            'nao': 'Cancelar', 'formatos': [{'id': PERTO, 'nome': '400x240'}]}}
    presos = []
    rotas = [('**/api/ato/pedir', lambda r: _json(r, {'tarefa': 't-p13'}, 202)),  # numero-neutro: codigo HTTP
             ('**/api/tarefa/t-p13', lambda r: _json(r, preparo)),
             ('**/api/ato/confirmar', lambda r: _json(r, {'tarefa': 't-r13'}, 202)),  # numero-neutro: codigo HTTP
             ('**/api/tarefa/t-r13', lambda r: _json(r, fim)),
             # o preparo e do teste, sem arquivo final: o pedido da imagem fica sem resposta (o Confirmar fica ligado)
             ('**/final/**', lambda r: presos.append(r))]
    with _pagina(copia, janela, 'formatos', rotas=rotas) as p:
        pg = p.pg
        pg.evaluate(JS_ABRIR_FORMATO, PERTO)
        apag.esperar(pg, JS_QUADRO_PRONTO)
        pg.evaluate('() => document.querySelector("#formato-detalhe .detalhe-aprovar").click()')
        apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""', teto_s=30)
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=sim]").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "cancelada" ? "1" : ""', teto_s=30)
        pg.evaluate('() => document.getElementById("painel-mensagem").scrollIntoView({block: "nearest"})')
        apag.quadros(pg, 2)
        caixa = pg.evaluate(JS_CAIXA)
    assert caixa == {'texto': EXEMPLO_1, 'tipo': 'cancelada', 'corta': False, 'dentro': True, 'sobre': 0,
                     'visivel': True}, caixa
