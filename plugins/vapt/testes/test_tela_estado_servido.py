# -*- coding: utf-8 -*-
"""Guarda do estado que a tela serve (vapt.tela.estado), sem Chromium.

Cada caso tira o sha256 do conteudo servido: o conteudo sem as funcoes, em JSON com as chaves ordenadas, os bytes de
assets e fontes trocados pelo sha deles e a pasta do job e o job_id trocados por marcadores. A hora do Vapt
(vapt.briefing.modelo.agora) fica parada em aest.HORA na criacao dos jobs e nos atos: o painel mostra a data de cada
versao do briefing.

Os casos passam pela montagem, pelo recarregar depois de um ato e pelo atualizar (sem mudanca, pelo atalho do passo 3
e com a estrutura das familias nova) nos tres jobs sinteticos de apoio.estado_da_tela, cada caso numa copia nova. Os
atos passam pelo servidor da tela no modo de teste, como nos outros testes sem Chromium.

O atalho do passo 3 (o atualizar que refaz so o estado, sem a base) e guardado pela contagem de montagens (te.montar)
e pelas previas da abertura: no job que espera, montar de novo tambem nao deriva e daria o mesmo conteudo.

Trocar um sha em SHAS pede, na mensagem do commit, a explicacao da diferenca no conteudo servido.
"""
import hashlib
import json

import pytest

from apoio import estado_da_tela as aest
from apoio import leitura as alei
from apoio import servidor as asrv
from apoio.previa import ato
from vapt import arquivos_do_job
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.tela import estado as te
from vapt.tela import rascunho as tr


