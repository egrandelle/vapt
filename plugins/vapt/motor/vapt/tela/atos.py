# -*- coding: utf-8 -*-
"""Os atos do passo 1 da tela, "O que eu li" (M7a, fatia 2; decisoes-v1.md, 159 e 170; proposta do M7, 163 e 166).

Cada ato e um botao da tela que pede a confirmacao do DA na propria janela (vapt.tela.servidor.Ato): o servidor
confere os dados antes do dialogo (validar), monta o texto do dialogo com o que sera gravado (texto) e, so depois do
"Confirmar", grava com o Disparo da tela (meio tela; no modo de teste, meio medicao e origem fixture_de_teste):
  - modo_dados: a escolha do modo de dados do job (vapt.job.modo_dados), so entre as opcoes dentro do teto da
    agencia, conferido de novo na gravacao; depois de gravar, refaz os dois pacotes do Claude no modo efetivo
    (vapt.sugestao.pacote.refazer_pacotes; M7c, S2);
  - linkado: o arquivo de entrada/campanha/ que vale para um smart object linkado, so entre os candidatos que o leitor
    propos para ele (vapt.render.linkados.confirmar);
  - spec_valor: confirmar um valor de spec em rascunho, ou escolher a leitura de um campo com fontes divergentes, so
    entre as pendencias do rascunho gravado (vapt.specs.confirmar.confirmar_da_tela);
  - spec_valores (0.9.6): os valores de spec que o DA marcou no passo 1, de uma vez, com uma janela que lista cada
    um; uma acao 'confirmar' por valor, igual a do spec_valor (vapt.specs.confirmar.confirmar_lote_da_tela). O
    divergente e o formato com duas medidas ficam fora do lote;
  - render: o render dos formatos afetados, com uma confirmacao e um selo por formato (vapt.tela.ato_render; M7b,
    B2);
  - aprovar: a aprovacao dos formatos marcados, com o arquivo final de cada um na janela e o sentido do giro que falta
    gravado pela mesma confirmacao (vapt.tela.ato_aprovar; M7b, B4);
  - texto_como_imagem: o DA nao tem o arquivo de uma fonte do PSD e decide usar o texto das camadas dela como imagem,
    ou desfaz a decisao (vapt.fontes.como_imagem; 0.9.1);
  - formatos_digitados: sem folha de spec, o DA escreve a largura e a altura de cada formato em pixels, ou remove um
    formato da lista dele (vapt.specs.digitados; 0.9.2).
Os textos sao do motor, em portugues para o DA, sem comando nem identificador; o que vem do cliente (nome de camada,
nome de arquivo, texto da folha) a pagina poe so por textContent.
"""
from pathlib import Path

MODOS = {
    # M7c, S4 (decisoes-v1.md, 190, Q7): o texto em pixel ou em forma vetorial o laudo nao ve, e o risco fica dito
    'a': ('Textos e miniaturas', 'O Claude recebe os nomes e os textos das camadas e miniaturas das imagens sem texto, '
                                 'para sugerir as funções. Uma letra desenhada em pixel ou em forma vetorial o '
                                 'Vapt não enxerga, e ela pode ir na imagem.'),
    'b': ('Sem imagens', 'O Claude recebe os nomes e os textos das camadas, sem nenhuma imagem.'),
    'c': ('Sem conteúdo', 'Nada do conteúdo do arquivo vai ao Claude. Ele recebe só contagens e medidas.'),
}
SIM = 'Confirmar'
NAO = 'Cancelar'


def _chaves(dados, *nomes):
    return isinstance(dados, dict) and set(dados) == set(nomes)


def _laudo(pasta):
    from vapt import contratos
    try:
        return contratos.ler(Path(pasta) / 'laudo' / 'laudo.json', 'laudo/1')
    except (contratos.ErroContrato, OSError, ValueError):
        return None


def _linkado(pasta, dados):
    """O linkado do laudo e o candidato pedidos, ou None."""
    from vapt.tela import estado
    if not _chaves(dados, 'unique_id', 'arquivo') or not all(isinstance(dados[k], str) for k in dados):
        return None
    laudo = _laudo(pasta)
    if laudo is None:
        return None
    for lk in estado.linkados_na_tela(pasta, laudo):
        if lk['unique_id'] == dados['unique_id']:
            cand = next((c for c in lk['candidatos'] if c['arquivo'] == dados['arquivo']), None)
            return (lk, cand) if cand is not None else None
    return None


def _spec(pasta, dados):
    """A pendencia de spec pedida, ou None. O divergente pede a leitura; o rascunho nao aceita leitura."""
    from vapt.tela import estado
    if not isinstance(dados, dict) or not isinstance(dados.get('valor_id'), str):
        return None
    if set(dados) not in ({'valor_id'}, {'valor_id', 'leitura'}):
        return None
    alvo = next((x for x in estado.specs_pendentes(pasta) if x['valor_id'] == dados['valor_id']), None)
    if alvo is None:
        return None
    leitura = dados.get('leitura')
    if alvo['leituras']:
        if not isinstance(leitura, int) or isinstance(leitura, bool) or not 0 <= leitura < len(alvo['leituras']):
            return None
    elif 'leitura' in dados:
        return None
    return alvo


LOTE_MAX = 500  # numero-neutro: valores de spec num lote (a folha maior dos testes tem 20)


def _lote_de_spec(pasta, dados):
    """0.9.6: os valores pedidos no lote do passo 1, na ordem do pedido, ou None. dados: {'valor_ids': [ids]}, sem
    repeticao, cada um pendente, simples (sem leituras a escolher) e fora do formato com duas medidas (em_lote)."""
    from vapt.tela import estado
    if not isinstance(dados, dict) or set(dados) != {'valor_ids'}:
        return None
    ids = dados['valor_ids']
    if not isinstance(ids, list) or not ids or len(ids) > LOTE_MAX or \
            not all(isinstance(i, str) for i in ids) or len(set(ids)) != len(ids):
        return None
    por_id = {x['valor_id']: x for x in estado.specs_pendentes(pasta)}
    alvos = [por_id.get(i) for i in ids]
    if any(a is None or not a.get('em_lote') for a in alvos):
        return None
    return alvos


def _tipos_pedidos(pasta, dados):
    """0.15.0: (formatos, tipos) do pedido de tipo de arquivo, ou None. dados: {'formatos': [chaves], 'tipos': ['jpg'
    e/ou 'png']}, sem repeticao, cada formato a espera da escolha (a folha dele nao diz o tipo). formatos: os itens de
    estado.formatos_sem_tipo, na ordem do pedido."""
    from vapt.tela import estado
    if not _chaves(dados, 'formatos', 'tipos'):
        return None
    fs, ts = dados['formatos'], dados['tipos']
    if not isinstance(fs, list) or not fs or len(fs) > LOTE_MAX or not all(isinstance(f, str) for f in fs) or \
            len(set(fs)) != len(fs):
        return None
    if not isinstance(ts, list) or not ts or not all(t in estado.TIPOS_NA_TELA for t in ts) or len(set(ts)) != len(ts):
        return None
    por_chave = {x['chave']: x for x in estado.formatos_sem_tipo(pasta)}
    alvos = [por_chave.get(f) for f in fs]
    if any(a is None for a in alvos):
        return None
    tipos = [t for t in estado.TIPOS_NA_TELA if t in ts]
    # revisao da 0.17.3: o formato que ja esta nesses tipos fica fora do pedido. Gravar a mesma escolha de novo troca a
    # hora da confirmacao, que entra na impressao do formato, e derrubaria o render e a aprovacao dele sem nada mudar
    if any(a['tipos'] == tipos for a in alvos):
        return None
    return alvos, tipos


