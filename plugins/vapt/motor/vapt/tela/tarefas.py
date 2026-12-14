# -*- coding: utf-8 -*-
"""Tarefas longas da tela em segundo plano (M7b, passo B1 do plano; decisoes do Duda Q3, Q4 e Q14).

Um ato da tela que demora (o render dos formatos afetados, no B2) nao roda no fio do pedido HTTP: o servidor da tela
(vapt.tela.servidor) confirma o ato, responde 202 com o id da tarefa e a pagina acompanha por /api/tarefa/<id>.
Regras:
  - um fio de trabalho unico por servidor, daemon, que nunca termina e roda uma tarefa por vez (o mesmo cuidado do fio
    do HiGHS, decisoes-v1.md, 172: um fio que nasce e morre a cada pedido ja travou a tela);
  - a tarefa segura a trava do job (job.nucleo.Trava) do inicio ao fim. A trava e pega no fio do pedido, antes de a
    tarefa existir (job ocupado: o ato e recusado), e solta no fio de trabalho quando a tarefa acaba. Enquanto isso a
    tela mostra o trabalho em andamento com a edicao bloqueada, e nao o aviso de job ocupado;
  - a tarefa diz a etapa e o formato (progresso) e para quando pedem (parar), entre formatos e entre as etapas do
    render (vapt.render.execucao). O formato cortado nao grava master: ele pede render de novo, e os prontos ficam;
  - o marcador render/em-andamento.json (ESQUEMA_MARCADOR) fica no job enquanto a tarefa roda, com o PID e a
    identidade do processo, os formatos e os prontos, e sai quando ela acaba com a janela aberta (o DA viu o fim na
    tela). Quando a janela fecha no meio (fechar), o motor pede a parada, espera no maximo tela.parar_max_s, grava
    render/<formato>/parada.json no formato cortado e deixa o marcador como "parada";
  - a tarefa sem marcador (o preparo de um pedido, M7b, B2: so le o job) nao grava marcador nem parada. So o render
    corta formato (TAREFAS_QUE_CORTAM): a aprovacao cortada pela janela grava o marcador, com o aviso dela, e nenhuma
    parada de render (revisao do M7b, fase B);
  - a tarefa que termina todos os formatos acaba "feita", mesmo com o Cancelar ou o fechar da janela chegando tarde
    (depois da ultima conferencia de parar): nada ficou pela metade, o marcador sai e a reabertura nao avisa (revisao
    do M7b, fase B). "cancelada" fica para a tarefa que deixou formato por fazer, ou para o preparo cancelado;
  - a situacao final aparece na vista so junto com o fim: quem ve "feita" ja acha a trava do job solta;
  - na abertura seguinte da tela (recuperar, chamado pelo processo de fundo antes de montar o conteudo), o marcador
    vira um aviso na tela e sai. Quando o processo dele morreu com a trava presa, o motor tira a trava, sem pedir ao
    DA para apagar arquivo. A trava de outro processo, ou de um processo que ainda roda, fica.
Os textos sao do motor, para o DA, sem comando nem nome de arquivo. O motivo da parada vai como codigo; o o_que_fazer
do erro (que fala com a Trezion e cita comando) nunca chega a tela.
"""
import os
import queue
import re
import secrets
import threading
import time
from pathlib import Path

from vapt import rastro
from vapt.vocabulario import motivos as vmot

