# -*- coding: utf-8 -*-
"""O render nao faz arte de familia nao confirmada (03/12, decisao do Duda; fecha o ponto que ficou aberto na 0.19.4).

Antes, o render gerava o PNG de um formato cuja derivacao e proposta da galeria (ou copia da familia) sem confirmacao,
e so a entrega recusava. Agora o render pula esses formatos e diz numa frase, na tela e no retorno do motor, quais
ficam sem arte e por que, mandando confirmar a familia e pedir o render de novo. A condicao e a da entrega
(vapt.entrega.portao.proposta_sem_confirmacao, a mesma de conferir_familia), com as mesmas excecoes: a confirmacao do
modo de teste conta para a proposta, e a derivacao que nao e proposta (briefing sem as familias da tela) renderiza.
Com todos os formatos fora, o render nao faz nada e diz isso. Os formatos confirmados renderizam como antes.

O job e o sintetico de test_tela_salvar. A familia sem confirmacao e a do job gravado antes da 0.19.4
(test_confirmacao_da_galeria._de_antes): a confirmacao sem a versao da galeria vale como nao confirmada, e o
"vapt derivar" grava a proposta sem ela. O render de verdade nao roda aqui (ele so e chamado, e anotado)."""
import json

import pytest

import test_confirmacao_da_galeria as tcg
import test_tela_salvar as tsv
from test_tela_salvar import job, modelo  # noqa: F401  (as fixtures do job sintetico)
from vapt import contratos, humano
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.entrega import portao
from vapt.render import execucao
from vapt.tela import ato_render as tar
from vapt.tela import rascunho as tr
from vapt.tela import tarefas as tt

IDS = [fid for fid, _w, _h in tsv.FORMATOS]
VERTICAIS = [fid for fid, _w, _h in tsv.VERTICAIS]
# nada de comando para o DA, de arquivo, de travessao, de codigo nem de Trezion (os de test_tela_ato_render)
PROIBIDOS = ('"vapt', 'vapt render', '--', 'Rode', 'rode ', 'terminal', 'comando', '.json', 'render/',
             'familia_sem_confirmacao', chr(0x2013), chr(0x2014), 'Trezion', '?')


def _proposta(job, fid):
    d = tsv._deriv(job, fid)
    return d.get('caminho') in ('galeria', 'familia'), (d.get('proposta') or {}).get('confirmada')


def _de_antes_so(job, formatos):
    """Como test_confirmacao_da_galeria._de_antes, so na familia que tem os formatos: a confirmacao dela sem a versao
    da galeria no rascunho e no briefing. Depois, o "vapt derivar" grava a proposta dela sem a confirmacao."""
    alvo = set(formatos)
    arq = job / tr.ARQUIVO
    dados = json.loads(arq.read_text(encoding='utf-8'))
    for f in dados['familias'].values():
        if alvo & set(f.get('formatos') or []) and isinstance(f.get('confirmacao'), dict):
            f['confirmacao'] = tcg._sem_a_galeria(f['confirmacao'])
    contratos.gravar(arq, dados, tr.ESQUEMA)
    b = mb.ler(job)
    for c in b['composicoes']:
        if alvo & set(c['formatos']):
            c['confirmacao'] = tcg._sem_a_galeria(c['confirmacao'])
    contratos.gravar(job / mb.ARQUIVO, b, mb.ESQUEMA)
    nd.derivar(job)


@pytest.fixture
def sem_familia(job, modelo):
    """O job com todas as familias confirmadas na tela (modo de teste) e a familia vertical de antes da 0.19.4,
    derivado de novo. Devolve (job, formatos sem confirmacao, formatos confirmados)."""
    tcg._salvo(job, modelo)
    _de_antes_so(job, VERTICAIS)
    fora = [fid for fid in IDS if _proposta(job, fid) == (True, False)]
    dentro = [fid for fid in IDS if fid not in fora]
    # o caso: a familia vertical saiu da galeria sem a confirmacao; as outras seguem confirmadas
    assert fora and set(fora) <= set(VERTICAIS), fora
    assert dentro and all(_proposta(job, fid)[1] is not False for fid in dentro), dentro
    return job, fora, dentro