def _lista_de_nomes(nomes):
    return nomes[0] if len(nomes) == 1 else '%s e %s' % (', '.join(nomes[:-1]), nomes[-1])


def atos_do_job(pasta, teto=None, conteudo=None):
    """{nome: Ato} do passo 1 para o servidor da tela do job. teto: o teto do modo de dados da linha de comando (o do
    estado.json entra sozinho, lido a cada pedido). conteudo: o da tela (vapt.tela.estado.montar); com ele entram
    os atos de confirmar a familia e de salvar (_ato_da_familia e _ato_de_salvar), que leem as familias dele a cada
    pedido."""
    from vapt.job import modo_dados
    from vapt.render import linkados
    from vapt.specs import confirmar
    from vapt.tela import ato_aprovar, ato_render
    from vapt.tela.servidor import Ato
    pasta = Path(pasta).resolve()

    def teto_agora():
        return modo_dados.teto_do_job(pasta, teto)

    def modo_valido(d):
        return _chaves(d, 'modo') and isinstance(d['modo'], str) and d['modo'] in modo_dados.opcoes(teto_agora())

    def modo_texto(d):
        nome, explica = MODOS[d['modo']]
        return 'O job passa a usar o modo "%s". %s Você pode trocar o modo aqui mesmo, depois.' % (nome, explica)

    def modo_executar(disparo, d):
        from vapt.sugestao import pacote
        gravado = modo_dados.gravar(pasta, d['modo'], disparo=disparo, teto_=teto_agora())
        # M7c, S2: os dois pacotes do Claude e a pasta das miniaturas seguem o modo efetivo de agora; no modo c saem
        # tambem as sugestoes dele. Na falha, o Claude fica sem nada para ler (conferir_modo fecha)
        try:
            pacote.refazer_pacotes(pasta, teto=teto_agora())
        except Exception:  # noqa: BLE001 - a escolha do DA ja esta gravada; o pacote nunca fica mais aberto que ela
            pacote.conferir_modo(pasta, teto_agora())
        return {'modo': gravado['valor']}

    def linkado_texto(d):
        lk, cand = _linkado(pasta, d)
        return 'O arquivo %s passa a valer para o linkado %s.' % (cand['nome'], lk['nome'] or 'sem nome')

    def linkado_executar(disparo, d):
        from vapt import humano
        try:
            linkados.confirmar(pasta, d['unique_id'], d['arquivo'], disparo=disparo)
        finally:
            humano.conferir(disparo, 'linkado confirmar', consumir=True)  # o Disparo da tela vale um ato so
        return {'linkado': True}

    def spec_texto(d):
        alvo = _spec(pasta, d)
        if alvo['leituras']:
            lei = alvo['leituras'][d['leitura']]
            return 'No %s, o campo %s passa a valer %s, como está nesta folha.' % (
                alvo['na_frase'], alvo['campo'], lei['descricao'])
        return 'No %s, o campo %s passa a valer %s.' % (alvo['na_frase'], alvo['campo'], alvo['descricao'])

    def spec_executar(disparo, d):
        acao = confirmar.confirmar_da_tela(pasta, d['valor_id'], d.get('leitura'), disparo=disparo)
        return {'spec': acao is not None}

    def lote_texto(d):
        alvos = _lote_de_spec(pasta, d)
        n = len(alvos)
        # os formatos ficam so na lista da janela (revisao adversarial da 0.9.6): a frase nao os repete
        return ('Você confirma %s de spec, como %s nas folhas.'
                % ('1 valor' if n == 1 else '%d valores' % n, 'está' if n == 1 else 'estão'))

    def lote_executar(disparo, d):
        acoes = confirmar.confirmar_lote_da_tela(pasta, d['valor_ids'], disparo=disparo)
        return {'spec': acoes is not None, 'confirmados': len(acoes or [])}

    def tipos_texto(d):
        from vapt.tela import estado
        alvos, tipos = _tipos_pedidos(pasta, d)
        nomes = _lista_de_nomes([a['nome'] for a in alvos])
        tipo = ' e '.join(estado.TIPOS_NA_TELA[t] for t in tipos)
        um = len(alvos) == 1
        partes = [('O formato %s pode sair em %s.' if um else 'Os formatos %s podem sair em %s.') % (nomes, tipo)]
        if len(tipos) > 1:
            # vapt.entrega.codificar: o PNG sem perda vale enquanto cabe no peso maximo; acima dele, o JPEG
            partes.append('O Vapt entrega PNG e passa a JPEG só quando o PNG fica acima do peso máximo.')
        partes.append('A folha de spec não diz o tipo de arquivo %s, e vale a sua escolha.' % ('dele' if um else 'deles'))
        # 0.17.3: o lote vale tambem para os formatos que ja tinham outra escolha; a janela diz quais trocam, de que
        # tipo, e que a troca muda a impressao do formato (vapt.derivacao.impressao): o render e a aprovacao caem
        trocam = ['%s (era %s)' % (a['nome'], ' e '.join(estado.TIPOS_NA_TELA[t] for t in a['tipos']))
                  for a in alvos if a['tipos']]
        if trocam:
            partes.append(('Muda o tipo de %s.' % _lista_de_nomes(trocam)) +
                          (' Se ele já foi renderizado ou aprovado, pede render e aprovação de novo.' if len(trocam) == 1
                           else ' Os que já foram renderizados ou aprovados pedem render e aprovação de novo.'))
        return ' '.join(partes)

    def tipos_executar(disparo, d):
        alvos, tipos = _tipos_pedidos(pasta, d)
        acoes = confirmar.escolher_tipos_da_tela(pasta, [a['chave'] for a in alvos], tipos, disparo=disparo)
        return {'spec': acoes is not None, 'tipos': len(acoes or [])}

    atos = {'texto_como_imagem': _ato_texto_como_imagem(pasta),
            'formatos_digitados': _ato_formatos_digitados(pasta)}
    if conteudo is not None:
        # as familias sao lidas do conteudo a cada pedido: no job novo elas nascem depois do passo 2, quando o servidor
        # monta o passo 3 de novo no mesmo dicionario (vapt.tela.servidor, _atualizar)
        atos['familia'] = _ato_da_familia(pasta, conteudo)
        atos['salvar'] = _ato_de_salvar(pasta, conteudo)
        # decisao 199 (0.10.0): trocar o arquivo de edicao, separar um arquivo em familia propria e junta-lo de volta
        atos.update(_atos_da_estrutura(pasta, conteudo))
    return dict(atos, **{
        'modo_dados': Ato(comando=modo_dados.ESCOLHER, titulo='Escolher o modo de dados', texto=modo_texto, sim=SIM,
                          nao=NAO, executar=modo_executar, validar=modo_valido),
        'linkado': Ato(comando='linkado confirmar', titulo='Confirmar o arquivo do linkado', texto=linkado_texto,
                       sim=SIM, nao=NAO, executar=linkado_executar,
                       validar=lambda d: _linkado(pasta, d) is not None),
        'spec_valor': Ato(comando=confirmar.COMANDO, titulo='Confirmar o valor da spec', texto=spec_texto, sim=SIM,
                          nao=NAO, executar=spec_executar, validar=lambda d: _spec(pasta, d) is not None),
        # 0.9.6: os valores de spec marcados pelo DA, de uma vez (uma janela, uma acao por valor)
        'spec_valores': Ato(comando=confirmar.COMANDO, titulo='Confirmar os valores de spec', texto=lote_texto,
                            sim=SIM, nao=NAO, executar=lote_executar,
                            validar=lambda d: _lote_de_spec(pasta, d) is not None),
        # 0.15.0: o tipo de arquivo dos formatos cuja folha nao diz (uma janela, uma acao por formato)
        'spec_tipos': Ato(comando=confirmar.COMANDO, titulo='Escolher o tipo de arquivo', texto=tipos_texto,
                          sim=SIM, nao=NAO, executar=tipos_executar,
                          validar=lambda d: _tipos_pedidos(pasta, d) is not None),
        # o render dos formatos afetados (M7b, B2): ato longo, com preparo e um selo por formato
        'render': ato_render.ato_de_render(pasta),
        # a aprovacao dos formatos marcados, com o sentido do giro que falta (M7b, B4): ato longo, com preparo
        'aprovar': ato_aprovar.ato_de_aprovar(pasta),
    })