ARQUIVO_MARCADOR = Path('render') / 'em-andamento.json'
ESQUEMA_MARCADOR = 'tela-tarefa/1'
ID_TAREFA = re.compile(r'^[0-9a-f]{32}$')
# decisao 232: a pagina le as vivas e a feita na tabela de vapt.tela.vocabulario_da_pagina
SITUACOES_VIVAS = ('na_fila', 'rodando')
SITUACAO_FEITA = 'feita'
SITUACOES = SITUACOES_VIVAS + (SITUACAO_FEITA, 'cancelada', 'parou')
MOTIVO_JANELA_FECHADA = 'janela_fechada'
MOTIVO_PARADO = 'parado'  # o motivo do ErroRender que o render levanta quando pedem a parada entre etapas
TAREFA_PREPARO = 'preparo'  # o nome da tarefa do preparo de um pedido (servidor.Ato.preparar; M7b, B2)
TAREFAS_QUE_CORTAM = ('render',)  # as tarefas cujo formato cortado ganha a parada do render
PID_MAX = 2 ** 32  # numero-neutro: o PID do Windows e um DWORD; o marcador mexido com outro numero conta como ilegivel
TEXTOS = {
    'na_fila': 'O trabalho vai começar.',
    'rodando': 'O Vapt está trabalhando nos formatos. A edição fica parada até ele terminar.',
    'feita': 'O trabalho terminou.',
    'cancelada': 'O trabalho foi cancelado. Os formatos prontos ficaram como estão. O formato que estava no meio fica '
                 'para depois.',
    'parou': 'O trabalho parou por um problema. Os formatos prontos ficaram como estão. Se acontecer de novo, chame a '
             'Trezion.',
}
TEXTOS_POR_TAREFA = {
    'render': {
        'na_fila': 'O render vai começar.',
        'rodando': 'O Vapt está renderizando. A edição fica parada até o render terminar.',
        'feita': 'O render terminou.',
        'cancelada': 'O render foi cancelado. Os formatos prontos ficaram renderizados. O formato que estava no meio '
                     'pede render de novo.',
        'parou': 'O render parou por um problema. Os formatos prontos ficaram renderizados. Os outros pedem render de '
                 'novo. Se acontecer de novo, chame a Trezion.',
    },
    # o ato de aprovar da tela (M7b, B4): a confirmacao confere de novo e grava a aprovacao de cada formato marcado
    'aprovar': {
        'na_fila': 'A aprovação vai começar.',
        'rodando': 'O Vapt está conferindo e gravando a sua aprovação.',
        'feita': 'A aprovação está gravada.',
        'cancelada': 'A aprovação foi cancelada. Nada foi gravado.',
        'parou': 'A aprovação parou por um problema. Nada foi gravado. Se acontecer de novo, chame a Trezion.',
    },
    # o preparo do pedido de um ato longo (M7b, B2): o motor confere os formatos antes de pedir a confirmacao do DA
    TAREFA_PREPARO: {
        'na_fila': 'O Vapt vai conferir os formatos.',
        'rodando': 'O Vapt está conferindo os formatos antes de pedir a sua confirmação.',
        'feita': 'Os formatos estão conferidos. Falta a sua confirmação.',
        'cancelada': 'A conferência dos formatos foi cancelada. Nada mudou no job.',
        'parou': 'A conferência dos formatos parou por um problema. Nada mudou no job.',
    },
}
# o texto da tarefa que parou por um motivo que o DA entende (M7b, B2), no lugar do texto da situacao
TEXTOS_POR_MOTIVO = {
    'formato_bloqueado': 'Um dos formatos ainda não pode ir para o render. Ele precisa de um ajuste antes. '
                         'Nada mudou no job.',
    'contrato_mudou': 'Um formato mudou depois da sua confirmação e ficou sem render. Ele pede render de novo. '
                      'Os outros formatos seguiram.',
    # o ato de aprovar (M7b, B4)
    'formato_com_falha': 'Um dos formatos ainda não pode ser aprovado. Ele precisa de um render novo ou de um ajuste '
                         'antes. Nada mudou no job.',
    vmot.FALTA_SENTIDO: 'Um formato vai girado para o veículo. Escolha para que lado ele gira antes de aprovar.',
    'sentido_recusado': 'O lado do giro escolhido não serve para este formato. Nada mudou no job.',
    'mudou_durante_a_confirmacao': 'Um formato mudou depois que a confirmação abriu. Nada foi gravado. Peça a '
                                   'aprovação de novo.',
    # Linhas do DA (0.9.4): o preparo do render recusa o formato em que o texto editado passa da borda, e o render que
    # para porque um texto passou da borda diz isso, nunca o problema generico
    # revisao 0.9.4: a familia salva antes (a derivacao gravada nao e a de agora) pede "Salvar e seguir" de novo
    'derivacao_velha': 'A família de um formato precisa ser salva de novo. Clique em Salvar e seguir e peça o render '
                       'de novo. Nada mudou no job.',
    # 03/12: todos os formatos pedidos estao em familia sem confirmacao; o preparo para sem dialogo
    vmot.FAMILIA_SEM_CONFIRMACAO: ('Os formatos pedidos não estão numa família confirmada. Confirme a família, '
                                   'clique em Salvar e seguir e peça o render de novo. Nada foi renderizado.'),
    'texto_editado_cortado': 'O render de um formato parou porque um texto passou da borda dele. Volte à família, '
                             'ajuste o texto e peça o render de novo. Os formatos prontos ficaram renderizados.',
    'tinta_fora_da_caixa_validada': 'O render de um formato parou porque um texto saiu do lugar que a família mostra. '
                                    'Volte à família, confira o texto e peça o render de novo. Os formatos prontos '
                                    'ficaram renderizados.',
}
# o mesmo texto com o nome do formato (0.9.4): a resposta da tarefa diz quais formatos ('formatos' do preparo, ou
# 'pararam' e 'nomes' do render). {motivo: (um formato, varios formatos)}, com {formatos} no lugar dos nomes
TEXTOS_POR_MOTIVO_COM_FORMATO = {
    'derivacao_velha': (
        'A família do formato {formatos} precisa ser salva de novo. Clique em Salvar e seguir e peça o render de '
        'novo. Nada mudou no job.',
        'As famílias dos formatos {formatos} precisam ser salvas de novo. Clique em Salvar e seguir e peça o render '
        'de novo. Nada mudou no job.'),
    'texto_editado_cortado': (
        'O render do formato {formatos} parou porque um texto passou da borda dele. Volte à família, ajuste o texto '
        'e peça o render de novo. Os formatos prontos ficaram renderizados.',
        'O render dos formatos {formatos} parou porque um texto passou da borda deles. Volte à família, ajuste o '
        'texto e peça o render de novo. Os formatos prontos ficaram renderizados.'),
    'tinta_fora_da_caixa_validada': (
        'O render do formato {formatos} parou porque um texto saiu do lugar que a família mostra. Volte à família, '
        'confira o texto e peça o render de novo. Os formatos prontos ficaram renderizados.',
        'O render dos formatos {formatos} parou porque um texto saiu do lugar que a família mostra. Volte à família, '
        'confira o texto e peça o render de novo. Os formatos prontos ficaram renderizados.'),
}
# 03/12 (decisao do Duda): o render pula o formato de familia sem confirmacao (vapt.render.execucao.
# sem_familia_confirmada) e diz quais ficam sem arte e por que, na janela antes do render e no fim dele. A familia
# confirmada so chega a derivacao no "Salvar e seguir" (o "Confirmar família" grava so o rascunho), e a frase diz isso
# 0.38.0 (decisoes-v1.md, n 248 (5)): a frase em duas partes, o fato e o pedido. O fim do render com formato que
# mudou poe os fatos primeiro e o pedido uma vez so, no fim. SEM_ARTE (a janela antes do render, o comando e o fim
# do lote) e as duas juntas, como antes
SEM_ARTE_FATO = ('O formato {formatos} fica sem arte porque a família dele não está confirmada.',
                 'Os formatos {formatos} ficam sem arte porque não estão numa família confirmada.')
SEM_ARTE_PEDIDO = ('Confirme a família, clique em Salvar e seguir e peça o render de novo.',
                   'Confirme as famílias deles, clique em Salvar e seguir e peça o render de novo.')
SEM_ARTE = tuple('%s %s' % par for par in zip(SEM_ARTE_FATO, SEM_ARTE_PEDIDO))
# 0.38.0 (n 248 (6)) e 0.40.0 (n 250 (1) e (2)): a frase dos sem arte sem o pedido de render. E a forma que
# pedido_uma_vez monta quando outra frase depois dela pede o render, na parada e no Cancelar. Quando ela e o unico
# pedido da mensagem, fica inteira (SEM_ARTE): no problema geral, que so diz quem pede render, e no Cancelar so com o
# formato do meio. O motor nao usa esta constante; ela fica como referencia dos testes, que travam que a forma
# montada e igual a ela
SEM_ARTE_SEM_RENDER = ('Confirme a família e clique em Salvar e seguir.',
                       'Confirme as famílias deles e clique em Salvar e seguir.')