# o sha256 do conteudo servido em cada caso
SHAS = {
    # F4 da critica de 10/12 (0.32.0): as opcoes do passo 2 e do Design system (vapt.tela.funcoes.opcoes) ganham
    # 'sangria_tolerancia' (1.0, derivacao.enquadramento_tolerancia_px) e 'escala_conteudo_forte' (0.9,
    # derivacao.escala_conteudo_forte_da_regra), que o desenho de cada regra usa. So isso muda nos dez casos: tirar os
    # dois campos no conteudo de agora da os shas de antes (conferido).
    # F3 da critica de 10/12 (0.31.0, S4): no passo 5, o formato sem layout cuja familia esta confirmada no rascunho,
    # e nao no briefing gravado, diz o rotulo 'Família confirmada' e o motivo 'Família confirmada. O layout sai quando
    # você salvar o briefing.' (antes 'Sem layout' e 'Este formato ainda não tem layout. Ele espera uma decisão sua em
    # Famílias.'). So os tres casos do job derivado mudam: derivado_montar e derivado_estrutura num formato (o
    # 1920x1080, da horizontal), derivado_recarregar em dois (o 1920x1080 e o 1080x1920, da vertical confirmada).
    # Trocar as duas frases de volta no conteudo de agora da os shas de antes (conferido caso a caso).
    # F2 da critica de 10/12 (0.30.0): o detalhe dos itens do "Faltam" diz a medida no lugar do id do Vapt, e o numero
    # solto diz o que conta. Nos dez casos so o detalhe muda; o texto, o "ir" de cada item e o resto do estado ficam
    # iguais (conferido contra o HEAD, item a item):
    #   espera (os quatro): '6' vira '6 valores' e 'globo-meia-300x600, globo-mesma-640x320' vira
    #     '300 x 600 (meia), 640 x 320 (mesma)';
    #   derivado_montar: as familias sem confirmacao, 'f1080x1920' e 'f300x600' viram '1080x1920' e '300x600';
    #   derivado_recarregar: a familia do 'f300x600', a unica sem confirmacao, vira '300x600';
    #   derivado_estrutura: a familia junta de volta, 'f1080x1920, f300x600' vira '1080x1920, 300x600';
    #   salvo (os tres): as familias 'f1920x1080', 'f1080x1920' e 'f300x600' e o formato sem layout 'f1920x1080'
    #     viram '1920x1080', '1080x1920', '300x600' e '1920x1080'.
    # Decisao 243 (0.28.1): a copia entre familias nao tem tamanho minimo. Nos jobs derivado e salvo, a familia que a
    # regra do tamanho separou passa a listar o 1080x1920 em copiar_de (era vazio); so isso muda nos cinco shas
    # abaixo (derivado_montar, derivado_recarregar e os tres do job salvo).
    # Todos os casos levam as frases dos formatos digitados (vapt.specs.digitados.MENSAGENS, em specs.digitados):
    # mudar uma frase muda todos os shas. Todos levam tambem o passo_2 do estado: a lista do que falta no passo 2 e
    # no Design system (vapt.tela.funcoes.pendencias_na_tela, com os textos dela) e tudo de que ela depende: as escolhas
    # do rascunho e a prancheta da peca (quadro, null nestes jobs sem prancheta).
    # a montagem do job que espera o passo 2, sem familia nem previa; o atualizar sem mudanca deixa o mesmo conteudo.
    # Os dois itens do passo 1 no "Faltam" (os valores de spec e o giro) levam no ir o bloco aonde o "Ir" leva. O
    # motivo da espera leva o nome da primeira camada sem funcao e, em ir, o cartao dela
    'espera_montar': 'f9c8bd0b243e683ee0ee7bd7ee61a4714f0fadc6ef94a19eb66481a6ead3213e',
    # o estado refeito com o passo 2 pela metade no rascunho, pelo recarregar, pelo atalho do passo 3 e pelo
    # recarregar do atalho: os tres dao o mesmo, e da montagem mudam o passo 3 (passo_2_aplicado False) e o passo 2
    'espera_recarregar': '0e69cd3b5631e85f70e998cf673a598022d62ce71f6878ad776f30d1426d655b',
    'espera_atalho_do_passo_3': '0e69cd3b5631e85f70e998cf673a598022d62ce71f6878ad776f30d1426d655b',
    'espera_recarregar_do_atalho': '0e69cd3b5631e85f70e998cf673a598022d62ce71f6878ad776f30d1426d655b',
    # a montagem com tres familias derivadas, uma separada pela regra do tamanho, e a horizontal confirmada; o
    # registro de cada familia (vapt.tela.forma.Familia) sem o aviso, que fica so no grupo do estado
    'derivado_montar': 'e9ff078f28798c4cc7dfed701ecd7a5e719d4c7c034630e0a9ee62e895ebee5a',
    # o estado depois de confirmar a vertical: as duas confirmadas, o que falta, o painel e a frase de cada familia
    'derivado_recarregar': 'edc6641ec96fbc4169cf9b4dbebed68f86a45d13807f2547e0ac7086e45c03ea',
    # a montagem nova depois de "Juntar de volta" na familia que a regra do tamanho separou
    'derivado_estrutura': '9a2619f46029f08c7800baeb98fdd2a54d6f29d620ba2cd231f9c5e772024376',
    # a montagem com o briefing salvo e o passo 2 mudado sem fechar; o atalho do passo 3 e o recarregar dele, com o
    # passo 2 mudado de novo e ainda sem fechar, dao o mesmo conteudo entre si. Da montagem so muda o passo_2 do
    # estado, com as escolhas de agora
    'salvo_montar': 'abf8d672f34b3117bd98c6b1aa3e426eb2cddcdef677317a48ec8aaed654aa30',
    'salvo_atalho_do_passo_3': '7c29d23fd7f086ed0a87af5d0aad8a927d7c8558fa9850e19e72a19ad0b72dce',
    'salvo_recarregar_do_atalho': '7c29d23fd7f086ed0a87af5d0aad8a927d7c8558fa9850e19e72a19ad0b72dce',
}


