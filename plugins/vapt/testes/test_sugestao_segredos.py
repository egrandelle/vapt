# -*- coding: utf-8 -*-
"""Detector de segredos: padroes do registro, normalizacao, achado sem trecho e arquivo do DA."""
import json
from pathlib import Path

import pytest

from vapt import contratos, limites, segredos
from apoio.sugestao import segredos_falsos, valor_rotulado

NOME_ROTULADO = 'valor rotulado como segredo'


def _nomes_no_registro():
    return {item['nome'] for item in limites.valor('segredos.padroes')}


def test_padroes_vem_do_registro_e_compilam():
    det = segredos.Detector()
    assert {p.nome for p in det.padroes} == _nomes_no_registro()
    assert limites.efeito('segredos.padroes') == 'reprova'


@pytest.mark.parametrize('nome_padrao', sorted(segredos_falsos()))
def test_cada_padrao_acha_o_seu_segredo_em_nome_e_em_texto(nome_padrao):
    if nome_padrao not in _nomes_no_registro():
        pytest.skip('padrao %r ainda nao esta no registro' % nome_padrao)
    segredo = segredos_falsos()[nome_padrao]
    det = segredos.Detector()
    for texto in ('Camada ' + segredo, 'Linha 1\nchave=' + segredo + '\nLinha 3'):
        nomes = [n for n, _ in det.procurar(texto)]
        assert nome_padrao in nomes


def test_caractere_invisivel_no_meio_nao_esconde_o_segredo():
    segredo = segredos_falsos()['chave de acesso da AWS']
    escondido = segredo[:6] + '​' + segredo[6:]
    assert segredos.Detector().tem_segredo('Camada ' + escondido)


@pytest.mark.parametrize('texto', [
    'Promoção da semana', 'Até 50% de desconto no app', 'R$ 19,90 à vista', 'www.exemplo.com.br/promo',
    'Logo principal', 'Camada 12 cópia 3', 'a' * 64, '0123456789abcdef' * 4, 'Senha do Wi-Fi na recepção',
    'token', 'sk-curto', 'AKIA123',
])
def test_textos_comuns_nao_disparam(texto):
    assert segredos.Detector().procurar(texto) == []


def test_achado_nunca_guarda_o_trecho():
    segredo = segredos_falsos()['chave da OpenAI']
    achado = segredos.Detector().achado_em('camada', 7, {'nome': 'x ' + segredo, 'textos': ['nada']})
    assert achado is not None and achado.layer_id == 7 and achado.campos == {'nome'}
    texto = json.dumps(achado.para_json(), ensure_ascii=False)
    assert segredo not in texto and segredo[:12] not in texto
    assert achado.entropia_bits and achado.entropia_bits > 1


def test_entropia():
    assert segredos.entropia_bits('') == 0.0
    assert segredos.entropia_bits('aaaa') == 0.0
    assert segredos.entropia_bits('abcd') == pytest.approx(2.0)


def test_padrao_mal_formado_da_erro_claro():
    with pytest.raises(segredos.ErroPadrao, match='nao compila'):
        segredos.compilar([{'nome': 'ruim', 'regex': '('}])
    with pytest.raises(segredos.ErroPadrao, match='precisa de'):
        segredos.compilar([{'nome': 'sem regex'}])


def test_rotulado_com_alta_entropia_quando_estiver_no_registro():
    if NOME_ROTULADO not in _nomes_no_registro():
        pytest.skip('o padrao %r aguarda o integrador (pendencia do registro)' % NOME_ROTULADO)
    det = segredos.Detector()
    assert NOME_ROTULADO in [n for n, _ in det.procurar('Camada ' + valor_rotulado())]
    assert not det.procurar('Senha: escreva aqui')


def test_gravar_bloqueios_junta_e_valida(tmp_path):
    falsos = segredos_falsos()
    det = segredos.Detector()
    a1 = det.achado_em('camada', 3, {'nome': falsos['token do GitHub']})
    a2 = det.achado_em('camada', 3, {'textos': [falsos['token JWT']]})
    a3 = det.achado_em('camada', 9, {'nome': falsos['chave privada']})
    assert segredos.gravar_bloqueios(tmp_path, [], comando='x') is None
    caminho = segredos.gravar_bloqueios(tmp_path, [a1, a3], comando='ler')
    segredos.gravar_bloqueios(tmp_path, [a2], comando='ler')
    dados = contratos.ler(caminho, 'segredos-bloqueados/1')
    assert dados['total'] == 2
    por_id = {b['layer_id']: b for b in dados['bloqueios']}
    assert por_id[3]['campos'] == ['nome', 'textos']
    assert set(por_id[3]['padroes']) == {'token do GitHub', 'token JWT'}
    bruto = caminho.read_text(encoding='utf-8')
    for s in falsos.values():
        assert s not in bruto