PEDE_O_RENDER = 'peça o render de novo'
# 0.40.0 (decisoes-v1.md, n 250 (2)): o pedido no fim de uma frase que diz o que fazer antes dele ("Volte à família,
# ajuste o texto e peça o render de novo.", "Confirme a família, clique em Salvar e seguir e peça o render de novo.").
# Sem o pedido, a frase fica com o que fazer: "Volte à família e ajuste o texto.", "Confirme a família e clique em
# Salvar e seguir."
PEDIDO_NO_FIM_DA_FRASE = re.compile(r', ([^,.]+) e %s\.' % PEDE_O_RENDER)
NADA_RENDERIZADO = 'Nada foi renderizado.'
# todos os formatos pedidos cairam: o preparo para sem dialogo, com os formatos na resposta
TEXTOS_POR_MOTIVO_COM_FORMATO[vmot.FAMILIA_SEM_CONFIRMACAO] = tuple('%s %s' % (x, NADA_RENDERIZADO) for x in SEM_ARTE)


def texto_sem_arte(nomes, partes=SEM_ARTE):
    """A frase dos formatos que ficam sem arte por estarem em familia sem confirmacao, ou None sem formato. partes:
    o par (um formato, varios) da frase, SEM_ARTE inteira ou uma das partes (0.38.0)."""
    nomes = [str(n) for n in nomes or []]
    if not nomes:
        return None
    return partes[0 if len(nomes) == 1 else 1].format(formatos=_lista_de_nomes(nomes))


def pedido_uma_vez(texto):
    """0.40.0 (n 250 (2)): o pedido de render sai uma vez so na mensagem, na ultima frase que o traz. As frases de
    antes ficam so com o que ajustar (PEDIDO_NO_FIM_DA_FRASE). As que dizem quem "pede render de novo" sao afirmacao
    e nao mudam."""
    ultimo = texto.lower().rfind(PEDE_O_RENDER)
    return PEDIDO_NO_FIM_DA_FRASE.sub(lambda m: m.group(0) if m.end() > ultimo else ' e %s.' % m.group(1), texto)


def _nomes_sem_arte(resposta):
    r = resposta if isinstance(resposta, dict) else {}
    lista = r.get('sem_familia') if isinstance(r.get('sem_familia'), list) else []
    return [x.get('nome') or x.get('id') for x in lista if isinstance(x, dict)]


def _lista_de_nomes(nomes):
    return nomes[0] if len(nomes) == 1 else '%s e %s' % (', '.join(nomes[:-1]), nomes[-1])


# 0.15.0: o motivo de cada formato que o portao do aprovar recusou, em palavras do DA (o codigo e o de
# vapt.entrega.portao e vapt.entrega.codificar). {codigo: (um formato, varios formatos)}, com {formatos} no lugar dos
# nomes. O codigo sem frase aqui cai na frase geral (FALHA_DO_APROVAR)
TEXTOS_DA_FALHA_DO_APROVAR = {
    'sem_tipos_aceitos_confirmados': (
        'A folha de spec não diz o tipo de arquivo do formato {formatos}. Escolha JPEG ou PNG em O que eu li, nos '
        'valores de spec, e aprove de novo.',
        'A folha de spec não diz o tipo de arquivo dos formatos {formatos}. Escolha JPEG ou PNG em O que eu li, nos '
        'valores de spec, e aprove de novo.'),
    'formato_sem_spec_confirmada': (
        'O formato {formatos} não tem a medida confirmada na spec. Confirme em O que eu li e aprove de novo.',
        'Os formatos {formatos} não têm a medida confirmada na spec. Confirme em O que eu li e aprove de novo.'),
    'sem_tipo_com_encoder': (
        'A folha de spec do formato {formatos} só aceita tipos de arquivo que o Vapt ainda não entrega. O Vapt '
        'entrega JPEG e PNG.',
        'A folha de spec dos formatos {formatos} só aceita tipos de arquivo que o Vapt ainda não entrega. O Vapt '
        'entrega JPEG e PNG.'),
    'contrato_desatualizado': (
        'O formato {formatos} mudou depois do último render. Peça o render de novo e aprove depois.',
        'Os formatos {formatos} mudaram depois do último render. Peça o render de novo e aprove depois.'),
    'cor_de_achatamento_nao_definida': (
        'O formato {formatos} tem partes transparentes, e o arquivo final não leva transparência. Falta dizer a cor '
        'do fundo para ele.',
        'Os formatos {formatos} têm partes transparentes, e o arquivo final não leva transparência. Falta dizer a cor '
        'do fundo para eles.'),
    # decisoes-v1.md, n 225 (resposta 6 do Duda, 03/12): a frase do painel (vapt.tela.estado.FALTA_CONFIRMAR_A_FAMILIA),
    # com os formatos. Ela vem antes das outras do mesmo formato (PRIMEIRA_FALHA_DO_APROVAR): o render novo nao sai
    # antes da confirmacao
    vmot.FAMILIA_SEM_CONFIRMACAO: (
        'Falta confirmar a família do formato {formatos}. Depois, clique em Salvar e seguir.',
        'Falta confirmar a família dos formatos {formatos}. Depois, clique em Salvar e seguir.'),
}
PRIMEIRA_FALHA_DO_APROVAR = vmot.FAMILIA_SEM_CONFIRMACAO
FALHA_DO_APROVAR = (
    'O formato {formatos} ainda não pode ser aprovado. Ele precisa de um render novo ou de um ajuste antes.',
    'Os formatos {formatos} ainda não podem ser aprovados. Eles precisam de um render novo ou de um ajuste antes.')
NADA_MUDOU = 'Nada mudou no job.'


