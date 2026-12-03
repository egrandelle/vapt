# -*- coding: utf-8 -*-
"""O painel segue a regra do render para a familia nao confirmada (03/12, decisao do Duda).

Na 0.20.3 o render passou a pular o formato de familia sem confirmacao (vapt.render.execucao.sem_familia_confirmada),
mas o painel ainda dizia "O layout esta pronto. Falta o render." e contava o formato no botao "Renderizar todos". Agora
o formato que o render pula nao pede render no painel, sai dos afetados (a conta e a lista do "Renderizar todos") e diz
"Falta confirmar a familia. Depois, clique em Salvar e seguir.". A regra e a mesma funcao do render, com o briefing e a
derivacao ja lidos na montagem do painel (nada e lido de novo por formato). As excecoes do render valem: a confirmacao
do modo de teste e o briefing sem as familias da tela renderizam, e pedem render no painel.

Depois da revisao (decisoes-v1.md, n 225, respostas 6 e 7 do Duda, 03/12): o formato de familia sem confirmacao que ja
tinha render em dia, ou ja estava aprovado, tambem diz "Falta confirmar a familia" e nao deixa aprovar (antes mostrava
"O render esta em dia. Confira o arquivo final e aprove." com o Aprovar ligado). A situacao e familia_sem_confirmacao,
com o rotulo proprio "Falta confirmar a familia" no lugar de "Layout pronto", "Render desatualizado", "Renderizado" ou
"Aprovado". A aprovacao gravada fica suspensa, sem sair do registro, e vale de novo com a familia confirmada. O clique
em Aprovar recusa o formato com a mesma frase, nunca com a de render novo.

O job e o sintetico de test_tela_salvar, com as fixtures de test_render_familia_sem_confirmacao."""
import pytest

import test_confirmacao_da_galeria as tcg
import test_render_familia_sem_confirmacao as trf
from test_render_familia_sem_confirmacao import sem_familia  # noqa: F401  (a fixture do job com a familia de antes)
from test_tela_salvar import job, modelo  # noqa: F401  (as fixtures do job sintetico)
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.entrega import nucleo_aprovar
from vapt.render import execucao
from vapt.tela import ato_aprovar as taa
from vapt.tela import estado as te
from vapt.tela import tarefas as tt

IDS = trf.IDS
TEXTO = 'Falta confirmar a família. Depois, clique em Salvar e seguir.'
ROTULO = 'Falta confirmar a família'
SEM_FAMILIA = 'familia_sem_confirmacao'


def _linhas(painel):
    return {x['id']: x for x in painel['formatos']}


# ------------------------------------------------------------------ o painel e o render dizem o mesmo
def test_formato_sem_familia_nao_pede_render_nem_entra_no_renderizar_todos(sem_familia):
    job, fora, dentro = sem_familia
    painel = te.painel_dos_formatos(job)
    linhas = _linhas(painel)
    for fid in fora:
        x = linhas[fid]
        assert x['pede_render'] is False, x
        assert x['motivo'] == TEXTO, x
        assert x['motivo'] != te.MOTIVOS_DO_PAINEL['derivado']
        # n 225 (resposta 7): o rotulo proprio, nunca "Layout pronto"
        assert (x['situacao'], x['rotulo'], x['pode_aprovar']) == (SEM_FAMILIA, ROTULO, False), x
        assert fid not in painel['afetados']
        trf._sem_proibido(x['motivo'])
    # os da familia confirmada (no modo de teste, que o render aceita) seguem pedindo render
    for fid in dentro:
        if linhas[fid]['situacao'] in te.PEDEM_RENDER:
            assert linhas[fid]['pede_render'] is True and fid in painel['afetados'], linhas[fid]
    assert painel['afetados']
    # a conta do "Renderizar todos" e exatamente o que o render faz
    assert painel['afetados'] == [fid for fid in IDS if fid in painel['afetados']
                                  and not execucao.sem_familia_confirmada(job, fid)]
    assert not any(execucao.sem_familia_confirmada(job, fid) for fid in painel['afetados'])


def test_job_de_antes_sem_derivar_nao_tem_formato_para_renderizar(job, modelo):
    """O job gravado antes da 0.19.4: as familias do briefing nao valem mais, mesmo com a derivacao confirmada. O
    render pula todos, e o "Renderizar todos" fica sem formato."""
    tcg._salvo(job, modelo)
    tcg._de_antes(job)
    painel = te.painel_dos_formatos(job)
    assert painel['afetados'] == []
    derivados = [x for x in painel['formatos'] if x['situacao'] != 'sem_derivacao']
    assert derivados
    assert all(x['motivo'] == TEXTO and x['pede_render'] is False for x in derivados), derivados


def test_briefing_sem_familias_da_tela_pede_render_como_antes(job, modelo):
    """A excecao do render: o briefing sem composicoes (o modo de teste sem as familias da tela) renderiza."""
    nd.derivar(job)
    assert mb.ler(job).get('composicoes') is None
    painel = te.painel_dos_formatos(job)
    assert painel['afetados']
    for x in painel['formatos']:
        assert x['motivo'] != TEXTO, x
        if x['situacao'] in te.PEDEM_RENDER:
            assert x['pede_render'] is True and x['id'] in painel['afetados'], x