def _ato_texto_como_imagem(pasta):
    """O ato "texto_como_imagem" do passo 1 (0.9.1): o DA nao tem o arquivo de uma fonte do PSD e decide usar o texto
    das camadas dela como imagem, pelos pixels do PSD (vapt.fontes.como_imagem). Dados: {'nome_ps', 'acao'}, com
    acao 'declarar' (so a face que falta agora, com os pixels de toda camada atingida) ou 'desfazer' (so a face
    declarada). O dialogo diz quantas camadas mudam e o efeito; a pagina mostra o nome de cada uma so por textContent."""
    from vapt.fontes import como_imagem
    from vapt.tela.servidor import Ato

    def alvo(d):
        if not _chaves(d, 'nome_ps', 'acao') or not isinstance(d['nome_ps'], str) or d['acao'] not in como_imagem.ACOES:
            return None
        if d['acao'] == 'declarar':
            return next((x for x in como_imagem.declaraveis(pasta) if x['nome_ps'] == d['nome_ps'] and x['declaravel']),
                        None)
        return {'nome_ps': d['nome_ps'], 'camadas': []} if como_imagem.declarada(pasta, d['nome_ps']) else None

    def quantas(n):
        return 'A camada que usa' if n == 1 else 'As %d camadas que usam' % n

    def texto(d):
        a = alvo(d)
        if d['acao'] == 'declarar':
            n = len(a['camadas'])
            falta = ('O arquivo da fonte %s não confere com o PSD.' if a.get('com_arquivo') else
                     'A fonte %s não tem arquivo no job.') % d['nome_ps']
            return ('%s %s esta fonte %s pelos pixels do PSD: %s como imagem, sem editar o texto nem quebrar linha na '
                    'tela. Se chegar o arquivo da fonte que confere, o texto volta a ser texto vivo. Você pode desfazer '
                    'aqui mesmo, depois.'
                    % (falta, quantas(n), 'vai' if n == 1 else 'vão', 'escala' if n == 1 else 'escalam'))
        if d['nome_ps'] in ((como_imagem.bloco(pasta) or {}).get('caidas') or []):
            # revisao do 0.9.1: o arquivo que confere ja chegou, e a declaracao so sai do registro
            return ('O arquivo da fonte %s já chegou e confere, e o texto já é texto vivo. A sua decisão de usar o '
                    'texto como imagem sai do registro do job, e nada muda nas peças.' % d['nome_ps'])
        return ('As camadas com a fonte %s voltam a esperar o arquivo da fonte, e o job fica parado nesse ponto até ele '
                'chegar ou até você decidir de novo.' % d['nome_ps'])

    def executar(disparo, d):
        como_imagem.gravar(pasta, d['nome_ps'], d['acao'], disparo=disparo)
        return {'texto_como_imagem': d['acao']}
    return Ato(comando=como_imagem.COMANDO, titulo='Texto como imagem', texto=texto, sim=SIM, nao=NAO,
               executar=executar, validar=lambda d: alvo(d) is not None)


def _ato_formatos_digitados(pasta):
    """O ato "formatos_digitados" do passo 1 (0.9.2): sem folha de spec, o DA escreve a largura e a altura de cada
    formato em pixels, um ou varios de uma vez, ou remove um da lista (vapt.specs.digitados). Dados: {'acao':
    'acrescentar', 'texto'} ou {'acao': 'remover', 'largura', 'altura'}. O motor confere no pedido e no Confirmar; o
    dialogo diz as medidas como o motor as leu."""
    from vapt.specs import digitados
    from vapt.tela.servidor import Ato

    def texto(d):
        if d['acao'] == 'acrescentar':
            medidas = digitados.interpretar(d['texto'])[0]
            frase = digitados.frase_das_medidas(medidas)
            if len(medidas) == 1:
                return ('O formato %s entra no job como você digitou, sem folha de spec. Ele aparece em Formatos e '
                        'giro, e as famílias passam a contar com ele. Você pode remover o formato aqui mesmo, depois.'
                        % frase)
            return ('Os %d formatos %s entram no job como você digitou, sem folha de spec. Eles aparecem em Formatos e '
                    'giro, e as famílias passam a contar com eles. Você pode remover cada formato aqui mesmo, depois.'
                    % (len(medidas), frase))
        medida = (d['largura'], d['altura'])
        nome = digitados.medida_na_tela(*medida)
        if medida in digitados.medidas_da_folha(digitados.rascunho_gravado(pasta)):
            return ('O formato %s sai da sua lista. Nada muda nas peças, porque a folha de spec já traz este formato.'
                    % nome)
        return ('O formato %s sai do job. Se ele estava numa família já confirmada, a família volta a pedir a sua '
                'confirmação.' % nome)

    def executar(disparo, d):
        gravado = digitados.gravar(pasta, d, disparo=disparo)
        return {'formatos_digitados': d['acao'], 'n': len(gravado['formatos'])}
    return Ato(comando=digitados.COMANDO, titulo='Formatos digitados', texto=texto, sim=SIM, nao=NAO,
               executar=executar, validar=lambda d: digitados.conferir(pasta, d) is None)


def _gravada(pasta, gid):
    """A familia gid do rascunho gravado agora ({} sem ela ou sem rascunho valido)."""
    from vapt.tela import rascunho
    dados, _de_outro = rascunho.ler(pasta, rascunho.laudo_sha256(pasta))
    return ((dados or {}).get('familias') or {}).get(gid) or {}