def texto_da_falha_do_aprovar(com_falha):
    """0.15.0: o texto do aprovar que parou no portao, com os formatos e o motivo de cada grupo (os formatos com o
    mesmo motivo juntos, na ordem do pedido), no singular ou no plural. com_falha: [{'id', 'nome', 'codigos'}]. None
    sem formato."""
    grupos = {}
    for x in com_falha or []:
        if not isinstance(x, dict):
            continue
        codigos = [c for c in x.get('codigos') or [] if c in TEXTOS_DA_FALHA_DO_APROVAR]
        if PRIMEIRA_FALHA_DO_APROVAR in codigos:
            codigos = [PRIMEIRA_FALHA_DO_APROVAR]  # n 225: a familia sem confirmacao vem antes do render
        chave = codigos[0] if codigos else None
        grupos.setdefault(chave, []).append(str(x.get('nome') or x.get('id')))
    if not grupos:
        return None
    partes = []
    for chave, nomes in grupos.items():
        par = TEXTOS_DA_FALHA_DO_APROVAR.get(chave, FALHA_DO_APROVAR)
        partes.append(par[0 if len(nomes) == 1 else 1].format(formatos=_lista_de_nomes(nomes)))
    return ' '.join(partes + [NADA_MUDOU])


# 0.37.0 (decisoes-v1.md, n 247, R6): o render que parou porque formatos mudaram depois da confirmacao diz quais, no
# singular ou no plural, e se os outros formatos do lote sairam. A pagina deixa de juntar "Formatos:" no fim
CONTRATO_MUDOU = 'contrato_mudou'
MUDOU_UM = 'O formato {formatos} mudou depois da sua confirmação e ficou sem render.'
MUDARAM_COM_OUTROS = 'Os formatos {formatos} mudaram depois da sua confirmação e ficaram sem render.'
MUDARAM_SEM_OUTROS = 'Os formatos {formatos} mudaram depois da sua confirmação. Nenhum foi renderizado.'
OUTROS_RENDERIZADOS = 'Os outros ficaram renderizados.'
PECA_O_RENDER = 'Peça o render de novo.'
# 0.38.0 (n 248 (6)): o render que parou por outro motivo, ou que o Cancelar cortou, diz no fim quem tambem mudou
TAMBEM_PEDE_RENDER = (
    'O formato {formatos} também pede render de novo, porque mudou depois da sua confirmação.',
    'Os formatos {formatos} também pedem render de novo, porque mudaram depois da sua confirmação.')
# 0.38.0 (n 248 (6)): o problema geral do render (o motivo sem frase propria) diz qual formato parou; o resto da
# frase e o de TEXTOS_POR_TAREFA['render']['parou']
RENDER_PAROU_COM_FORMATO = (
    'O render do formato {formatos} parou por um problema. Os formatos prontos ficaram renderizados. Os outros pedem '
    'render de novo. Se acontecer de novo, chame a Trezion.',
    'O render dos formatos {formatos} parou por um problema. Os formatos prontos ficaram renderizados. Os outros '
    'pedem render de novo. Se acontecer de novo, chame a Trezion.')
# 0.38.0 (n 248 (6)): o Cancelar antes de qualquer formato pronto nao diz que os prontos ficaram
RENDER_CANCELADO_SEM_PRONTOS = 'O render foi cancelado. O formato que estava no meio pede render de novo.'
# 0.39.0 (n 249 (2)): sem nenhum formato pronto, a frase sai de toda parada do render, como saiu do Cancelar
PRONTOS_RENDERIZADOS = 'Os formatos prontos ficaram renderizados.'
# 0.39.0 (n 249 (3) e (4)): com dois ou mais motivos no lote, ou depois do Cancelar, cada motivo ganha a sua frase. O
# problema geral diz quem pede render (sem "Os outros", que contaria tambem os formatos dos outros motivos), e os
# prontos vem uma vez so, no fim do bloco
PAROU_POR_PROBLEMA = ('O render do formato {formatos} parou por um problema.',
                      'O render dos formatos {formatos} parou por um problema.')
PEDE_RENDER_DE_NOVO = ('Ele pede render de novo.', 'Eles pedem render de novo.')
CHAME_A_TREZION = 'Se acontecer de novo, chame a Trezion.'


def _nomes_que_mudaram(r):
    mudaram = r.get('mudaram') if isinstance(r.get('mudaram'), list) else []
    por_nome = r.get('nomes') if isinstance(r.get('nomes'), dict) else {}
    return [str(por_nome.get(f, f)) for f in mudaram if isinstance(f, str)]


def texto_do_contrato_mudou(resposta):
    """A frase do render que parou com formato que mudou depois da confirmacao, com os nomes ('mudaram' e 'nomes' da
    resposta do render) e com os outros renderizados quando algum saiu ('feitos'). None sem formato."""
    r = resposta if isinstance(resposta, dict) else {}
    nomes = _nomes_que_mudaram(r)
    if not nomes:
        return None
    saiu = bool(r.get('feitos'))
    if len(nomes) == 1:
        partes = [MUDOU_UM] + ([OUTROS_RENDERIZADOS] if saiu else [])
    elif saiu:
        partes = [MUDARAM_COM_OUTROS, OUTROS_RENDERIZADOS]
    else:
        partes = [MUDARAM_SEM_OUTROS]
    return ' '.join(partes + [PECA_O_RENDER]).format(formatos=_lista_de_nomes(nomes))


def texto_do_contrato_mudou_sem_arte(resposta):
    """0.38.0 (n 248 (5)): o render que parou com formato que mudou e formato sem arte. Os fatos primeiro e um pedido
    so, no fim: quem mudou, quem ficou sem arte, o resultado (os outros renderizados, ou nada) e o pedido dos sem arte.
    None sem formato que mudou ou sem formato sem arte."""
    r = resposta if isinstance(resposta, dict) else {}
    nomes = _nomes_que_mudaram(r)
    sem_arte = _nomes_sem_arte(r)
    if not nomes or not sem_arte:
        return None
    mudou = (MUDOU_UM if len(nomes) == 1 else MUDARAM_COM_OUTROS).format(formatos=_lista_de_nomes(nomes))
    resultado = OUTROS_RENDERIZADOS if r.get('feitos') else NADA_RENDERIZADO
    return ' '.join([mudou, texto_sem_arte(sem_arte, SEM_ARTE_FATO), resultado,
                     texto_sem_arte(sem_arte, SEM_ARTE_PEDIDO)])


