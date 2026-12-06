# -*- coding: utf-8 -*-
"""0.25.0 (decisao 232): a tabela de vocabulario que a pagina le uma vez, na meta vapt-vocabulario.

Criterios cobertos aqui:
  - o servidor de teste serve '/' com a meta vapt-vocabulario, com e sem escrita; o content, desescapado e lido como
    JSON, e igual a vocabulario_da_pagina.da_pagina(); pedir a pagina nao conta pedido estatico a mais (o numero vai
    ao evento tela_fechada como pedidos_estatico) e nao ha rota nova;
  - da_pagina() bate com a foto da 0.24.0 (FOTO_0240, os textos, rotulos, listas e ordens que o tela.js tinha no
    commit 66b50ab), valor a valor e na mesma ordem; os 3 textos de atos.DICAS_DA_PAGINA tambem;
  - todo V.codigos.X e V.textos.x citado no tela.js existe na tabela, e toda chave da tabela e usada;
  - os codigos do espelho dos digitados, que ficam no tela.js porque rodam a cada tecla, estao em
    specs.digitados.MENSAGENS;
  - as acoes do item de edicao, que ficam no tela.js porque rodam a cada gesto, estao em tela.edicao.ACOES;
  - nenhum texto da tabela tem travessao, "nao e X, e Y", a palavra motor, composicao ou "volta ao DA";
  - a pagina com a meta vazia mostra o selo de erro e fica com pronto='erro', sem pedir o estado.
A foto fica escrita aqui de proposito: comparar com a copia Python que agora deriva do mesmo dono nunca falharia.
Tudo sintetico."""
import html
import json
import re
import time

import pytest

import test_tela_servidor as tts
from vapt.specs import digitados
from vapt.tela import atos as ta
from vapt.tela import edicao
from vapt.tela import estado as te
from vapt.tela import estatico
from vapt.tela import servidor as ts
from vapt.tela import vocabulario_da_pagina as vp

TELA_JS = estatico.PASTA_TELA / 'tela.js'
META = re.compile(r'<meta name="vapt-vocabulario" content="([^"]*)">')
META_VAZIA = '<meta name="vapt-vocabulario" content="">'
SELO_ERRO = 'A tela não conseguiu ler o estado do job.'

# ------------------------------------------------------------------ a foto da 0.24.0 (git show 66b50ab)
# as funcoes na ordem dos botoes do passo 2 (o enum de briefing-1.json), com a classe de briefing/modelo.py CLASSES e
# o rotulo do FUNCOES do tela.js
FUNCOES_0240 = (
    ('fundo', 'base', 'fundo'),
    ('imagem', 'base', 'imagem'),
    ('sujeito', 'base', 'sujeito'),
    ('veu_de_legibilidade', 'base', 'véu de legibilidade'),
    ('grafismo', 'base', 'grafismo'),
    ('titulo', 'texto', 'título'),
    ('texto_de_apoio', 'texto', 'texto de apoio'),
    ('cta', 'texto', 'CTA'),
    ('icone_de_cta', 'marca', 'ícone de CTA'),
    ('url_ou_contato', 'texto', 'URL ou contato'),
    ('texto_legal', 'texto', 'texto legal'),
    ('informacao_de_evento', 'texto', 'informação de evento'),
    ('destaque_numerico', 'texto', 'destaque numérico'),
    ('logo_principal', 'marca', 'logo principal'),
    ('assinatura_institucional', 'marca', 'assinatura institucional'),
    ('selo', 'marca', 'selo'),
    ('logo_de_parceiro', 'marca', 'logo de parceiro'),
    ('ajuste_global', 'global', 'ajuste global'),
    ('estrutura', 'global', 'estrutura'),
    ('fora_da_peca', 'fora', 'fora da peça'),
    ('indeterminado', 'indeterminado', 'indeterminado'),
)
# o FUNCOES do tela.js, na ordem em que estava escrito
FUNCOES_DO_JS_0240 = {
    'fundo': 'fundo', 'imagem': 'imagem', 'sujeito': 'sujeito', 'veu_de_legibilidade': 'véu de legibilidade',
    'grafismo': 'grafismo', 'titulo': 'título', 'texto_de_apoio': 'texto de apoio', 'cta': 'CTA',
    'url_ou_contato': 'URL ou contato', 'texto_legal': 'texto legal', 'informacao_de_evento': 'informação de evento',
    'destaque_numerico': 'destaque numérico', 'icone_de_cta': 'ícone de CTA', 'logo_principal': 'logo principal',
    'assinatura_institucional': 'assinatura institucional', 'selo': 'selo', 'logo_de_parceiro': 'logo de parceiro',
    'ajuste_global': 'ajuste global', 'estrutura': 'estrutura', 'fora_da_peca': 'fora da peça',
    'indeterminado': 'indeterminado',
}
TEXTO_FAMILIA_SEM_SPEC = ('Um formato desta família espera a confirmação de um valor de spec. Confirme os valores '
                          'dele em Valores de spec, no passo 1, e depois confirme a família.')
