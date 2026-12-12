# -*- coding: utf-8 -*-
"""Varreduras da fonte da tela: o que so a leitura do tela.js (com o tela.html e o tela.css, quando a conferencia
pede) mostra. A seguranca da pagina, o vocabulario que o designer le, o contrato entre o tela.js e a tabela da meta
vapt-vocabulario e as contas que o tela.js guarda porque rodam a cada tecla ou gesto.

Cada teste veio do arquivo do seu comportamento (C4): o corpo e o mesmo, e a leitura passa pelo leitor unico abaixo.
O comportamento na pagina fica nos testes de Chromium de cada arquivo. Tudo sintetico."""
import ast
import re
from pathlib import Path

from apoio import vocabulario as avoc
from apoio.galeria import NOTA
from apoio.vocabulario import FOTO_0240, TEXTO_DICA_SEM_FORMATOS, TEXTO_ESCREVA_OS_FORMATOS
from vapt.derivacao import nucleo as nd
from vapt.specs import digitados
from vapt.tela import atos as ta
from vapt.tela import edicao
from vapt.tela import edicao as te_ed
from vapt.tela import estado as te
from vapt.tela import estatico
from vapt.tela import funcoes as tf
from vapt.tela import servidor as ts
from vapt.tela import vocabulario_da_pagina as vp
from vapt.vocabulario import funcoes_de_camada as vf


def _fonte(nome):
    """O leitor unico da fonte da tela, na pasta que o servidor serve."""
    return (estatico.PASTA_TELA / nome).read_text(encoding='utf-8')


def _js():
    return _fonte('tela.js')


# ------------------------------------------------------------------ seguranca e textos da fonte
def test_textos_da_tela_sem_travessao_e_sem_html_de_cliente():
    arqs = {n: _fonte(n) for n in ('tela.html', 'tela.css', 'tela.js')}
    servidos = estatico.arquivos()
    assert servidos['/'][0].decode('utf-8') == arqs['tela.html']
    assert servidos['/tela.js'][0].decode('utf-8') == arqs['tela.js']
    assert servidos['/tela.css'][0].decode('utf-8') == arqs['tela.css']
    for nome, texto in arqs.items():
        assert '—' not in texto and '–' not in texto, nome
        assert not re.search(r'não é [^,.]{1,40}, é ', texto), nome
        # nada externo: sem CDN, sem URL absoluta, sem local()
        assert not re.search(r'https?://|//[a-z0-9]', texto.replace('http://www.w3.org', '')), nome
        assert 'local(' not in texto, nome
    js = arqs['tela.js']
    for proibido in ('innerHTML', 'outerHTML', 'insertAdjacentHTML', 'document.write', 'eval(', 'new Function',
                     'setAttribute(\'on', 'srcdoc', 'method:\'POST\''):
        assert proibido not in js, proibido
    # M7a, fatia 1: um POST so, o de enviar(), sempre com o cabecalho do token CSRF (test_tela_escrita.py)
    assert js.count('method: \'POST\'') == 1 and js.count('fetch(') == 2  # numero-neutro: pedir e enviar
    assert re.search(r"method: 'POST'[^}]*\n[^}]*'X-Vapt-CSRF': csrf", js)
    html = arqs['tela.html']
    assert '<script src="/tela.js"' in html and '<style' not in html
    assert not re.search(r'<[^>]+\son[a-z]+=', html)
    for t in (te.ROTULOS.values()):
        assert '—' not in t and '–' not in t
    # 0.25.0: os textos que sairam do tela.js para a tabela da meta vapt-vocabulario
    for t in avoc.textos(vp.da_pagina()):
        assert '—' not in t and '–' not in t, t
        assert not re.search(r'não é [^,.]{1,40}, é ', t), t