def _canonico(v):
    if isinstance(v, dict):
        return {str(k): _canonico(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_canonico(x) for x in v]
    if isinstance(v, (bytes, bytearray)):
        return 'sha256:' + hashlib.sha256(v).hexdigest()
    if v is None or isinstance(v, (str, int, float, bool)):
        return v
    raise TypeError('tipo fora do conteudo servido: %r' % type(v))


def impressao(conteudo, job, base, marcadores=None):
    """(sha256, texto) do conteudo servido sem as funcoes. A pasta do job e o job_id viram marcadores, e cada texto
    de marcadores ({texto: marcador}) tambem; nenhum outro caminho da pasta temporaria pode sobrar."""
    dados = _canonico({k: v for k, v in conteudo.items() if not callable(v)})
    texto = json.dumps(dados, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    job = job.resolve()
    for forma in (str(job), job.as_posix()):
        texto = texto.replace(json.dumps(forma)[1:-1], '<job>')
    texto = texto.replace(conteudo['estado']['job_id'], '<job_id>')
    for de, para in (marcadores or {}).items():
        texto = texto.replace(de, para)
    for forma in (str(base.resolve()), base.resolve().as_posix()):
        assert json.dumps(forma)[1:-1] not in texto, 'sobrou caminho temporario no conteudo servido'
    return hashlib.sha256(texto.encode('utf-8')).hexdigest(), texto


def conferir(caso, conteudo, job, base, marcadores=None):
    sha, _texto = impressao(conteudo, job, base, marcadores)
    assert sha == SHAS[caso], '%s: %s' % (caso, sha)


@pytest.fixture(autouse=True)
def _hora_parada():
    with aest.hora_parada():
        yield


@pytest.fixture
def raiz(tmp_path_factory):
    """A pasta temporaria de toda a sessao, onde ficam os modelos e as copias dos jobs."""
    return tmp_path_factory.getbasetemp()


@pytest.fixture
def derivacoes(monkeypatch):
    """Quantas vezes a tela derivou de novo (nd.derivar_em_memoria): o atalho do passo 3 nao deriva."""
    contas = []
    real = nd.derivar_em_memoria

    def contar(*a, **k):
        contas.append(1)
        return real(*a, **k)
    monkeypatch.setattr(nd, 'derivar_em_memoria', contar)
    return contas


@pytest.fixture
def montagens(monkeypatch):
    """Quantas vezes a tela foi montada de novo (te.montar, que o atualizar chama pelo nome do modulo). No job que
    espera, montar de novo nao deriva: so esta conta separa o atalho do passo 3 de uma montagem nova."""
    contas = []
    real = te.montar

    def contar(*a, **k):
        contas.append(1)
        return real(*a, **k)
    monkeypatch.setattr(te, 'montar', contar)
    return contas


# ------------------------------------------------------------------ o job na espera do passo 2
def test_espera_montar_e_atualizar_sem_mudanca(job_estado_espera, raiz):
    """A montagem do job sem briefing: o passo 3 espera o passo 2, sem familia nem previa. O atualizar logo depois,
    sem nada mudado no job, devolve None, e o conteudo segue o mesmo."""
    job, _funcoes = job_estado_espera
    conteudo = te.montar(job)
    assert conteudo['estado']['passo_3']['aguarda_passo_2'] is True
    assert conteudo['familias'] == {} and conteudo['editar'] is te._sem_previa
    conferir('espera_montar', conteudo, job, raiz)
    assert conteudo['atualizar']() is None
    conferir('espera_montar', conteudo, job, raiz)


def test_espera_recarregar_depois_do_autosave(job_estado_espera, raiz):
    """O recarregar depois do autosave do passo 2 pela metade, como o servidor o chama depois de cada ato. Ele refaz
    o estado inteiro com o rascunho de agora, o passo 3 tambem: o rascunho ja tem passo 2, que nao entrou, e por isso
    passo_2_aplicado sai False. O resto e o da montagem, e o conteudo e o mesmo do atalho do passo 3."""
    job, funcoes = job_estado_espera
    conteudo = te.montar(job)
    recarregar = conteudo['recarregar']
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2_pela_metade(s, job, funcoes)
    finally:
        s.parar()
    conferir('espera_recarregar', dict(conteudo, estado=recarregar()), job, raiz)


def no_atalho(conteudo, novo, montagens, derivacoes):
    """O atualizar tomou o atalho do passo 3: nenhuma montagem nova, nenhuma derivacao, e as previas e as familias
    sao os mesmos objetos da abertura."""
    assert novo is not None
    assert montagens == [] and derivacoes == []
    assert novo['previas'] is conteudo['previas'] and novo['familias'] is conteudo['familias']


def test_espera_atalho_do_passo_3(job_estado_espera, raiz, derivacoes, montagens):
    """O atualizar quando o passo 2 muda e continua sem fechar (o atalho do passo 3): a tela nao e montada de novo,
    nada e derivado, as previas e as familias sao as da montagem, e o estado e refeito com o rascunho de agora (aqui
    so o passo_3 muda). O recarregar que o atalho deixa (o servidor o chama depois de cada ato) da o mesmo estado."""
    job, funcoes = job_estado_espera
    conteudo = te.montar(job)
    atualizar = conteudo['atualizar']
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2_pela_metade(s, job, funcoes)
    finally:
        s.parar()
    montagens.clear()
    derivacoes.clear()
    novo = atualizar()
    no_atalho(conteudo, novo, montagens, derivacoes)
    assert novo['estado']['passo_3'] != conteudo['estado']['passo_3']
    conferir('espera_atalho_do_passo_3', novo, job, raiz)
    estado = novo['recarregar']()
    assert estado == novo['estado'] and montagens == [] and derivacoes == []
    conferir('espera_recarregar_do_atalho', dict(novo, estado=estado), job, raiz)


# ------------------------------------------------------------------ o job com familias derivadas
def test_derivado_montar_e_atualizar_sem_mudanca(job_estado_derivado, modelo_estado_derivado, raiz):
    """A montagem do job com tres familias derivadas, uma separada pela regra do tamanho e a horizontal confirmada.
    O atualizar logo depois, sem nada mudado no job, devolve None, e o conteudo segue o mesmo."""
    job = job_estado_derivado
    conteudo = te.montar(job)
    assert conteudo['estado']['passo_3']['aguarda_passo_2'] is False
    assert conteudo['estado']['confirmadas'] == [modelo_estado_derivado['horizontal']]
    assert any(f['separado_por_tamanho'] for f in conteudo['familias'].values())
    conferir('derivado_montar', conteudo, job, raiz)
    assert conteudo['atualizar']() is None
    conferir('derivado_montar', conteudo, job, raiz)


def test_derivado_recarregar_depois_de_confirmar(job_estado_derivado, modelo_estado_derivado, raiz):
    """O recarregar depois do ato "Confirmar familia" na vertical, que grava o rascunho: as duas familias confirmadas,
    a lista do que falta, o painel e a frase de cada familia de agora, sem derivar de novo."""
    job = job_estado_derivado
    conteudo = te.montar(job)
    recarregar = conteudo['recarregar']
    vertical = alei.familia_de(conteudo, 'f1080x1920')
    f = tr.ler(job, tr.laudo_sha256(job))[0]['familias'][vertical]
    s = asrv.servidor_tela(job, conteudo)
    try:
        ato(s, asrv.entrar(s), 'familia', {'familia': vertical, 'versao': f['versao'], 'edicoes': [], 'quebras': []})
    finally:
        s.parar()
    estado = recarregar()
    assert estado['confirmadas'] == sorted([modelo_estado_derivado['horizontal'], vertical])
    conferir('derivado_recarregar', dict(conteudo, estado=estado), job, raiz)


def test_derivado_atualizar_com_estrutura_nova(job_estado_derivado, raiz, derivacoes, montagens):
    """O atualizar depois do ato "Juntar de volta" na familia que a regra do tamanho separou: a estrutura das
    familias muda, e a tela e montada de novo, com derivacao."""
    job = job_estado_derivado
    conteudo = te.montar(job)
    atualizar = conteudo['atualizar']
    separada = next(g for g, f in conteudo['familias'].items() if f['separado_por_tamanho'])
    s = asrv.servidor_tela(job, conteudo)
    try:
        ato(s, asrv.entrar(s), 'familia_juntar', {'familia': separada})
    finally:
        s.parar()
    montagens.clear()
    derivacoes.clear()
    novo = atualizar()
    assert novo is not None and montagens == [1] and derivacoes
    assert separada not in novo['familias']
    conferir('derivado_estrutura', novo, job, raiz)


# ------------------------------------------------------------------ o job com o briefing salvo e o passo 2 mudado
def _marcas_do_salvo(job):
    """A hora do briefing salvo e a marca do layout gravado de cada formato (estado.painel) viram marcadores: o ato
    de salvar grava com a hora do relogio, fora da hora parada, e a marca do layout muda a cada rodada."""
    quando = mb.ler(job)['cabecalho']['quando']
    marcas = {} if quando == aest.HORA else {quando: '<salvo_em>'}
    for fid, _l, _a in aest.FORMATOS:
        marca = te._marca_do_layout(arquivos_do_job.ler_derivacao(job, fid))
        if marca is not None:
            marcas[marca] = '<layout_%s>' % fid
    return marcas


def test_salvo_atalho_do_passo_3(job_estado_salvo, raiz, derivacoes, montagens):
    """O atalho do passo 3 com familias na tela: o briefing salvo da as familias, e o passo 2 mudado de novo continua
    sem fechar. A tela nao e montada de novo, nada e derivado, e o estado e refeito com o rascunho de agora. O
    recarregar que o atalho deixa da o mesmo estado."""
    job, funcoes = job_estado_salvo
    marcas = _marcas_do_salvo(job)
    conteudo = te.montar(job)
    assert conteudo['estado']['passo_3']['aguarda_passo_2'] is False and conteudo['familias']
    conferir('salvo_montar', conteudo, job, raiz, marcas)
    atualizar = conteudo['atualizar']
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2(s, job, funcoes, sorted(funcoes)[1])
    finally:
        s.parar()
    montagens.clear()
    derivacoes.clear()
    novo = atualizar()
    no_atalho(conteudo, novo, montagens, derivacoes)
    conferir('salvo_atalho_do_passo_3', novo, job, raiz, marcas)
    estado = novo['recarregar']()
    assert estado == novo['estado'] and montagens == [] and derivacoes == []
    conferir('salvo_recarregar_do_atalho', dict(novo, estado=estado), job, raiz, marcas)