def _versao_da_pagina(f, fam):
    """A versao da familia f do rascunho gravado como a pagina a recebe (rascunho.versao_da_pagina), com a familia fam
    do conteudo da tela ({'formatos', 'pecas', 'pecas_sem_edicao', 'versoes', 'partida'})."""
    from vapt.tela import rascunho
    fam = fam or {}
    return rascunho.versao_da_pagina(f, fam.get('formatos') or [], fam.get('pecas'), fam.get('pecas_sem_edicao'),
                                     fam.get('versoes'), fam.get('partida'))


def _ato_da_familia(pasta, conteudo):
    """O ato "Confirmar familia" (decisoes-v1.md, 167): um clique, com a confirmacao na janela, confirma a familia
    inteira como a tela mostra, com a versao escolhida e as edicoes do rascunho. As familias ({id: {'formatos',
    'versoes'}}) sao as do conteudo da tela agora (vapt.tela.estado.montar). A familia com quebra de linha
    proposta pelo Vapt e ainda nao aprovada e recusada antes do dialogo (M7b, C4). O pedido leva as quebras de
    linha que a janela mostra, como leva as edicoes (a quebra e edicao da familia, decisoes-v1.md, 171): sem o campo,
    a janela nao mostra quebra (revisao do C)."""
    from vapt.tela import rascunho
    from vapt.tela.servidor import Ato

    def valido(d):
        familias = conteudo.get('familias') or {}
        if not (_chaves(d, 'familia', 'versao', 'edicoes') or _chaves(d, 'familia', 'versao', 'edicoes', 'quebras')) \
                or not isinstance(d['familia'], str) or d['familia'] not in familias:
            return False
        if familias[d['familia']].get('por_confirmar'):
            # um formato da familia tem valor de spec a espera do DA, sem galeria: a confirmacao seria as cegas
            # (revisao da correcao dos becos)
            return False
        versoes = familias[d['familia']]['versoes']
        if d['versao'] is None:
            if versoes:
                return False
        elif not isinstance(d['versao'], str) or d['versao'] not in versoes:
            return False
        if rascunho.por_aprovar({'quebras': rascunho.quebras_gravadas(pasta, d['familia'])}):
            # a quebra de linha que o Vapt propos espera o clique "Aprovar quebra" do DA (M7b, C4)
            return False
        # as edicoes, as quebras de linha e a versao que a janela mostra sao as do rascunho gravado: a versao vale so
        # depois do clique do DA na galeria, que a grava no rascunho (revisao do M7a); a quebra que a gravacao nao
        # levou nunca e confirmada as cegas (revisao do C). A versao gravada que a galeria nao tem mais (o rascunho da
        # tela de antes da previa igual ao Salvar, M7b, ou a regular que saiu com a versao a mais, n 216, 4) conta como
        # a pagina a recebe (rascunho.versao_na_pagina): a partida (a familia volta a 1a e confirma sem clique na
        # galeria), ou None sem a partida, e a pagina pede um clique na galeria antes. A confirmacao velha para a tela
        # (a de outras pecas) ja saiu, como na pagina (versao_da_pagina)
        return rascunho.edicoes_gravadas(pasta, d['familia']) == d['edicoes'] and \
            rascunho.quebras_gravadas(pasta, d['familia']) == d.get('quebras', []) and \
            rascunho.versao_de_agora(_versao_da_pagina(_gravada(pasta, d['familia']), familias[d['familia']]),
                                     versoes) == d['versao']

    def ordem_da_versao(familia, vid):
        familias = conteudo.get('familias') or {}
        # o numero da versao como a galeria da tela mostra (revisao do M7a: o dialogo diz qual versao fica)
        for fid in familias[familia]['formatos']:
            gal = ((conteudo.get('previas') or {}).get(fid) or {}).get('galeria') or {}
            v = next((x for x in gal.get('variantes') or [] if x.get('id') == vid), None)
            if v is not None:
                return v.get('ordem')
        return None

    def previa_e_efetiva(d):
        # a previa da familia como a janela a mostra (a mesma da pagina) e, n 216 (4), o id da versao de onde ela
        # partiu de fato: os cartoes sao da galeria com as quebras do briefing gravado, e a previa, da galeria com as
        # do rascunho; o cartao que a quebra nova tira dela vira a partida. A janela cita e a confirmacao grava esse
        # id, o layout que o DA viu (sem isto, a janela citava o cartao clicado, e o rascunho gravava um id que a
        # galeria da previa nao tem, e o "Salvar e seguir" seguinte recusava)
        from vapt.tela import edicao
        if not callable(conteudo.get('editar')):
            return None, None
        r = edicao.previa_gravada(conteudo['editar'], d['familia'],
                                  {'versao': d['versao'], 'edicoes': d['edicoes'], 'quebras': d.get('quebras', [])})
        return r, ((r or {}).get('versao_efetiva') if d['versao'] is not None else None)

    def copiado_do(d):
        # decisao 215: o nome do arquivo de onde veio o layout copiado que vale na familia (as caixas gravadas, e a
        # previa sem copia_sem_efeito), ou None
        from vapt.tela import edicao
        dados, _de_outro = rascunho.ler(pasta, rascunho.laudo_sha256(pasta))
        f = ((dados or {}).get('familias') or {}).get(d['familia']) or {}
        if not f.get('copiado_de') or not edicao.caixas_de(f.get('edicoes')) or not callable(conteudo.get('editar')):
            return None
        r = edicao.previa_gravada(conteudo['editar'], d['familia'], f)
        if r is None or r.get('copia_sem_efeito'):
            return None
        arq = f['copiado_de']['arquivo']
        return _nomes(conteudo).get(arq, arq)

    def texto(d):
        fam = conteudo['familias'][d['familia']]
        n = len(fam['formatos'])
        efetiva = previa_e_efetiva(d)[1] if d['versao'] is not None else None
        ordem = ordem_da_versao(d['familia'], efetiva or d['versao']) if d['versao'] is not None else None
        na = ' na versão %s' % ordem if ordem is not None else ''
        copiado = copiado_do(d)
        if copiado is not None:
            # decisao 215: o layout copiado nao e uma versao do Vapt (a versao gravada so e a partida da copia)
            na = ' com o layout copiado do %s' % copiado
        if n == 1:
            return ('O arquivo desta família fica confirmado%s, como a tela mostra agora%s. Se você mexer de novo '
                    'nesta família, ela volta a pedir a sua confirmação.'
                    % (na, '' if copiado is not None else ', com as suas edições'))
        # decisao 199 (5): a janela "Conferir os N arquivos" lista os arquivos, os que pedem ajuste primeiro. O
        # arquivo vai pelo nome para o DA, a medida e o giro (revisao da 0.10.0)
        ref = fam.get('arquivo_de_edicao')
        ref = _nomes(conteudo).get(ref, ref)
        com = ' com as suas edições' if (d['edicoes'] or d.get('quebras')) and copiado is None else ''
        return ('Os %d arquivos desta família ficam confirmados%s: o %s%s e os outros seguindo o layout dele, como a '
                'lista mostra. Se você mexer de novo nesta família, ela volta a pedir a sua confirmação.'
                % (n, na, ref, com))

    def executar(disparo, d):
        from vapt.tela import edicao
        fam = conteudo['familias'][d['familia']]
        # decisao 199 (5; 0.10.0): a impressao da confirmacao leva o arquivo de edicao e o hash do layout de cada
        # arquivo como a janela mostra (a mesma previa da pagina)
        # n 216 (4): a confirmacao grava o id de onde a previa partiu de fato, o mesmo que a janela citou
        r, efetiva = previa_e_efetiva(d)
        layouts = edicao.hash_dos_layouts(r) if r is not None else None
        f = rascunho.confirmar_familia(pasta, d['familia'], d['versao'], disparo=disparo,
                                       job_id=conteudo['estado'].get('job_id'),
                                       laudo_atual=rascunho.laudo_sha256(pasta), edicoes=d['edicoes'],
                                       quebras=d.get('quebras', []),
                                       formatos=fam['formatos'], pecas=fam.get('pecas'), versoes=fam['versoes'],
                                       arquivo_de_edicao=fam.get('arquivo_de_edicao'), layouts=layouts,
                                       partida=fam.get('partida'), sem_edicao=fam.get('pecas_sem_edicao'),
                                       efetiva=efetiva)
        return {'familia': d['familia'], 'confirmada': f['confirmada']}
    def titulo(d):
        n = len(conteudo['familias'][d['familia']]['formatos'])
        return 'Confirmar a família' if n == 1 else 'Conferir os %d arquivos' % n
    return Ato(comando=rascunho.COMANDO_FAMILIA, titulo=titulo, texto=texto, sim=SIM, nao=NAO,
               executar=executar, validar=valido)