def test_tela_nao_diz_volta_ao_da_e_da_nome_a_toda_funcao():
    # decisao 164: nenhum formato volta ao DA; a tela nunca diz isso ao designer. Desde a 0.25.0 os textos que a tela
    # divide com o Vapt chegam na tabela da meta vapt-vocabulario, e a varredura le a tabela tambem
    js = _js()
    tabela = vp.da_pagina()
    textos = [js, _fonte('tela.html')] + [str(v) for v in te.ROTULOS.values()]
    textos += avoc.textos(tabela)
    assert not any(re.search(r'volta ao DA', t, re.IGNORECASE) for t in textos)
    # toda funcao do briefing tem nome com acento na tela, nunca o id cru com o sublinhado trocado: os nomes vem da
    # tabela, e o tela.js nao tem mais o bloco com os literais
    from vapt.briefing import modelo as mb
    assert not re.search(r"const FUNCOES = \{[^}]*:\s*'", js)
    assert "titulo: 'título'" not in js
    rotulos = {f['id']: f['rotulo'] for f in tabela['funcoes']}
    assert set(mb.CLASSES) <= set(rotulos), sorted(set(mb.CLASSES) - set(rotulos))
    foto = {i: r for i, _classe, r in avoc.FUNCOES_0240}
    assert {i: rotulos[i] for i in mb.CLASSES} == {i: foto[i] for i in mb.CLASSES}
    assert rotulos['titulo'] == 'título'


def test_texto_da_tela_nao_fala_em_motor():
    """Quem le a tela e designer: a tela fala em "o Vapt", nunca no motor."""
    import re
    for motivo in list(te.MOTIVOS_TELA) + ['outro']:
        for n in (None, 0, 1, 4):  # numero-neutro: sem galeria, vazia, uma e quatro versoes
            assert 'motor' not in te.texto_da_devolucao(motivo, n).lower(), (motivo, n)
    html = _fonte('tela.html')
    visivel = re.sub(r'<[^>]+>', ' ', re.sub(r'<!--.*?-->', ' ', html, flags=re.S))
    assert 'motor' not in visivel.lower()
    js = _js()
    sem_comentarios = re.sub(r'/\*.*?\*/', ' ', js, flags=re.S)
    sem_comentarios = re.sub(r'(?m)^\s*//.*$|\s//\s.*$', ' ', sem_comentarios)
    textos = re.findall(r"'([^'\\]*(?:\\.[^'\\]*)*)'", sem_comentarios)
    assert not [t for t in textos if re.search(r'\bmotor\b', t, re.I)]
    assert 'data:,' not in html and 'Faltam confirmar' not in js
    # revisao do M7a: a lista do que falta e o que a tela diz quando nao abre tambem
    from vapt import tela
    devolvido = {'situacao': 'devolvido', 'devolucao': {'motivo': 'outro'}}
    # o passo 1 da revisao do M7a: sem formato (com e sem folha), a prancheta e o giro sem escolha
    for formatos, folhas in (([], 0), ([], 1), ([{'id': 'v1', 'rotacao': None}], 1)):
        lido_ = {'bloqueios': [], 'paradas': [], 'camadas_bloqueadas': [],
                 'linkados': [], 'specs': {'pendentes': 0, 'formatos': formatos, 'folhas': folhas},
                 'quadros': [{'id': 'q1', 'escolhido': False}], 'fontes_que_faltam': []}
        for n in (0, 3):  # numero-neutro: sem versoes e com tres
            for item in te.faltam(lido_, {'v1': devolvido}, {'v1': n}):
                assert not re.search(r'\bmotor\b', item['texto'] + item['detalhe'], re.I), item['texto']
    assert not [t for t in tela.O_QUE_FAZER_RECUSA.values() if re.search(r'\bmotor\b', t, re.I)]


