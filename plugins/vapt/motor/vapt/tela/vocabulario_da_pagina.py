# -*- coding: utf-8 -*-
# A tabela que a página da tela lê na meta vapt-vocabulario (decisão 232).
#
# O servidor põe a meta uma vez, ao abrir (servidor.ServidorTela.__init__), no lugar da meta vazia do tela.html.
# A tabela não vai numa rota: um pedido a mais mudaria a contagem que o evento tela_fechada grava no log do job.
# Os rótulos e os códigos vêm dos donos (vapt.vocabulario) e dos módulos da tela que os emitem. O tela.js não guarda
# cópia deles.
import html
import json

from vapt.vocabulario import funcoes_de_camada as vf
from vapt.vocabulario import motivos as vmot
from vapt.vocabulario import regras_de_escala as vreg
from vapt.vocabulario import tipos_de_arquivo as vtip


def da_pagina():
    # os módulos da tela entram só aqui, e importar este módulo continua leve
    from vapt.derivacao import diferenca
    from vapt.tela import atos, edicao, estado, funcoes, rascunho, servidor, tarefas
    return {
        # F5 da critica da tela (S10): com a linha que explica cada funcao, mostrada ao passar o mouse e com o foco
        'funcoes': [{'id': f.id, 'classe': f.classe, 'rotulo': f.rotulo, 'texto': vf.TEXTO[f.id]} for f in vf.FUNCOES],
        'classes': [list(c) for c in vf.ROTULOS_DAS_CLASSES],
        'inversa_decisao_10': dict(vf.INVERSA_DECISAO_10),
        'conteudo': list(vf.CONTEUDO_DA_TELA),
        'funcoes_que_viajam': list(vf.QUE_VIAJAM),
        'regras': [{'id': r.id, 'rotulo': r.rotulo, 'texto': r.texto} for r in vreg.REGRAS],
        'tipos_de_arquivo': {'combinacoes': [list(c) for c in vtip.COMBINACOES], 'na_tela': dict(vtip.NA_TELA)},
        'codigos': {
            'SPEC_POR_CONFIRMAR': vmot.SPEC_POR_CONFIRMAR,
            'MESTRE_POR_CONFIRMAR': vmot.MESTRE_POR_CONFIRMAR,
            'FAMILIA_SEM_CONFIRMACAO': vmot.FAMILIA_SEM_CONFIRMACAO,
            'FORMATO_DEVOLVIDO': vmot.FORMATO_DEVOLVIDO,
            'QUEBRA_SEM_MEDIDA': vmot.QUEBRA_SEM_MEDIDA,
            'QUADRO_SEM_ESCOLHA': vmot.QUADRO_SEM_ESCOLHA,
            'FALTA_SENTIDO': vmot.FALTA_SENTIDO,
            'SEM_FORMATOS': estado.MOTIVO_SEM_FORMATOS,
            'PASSO_2_INCOMPLETO': estado.MOTIVO_PASSO_2_INCOMPLETO,
            'SITUACAO_APROVADO': estado.SITUACAO_APROVADO,
            'SITUACAO_SEM_DERIVACAO': estado.SITUACAO_SEM_DERIVACAO,
            'TAREFA_PREPARO': tarefas.TAREFA_PREPARO,
            'TAREFA_FEITA': tarefas.SITUACAO_FEITA,
        },
        'tarefas_vivas': list(tarefas.SITUACOES_VIVAS),
        # C3: os codigos da recusa que o DA resolve (vapt.tela.servidor.Recusa); a pagina decide por eles
        'recusas': {
            'PSD_RELIDO': servidor.RECUSA_PSD_RELIDO,
            'COPIA_MUDOU': servidor.RECUSA_COPIA_MUDOU,
            'TAREFA_EM_ANDAMENTO': servidor.RECUSA_TAREFA_EM_ANDAMENTO,
            'COPIA_RECUSADA': servidor.RECUSA_COPIA_RECUSADA,
            'SEM_FAMILIAS': servidor.RECUSA_SEM_FAMILIAS,
            'RASCUNHO_GRAVANDO': servidor.RECUSA_RASCUNHO_GRAVANDO,
            'SALVAR_COM_PENDENCIA': servidor.RECUSA_SALVAR_COM_PENDENCIA,
            'FORMATO_DIGITADO': servidor.RECUSA_FORMATO_DIGITADO,
        },
        'textos': {
            'copia_mudou': servidor.MOTIVO_COPIA_MUDOU,
            'painel_falta_familia': estado.FALTA_CONFIRMAR_A_FAMILIA,
            # F3 da critica de 10/12 (S4): as duas frases do formato sem layout de familia sem confirmacao no
            # briefing; a pagina mostra a que vale para o rascunho de agora
            'painel_sem_layout': estado.MOTIVOS_DO_PAINEL[estado.SITUACAO_SEM_DERIVACAO],
            'painel_rotulo_sem_layout': estado.ROTULOS_DA_SITUACAO[estado.SITUACAO_SEM_DERIVACAO],
            'painel_confirmada_sem_salvar': estado.CONFIRMADA_SEM_SALVAR,
            'painel_rotulo_confirmada': estado.ROTULO_CONFIRMADA_SEM_SALVAR,
            'dica_giro': atos.MOTIVOS_DO_SALVAR['rotacao_sem_escolha'],
            'dica_sem_familias': atos.SEM_FAMILIAS,
            'dica_sem_formatos': atos.DICAS_DA_PAGINA['dica_sem_formatos'],
            # 0.25.1: a frase do que fazer no job sem formato, na lista das Famílias sem família nenhuma
            'escreva_os_formatos': estado.ESCREVA_OS_FORMATOS,
            'familia_sem_spec': atos.DICAS_DA_PAGINA['familia_sem_spec'],
            'familia_sem_spec_da_mestre': atos.DICAS_DA_PAGINA['familia_sem_spec_da_mestre'],
        },
        # o texto de cada item da lista do passo 2 e o nome do elemento indeterminado, os mesmos do estado
        # (vapt.tela.funcoes.pendencias_na_tela): a previa da pagina os recebe por parametro
        'pendencias_do_passo_2': {'textos': dict(funcoes.TEXTOS_DAS_PENDENCIAS), 'outra_funcao': funcoes.OUTRA_FUNCAO},
        'marcas_da_galeria': dict(vmot.MARCAS_DA_GALERIA),
        'marca_geral': vmot.MARCA_GERAL,
        'alinhamentos_do_texto': dict(diferenca.ALINHAMENTOS_DO_TEXTO),
        'folga_escala': edicao.FOLGA_ESCALA,
        # os campos da familia que so o servidor grava: a pagina os mostra e nunca os manda no autosave
        'campos_do_servidor': list(rascunho.CAMPOS_DO_SERVIDOR),
    }


def meta():
    # a meta pronta, em bytes ascii: o JSON sai com escape de todo caractere fora do ascii, e o html.escape protege
    # as aspas do atributo
    from vapt.tela import servidor
    conteudo = json.dumps(da_pagina(), ensure_ascii=True, separators=(',', ':'))
    return (servidor.META_VOCABULARIO % html.escape(conteudo, quote=True)).encode('ascii')
