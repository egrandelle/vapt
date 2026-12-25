# -*- coding: utf-8 -*-
"""M7a, fatia 5: "Salvar e seguir" e o lado do motor (decisoes-v1.md, 159, 164, 166, 167, 169, 170 e 171).

Criterios de pronto cobertos aqui:
  - com todas as familias confirmadas na janela, "Salvar e seguir" (ato da janela, com a confirmacao na propria
    janela) grava briefing/briefing-confirmado.json com a origem e o meio do Disparo (da e tela; no modo de teste,
    fixture_de_teste e medicao), guarda a versao anterior em briefing/historico/ e roda a derivacao;
  - derivacao/<formato>.json reflete a versao da galeria escolhida e as edicoes do DA por familia, com a origem da
    geometria de cada elemento (da, regra, transformacao, galeria); o elemento apagado sai e fica registrado com a
    origem do DA, sem reprovar o inventario; derivacao/devolucoes.json deixa de listar o formato de familia
    confirmada;
  - a derivacao gravada e a previa da tela dao as mesmas caixas, e a derivacao refeita da o mesmo arquivo (o render
    confere isso);
  - grava, fecha, reabre e rele 100% igual (criterio 1), no modo de teste, em job sintetico;
  - nenhum campo com valor inicial: sem o passo 2 ou com familia sem confirmacao, nada e gravado;
    o que vai ao briefing e o que o DA escolheu no rascunho;
  - o entregar recusa formato de familia sem confirmacao e proposta sem confirmacao;
  - o "briefing confirmar" do terminal (so para teste) e a tela usam o mesmo gravador;
  - o render desenha o texto editado (M7b, A7), nunca o texto velho calado;
  - a tela: "Salvar e seguir" so com todas as familias confirmadas, o dialogo sem opcao marcada e o proximo passo
    dito em portugues;
  - o job antigo com os campos do modo de dados abre e salva (decisao 229): nada pede o modo, e o briefing novo sai
    sem ele.
Tudo sintetico: o PSD de test_tela_palco e a fonte de autoteste do motor."""
import json
import re
import sys

import pytest

from apoio import leitura as alei
from apoio import confirmacao as aconf
from apoio import kv_hostil as ahos
from apoio import pagina as apag
from apoio import sugestao_importar as asim
from apoio import servidor as asrv
from apoio import derivacao as ap
from apoio import job as ajob
from apoio import jobs_da_tela as ajt
from apoio import lido as alid
from apoio import moldura as amol
from apoio import partida as apar
from apoio import previa as apre
from apoio import disparo as adis
from vapt import arquivos, contratos, humano
from vapt.briefing import modelo as mb
from vapt.tela import salvar as bs
from vapt.derivacao import nucleo as nd
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts
from sinteticos import kv_relato as kr


@pytest.fixture(scope='module')
def modelo(modelo_hostil):
    return modelo_hostil


@pytest.fixture
def job(job_hostil):
    return job_hostil


# ------------------------------------------------------------------ nenhum valor inicial e o que falta
def test_sem_familia_confirmada_nada_e_gravado(job, modelo):
    from vapt.briefing import historico as bh
    conteudo = te.montar(job)
    antes = (job / mb.ARQUIVO).read_bytes()
    # o importar --teste do modelo ja abriu o indice do historico (M7b, A4), sem versao anterior guardada
    indice = (job / bh.ARQUIVO).read_bytes()
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo, confirmar=False)
        assert {p['codigo'] for p in bs.pendencias(job, conteudo)} == {'familia_sem_confirmacao'}
        assert asrv.salvar(s, biscoito, job)[0] == 403
    finally:
        s.parar()
    assert (job / mb.ARQUIVO).read_bytes() == antes
    assert [p.name for p in (job / mb.PASTA_HISTORICO).iterdir()] == ['indice.json']
    assert (job / bh.ARQUIVO).read_bytes() == indice


def test_sem_o_passo_2_nada_e_gravado(job, modelo):
    conteudo = te.montar(job)
    antes = (job / mb.ARQUIVO).read_bytes()
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo, passo_2=False)
        codigos = {p['codigo'] for p in bs.pendencias(job, conteudo)}
        assert 'briefing_com_problema' in codigos and 'modo_dados_sem_escolha' not in codigos
        assert 'familia_sem_confirmacao' not in codigos
        assert asrv.salvar(s, biscoito, job)[0] == 403
    finally:
        s.parar()
    assert (job / mb.ARQUIVO).read_bytes() == antes


def test_confirmar_e_salvar_valem_so_para_o_que_a_janela_mostra(job, modelo):
    # revisao do M7a: o ato leva o que a janela mostra; o rascunho que muda antes do Confirmar nao ganha o clique do DA
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo, confirmar=False)
        gv = alei.familia_de(conteudo, 'v1')
        f = escolhas[gv]
        assert f['edicoes']
        # a janela mostra outras edicoes, ou nao diz quais: recusado antes do dialogo
        assert asrv.ato(s, biscoito, 'familia', {'familia': gv, 'versao': f['versao'], 'edicoes': []})[0] == 403
        assert asrv.ato(s, biscoito, 'familia', {'familia': gv, 'versao': f['versao']})[0] == 403
        # o rascunho muda entre o pedido e o Confirmar: a familia nao fica confirmada
        codigo, p = asrv.pedir_ato(s, biscoito, nome='familia',
                                   dados={'familia': gv, 'versao': f['versao'], 'edicoes': f['edicoes']})
        assert codigo == 200
        mexe = dict(escolhas, **{gv: dict(f, edicoes=f['edicoes'][:1])})
        assert asrv.gravar_rascunho(s, biscoito, mexe, ahos.passo_2_do_da(modelo['funcoes'])) == 200
        c2 = asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                           cookie=biscoito)[0]
        assert c2 == 403
        assert tr.ler(job, s.laudo_sha256)[0]['familias'][gv]['confirmada'] is False
        # Salvar e seguir: so com a vista da janela igual ao rascunho gravado
        for gid, g in mexe.items():
            assert asrv.ato(s, biscoito, 'familia',
                            {'familia': gid, 'versao': g['versao'], 'edicoes': g['edicoes']})[1] == 200
        vista = asrv.vista(job)
        outra = dict(vista, familias=dict(vista['familias'], **{gv: dict(vista['familias'][gv], edicoes=[])}))
        assert asrv.ato(s, biscoito, 'salvar', {'rascunho': outra})[0] == 403
        assert asrv.ato(s, biscoito, 'salvar', {'rascunho': dict(vista, funcoes={})})[0] == 403
        assert asrv.ato(s, biscoito, 'salvar', {})[0] == 403
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()


def test_mudar_o_passo_2_tira_a_confirmacao_das_familias(job, modelo):
    # revisao do M7a: as funcoes, as regras e as ancoras mudam o layout de todas as familias
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        confirmadas = {g: dict(f, confirmada=True) for g, f in escolhas.items()}
        assert asrv.gravar_rascunho(s, biscoito, confirmadas, ahos.passo_2_do_da(modelo['funcoes'])) == 200
        assert all(f['confirmada'] for f in tr.ler(job, s.laudo_sha256)[0]['familias'].values())
        p2 = ahos.passo_2_do_da(modelo['funcoes'])
        p2['design']['titulo'] = dict(p2['design']['titulo'], x='direita')
        assert asrv.gravar_rascunho(s, biscoito, confirmadas, p2) == 200
        lido = tr.ler(job, s.laudo_sha256)[0]['familias']
        assert not any(f['confirmada'] or 'confirmacao' in f for f in lido.values())
    finally:
        s.parar()


def test_confirmacao_vale_so_para_os_formatos_da_familia_confirmada(job, modelo):
    # revisao do M7a: o id da familia e uma posicao; a confirmacao guarda os formatos e nao passa para outro conjunto
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert bs.pendencias(job, conteudo) == []
        gv = alei.familia_de(conteudo, 'v1')
        outro = dict(conteudo, familias=dict(conteudo['familias'], **{
            gv: dict(conteudo['familias'][gv], formatos=conteudo['familias'][gv]['formatos'][:-1])}))
        assert {'codigo': 'familia_sem_confirmacao', 'familia': gv} in bs.pendencias(job, outro)
        assert gv not in te.familias_confirmadas(job, {g: f['formatos'] for g, f in outro['familias'].items()})
        assert gv in te.familias_confirmadas(job, {g: f['formatos'] for g, f in conteudo['familias'].items()})
    finally:
        s.parar()


def test_texto_com_caractere_que_a_fonte_nao_tem_impede_salvar(job, modelo):
    # revisao do M7a: "Salvar e seguir" recusa o texto editado com caractere que falta na fonte do job
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    base = conteudo['editar']({'familia': gv, 'versao': None, 'edicoes': []})
    apoio = next(e['id'] for e in base['membros'][0]['palco']['elementos'] if e['funcao'] == 'texto_de_apoio')
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo, confirmar=False)
        escolhas[gv]['edicoes'] = [{'elemento': apoio, 'acao': 'texto', 'texto': 'AÇÃO'}]
        assert asrv.gravar_rascunho(s, biscoito, escolhas, ahos.passo_2_do_da(modelo['funcoes'])) == 200
        for gid, f in escolhas.items():
            assert asrv.ato(s, biscoito, 'familia',
                            {'familia': gid, 'versao': f['versao'], 'edicoes': f['edicoes']})[1] == 200, gid
        assert {'codigo': 'texto_sem_caractere', 'familia': gv} in bs.pendencias(job, conteudo)
        assert asrv.salvar(s, biscoito, job)[0] == 403
    finally:
        s.parar()