def texto_tambem_mudou(resposta):
    """0.38.0 (n 248 (6)): a frase que o render parado por outro motivo, ou cortado, junta no fim quando formatos
    mudaram depois da confirmacao. None sem formato que mudou."""
    nomes = _nomes_que_mudaram(resposta if isinstance(resposta, dict) else {})
    if not nomes:
        return None
    return TAMBEM_PEDE_RENDER[0 if len(nomes) == 1 else 1].format(formatos=_lista_de_nomes(nomes))


def texto_do_problema_do_render(resposta):
    """0.38.0 (n 248 (6)): o render que parou por um problema sem frase propria, com os formatos que pararam assim
    ('pararam' e 'nomes' da resposta). None sem formato."""
    r = resposta if isinstance(resposta, dict) else {}
    pararam = r.get('pararam') if isinstance(r.get('pararam'), dict) else {}
    por_nome = r.get('nomes') if isinstance(r.get('nomes'), dict) else {}
    nomes = [str(por_nome.get(f, f)) for f, m in pararam.items()
             if m not in TEXTOS_POR_MOTIVO and m not in TEXTOS_POR_MOTIVO_COM_FORMATO]
    if not nomes:
        return None
    texto = RENDER_PAROU_COM_FORMATO[0 if len(nomes) == 1 else 1].format(formatos=_lista_de_nomes(nomes))
    return texto if r.get('feitos') else sem_prontos(texto)


def sem_prontos(texto):
    """0.39.0 (n 249 (2)): a frase da parada sem "Os formatos prontos ficaram renderizados.", para o lote sem formato
    pronto."""
    return ' '.join(texto.replace(PRONTOS_RENDERIZADOS, ' ').split())


def texto_das_paradas(resposta, prontos, cancelado=False):
    """0.39.0 (n 249 (3) e (4)): os formatos de 'pararam' agrupados por motivo, na ordem em que pararam, cada grupo
    com a sua frase (o problema geral junta os motivos sem frase propria, como texto_do_problema_do_render), e os
    prontos uma vez so, no fim. None com menos de dois grupos fora do Cancelar (a frase de um motivo so fica a de
    antes). cancelado: o bloco que vem depois da frase do Cancelar, sem o formato do corte (MOTIVO_PARADO) e sem os
    prontos, que ela ja diz."""
    r = resposta if isinstance(resposta, dict) else {}
    pararam = r.get('pararam') if isinstance(r.get('pararam'), dict) else {}
    por_nome = r.get('nomes') if isinstance(r.get('nomes'), dict) else {}
    grupos = {}
    for f, m in pararam.items():
        if cancelado and m == MOTIVO_PARADO:
            continue
        chave = m if m in TEXTOS_POR_MOTIVO_COM_FORMATO else None
        grupos.setdefault(chave, []).append(str(por_nome.get(f, f)))
    if not grupos or (len(grupos) == 1 and not cancelado):
        return None
    partes = []
    for chave, nomes in grupos.items():
        i = 0 if len(nomes) == 1 else 1
        if chave is None:
            frase = ' '.join([PAROU_POR_PROBLEMA[i], PEDE_RENDER_DE_NOVO[i], CHAME_A_TREZION])
        else:
            frase = sem_prontos(TEXTOS_POR_MOTIVO_COM_FORMATO[chave][i])
        partes.append(frase.format(formatos=_lista_de_nomes(nomes)))
    if prontos and not cancelado:
        partes.append(PRONTOS_RENDERIZADOS)
    return ' '.join(partes)


def texto_do_motivo(motivo, resposta):
    """O texto para o DA da tarefa que parou pelo motivo, com o nome dos formatos quando a resposta os diz (0.9.4), ou
    None sem texto para o motivo."""
    r = resposta if isinstance(resposta, dict) else {}
    if motivo == 'formato_com_falha' and isinstance(r.get('com_falha'), list):
        texto = texto_da_falha_do_aprovar(r['com_falha'])
        if texto:
            return texto
    if motivo == CONTRATO_MUDOU:
        texto = texto_do_contrato_mudou(r)
        if texto:
            return texto
    par = TEXTOS_POR_MOTIVO_COM_FORMATO.get(motivo)
    nomes = []
    if par is not None:
        if isinstance(r.get('formatos'), list):
            nomes = [str(x.get('nome') or x.get('id')) for x in r['formatos'] if isinstance(x, dict)]
        elif isinstance(r.get('pararam'), dict):
            por_nome = r.get('nomes') if isinstance(r.get('nomes'), dict) else {}
            nomes = [str(por_nome.get(f, f)) for f, m in r['pararam'].items() if m == motivo]
    if nomes:
        texto = par[0 if len(nomes) == 1 else 1].format(formatos=_lista_de_nomes(nomes))
        # 0.39.0 (n 249 (2)): o render parado sem formato pronto nao diz que os prontos ficaram
        return sem_prontos(texto) if isinstance(r.get('pararam'), dict) and not r.get('feitos') else texto
    return TEXTOS_POR_MOTIVO.get(motivo)
ETAPAS = {'contrato': 'Preparando o formato', 'pilhas': 'Montando as imagens', 'texto': 'Desenhando os textos',
          'composicao': 'Juntando a peça', 'gravacao': 'Gravando o arquivo',
          'portao': 'Conferindo o arquivo final', 'aprovacao': 'Gravando a aprovação'}
AVISO_INACABADO = ('O último render não terminou. A janela fechou no meio dele. Os formatos que ficaram sem render '
                   'pedem render de novo.')
