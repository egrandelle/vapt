# -*- coding: utf-8 -*-
"""O render nao faz arte de familia nao confirmada (03/12, decisao do Duda; fecha o ponto que ficou aberto na 0.19.4).

Antes, o render gerava o PNG de um formato cuja derivacao e proposta da galeria (ou copia da familia) sem confirmacao,
e so a entrega recusava. Agora o render pula esses formatos e diz numa frase, na tela e no retorno do motor, quais
ficam sem arte e por que, mandando confirmar a familia e pedir o render de novo. A condicao e a da entrega
(vapt.derivacao.confirmacao.proposta_sem_confirmacao, a mesma de conferir_familia), com as mesmas excecoes: a
confirmacao do modo de teste conta para a proposta, e a derivacao que nao e proposta (briefing sem as familias da
tela) renderiza. Com todos os formatos fora, o render nao faz nada e diz isso. Os formatos confirmados renderizam
como antes.

O job e o sintetico de test_tela_salvar. A familia sem confirmacao e a do job gravado antes da 0.19.4
(test_confirmacao_da_galeria._de_antes): a confirmacao sem a versao da galeria vale como nao confirmada, e o
"vapt derivar" grava a proposta sem ela. O render de verdade nao roda aqui (ele so e chamado, e anotado)."""
import json

import pytest

from apoio import confirmacao as aconf
from apoio import kv_hostil as ahos
from apoio import sem_confirmacao as asem
from vapt import contratos, humano
from vapt.briefing import modelo as mb
from vapt.derivacao import confirmacao as mconf
from vapt.derivacao import nucleo as nd
from vapt.entrega import portao
from vapt.render import execucao
from vapt.tela import ato_render as tar
from vapt.tela import tarefas as tt


@pytest.fixture
def job(job_hostil):
    return job_hostil


@pytest.fixture(scope='module')
def modelo(modelo_hostil):
    return modelo_hostil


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