# ------------------------------------------------------------------ salvar, derivar, fechar, reabrir
def test_salvar_e_seguir_grava_deriva_e_rele_igual(job, modelo):
    conteudo = te.montar(job)
    anterior_sha = arquivos.sha256_arquivo(job / mb.ARQUIVO)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert bs.pendencias(job, conteudo) == []
        codigo, c2, p = asrv.salvar(s, biscoito, job)
        assert codigo == 200 and c2 == 200
        assert p['sim'] == 'Confirmar' and 'famílias' in p['texto'] and '—' not in p['texto'] and '–' not in p['texto']
        # o estado da tela diz que o briefing esta salvo, para a pagina dizer o proximo passo
        _c, _cab, corpo = asrv.pedir(s, '/api/estado', cookie=biscoito)[:3]
        assert json.loads(corpo)['briefing']['salvo'] is True
    finally:
        s.parar()
    b = mb.ler(job)
    assert b['cabecalho']['origem'] == mb.ORIGEM_FIXTURE and b['cabecalho']['meio'] == humano.MEIO_MEDICAO
    # a versao anterior fica no historico
    assert (job / mb.PASTA_HISTORICO / ('%s.json' % anterior_sha)).is_file()
    # e a gravacao entra no indice encadeado (M7b, A4), depois da do importar --teste
    from vapt.briefing import historico as bh
    entradas = bh.ler(job)['entradas']
    assert [(x['seq'], x['meio']) for x in entradas] == [(1, 'importar_teste'), (2, humano.MEIO_MEDICAO)]
    assert entradas[1]['sha_anterior'] == anterior_sha == entradas[0]['sha_novo']
    assert entradas[1]['sha_novo'] == arquivos.sha256_arquivo(job / mb.ARQUIVO)
    assert bh.conferir(job) == []
    # o que vai ao briefing e o que o DA escolheu: funcoes, regras, ancoras e as familias do rascunho
    assert {x['layer_id']: x['funcao']['valor'] for x in b['funcoes']} == modelo['funcoes']
    assert {x['funcao']: x['regra']['valor'] for x in b['regras_escala']} == {f: v[0] for f, v in ahos.USADAS.items()}
    assert {x['funcao']: (x['x']['valor'], x['y']['valor']) for x in b['ancoras']} == \
        {f: (v[1], v[2]) for f, v in ahos.USADAS.items()}
    assert 'modo_dados' not in b
    comp = {c['familia']: c for c in b['composicoes']}
    assert set(comp) == set(conteudo['familias'])
    for gid, f in escolhas.items():
        assert comp[gid]['versao'] == f['versao'] and comp[gid]['edicoes'] == f['edicoes']
        assert comp[gid]['confirmada'] is True and comp[gid]['formatos'] == conteudo['familias'][gid]['formatos']
        assert comp[gid]['confirmacao']['origem'] == mb.ORIGEM_FIXTURE
    # a derivacao reflete a versao e as edicoes; a devolucao some
    gv = alei.familia_de(conteudo, 'v1')
    titulo, logo = alei.titulo(conteudo, gv), ahos.logo(conteudo, gv)
    previa = conteudo['editar']({'familia': gv, 'versao': escolhas[gv]['versao'], 'edicoes': escolhas[gv]['edicoes']})
    pv = {m['formato']: {e['id']: e['caixa'] for e in m['palco']['elementos']} for m in previa['membros']}
    for fid, _w, _h in ahos.VERTICAIS:
        d = ahos.deriv(job, fid)
        # decisao 199: o arquivo de edicao (o v3, o maior) sai da versao da galeria com as edicoes; os outros copiam o
        # layout aprovado nele, com o caminho e a origem 'familia'
        caminho = 'galeria' if fid == ahos.REF_VERTICAL else 'familia'
        assert d['situacao'] == 'derivado' and d['caminho'] == caminho, (fid, d['devolucao'])
        assert d['proposta']['versao'] == escolhas[gv]['versao'] and d['proposta']['confirmada'] is True
        ids = {e['id'] for e in d['elementos']}
        assert logo not in ids
        assert [(a['elemento'], a['origem']) for a in d['apagados_pelo_da']] == [(logo, mb.ORIGEM_FIXTURE)]
        origem = {e['id']: e['origem_geometria'] for e in d['elementos']}
        if fid == ahos.REF_VERTICAL:
            assert origem[titulo] == 'da'
            assert set(origem.values()) <= {'da', 'galeria'} and 'galeria' in origem.values()
        else:
            assert set(origem.values()) == {'familia'}
        assert all(e['regra_aplicada']['caminho'] == caminho for e in d['elementos'])
        # a previa da tela e a derivacao gravada dao as mesmas caixas
        for e in d['elementos']:
            assert e['caixa'] == pytest.approx(pv[fid][e['id']], abs=0.01), (fid, e['id'])
    mesma = ahos.deriv(job, 'mesma')
    assert mesma['caminho'] == 'transform' and {e['origem_geometria'] for e in mesma['elementos']} == {'transformacao'}
    dev = arquivos.ler_json(job / nd.ARQUIVO_DEVOLUCOES)
    assert not {x['formato'] for x in dev['devolucoes']} & {'v1', 'v2', 'v3', 'quadrado'}
    assert dev['inventario']['iguais_entre_formatos'] is True
    # a derivacao refeita com os arquivos de agora da o mesmo arquivo (o render confere assim)
    ctx = nd.preparar(job)
    from vapt.derivacao import formatos as mf
    specs, arq = mf.specs_do_job(job)
    for fid, _w, _h in ahos.VERTICAIS:
        de_novo = nd.derivar_em_memoria(ctx, specs=specs, arquivo_specs=arq, params=mf.parametros(job, ctx['briefing']),
                                        so=[fid])['formatos'][fid]
        sem = lambda x: {k: v for k, v in json.loads(json.dumps(x)).items() if k not in ('gerado_em',)}  # noqa: E731
        assert sem(de_novo) == sem(ahos.deriv(job, fid))
    # fechar e reabrir: o rascunho, as familias e a previa voltam iguais
    rascunho_antes = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
    de_novo = te.montar(job)
    assert de_novo['familias'] == conteudo['familias']
    lido, outro = tr.ler(job, tr.laudo_sha256(job))
    assert outro is False and lido == rascunho_antes
    previa2 = de_novo['editar']({'familia': gv, 'versao': escolhas[gv]['versao'], 'edicoes': escolhas[gv]['edicoes']})
    assert [m['palco'] for m in previa2['membros']] == [m['palco'] for m in previa['membros']]
    assert de_novo['estado']['briefing']['salvo'] is True
    assert {c['familia']: (c['versao'], c['edicoes']) for c in mb.ler(job)['composicoes']} == \
        {g: (f['versao'], f['edicoes']) for g, f in lido['familias'].items()}


def test_editar_depois_de_salvar_tira_o_salvo_da_tela(job, modelo):
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
        gv = alei.familia_de(conteudo, 'v1')
        mexe = dict(escolhas, **{gv: dict(escolhas[gv], edicoes=escolhas[gv]['edicoes'][:1])})
        assert asrv.gravar_rascunho(s, biscoito, mexe, ahos.passo_2_do_da(modelo['funcoes'])) == 200
    finally:
        s.parar()
    assert te.montar(job)['estado']['briefing']['salvo'] is False


# ------------------------------------------------------------------ quebra de linha da familia (M7b, C1)


def _quebra_do_apoio(modelo, inseridas=(3,), origem='da', aprovada=True):
    el, lid = ahos.apoio(modelo)
    return {'elemento': el, 'layer_id': lid, 'manter': [], 'inseridas': list(inseridas), 'origem': origem,
            'aprovada': aprovada}