# o aviso da reabertura por tarefa (o marcador diz qual era); o marcador ilegivel ou de outra tarefa fica com o do render
AVISOS_INACABADO = {
    'render': AVISO_INACABADO,
    'aprovar': 'A última aprovação não terminou. A janela fechou no meio dela. A aprovação dos formatos marcados não '
               'foi gravada. Peça a aprovação de novo.',
}


class ErroTarefa(Exception):
    """A tarefa nao pode comecar (outra roda neste servidor). motivo: codigo curto."""

    def __init__(self, mensagem, motivo):
        super().__init__(mensagem)
        self.motivo = motivo


class Tarefa:
    """Uma tarefa da tela. A funcao dela recebe a propria tarefa e usa:
        tarefa.parar()                    -> True quando pediram para parar (o DA cancelou ou a janela fechou)
        tarefa.progresso(etapa, formato)  -> a etapa (ETAPAS) e o formato em andamento, para a tela
        tarefa.feito(formato)             -> o formato terminou
    A tela le tarefa.vista(). marcador: a tarefa grava o marcador de render em andamento e, quando a janela fecha no
    meio, a parada do formato cortado (o preparo de um pedido, que nao grava nada no job, roda sem ele)."""

    def __init__(self, nome, formatos, marcador=True):
        self.id = secrets.token_hex(16)  # numero-neutro: bytes de entropia do id
        self.nome = nome
        self.marcador = bool(marcador)
        self.formatos = [str(f) for f in formatos]
        self.situacao = 'na_fila'
        self.etapa = None
        self.formato = None
        self.feitos = []
        self.motivo = None
        self.resposta = None
        self._parar = threading.Event()
        self._fim = threading.Event()
        self._inicio = time.monotonic()
        self._decorrido = None
        self._trava = threading.Lock()

    def parar(self):
        return self._parar.is_set()

    def progresso(self, etapa, formato=None):
        with self._trava:
            self.etapa = etapa
            if formato is not None:
                self.formato = str(formato)
                if self.formato not in self.formatos:
                    self.formatos.append(self.formato)

    def feito(self, formato):
        with self._trava:
            if str(formato) not in self.feitos:
                self.feitos.append(str(formato))

    def terminou(self, espera_s=0):
        """True quando a tarefa acabou (espera ate espera_s segundos)."""
        return self._fim.wait(espera_s)

    @property
    def ativa(self):
        return not self._fim.is_set()

    def faltam(self):
        return [f for f in self.formatos if f not in self.feitos]

    def vista(self):
        """O que a tela mostra: so ids de formato, codigos e os textos do motor."""
        textos = dict(TEXTOS, **TEXTOS_POR_TAREFA.get(self.nome, {}))
        with self._trava:
            decorrido = self._decorrido if self._decorrido is not None else time.monotonic() - self._inicio
            texto = self._texto(textos)
            return {'id': self.id, 'nome': self.nome, 'situacao': self.situacao, 'etapa': self.etapa,
                    'etapa_texto': ETAPAS.get(self.etapa) if self.situacao == 'rodando' else None,
                    'formato': self.formato, 'formatos': list(self.formatos), 'feitos': list(self.feitos),
                    'faltam': [f for f in self.formatos if f not in self.feitos],
                    'decorrido_s': round(decorrido, 1), 'texto': texto,
                    'motivo': self.motivo, 'resposta': self.resposta if isinstance(self.resposta, dict) else None}

    def _texto(self, textos):
        """O texto da vista, com a trava da tarefa: o da situacao ou o do motivo, e a frase dos formatos sem arte."""
        r = self.resposta if isinstance(self.resposta, dict) else {}
        render = self.nome == 'render'
        # 0.38.0 (n 248 (5)): o formato que mudou e o sem arte juntos, os fatos primeiro e um pedido so, no fim
        if render and self.situacao == 'parou' and self.motivo == CONTRATO_MUDOU:
            texto = texto_do_contrato_mudou_sem_arte(r)
            if texto:
                return texto
        prontos = bool(self.feitos or r.get('feitos'))
        # 0.39.0 (n 249 (3)): dois ou mais motivos de parada, cada um com a sua frase e nenhum formato de fora
        texto = texto_das_paradas(r, prontos) if render and self.situacao == 'parou' else None
        if not texto and self.situacao == 'parou':
            texto = texto_do_motivo(self.motivo, self.resposta)
        if render and self.situacao == 'parou' and not texto:
            texto = texto_do_problema_do_render(r)
        if render and self.situacao == 'cancelada' and not self.feitos:
            texto = RENDER_CANCELADO_SEM_PRONTOS
        texto = texto or textos[self.situacao]
        # 0.39.0 (n 249 (2)): sem formato pronto, nenhuma parada do render diz que os prontos ficaram
        if render and self.situacao == 'parou' and not prontos:
            texto = sem_prontos(texto)
        # 0.39.0 (n 249 (4)): depois da frase do Cancelar, o motivo de quem parou antes do corte, como numa parada
        paradas = texto_das_paradas(r, prontos, cancelado=True) if render and self.situacao == 'cancelada' else None
        # 0.38.0 (n 248 (6)): o render parado por outro motivo, ou cortado, diz no fim quem tambem mudou. So o render:
        # o aprovar tambem manda 'mudaram', e la a frase do motivo ja diz isso
        tambem = None
        if render and self.situacao in ('parou', 'cancelada') and self.motivo != CONTRATO_MUDOU:
            tambem = texto_tambem_mudou(r)
        # 03/12: os formatos que o render pulou por familia sem confirmacao, numa frase
        nomes = _nomes_sem_arte(self.resposta)
        if nomes and self.situacao == 'feita' and not self.feitos:
            # todos os formatos cairam no lote: o render nao fez nada e diz isso, como o pedido (03/12)
            return '%s %s' % (texto_sem_arte(nomes), NADA_RENDERIZADO)
        sem_arte = texto_sem_arte(nomes)
        # na parada, a frase dos sem arte vem antes. 0.40.0 (n 250 (1)): no Cancelar com formato parado antes do corte
        # tambem, entre a frase do Cancelar e as paradas; sem parada, no fim, como antes
        if self.situacao == 'parou':
            partes = [sem_arte, texto, tambem]
        elif paradas:
            partes = [texto, sem_arte, paradas, tambem]
        else:
            partes = [texto, tambem, sem_arte]
        texto = ' '.join(p for p in partes if p)
        # 0.38.0 (n 248 (6)) e 0.40.0 (n 250 (2)): o pedido de render uma vez so, na ultima frase que o traz. A frase
        # dos sem arte que vem antes de outro pedido fica na forma curta (SEM_ARTE_SEM_RENDER)
        return pedido_uma_vez(texto) if render else texto