@pytest.fixture
def sessao():
    s = humano.abrir_sessao_tela(teste=True)
    yield s
    humano.fechar_sessao_tela(s)


@pytest.fixture
def renders(monkeypatch):
    """Os formatos que o ato mandou ao render; o render de verdade nao roda (o selo e conferido e gasto)."""
    feitos = []

    def anotar(pasta, **k):
        humano.conferir(k['disparo'], 'render', consumir=True, alvo=k['formato'])
        feitos.append(k['formato'])
        return {'tempo_s': 0.0, 'textos': {'camadas': 0, 'paginas_pdf': 0}}
    monkeypatch.setattr(execucao, 'renderizar', anotar)
    return feitos


def _tarefa(formatos):
    return tt.Tarefa('render', formatos, marcador=False)


def _nomes(job, fids):
    return [tar._formatos_do_briefing(job)[f] for f in fids]


def _sem_proibido(texto):
    for p in PROIBIDOS:
        assert p not in texto, (p, texto)


def _eventos(job):
    return [json.loads(x) for x in (job / 'log' / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]


# ------------------------------------------------------------------ a regra e a da entrega
def test_a_regra_do_render_e_a_da_entrega(sem_familia):
    job, fora, dentro = sem_familia
    b = tcg._do_da(mb.ler(job))
    for fid in fora:
        assert execucao.sem_familia_confirmada(job, fid) and portao.proposta_sem_confirmacao(job, fid), fid
        assert 'proposta_sem_confirmacao' in tcg._codigos(portao.conferir_familia(job, b, fid)), fid
    for fid in dentro:
        assert not execucao.sem_familia_confirmada(job, fid), fid
        assert 'proposta_sem_confirmacao' not in tcg._codigos(portao.conferir_familia(job, b, fid)), fid
    # a origem nunca e proposta de familia
    assert not execucao.sem_familia_confirmada(job, 'origem')


def test_o_render_pula_o_que_a_entrega_recusa_pela_familia_inclusive_o_formato_do_motor(job, modelo, pessoa,
                                                                                         monkeypatch):
    """Revisao do ponto (b): o render le tambem a familia do briefing, como a entrega (portao.conferir_familia). O
    arquivo de edicao sem edicao fica com a proposta do motor (caminho transform), e a familia dele de antes da
    0.19.4 nao esta confirmada: a entrega o recusa, e o render nao faz a arte dele."""
    import argparse

    from vapt import render as cli_render
    tcg._salvo(job, modelo)
    _de_antes_so(job, ['mesma'])
    d = tsv._deriv(job, 'mesma')
    assert d['caminho'] not in ('galeria', 'familia') and d['proposta']['confirmada'] is False
    assert not portao.proposta_sem_confirmacao(job, 'mesma')
    # a mesma regra: com a confirmacao do DA na janela, o render pula exatamente o que a entrega recusa pela familia
    b = tcg._do_da(mb.ler(job))
    for fid in IDS:
        recusa = bool(tcg._codigos(portao.conferir_familia(job, b, fid)))
        assert execucao.sem_familia_confirmada(job, fid) == recusa, fid
    assert execucao.sem_familia_confirmada(job, 'mesma')
    # a tela: o pedido so com ele nao faz nada e diz isso
    with pytest.raises(tar.ErroAtoRender) as e:
        tar.ato_de_render(job).preparar({'formatos': ['mesma']}, _tarefa(['mesma']))
    assert e.value.motivo == 'familia_sem_confirmacao'
    # o motor: o comando nao chega ao render
    chamou = []
    monkeypatch.setattr(cli_render, 'perguntar', lambda p: True)
    monkeypatch.setattr(execucao, 'renderizar', lambda *a, **k: chamou.append(k.get('formato')))
    r = cli_render._render(argparse.Namespace(job=str(job), formato='mesma'))
    assert r.situacao == 'bloqueado' and chamou == []
    assert r.o_que_fazer == '%s %s' % (tt.texto_sem_arte(['mesma']), tt.NADA_RENDERIZADO)


def test_job_de_antes_sem_derivar_manda_confirmar_a_familia(job, modelo):
    """O job gravado antes da 0.19.4, aberto sem o "vapt derivar": as derivacoes ainda levam a proposta confirmada,
    mas as familias do briefing nao valem mais. O pedido diz que os formatos ficam sem arte e manda confirmar a
    familia (e nao so salvar de novo)."""
    tcg._salvo(job, modelo)
    tcg._de_antes(job)
    assert not any(portao.proposta_sem_confirmacao(job, fid) for fid in IDS)
    assert all(execucao.sem_familia_confirmada(job, fid) for fid in IDS)
    with pytest.raises(tar.ErroAtoRender) as e:
        tar.ato_de_render(job).preparar({'formatos': IDS}, _tarefa(IDS))
    assert e.value.motivo == 'familia_sem_confirmacao'
    texto = tt.texto_do_motivo(e.value.motivo, e.value.resposta)
    assert texto == '%s %s' % (tt.texto_sem_arte(_nomes(job, IDS)), tt.NADA_RENDERIZADO)
    assert 'Confirme as famílias' in texto and 'Salvar e seguir' in texto
    _sem_proibido(texto)


def test_excecoes_da_entrega_o_modo_de_teste_e_o_briefing_sem_familias_renderizam(job, modelo):
    """A confirmacao do modo de teste (a do job sintetico) conta para a proposta: o render faz a arte, e so a entrega
    a recusa, pela origem gravada no briefing. O briefing de teste sem as familias da tela nao tem proposta."""
    nd.derivar(job)
    assert mb.ler(job).get('composicoes') is None
    assert not any(execucao.sem_familia_confirmada(job, fid) for fid in IDS)
    tcg._salvo(job, modelo)
    assert any(_proposta(job, fid)[0] for fid in IDS)
    assert not any(execucao.sem_familia_confirmada(job, fid) for fid in IDS)
    b = mb.ler(job)
    assert all('familia_sem_confirmacao' in tcg._codigos(portao.conferir_familia(job, b, fid)) for fid in IDS)


# ------------------------------------------------------------------ a tela: o pedido e o lote
def test_pedido_deixa_fora_a_familia_sem_confirmacao_e_diz_por_que(sem_familia):
    job, fora, dentro = sem_familia
    pedido = dentro + fora
    preparado = tar.ato_de_render(job).preparar({'formatos': pedido}, _tarefa(pedido))
    assert set(preparado['guardado']) == set(dentro)
    vista = preparado['vista']
    assert [f['id'] for f in vista['formatos']] == dentro
    assert vista['sem_familia'] == [{'id': f, 'nome': n} for f, n in zip(fora, _nomes(job, fora))]
    texto = preparado['texto']
    frase = tt.texto_sem_arte(_nomes(job, fora))
    assert frase in texto and 'sem arte' in frase and 'Confirme' in frase and 'render de novo' in frase
    assert all(n in frase for n in _nomes(job, fora)) and not any(n in frase for n in _nomes(job, dentro))
    _sem_proibido(texto)
    # o pedido nao grava nada no job
    assert not (job / 'render').exists()


def test_pedido_com_todos_fora_nao_faz_nada_e_diz_isso(sem_familia):
    job, fora, _dentro = sem_familia
    with pytest.raises(tar.ErroAtoRender) as e:
        tar.ato_de_render(job).preparar({'formatos': fora}, _tarefa(fora))
    assert e.value.motivo == 'familia_sem_confirmacao'
    assert e.value.resposta == {'formatos': [{'id': f, 'nome': n} for f, n in zip(fora, _nomes(job, fora))]}
    texto = tt.texto_do_motivo(e.value.motivo, e.value.resposta)
    assert texto == '%s %s' % (tt.texto_sem_arte(_nomes(job, fora)), tt.NADA_RENDERIZADO)
    _sem_proibido(texto)
    assert tt.TEXTOS_POR_MOTIVO['familia_sem_confirmacao'].endswith(tt.NADA_RENDERIZADO)
    assert not (job / 'render').exists()


def test_lote_renderiza_so_os_confirmados_e_gasta_o_selo_dos_outros(sem_familia, sessao, renders):
    job, fora, dentro = sem_familia
    pedido = dentro + fora
    ato = tar.ato_de_render(job)
    t = _tarefa(pedido)
    preparado = ato.preparar({'formatos': pedido}, t)['guardado']
    disparos = {f: humano.exigir_tela('render', sessao, confirmado=True, alvo=f) for f in pedido}
    resposta = ato.executar(disparos, {'formatos': pedido}, t, preparado)
    assert renders == dentro and resposta['feitos'] == dentro
    assert resposta['sem_familia'] == [{'id': f, 'nome': n} for f, n in zip(fora, _nomes(job, fora))]
    assert resposta['mudaram'] == [] and resposta['pararam'] == {}
    for f in pedido:
        with pytest.raises(humano.ErroHumano):
            humano.conferir(disparos[f], 'render', alvo=f)  # todos gastos, usados ou nao
    paradas = [e for e in _eventos(job) if e['evento'] == 'render_parou']
    assert [(e['formato'], e['motivo']) for e in paradas] == [(f, 'familia_sem_confirmacao') for f in fora]
    # o fim do lote na tela: o render terminou, e a frase diz os formatos sem arte e o que fazer
    t.situacao, t.resposta = 'feita', resposta
    v = t.vista()
    assert v['texto'] == '%s %s' % (tt.TEXTOS_POR_TAREFA['render']['feita'], tt.texto_sem_arte(_nomes(job, fora)))
    assert v['faltam'] == fora
    _sem_proibido(v['texto'])


def test_familia_que_cai_depois_do_pedido_tambem_fica_sem_arte(sem_familia, sessao, renders):
    """O preparo viu a familia confirmada; antes do Confirmar, a derivacao refeita saiu sem a confirmacao. O lote
    confere de novo e nao manda o formato ao render (o contrato nao muda: a confirmacao e carimbo)."""
    job, fora, dentro = sem_familia
    ato = tar.ato_de_render(job)
    alvo = next(f for f in dentro if _proposta(job, f) == (True, True))
    t = _tarefa(dentro)
    preparado = ato.preparar({'formatos': dentro}, t)['guardado']
    assert set(preparado) == set(dentro)
    arq = job / nd.PASTA / ('%s.json' % alvo)
    d = contratos.ler(arq, nd.ESQUEMA)
    d['proposta']['confirmada'] = False
    contratos.gravar(arq, d, nd.ESQUEMA)
    disparos = {f: humano.exigir_tela('render', sessao, confirmado=True, alvo=f) for f in dentro}
    resposta = ato.executar(disparos, {'formatos': dentro}, t, preparado)
    assert renders == [f for f in dentro if f != alvo]
    assert [x['id'] for x in resposta['sem_familia']] == [alvo]
    with pytest.raises(humano.ErroHumano):
        humano.conferir(disparos[alvo], 'render', alvo=alvo)


def test_lote_em_que_todos_caem_diz_que_nada_foi_renderizado(job, modelo, sessao, renders):
    """O preparo viu a familia confirmada; antes do Confirmar, ela deixou de estar. Nenhum formato vai ao render, e o
    fim do lote diz isso, como o pedido diria (e nao "O render terminou")."""
    tcg._salvo(job, modelo)
    ato = tar.ato_de_render(job)
    t = _tarefa(VERTICAIS)
    preparado = ato.preparar({'formatos': VERTICAIS}, t)['guardado']
    assert set(preparado) == set(VERTICAIS)
    _de_antes_so(job, VERTICAIS)
    disparos = {f: humano.exigir_tela('render', sessao, confirmado=True, alvo=f) for f in VERTICAIS}
    resposta = ato.executar(disparos, {'formatos': VERTICAIS}, t, preparado)
    assert renders == [] and resposta['feitos'] == []
    assert [x['id'] for x in resposta['sem_familia']] == VERTICAIS
    t.situacao, t.resposta = 'feita', resposta
    texto = t.vista()['texto']
    assert texto == '%s %s' % (tt.texto_sem_arte(_nomes(job, VERTICAIS)), tt.NADA_RENDERIZADO)
    assert tt.TEXTOS_POR_TAREFA['render']['feita'] not in texto
    _sem_proibido(texto)


def test_lote_que_para_por_outro_motivo_diz_tambem_os_sem_arte():
    t = _tarefa(['a', 'b'])
    t.situacao, t.motivo = 'parou', 'contrato_mudou'
    t.resposta = {'feitos': [], 'mudaram': ['b'], 'pararam': {}, 'tempos_s': {},
                  'sem_familia': [{'id': 'a', 'nome': '300x250'}]}
    texto = t.vista()['texto']
    # a frase vem antes: a pagina poe o nome dos formatos que mudaram no fim do texto
    assert texto == '%s %s' % (tt.texto_sem_arte(['300x250']), tt.TEXTOS_POR_MOTIVO['contrato_mudou'])
    # sem formato fora, o texto da tarefa fica como antes
    t.resposta = dict(t.resposta, sem_familia=[])
    assert t.vista()['texto'] == tt.TEXTOS_POR_MOTIVO['contrato_mudou']


def test_frase_no_singular_e_no_plural():
    um = tt.texto_sem_arte(['300x250'])
    dois = tt.texto_sem_arte(['300x250', '728x90'])
    assert um.startswith('O formato 300x250 fica sem arte') and 'família dele' in um
    assert dois.startswith('Os formatos 300x250 e 728x90 ficam sem arte') and 'famílias deles' in dois
    assert tt.texto_sem_arte([]) is None
    # o "Confirmar família" grava so o rascunho: a familia so chega a derivacao no "Salvar e seguir"
    for texto in (um, dois, tt.TEXTOS_POR_MOTIVO['familia_sem_confirmacao']):
        assert 'Salvar e seguir' in texto and texto.index('Confirme') < texto.index('Salvar e seguir'), texto
    for texto in (um, dois):
        _sem_proibido(texto)


# ------------------------------------------------------------------ o motor: a ultima trava e o comando
def test_render_recusa_a_familia_sem_confirmacao_antes_de_desenhar(sem_familia, sessao):
    job, fora, _dentro = sem_familia
    f = fora[0]
    d = humano.exigir_tela('render', sessao, confirmado=True, alvo=f)
    with pytest.raises(execucao.ErroRender) as e:
        execucao.renderizar(job, disparo=d, formato=f)
    assert e.value.motivo == execucao.MOTIVO_SEM_FAMILIA
    # nada de master, contrato ou render.json: so a parada, como toda parada depois do disparo (decisao 131)
    pasta = job / 'render' / f
    assert sorted(p.name for p in pasta.iterdir()) == ['parada.json']


def test_comando_de_render_diz_o_formato_sem_arte_sem_perguntar(sem_familia, pessoa, monkeypatch):
    import argparse

    from vapt import render as cli_render
    job, fora, _dentro = sem_familia
    perguntas = []
    monkeypatch.setattr(cli_render, 'perguntar', lambda p: perguntas.append(p) or True)
    r = cli_render._render(argparse.Namespace(job=str(job), formato=fora[0]))
    assert r.situacao == 'bloqueado' and r.codigo != 0 and perguntas == []
    frase = '%s %s' % (tt.texto_sem_arte([fora[0]]), tt.NADA_RENDERIZADO)
    assert r.o_que_fazer == frase and r.linhas_humanas == [frase]
    assert not (job / 'render').exists()


def test_comando_com_formato_fora_do_briefing_da_o_bloqueio_do_contrato(sem_familia, pessoa, monkeypatch):
    """Revisao do painel: o formato que nao esta no briefing nao tem familia. O comando nao diz que a familia dele
    nao esta confirmada; segue para montar_contrato, que da o bloqueio proprio (formato_sem_derivacao)."""
    import argparse

    from vapt import render as cli_render
    job, _fora, _dentro = sem_familia
    assert not execucao.sem_familia_confirmada(job, 'nao-existe')
    chamou = []
    monkeypatch.setattr(cli_render, 'perguntar', lambda p: True)
    monkeypatch.setattr(execucao, 'renderizar', lambda *a, **k: chamou.append(k.get('formato')))
    r = cli_render._render(argparse.Namespace(job=str(job), formato='nao-existe'))
    _contrato, bloqueios, _confirmar = execucao.montar_contrato(job, 'nao-existe')
    assert [b['codigo'] for b in bloqueios] == ['formato_sem_derivacao']
    assert r.situacao != 'ok' and chamou == []
    assert r.o_que_fazer == bloqueios[0]['descricao']
    assert tt.texto_sem_arte(['nao-existe']) not in r.o_que_fazer