def test_quebra_da_familia_vai_do_rascunho_ao_briefing_e_rele_igual(job, modelo):
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.escolhas_do_da(conteudo)
        escolhas[gv]['quebras'] = [_quebra_do_apoio(modelo)]
        assert asrv.gravar_rascunho(s, biscoito, escolhas, ahos.passo_2_do_da(modelo['funcoes'])) == 200
        asrv.confirmar_todas(s, biscoito, escolhas)
        assert bs.pendencias(job, conteudo) == []
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    _el, lid = ahos.apoio(modelo)
    b = mb.ler(job)
    da_familia = [q for q in b['quebras_por_familia'] if q.get('familia') is not None]
    assert da_familia == [{'layer_id': lid, 'familia': gv, 'formatos': conteudo['familias'][gv]['formatos'],
                           'quebras': {'valor': [], 'situacao': 'confirmado',
                                       'origem': {'tipo': mb.ORIGEM_FIXTURE, 'ref': bs.REF_RASCUNHO}},
                           'inseridas': [3], 'origem': 'da', 'aprovada': True}]
    assert mb.conferir(contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1'), b) == []
    # fechar e reabrir: o briefing e o rascunho releem iguais, e a tela diz que esta salvo
    assert mb.ler(job) == b
    lido, outro = tr.ler(job, tr.laudo_sha256(job))
    assert outro is False and lido['familias'][gv]['quebras'] == [_quebra_do_apoio(modelo)]
    assert te.montar(job)['estado']['briefing']['salvo'] is True


def test_rascunho_recusa_quebra_fora_de_espaco_do_texto_de_agora(job, modelo):
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    el, _lid = ahos.apoio(modelo)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.escolhas_do_da(conteudo)
        p2 = ahos.passo_2_do_da(modelo['funcoes'])
        for pos in (1, 6, 40):
            escolhas[gv]['quebras'] = [_quebra_do_apoio(modelo, inseridas=(pos,))]
            assert asrv.gravar_rascunho(s, biscoito, escolhas, p2) == 403, pos
        assert not (job / tr.ARQUIVO).exists()
        # no texto editado na familia, o espaco que vale e o dele (decisoes-v1.md, 171)
        escolhas[gv]['edicoes'] = escolhas[gv]['edicoes'] + [{'elemento': el, 'acao': 'texto', 'texto': 'AH VOX'}]
        escolhas[gv]['quebras'] = [_quebra_do_apoio(modelo, inseridas=(3,))]
        assert asrv.gravar_rascunho(s, biscoito, escolhas, p2) == 403
        escolhas[gv]['quebras'] = [_quebra_do_apoio(modelo, inseridas=(2,))]
        assert asrv.gravar_rascunho(s, biscoito, escolhas, p2) == 200
        # a quebra do DA vale aprovada pelo proprio ato; a proposta pelo motor espera a aprovacao
        escolhas[gv]['quebras'] = [_quebra_do_apoio(modelo, inseridas=(2,), aprovada=False)]
        assert asrv.gravar_rascunho(s, biscoito, escolhas, p2) == 403
        escolhas[gv]['quebras'] = [_quebra_do_apoio(modelo, inseridas=(2,), origem='proposta', aprovada=False)]
        assert asrv.gravar_rascunho(s, biscoito, escolhas, p2) == 200
    finally:
        s.parar()


def test_mudar_a_quebra_pede_confirmar_a_familia_de_novo(job, modelo):
    # a quebra mudada e edicao da familia (decisoes-v1.md, 167 e 171): a confirmacao velha nao vale para ela
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
        p2 = ahos.passo_2_do_da(modelo['funcoes'])
        confirmadas = {g: dict(f, confirmada=True) for g, f in escolhas.items()}
        com_quebra = dict(confirmadas, **{gv: dict(confirmadas[gv], quebras=[_quebra_do_apoio(modelo)])})
        # a pagina nunca confirma: a familia com a quebra nova e confirmada falsa
        assert asrv.gravar_rascunho(s, biscoito, com_quebra, p2) == 403
        com_quebra[gv]['confirmada'] = False
        assert asrv.gravar_rascunho(s, biscoito, com_quebra, p2) == 200
        assert tr.ler(job, s.laudo_sha256)[0]['familias'][gv]['confirmada'] is False
        assert te.montar(job)['estado']['briefing']['salvo'] is False
        # confirmada de novo com a quebra, a tela so diz salvo depois de "Salvar e seguir"
        f = escolhas[gv]
        # o pedido sem a quebra que o rascunho tem (a janela que nao a mostra) e recusado (revisao do C)
        assert asrv.ato(s, biscoito, 'familia', {'familia': gv, 'versao': f['versao'], 'edicoes': f['edicoes']})[0] \
            != 200
        assert asrv.ato(s, biscoito, 'familia', {'familia': gv, 'versao': f['versao'], 'edicoes': f['edicoes'],
                                             'quebras': com_quebra[gv]['quebras']})[1] == 200
        assert te.montar(job)['estado']['briefing']['salvo'] is False
        assert asrv.salvar(s, biscoito, job)[1] == 200
        assert te.montar(job)['estado']['briefing']['salvo'] is True
    finally:
        s.parar()


# ------------------------------------------------------------------ salvar seletivo (M7b, A6)


def _eventos(job, nome):
    linhas = (job / 'log' / 'eventos.jsonl').read_text(encoding='utf-8').splitlines()
    return [x for x in map(json.loads, linhas) if x['evento'] == nome]


def test_primeiro_salvar_marca_todos_os_formatos_como_afetados(job, modelo):
    from vapt.briefing import historico as bh
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    todos = sorted(fid for fid, _w, _h in ahos.FORMATOS)
    ultima = bh.ler(job)['entradas'][-1]
    assert ultima['formatos_afetados'] == todos
    assert _eventos(job, 'briefing_confirmado')[-1]['afetados'] == todos
    mud = contratos.ler(job / bs.PASTA_MUDANCAS / ('%d.json' % ultima['seq']), bs.ESQUEMA_MUDANCAS)
    assert mud['seq'] == ultima['seq'] and sorted(mud['formatos']) == todos
    # sem derivacao gravada antes, cada formato entra no job
    assert all([i['tipo'] for i in itens] == ['formato_novo'] for itens in mud['formatos'].values())


def test_salvar_de_novo_sem_mudanca_nao_regrava_nenhum_formato(job, modelo):
    from vapt.briefing import historico as bh
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
        antes = ahos.shas_da_derivacao(job)
        dev = (job / nd.ARQUIVO_DEVOLUCOES).read_bytes()
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    assert ahos.shas_da_derivacao(job) == antes
    ultima = bh.ler(job)['entradas'][-1]
    assert ultima['formatos_afetados'] == [] and ultima['seq'] == 3
    assert _eventos(job, 'briefing_confirmado')[-1]['afetados'] == []
    mud = contratos.ler(job / bs.PASTA_MUDANCAS / '3.json', bs.ESQUEMA_MUDANCAS)
    assert mud['formatos'] == {}
    # o inventario e as devolucoes saem dos guardados, iguais
    assert json.loads(dev)['devolucoes'] == arquivos.ler_json(job / nd.ARQUIVO_DEVOLUCOES)['devolucoes']
    assert bh.conferir(job) == []


def test_mudar_a_ancora_regrava_so_os_afetados_e_a_outra_familia_fica_intacta(job, modelo):
    # decisoes-v1.md, 175: a mudanca do passo 2 tira a confirmacao de todas as familias, e o DA confirma de novo
    # formatos que nao queria rever; o salvar seletivo regrava so os formatos cuja impressao mudou, e os da familia
    # vertical (o logo apagado pelo DA) ficam com o mesmo arquivo
    from vapt.briefing import historico as bh
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
        antes = ahos.shas_da_derivacao(job)
        derivs = {fid: ahos.deriv(job, fid) for fid, _w, _h in ahos.FORMATOS}
        p2 = ahos.passo_2_do_da(modelo['funcoes'])
        p2['design']['logo_principal'] = dict(p2['design']['logo_principal'], x='esquerda')
        assert asrv.gravar_rascunho(s, biscoito, escolhas, p2) == 200
        # a familia pede confirmacao de novo, tambem a vertical, onde o logo foi apagado
        assert {p['codigo'] for p in bs.pendencias(job, conteudo)} == {'familia_sem_confirmacao'}
        assert {p['familia'] for p in bs.pendencias(job, conteudo)} == set(conteudo['familias'])
        asrv.confirmar_todas(s, biscoito, escolhas)
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    depois = ahos.shas_da_derivacao(job)
    mudaram = sorted(fid for fid in antes if antes[fid] != depois[fid])
    ultima = bh.ler(job)['entradas'][-1]
    assert ultima['formatos_afetados'] == mudaram
    assert _eventos(job, 'briefing_confirmado')[-1]['afetados'] == mudaram
    verticais = sorted(fid for fid, _w, _h in ahos.VERTICAIS)
    assert mudaram == ['mesma', 'quadrado']
    assert set(conteudo['familias'][gv]['formatos']) == set(verticais)
    # os que nao mudaram tem a mesma impressao com o briefing novo; os afetados, outra
    for fid, d in derivs.items():
        assert (nd.impressao_de_agora(job, d) == d['impressao_formato']) is (fid not in mudaram), fid
    # a diferenca do A5 de cada afetado, nenhuma dos outros
    mud = contratos.ler(job / bs.PASTA_MUDANCAS / ('%d.json' % ultima['seq']), bs.ESQUEMA_MUDANCAS)
    assert sorted(mud['formatos']) == mudaram
    assert all(mud['formatos'][fid] for fid in mudaram)
    assert [i['frase'] for i in mud['formatos']['mesma'] if i['tipo'] == 'ancora'] == \
        ['A âncora do logo principal mudou: antes direita e base, agora esquerda e base.']
    assert (mud['sha_anterior'], mud['sha_novo']) == (ultima['sha_anterior'], ultima['sha_novo'])
    assert bh.conferir(job) == []
    # a derivacao gravada e a de agora: o render (a trava do derivado) aceita os dois lados
    from vapt.render import derivado
    for fid, _w, _h in ahos.FORMATOS:
        d = ahos.deriv(job, fid)
        assert nd.impressao_de_agora(job, d) == d['impressao_formato'], fid
        assert derivado.montar(job, fid)[1] == [], fid
    dev = arquivos.ler_json(job / nd.ARQUIVO_DEVOLUCOES)
    assert dev['inventario']['formatos'] == len(ahos.FORMATOS) and dev['inventario']['iguais_entre_formatos'] is True


def test_confirmar_a_familia_de_novo_e_salvar_deixa_o_render_seguir(job, modelo):
    # a confirmacao nova (outro carimbo, mesma versao e mesmas edicoes) nao regrava o formato, e a trava do derivado,
    # que refaz a derivacao com o briefing de agora, aceita o arquivo guardado
    from vapt.briefing import historico as bh
    from vapt.render import derivado
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
        assert derivado.montar(job, 'v1')[1] == []
        antes = ahos.shas_da_derivacao(job)
        gv = alei.familia_de(conteudo, 'v1')
        assert asrv.ato(s, biscoito, 'familia', {'familia': gv, 'versao': escolhas[gv]['versao'],
                                              'edicoes': escolhas[gv]['edicoes']})[1] == 200
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    assert ahos.shas_da_derivacao(job) == antes
    assert bh.ler(job)['entradas'][-1]['formatos_afetados'] == []
    for fid, _w, _h in ahos.FORMATOS:
        assert derivado.montar(job, fid)[1] == [], fid


def test_sem_a_derivacao_em_memoria_tudo_e_refeito_como_antes(job, modelo, monkeypatch):
    # a derivacao em memoria que nao roda nao impede salvar: afetados fica None no indice e no evento, nenhuma
    # diferenca e gravada, e a derivacao gravada refaz todo formato
    from vapt.briefing import historico as bh
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
        antes = ahos.shas_da_derivacao(job)
        preparar = nd.preparar

        def falha(pasta, partida=False, briefing=None):
            if briefing is not None:
                raise nd.ErroDerivacao('falha de teste', 'fases_desatualizadas')
            return preparar(pasta, partida=partida)
        monkeypatch.setattr(nd, 'preparar', falha)
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    ultima = bh.ler(job)['entradas'][-1]
    assert ultima['seq'] == 3 and ultima['formatos_afetados'] is None
    assert 'afetados' not in _eventos(job, 'briefing_confirmado')[-1]
    assert not (job / bs.PASTA_MUDANCAS / '3.json').exists()
    depois = ahos.shas_da_derivacao(job)
    assert all(antes[fid] != depois[fid] for fid in antes)


# ------------------------------------------------------------------ o laco de correcao (D1 e D2 do E1, fase E)
def _logo_id(modelo):
    return next(k for k, v in modelo['funcoes'].items() if v == 'logo_principal')


def _passo_2_com_selo(modelo):
    """O passo 2 com o logo trocado para selo, e a regra e a ancora do selo iguais as do logo principal no Design
    system: a derivacao so muda a funcao do logo."""
    funcoes = dict(modelo['funcoes'])
    funcoes[_logo_id(modelo)] = 'selo'
    p2 = ahos.passo_2_do_da(funcoes)
    p2['design']['selo'] = dict(p2['design']['logo_principal'])
    return p2


def _salvo_e_corrigido(job, modelo, p2, confirmar=True):
    """O briefing salvo pela tela; depois o passo 2 p2 no rascunho e, com confirmar, as familias confirmadas de novo
    (decisoes-v1.md, 175), sem salvar."""
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert asrv.salvar(s, biscoito, job)[1] == 200
        assert asrv.gravar_rascunho(s, biscoito, escolhas, p2) == 200
        if confirmar:
            asrv.confirmar_todas(s, biscoito, escolhas)
            assert bs.pendencias(job, conteudo) == []
    finally:
        s.parar()
    return conteudo, escolhas


def _familias(conteudo):
    return {g: f['formatos'] for g, f in conteudo['familias'].items()}


def test_situacao_na_tela_pede_salvar_depois_de_trocar_a_funcao_no_passo_2(job, modelo):
    # D1 do E1: o passo 2 que o briefing gravado guarda (funcoes, regras e ancoras) conta para "Salvar e seguir"
    conteudo, _e = _salvo_e_corrigido(job, modelo, _passo_2_com_selo(modelo))
    assert {x['layer_id']: x['funcao']['valor'] for x in mb.ler(job)['funcoes']}[_logo_id(modelo)] == 'logo_principal'
    assert bs.situacao_na_tela(job, _familias(conteudo))['salvo'] is False
    assert te.montar(job)['estado']['briefing']['salvo'] is False


def test_situacao_na_tela_pede_salvar_depois_de_mudar_so_a_ancora(job, modelo):
    # D1 do E1: so o Design system mudou (a ancora do titulo), as familias confirmadas de novo
    p2 = ahos.passo_2_do_da(modelo['funcoes'])
    p2['design']['titulo'] = dict(p2['design']['titulo'], x='direita')
    conteudo, _e = _salvo_e_corrigido(job, modelo, p2)
    assert bs.situacao_na_tela(job, _familias(conteudo))['salvo'] is False


def test_situacao_na_tela_diz_salvo_quando_salvar_nao_mudaria_o_briefing(job, modelo):
    # o mesmo passo 2 de novo, as familias confirmadas de novo com a mesma versao e as mesmas edicoes: nada a salvar;
    # e o que a tela diz bate com o briefing que o gravador montaria (montar), fora o cabecalho e o carimbo
    conteudo, _e = _salvo_e_corrigido(job, modelo, ahos.passo_2_do_da(modelo['funcoes']))
    assert bs.situacao_na_tela(job, _familias(conteudo))['salvo'] is True
    dados, _o = bs._rascunho(job)
    b = mb.ler(job)
    novo = bs.montar(job, conteudo, dados, origem=b['cabecalho']['origem'], meio='tela', por={}, quando=None)
    assert bs._decisoes(novo) == bs._decisoes(b)


def test_situacao_na_tela_usa_a_mesma_leitura_das_sugestoes_do_salvar(job, modelo):
    # 0.18.0 (pedido do Duda: o "Salvar e seguir" ligado depois de salvar sem mudar nada): a situacao do briefing le
    # as sugestoes pela mesma funcao da tela que o salvar usa
    conteudo, _e = _salvo_e_corrigido(job, modelo, ahos.passo_2_do_da(modelo['funcoes']))
    lidas = []

    def ler():
        lidas.append(1)
        return conteudo['sugestoes']() if callable(conteudo.get('sugestoes')) else {'sha256': None}
    assert bs.situacao_na_tela(job, _familias(conteudo), sugestoes=ler)['salvo'] is True
    assert lidas


def test_situacao_na_tela_conta_a_origem_da_confirmacao_e_nao_a_hora(job, modelo):
    # a hora da confirmacao muda a cada clique e nao e decisao; a origem e o meio sao o que o portao da entrega pede
    _salvo_e_corrigido(job, modelo, ahos.passo_2_do_da(modelo['funcoes']))
    b = mb.ler(job)
    outra_hora = json.loads(json.dumps(b))
    for c in outra_hora['composicoes']:
        c['confirmacao']['em'] = '2026-01-01T00:00:00-03:00'
    assert bs._decisoes(outra_hora) == bs._decisoes(b)
    da_janela = json.loads(json.dumps(b))
    da_janela['composicoes'][0]['confirmacao'].update(origem='da', meio='tela')
    assert bs._decisoes(da_janela) != bs._decisoes(b)


def test_derivacao_em_memoria_do_salvar_e_a_gravada_depois(job, modelo):
    # D2 do E1: a derivacao em memoria com o briefing novo (o salvar seletivo) confere a regra contra esse briefing,
    # e da o mesmo que a derivacao gravada logo depois; com o gravado de antes, a funcao trocada reprovava a regra
    from vapt.derivacao import formatos as mf
    conteudo, _e = _salvo_e_corrigido(job, modelo, _passo_2_com_selo(modelo))
    dados, _o = bs._rascunho(job)
    origem = mb.ler(job)['cabecalho']['origem']
    novo = bs.montar(job, conteudo, dados, origem=origem, meio='medicao', por={'usuario': None, 'maquina': None},
                     quando=mb.agora())
    ctx = nd.preparar(job, briefing=novo)
    kv = nd.mestre_do_kv(ctx)
    esperado = nd._esperado(ctx, kv)
    assert {v[0] for v in esperado.values()} >= {'selo'} and 'logo_principal' not in {v[0] for v in esperado.values()}
    specs, arquivo_specs = mf.specs_do_job(job)
    em_memoria = nd.derivar_em_memoria(ctx, specs=specs, arquivo_specs=arquivo_specs,
                                       params=mf.parametros(job, novo))['formatos']
    s = asrv.servidor_tela(job, conteudo)
    try:
        assert asrv.salvar(s, asrv.entrar(s), job)[1] == 200
    finally:
        s.parar()
    from vapt.briefing import historico as bh
    afetados = bh.ler(job)['entradas'][-1]['formatos_afetados']
    assert afetados
    fora = ('gerado_em', 'briefing_sha256', 'inventario_entre_formatos')
    for fid, _w, _h in ahos.FORMATOS:
        gravada = ahos.deriv(job, fid)
        if fid in afetados:
            assert {k: v for k, v in gravada.items() if k not in fora} == \
                {k: v for k, v in em_memoria[fid].items() if k not in fora}, fid
        else:
            # o formato guardado (o arquivo de antes, com o carimbo da confirmacao de antes) tem a mesma impressao
            assert gravada['impressao_formato'] == em_memoria[fid]['impressao_formato'], fid


def test_o_que_mudou_da_troca_de_funcao_e_so_o_item_da_funcao(job, modelo):
    # D2 do E1: o "o que mudou" gravado e a diferenca entre a derivacao gravada antes e a gravada por este salvar; a
    # troca de funcao com a mesma regra e a mesma ancora da um item so, nos formatos onde o logo existe
    from vapt.briefing import historico as bh
    conteudo, _e = _salvo_e_corrigido(job, modelo, _passo_2_com_selo(modelo))
    antes = {fid: ahos.deriv(job, fid) for fid, _w, _h in ahos.FORMATOS}
    s = asrv.servidor_tela(job, conteudo)
    try:
        assert asrv.salvar(s, asrv.entrar(s), job)[1] == 200
    finally:
        s.parar()
    logo = _logo_id(modelo)
    com_logo = sorted(fid for fid, d in antes.items() if any(logo in (e.get('layer_ids') or []) for e in d['elementos']))
    assert com_logo
    ultima = bh.ler(job)['entradas'][-1]
    assert ultima['formatos_afetados'] == com_logo
    mud = contratos.ler(job / bs.PASTA_MUDANCAS / ('%d.json' % ultima['seq']), bs.ESQUEMA_MUDANCAS)
    assert {f: [(i['tipo'], i['frase']) for i in itens] for f, itens in mud['formatos'].items()} == \
        {f: [('funcao', 'O logo principal agora é o selo.')] for f in com_logo}
    for fid in com_logo:
        d = ahos.deriv(job, fid)
        assert (d['caminho'], d['situacao']) == (antes[fid]['caminho'], antes[fid]['situacao']), fid


# ------------------------------------------------------------------ o mesmo gravador no terminal
def test_briefing_confirmar_do_terminal_usa_o_mesmo_gravador(job, modelo, pessoa, monkeypatch):
    from vapt import cli
    conteudo = te.montar(job)
    # as familias confirmadas pelo DA na janela de verdade (meio tela, origem da)
    monkeypatch.setattr(humano, 'ambiente_da_tela', lambda: (True, None))
    s = asrv.servidor_tela(job, conteudo, teste=False)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
    finally:
        s.parar()
    perguntas = []
    monkeypatch.setattr(humano, 'ler', lambda p: perguntas.append(p) or 'sim')
    args = cli.montar_analisador().parse_args(['briefing', 'confirmar', '--job', str(job)])
    r = args.executar(args)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas, r.contagens)
    assert len(perguntas) == 1
    b = mb.ler(job)
    assert (b['cabecalho']['origem'], b['cabecalho']['meio']) == (mb.ORIGEM_DA, humano.MEIO_TERMINAL)
    assert {c['confirmacao']['meio'] for c in b['composicoes']} == {humano.MEIO_TELA}
    assert (ahos.deriv(job, ahos.REF_VERTICAL)['caminho'] == 'galeria'
            and ahos.deriv(job, 'v1')['caminho'] == 'familia')  # decisao 199
    assert mb.conferir_para_entrega(job) == (True, None)