def _nomes(conteudo):
    """{id: nome do arquivo para o DA} (revisao da 0.10.0): a medida e o giro, como o passo 5; nunca o id interno."""
    from vapt.tela import estado
    return estado.nomes_da_tela(conteudo)


def quanto_do_tamanho(motivo):
    """'com 33% do tamanho' ou 'entre 28% e 33% do tamanho' (decisao 208): com que escala o conteudo copiado ficaria
    no arquivo de edicao da familia que a regra do tamanho separou ('escala') e, quando ela tem arquivo menor, no menor
    dela ('escala_menor'); percentuais inteiros, como no cabecalho da tela (tela.js, fraseDoTamanho)."""
    maior = int(round(float(motivo['escala']) * 100))
    menor = int(round(float(motivo.get('escala_menor', motivo['escala'])) * 100))
    if menor == maior:
        return 'com %d%% do tamanho' % maior
    return 'entre %d%% e %d%% do tamanho' % (menor, maior)


# decisao 215: a mensagem depois da copia do layout de outra familia, e quantos pontos que pedem ajuste a janela cita
MENSAGEM_COPIADA = 'O layout do %s foi copiado para o %s. Ajuste no palco o que precisar e confirme a família.'
FALHAS_NA_JANELA = 3  # numero-neutro: os pontos que pedem ajuste citados na janela da copia; o resto vira "E mais N."