def test_linhas_para_o_da_nao_mostram_o_trecho():
    segredo = segredos_falsos()['chave do Stripe']
    achado = segredos.Detector().achado_em('camada', 4, {'nome': segredo})
    linhas = segredos.linhas_para_o_da([achado])
    assert len(linhas) == 1 and 'camada 4' in linhas[0].lower() and segredo not in linhas[0]
    assert chr(0x2014) not in linhas[0] and chr(0x2013) not in linhas[0]


# ------------------------------------------------------------------ o comportamento publico, linha a linha
def test_nomes_e_caminho_do_arquivo_do_da():
    assert segredos.ID_PADROES == 'segredos.padroes'
    assert segredos.CONTRATO_BLOQUEIOS == 'segredos-bloqueados/1'
    assert segredos.ARQUIVO_BLOQUEIOS == Path('sugestoes') / 'segredos-bloqueados.json'
    assert segredos.ARQUIVO_BLOQUEIOS.as_posix() == 'sugestoes/segredos-bloqueados.json'


def test_padroes_do_registro_sao_lidos_uma_vez_por_processo():
    segredos.padroes_do_registro.cache_clear()
    primeiro = segredos.padroes_do_registro()
    assert segredos.padroes_do_registro() is primeiro
    info = segredos.padroes_do_registro.cache_info()
    assert (info.misses, info.hits) == (1, 1)
    assert isinstance(primeiro, tuple) and primeiro
    assert all(isinstance(p, segredos.Padrao) for p in primeiro)
    assert segredos.Detector().padroes is primeiro
    assert segredos.detector_padrao().padroes is primeiro


def test_detector_aceita_itens_do_registro_e_padroes_prontos():
    itens = [{'nome': 'um', 'regex': 'abc+'}, {'nome': 'dois', 'regex': r'x(?P<valor>\d+)'}]
    do_registro = segredos.Detector(itens)
    assert [p.nome for p in do_registro.padroes] == ['um', 'dois']
    prontos = segredos.Detector(segredos.compilar(itens))
    assert [p.nome for p in prontos.padroes] == ['um', 'dois']
    assert segredos.Detector([]).padroes == ()
    assert do_registro.procurar('xx abcc x1234') == [('dois', segredos.entropia_bits('1234')),
                                                     ('um', segredos.entropia_bits('abcc'))]


def test_procurar_so_olha_texto_e_nunca_devolve_o_trecho():
    det = segredos.Detector([{'nome': 'um', 'regex': 'segredo'}])
    for nao_texto in (None, '', 12, b'segredo', ['segredo']):
        assert det.procurar(nao_texto) == []
        assert det.tem_segredo(nao_texto) is False
    assert det.procurar('um segredo') == [('um', segredos.entropia_bits('segredo'))]
    assert det.tem_segredo('um segredo') is True


def test_normalizar_tira_largura_zero_e_aplica_nfkc():
    assert segredos.normalizar('a\u200bb\u00adc\ufeff') == 'abc'
    assert segredos.normalizar('\uff21\uff22\uff11') == 'AB1'
    det = segredos.Detector([{'nome': 'um', 'regex': 'AB1'}])
    assert [n for n, _ in det.procurar('\uff21\uff22\uff11')] == ['um']


def test_achado_junta_e_serializa_sem_trecho():
    a = segredos.Achado(origem='camada', layer_id=2, campos={'nome'}, padroes={'p1'}, entropia_bits=1.23456)
    a.juntar(segredos.Achado(origem='camada', layer_id=2, campos={'textos'}, padroes={'p2'}, entropia_bits=3.14159))
    a.juntar(segredos.Achado(origem='camada', layer_id=2, campos={'textos'}, padroes={'p2'}))
    assert a.para_json() == {'origem': 'camada', 'layer_id': 2, 'campos': ['nome', 'textos'],
                             'padroes': ['p1', 'p2'], 'entropia_bits': 3.142}
    sem_medida = segredos.Achado(origem='quadro')
    assert sem_medida.para_json() == {'origem': 'quadro', 'layer_id': None, 'campos': [], 'padroes': [],
                                      'entropia_bits': None}


def test_achado_em_varre_campos_e_listas_e_devolve_none_sem_achado():
    det = segredos.Detector([{'nome': 'um', 'regex': 'segredo'}])
    assert det.achado_em('camada', 1, {'nome': 'limpo', 'textos': ['limpo', 'outro']}) is None
    achado = det.achado_em('fonte', None, {'nome': 'segredo', 'textos': ['a', 'um segredo'], 'arquivo': ('x',)})
    assert (achado.origem, achado.layer_id, achado.campos, achado.padroes) == ('fonte', None, {'nome', 'textos'},
                                                                              {'um'})


