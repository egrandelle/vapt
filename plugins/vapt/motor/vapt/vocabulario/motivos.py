# -*- coding: utf-8 -*-
# Dono dos códigos de motivo que cruzam pacotes (decisão 232).
#
# Importe com o apelido fixo: from vapt.vocabulario import motivos as vmot.
# Os códigos que só a tela usa ficam no módulo da tela que os emite.
SPEC_POR_CONFIRMAR = 'spec_por_confirmar'
MESTRE_POR_CONFIRMAR = 'mestre_por_confirmar'
FAMILIA_SEM_CONFIRMACAO = 'familia_sem_confirmacao'
FORMATO_DEVOLVIDO = 'formato_devolvido'
QUEBRA_SEM_MEDIDA = 'quebra_sem_medida'
QUADRO_SEM_ESCOLHA = 'quadro_sem_escolha'
FALTA_SENTIDO = 'falta_sentido'

# os avisos da galeria (derivacao/galeria)
TEXTO_ABAIXO_DE_8PX = 'texto_abaixo_de_8px'
FUNDO_POUCO_VISIVEL = 'fundo_pouco_visivel'
GRAFISMO_ACIMA_DA_REGRA = 'grafismo_acima_da_regra'
SANGRIA_DA_ARTE_MUDOU = 'sangria_da_arte_mudou'
CONTEUDO_NAO_CABE = 'conteudo_nao_cabe'
AVISOS_DA_GALERIA = (TEXTO_ABAIXO_DE_8PX, FUNDO_POUCO_VISIVEL, GRAFISMO_ACIMA_DA_REGRA, SANGRIA_DA_ARTE_MUDOU,
                     CONTEUDO_NAO_CABE)
# a marca curta de cada aviso na variante da galeria; o texto inteiro vai no title
MARCAS_DA_GALERIA = {
    TEXTO_ABAIXO_DE_8PX: 'Texto pequeno',
    FUNDO_POUCO_VISIVEL: 'Fundo cortado',
    GRAFISMO_ACIMA_DA_REGRA: 'Grafismo grande',
    SANGRIA_DA_ARTE_MUDOU: 'Sangria muda',
    CONTEUDO_NAO_CABE: 'Conteúdo apertado',
}
MARCA_GERAL = 'Atenção'