def test_briefing_confirmar_recusa_sem_resposta_sim(job, modelo, pessoa, monkeypatch):
    from vapt import cli
    antes = (job / mb.ARQUIVO).read_bytes()
    monkeypatch.setattr(humano, 'ler', lambda p: 'nao')
    args = cli.montar_analisador().parse_args(['briefing', 'confirmar', '--job', str(job)])
    r = args.executar(args)
    assert r.codigo != 0
    assert (job / mb.ARQUIVO).read_bytes() == antes


def test_briefing_confirmar_recusa_fora_do_terminal_do_da(job, monkeypatch):
    from vapt import cli
    monkeypatch.setattr(humano, 'console_interativo', lambda: (False, 'sem_terminal'))
    args = cli.montar_analisador().parse_args(['briefing', 'confirmar', '--job', str(job)])
    r = args.executar(args)
    assert r.situacao == 'recusado' and r.contagens == {'recusa_sem_terminal': 1}


def test_briefing_confirmar_fica_no_grupo_do_briefing_e_e_da_tela():
    """A tela pendura o comando no grupo do briefing: o caminho do terminal e o mesmo, e o handler e o da tela."""
    from vapt import cli, tela
    args = cli.montar_analisador().parse_args(['briefing', 'confirmar', '--job', 'job'])
    assert args.executar is tela._confirmar_briefing and args.nome_comando == 'briefing confirmar'


def test_sem_a_tela_o_briefing_segue_sem_o_confirmar(monkeypatch, capsys):
    from vapt import cli
    monkeypatch.setattr(cli, 'COMPONENTES', tuple(c for c in cli.COMPONENTES if c[0] != 'vapt.tela'))
    p = cli.montar_analisador()
    for acao in (['importar', 'b.json', '--job', 'job', '--teste'], ['rascunho', '--job', 'job'],
                 ['funcoes', '--job', 'job']):
        assert p.parse_args(['briefing'] + acao).nome_comando == 'briefing ' + acao[0]
    with pytest.raises(SystemExit):
        p.parse_args(['briefing', 'confirmar', '--job', 'job'])
    capsys.readouterr()


def test_sem_o_briefing_a_tela_nao_pendura_o_confirmar(monkeypatch):
    """O briefing que falta no build vira "nao disponivel", sem o grupo de subcomandos: a tela registra so o dela."""
    from vapt import cli
    monkeypatch.setattr(cli, 'COMPONENTES', tuple(('vapt.briefing_ausente', n) if m == 'vapt.briefing' else (m, n)
                                                  for m, n in cli.COMPONENTES))
    args = cli.montar_analisador().parse_args(['briefing', 'confirmar', '--job', 'job'])
    assert args.executar is cli._indisponivel
    assert cli.montar_analisador().parse_args(['tela', 'abrir', '--job', 'job']).nome_comando == 'tela abrir'


def test_gravador_recusa_disparo_de_outro_comando(job, modelo, pessoa):
    conteudo = te.montar(job)
    with pytest.raises(humano.ErroHumano):
        bs.salvar(job, conteudo, pessoa.exigir('render'))


def test_gravar_com_historico_pede_o_disparo_do_briefing_confirmar(job, pessoa):
    # revisao do M7a: o briefing que nao e de teste so e gravado com o Disparo do "briefing confirmar", de uso unico
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['cabecalho'].update(origem='da', meio='tela')
    antes = (job / mb.ARQUIVO).read_bytes()
    with pytest.raises(mb.ErroBriefing):
        mb.gravar_com_historico(job, b)
    forjado = adis.disparo_forjado(bs.COMANDO)
    with pytest.raises(humano.ErroHumano):
        mb.gravar_com_historico(job, b, disparo=forjado)
    with pytest.raises(humano.ErroHumano):
        mb.gravar_com_historico(job, b, disparo=pessoa.exigir('render'))
    d = pessoa.exigir(bs.COMANDO)
    with pytest.raises(humano.ErroHumano):  # o Disparo da origem da nao grava briefing de outra origem
        mb.gravar_com_historico(job, dict(b, cabecalho=dict(b['cabecalho'], origem='fixture_de_teste')), disparo=d)
    assert (job / mb.ARQUIVO).read_bytes() == antes
    d = pessoa.exigir(bs.COMANDO)
    mb.gravar_com_historico(job, b, disparo=d)
    assert contratos.ler(job / mb.ARQUIVO, 'briefing/1')['cabecalho']['origem'] == 'da'
    with pytest.raises(humano.ErroHumano):  # de uso unico
        mb.gravar_com_historico(job, b, disparo=d)


def test_gravador_gasta_o_disparo_mesmo_sem_gravar(job, pessoa):
    conteudo = te.montar(job)
    d = pessoa.exigir(bs.COMANDO)
    with pytest.raises(bs.ErroSalvar):
        bs.salvar(job, conteudo, d)
    with pytest.raises(humano.ErroHumano):
        humano.conferir(d, bs.COMANDO)


# ------------------------------------------------------------------ o entregar e o render
def _briefing_do_da(job, **mudar):
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['cabecalho'].update(origem='da', meio='terminal')
    b.update(mudar)
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    nd.derivar(job)


def test_entregar_recusa_familia_e_proposta_sem_confirmacao(job):
    from vapt.entrega import portao
    conteudo = te.montar(job)
    comps = []
    for gid, f in conteudo['familias'].items():
        comps.append({'familia': gid, 'formatos': f['formatos'], 'versao': f['versoes'][0] if f['versoes'] else None,
                      'edicoes': [], 'confirmada': 'mesma' in f['formatos'], 'confirmacao': None})
    for c in comps:
        if c['confirmada']:
            c['confirmacao'] = aconf.confirmacao_do_da(em='2026-11-05T10:00:00')
    _briefing_do_da(job, composicoes=comps)
    assert (ahos.deriv(job, 'v1')['caminho'] == 'familia'
            and ahos.deriv(job, 'v1')['proposta']['confirmada'] is False)  # decisao 199: o v1 copia o v3
    conf = portao.conferir(job, aprovacao=False, final=False)
    for fid in ('v1', 'v2', 'v3', 'quadrado'):
        codigos = [x['codigo'] for x in conf['formatos'][fid]['falhas']]
        assert 'familia_sem_confirmacao' in codigos and 'proposta_sem_confirmacao' in codigos, (fid, codigos)
    assert 'familia_sem_confirmacao' not in [x['codigo'] for x in conf['formatos']['mesma']['falhas']]


def test_entregar_recusa_familia_confirmada_fora_da_janela_do_da(job):
    # revisao do M7a: a confirmacao da familia tem de ser do DA na janela da tela; a do modo de teste nao vale
    from vapt.entrega import portao
    conteudo = te.montar(job)
    gid = alei.familia_de(conteudo, 'mesma')
    comps = []
    for g, f in conteudo['familias'].items():
        conf = aconf.confirmacao(em='2026-11-05T10:00:00') if g == gid else \
            aconf.confirmacao_do_da(em='2026-11-05T10:00:00')
        comps.append({'familia': g, 'formatos': f['formatos'], 'versao': f['versoes'][0] if f['versoes'] else None,
                      'edicoes': [], 'confirmada': True, 'confirmacao': conf})
    _briefing_do_da(job, composicoes=comps)
    conf = portao.conferir(job, aprovacao=False, final=False)
    assert 'familia_sem_confirmacao' in [x['codigo'] for x in conf['formatos']['mesma']['falhas']]
    assert 'familia_sem_confirmacao' not in [x['codigo'] for x in conf['formatos']['quadrado']['falhas']]