def test_tela_chama_o_grupo_de_familia_e_nunca_de_composicao():
    """Revisao do M7a: na tela, o grupo de proporcao parecida e a familia, e cada formato dela e um arquivo; a palavra
    composicao, que dizia as duas coisas, sai do que o designer le."""
    import re
    html = _fonte('tela.html')
    sem_comentarios_html = re.sub(r'<!--.*?-->', ' ', html, flags=re.S)
    visivel = re.sub(r'<[^>]+>', ' ', sem_comentarios_html)
    rotulos = re.findall(r'(?:aria-label|title|alt)="([^"]*)"', sem_comentarios_html)
    assert not [t for t in [visivel] + rotulos if re.search(r'composi', t, re.I)]
    js = _js()
    sem_comentarios = re.sub(r'/\*.*?\*/', ' ', js, flags=re.S)
    sem_comentarios = re.sub(r'(?m)^\s*//.*$|\s//\s.*$', ' ', sem_comentarios)
    textos = re.findall(r"'([^'\\]*(?:\\.[^'\\]*)*)'", sem_comentarios)
    assert not [t for t in textos if re.search(r'composi[cç][aã]o\b|composi[cç][oõ]es\b', t, re.I)
                and ' ' in t]
    for motivo in list(te.MOTIVOS_TELA) + ['outro']:
        for n in (None, 0, 1, 4):  # numero-neutro: sem galeria, vazia, uma e quatro versoes
            assert 'composi' not in te.texto_da_devolucao(motivo, n).lower(), (motivo, n)
    assert 'composi' not in (te.PROPOSTA_DEPOIS + te.SEM_VERSOES).lower()


# ------------------------------------------------------------------ o tela.js e a tabela da meta vapt-vocabulario
def test_todo_codigo_e_texto_citado_existe_e_toda_chave_e_usada():
    js = _js()
    t = avoc.tabela()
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
    # C3 (0.26.2): a pagina decide pelo codigo da recusa. Ela recebe todos (a tabela e o dono, servidor.Recusa) e
    # cita so os que decidem alguma coisa nela
    citados_recusas = set(re.findall(r'\bV\.recusas\.([A-Za-z_0-9]+)', js))
    assert citados_recusas == {'COPIA_MUDOU', 'FORMATO_DIGITADO'}, sorted(citados_recusas)
    assert citados_recusas <= set(t['recusas']), sorted(citados_recusas - set(t['recusas']))
    assert sorted(t['recusas'].values()) == sorted(ts.CODIGOS_DA_RECUSA)


def test_pagina_decide_pelo_codigo_da_recusa_e_pelo_alvo_do_servidor():
    """C3 (0.26.2): nenhuma decisao compara o texto do motivo da recusa, e o bloco do passo 1 vem do servidor
    (vapt.tela.estado.ir_no_lido): a pagina nao procura palavras no texto do item."""
    js = _js()
    # o erro de enviar() chega como e, erro ou erroDoPedido
    assert not re.search(r'\b(?:e|erro|erroDoPedido)\.motivo\s*[!=]==', js)
    assert 'e.codigo === V.recusas.COPIA_MUDOU' in js
    assert 'function alvoDoLido' not in js and 'function comAlvo' not in js
    assert "indexOf('medida em pixels')" not in js
    assert "e.message === 'rota 403'" not in js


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
                  r"const MARCAS = \{[^}]*:\s*'", r"const CLASSES_FUNCAO = \[\s*\[", r"const SITUACOES = \{",
                  r"const FUNCOES_TEXTO = \{[^}]*:\s*'"):
        assert not re.search(copia, js), copia
    # F5 da critica da tela (S10, 0.33.0): a linha que explica cada funcao vem da tabela, sem copia no tela.js
    assert 'FUNCOES_TEXTO[f.id] = f.texto' in js
    for f in FOTO_0240['funcoes']:
        assert f['texto'] not in js, f['id']
    for literal in ("'spec_por_confirmar'", "'mestre_por_confirmar'", "'familia_sem_confirmacao'",
                    "'formato_devolvido'", "'quebra_sem_medida'", "'quadro_sem_escolha'", "'passo_2_incompleto'",
                    "'sem_formatos'", "'sem_derivacao'", "'falta_sentido'", "'feita'", "'aprovado'", "'preparo'",
                    "'na_fila'", "'rodando'"):
        assert literal not in js, literal
    # os textos que vem da tabela nao estao mais escritos no tela.js
    # (0.31.0: o painel ganhou os rotulos 'Sem layout' e 'Família confirmada'.
    # Os dois ja existiam como selos da propria pagina: SELO_SEM_LAYOUT
    # ('Sem layout ainda') e SELO_CONFIRMADA, na lista das familias. Um
    # comentario antigo tambem cita "Sem layout". Os dois selos e os
    # comentarios de bloco saem da conta.)
    js_sem_selo = js.replace("const SELO_SEM_LAYOUT = 'Sem layout ainda';", '')
    js_sem_selo = js_sem_selo.replace("const SELO_CONFIRMADA = 'Família confirmada';", '')
    js_sem_selo = re.sub(r'/\*.*?\*/', '', js_sem_selo, flags=re.S)
    for texto in FOTO_0240['textos'].values():
        assert texto.strip() not in js_sem_selo, texto
    # o 'parou' fica: e o valor da pagina, nunca a situacao da tarefa comparada
    assert "'parou'" in js