def test_painel_nao_le_o_briefing_nem_a_derivacao_de_novo_por_formato(sem_familia, monkeypatch):
    """O painel e montado muitas vezes: a regra recebe o briefing e a derivacao que a montagem ja leu."""
    job, fora, _dentro = sem_familia
    original = execucao.sem_familia_confirmada
    chamadas = []

    def conferida(pasta, formato, **k):
        assert k.get('briefing', execucao._LER) is not execucao._LER, formato
        assert k.get('derivacao', execucao._LER) is not execucao._LER, formato
        chamadas.append(formato)
        return original(pasta, formato, **k)

    def sem_leitura(*_a, **_k):
        raise AssertionError('o painel leu a derivacao de novo')
    monkeypatch.setattr(execucao, 'sem_familia_confirmada', conferida)
    monkeypatch.setattr('vapt.entrega.portao.proposta_sem_confirmacao', sem_leitura)
    painel = te.painel_dos_formatos(job)
    assert set(fora) <= set(chamadas)
    assert not set(fora) & set(painel['afetados'])


# ------------------------------------------------------------------ a situacao de cada caso
# n 225 (respostas 6 e 7 do Duda): todo formato com layout de familia sem confirmacao fica em familia_sem_confirmacao,
# com o rotulo proprio, sem pedir render e sem deixar aprovar, tambem com o render em dia e ja aprovado. Antes, a
# situacao ficava (derivado, desatualizado, pede_render) e o render em dia e o aprovado nao mudavam
@pytest.mark.parametrize('aprov, em_dia, tem_render, parada, situacao', [
    ({}, False, False, None, 'derivado'),
    ({}, False, True, None, 'desatualizado'),
    ({}, False, False, 'parado', 'pede_render'),
    ({}, True, True, None, 'renderizado'),
    ({'situacao': 'aprovado'}, True, True, None, 'aprovado'),
    ({'situacao': 'aprovado'}, False, True, None, 'aprovado'),
])
def test_familia_sem_confirmacao_tem_situacao_e_rotulo_proprios(aprov, em_dia, tem_render, parada, situacao):
    antes = te._situacao_do_formato(True, aprov, em_dia, tem_render, parada)
    assert antes[0] == situacao
    depois = te._situacao_do_formato(True, aprov, em_dia, tem_render, parada, sem_familia=True)
    assert depois == (SEM_FAMILIA, False, TEXTO)
    assert te.ROTULOS_DA_SITUACAO[depois[0]] == ROTULO and te.MOTIVOS_DO_PAINEL[depois[0]] == TEXTO
    assert te.FALTA_CONFIRMAR_A_FAMILIA == TEXTO


@pytest.mark.parametrize('em_dia', [False, True])
def test_aprovacao_caida_sem_familia_diz_a_queda_e_manda_confirmar(em_dia):
    aprov = {'situacao': 'caiu', 'motivos': ['O briefing mudou.']}
    s, pede, motivo = te._situacao_do_formato(True, aprov, em_dia, True, None, sem_familia=True)
    assert (s, pede) == (SEM_FAMILIA, False)
    # n 225: com o render em dia tambem (antes: "aprove de novo", e o aprovar recusava)
    assert motivo == 'O briefing mudou. ' + TEXTO


def test_formato_sem_layout_nao_muda():
    args = (False, {}, False, False, None)
    assert te._situacao_do_formato(*args, sem_familia=True) == te._situacao_do_formato(*args)


# ------------------------------------------------------------------ o painel depois da subida: avisar e travar
def _aprovados(fids):
    """nucleo_aprovar.situacao com os formatos fids aprovados (o registro gravado, como antes da subida)."""
    original = nucleo_aprovar.situacao

    def situacao(pasta, **k):
        saida = original(pasta, **k)
        for fid in fids:
            saida[fid] = {'situacao': 'aprovado', 'campos': [], 'motivos': [], 'meio': 'tela',
                          'quando': '2026-12-02T10:00:00-03:00'}
        return saida
    return situacao


