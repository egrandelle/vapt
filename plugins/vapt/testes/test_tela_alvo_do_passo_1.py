# -*- coding: utf-8 -*-
"""C3, passo 2 (0.26.2): o "Ir" de cada item do passo 1 no "Faltam" leva ao bloco que o servidor diz.

O servidor poe o alvo (o id do bloco) e o foco (o campo, quando nao e o primeiro controle do bloco) no ir do item
(vapt.tela.estado.ir_no_lido), e a pagina so segue. A foto abaixo e o bloco de cada texto do passo 1 como a pagina o
achava pelas palavras do item, escrita a mao: o servidor tem de dar o mesmo bloco, texto a texto. O motivo da espera
das Familias no passo 1 leva o alvo do mesmo jeito, pelo texto curto que a pagina mostra no "Faltam".
Tudo sintetico: o lido montado a mao e o job sem folha de apoio.jobs_da_tela."""
import pytest

from apoio import jobs_da_tela as ajt
from apoio import pagina as apag
from vapt.tela import estado as te
from vapt.vocabulario import motivos as vmot

SPECS = 'bloco-specs'
FORMATOS = 'lido-formatos'
# (texto do item, alvo) de cada item do passo 1 que faltam() monta, com o lido de formatos e folha
FOTO = (
    (te.BLOQUEIO_DAS_FONTES, 'fontes'),
    (te.BLOQUEIO_DAS_FONTES_SEM_BOTAO, 'fontes'),
    (te.BLOQUEIO_DAS_SPECS, SPECS),
    (te.BLOQUEIO_DO_LAUDO_DAS_FONTES, 'fontes'),
    (te.BLOQUEIO_DE_FASE, None),
    (te.TEXTOS_PARADA['largura'], SPECS),
    (te.TEXTOS_PARADA['mesclagem'], None),
    (te.TEXTOS_PARADA['isolador'], None),
    ('Uma camada do PSD não pôde ser lida.', None),
    ('Um linkado espera a confirmação do arquivo.', 'lido-linkados'),
    ('Uma folha de spec tem página sem texto, e os valores dela ainda não têm botão na tela.', SPECS),
    ('Há valores de spec que esperam a sua confirmação.', SPECS),
    (te.MEDIDA_A_ESCOLHER_FALTA, SPECS),
    (te.QUADRO_SEM_ESCOLHA, 'bloco-quadros'),
    (te.GIRO_SEM_ESCOLHA, FORMATOS),
    (te.TIPO_SEM_ESCOLHA, FORMATOS),
    ('Uma fonte do PSD falta ou não confere com o arquivo enviado.', 'fontes'),
    (te.MESTRE_POR_CONFIRMAR_FALTA, SPECS),
    (te.SPEC_POR_CONFIRMAR_FALTA, SPECS),
)


def _specs(formatos=True, folhas=1):
    return {'formatos': [{'id': 'x'}] if formatos else [], 'folhas': folhas,
            'sem_formatos': '' if formatos else (te.SEM_MEDIDA_EM_PIXELS if folhas else te.SEM_FOLHA_DE_SPEC)}


@pytest.mark.parametrize('texto, alvo', FOTO, ids=[t[:30] for t, _a in FOTO])
def test_cada_texto_do_passo_1_leva_ao_bloco_da_foto(texto, alvo):
    esperado = {'passo': 'lido', 'alvo': alvo} if alvo else {'passo': 'lido'}
    assert te.ir_no_lido(texto, 'qualquer', _specs()) == esperado


def test_job_sem_formato_leva_ao_campo_dos_digitados_ou_as_specs():
    sem_folha, com_folha = _specs(formatos=False, folhas=0), _specs(formatos=False, folhas=2)
    assert te.ir_no_lido(te.SEM_FORMATOS_FALTA, te.SEM_FOLHA_DE_SPEC, sem_folha) == {
        'passo': 'lido', 'alvo': 'digitados', 'foco': 'digitados-campo'}
    assert te.ir_no_lido(te.SEM_FORMATOS_FALTA, te.SEM_MEDIDA_EM_PIXELS, com_folha) == {'passo': 'lido',
                                                                                     'alvo': SPECS}
    # o detalhe igual ao do job sem formato tambem decide, qualquer que seja o texto
    assert te.ir_no_lido('Outra frase.', te.SEM_FOLHA_DE_SPEC, sem_folha)['alvo'] == 'digitados'


def test_faltam_poe_o_alvo_so_nos_itens_do_passo_1():
    lido_ = {'bloqueios': [te.bloqueio_na_tela('fontes', {}), te.bloqueio_na_tela('outra', {})], 'paradas': [],
             'camadas_bloqueadas': [], 'linkados': [], 'quadros': [], 'fontes_que_faltam': [],
             'specs': dict(_specs(formatos=False, folhas=0), pendentes=0)}
    itens = te.faltam(lido_, {})
    assert [x['ir'] for x in itens] == [
        {'passo': 'lido', 'alvo': 'fontes'}, {'passo': 'lido'},
        {'passo': 'lido', 'alvo': 'digitados', 'foco': 'digitados-campo'}]


@pytest.mark.parametrize('codigo, alvo', [('quadro_invalido', 'bloco-quadros'), ('formato_repetido', None),
                                          ('pendente_obrigatorio', None), ('job_diferente', None),
                                          ('formato_id_reservado', None)])
def test_motivo_do_passo_1_leva_o_alvo_pelo_texto_curto(codigo, alvo):
    motivo = te.motivo_da_conferencia([{'codigo': codigo}], {'camadas': []})
    p3 = te.passo_3_na_tela('espera', motivo, False, _specs())
    assert p3['motivo'].get('alvo') == alvo
    assert 'foco' not in p3['motivo']
    assert {k: v for k, v in p3['motivo'].items() if k != 'alvo'} == motivo


def test_motivo_do_job_sem_formato_e_da_prancheta_fica_sem_alvo():
    """O "Faltam" ja tem o item do servidor para estes dois, com o alvo dele."""
    sem = te._motivo(te.MOTIVO_SEM_FORMATOS, te.SEM_FORMATOS, te.CURTO_SEM_FORMATOS, 'lido')
    quadro = te.motivo_da_conferencia([{'codigo': vmot.QUADRO_SEM_ESCOLHA}], {'camadas': []})
    for m in (sem, quadro):
        assert te.passo_3_na_tela('espera', m, False, _specs(formatos=False, folhas=0))['motivo'] == m


# ------------------------------------------------------------------ na pagina
def test_ir_do_faltam_segue_o_alvo_e_o_foco_do_servidor(base_da_tela, pw, tmp_path):
    """O job sem folha: o "Ir até aqui" do item do job sem formato rola ate o campo dos digitados e poe o foco nele,
    como o servidor manda no ir do item."""
    job, _f = ajt.copia(base_da_tela, 'sem-folha', tmp_path)
    with apag.Tela(pw, job, rascunho_kv=None) as pg:
        apag.passo(pg, 'funcoes')
        pg.evaluate('() => document.getElementById("faltam").click()')
        indice = pg.evaluate('''t => Array.from(document.querySelectorAll("#itens-faltam li"))
            .findIndex(li => (li.querySelector(".texto-item") || {}).textContent === t)''', te.SEM_FORMATOS_FALTA)
        assert indice >= 0
        pg.evaluate('i => document.querySelectorAll("#itens-faltam li")[i].querySelector("button").click()', indice)
        marca = pg.evaluate('''() => [(document.querySelector(".chegou-aqui") || {}).id || null,
            document.activeElement.id, document.getElementById("passo-lido").hidden]''')
    assert marca == ['digitados', 'digitados-campo', False], marca