class Tarefas:
    """As tarefas de um servidor da tela, para o job em `pasta`. Uso:
        t = tarefas.iniciar('render', funcao, formatos=[...])   # funcao(tarefa) no fio de trabalho, com a trava
        tarefas.obter(t.id).vista()
        tarefas.cancelar(t.id)
        tarefas.fechar(espera_s)                                # a janela fechou"""

    def __init__(self, pasta):
        self.pasta = Path(pasta).resolve()
        self._tarefas = {}
        self._ultima = None
        self._fila = queue.Queue()
        self._fio = None
        self._fechando = False
        self._trava = threading.Lock()
        self._trava_marcador = threading.Lock()

    @property
    def ocupada(self):
        t = self._ultima
        return t is not None and t.ativa

    @property
    def ultima(self):
        return self._ultima

    def acabadas(self):
        """As tarefas deste servidor que ja acabaram, na ordem em que comecaram."""
        with self._trava:
            todas = list(self._tarefas.values())
        return [t for t in todas if not t.ativa]

    def obter(self, ident):
        return self._tarefas.get(ident) if isinstance(ident, str) else None

    def iniciar(self, nome, funcao, formatos=(), marcador=True):
        """A tarefa nova, ja na fila do fio de trabalho, com a trava do job presa. ErroTarefa quando outra tarefa roda
        neste servidor; job.nucleo.ErroJob quando outro processo do Vapt segura o job. marcador=False: a tarefa
        nao grava nada no job (o preparo de um pedido), e nem o marcador nem a parada sao gravados."""
        from vapt.job import nucleo
        with self._trava:
            if self.ocupada:
                raise ErroTarefa('Outra tarefa da tela está rodando.', 'tarefa_em_andamento')
            if self._fechando:
                raise ErroTarefa('A tela está fechando.', 'tela_fechando')
            trava = nucleo.Trava(self.pasta)
            trava.__enter__()
            t = Tarefa(nome, formatos, marcador=marcador)
            try:
                if t.marcador:
                    self._gravar_marcador(t, 'rodando')
                if self._fio is None or not self._fio.is_alive():
                    self._fio = threading.Thread(target=self._servir, name='vapt-tela-tarefas', daemon=True)
                    self._fio.start()
            except BaseException:
                trava.__exit__(None, None, None)
                raise
            self._tarefas[t.id] = t
            self._ultima = t
            self._fila.put((t, funcao, trava))
        return t

    def cancelar(self, ident):
        """Pede a parada da tarefa viva (o DA clicou em cancelar). False quando ela nao existe ou ja acabou."""
        t = self.obter(ident)
        if t is None or not t.ativa:
            return False
        t._parar.set()
        return True

    def fechar(self, espera_s):
        """A janela fechou: pede a parada da tarefa viva e espera no maximo espera_s. O formato cortado ganha
        render/<formato>/parada.json, e o marcador fica como "parada" para o aviso da proxima abertura. A tarefa que
        nao para a tempo segue com a trava ate o processo sair (o filho isolado do render morre com ele). Devolve
        True quando nada ficou rodando."""
        with self._trava:
            self._fechando = True
            t = self._ultima
        if t is None or not t.ativa:
            return True
        t._parar.set()
        parou = t.terminou(float(espera_s))
        if not t.marcador:
            return parou
        with t._trava:
            feita = parou and t.situacao == 'feita'
            cortado = t.formato if t.formato is not None and t.formato not in t.feitos else None
        if feita:
            return parou  # tudo terminou: o fio de trabalho ja tirou o marcador
        if cortado is not None and t.nome in TAREFAS_QUE_CORTAM:
            _gravar_parada(self.pasta, cortado)
        if not parou:
            # a tarefa segue: o marcador fica como "parada" (o fio de trabalho o tira se ela ainda terminar tudo)
            self._gravar_marcador(t, 'parada')
        return parou

    # -------------------------------------------------------------- fio de trabalho
    def _servir(self):
        while True:
            t, funcao, trava = self._fila.get()
            fim = ('parou', 'erro_interno', None)
            try:
                fim = self._rodar(t, funcao)
            finally:
                try:
                    if not t.marcador:
                        pass
                    elif self._fechando and fim[0] != 'feita':
                        self._gravar_marcador(t, 'parada')
                    else:
                        self._apagar_marcador()
                finally:
                    trava.__exit__(None, None, None)
                    # a situacao final aparece junto com o fim: quem ve "feita" ja acha o job solto e a tela livre
                    # para o proximo ato (M7b, B2: o Confirmar logo depois do preparo)
                    with t._trava:
                        t.situacao, t.motivo, t.resposta = fim
                        t._decorrido = time.monotonic() - t._inicio
                        t._fim.set()

    def _rodar(self, t, funcao):
        """(situacao, motivo, resposta) da tarefa. O erro que leva resposta (a lista do que ficou de fora, M7b, B2)
        a entrega a tela junto com o motivo."""
        with t._trava:
            t.situacao = 'rodando'
        situacao, motivo, resposta = 'feita', None, None
        try:
            resposta = funcao(t)
            # o pedido de parar que chegou depois da ultima conferencia nao desfaz o que a funcao terminou: so a
            # tarefa que deixou formato por fazer (ou o preparo, que nao tem formato e cujo dialogo nao abre) e
            # cancelada (revisao do M7b, fase B)
            if t.parar() and (t.faltam() or not t.formatos):
                situacao = 'cancelada'
        except Exception as e:  # noqa: BLE001 - o erro vira situacao e codigo na tela, nunca traceback
            motivo = getattr(e, 'motivo', None) or type(e).__name__
            situacao = 'cancelada' if t.parar() and motivo == MOTIVO_PARADO else 'parou'
            resposta = getattr(e, 'resposta', None)
        return situacao, motivo, resposta

    # -------------------------------------------------------------- marcador
    def _gravar_marcador(self, t, situacao):
        from vapt import arquivos
        from vapt.chromium import processos
        from vapt.render import execucao
        with t._trava:
            formatos, feitos = list(t.formatos), list(t.feitos)
        with self._trava_marcador:
            arq = self.pasta / ARQUIVO_MARCADOR
            arq.parent.mkdir(parents=True, exist_ok=True)
            arquivos.gravar_json_atomico(arq, {
                'esquema': ESQUEMA_MARCADOR, 'tarefa': t.nome, 'pid': os.getpid(),
                'inicio': processos.identidade(os.getpid()), 'quando': execucao.agora(), 'formatos': formatos,
                'feitos': feitos, 'situacao': situacao})

    def _apagar_marcador(self):
        with self._trava_marcador:
            try:
                (self.pasta / ARQUIVO_MARCADOR).unlink()
            except FileNotFoundError:
                pass