def _eventos(job):
    return [json.loads(x) for x in (job / 'log' / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()]


# ------------------------------------------------------------------ a regra e a da entrega
def test_a_regra_do_render_e_a_da_entrega(sem_familia):
    job, fora, dentro = sem_familia
    b = aconf.do_da(mb.ler(job))
    for fid in fora:
        assert execucao.sem_familia_confirmada(job, fid) and mconf.proposta_sem_confirmacao(job, fid), fid
        assert 'proposta_sem_confirmacao' in aconf.codigos(portao.conferir_familia(job, b, fid)), fid
    for fid in dentro:
        assert not execucao.sem_familia_confirmada(job, fid), fid
        assert 'proposta_sem_confirmacao' not in aconf.codigos(portao.conferir_familia(job, b, fid)), fid
    # a origem nunca e proposta de familia
    assert not execucao.sem_familia_confirmada(job, 'origem')


def test_o_render_pula_o_que_a_entrega_recusa_pela_familia_inclusive_o_formato_do_motor(job, modelo, pessoa,
                                                                                         monkeypatch):
    """Revisao do ponto (b): o render le tambem a familia do briefing, como a entrega (portao.conferir_familia). O
    arquivo de edicao sem edicao fica com a proposta do motor (caminho transform), e a familia dele de antes da
    0.19.4 nao esta confirmada: a entrega o recusa, e o render nao faz a arte dele."""
    import argparse

    from vapt import render as cli_render
    aconf.salvo(job, modelo)
    asem.de_antes_so(job, ['mesma'])
    d = ahos.deriv(job, 'mesma')
    assert d['caminho'] not in ('galeria', 'familia') and d['proposta']['confirmada'] is False
    assert not mconf.proposta_sem_confirmacao(job, 'mesma')
    # a mesma regra: com a confirmacao do DA na janela, o render pula exatamente o que a entrega recusa pela familia
    b = aconf.do_da(mb.ler(job))
    for fid in asem.IDS:
        recusa = bool(aconf.codigos(portao.conferir_familia(job, b, fid)))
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
    aconf.salvo(job, modelo)
    aconf.de_antes(job)
    assert not any(mconf.proposta_sem_confirmacao(job, fid) for fid in asem.IDS)
    assert all(execucao.sem_familia_confirmada(job, fid) for fid in asem.IDS)
    with pytest.raises(tar.ErroAtoRender) as e:
        tar.ato_de_render(job).preparar({'formatos': asem.IDS}, _tarefa(asem.IDS))
    assert e.value.motivo == 'familia_sem_confirmacao'
    texto = tt.texto_do_motivo(e.value.motivo, e.value.resposta)
    assert texto == '%s %s' % (tt.texto_sem_arte(asem.nomes(job, asem.IDS)), tt.NADA_RENDERIZADO)
    assert 'Confirme as famílias' in texto and 'Salvar e seguir' in texto
    asem.sem_proibido(texto)


def test_excecoes_da_entrega_o_modo_de_teste_e_o_briefing_sem_familias_renderizam(job, modelo):
    """A confirmacao do modo de teste (a do job sintetico) conta para a proposta: o render faz a arte, e so a entrega
    a recusa, pela origem gravada no briefing. O briefing de teste sem as familias da tela nao tem proposta."""
    nd.derivar(job)
    assert mb.ler(job).get('composicoes') is None
    assert not any(execucao.sem_familia_confirmada(job, fid) for fid in asem.IDS)
    aconf.salvo(job, modelo)
    assert any(asem.proposta(job, fid)[0] for fid in asem.IDS)
    assert not any(execucao.sem_familia_confirmada(job, fid) for fid in asem.IDS)
    b = mb.ler(job)
    assert all('familia_sem_confirmacao' in aconf.codigos(portao.conferir_familia(job, b, fid)) for fid in asem.IDS)


# ------------------------------------------------------------------ a tela: o pedido e o lote
def test_pedido_deixa_fora_a_familia_sem_confirmacao_e_diz_por_que(sem_familia):
    job, fora, dentro = sem_familia
    pedido = dentro + fora
    preparado = tar.ato_de_render(job).preparar({'formatos': pedido}, _tarefa(pedido))
    assert set(preparado['guardado']) == set(dentro)
    vista = preparado['vista']
    assert [f['id'] for f in vista['formatos']] == dentro
    assert vista['sem_familia'] == [{'id': f, 'nome': n} for f, n in zip(fora, asem.nomes(job, fora))]
    texto = preparado['texto']
    frase = tt.texto_sem_arte(asem.nomes(job, fora))
    assert frase in texto and 'sem arte' in frase and 'Confirme' in frase and 'render de novo' in frase
    assert all(n in frase for n in asem.nomes(job, fora)) and not any(n in frase for n in asem.nomes(job, dentro))
    asem.sem_proibido(texto)
    # o pedido nao grava nada no job
    assert not (job / 'render').exists()


def test_pedido_com_todos_fora_nao_faz_nada_e_diz_isso(sem_familia):
    job, fora, _dentro = sem_familia
    with pytest.raises(tar.ErroAtoRender) as e:
        tar.ato_de_render(job).preparar({'formatos': fora}, _tarefa(fora))
    assert e.value.motivo == 'familia_sem_confirmacao'
    assert e.value.resposta == {'formatos': [{'id': f, 'nome': n} for f, n in zip(fora, asem.nomes(job, fora))]}
    texto = tt.texto_do_motivo(e.value.motivo, e.value.resposta)
    assert texto == '%s %s' % (tt.texto_sem_arte(asem.nomes(job, fora)), tt.NADA_RENDERIZADO)
    asem.sem_proibido(texto)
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
    assert resposta['sem_familia'] == [{'id': f, 'nome': n} for f, n in zip(fora, asem.nomes(job, fora))]
    assert resposta['mudaram'] == [] and resposta['pararam'] == {}
    for f in pedido:
        with pytest.raises(humano.ErroHumano):
            humano.conferir(disparos[f], 'render', alvo=f)  # todos gastos, usados ou nao
    paradas = [e for e in _eventos(job) if e['evento'] == 'render_parou']
    assert [(e['formato'], e['motivo']) for e in paradas] == [(f, 'familia_sem_confirmacao') for f in fora]
    # o fim do lote na tela: o render terminou, e a frase diz os formatos sem arte e o que fazer
    t.situacao, t.resposta = 'feita', resposta
    v = t.vista()
    assert v['texto'] == '%s %s' % (tt.TEXTOS_POR_TAREFA['render']['feita'], tt.texto_sem_arte(asem.nomes(job, fora)))
    assert v['faltam'] == fora
    asem.sem_proibido(v['texto'])


def test_familia_que_cai_depois_do_pedido_tambem_fica_sem_arte(sem_familia, sessao, renders):
    """O preparo viu a familia confirmada; antes do Confirmar, a derivacao refeita saiu sem a confirmacao. O lote
    confere de novo e nao manda o formato ao render (o contrato nao muda: a confirmacao e carimbo)."""
    job, fora, dentro = sem_familia
    ato = tar.ato_de_render(job)
    alvo = next(f for f in dentro if asem.proposta(job, f) == (True, True))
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
    aconf.salvo(job, modelo)
    ato = tar.ato_de_render(job)
    t = _tarefa(asem.VERTICAIS)
    preparado = ato.preparar({'formatos': asem.VERTICAIS}, t)['guardado']
    assert set(preparado) == set(asem.VERTICAIS)
    asem.de_antes_so(job, asem.VERTICAIS)
    disparos = {f: humano.exigir_tela('render', sessao, confirmado=True, alvo=f) for f in asem.VERTICAIS}
    resposta = ato.executar(disparos, {'formatos': asem.VERTICAIS}, t, preparado)
    assert renders == [] and resposta['feitos'] == []
    assert [x['id'] for x in resposta['sem_familia']] == asem.VERTICAIS
    t.situacao, t.resposta = 'feita', resposta
    texto = t.vista()['texto']
    assert texto == '%s %s' % (tt.texto_sem_arte(asem.nomes(job, asem.VERTICAIS)), tt.NADA_RENDERIZADO)
    assert tt.TEXTOS_POR_TAREFA['render']['feita'] not in texto
    asem.sem_proibido(texto)


def test_lote_que_para_por_outro_motivo_diz_tambem_os_sem_arte():
    t = _tarefa(['a', 'b'])
    t.situacao, t.motivo = 'parou', 'contrato_mudou'
    t.resposta = {'feitos': [], 'mudaram': ['b'], 'pararam': {}, 'tempos_s': {}, 'nomes': {'b': '728x90'},
                  'sem_familia': [{'id': 'a', 'nome': '300x250'}]}
    texto = t.vista()['texto']
    # 0.37.0 (n 247): a frase do formato que mudou ja traz o nome dele. 0.38.0 (n 248 (5)): com formato sem arte, os
    # fatos vem primeiro (quem mudou, quem ficou sem arte, o resultado) e um pedido so, no fim
    mudou = 'O formato 728x90 mudou depois da sua confirmação e ficou sem render. Peça o render de novo.'
    assert tt.texto_do_motivo('contrato_mudou', t.resposta) == mudou
    assert texto == ('O formato 728x90 mudou depois da sua confirmação e ficou sem render. O formato 300x250 fica sem '
                     'arte porque a família dele não está confirmada. Nada foi renderizado. Confirme a família, clique '
                     'em Salvar e seguir e peça o render de novo.')
    # sem formato fora, o texto da tarefa fica como antes
    t.resposta = dict(t.resposta, sem_familia=[])
    assert t.vista()['texto'] == mudou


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
        asem.sem_proibido(texto)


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