TEXTO_FAMILIA_SEM_SPEC_DA_MESTRE = ('O formato da mestre desta família espera a confirmação de um valor de spec. '
                                    'Confirme os valores dele em Valores de spec, no passo 1, e depois confirme a '
                                    'família.')
TEXTO_DICA_SEM_FORMATOS = ('O job ainda não tem formato com medida em pixels. Escreva os formatos no passo 1, em '
                           'Valores de spec.')
# 0.25.1 (decisao 232, 7): a frase do que fazer no job sem formato, a mesma nos tres textos
TEXTO_ESCREVA_OS_FORMATOS = 'Escreva os formatos no passo 1, em Valores de spec.'
# os 3 textos que saem do tela.js (linhas 281, 282 e 289 da 0.24.0) e passam a viver em atos.DICAS_DA_PAGINA
DICAS_DA_PAGINA_0240 = (TEXTO_FAMILIA_SEM_SPEC, TEXTO_FAMILIA_SEM_SPEC_DA_MESTRE, TEXTO_DICA_SEM_FORMATOS)
FOTO_0240 = {
    'funcoes': [{'id': i, 'classe': c, 'rotulo': r} for i, c, r in FUNCOES_0240],
    'classes': [['base', 'Imagem e fundo'], ['texto', 'Texto'], ['marca', 'Marca'], ['global', 'Da peça inteira'],
                ['fora', 'Fora da peça'], ['indeterminado', 'Outra função']],
    'inversa_decisao_10': {'estrutura': 'fora_da_peca', 'fora_da_peca': 'estrutura'},
    'conteudo': ['titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'url_ou_contato', 'texto_legal',
                 'informacao_de_evento', 'destaque_numerico', 'logo_principal', 'assinatura_institucional', 'selo',
                 'logo_de_parceiro'],
    'funcoes_que_viajam': ['titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'destaque_numerico',
                           'informacao_de_evento', 'url_ou_contato', 'grafismo'],
    'regras': [
        {'id': 'largura', 'rotulo': 'pela largura', 'texto': 'Acompanha a largura da peça.'},
        {'id': 'altura', 'rotulo': 'pela altura', 'texto': 'Acompanha a altura da peça.'},
        {'id': 'lado_curto', 'rotulo': 'pelo lado menor', 'texto': 'Acompanha o lado menor da peça.'},
        {'id': 'lado_longo', 'rotulo': 'pelo lado maior', 'texto': 'Acompanha o lado maior da peça.'},
        {'id': 'raiz_area', 'rotulo': 'pela área', 'texto': 'Acompanha a área da peça.'},
        {'id': 'constante', 'rotulo': 'tamanho fixo', 'texto': 'Fica sempre do mesmo tamanho.'},
        {'id': 'contain', 'rotulo': 'cabe inteiro na peça', 'texto': 'Cabe inteiro na peça, sem corte.'},
        {'id': 'cover', 'rotulo': 'cobre a peça inteira', 'texto': 'Cobre a peça inteira e pode ser cortado.'},
    ],
    'tipos_de_arquivo': {'combinacoes': [['jpg'], ['png'], ['jpg', 'png']], 'na_tela': {'jpg': 'JPEG', 'png': 'PNG'}},
    'codigos': {
        'SPEC_POR_CONFIRMAR': 'spec_por_confirmar', 'MESTRE_POR_CONFIRMAR': 'mestre_por_confirmar',
        'FAMILIA_SEM_CONFIRMACAO': 'familia_sem_confirmacao', 'FORMATO_DEVOLVIDO': 'formato_devolvido',
        'QUEBRA_SEM_MEDIDA': 'quebra_sem_medida', 'QUADRO_SEM_ESCOLHA': 'quadro_sem_escolha',
        'FALTA_SENTIDO': 'falta_sentido', 'SEM_FORMATOS': 'sem_formatos', 'PASSO_2_INCOMPLETO': 'passo_2_incompleto',
        'SITUACAO_APROVADO': 'aprovado', 'SITUACAO_SEM_DERIVACAO': 'sem_derivacao', 'TAREFA_PREPARO': 'preparo',
        'TAREFA_FEITA': 'feita',
    },
    'tarefas_vivas': ['na_fila', 'rodando'],
    'textos': {
        'copia_mudou': ('O layout copiado desta família mudou no Vapt enquanto você editava. A tela mostra agora o '
                        'que está gravado.'),
        'painel_falta_familia': 'Falta confirmar a família. Depois, clique em Salvar e seguir.',
        'dica_giro': 'Escolha o giro de cada formato no passo 1.',
        'dica_sem_familias': 'As famílias ainda não foram montadas. ',
        'dica_sem_formatos': TEXTO_DICA_SEM_FORMATOS,
        # 0.25.1: a frase que o tela.js tinha na lista das Familias (linha 3281 da 0.25.0)
        'escreva_os_formatos': TEXTO_ESCREVA_OS_FORMATOS,
        'familia_sem_spec': TEXTO_FAMILIA_SEM_SPEC,
        'familia_sem_spec_da_mestre': TEXTO_FAMILIA_SEM_SPEC_DA_MESTRE,
    },
    'marcas_da_galeria': {
        'texto_abaixo_de_8px': 'Texto pequeno', 'fundo_pouco_visivel': 'Fundo cortado',
        'grafismo_acima_da_regra': 'Grafismo grande', 'sangria_da_arte_mudou': 'Sangria muda',
        'conteudo_nao_cabe': 'Conteúdo apertado',
    },
    'marca_geral': 'Atenção',
    'alinhamentos_do_texto': {'esquerda': 'à esquerda', 'centro': 'ao centro', 'direita': 'à direita'},
    'folga_escala': 1e-4,
}
# os objetos do tela.js que a pagina percorre ou mostra em ordem: a ordem das chaves tambem e a da foto
ORDEM_DAS_CHAVES = (('tipos_de_arquivo', 'na_tela'), ('marcas_da_galeria',), ('alinhamentos_do_texto',))