def _gravar_parada(pasta, formato):
    """render/<formato>/parada.json do formato que a janela cortou, com o mesmo registro de toda parada do render."""
    from vapt.render import execucao
    execucao._gravar_parada(pasta, formato, execucao.ErroRender(
        'A janela da tela fechou no meio do render deste formato.', MOTIVO_JANELA_FECHADA))


def _inteiro(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _marcador_valido(m):
    """O marcador como o motor grava: o PID cabe num DWORD (o Windows recusa outro) e a identidade e inteira ou None."""
    return isinstance(m, dict) and m.get('esquema') == ESQUEMA_MARCADOR and \
        _inteiro(m.get('pid')) and 0 < m['pid'] < PID_MAX and \
        (m.get('inicio') is None or _inteiro(m['inicio'])) and \
        isinstance(m.get('formatos'), list) and isinstance(m.get('feitos'), list) and \
        m.get('situacao') in ('rodando', 'parada')


def aviso_depois_da_tarefa(aviso, tarefa):
    """O aviso da reabertura (o de recuperar) depois que a tarefa acabou nesta janela: os formatos que a tarefa do mesmo
    tipo terminou saem dele, e sem formato por fazer o aviso sai (None). O aviso sem formatos (o do marcador ilegivel)
    sai com o primeiro formato terminado. A tarefa de outro tipo (o render depois da aprovacao cortada) ou que nao
    terminou formato nenhum deixa o aviso como esta (segunda revisao do M7b, fase B: a faixa seguia pedindo o que o DA
    ja tinha refeito). O tipo vem do texto do aviso (AVISOS_INACABADO; outro texto conta como o do render)."""
    if not isinstance(aviso, dict) or tarefa is None or tarefa.ativa:
        return aviso
    tipo = next((k for k, t in AVISOS_INACABADO.items() if t == aviso.get('texto')), 'render')
    with tarefa._trava:
        feitos = list(tarefa.feitos)
    if tarefa.nome != tipo or not feitos:
        return aviso
    faltam = [f for f in aviso.get('formatos') or [] if f not in feitos]
    return dict(aviso, formatos=faltam) if faltam else None


def recuperar(pasta):
    """Na abertura da tela, antes de montar o conteudo: o aviso do render que ficou pela metade ({'texto',
    'formatos', 'quando'}), ou None. Tira a trava do job quando ela e do processo do marcador e esse processo morreu
    (mesmo PID e mesma identidade: o PID reaproveitado conta como morto). Com o processo do marcador ainda rodando a
    tarefa (outra tela aberta no job), nada muda e nao ha aviso. O marcador ilegivel avisa sem formatos e nunca tira a
    trava. O marcador lido sai, com o evento render_inacabado no log do job. O texto e o da tarefa do marcador
    (AVISOS_INACABADO: o render ou a aprovacao), e o marcador legivel sem formato por fazer nao avisa (revisao do M7b,
    fase B)."""
    from vapt import arquivos
    from vapt.chromium import processos
    from vapt.job import nucleo
    pasta = Path(pasta).resolve()
    arq = pasta / ARQUIVO_MARCADOR
    if not arq.is_file():
        return None
    try:
        m = arquivos.ler_json(arq)
    except (OSError, ValueError):
        m = None
    if not _marcador_valido(m):
        m = None
    trava_removida = False
    if m is not None:
        proprio = m['pid'] == os.getpid()
        vivo = not proprio and processos.vivo(m['pid'], m.get('inicio'))
        if m['situacao'] == 'rodando' and (proprio or vivo):
            return None
        trava = pasta / nucleo.ARQUIVO_TRAVA
        try:
            dono = nucleo.pid_da_trava(pasta)
        except (OSError, ValueError):
            dono = None
        if dono == m['pid'] and not proprio and not vivo:
            try:
                trava.unlink()
                trava_removida = True
            except OSError as e:
                rastro.registrar('trava_do_morto_nao_saiu', e, pasta, pular_ausente=True)
    try:
        arq.unlink()
    except OSError as e:
        rastro.registrar('marcador_nao_saiu', e, pasta, pular_ausente=True)
    faltam = [f for f in m['formatos'] if f not in m['feitos']] if m is not None else []
    faltam = [f for f in faltam if isinstance(f, str)]
    try:
        nucleo.registrar_evento(pasta, 'render_inacabado', formatos=len(faltam), trava_removida=trava_removida,
                                marcador_legivel=m is not None)
    except OSError:
        pass
    if m is not None and not faltam:
        return None  # o marcador legivel com todos os formatos prontos: nada ficou pela metade
    texto = AVISOS_INACABADO.get(m.get('tarefa'), AVISO_INACABADO) if m is not None else AVISO_INACABADO
    return {'texto': texto, 'formatos': faltam, 'quando': m.get('quando') if m is not None else None}