def test_job_sem_formato_diz_a_mesma_frase_nos_tres_textos():
    """0.25.1 (decisao 232, 7): a dica do rodape, a recusa do "Salvar e seguir" e o aviso curto do passo 3 dizem a
    frase de vapt.tela.estado, e a pagina poe o ponto final no curto."""
    assert te.ESCREVA_OS_FORMATOS == TEXTO_ESCREVA_OS_FORMATOS
    assert ta.DICAS_DA_PAGINA['dica_sem_formatos'] == TEXTO_DICA_SEM_FORMATOS
    assert ta.MOTIVOS_DO_SALVAR['sem_formatos'] == TEXTO_DICA_SEM_FORMATOS
    assert te.CURTO_SEM_FORMATOS + '.' == TEXTO_ESCREVA_OS_FORMATOS
    assert not te.CURTO_SEM_FORMATOS.endswith('.')
    assert ta.motivo_do_salvar([{'codigo': 'sem_formatos'}]) == TEXTO_DICA_SEM_FORMATOS
    assert avoc.tabela()['textos']['escreva_os_formatos'] == TEXTO_ESCREVA_OS_FORMATOS
    # o tela.js le a frase da tabela e poe o ponto final no curto
    js = _js()
    assert 'V.textos.escreva_os_formatos' in js
    assert "m.curto ? m.curto + '.' : m.texto" in js
    # a lista das Familias, o quarto lugar, usa a const: nenhuma copia da frase escrita a mao no js
    assert 'Escreva os formatos' not in js
    assert js.count('ESCREVA_OS_FORMATOS') >= 2


def test_pagina_traduz_as_regras_os_tipos_e_as_fases_do_motor():
    from vapt.derivacao import escala
    from vapt.laudo import TIPOS
    from vapt.tela import vocabulario_da_pagina as vp
    js = _js()
    # 0.25.0: o mapa REGRAS do tela.js e montado da tabela da meta vapt-vocabulario; a tabela tem toda regra do Vapt,
    # com o rotulo e o texto em portugues
    assert 'const REGRAS = ' in js and re.search(r'\bV\.regras\b', js), 'tela.js sem o mapa REGRAS da tabela'
    assert not re.search(r"const REGRAS = \{[^}]*:\s*'", js)
    regras = vp.da_pagina()['regras']
    assert [r['id'] for r in regras] == list(escala.REGRAS)
    for r in regras:
        assert r['rotulo'] and r['texto'] and '_' not in r['rotulo'] + r['texto'], r
    # os tipos de camada ficam no tela.js
    bloco = re.search(r'const TIPOS = \{([^}]*)\}', js)
    assert bloco, 'tela.js sem o mapa TIPOS'
    for t in set(TIPOS.values()) | {'smart_embutido', 'smart_linkado', 'ajuste', 'outro'}:
        assert re.search(r'(?<![\w])%s:' % t, bloco.group(1)), t
    # nada de identificador cru do motor no rotulo de regra, no tipo e na fase
    assert "par('Tipo', n.tipo)" not in js and "par('Regra de escala', r.regra" not in js
    assert "'Fase ' + b.fase" not in js