def _tabela():
    """da_pagina() como a pagina a recebe: o JSON lido de volta (tuplas viram listas)."""
    return json.loads(json.dumps(vp.da_pagina(), ensure_ascii=True, separators=(',', ':')))


def textos(no):
    """Todo texto da tabela: os valores, em qualquer nivel (as chaves sao ids e codigos)."""
    if isinstance(no, str):
        return [no]
    if isinstance(no, dict):
        return [t for v in no.values() for t in textos(v)]
    if isinstance(no, (list, tuple)):
        return [t for v in no for t in textos(v)]
    return []


def _js():
    return TELA_JS.read_text(encoding='utf-8')


def _meta_da_pagina(s):
    biscoito = tts._entrar(s)
    codigo, _cab, corpo = tts._pedir(s, '/', cookie=biscoito)
    assert codigo == 200
    pagina = corpo.decode('utf-8')
    achadas = META.findall(pagina)
    assert len(achadas) == 1, achadas
    return json.loads(html.unescape(achadas[0]))


# ------------------------------------------------------------------ a meta na pagina
def test_pagina_do_servidor_so_de_leitura_leva_a_tabela_sem_pedido_estatico_a_mais():
    s = ts.ServidorTela(tts._conteudo()).iniciar()
    try:
        antes = dict(s.contagem)
        assert _meta_da_pagina(s) == _tabela()
        depois = dict(s.contagem)
        assert depois['estatico'] == antes['estatico'] == 0
        assert {k for k in depois if depois[k] != antes[k]} == {'entrar', 'pagina'}
        assert (depois['entrar'], depois['pagina']) == (1, 1)
    finally:
        s.parar()