def _atos_da_estrutura(pasta, conteudo):
    """Os atos da janela que mudam a estrutura da familia (decisao 199; 0.10.0), cada um com a confirmacao do DA:
      - familia_arquivo: "Trocar arquivo de edicao", so na familia sem edicao nem quebra de linha gravada;
      - familia_separar: "Separar em familia propria", um arquivo que nao e o de edicao, na familia de dois ou mais;
      - familia_juntar: "Juntar de volta", a familia de um arquivo separado volta para a de onde saiu; desde a
        decisao 208, tambem a familia que a regra do tamanho separou (separado_por_tamanho), com todos os arquivos;
      - familia_copiar: "Copiar o layout de outra familia" (decisao 215), de uma das familias da mesma orientacao que
        a tela oferece (copiar_de). Dados: {'familia', 'de', 'vista': {'de': {versao, edicoes, quebras}, 'para':
        {...}}}, a vista das duas familias como a pagina as mostra, que tem de ser a do rascunho gravado. A copia que
        nao se faz e recusada antes da janela, com a frase do motivo (Recusa). O executar so grava
        (vapt.tela.rascunho.copiar_layout).
    As familias sao as do conteudo da tela agora; depois do ato, a tela monta as familias de novo
    (vapt.tela.estado.montar, estrutura)."""
    from vapt.tela import rascunho
    from vapt.tela.servidor import Ato

    def familia(d, *extra):
        familias = conteudo.get('familias') or {}
        if not (_chaves(d, 'familia', *extra) and isinstance(d['familia'], str) and d['familia'] in familias):
            return None
        if any(not isinstance(d[k], str) for k in extra):
            return None
        return familias[d['familia']]

    def comum(disparo):
        return {'disparo': disparo, 'job_id': conteudo['estado'].get('job_id'),
                'laudo_atual': rascunho.laudo_sha256(pasta)}

    def trocar_valido(d):
        fam = familia(d, 'arquivo')
        if fam is None or d['arquivo'] not in fam['formatos'] or d['arquivo'] == fam.get('arquivo_de_edicao'):
            return False
        # so sem edicao: as edicoes sao fracoes do arquivo de edicao, e nunca mudam de base (resposta 2 do Duda)
        return not rascunho.edicoes_gravadas(pasta, d['familia']) and not rascunho.quebras_gravadas(pasta, d['familia'])

    def trocar_texto(d):
        nomes = _nomes(conteudo)
        fam = conteudo['familias'][d['familia']]
        # a versao escolhida na galeria e do arquivo de edicao de agora, e sai com a troca: a janela diz isso (revisao
        # da 0.10.0; nada calado)
        versao = rascunho.versao_gravada(pasta, d['familia'])
        if versao is not None:
            atual = fam.get('arquivo_de_edicao')
            sobre = ('A família ainda não tem edição sua. A versão que você escolheu na galeria do %s deixa de valer, '
                     'porque a galeria é do arquivo de edição: no %s, a família parte da primeira versão de novo.'
                     % (nomes.get(atual, atual), nomes.get(d['arquivo'], d['arquivo'])))
        else:
            sobre = 'A família ainda não tem edição sua, então nada se perde.'
        return ('Você passa a editar esta família no %s, e os outros arquivos seguem o layout dele. %s Ela pede a sua '
                'confirmação de novo.' % (nomes.get(d['arquivo'], d['arquivo']), sobre))

    def trocar_executar(disparo, d):
        fam = conteudo['familias'][d['familia']]
        rascunho.trocar_arquivo(pasta, d['familia'], d['arquivo'], formatos=fam['formatos'], **comum(disparo))
        return {'familia': d['familia'], 'arquivo_de_edicao': d['arquivo']}

    def separar_valido(d):
        fam = familia(d, 'arquivo')
        return fam is not None and len(fam['formatos']) > 1 and d['arquivo'] in fam['formatos'] and \
            d['arquivo'] != fam.get('arquivo_de_edicao')

    def separar_texto(d):
        return ('O %s sai desta família e vira uma família própria, editada nele mesmo. Esta família pede a sua '
                'confirmação de novo. Você pode juntar o arquivo de volta depois, com um clique.'
                % _nomes(conteudo).get(d['arquivo'], d['arquivo']))

    def separar_executar(disparo, d):
        fam = conteudo['familias'][d['familia']]
        rascunho.separar(pasta, d['familia'], d['arquivo'], formatos=fam['formatos'],
                         arquivo_de_edicao=fam.get('arquivo_de_edicao'), **comum(disparo))
        return {'familia': d['familia'], 'separado': d['arquivo']}

    def juntar_valido(d):
        fam = familia(d)
        if fam is None or not fam.get('separado_de') or fam['separado_de'] not in conteudo['familias']:
            return False
        # decisao 208: a familia que a regra do tamanho separou volta inteira, com os arquivos que tiver
        return bool(fam.get('separado_por_tamanho')) or len(fam['formatos']) == 1

    def juntar_texto(d):
        nomes = _nomes(conteudo)
        fam = conteudo['familias'][d['familia']]
        if fam.get('separado_por_tamanho'):
            mae = conteudo['familias'][fam['separado_de']]
            ref = mae.get('arquivo_de_edicao')
            lista = [nomes.get(f, f) for f in fam['formatos']]
            quem = ('O %s volta' % lista[0] if len(lista) == 1 else
                    'Os arquivos %s e %s voltam' % (', '.join(lista[:-1]), lista[-1]))
            # a frase do cabecalho da tela, com a escala em percentual inteiro (tela.js, montarCabecalho)
            return ('%s para a família do %s e %s a seguir o layout do arquivo de edição dela. Copiado, o conteúdo '
                    'fica %s. O que você editou aqui fica guardado e não vale lá. A família que recebe %s pede a sua '
                    'confirmação de novo.'
                    % (quem, nomes.get(ref, ref), 'passa' if len(lista) == 1 else 'passam',
                       quanto_do_tamanho(fam['separado_por_tamanho']),
                       'o arquivo' if len(lista) == 1 else 'os arquivos'))
        return ('O %s volta para a família de onde saiu e passa a seguir o layout do arquivo de edição dela. O que '
                'você editou aqui fica guardado e não vale lá. A família de onde ele saiu pede a sua confirmação de '
                'novo.' % nomes.get(fam['formatos'][0], fam['formatos'][0]))

    def juntar_executar(disparo, d):
        fam = conteudo['familias'][d['familia']]
        if fam.get('separado_por_tamanho'):
            mae = conteudo['familias'][fam['separado_de']]
            rascunho.juntar_por_tamanho(pasta, fam['separado_de'], fam['formatos'], formatos=mae['formatos'],
                                        filha=d['familia'], **comum(disparo))
            return {'familia': fam['separado_de'], 'juntados': list(fam['formatos'])}
        rascunho.juntar(pasta, fam['separado_de'], fam['formatos'][0], **comum(disparo))
        return {'familia': fam['separado_de'], 'juntado': fam['formatos'][0]}

    # decisao 215: copiar o layout de outra familia da mesma orientacao. A conta e a conferencia sao do Editor da tela
    # (conteudo['copiar'], guardadas nele: a tela montada de novo traz Editor novo e nada velho); o ato so confere o
    # pedido, monta a janela e grava
    def gravada(gid):
        return _gravada(pasta, gid)

    def versao_da_pagina(gid, f):
        # n 216 (4): a versao gravada que a galeria nao tem mais, como a pagina a recebe (rascunho.versao_da_pagina,
        # com a confirmacao velha para a tela ja tirada)
        return _versao_da_pagina(f, (conteudo.get('familias') or {}).get(gid))

    def vista_gravada(gid, v):
        # a familia que a janela mostra e a do rascunho gravado (a pagina manda {versao, edicoes, quebras} das duas); a
        # versao conta como gravada ou como a pagina a recebe (n 216, 4: a regular que saiu da galeria)
        f = gravada(gid)
        return _chaves(v, 'versao', 'edicoes', 'quebras') and \
            v['versao'] in (f.get('versao'), versao_da_pagina(gid, f)) and \
            (v['edicoes'], v['quebras']) == (f.get('edicoes') or [], f.get('quebras') or [])

    def nomes_da_copia(d):
        nomes, fams = _nomes(conteudo), conteudo['familias']
        dest, orig = fams[d['familia']].get('arquivo_de_edicao'), fams[d['de']].get('arquivo_de_edicao')
        return nomes.get(dest, dest), nomes.get(orig, orig)

    def copiar_valido(d):
        from vapt.tela.servidor import Recusa
        familias = conteudo.get('familias') or {}
        if not _chaves(d, 'familia', 'de', 'vista') or not isinstance(d['familia'], str) or \
                not isinstance(d['de'], str) or d['familia'] not in familias or d['de'] not in familias or \
                d['de'] == d['familia']:
            return False
        # so as origens que a tela oferece (Editor.origens_da_copia: a mesma orientacao, a escala que passa, sem a
        # mestre propria nem spec a confirmar, como origem e como destino)
        if d['de'] not in [o['familia'] for o in familias[d['familia']].get('copiar_de') or []] or \
                not callable(conteudo.get('copiar')):
            return False
        v = d['vista']
        if not _chaves(v, 'de', 'para') or not vista_gravada(d['de'], v['de']) or \
                not vista_gravada(d['familia'], v['para']):
            return False
        r = conteudo['copiar'](d['familia'], d['de'])
        return Recusa(recusa_da_copia(d, r)) if 'motivo' in r else True

    def recusa_da_copia(d, r):
        dest, orig = nomes_da_copia(d)
        if r['motivo'] == 'SEM_LAYOUT':
            return ('O arquivo de edição da família do %s está sem layout agora, e a tela mostra o motivo nele. '
                    'Resolva lá ou copie de outra família.' % orig)
        if r['motivo'] == 'ESCALA_PEQUENA':
            return ('No %s, o conteúdo do %s ficaria com %d%% do tamanho, pequeno demais. Escolha outra família.'
                    % (dest, orig, int(round(float(r['s']) * 100))))
        if r['motivo'] == 'FONTE':
            return 'No %s, %s: %s Nada foi gravado.' % (dest, r.get('nome') or 'um texto copiado', r['texto'])
        return 'O Vapt não conseguiu montar a cópia no %s. Nada foi gravado. Fale com a Trezion.' % dest

    def copiar_texto(d):
        from vapt.tela import edicao
        dest, orig = nomes_da_copia(d)
        r = conteudo['copiar'](d['familia'], d['de'])
        f = gravada(d['familia'])
        # a confirmacao dada noutra versao da galeria (decisoes-v1.md, n 218, 7) ja nao vale: a pagina mostra a familia
        # sem ela, e a janela tambem
        confirmada = rascunho.confirmada_na_galeria_de_agora(f)
        partes = ['O %s passa a partir do layout que o %s tem agora: a posição e o tamanho de cada elemento, os '
                  'elementos apagados, o texto editado, as quebras de linha e o alinhamento das linhas.' % (dest, orig)]
        if f.get('edicoes') or f.get('quebras'):
            # resposta 2 do Duda (26/11): o Desfazer tira a copia inteira e devolve a familia como estava
            # o Desfazer nao devolve a confirmacao da familia (revisao da 215)
            partes.append('As edições e as quebras de linha que você fez nesta família saem. Se mudar de ideia, '
                          'Desfazer tira a cópia inteira de uma vez e devolve as suas edições e quebras de linha%s'
                          % (', mas não devolve a confirmação.' if confirmada else '.'))
        s = float(r['s'])
        if s < edicao.S_IGUAL:
            partes.append('Para caber, o conteúdo fica com %d%% do tamanho que tem no %s.' % (int(round(s * 100)), orig))
        elif r.get('origem_menor'):
            # resposta 1 do Duda (26/11): do arquivo menor para o maior, copia e avisa
            partes.append('O %s é menor que o %s, e o Vapt não aumenta o conteúdo: ele fica do tamanho que tem no %s. '
                          'Aumente no palco o que precisar. Se der, faça o layout no arquivo maior e copie dele para '
                          'o menor.' % (orig, dest, orig))
        else:
            partes.append('O conteúdo fica do mesmo tamanho que tem no %s. O Vapt não aumenta o conteúdo: o espaço '
                          'que sobra fica entre os blocos.' % orig)
        # resposta 6 do Duda (26/11): as frases da escada ficam na janela e no resumo, nao no palco. Os ajustes para
        # caber ficam separados dos avisos do encaixe neste arquivo (o corte na borda, por exemplo)
        if r['ajustes']:
            partes.append('Para caber, o Vapt fez estes ajustes: %s' % ' '.join(r['ajustes']))
        if r['avisos']:
            partes.append('Neste arquivo: %s' % ' '.join(r['avisos']))
        if r['n_piso'] == 1:
            partes.append('No %s, um elemento fica abaixo do tamanho mínimo deste arquivo. Aumente no palco se '
                          'precisar.' % dest)
        elif r['n_piso']:
            partes.append('No %s, %d elementos ficam abaixo do tamanho mínimo deste arquivo. Aumente no palco os que '
                          'precisar.' % (dest, r['n_piso']))
        if r['falhas_d']:
            mais = len(r['falhas_d']) - FALHAS_NA_JANELA
            partes.append('Estes pontos pedem ajuste seu no %s: %s%s' % (
                dest, ' '.join(r['falhas_d'][:FALHAS_NA_JANELA]),
                (' E mais %d.' % mais) if mais > 0 else ''))
        if not r['frases'] and not r['n_piso'] and not r['falhas_d'] and s >= edicao.S_IGUAL and \
                not r.get('origem_menor'):
            partes.append('Tudo ficou como no %s.' % orig)
        if len(conteudo['familias'][d['familia']]['formatos']) > 1:
            partes.append('Os outros arquivos desta família seguem o layout novo do %s.' % dest)
        partes.append('É uma cópia: se você mexer depois na família do %s, este arquivo não muda.' % orig)
        partes.append('Esta família pede a sua confirmação de novo.' if confirmada else
                      'Confira e confirme a família depois.')
        return ' '.join(partes)

    def copiar_executar(disparo, d):
        from vapt.briefing import modelo
        fam = conteudo['familias'][d['familia']]
        r = conteudo['copiar'](d['familia'], d['de'])
        p = d['vista']['para']
        # a copia guardada no Editor leva a hora em que foi feita; a gravada leva a do clique (o Desfazer a cita)
        rascunho.copiar_layout(pasta, d['familia'], formatos=fam['formatos'], versao=r['versao'],
                               edicoes=r['edicoes'], quebras=r['quebras'],
                               copiado_de=dict(r['copiado_de'], em=modelo.agora()),
                               antes=(p['versao'], p['edicoes'], p['quebras']), versoes=fam.get('versoes'),
                               partida=fam.get('partida'), pecas=fam.get('pecas'),
                               sem_edicao=fam.get('pecas_sem_edicao'), **comum(disparo))
        dest, orig = nomes_da_copia(d)
        return {'familia': d['familia'], 'de': d['de'], 'situacao': r['situacao'],
                'mensagem': MENSAGEM_COPIADA % (orig, dest)}
    return {
        'familia_arquivo': Ato(comando=rascunho.COMANDO_TROCAR_ARQUIVO, titulo='Trocar o arquivo de edição',
                               texto=trocar_texto, sim='Trocar', nao=NAO, executar=trocar_executar,
                               validar=trocar_valido),
        'familia_separar': Ato(comando=rascunho.COMANDO_SEPARAR, titulo='Separar em família própria',
                               texto=separar_texto, sim='Separar', nao=NAO, executar=separar_executar,
                               validar=separar_valido),
        'familia_juntar': Ato(comando=rascunho.COMANDO_JUNTAR, titulo='Juntar de volta', texto=juntar_texto,
                              sim='Juntar', nao=NAO, executar=juntar_executar, validar=juntar_valido),
        'familia_copiar': Ato(comando=rascunho.COMANDO_COPIAR, titulo='Copiar o layout de outra família',
                              texto=copiar_texto, sim='Copiar', nao=NAO, executar=copiar_executar,
                              validar=copiar_valido),
    }