def test_passo_3_parte_do_passo_2_do_rascunho(job, modelo):
    # revisao do M7a: as familias (passo 3) saem das funcoes e do Design system do rascunho, os que "Salvar e seguir"
    # vai gravar, e nao do briefing gravado
    def regra_do_titulo(conteudo):
        els = conteudo['previas']['mesma']['elementos']
        return next(e['regra'] for e in els if e['funcao'] == 'titulo')
    assert regra_do_titulo(te.montar(job)) == 'raiz_area'
    passo_2 = ahos.passo_2_do_da(modelo['funcoes'])
    passo_2['design']['titulo'] = dict(passo_2['design']['titulo'], regra='contain')
    laudo = tr.laudo_sha256(job)
    estado = contratos.ler(job / 'estado.json', 'estado/1')
    tr.gravar(job, dict({'job_id': estado['job_id'], 'laudo_sha256': laudo, 'familias': {}}, **passo_2),
              job_id=estado['job_id'], laudo_atual=laudo, origem=mb.ORIGEM_FIXTURE)
    conteudo = te.montar(job)
    assert regra_do_titulo(conteudo) == 'contain'
    gid = alei.familia_de(conteudo, 'mesma')
    previa = conteudo['editar']({'familia': gid, 'versao': None if not conteudo['familias'][gid]['versoes'] else
                                 conteudo['familias'][gid]['versoes'][0], 'edicoes': []})
    titulo = next(e for m in previa['membros'] for e in m['palco']['elementos'] if e['funcao'] == 'titulo')
    assert titulo['regra'] == 'contain'
    # o passo 2 do rascunho ainda incompleto nao vale: a tela fica no briefing gravado
    passo_2['funcoes'].pop(next(iter(passo_2['funcoes'])))
    tr.gravar(job, dict({'job_id': estado['job_id'], 'laudo_sha256': laudo, 'familias': {}}, **passo_2),
              job_id=estado['job_id'], laudo_atual=laudo, origem=mb.ORIGEM_FIXTURE)
    assert regra_do_titulo(te.montar(job)) == 'raiz_area'


def test_entregar_recusa_briefing_do_da_sem_composicoes(job):
    # revisao do M7a: o gravador do briefing (tela e terminal) sempre grava as composicoes; briefing do DA sem elas nao
    # passou pela confirmacao das familias
    from vapt.entrega import portao
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    assert 'composicoes' not in b
    _briefing_do_da(job)
    conf = portao.conferir(job, aprovacao=False, final=False)
    for fid, _w, _h in ahos.FORMATOS:
        assert 'familia_sem_confirmacao' in [x['codigo'] for x in conf['formatos'][fid]['falhas']], fid


def test_formato_de_escala_pura_com_edicao_deixa_o_resto_parado_e_em_escala_pura(job):
    # 0.9.5 (o que o DA nao mexeu fica parado): depois de uma edicao, nada refaz o encaixe. O elemento que o DA nao
    # mexeu fica com a caixa da proposta e continua escala pura; so o mexido leva a origem do DA. Antes, o teste punha
    # um solver de mentira que tirava o logo do lugar e esperava a origem 'regra'; esse caminho saiu
    conteudo = te.montar(job)
    gid = alei.familia_de(conteudo, 'mesma')
    comps = []
    for g, f in conteudo['familias'].items():
        comps.append({'familia': g, 'formatos': f['formatos'], 'versao': f['versoes'][0] if f['versoes'] else None,
                      'edicoes': [], 'confirmada': True,
                      'confirmacao': aconf.confirmacao_do_da(em='2026-11-05T10:00:00')})
    _briefing_do_da(job, composicoes=comps)
    antes = {e['id']: e for e in ahos.deriv(job, 'mesma')['elementos']}
    titulo = next(e['id'] for e in antes.values() if e['funcao'] == 'titulo')
    for c in comps:
        if c['familia'] == gid:
            c['edicoes'] = [{'elemento': titulo, 'acao': 'mover', 'dx': 0.0, 'dy': 0.04}]
    _briefing_do_da(job, composicoes=comps)
    depois = ahos.deriv(job, 'mesma')
    origem = {e['id']: e['origem_geometria'] for e in depois['elementos']}
    assert origem[titulo] == 'da', origem
    for e in depois['elementos']:
        if e['id'] == titulo:
            continue
        assert e['caixa'] == antes[e['id']]['caixa'], e['id']
        assert e['origem_geometria'] == 'transformacao', (e['id'], e['origem_geometria'])
        assert e['regra_aplicada']['caminho'] == 'transform', e['id']


def test_entregar_recusa_formato_fora_das_familias_confirmadas(job):
    from vapt.entrega import portao
    conteudo = te.montar(job)
    gid = alei.familia_de(conteudo, 'mesma')
    comps = [{'familia': gid, 'formatos': conteudo['familias'][gid]['formatos'], 'versao': None, 'edicoes': [],
              'confirmada': True, 'confirmacao': aconf.confirmacao_do_da(em='2026-11-05T10:00:00')}]
    _briefing_do_da(job, composicoes=comps)
    conf = portao.conferir(job, aprovacao=False, final=False)
    assert 'familia_sem_confirmacao' in [x['codigo'] for x in conf['formatos']['quadrado']['falhas']]
    assert 'familia_sem_confirmacao' not in [x['codigo'] for x in conf['formatos']['mesma']['falhas']]


def test_composicao_que_cita_formato_inexistente_e_recusada(job):
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    c = {'familia': 'vertical-1', 'formatos': ['nao-existe'], 'versao': None, 'edicoes': [], 'confirmada': True,
         'confirmacao': aconf.confirmacao_do_da(em='2026-11-05T10:00:00')}
    erros = mb.conferir(laudo, dict(b, composicoes=[c]))
    assert 'composicao_com_formato_inexistente' in {e['codigo'] for e in erros}
    dois = [dict(c, formatos=['v1']), dict(c, familia='vertical-2', formatos=['v1'])]
    assert 'formato_em_duas_composicoes' in {e['codigo'] for e in mb.conferir(laudo, dict(b, composicoes=dois))}


def test_render_desenha_o_texto_editado(job):
    from vapt.render import derivado
    conteudo = te.montar(job)
    gv = alei.familia_de(conteudo, 'v1')
    base = conteudo['editar']({'familia': gv, 'versao': None, 'edicoes': []})
    apoio = next(e['id'] for e in base['membros'][0]['palco']['elementos'] if e['funcao'] == 'texto_de_apoio')
    comps = []
    for gid, f in conteudo['familias'].items():
        ed = [{'elemento': apoio, 'acao': 'texto', 'texto': 'HAH'}] if gid == gv else []
        comps.append({'familia': gid, 'formatos': f['formatos'], 'versao': None, 'edicoes': ed, 'confirmada': True,
                      'confirmacao': aconf.confirmacao_do_da(em='2026-11-05T10:00:00')})
    _briefing_do_da(job, composicoes=comps)
    d = ahos.deriv(job, 'v1')
    el = next(e for e in d['elementos'] if e['id'] == apoio)
    # decisao 199: o texto editado vai a copia (o v1 copia o v3, o arquivo de edicao, onde a origem e a do DA)
    assert el['texto_editado'] == 'HAH' and el['origem_geometria'] == 'familia'
    ref = next(e for e in ahos.deriv(job, ahos.REF_VERTICAL)['elementos'] if e['id'] == apoio)
    assert ref['texto_editado'] == 'HAH' and ref['origem_geometria'] == 'da'
    # o texto vale so na familia editada (171)
    assert not any(e.get('texto_editado') for e in ahos.deriv(job, 'quadrado')['elementos'])
    # o render desenha o texto novo (M7b, A7): nunca o texto velho calado
    contrato, bloqueios, _c = derivado.montar(job, 'v1')
    assert bloqueios == []
    editados = [e for e in contrato['entradas'] if e.get('texto_editado')]
    assert [e['elemento'] for e in editados] == [apoio]
    assert [r['texto'] for r in editados[0]['texto']['runs']] == ['HAH']