def test_pagina_do_servidor_com_escrita_leva_a_mesma_tabela(tmp_path):
    job = tmp_path / 'job'
    (job / 'laudo').mkdir(parents=True)
    (job / 'laudo' / 'laudo.json').write_text('{"laudo": "sintetico"}', encoding='utf-8')
    s = ts.ServidorTela(tts._conteudo(), pasta=job, modo_teste=True).iniciar()
    try:
        assert s.csrf
        antes = s.contagem['estatico']
        assert _meta_da_pagina(s) == _tabela()
        assert s.contagem['estatico'] == antes
    finally:
        s.parar()


def test_tabela_nao_tem_rota_e_o_tela_html_leva_a_meta_vazia():
    servidos = estatico.arquivos()
    assert not [r for r in servidos if 'vocabulario' in r]
    assert not [r for r in ts.ROTAS if 'vocabulario' in r]
    pagina = servidos['/'][0].decode('utf-8')
    assert pagina.count(META_VAZIA) == 1
    assert pagina.index('<meta name="dsd-csrf"') < pagina.index(META_VAZIA)
    # a meta pronta e ASCII, com o JSON escapado para atributo
    meta = vp.meta()
    assert isinstance(meta, bytes) and meta.decode('ascii').startswith('<meta name="vapt-vocabulario" content="')
    assert json.loads(html.unescape(META.search(meta.decode('ascii')).group(1))) == _tabela()


# ------------------------------------------------------------------ a foto da 0.24.0
def test_tabela_bate_com_a_foto_da_0240_valor_a_valor_e_na_ordem():
    t = _tabela()
    assert list(t) and set(t) == set(FOTO_0240), sorted(set(t) ^ set(FOTO_0240))
    for chave, foto in FOTO_0240.items():
        assert t[chave] == foto, chave
    for caminho in ORDEM_DAS_CHAVES:
        a, b = t, FOTO_0240
        for k in caminho:
            a, b = a[k], b[k]
        assert list(a.items()) == list(b.items()), caminho
    assert all(set(f) == {'id', 'classe', 'rotulo'} for f in t['funcoes'])
    assert all(set(r) == {'id', 'rotulo', 'texto'} for r in t['regras'])


def test_rotulos_das_funcoes_sao_os_do_tela_js_da_0240():
    rotulos = {f['id']: f['rotulo'] for f in _tabela()['funcoes']}
    assert rotulos == FUNCOES_DO_JS_0240


def test_dicas_da_pagina_sao_os_tres_textos_do_tela_js():
    d = ta.DICAS_DA_PAGINA
    valores = list(d.values()) if isinstance(d, dict) else list(d)
    assert sorted(valores) == sorted(DICAS_DA_PAGINA_0240)


def test_job_sem_formato_diz_a_mesma_frase_nos_tres_textos():
    """0.25.1 (decisao 232, 7): a dica do rodape, a recusa do "Salvar e seguir" e o aviso curto do passo 3 dizem a
    frase de vapt.tela.estado, e a pagina poe o ponto final no curto."""
    assert te.ESCREVA_OS_FORMATOS == TEXTO_ESCREVA_OS_FORMATOS
    assert ta.DICAS_DA_PAGINA['dica_sem_formatos'] == TEXTO_DICA_SEM_FORMATOS
    assert ta.MOTIVOS_DO_SALVAR['sem_formatos'] == TEXTO_DICA_SEM_FORMATOS
    assert te.CURTO_SEM_FORMATOS + '.' == TEXTO_ESCREVA_OS_FORMATOS
    assert not te.CURTO_SEM_FORMATOS.endswith('.')
    assert ta.motivo_do_salvar([{'codigo': 'sem_formatos'}]) == TEXTO_DICA_SEM_FORMATOS
    assert _tabela()['textos']['escreva_os_formatos'] == TEXTO_ESCREVA_OS_FORMATOS
    # o tela.js le a frase da tabela e poe o ponto final no curto
    js = _js()
    assert 'V.textos.escreva_os_formatos' in js
    assert "m.curto ? m.curto + '.' : m.texto" in js
    # a lista das Familias, o quarto lugar, usa a const: nenhuma copia da frase escrita a mao no js
    assert 'Escreva os formatos' not in js
    assert js.count('ESCREVA_OS_FORMATOS') >= 2


