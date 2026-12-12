# -*- coding: utf-8 -*-
"""Os textos da tabela de vocabulario da pagina, a foto da 0.24.0 e a meta que o servidor serve."""
import html
import json
import re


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


# F5 da critica da tela (S10, 0.33.0): a linha que explica cada funcao, os 21 textos aprovados pelo Duda em 11/12,
# escritos a mao (vapt.vocabulario.funcoes_de_camada.TEXTO e o dono; a pagina os recebe na tabela)
TEXTOS_DAS_FUNCOES_0330 = {
    'fundo': ('Para a cor ou a foto que preenche a peça atrás de tudo. Onde encosta na borda no KV, continua passando '
              'dela nos outros formatos.'),
    'imagem': ('Para foto ou ilustração de cena. Se for recorte em foco, use sujeito. Onde encosta na borda no KV, '
               'continua passando dela.'),
    'sujeito': ('Para pessoa, produto ou personagem recortado. O Vapt evita pôr texto ou marca sobre ele e não o '
                'deixa encolher demais.'),
    'veu_de_legibilidade': ('Para degradê, sombra ou véu que dá contraste ao texto. O texto pode ficar sobre ele. '
                            'Onde encosta na borda no KV, continua passando dela.'),
    'grafismo': ('Para forma, ornamento ou textura sem texto. Onde encosta na borda no KV, continua passando dela. A '
                 'galeria pode tirá-lo, e você o devolve com um clique.'),
    'titulo': ('Para a mensagem principal. O Vapt não o deixa passar da borda. Na galeria, quando sobra espaço, '
               'cresce mais que os outros textos.'),
    'texto_de_apoio': ('Para subtítulo, complemento ou texto corrido. O Vapt não o deixa passar da borda e tenta '
                       'manter a proporção de tamanho com os outros textos.'),
    'cta': ('Para o texto que pede uma ação, mesmo sem botão e mesmo com URL dentro. O desenho do botão vai em ícone '
            'de CTA. O Vapt não o deixa passar da borda.'),
    'icone_de_cta': ('Para seta, ícone ou botão ligado ao CTA. O Vapt não o deixa passar da borda. Muda de tamanho '
                     'só por igual, sem achatar nem esticar.'),
    'url_ou_contato': ('Para site, @, telefone ou QR code. O Vapt não o deixa passar da borda. Na galeria, cresce '
                       'menos que o título e o texto de apoio.'),
    'texto_legal': ('Para condições ou advertência obrigatória. O Vapt não o deixa passar da borda. Em camada de '
                    'texto, se a letra ficar pequena demais, o Vapt avisa.'),
    'informacao_de_evento': ('Para data, local, horário ou serviço. O Vapt não o deixa passar da borda e tenta manter '
                             'a proporção de tamanho com os outros textos.'),
    'destaque_numerico': 'Para preço, porcentagem ou número em destaque. O Vapt não o deixa passar da borda.',
    'logo_principal': ('Para a marca do anunciante. O Vapt não o deixa passar da borda. Não achata nem estica. Na '
                       'galeria, cresce menos que o título e o texto de apoio.'),
    'assinatura_institucional': ('Para a assinatura de governo, ministério, holding ou da campanha. O Vapt não a '
                                 'deixa passar da borda. Não achata nem estica.'),
    'selo': ('Para selo ou certificação. O Vapt não o deixa passar da borda. Muda de tamanho só por igual, sem '
             'achatar nem esticar.'),
    'logo_de_parceiro': ('Para logo de patrocinador, correalizador ou parceiro. O Vapt não o deixa passar da borda. '
                         'Não achata nem estica.'),
    'ajuste_global': ('Para cor, luz ou grão sobre a imagem. Não pede tamanho nem âncora. Se cobrir texto, marca ou '
                      'sujeito, o Vapt devolve o formato para você.'),
    'estrutura': 'Para camada sem desenho visível ou só de organização. O Vapt não a desenha nos outros formatos.',
    'fora_da_peca': 'Para camada oculta, rascunho ou guia. Ela fica fora de todos os outros formatos.',
    'indeterminado': ('Quando nenhuma função serve. Escreva o motivo na observação. Você escolhe tamanho e âncora só '
                      'para ela. Sem o tamanho, o formato volta para você.'),
}
# F5 (S9): o texto da pendencia da camada coberta no "Faltam"
TEXTO_COBERTA_0330 = 'Esta camada fica escondida atrás de outras no KV. Escolha o que fazer com ela.'