def test_painel_com_render_em_dia_ou_aprovado_avisa_e_desliga_o_aprovar(sem_familia, monkeypatch):
    """O caso da subida da galeria: o formato ja renderizado (em dia) ou ja aprovado cuja familia deixou de valer.
    Antes: "O render esta em dia. Confira o arquivo final e aprove." (ou "O arquivo final esta aprovado.") com o
    Aprovar ligado. Agora: o rotulo e a frase de confirmar a familia, com o Aprovar desligado."""
    job, fora, dentro = sem_familia
    assert len(fora) >= 2 and len(dentro) >= 2, (fora, dentro)
    # o render em dia de todos: so o que _render_do_formato le do disco (o render de verdade nao roda aqui)
    monkeypatch.setattr(te, '_render_do_formato', lambda *a, **k: (True, True, None))
    aprovados = [fora[0], dentro[0]]
    monkeypatch.setattr(nucleo_aprovar, 'situacao', _aprovados(aprovados))
    painel, aprovacoes = te._painel_e_aprovacoes(job)
    linhas = _linhas(painel)
    for fid in fora:
        x = linhas[fid]
        assert (x['situacao'], x['rotulo'], x['motivo']) == (SEM_FAMILIA, ROTULO, TEXTO), x
        assert x['pode_aprovar'] is False and x['pede_render'] is False and fid not in painel['afetados'], x
        assert x['rotulo'] not in ('Layout pronto', 'Render desatualizado', 'Renderizado', 'Aprovado'), x
        trf._sem_proibido(x['motivo'])
    # a familia confirmada (no modo de teste, que o render aceita) segue como antes
    assert (linhas[dentro[0]]['situacao'], linhas[dentro[0]]['pode_aprovar']) == ('aprovado', False)
    assert (linhas[dentro[1]]['situacao'], linhas[dentro[1]]['pode_aprovar']) == ('renderizado', True)
    # a aprovacao do formato de familia sem confirmacao fica suspensa: o registro segue (a medida da aprovacao diz
    # aprovado), e o painel nao deixa aprovar nem diz aprovado
    assert aprovacoes[fora[0]]['situacao'] == 'aprovado'
    # com a familia confirmada de novo (e o layout igual), a aprovacao vale de novo, sem clique novo
    monkeypatch.setattr(execucao, 'sem_familia_confirmada', lambda *a, **k: False)
    linhas = _linhas(te.painel_dos_formatos(job))
    assert (linhas[fora[0]]['situacao'], linhas[fora[0]]['rotulo']) == ('aprovado', 'Aprovado')
    assert (linhas[fora[1]]['situacao'], linhas[fora[1]]['pode_aprovar']) == ('renderizado', True)


def test_painel_nao_apaga_o_registro_da_aprovacao(sem_familia, monkeypatch):
    """A suspensao e so no painel: a montagem nao grava nada no job (nem tira a aprovacao do registro)."""
    job, _fora, _dentro = sem_familia
    monkeypatch.setattr(te, '_render_do_formato', lambda *a, **k: (True, True, None))
    antes = {p: p.read_bytes() for p in job.rglob('*') if p.is_file()}
    te.painel_dos_formatos(job)
    assert {p: p.read_bytes() for p in job.rglob('*') if p.is_file()} == antes


# ------------------------------------------------------------------ o clique em Aprovar diz o mesmo
def test_aprovar_recusa_a_familia_sem_confirmacao_com_a_frase_do_painel(sem_familia):
    """O portao do aprovar segue a regra do render: recusa o formato de familia sem confirmacao (as excecoes do
    render valem: a confirmacao do modo de teste aprova), e a janela diz a frase do painel com o formato, nunca a de
    render novo (antes: "Ele precisa de um render novo ou de um ajuste antes.")."""
    job, fora, dentro = sem_familia
    conf = nucleo_aprovar.conferir(job, fora + dentro)
    for fid in fora:
        assert SEM_FAMILIA in tcg._codigos(conf['formatos'][fid]['falhas']), fid
    for fid in dentro:
        assert SEM_FAMILIA not in tcg._codigos(conf['formatos'][fid]['falhas']), fid
    with pytest.raises(taa.ErroAtoAprovar) as e:
        taa.ato_de_aprovar(job).preparar({'formatos': fora}, tt.Tarefa(tt.TAREFA_PREPARO, fora, marcador=False))
    assert e.value.motivo == taa.MOTIVO_FALHA
    texto = tt.texto_do_motivo(e.value.motivo, e.value.resposta)
    nomes = trf._nomes(job, fora)
    assert texto.startswith('Falta confirmar a família do') and 'Depois, clique em Salvar e seguir.' in texto
    assert all(n in texto for n in nomes), texto
    assert 'render' not in texto, texto
    trf._sem_proibido(texto)


def test_frase_do_aprovar_poe_a_familia_antes_do_render():
    """O formato sem master (ou com o contrato velho) e sem a familia confirmada: a frase e a de confirmar a familia,
    porque o render novo nao sai antes dela. No singular e no plural."""
    um = tt.texto_do_motivo('formato_com_falha', {'com_falha': [
        {'id': 'a', 'nome': '300x250', 'codigos': ['contrato_desatualizado', SEM_FAMILIA, 'sem_master']}]})
    assert um == 'Falta confirmar a família do formato 300x250. Depois, clique em Salvar e seguir. Nada mudou no job.'
    varios = tt.texto_do_motivo('formato_com_falha', {'com_falha': [
        {'id': x, 'nome': x, 'codigos': [SEM_FAMILIA]} for x in ('160x320', '166x320')]})
    assert varios.startswith('Falta confirmar a família dos formatos 160x320 e 166x320. Depois, clique em Salvar e '
                             'seguir.'), varios
    for texto in (um, varios):
        assert 'render' not in texto, texto
        trf._sem_proibido(texto)