def test_botao_da_familia_desliga_tambem_com_a_mestre_por_confirmar():
    """O tela.js desliga "Confirmar familia" pelos dois motivos, com o texto da mestre no segundo."""
    from vapt.tela import vocabulario_da_pagina as vp
    js = _js()
    # 0.25.0: os dois codigos chegam na tabela da meta vapt-vocabulario, e o tela.js nao guarda copia deles
    assert 'V.codigos.MESTRE_POR_CONFIRMAR' in js and 'V.codigos.SPEC_POR_CONFIRMAR' in js
    assert "'mestre_por_confirmar'" not in js and "'spec_por_confirmar'" not in js
    assert 'FAMILIA_SEM_SPEC_DA_MESTRE' in js and 'V.textos.familia_sem_spec_da_mestre' in js
    tabela = vp.da_pagina()
    assert tabela['codigos']['SPEC_POR_CONFIRMAR'] == nd.MOTIVO_SPEC_POR_CONFIRMAR == 'spec_por_confirmar'
    assert tabela['codigos']['MESTRE_POR_CONFIRMAR'] == nd.MOTIVO_MESTRE_POR_CONFIRMAR == 'mestre_por_confirmar'
    assert avoc.sem_travessao(tabela['textos']['familia_sem_spec_da_mestre'])


def test_folga_vem_da_tabela_e_a_reserva_da_escala_e_a_dos_limites():
    """A folga do arredondamento chega na tabela da meta vapt-vocabulario (decisao 232). O ESCALA_PADRAO continua no
    tela.js como reserva, para o estado sem escala_min ou escala_max, e e igual aos limites do Vapt."""
    from vapt.tela import vocabulario_da_pagina as vp
    js = _js()
    assert vp.da_pagina()['folga_escala'] == te_ed.FOLGA_ESCALA == 1e-4
    assert re.search(r'const FOLGA_ESCALA = V\.folga_escala;', js)
    m = re.search(r'const ESCALA_PADRAO = \[([0-9.e+-]+), ([0-9.e+-]+)\];', js)
    assert m, 'tela.js sem o ESCALA_PADRAO'
    assert (float(m.group(1)), float(m.group(2))) == te_ed.limites_da_escala()


def test_frase_do_pedido_esta_na_pagina_e_o_selo_nao_cita_modo():
    from vapt.tela import atos as ta
    assert not hasattr(ta, 'MODOS')
    js = _js()
    # a frase da decisao 190 (Q4), que vale em todo job desde a decisao 229. F5 da critica da tela (S7, 0.33.0): a
    # frase vem com o botao "Copiar o pedido", e o que ele copia continua sendo "quero sugestões", a frase que a skill
    # sugerir-funcoes conhece (test_skill_sugerir_funcoes.py)
    assert tf.FRASE_PEDIR_SUGESTOES == 'Quer sugestões de função? Copie o pedido e cole no chat do Claude.'
    assert "const FRASE_PEDIR_SUGESTOES = '%s';" % tf.FRASE_PEDIR_SUGESTOES in js
    assert "const PEDIDO_SUGESTOES = 'quero sugestões';" in js
    assert "const BOTAO_COPIAR_PEDIDO = 'Copiar o pedido';" in js
    assert "const PEDIDO_COPIADO = 'Copiado. Cole no chat do Claude.';" in js
    assert "const PEDIDO_NAO_COPIADO = 'Não deu para copiar. Escreva ao Claude: ' + PEDIDO_SUGESTOES;" in js
    assert 'copiarTexto(PEDIDO_SUGESTOES)' in js
    # decisoes 190 (Q7) e 192, mantidas pela 229 (2): o aviso da letra desenhada que pode ir na miniatura. F5 (S8): o
    # texto novo diz que a letra pode estar em imagem ou em forma
    assert tf.AVISO_MINIATURA == ('O Claude recebe uma miniatura do KV sem as camadas de texto. Uma letra desenhada, '
                                  'em imagem ou em forma, pode ir junto, porque o Vapt não a reconhece como texto.')
    assert "const AVISO_MINIATURA = '%s';" % tf.AVISO_MINIATURA in js
    assert not any(x in tf.AVISO_MINIATURA for x in ('—', '–'))
    assert 'Sugestão do Claude' in js and 'Sugestão do Claude, modo' not in js