def test_gravar_bloqueios_sem_pasta_ou_sem_achado_nao_grava(tmp_path):
    achado = segredos.Achado(origem='camada', layer_id=1, campos={'nome'}, padroes={'p'})
    assert segredos.gravar_bloqueios(None, [achado]) is None
    assert segredos.gravar_bloqueios(tmp_path, []) is None
    assert segredos.gravar_bloqueios(tmp_path, None) is None
    assert not (tmp_path / 'sugestoes').exists()


def test_gravar_bloqueios_grava_no_caminho_do_da_na_ordem_e_junta_o_que_ja_estava(tmp_path):
    a = segredos.Achado(origem='quadro', layer_id=None, campos={'o_que_fazer'}, padroes={'q'})
    b = segredos.Achado(origem='camada', layer_id=9, campos={'nome'}, padroes={'p'}, entropia_bits=2.0)
    c = segredos.Achado(origem='camada', layer_id=3, campos={'textos'}, padroes={'p'}, entropia_bits=1.0)
    caminho = segredos.gravar_bloqueios(tmp_path, [a, b, c], comando='ler')
    assert caminho == tmp_path / 'sugestoes' / 'segredos-bloqueados.json'
    dados = json.loads(caminho.read_text(encoding='utf-8'))
    assert list(dados) == ['esquema', 'atualizado_em', 'ultimo_comando', 'total', 'bloqueios']
    assert (dados['esquema'], dados['ultimo_comando'], dados['total']) == ('segredos-bloqueados/1', 'ler', 3)
    assert [(x['origem'], x['layer_id']) for x in dados['bloqueios']] == [('camada', 3), ('camada', 9),
                                                                          ('quadro', None)]
    mais = segredos.Achado(origem='camada', layer_id=3, campos={'nome'}, padroes={'r'}, entropia_bits=5.5)
    segredos.gravar_bloqueios(tmp_path, [mais], comando='pacote')
    dados = json.loads(caminho.read_text(encoding='utf-8'))
    assert (dados['ultimo_comando'], dados['total']) == ('pacote', 3)
    tres = dados['bloqueios'][0]
    assert (tres['campos'], tres['padroes'], tres['entropia_bits']) == (['nome', 'textos'], ['p', 'r'], 5.5)


def test_gravar_bloqueios_refaz_do_zero_quando_o_arquivo_anterior_nao_se_le(tmp_path):
    caminho = tmp_path / segredos.ARQUIVO_BLOQUEIOS
    caminho.parent.mkdir(parents=True)
    caminho.write_text('{"esquema": "outro/1"}', encoding='utf-8')
    achado = segredos.Achado(origem='camada', layer_id=4, campos={'nome'}, padroes={'p'})
    assert segredos.gravar_bloqueios(tmp_path, [achado]) == caminho
    dados = contratos.ler(caminho, 'segredos-bloqueados/1')
    assert dados['total'] == 1 and dados['ultimo_comando'] is None
    assert dados['bloqueios'][0]['layer_id'] == 4


def test_gravar_bloqueios_nao_muda_o_achado_de_quem_chamou(tmp_path):
    achado = segredos.Achado(origem='camada', layer_id=4, campos={'nome'}, padroes={'p'})
    segredos.gravar_bloqueios(tmp_path, [achado])
    segredos.gravar_bloqueios(tmp_path, [segredos.Achado(origem='camada', layer_id=4, campos={'textos'},
                                                         padroes={'q'})])
    assert (achado.campos, achado.padroes) == ({'nome'}, {'p'})


def test_linhas_para_o_da_dizem_onde_e_qual_padrao():
    a = segredos.Achado(origem='camada', layer_id=4, campos={'textos', 'nome'}, padroes={'chave B', 'chave A'})
    b = segredos.Achado(origem='quadro', layer_id=None, campos={'o_que_fazer', 'campo_novo'}, padroes={'p'})
    assert segredos.linhas_para_o_da([a, b]) == [
        'A camada 4 tem um trecho parecido com chave A, chave B (no nome, no texto). Esse conteúdo não vai para o '
        'Claude. Confira o PSD e apague o segredo, se for o caso.',
        'Um item do job tem um trecho parecido com p (campo_novo, na orientação do motor). Esse conteúdo não vai '
        'para o Claude. Confira o PSD e apague o segredo, se for o caso.']
    assert segredos.linhas_para_o_da([]) == []