# ------------------------------------------------------------------ a tela no Chromium sem janela (modo de teste)
def test_salvar_e_seguir_no_chromium(job, modelo):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    conteudo = te.montar(job)
    navegador.apontar_playwright()
    gv = alei.familia_de(conteudo, 'v1')
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        # o rascunho e as familias que nao sao a vertical confirmados antes de abrir a pagina
        escolhas = ahos.escolhas_do_da(conteudo)
        corpo = dict({'job_id': srv.job_id, 'laudo_sha256': srv.laudo_sha256, 'familias': escolhas},
                     **ahos.passo_2_do_da(modelo['funcoes']))
        tr.gravar(job, corpo, job_id=srv.job_id, laudo_atual=srv.laudo_sha256, origem=srv.origem_rascunho)
        for gid, f in escolhas.items():
            if gid != gv:
                d = humano.exigir_tela(tr.COMANDO_FAMILIA, srv._sessao_humana, confirmado=True)
                tr.confirmar_familia(job, gid, f['versao'], disparo=d, job_id=srv.job_id,
                                     laudo_atual=srv.laudo_sha256, edicoes=f['edicoes'],
                                     formatos=conteudo['familias'][gid]['formatos'],
                                     pecas=conteudo['familias'][gid]['pecas'],
                                     # 0.10.0 (decisao 199): a confirmacao leva o arquivo de edicao, como o ato da janela
                                     arquivo_de_edicao=conteudo['familias'][gid]['arquivo_de_edicao'])
        srv.estado = conteudo['recarregar']()  # as familias confirmadas entram no estado que a pagina le
        nav, pg = apag.pagina_da_tela(pw, srv, 2048, 720)  # numero-neutro: a tela do Duda (decisao 157)
        try:
            salvar = '() => document.getElementById("salvar-seguir")'
            assert pg.evaluate(salvar + '.disabled') is True
            assert 'família' in pg.evaluate('() => document.getElementById("dica-acoes").textContent')
            apag.abrir(pg, conteudo['estado'], 'v1')
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            pg.evaluate('() => document.getElementById("confirmar-familia").click()')
            apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
            pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao button"))
                .find(b => b.dataset.resposta === "sim").click()''')
            apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
            apag.esperar(pg, salvar + '.disabled ? "" : "1"')
            pg.evaluate(salvar + '.click()')
            apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
            # nenhuma resposta em foco: Enter nao grava nada
            assert pg.evaluate('() => document.activeElement.tagName') != 'BUTTON'
            assert 'famílias' in pg.evaluate('() => document.getElementById("confirmacao-texto").textContent')
            pg.evaluate('''() => Array.from(document.querySelectorAll("#confirmacao button"))
                .find(b => b.dataset.resposta === "sim").click()''')
            apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
            apag.esperar(pg, '() => document.getElementById("salvo").hidden ? "" : "1"')
            aviso = pg.evaluate('() => document.getElementById("salvo").textContent')
            assert 'briefing' in aviso and 'salvo' in aviso
            assert '—' not in aviso and '–' not in aviso
            assert pg.evaluate(salvar + '.textContent') == 'Briefing salvo'
            texto = pg.evaluate(apag.JS_TEXTO_DA_MOLDURA)
            assert not apag.IDENTIFICADOR.findall(texto), apag.IDENTIFICADOR.findall(texto)
            # reabrir a pagina: o aviso de salvo volta
            pg.reload(wait_until='load')
            apag.esperar(pg, apag.JS_PRONTO)
            assert pg.evaluate('() => document.getElementById("salvo").hidden') is False
        finally:
            nav.close()
    assert mb.ler(job)['cabecalho']['origem'] == mb.ORIGEM_FIXTURE
    assert (ahos.deriv(job, ahos.REF_VERTICAL)['caminho'] == 'galeria'
            and ahos.deriv(job, 'v1')['caminho'] == 'familia')  # decisao 199


# ------------------------------------------------------------------ 0.19.0: a biblioteca de marca saiu (nº213)
# briefing/marca.json de um job aberto antes da 0.19.0 fica orfao (nada le nem apaga; nº213, 2 e 4). A compat da
# origem padrao_marca (no rascunho e no briefing) saiu na 0.20.1 (nº213, 3; nº223): o briefing gravado com ela deixa
# de seguir o briefing/1. Ref e id de marca sinteticos.
ORIGEM_ANTIGA = {'tipo': 'padrao_marca', 'ref': 'marca:%s@v2#job:%s' % ('a' * 32, 'b' * 16)}


def _marca_orfa(job):
    """briefing/marca.json como a 0.18 o deixava num job com marca escolhida."""
    arq = job / 'briefing' / 'marca.json'
    arq.write_text(json.dumps({'esquema': 'marca-job/1', 'escolha': 'marca', 'marca_id': 'a' * 32}), encoding='utf-8')
    return arq


def _com_origem_antiga(b):
    """O briefing b como a 0.18 o gravava depois de "Usar o padrao": toda regra e ancora por funcao com a origem
    padrao_marca e o ref (muda b no lugar)."""
    n = 0
    for r in b['regras_escala']:
        if r.get('funcao'):
            r['regra']['origem'] = dict(ORIGEM_ANTIGA)
            n += 1
    for a in b['ancoras']:
        if a.get('funcao'):
            a['x']['origem'] = dict(ORIGEM_ANTIGA)
            a['y']['origem'] = dict(ORIGEM_ANTIGA)
            n += 1
    assert n
    return b


def test_job_com_marca_orfa_salva_sem_tocar_o_arquivo(job, modelo):
    # nº213 (2) e (4): a tela abre sem bloco de marca, nada fica pendente, o briefing sai com a origem do Disparo (no
    # modo de teste, fixture_de_teste) e o arquivo orfao fica como estava
    orfa = _marca_orfa(job)
    antes = orfa.read_bytes()
    conteudo = te.montar(job)
    assert 'marca' not in conteudo['estado']['lido']
    assert 'biblioteca' not in conteudo and 'pasta_biblioteca' not in conteudo
    atos = ta.atos_do_job(job, conteudo=conteudo)
    assert 'marca' not in atos and 'marca_registrar' not in atos
    assert 'padrao_marca_desatualizado' not in ta.MOTIVOS_DO_SALVAR
    assert 'padrao_marca_desatualizado' not in ta.ORDEM_DO_SALVAR
    s = asrv.servidor_tela(job, conteudo)
    try:
        biscoito = asrv.entrar(s)
        escolhas = ahos.escolhas_do_da(conteudo)
        assert asrv.gravar_rascunho(s, biscoito, escolhas, ahos.passo_2_do_da(modelo['funcoes'])) == 200
        asrv.confirmar_todas(s, biscoito, escolhas)
        assert bs.pendencias(job, conteudo) == []
        assert asrv.salvar(s, biscoito, job)[1] == 200
    finally:
        s.parar()
    b = mb.ler(job)
    regras = {r['funcao']: r['regra'] for r in b['regras_escala']}
    ancoras = {a['funcao']: a for a in b['ancoras'] if 'funcao' in a}
    da_tela = {'tipo': humano.ORIGEM_FIXTURE, 'ref': bs.REF_RASCUNHO}
    assert regras['titulo'] == {'valor': ahos.USADAS['titulo'][0], 'situacao': 'confirmado', 'origem': da_tela}
    for f in ('titulo', 'logo_principal'):
        assert (ancoras[f]['x']['valor'], ancoras[f]['y']['valor']) == ahos.USADAS[f][1:], f
        assert ancoras[f]['x']['origem'] == ancoras[f]['y']['origem'] == da_tela, f
    texto = (job / mb.ARQUIVO).read_text(encoding='utf-8')
    assert 'padrao_marca' not in texto and 'marca:' not in texto
    # o arquivo orfao fica como estava: o Vapt nao o le nem o apaga
    assert orfa.read_bytes() == antes


def test_briefing_antigo_com_origem_padrao_marca_e_recusado(job):
    # nº213 (3), nº223 (0.20.1): o briefing gravado pela 0.18 com "Usar o padrao" (origem padrao_marca) deixa de seguir
    # o briefing/1. A tela nao abre (recusa briefing_invalido, a mesma de todo briefing fora do contrato), a entrega
    # recusa, e nenhum traceback chega ao DA
    from vapt import tela
    assert 'padrao_marca' not in contratos.carregar_esquema(mb.ESQUEMA)['$defs']['origem']['properties']['tipo']['enum']
    b = _com_origem_antiga(contratos.ler(job / mb.ARQUIVO, 'briefing/1'))
    (job / mb.ARQUIVO).write_text(json.dumps(b, ensure_ascii=False), encoding='utf-8')
    with pytest.raises(contratos.ErroContrato):
        mb.ler(job)
    assert mb.conferir_para_entrega(job) == (False, 'briefing_invalido')
    with pytest.raises(te.ErroTela) as erro:
        te.montar(job)
    assert erro.value.motivo == 'briefing_invalido'
    # o DA le a saida: job novo com o mesmo PSD, sem jargao de contrato
    o_que_fazer = tela.O_QUE_FAZER_RECUSA['briefing_invalido']
    assert 'versão antiga' in o_que_fazer and 'job novo com o mesmo PSD' in o_que_fazer
    assert 'contrato' not in o_que_fazer and 'briefing/1' not in o_que_fazer
    from vapt import derivacao
    from vapt.entrega import parametros
    for frase in (derivacao.O_QUE_FAZER_ERRO['briefing_invalido'], parametros.DESCRICOES['briefing_invalido']):
        assert 'job novo com o mesmo PSD' in frase


def test_compat_envelope_do_job_estado_sem_marca_escolhida(job, capsys):
    # 0.19.0: o envelope do "job estado" perde a contagem marca_escolhida, tambem com briefing/marca.json orfao
    from vapt import cli
    _marca_orfa(job)
    capsys.readouterr()
    cli.principal(['--envelope', 'job', 'estado', str(job)])
    saida = capsys.readouterr().out
    assert 'marca_escolhida' not in json.loads(saida)['contagens']
    assert 'a' * 32 not in saida


# ------------------------------------------------------------------ job antigo com os campos do modo (decisao 229)
QUANDO_ANTIGO = '2026-11-30T10:00:00-03:00'


def _medicao_antiga(referencia, modo):
    return {'quando': QUANDO_ANTIGO, 'modo': modo, 'referencia': referencia, 'situacao': 'sem_sugestao',
            'sugestoes_ref': None, 'por_camada': None, 'por_decisao': None, 'alternativa': None, 'cobertura': None,
            'sem_par': 0, 'fora_do_laudo': 0, 'camadas': []}


def _envelhecer(job):
    """Os arquivos de um job da 0.22: briefing/modo-dados.json com a escolha do DA em c, o modo no briefing e no
    estado.json e a medicao da sugestao guardada por modo."""
    estado = contratos.ler(job / 'estado.json', 'estado/1')
    estado.update(modo_dados='c', teto_modo_dados='c')
    contratos.gravar(job / 'estado.json', estado, 'estado/1')
    arquivos.gravar_json_atomico(job / 'briefing' / 'modo-dados.json', {
        'esquema': 'modo-dados/1', 'job_id': estado['job_id'], 'valor': 'c', 'teto': None, 'origem': mb.ORIGEM_DA,
        'escolhido_por': {'usuario': None, 'maquina': None, 'meio': humano.MEIO_TELA, 'quando': QUANDO_ANTIGO}})
    b = mb.ler(job)
    b['modo_dados'] = {'valor': 'c', 'situacao': 'confirmado',
                       'origem': {'tipo': mb.ORIGEM_DA, 'ref': 'briefing/modo-dados.json'}}
    mb.gravar_com_historico(job, b)
    from vapt.sugestao import acerto
    medicoes = {'esquema': acerto.ESQUEMA, 'job_id': estado['job_id'], 'atualizado_em': QUANDO_ANTIGO,
                'briefing': {'c': _medicao_antiga('briefing', 'c')},
                'gabarito': {'b': _medicao_antiga('gabarito', 'b')}}
    contratos.gravar(job / acerto.ARQUIVO, medicoes, acerto.ESQUEMA)
    return medicoes


def test_job_antigo_com_modo_abre_na_tela_e_salva_o_briefing(job, modelo, monkeypatch):
    from vapt.sugestao import acerto
    medicoes = _envelhecer(job)
    conteudo = te.montar(job)
    assert 'modo_dados' not in conteudo['estado']['lido']
    assert not any('modo de dados' in x['texto'].lower() for x in conteudo['estado']['faltam'])
    # o modo-dados.json com origem da conta como decisao do DA: a janela e a de verdade
    monkeypatch.setattr(humano, 'ambiente_da_tela', lambda: (True, None))
    s = asrv.servidor_tela(job, conteudo, teste=False)
    try:
        biscoito = asrv.entrar(s)
        ahos.preparar_rascunho(job, modelo, s, biscoito, conteudo)
        assert bs.pendencias(job, conteudo) == []
        assert asrv.salvar(s, biscoito, job)[:2] == (200, 200)
    finally:
        s.parar()
    b = mb.ler(job)
    assert b['cabecalho']['origem'] == mb.ORIGEM_DA and 'modo_dados' not in b
    assert 'modo_dados' not in (job / mb.ARQUIVO).read_text(encoding='utf-8')
    # o arquivo antigo do passo 1 fica no disco, sem uso
    assert (job / 'briefing' / 'modo-dados.json').is_file()
    # a medicao nova toma o lugar do por_modo antigo do briefing; a do gabarito fica como veio
    m = contratos.ler(job / acerto.ARQUIVO, acerto.ESQUEMA)
    assert m['briefing']['referencia'] == 'briefing' and 'modo' not in m['briefing']
    assert m['briefing']['situacao'] in ('medido', 'sem_sugestao')
    assert m['gabarito'] == medicoes['gabarito']


def test_briefing_antigo_salvo_com_a_sugestao_escondida_continua_salvo(job, modelo):
    # o briefing salvo antes da 0.23.0 traz modo_dados e pode ter sido salvo com a sugestao de outro modo escondida
    # (sugestoes_ref nulo). A tela de agora mostra o arquivo validado, e o job que o DA ja salvou segue salvo
    from vapt.sugestao import importar as si
    from vapt.sugestao import pacote as sp
    from vapt.tela import funcoes as tf
    conteudo, _e = _salvo_e_corrigido(job, modelo, ahos.passo_2_do_da(modelo['funcoes']))
    familias = _familias(conteudo)
    assert bs.situacao_na_tela(job, familias)['salvo'] is True
    assert mb.ler(job)['sugestoes_ref'] is None
    _envelhecer(job)
    antigo = mb.ler(job)
    assert 'modo_dados' in antigo
    assert bs._decisoes(antigo) == bs._decisoes({k: v for k, v in antigo.items() if k != 'modo_dados'})
    assert bs.situacao_na_tela(job, familias)['salvo'] is True
    # a validada importada no modo a, que a 0.22 escondia depois que o modo fechou
    sp.refazer_pacotes(job)
    lid = next(iter(modelo['funcoes']))
    asim.escrever(job, asim.sugestoes(job, [{'layer_id': lid, 'funcao': 'titulo', 'alternativa': 'cta'}]))
    assert si.importar(job)['gravou']
    arq = job / si.ARQUIVO_VALIDADAS
    contratos.gravar(arq, dict(contratos.ler(arq, si.CONTRATO), modo_dados='a'), si.CONTRATO)
    assert tf.sugestoes_na_tela(job)['sha256'] is not None
    assert bs.situacao_na_tela(job, familias)['salvo'] is True
    assert te.montar(job)['estado']['briefing']['salvo'] is True
    # no briefing salvo pela 0.23.0, sem modo_dados, o sugestoes_ref conta como antes
    novo = mb.ler(job)
    novo.pop('modo_dados')
    mb.gravar_com_historico(job, novo)
    assert bs.situacao_na_tela(job, familias)['salvo'] is False


@pytest.fixture(scope='module')
def base(base_da_tela):
    return base_da_tela


def _rascunho_do_relato(job, s, ids, design):
    corpo = {'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': {}, 'quadro': 'q1'}
    corpo.update(kr.passo_2(ids, design))
    e = te.montar(job)['estado']
    corpo['rotacoes'] = {f['chave']: ap.ROT0 for f in e['lido']['specs']['formatos']}
    tr.gravar(job, corpo, job_id=s.job_id, laudo_atual=s.laudo_sha256, origem=s.origem_rascunho)


def _motivo_da_recusa(corpo, codigo):
    d = json.loads(corpo.decode('utf-8'))
    # C3 (0.26.2): a recusa leva o codigo dela, pelo qual a pagina decide
    assert set(d) == {'codigo', 'motivo'} and d['codigo'] == codigo, d
    m = d['motivo']
    assert m and '\\' not in m and '/' not in m and '_' not in m, m
    assert chr(0x2014) not in m and chr(0x2013) not in m and 'Tente de novo' not in m, m
    return m


FOCO = '() => (document.activeElement || {}).id || document.activeElement.tagName'


def _recusar_salvar(pg, motivo, teclado=False):
    """O "Salvar e seguir" recusado pelo servidor com um motivo; devolve o foco durante a conferencia."""
    presos = []
    pg.route(re.compile(r'.*/api/ato/pedir$'), lambda r: presos.append(r))
    if teclado:
        pg.focus('#salvar-seguir')
        pg.keyboard.press('Enter')
    else:
        apag.clicar(pg, '#salvar-seguir')
    apag.ate_que(pg, lambda: presos, teto_s=10)
    durante = pg.evaluate(FOCO)
    presos[0].fulfill(status=403, content_type='application/json; charset=utf-8',
                      body=json.dumps({'motivo': motivo}, ensure_ascii=False))
    apag.esperar(pg, '() => document.getElementById("salvar-seguir").getAttribute("aria-busy") === "true" ? "" : "1"',
                teto_s=10)
    # a recusa com motivo rele o rascunho (tela.js, pedirAto) antes de o teste olhar a pagina
    apag.rede_ociosa(pg)
    pg.unroute(re.compile(r'.*/api/ato/pedir$'))
    return durante


PEDIR = re.compile(r'.*/api/ato/pedir$')
MOTIVO = 'O Vapt recusou o pedido de teste.'


def _soltar_foco(pg):
    pg.evaluate('() => { if (document.activeElement && document.activeElement !== document.body) '
                'document.activeElement.blur(); }')


def _ligado(pg):
    return pg.evaluate('() => { const b = document.getElementById("salvar-seguir"); '
                       'return !b.disabled && b.getAttribute("aria-busy") !== "true"; }')


class _Contador:
    """Conta os pedidos do ato "salvar" que chegam ao servidor. Recusa cada um com um motivo (a tela volta ao estado de
    antes) ou, com segurar, deixa o pedido parado ate o teste soltar."""

    def __init__(self, pg):
        self.pg = pg
        self.pedidos = []
        self.segurar = False
        self.parados = []
        pg.route(PEDIR, self._tratar)

    def _tratar(self, r):
        try:
            corpo = json.loads(r.request.post_data or '{}')
        except ValueError:
            corpo = {}
        if corpo.get('ato') != 'salvar':
            r.continue_()
            return
        self.pedidos.append(corpo)
        if self.segurar:
            self.parados.append(r)
        else:
            _recusar(r)

    def depois_de(self, tecla='Enter'):
        antes = len(self.pedidos)
        self.pg.keyboard.press(tecla)
        # o pedido, quando sai, sai do clique na hora; a rede ociosa conta ele e o que a recusa pede depois
        apag.rede_ociosa(self.pg)
        apag.esperar(self.pg, '() => document.getElementById("salvar-seguir").getAttribute("aria-busy") === "true" '
                             '? "" : "1"', teto_s=10)
        return len(self.pedidos) - antes

    def soltar(self):
        for r in self.parados:
            _recusar(r)
        self.parados = []

    def parar(self):
        self.pg.unroute(PEDIR)


def _recusar(r):
    r.fulfill(status=403, content_type='application/json; charset=utf-8',
              body=json.dumps({'motivo': MOTIVO}, ensure_ascii=False))


def test_salvar_e_seguir_com_as_familias_confirmadas_salva_com_retorno_visivel(base, pw, tmp_path):
    """Com as familias confirmadas, "Salvar e seguir" mostra que confere, abre a janela e, confirmado, o rodape diz que
    o briefing esta salvo."""
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    with apag.Tela(pw, job, 1600, 900, rascunho_kv=funcoes) as pg:
        apag.passo(pg, 'pecas')
        apag.confirmar_familias(pg)
        assert pg.evaluate(apag.PAGINA)['salvar']['dica'] == ajt.DICA_PRONTA
        apag.clicar(pg, '#salvar-seguir')
        apag.confirmar_dialogo(pg)
        apag.esperar(pg, '() => document.getElementById("salvo").hidden ? "" : "1"', teto_s=180)
        p = pg.evaluate(apag.PAGINA)
        salvo = pg.evaluate('() => document.getElementById("salvo").textContent')
    assert p['salvar']['texto'] == 'Briefing salvo' and p['aviso'] == '', p
    assert 'O briefing está salvo' in salvo
    assert (job / mb.ARQUIVO).exists()


@pytest.mark.parametrize('largura,altura', [(1600, 900), (1024, 768)])
def test_recusa_do_salvar_aparece_no_rodape_e_o_botao_mostra_que_trabalha(base, pw, tmp_path, largura, altura):
    """O servidor recusa o "Salvar e seguir" com um motivo: o motivo aparece no rodape, legivel, ao lado do botao; o
    botao diz que esta conferindo enquanto espera e volta depois. O selo nunca manda tentar de novo."""
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    presos = []
    with apag.Tela(pw, job, largura, altura, rascunho_kv=funcoes) as pg:
        apag.passo(pg, 'pecas')
        apag.confirmar_familias(pg)
        motivo = 'Falta confirmar 1 família para salvar.'
        pg.route(re.compile(r'.*/api/ato/pedir$'), lambda r: presos.append(r))
        apag.clicar(pg, '#salvar-seguir')
        apag.esperar(pg,
                     '() => document.getElementById("salvar-seguir").getAttribute("aria-busy") === "true" ? "1" : ""',
                    teto_s=10)
        trabalhando = pg.evaluate('() => [document.getElementById("salvar-seguir").textContent, '
                                  'document.getElementById("salvar-seguir").disabled]')
        apag.ate_que(pg, lambda: presos, teto_s=5)
        presos[0].fulfill(status=403, content_type='application/json; charset=utf-8',
                          body=json.dumps({'motivo': motivo}, ensure_ascii=False))
        apag.esperar(pg,
                     '() => document.getElementById("salvar-seguir").getAttribute("aria-busy") === "true" ? "" : "1"',
                    teto_s=10)
        apag.rede_ociosa(pg)
        p = pg.evaluate(apag.PAGINA)
        legivel = apag.legivel_perto_do_salvar(pg)
    assert trabalhando == ['Conferindo', True], trabalhando
    assert motivo in p['aviso'], p
    assert legivel == 'ok', legivel
    assert 'Tente de novo' not in p['selo'] and p['salvar']['texto'] == 'Salvar e seguir', p


@pytest.mark.parametrize('design,trecho,recusa', [
    (kr.DESIGN, 'andam juntas num bloco', ts.RECUSA_SEM_FAMILIAS),
    # decisao 208: o 300x600 sai do 1080x1920 por tamanho (escala 0,28); o job do relato tem quatro familias
    (kr.DESIGN_MESMA_REGRA, 'Falta confirmar 4 famílias', ts.RECUSA_SALVAR_COM_PENDENCIA),
])
def test_salvar_recusado_devolve_o_motivo_em_portugues(base, tmp_path, design, trecho, recusa):
    job, ids = ajt.copia(base, 'relato', tmp_path)
    _conteudo, s = apar.servidor(job)
    try:
        b = asrv.entrar(s)
        _rascunho_do_relato(job, s, ids, design)
        e = apar.estado(s, b)
        codigo, _cab, corpo = asrv.escrever(s, '/api/ato/pedir',
                                            {'ato': 'salvar', 'dados': {'rascunho': apar.vista(job)}},
                                            cookie=b)[:3]
        # a recusa de seguranca continua sem corpo
        sem_csrf = asrv.escrever(s, '/api/ato/pedir', {'ato': 'salvar', 'dados': {}}, cookie=b, csrf=False)
    finally:
        s.parar()
    assert codigo == 403, (codigo, corpo)
    assert trecho in _motivo_da_recusa(corpo, recusa)
    assert sem_csrf[0] == 403 and sem_csrf[2] == b''
    if design is kr.DESIGN:
        m = e['passo_3']['motivo']
        assert e['passo_3']['aguarda_passo_2'] and e['passo_3']['ir'] == 'design' and m['passo'] == 'design', e['passo_3']
        assert m['codigo'] == 'bloco_com_regras_diferentes' and set(m['funcoes']) == {'fundo', 'grafismo'}, m
        assert kr.NOMES['retangulo'] in m['texto'] and kr.NOMES['grafismo'] in m['texto'], m


def test_aviso_da_recusa_sai_quando_o_da_muda_alguma_coisa(base, pw, tmp_path):
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    motivo = 'Falta confirmar 1 família para salvar.'
    with apag.Tela(pw, job, 1024, 768, rascunho_kv=funcoes) as pg:
        apag.passo(pg, 'pecas')
        apag.confirmar_familias(pg)
        _recusar_salvar(pg, motivo)
        logo = pg.evaluate(apag.PAGINA)['aviso']
        apag.passo(pg, 'design')
        pg.evaluate('''() => { const a = document.querySelector("#resumo-design article.funcao-ds");
            const b = Array.from(a.querySelectorAll("button[data-regra]")).find(x => x.getAttribute("aria-pressed") !== "true");
            b.click(); }''')
        ajt.esperar_gravado(pg)
        depois = pg.evaluate(apag.PAGINA)['aviso']
    assert motivo in logo
    assert depois == '', depois


def test_aviso_da_recusa_sai_ao_trocar_de_passo(base, pw, tmp_path):
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    with apag.Tela(pw, job, 1600, 900, rascunho_kv=funcoes) as pg:
        apag.passo(pg, 'pecas')
        apag.confirmar_familias(pg)
        _recusar_salvar(pg, 'Motivo de teste.')
        logo = pg.evaluate(apag.PAGINA)['aviso']
        apag.passo(pg, 'lido')
        depois = pg.evaluate(apag.PAGINA)['aviso']
    assert 'Motivo de teste.' in logo and depois == '', (logo, depois)


def test_foco_volta_ao_botao_depois_da_recusa_pelo_teclado(base, pw, tmp_path):
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    with apag.Tela(pw, job, 1600, 900, rascunho_kv=funcoes) as pg:
        apag.passo(pg, 'pecas')
        apag.confirmar_familias(pg)
        _recusar_salvar(pg, 'Motivo de teste.', teclado=True)
        depois = pg.evaluate(FOCO)
    assert depois in ('salvar-seguir', 'aviso-acoes'), depois


def test_recusa_e_anunciada_uma_vez_so(base, pw, tmp_path):
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    motivo = 'Motivo de teste para uma regiao viva so.'
    with apag.Tela(pw, job, 1600, 900, rascunho_kv=funcoes) as pg:
        apag.passo(pg, 'pecas')
        apag.confirmar_familias(pg)
        _recusar_salvar(pg, motivo)
        vivos = pg.evaluate('''() => Array.from(document.querySelectorAll("[role=alert],[role=status],[aria-live]"))
            .filter(n => !n.hidden && n.textContent.includes(%s)).map(n => n.id)''' % json.dumps(motivo))
        selo = pg.evaluate(apag.PAGINA)['selo']
    assert vivos == ['aviso-acoes'], vivos
    assert selo and 'Tente de novo' not in selo, selo


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_derivacao_que_quebra_no_salvar_deixa_o_botao_ligado_com_o_aviso(tmp_path, monkeypatch):
    # a derivacao que quebra depois de gravar o briefing: o servidor pede "Salvar e seguir" de novo, a pagina deixa o
    # botao ligado com o aviso no rodape (que nao some no proximo clique), e o passo 5 diz para clicar nele
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.derivacao import nucleo as nd
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    j = apre.job(tmp_path, monkeypatch, 'b', apre.CAIXAS_B_PRIMEIRO)
    conteudo = te.montar(j['job'])
    gid = alei.familia_de(conteudo, 'p800')
    escolhida = apre.escolhida_com_aviso(conteudo, gid)

    def quebra(*_a, **_k):
        raise RuntimeError('derivacao simulada que quebra')
    with monkeypatch.context() as m:
        m.setattr(nd, 'derivar', quebra)
        try:
            apre.salvar(j, te.montar(j['job']), escolhida)
        except (contratos.ErroContrato, OSError):
            pass  # nenhuma derivacao gravada para ler
    conteudo, briefing, linha = alei.briefing_e_linha(j['job'], 'p800')
    assert briefing['salvo'] is False and 'p800' in briefing['refazer_layout'], briefing
    assert linha['motivo'] == te.SEM_LAYOUT_GRAVADO, linha
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=j['job'], modo_teste=True,
                         atos=ta.atos_do_job(j['job'], conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 1440, 900)  # numero-neutro: janela do teste
        try:
            v = pg.evaluate('''() => ({b: document.getElementById("salvar-seguir").disabled,
                t: document.getElementById("salvar-seguir").textContent,
                aviso: document.getElementById("salvo").hidden ? "" : document.getElementById("salvo").textContent,
                dica: document.getElementById("dica-acoes").textContent})''')
        finally:
            nav.close()
    assert v['b'] is False and 'não conseguiu montar os layouts' in v['aviso'], v
    assert 'Salvar e seguir' in v['dica'], v
    for texto in (v['aviso'], v['dica'], linha['motivo']):
        assert not any(x in texto for x in alid.PROIBIDOS), texto
    # sem a falha, o clique monta os layouts e a tela volta a "salvo"
    gravadas = apre.salvar(j, conteudo, escolhida)
    assert gravadas['p800']['situacao'] == 'derivado'
    assert alei.briefing_e_linha(j['job'], 'p800')[1]['salvo'] is True


def test_tecla_enter_fica_ao_lado_do_salvar_e_o_botao_diz_o_atalho():
    """O HTML: a tecla (kbd, escondida do leitor de tela) logo antes do botao, no grupo da direita; o botao anuncia o
    atalho e o texto dele continua so "Salvar e seguir"."""
    html = (ajob.PASTA_TELA / 'tela.html').read_text(encoding='utf-8')
    grupo = re.search(r'<div class="acoes-direita">(.*?)</div>', html, re.S).group(1)
    assert re.search(r'<kbd id="tecla-salvar" class="tecla" aria-hidden="true">Enter</kbd>\s*'
                     r'<button type="button" id="salvar-seguir"[^>]*\saria-keyshortcuts="Enter"[^>]*>Salvar e seguir'
                     r'</button>', grupo), grupo


def test_enter_aciona_o_salvar_como_o_clique_e_so_quando_nao_tem_outro_dono(base, pw, tmp_path):
    """Com as familias confirmadas, o Enter sem foco em nada manda exatamente um pedido do "Salvar e seguir", como o
    clique, e abre a mesma janela. Nos lugares em que o Enter tem outro dono, com tecla junto, com o botao desligado ou
    conferindo, nenhum pedido sai."""
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    with apag.Tela(pw, job, 1600, 900, rascunho_kv=funcoes) as pg:
        conta = _Contador(pg)
        apag.passo(pg, 'pecas')
        # o botao desligado (as familias por confirmar): nem pedido, nem a tecla
        assert not _ligado(pg)
        assert pg.evaluate('() => getComputedStyle(document.getElementById("tecla-salvar")).display') == 'none'
        _soltar_foco(pg)
        assert conta.depois_de() == 0
        conta.parar()
        apag.confirmar_familias(pg)
        conta = _Contador(pg)
        # a tecla aparece colada no botao, e o botao segue com o texto dele
        tecla = pg.evaluate(amol.JS_CAIXA, '#tecla-salvar')
        botao = pg.evaluate(amol.JS_CAIXA, '#salvar-seguir')
        assert tecla[2] <= botao[0] and botao[0] - tecla[2] <= 16, (tecla, botao)  # numero-neutro: o espaco do grupo
        assert pg.evaluate('() => document.getElementById("salvar-seguir").textContent') == 'Salvar e seguir'
        # a tecla cabe no rodape das janelas do Duda, sem cobrir nada e sem rolagem lateral
        for largura, altura in amol.JANELAS:
            apag.redimensionar(pg, largura, altura)
            amol.conferir_rodape(pg.evaluate(amol.JS_RODAPE), largura, altura)
            assert pg.evaluate('() => getComputedStyle(document.getElementById("tecla-salvar")).display') != 'none'
        apag.redimensionar(pg, 1600, 900)

        # o Enter sem foco: um pedido, recusado, e o motivo aparece no rodape como no clique
        _soltar_foco(pg)
        assert conta.depois_de() == 1
        assert apag.legivel_perto_do_salvar(pg) == 'ok'
        assert MOTIVO in pg.evaluate('() => document.getElementById("aviso-acoes").textContent')
        # o Enter no proprio botao: o do botao vale, e sai um pedido so
        pg.focus('#salvar-seguir')
        assert conta.depois_de() == 1

        # conferindo: o segundo Enter nao manda outro pedido, e a tecla sai
        conta.segurar = True
        _soltar_foco(pg)
        n = len(conta.pedidos)
        pg.keyboard.press('Enter')
        apag.esperar(pg, '() => document.getElementById("salvar-seguir").getAttribute("aria-busy") === "true" '
                        '? "1" : ""', teto_s=10)
        apag.ate_que(pg, lambda: len(conta.pedidos) > n, teto_s=10)
        assert len(conta.pedidos) == n + 1
        assert pg.evaluate('() => getComputedStyle(document.getElementById("tecla-salvar")).display') == 'none'
        n = len(conta.pedidos)
        _soltar_foco(pg)
        pg.keyboard.press('Enter')
        # o botao conferindo fica desligado, e o Enter volta sem clique (tela.js, ligarEnterDoSalvar); o pedido que
        # saisse sairia no mesmo clique e chegaria a rota nestes quadros
        apag.quadros(pg)
        assert len(conta.pedidos) == n
        conta.segurar = False
        conta.soltar()
        apag.esperar(pg, '() => document.getElementById("salvar-seguir").getAttribute("aria-busy") === "true" '
                        '? "" : "1"', teto_s=10)

        # com tecla junto
        for tecla_junto in ('Control+Enter', 'Shift+Enter', 'Alt+Enter'):
            _soltar_foco(pg)
            assert _ligado(pg)
            assert conta.depois_de(tecla_junto) == 0, tecla_junto

        # a lista do que falta aberta
        apag.clicar(pg, '#faltam')
        _soltar_foco(pg)
        assert conta.depois_de() == 0
        apag.clicar(pg, '#faltam')
        # o painel "Como editar" aberto
        assert pg.evaluate('() => !document.getElementById("barra-edicao").hidden')
        apag.clicar(pg, '#ed-ajuda')
        _soltar_foco(pg)
        assert conta.depois_de() == 0
        apag.clicar(pg, '#ed-ajuda-fechar')
        # uma janela aberta (Ver grande), com o foco no titulo dela
        pg.evaluate('() => { const d = document.getElementById("ver-grande"); d.showModal(); '
                    'document.getElementById("ver-grande-titulo").focus(); }')
        assert conta.depois_de() == 0
        pg.evaluate('() => document.getElementById("ver-grande").close()')
        # a aba do passo
        assert _ligado(pg)
        pg.focus('#passos [data-passo=pecas]')
        assert conta.depois_de() == 0
        # os campos: a busca das camadas, o campo dos formatos escritos
        apag.passo(pg, 'funcoes')
        pg.focus('#arvore-busca')
        assert conta.depois_de() == 0
        apag.passo(pg, 'lido')
        # F6 (1.3): o job tem formatos, entao a caixa dos formatos escritos fica fechada atras do link; o DA a abre
        assert pg.evaluate('() => document.getElementById("digitados").hidden') is True
        pg.evaluate('() => document.getElementById("digitados-abrir").click()')
        assert pg.evaluate('() => document.activeElement.id') == 'digitados-campo'
        pg.focus('#digitados-campo')
        assert conta.depois_de() == 0
        # o palco: o elemento em foco (o Enter escolhe o elemento) e o campo Tamanho dele
        apag.passo(pg, 'pecas')
        assert _ligado(pg)
        pg.focus('#palco .rotulo[data-elemento]')
        assert conta.depois_de() == 0
        assert pg.evaluate('() => !!document.querySelector("#palco .rotulo.selecionado")')
        assert _ligado(pg)
        pg.focus('#ed-tamanho')
        assert conta.depois_de() == 0
        assert pg.evaluate('() => document.activeElement.id') == 'ed-tamanho'
        # revisao da 0.13.0: o editor de texto e o controle da quebra abertos, com o foco solto (o clique numa parte da
        # tela sem foco, o controle redesenhado): o Enter e deles, nenhum pedido sai, e a tecla sai junto
        pg.keyboard.press('Escape')
        pg.focus('#palco .rotulo[aria-keyshortcuts=F2]')
        pg.keyboard.press('Enter')
        apag.quadros(pg)
        abertos = 0
        for botao, painel, fechar in (('#ed-texto', 'editor-texto', '#ed-texto-cancelar'),
                                      ('#ed-quebra', 'editor-quebra', '#ed-quebra-fechar')):
            if pg.evaluate('b => document.querySelector(b).disabled', botao):
                continue
            apag.clicar(pg, botao)
            apag.esperar(pg, f'() => document.getElementById("{painel}").hidden ? "" : "1"', teto_s=10)
            assert _ligado(pg)
            _soltar_foco(pg)
            assert pg.evaluate('() => getComputedStyle(document.getElementById("tecla-salvar")).display') == 'none'
            assert conta.depois_de() == 0, painel
            assert not pg.evaluate(f'() => document.getElementById("{painel}").hidden'), painel
            apag.clicar(pg, fechar)
            apag.esperar(pg, f'() => document.getElementById("{painel}").hidden ? "1" : ""', teto_s=10)
            abertos += 1
        assert abertos >= 1
        conta.parar()

        # sem o contador: o Enter abre a mesma janela do clique, e o Enter dentro dela nao confirma
        pg.keyboard.press('Escape')
        _soltar_foco(pg)
        apag.esperar(pg, '() => document.getElementById("salvar-seguir").disabled ? "" : "1"', teto_s=20)
        _soltar_foco(pg)
        pg.keyboard.press('Enter')
        pg.wait_for_selector('#confirmacao[open]', timeout=60000)
        pg.keyboard.press('Enter')
        apag.quadros(pg)
        assert pg.evaluate('() => document.getElementById("confirmacao").open')
        pg.evaluate('() => document.querySelector("#confirmacao [data-resposta=nao]").click()')
        apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "cancelado" ? "1" : ""', teto_s=30)