# decisao 219 (5): as funcoes que viajam; as outras nunca
VIAJAM = {'titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'destaque_numerico', 'informacao_de_evento',
          'url_ou_contato', 'grafismo'}
NAO_VIAJAM = {'texto_legal', 'logo_principal', 'assinatura_institucional', 'selo', 'logo_de_parceiro', 'imagem',
              'sujeito', 'fundo', 'veu_de_legibilidade', 'ajuste_global', 'estrutura', 'fora_da_peca', 'indeterminado'}


# veio de test_apagados_entre_familias_pagina (C4): o filtro da oferta na pagina fica no teste de Chromium de la
def test_funcoes_que_viajam_sao_as_da_resposta_do_duda():
    # 0.25.0: o dono e vapt.vocabulario.funcoes_de_camada; a tela le a lista da tabela da meta vapt-vocabulario
    assert set(vf.QUE_VIAJAM) == VIAJAM and len(vf.QUE_VIAJAM) == len(VIAJAM)
    assert set(vf.QUE_VIAJAM) == {f.id for f in vf.FUNCOES if f.viaja}
    assert vp.da_pagina()['funcoes_que_viajam'] == list(vf.QUE_VIAJAM)
    texto = _js()
    assert re.search(r'const FUNCOES_QUE_VIAJAM = V\.funcoes_que_viajam;', texto), 'FUNCOES_QUE_VIAJAM fora da tabela'
    assert not re.search(r"const FUNCOES_QUE_VIAJAM = \[", texto)
    # toda funcao tem lugar: ou viaja, ou nunca viaja
    assert set(vf.IDS) == VIAJAM | NAO_VIAJAM and not VIAJAM & NAO_VIAJAM


# ------------------------------------------------------------------ o que o tela.js guarda (roda a cada gesto)
def test_codigos_do_espelho_dos_digitados_estao_nas_mensagens():
    js = _js()
    # o leitor mora no bloco ESPELHO; o que a pagina confere alem dele fica em conferirDigitados
    espelho = js[js.index('// ESPELHO, comeco'):js.index('// ESPELHO, fim')]
    inicio = espelho.index('function interpretarFormatos(')
    leitor = espelho[inicio:espelho.index('\n    }\n', inicio)]
    conferir = js.index('function conferirDigitados(')
    bloco = leitor + js[conferir:js.index('\n  }\n', conferir)]
    assert 'texto_longo' in leitor and 'ja_na_lista' not in leitor and 'ja_na_folha' in bloco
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


def _alvos_do_servidor():
    """Os ids de alvo e de foco que o servidor manda no ir de um item (C3), lidos do codigo: os de PALAVRAS_DO_LIDO e
    os escritos em qualquer dicionario com 'passo' nos modulos da tela."""
    ids = {alvo for _palavra, alvo in te.PALAVRAS_DO_LIDO}
    for arq in sorted(Path(te.__file__).parent.glob('*.py')):
        for no in ast.walk(ast.parse(arq.read_text(encoding='utf-8'))):
            if not isinstance(no, ast.Dict):
                continue
            chaves = {k.value: v for k, v in zip(no.keys, no.values) if isinstance(k, ast.Constant)}
            if 'passo' not in chaves:
                continue
            for chave in ('alvo', 'foco'):
                v = chaves.get(chave)
                if isinstance(v, ast.Constant) and isinstance(v.value, str):
                    ids.add(v.value)
    return ids