# revisao 0.9.3: o motivo da recusa do "Salvar e seguir", em portugues para o DA, na ordem do que ele resolve primeiro
MOTIVO_RASCUNHO_GRAVANDO = ('As suas últimas escolhas ainda estão sendo salvas no rascunho. Espere o selo dizer Salvo '
                            'no rascunho e clique de novo em Salvar e seguir.')
SEM_FAMILIAS = 'As famílias ainda não foram montadas. '
MOTIVOS_DO_SALVAR = {
    'sem_rascunho': MOTIVO_RASCUNHO_GRAVANDO,
    'modo_dados_sem_escolha': 'Escolha o modo de dados no passo 1.',
    'sem_formatos': 'O job ainda não tem formato com medida em pixels. Veja Valores de spec, no passo 1.',
    'formato_sem_medida': 'Um formato da folha tem duas medidas e espera a sua escolha em Valores de spec, no passo 1.',
    'rotacao_sem_escolha': 'Escolha o giro de cada formato no passo 1.',
    'formato_com_spec_por_confirmar': ('Um formato de uma família espera a confirmação de um valor de spec. Confirme '
                                       'os valores dele em Valores de spec, no passo 1, e depois confirme a família.'),
    'versao_que_a_familia_nao_tem': ('Uma família foi confirmada numa versão que ela não tem mais. Nas Famílias, '
                                     'escolha a versão e confirme a família de novo.'),
    'edicao_invalida': ('Uma edição feita numa família não vale mais com as escolhas de agora. Nas Famílias, confira as '
                        'edições e confirme a família de novo.'),
    'texto_sem_caractere': ('Um texto editado numa família usa uma letra que a fonte do job não tem. Nas Famílias, '
                            'troque a letra e confirme a família de novo.'),
    # 0.12.0: o alinhamento das linhas num texto que a tela nao alinha (o texto como imagem, por exemplo)
    'alinhamento_recusado': ('Um texto de uma família tem um alinhamento que não vale para ele. Nas Famílias, escolha o '
                             'alinhamento de novo e confirme a família.'),
    # decisao 199 (5): o layout de um arquivo saiu diferente do que o DA viu na confirmacao
    'layout_diferente_do_confirmado': ('O layout de um arquivo de uma família mudou depois da sua confirmação. Nas '
                                       'Famílias, confira os arquivos e confirme a família de novo.'),
    'briefing_invalido': ('As suas escolhas não formam um briefing que o Vapt consiga gravar. Peça ajuda ao Claude '
                          'e diga qual foi o seu último clique.'),
}
ORDEM_DO_SALVAR = ('rascunho_de_outro_laudo', 'sem_rascunho', 'modo_dados_sem_escolha', 'sem_formatos',
                   'formato_sem_medida', 'rotacao_sem_escolha', 'briefing_com_problema',
                   'formato_com_spec_por_confirmar', 'familia_sem_confirmacao', 'versao_que_a_familia_nao_tem',
                   'edicao_invalida', 'texto_sem_caractere', 'alinhamento_recusado', 'layout_diferente_do_confirmado',
                   'briefing_invalido')