# ------------------------------------------------------------------ o tela.js e a tabela
def test_todo_codigo_e_texto_citado_existe_e_toda_chave_e_usada():
    js = _js()
    t = _tabela()
    citados_topo = set(re.findall(r'\bV\.([a-z_0-9]+)', js))
    citados_codigos = set(re.findall(r'\bV\.codigos\.([A-Za-z_0-9]+)', js))
    citados_textos = set(re.findall(r'\bV\.textos\.([A-Za-z_0-9]+)', js))
    assert citados_topo and citados_codigos and citados_textos
    assert citados_topo <= set(t), sorted(citados_topo - set(t))
    assert citados_codigos <= set(t['codigos']), sorted(citados_codigos - set(t['codigos']))
    assert citados_textos <= set(t['textos']), sorted(citados_textos - set(t['textos']))
    assert set(t) <= citados_topo, sorted(set(t) - citados_topo)
    assert set(t['codigos']) <= citados_codigos, sorted(set(t['codigos']) - citados_codigos)
    assert set(t['textos']) <= citados_textos, sorted(set(t['textos']) - citados_textos)


def test_tela_js_le_a_meta_e_sai_sem_ela():
    js = _js()
    assert 'meta[name="vapt-vocabulario"]' in js
    # a leitura vem logo depois de const raiz, antes de qualquer constante que leia V
    i_raiz = js.index('const raiz = document.documentElement;')
    i_meta = js.index('meta[name="vapt-vocabulario"]')
    i_v = re.search(r'\bV\.[a-z]', js).start()
    assert i_raiz < i_meta < i_v
    # o tela.js nao copia mais as tabelas
    for copia in (r"const FUNCOES = \{[^}]*:\s*'", r"const REGRAS = \{[^}]*:\s*'", r"const REGRAS_TEXTO = \{[^}]*:\s*'",
                  r"const MARCAS = \{[^}]*:\s*'", r"const CLASSES_FUNCAO = \[\s*\[", r"const SITUACOES = \{"):
        assert not re.search(copia, js), copia
    for literal in ("'spec_por_confirmar'", "'mestre_por_confirmar'", "'familia_sem_confirmacao'",
                    "'formato_devolvido'", "'quebra_sem_medida'", "'quadro_sem_escolha'", "'passo_2_incompleto'",
                    "'sem_formatos'", "'sem_derivacao'", "'falta_sentido'", "'feita'", "'aprovado'", "'preparo'",
                    "'na_fila'", "'rodando'"):
        assert literal not in js, literal
    # os textos que vem da tabela nao estao mais escritos no tela.js
    for texto in FOTO_0240['textos'].values():
        assert texto.strip() not in js, texto
    # o 'parou' fica: e o valor da pagina, nunca a situacao da tarefa comparada
    assert "'parou'" in js


def test_codigos_do_espelho_dos_digitados_estao_nas_mensagens():
    js = _js()
    inicio = js.index('function interpretarFormatos(')
    fim = js.index('\n  }\n', js.index('function conferirDigitados('))
    bloco = js[inicio:fim]
    codigos = set(re.findall(r"erro\('([a-z_]+)'", bloco))
    for a, b in re.findall(r"\?\s*'([a-z_]+)'\s*:\s*'([a-z_]+)'", bloco):
        codigos |= {a, b}
    codigos |= set(re.findall(r"codigo:\s*'([a-z_]+)'", bloco))
    codigos |= set(re.findall(r"e\.codigo === '([a-z_]+)'", bloco))
    codigos |= set(re.findall(r"mensagemDigitado\(\{ codigo: '([a-z_]+)' \}", js))
    # o detector achou os codigos de hoje (a foto da 0.24.0)
    assert codigos >= {'vazio', 'texto_longo', 'nao_inteiro', 'nao_entendido', 'pequeno', 'grande',
                       'repetido_no_texto', 'ja_na_lista', 'ja_na_folha', 'demais', 'recusado'}, sorted(codigos)
    assert codigos <= set(digitados.MENSAGENS), sorted(codigos - set(digitados.MENSAGENS))