def textos(no):
    """Todo texto da tabela: os valores, em qualquer nivel (as chaves sao ids e codigos)."""
    if isinstance(no, str):
        return [no]
    if isinstance(no, dict):
        return [t for v in no.values() for t in textos(v)]
    if isinstance(no, (list, tuple)):
        return [t for v in no for t in textos(v)]
    return []


# ------------------------------------------------------------------ a foto da 0.24.0 (git show 66b50ab)
# escrita a mao de proposito: comparar com a copia Python que agora deriva do mesmo dono nunca falharia
TEXTO_FAMILIA_SEM_SPEC = ('Um formato desta família espera a confirmação de um valor de spec. Confirme os valores '
                          'dele em Valores de spec, no passo 1, e depois confirme a família.')
TEXTO_FAMILIA_SEM_SPEC_DA_MESTRE = ('O formato da mestre desta família espera a confirmação de um valor de spec. '
                                    'Confirme os valores dele em Valores de spec, no passo 1, e depois confirme a '
                                    'família.')
TEXTO_DICA_SEM_FORMATOS = ('O job ainda não tem formato com medida em pixels. Escreva os formatos no passo 1, em '
                           'Valores de spec.')
# 0.25.1 (decisao 232, 7): a frase do que fazer no job sem formato, a mesma nos tres textos
TEXTO_ESCREVA_OS_FORMATOS = 'Escreva os formatos no passo 1, em Valores de spec.'
FOTO_0240 = {
    # 0.33.0 (F5, S10): cada funcao ganhou a linha que a explica
    'funcoes': [{'id': i, 'classe': c, 'rotulo': r, 'texto': TEXTOS_DAS_FUNCOES_0330[i]} for i, c, r in FUNCOES_0240],
    'classes': [['base', 'Imagem e fundo'], ['texto', 'Texto'], ['marca', 'Marca'], ['global', 'Da peça inteira'],
                ['fora', 'Fora da peça'], ['indeterminado', 'Outra função']],
    'inversa_decisao_10': {'estrutura': 'fora_da_peca', 'fora_da_peca': 'estrutura'},
    'conteudo': ['titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'url_ou_contato', 'texto_legal',
                 'informacao_de_evento', 'destaque_numerico', 'logo_principal', 'assinatura_institucional', 'selo',
                 'logo_de_parceiro'],
    'funcoes_que_viajam': ['titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'destaque_numerico',
                           'informacao_de_evento', 'url_ou_contato', 'grafismo'],
    'regras': [
        {'id': 'largura', 'rotulo': 'pela largura',
         'texto': 'Acompanha a largura. Fica pequeno nos formatos estreitos e grande nos largos.'},
        {'id': 'altura', 'rotulo': 'pela altura',
         'texto': 'Acompanha a altura. Fica pequeno nos formatos baixos e grande nos altos.'},
        {'id': 'lado_curto', 'rotulo': 'pelo lado menor',
         'texto': 'Acompanha o lado menor. Nos formatos compridos, deitados ou em pé, não cresce demais.'},
        {'id': 'lado_longo', 'rotulo': 'pelo lado maior',
         'texto': 'Acompanha o lado maior. Nos formatos compridos, deitados ou em pé, cresce junto.'},
        {'id': 'raiz_area', 'rotulo': 'pela área',
         'texto': 'Acompanha o tamanho geral da peça. Cresce nas peças maiores e diminui nas menores.'},
        {'id': 'constante', 'rotulo': 'tamanho fixo', 'texto': 'Fica do mesmo tamanho do KV.'},
        {'id': 'contain', 'rotulo': 'cabe inteiro na peça',
         'texto': 'Muda de tamanho como se o KV inteiro coubesse na peça. '
                 'Quanto mais a proporção da peça muda em relação à do KV, menor ele fica.'},
        {'id': 'cover', 'rotulo': 'cobre a peça inteira',
         'texto': 'Muda de tamanho como se o KV inteiro cobrisse a peça. '
                 'Quanto mais a proporção da peça muda em relação à do KV, maior ele fica. '
                 'Só o que encosta na borda do KV passa da borda.'},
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
    # C3 (0.26.2): os codigos da recusa que o DA resolve, que a pagina compara no lugar do texto do motivo
    'recusas': {
        'PSD_RELIDO': 'psd_relido', 'COPIA_MUDOU': 'copia_mudou', 'TAREFA_EM_ANDAMENTO': 'tarefa_em_andamento',
        'COPIA_RECUSADA': 'copia_recusada', 'SEM_FAMILIAS': 'sem_familias', 'RASCUNHO_GRAVANDO': 'rascunho_gravando',
        'SALVAR_COM_PENDENCIA': 'salvar_com_pendencia', 'FORMATO_DIGITADO': 'formato_digitado_recusado',
    },
    'textos': {
        'copia_mudou': ('O layout copiado desta família mudou no Vapt enquanto você editava. A tela mostra agora o '
                        'que está gravado.'),
        'painel_falta_familia': 'Falta confirmar a família. Depois, clique em Salvar e seguir.',
        'painel_sem_layout': 'Este formato ainda não tem layout. Ele espera uma decisão sua em Famílias.',
        'painel_rotulo_sem_layout': 'Sem layout',
        'painel_confirmada_sem_salvar': 'Família confirmada. O layout sai quando você salvar o briefing.',
        'painel_rotulo_confirmada': 'Família confirmada',
        'dica_giro': 'Escolha o giro de cada formato no passo 1.',
        'dica_sem_familias': 'As famílias ainda não foram montadas. ',
        'dica_sem_formatos': TEXTO_DICA_SEM_FORMATOS,
        # 0.25.1: a frase que o tela.js tinha na lista das Familias (linha 3281 da 0.25.0)
        'escreva_os_formatos': TEXTO_ESCREVA_OS_FORMATOS,
        'familia_sem_spec': TEXTO_FAMILIA_SEM_SPEC,
        'familia_sem_spec_da_mestre': TEXTO_FAMILIA_SEM_SPEC_DA_MESTRE,
    },
    # o texto de cada item da lista do passo 2 (vapt.tela.funcoes.TEXTOS_DAS_PENDENCIAS), com o da observacao do
    # indeterminado, e o nome do elemento indeterminado no Design system (0.33.0, F5 S9: o texto novo da coberta)
    'pendencias_do_passo_2': {
        'textos': {'funcao': 'Escolha a função da camada.', 'coberta': TEXTO_COBERTA_0330,
                   'observacao': 'Escreva a observação.', 'regra': 'Escolha a regra de escala.',
                   'ancora': 'Escolha a âncora.'},
        'outra_funcao': 'Outra função: ',
    },
    'marcas_da_galeria': {
        'texto_abaixo_de_8px': 'Texto pequeno', 'fundo_pouco_visivel': 'Fundo cortado',
        'grafismo_acima_da_regra': 'Grafismo grande', 'sangria_da_arte_mudou': 'Sangria muda',
        'conteudo_nao_cabe': 'Conteúdo apertado',
    },
    'marca_geral': 'Atenção',
    'alinhamentos_do_texto': {'esquerda': 'à esquerda', 'centro': 'ao centro', 'direita': 'à direita'},
    'folga_escala': 1e-4,
    # os campos da familia que so o servidor grava (rascunho.CAMPOS_DO_SERVIDOR), que o autosave da pagina nao manda
    'campos_do_servidor': ['confirmacao', 'formatos', 'cedidos', 'arquivo_de_edicao', 'separados', 'juntados',
                           'layout_mudou', 'arquivo_trocado', 'copiado_de'],
}


def tabela():
    """da_pagina() como a pagina a recebe: o JSON lido de volta (tuplas viram listas)."""
    from vapt.tela import vocabulario_da_pagina as vp
    return json.loads(json.dumps(vp.da_pagina(), ensure_ascii=True, separators=(',', ':')))


META = re.compile(r'<meta name="vapt-vocabulario" content="([^"]*)">')


def meta_da_pagina(s):
    """A tabela da meta vapt-vocabulario na pagina que o servidor s serve, lida como JSON."""
    from apoio import servidor as asrv
    biscoito = asrv.entrar(s)
    codigo, _cab, corpo = asrv.pedir(s, '/', cookie=biscoito)
    assert codigo == 200
    pagina = corpo.decode('utf-8')
    achadas = META.findall(pagina)
    assert len(achadas) == 1, achadas
    return json.loads(html.unescape(achadas[0]))


def sem_travessao(texto):
    return '—' not in texto and '–' not in texto and 'motor' not in texto.lower()