def motivo_sem_familias(conteudo):
    """O motivo do "Salvar e seguir" sem familia nenhuma: o da espera das Familias, como o servidor a monta."""
    from vapt.tela import estado
    p3 = (conteudo.get('estado') or {}).get('passo_3') or {}
    m = p3.get('motivo') or {}
    return SEM_FAMILIAS + (m.get('texto') or p3.get('texto') or estado.AGUARDA_PASSO_2)


def motivo_do_salvar(pend, detalhes=None):
    """O texto da recusa do "Salvar e seguir" para o DA, pela primeira pendencia (salvar.pendencias) na ordem do que
    ele resolve primeiro. detalhes: o briefing montado e os erros inteiros da conferencia, para dizer as camadas."""
    from vapt.tela import servidor
    from vapt.tela import estado
    detalhes = detalhes or {}
    codigos = {p['codigo'] for p in pend}
    for codigo in ORDEM_DO_SALVAR + tuple(sorted(codigos - set(ORDEM_DO_SALVAR))):
        if codigo not in codigos:
            continue
        if codigo == 'rascunho_de_outro_laudo':
            return servidor.MOTIVO_PSD_RELIDO
        if codigo == 'familia_sem_confirmacao':
            n = sum(1 for p in pend if p['codigo'] == codigo)
            return 'Falta confirmar 1 família para salvar.' if n == 1 else \
                'Falta confirmar %d famílias para salvar.' % n
        if codigo == 'briefing_com_problema':
            m = None
            if detalhes.get('erros') is not None and detalhes.get('laudo') is not None:
                try:
                    from vapt.briefing import modelo as mb
                    resolvidas = mb.resolver(detalhes['laudo'], detalhes['briefing'])[0]
                except (KeyError, TypeError, ValueError):
                    resolvidas = {}
                m = estado.motivo_da_conferencia(detalhes['erros'], detalhes['laudo'], resolvidas)
            return m['texto'] if m else estado.AGUARDA_CONFERENCIA
        if codigo == 'layout_diferente_do_confirmado':
            p = next(x for x in pend if x['codigo'] == codigo)
            if p.get('nomes'):
                # revisao da 0.10.0: a frase diz o arquivo e a familia, pelo nome para o DA
                ns = p['nomes']
                quais = ('O layout do %s' % ns[0]) if len(ns) == 1 else \
                    ('O layout dos arquivos %s e %s' % (', '.join(ns[:-1]), ns[-1]))
                fam = ', na família do %s,' % p['nome_da_familia'] if p.get('nome_da_familia') else ''
                return ('%s%s ficou diferente do que você confirmou. A família voltou a pedir a sua confirmação: abra '
                        'a família, confira os arquivos e confirme de novo.' % (quais, fam))
        if codigo in MOTIVOS_DO_SALVAR:
            return MOTIVOS_DO_SALVAR[codigo]
    return MOTIVOS_DO_SALVAR['briefing_invalido']


def _ato_de_salvar(pasta, conteudo):
    """O ato "Salvar e seguir" (decisoes-v1.md, 167): com todas as familias confirmadas, grava o briefing confirmado e
    deriva os formatos (vapt.briefing.salvar, o mesmo gravador do "briefing confirmar" do terminal). O servidor
    recusa antes do dialogo quando falta alguma coisa (salvar.pendencias)."""
    from vapt.briefing import salvar
    from vapt.tela import rascunho
    from vapt.tela.servidor import Ato

    def valido(d):
        # a pagina manda o rascunho como a janela o mostra; ele tem de ser o gravado (revisao do M7a). Sem familia
        # (o passo 3 ainda espera o passo 2), nada e salvo. Revisao 0.9.3: a recusa que o DA resolve leva o motivo
        # em portugues (servidor.Recusa), e a pagina o mostra ao lado do botao
        from vapt.tela.servidor import Recusa
        if not _chaves(d, 'rascunho') or not isinstance(d['rascunho'], dict):
            return False
        if not conteudo.get('familias'):
            return Recusa(motivo_sem_familias(conteudo))
        versoes = {g: f.get('versoes') or [] for g, f in conteudo['familias'].items()}
        partidas = {g: f.get('partida') for g, f in conteudo['familias'].items()}
        if not rascunho.mesma_vista(pasta, d['rascunho'], versoes, partidas):
            return Recusa(MOTIVO_RASCUNHO_GRAVANDO)
        detalhes = {}
        pend = salvar.pendencias(pasta, conteudo, detalhes=detalhes)
        quedas = {p['familia']: p.get('formatos') or [] for p in pend if p['codigo'] == 'layout_diferente_do_confirmado'}
        if quedas:
            # decisao 199 (5; revisao da 0.10.0): a familia cujo layout saiu diferente do confirmado perde a
            # confirmacao, e a tela volta a mostrar "Confirmar familia", com a frase de quais arquivos mudaram. Sem
            # isto, o DA ficava com a familia confirmada e o "Salvar e seguir" recusando, sem saida
            rascunho.derrubar_por_layout(pasta, rascunho.laudo_sha256(pasta), quedas)
            nomes = _nomes(conteudo)
            for p in pend:
                if p['codigo'] == 'layout_diferente_do_confirmado':
                    ref = (conteudo['familias'].get(p['familia']) or {}).get('arquivo_de_edicao')
                    p['nomes'] = [nomes.get(f, f) for f in p.get('formatos') or []]
                    p['nome_da_familia'] = nomes.get(ref, ref) if ref else None
        return Recusa(motivo_do_salvar(pend, detalhes)) if pend else True

    def texto(_d):
        n = len(conteudo['familias'])
        quantas = 'a família confirmada' if n == 1 else 'as %d famílias confirmadas' % n
        laudo = _laudo(pasta) or {}
        quadros = bool((laudo.get('documento') or {}).get('quadros'))
        quantas += ', a prancheta da peça' if quadros else ''
        return ('O briefing do job fica salvo com %s, o giro de cada formato, as funções e o design system que você '
                'escolheu. O Vapt refaz cada formato a partir dele, e a versão anterior do briefing fica guardada.'
                % quantas)

    def executar(disparo, _d):
        r = salvar.salvar(pasta, conteudo, disparo)
        # 0.9.6: a tela diz quando a derivacao nao gravou o layout (nunca "salvo" calado) e quais formatos ficaram
        # sem layout, pela medida
        nomes = {f['id']: '%sx%s' % (f.get('largura'), f.get('altura'))
                 for f in (r.get('briefing') or {}).get('formatos') or []}
        return {'salvo': True, 'derivado': r['derivado'],
                'sem_layout': [nomes.get(fid, fid) for fid in r.get('sem_layout') or []]}
    return Ato(comando=salvar.COMANDO, titulo='Salvar o briefing', texto=texto, sim=SIM, nao=NAO, executar=executar,
               validar=valido)