def test_alvos_do_servidor_existem_na_pagina():
    """O Ir de um item rola ate o id que o servidor manda. O id que a pagina nao tem deixaria o botao sem destino."""
    ids = _alvos_do_servidor()
    # o detector achou os ids do PALAVRAS_DO_LIDO e os escritos a mao no ir_no_lido
    assert len(ids) > len({alvo for _palavra, alvo in te.PALAVRAS_DO_LIDO}), sorted(ids)
    na_pagina = set(re.findall(r'\bid="([^"]+)"', _fonte('tela.html')))
    na_pagina |= set(re.findall(r"\.id = '([^']+)';", _js()))
    assert ids <= na_pagina, sorted(ids - na_pagina)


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


# ------------------------------------------------------------------ textos e contas que so a fonte mostra
def test_contador_concorda_com_o_numero():
    js = _js()
    assert "textContent = 'Faltam ' + lista.length" not in js
    assert re.search(r"lista\.length === 1 \? 'Falta 1'", js)


def test_rotulo_do_elemento_fantasma_sem_o_aviso_repetido():
    js = _js()
    corpo = re.search(r'function rotuloElemento\(e\) \{(.*?)\n  \}', js, re.DOTALL).group(1)
    assert 'APOIO' not in corpo
    assert js.count("'apoio de desenho, não gravado'") == 1
    assert NOTA in _fonte('tela.html')


def test_pagina_manda_a_quebra_e_espera_300_ms_sem_clique():
    """A pagina leva a quebra do rascunho da familia em cada previa e, quando so a quebra muda, espera 300 ms sem
    clique antes de pedir (o controle da quebra no palco, C4, chama pedirPreviaDaQuebra)."""
    js = _js()
    assert re.search(r'const ESPERA_QUEBRA_MS = 300;', js)
    corpo = js[js.index('function pedirPrevia()'):js.index('function tirarRecusadas')]
    assert 'quebras' in corpo and 'clearTimeout(ed.esperaQuebra)' in corpo
    espera = js[js.index('function pedirPreviaDaQuebra()'):]
    espera = espera[:espera.index('\n  }\n') + 4]
    assert 'setTimeout(pedirPrevia, ESPERA_QUEBRA_MS)' in espera
    # um clique durante a espera recomeca a espera
    assert re.search(r"addEventListener\('pointerdown', function \(\) \{\s*"
                     r"if \(ed\.esperaQuebra\) pedirPreviaDaQuebra\(\);", js)


def test_pagina_manda_a_lista_de_quebras_mesmo_vazia():
    """A pagina leva sempre as quebras do rascunho da familia na previa, a lista vazia quando o DA tirou a ultima."""
    js = _js()
    corpo = js[js.index('function pedirPrevia()'):js.index('function pedirPreviaDaQuebra')]
    assert re.search(r"quebras: \(fam && fam\.quebras\) \|\| \[\]", corpo), corpo


def test_so_tirar_confirmacao_tira_a_confirmacao_na_pagina():
    """A pagina tira a confirmacao num lugar so (tirarConfirmacao). A confirmacao nasce do ato da janela e o servidor
    a confere: a pagina nunca a devolve nem a manda como campo dela."""
    js = _js()
    inicio = js.index('function tirarConfirmacao(f) {')
    fim = js.index('\n  }\n', inicio)
    for padrao in (r"confirmada['\"]?\]?\s*=\s*false", r"delete\s+[\w.\[\]'\"]+\.confirmacao\b"):
        achados = [m.start() for m in re.finditer(padrao, js)]
        assert len(achados) == 1 and inicio < achados[0] < fim, (padrao, achados)
    # devolverPendentes so devolve as escolhas do DA; a confirmacao volta so tirada
    escolhas = re.search(r'const ESCOLHAS_DA_PAGINA = \[([^\]]*)\]', js).group(1)
    assert 'confirma' not in escolhas, escolhas
    # o autosave tira os campos do servidor (a confirmacao entre eles) e aplica os que a resposta traz
    corpo = js[js.index('function corpoDoRascunho()'):js.index('function tirarConfirmacao(f)')]
    assert 'CAMPOS_DO_SERVIDOR.indexOf(k) < 0' in corpo
    assert 'const CAMPOS_DO_SERVIDOR = V.campos_do_servidor' in js
    assert 'aplicarCamposDoServidor(resposta && resposta.familias)' in js