# o item de edicao no tela.js: o objeto montado ({ elemento: ..., acao: '...' }), o pedido a edicaoDe(ids, '...') e a
# comparacao da acao de um item (e, ult, desfeita ou o ultimo de f.edicoes). O acao de outros atos (formatos
# digitados, texto como imagem) fica fora
_ACAO_MONTADA = re.compile(r"\{\s*elemento:\s*[^,{}]+,\s*acao:\s*'([a-z_]+)'|\bedicaoDe\([^,()]+,\s*'([a-z_]+)'\)")
_ACAO_COMPARADA = re.compile(r"\b(?:e|ult|desfeita|edicoes\[[^\]]*\])\.acao\s*[!=]==\s*'([a-z_]+)'")


def test_acoes_de_edicao_do_tela_js_estao_em_edicao_acoes():
    js = _js()
    montadas = {a or b for a, b in _ACAO_MONTADA.findall(js)}
    comparadas = set(_ACAO_COMPARADA.findall(js))
    # as expressoes ainda acham o que o tela.js tem hoje: sem isso, o teste passaria vazio
    assert {'mover', 'escalar', 'alinhar', 'esticar', 'apagar', 'texto', 'alinhar_texto', 'devolver'} <= montadas, \
        sorted(montadas)
    assert {'mover', 'escalar', 'apagar', 'caixa', 'esticar', 'texto', 'alinhar_texto'} <= comparadas, sorted(comparadas)
    assert (montadas | comparadas) <= set(edicao.ACOES), sorted((montadas | comparadas) - set(edicao.ACOES))


# ------------------------------------------------------------------ as varreduras de texto
def test_textos_da_tabela_sem_travessao_motor_composicao_e_volta_ao_da():
    vistos = sorted(set(textos(vp.da_pagina())))
    assert vistos
    ruins = [t for t in vistos if '—' in t or '–' in t or re.search(r'não é [^,.]{1,40}, é ', t)
             or re.search(r'\bmotor\b', t, re.I) or re.search(r'composi[cç][aã]o\b|composi[cç][oõ]es\b', t, re.I)
             or re.search(r'volta ao DA', t, re.I)]
    assert not ruins, ruins


# ------------------------------------------------------------------ a pagina sem a tabela
def test_pagina_com_a_meta_vazia_mostra_o_selo_de_erro():
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    navegador.apontar_playwright()
    with ts.ServidorTela(tts._conteudo()) as srv, sync_playwright() as pw:
        pagina, tipo = srv.estaticos['/']
        vazia = META.sub(lambda _m: META_VAZIA, pagina.decode('utf-8'), count=1).encode('utf-8')
        assert META_VAZIA.encode('ascii') in vazia
        srv.estaticos['/'] = (vazia, tipo)
        nav = pw.chromium.launch(headless=True, args=list(navegador.ARGUMENTOS))
        try:
            pg = nav.new_context().new_page()
            try:
                pg.goto(srv.url_entrada, wait_until='commit')
            except Exception:  # noqa: BLE001 - o 204 nao completa a navegacao
                pass
            pg.goto(srv.url_pagina, wait_until='load')
            fim = time.monotonic() + 20  # numero-neutro: teto da espera do teste
            while pg.evaluate('() => document.documentElement.dataset.pronto || ""') != 'erro':
                assert time.monotonic() < fim, pg.evaluate('() => document.body.innerText')
                time.sleep(0.1)  # numero-neutro: intervalo do teste
            assert pg.evaluate('() => document.getElementById("selo").textContent') == SELO_ERRO
            # sem a tabela, a pagina nao chega a pedir o estado
            assert srv.contagem['estado'] == 0
        finally:
            nav.close()
