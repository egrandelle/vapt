# -*- coding: utf-8 -*-
"""C3, passo 1 (a rede antes de mexer): a foto do que a pagina mostra no passo 2, no Design system e nas Familias.

Hoje a pagina refaz no tela.js a heranca das funcoes e a lista do que falta no passo 2 (pendenciasP2), e o teste de
antes so comparava a contagem do "Faltam". Aqui, num roteiro fixo de cliques e em dois jobs sinteticos, fica guardado
o texto que o DA le depois de cada etapa:
  - cada item do "Faltam", com o passo, o texto e o detalhe;
  - os rotulos da arvore do passo 2 ("da pasta", "camada coberta", "passa para dentro") e a contagem;
  - a lista das Familias: a espera, com o que falta e o botao, ou as abas das familias.
Os passos seguintes do C3 trocam de onde a pagina tira essa lista, e a foto nao pode mudar sem aviso.
Junto, a paridade item a item: os itens do passo 2 e do Design system no "Faltam" da pagina sao, na mesma ordem, os de
vapt.tela.funcoes.pendencias sobre o rascunho gravado, com o texto que a pagina escreve para cada um.

Os dois jobs: o job novo sem briefing, com duas camadas cobertas no KV (uma aceita a sugestao da regra, a outra a
inverte), e o job do palco, com o briefing de teste e as familias na tela. Nos dois, uma pasta com titulo passa a
funcao para dentro, e o quadrado fica indeterminado com observacao. Tudo sintetico.
"""
import json

from apoio import foto_da_tela as afot
from apoio import pagina as apag
from apoio import partida as apar
from vapt import contratos
from vapt.chromium import navegador
from vapt.tela import rascunho as tr


# textos longos que se repetem na foto
ESPERA_DO_PASSO_2 = ('As famílias aparecem aqui quando todas as camadas tiverem função, no passo 2, e cada função '
                     'tiver regra de escala e âncora, no Design system.')
CONFIRME_OS_VALORES = 'Confirme os valores deste formato em Valores de spec, no passo 1.'
ESCOLHA_A_VERSAO = 'Escolha uma das versões do Vapt. A orientação muda em relação ao KV.'


# a foto de hoje, etapa a etapa. {FORM}, {IMG} e {APOIO} sao os nomes hostis das camadas (apoio.foto_da_tela.NOMES)
FOTOS_DO_JOB_NOVO = [
    ('aberta', {
        'faltam': 'Faltam 10', 'conta': '8 de 8 sem função',
        'itens': [
            ('Passo 1, O que eu li', 'Há valores de spec que esperam a sua confirmação.', '6 valores'),
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '300 x 600 (meia), 640 x 320 (mesma)'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'solto-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{APOIO}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'quadrado-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'linha-sintetica'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{IMG}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'fundo-sintetico'),
            ('Passo 2, Funções', 'Decida a camada que fica coberta no KV.', 'coberta-invertida'),
            ('Passo 2, Funções', 'Decida a camada que fica coberta no KV.', 'coberta-aceita')],
        'arvore': [
            ('solto-sintetico', 'Sem função', True),
            ('{APOIO}', 'Sem função', True),
            ('quadrado-sintetico', 'Sem função', True),
            ('coberta-invertida', 'Coberta no KV, espera a sua decisão', True),
            ('coberta-aceita', 'Coberta no KV, espera a sua decisão', True),
            ('{FORM}', 'Sem função', False),
            ('linha-sintetica', 'Sem função', True),
            ('{IMG}', 'Sem função', True),
            ('fundo-sintetico', 'Sem função', True)],
        'familias': {'espera': {
            'texto': ESPERA_DO_PASSO_2,
            'lista': [
                ('Formatos com medida em pixels', 'Feito. 2 formatos no job'),
                ('Função de cada camada', 'Falta. 8 camadas sem função, no passo 2'),
                ('Tamanho e âncora de cada função', 'Falta. Depois das funções, no passo 3')],
            'botao': 'Ir para Funções'},
            'abas': [], 'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('pasta com titulo', {
        'faltam': 'Faltam 10', 'conta': '6 de 8 sem função',
        'itens': [
            ('Passo 1, O que eu li', 'Há valores de spec que esperam a sua confirmação.', '6 valores'),
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '300 x 600 (meia), 640 x 320 (mesma)'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'solto-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{APOIO}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'quadrado-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'fundo-sintetico'),
            ('Passo 2, Funções', 'Decida a camada que fica coberta no KV.', 'coberta-invertida'),
            ('Passo 2, Funções', 'Decida a camada que fica coberta no KV.', 'coberta-aceita'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Título'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Título')],
        'arvore': [
            ('solto-sintetico', 'Sem função', True),
            ('{APOIO}', 'Sem função', True),
            ('quadrado-sintetico', 'Sem função', True),
            ('coberta-invertida', 'Coberta no KV, espera a sua decisão', True),
            ('coberta-aceita', 'Coberta no KV, espera a sua decisão', True),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'Título, da pasta {FORM}', False),
            ('fundo-sintetico', 'Sem função', True)],
        'familias': {'espera': {
            'texto': ESPERA_DO_PASSO_2,
            'lista': [
                ('Formatos com medida em pixels', 'Feito. 2 formatos no job'),
                ('Função de cada camada', 'Falta. 6 camadas sem função, no passo 2'),
                ('Tamanho e âncora de cada função', 'Falta. 1 função sem tamanho ou âncora, no passo 3')],
            'botao': 'Ir para Funções'},
            'abas': [], 'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('cobertas decididas', {
        'faltam': 'Faltam 8', 'conta': '4 de 8 sem função',
        'itens': [
            ('Passo 1, O que eu li', 'Há valores de spec que esperam a sua confirmação.', '6 valores'),
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '300 x 600 (meia), 640 x 320 (mesma)'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'solto-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{APOIO}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'quadrado-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'fundo-sintetico'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Título'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Título')],
        'arvore': [
            ('solto-sintetico', 'Sem função', True),
            ('{APOIO}', 'Sem função', True),
            ('quadrado-sintetico', 'Sem função', True),
            ('coberta-invertida', 'Estrutura, camada coberta', False),
            ('coberta-aceita', 'Fora da peça, camada coberta', False),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'Título, da pasta {FORM}', False),
            ('fundo-sintetico', 'Sem função', True)],
        'familias': {'espera': {
            'texto': ESPERA_DO_PASSO_2,
            'lista': [
                ('Formatos com medida em pixels', 'Feito. 2 formatos no job'),
                ('Função de cada camada', 'Falta. 4 camadas sem função, no passo 2'),
                ('Tamanho e âncora de cada função', 'Falta. 1 função sem tamanho ou âncora, no passo 3')],
            'botao': 'Ir para Funções'},
            'abas': [], 'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('indeterminado com observacao', {
        'faltam': 'Faltam 9', 'conta': '3 de 8 sem função',
        'itens': [
            ('Passo 1, O que eu li', 'Há valores de spec que esperam a sua confirmação.', '6 valores'),
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '300 x 600 (meia), 640 x 320 (mesma)'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'solto-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{APOIO}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'fundo-sintetico'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Outra função: quadrado-sintetico'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Título'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Outra função: quadrado-sintetico'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Título')],
        'arvore': [
            ('solto-sintetico', 'Sem função', True),
            ('{APOIO}', 'Sem função', True),
            ('quadrado-sintetico', 'Indeterminado', False),
            ('coberta-invertida', 'Estrutura, camada coberta', False),
            ('coberta-aceita', 'Fora da peça, camada coberta', False),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'Título, da pasta {FORM}', False),
            ('fundo-sintetico', 'Sem função', True)],
        'observacao': 'selo da campanha',
        'familias': {'espera': {
            'texto': ESPERA_DO_PASSO_2,
            'lista': [
                ('Formatos com medida em pixels', 'Feito. 2 formatos no job'),
                ('Função de cada camada', 'Falta. 3 camadas sem função, no passo 2'),
                ('Tamanho e âncora de cada função', 'Falta. 2 funções sem tamanho ou âncora, no passo 3')],
            'botao': 'Ir para Funções'},
            'abas': [], 'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('funcoes completas', {
        'faltam': 'Faltam 10', 'conta': 'Todas com função',
        'itens': [
            ('Passo 1, O que eu li', 'Há valores de spec que esperam a sua confirmação.', '6 valores'),
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '300 x 600 (meia), 640 x 320 (mesma)'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Texto de apoio'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Outra função: quadrado-sintetico'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Título'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Fundo'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Texto de apoio'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Outra função: quadrado-sintetico'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Título'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Fundo')],
        'arvore': [
            ('solto-sintetico', 'Fora da peça', False),
            ('{APOIO}', 'Texto de apoio', False),
            ('quadrado-sintetico', 'Indeterminado', False),
            ('coberta-invertida', 'Estrutura, camada coberta', False),
            ('coberta-aceita', 'Fora da peça, camada coberta', False),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'Título, da pasta {FORM}', False),
            ('fundo-sintetico', 'Fundo', False)],
        'familias': {'espera': {
            'texto': ESPERA_DO_PASSO_2,
            'lista': [
                ('Formatos com medida em pixels', 'Feito. 2 formatos no job'),
                ('Função de cada camada', 'Feito. Todas as camadas têm função'),
                ('Tamanho e âncora de cada função', 'Falta. 4 funções sem tamanho ou âncora, no passo 3')],
            'botao': 'Ir para o Design system'},
            'abas': [], 'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('design pela metade', {
        'faltam': 'Faltam 8', 'conta': 'Todas com função',
        'itens': [
            ('Passo 1, O que eu li', 'Há valores de spec que esperam a sua confirmação.', '6 valores'),
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '300 x 600 (meia), 640 x 320 (mesma)'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Texto de apoio'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Outra função: quadrado-sintetico'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Fundo'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Texto de apoio'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Outra função: quadrado-sintetico'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Fundo')],
        'arvore': [
            ('solto-sintetico', 'Fora da peça', False),
            ('{APOIO}', 'Texto de apoio', False),
            ('quadrado-sintetico', 'Indeterminado', False),
            ('coberta-invertida', 'Estrutura, camada coberta', False),
            ('coberta-aceita', 'Fora da peça, camada coberta', False),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'Título, da pasta {FORM}', False),
            ('fundo-sintetico', 'Fundo', False)],
        'familias': {'espera': {
            'texto': ESPERA_DO_PASSO_2,
            'lista': [
                ('Formatos com medida em pixels', 'Feito. 2 formatos no job'),
                ('Função de cada camada', 'Feito. Todas as camadas têm função'),
                ('Tamanho e âncora de cada função', 'Falta. 3 funções sem tamanho ou âncora, no passo 3')],
            'botao': 'Ir para o Design system'},
            'abas': [], 'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('design completo', {
        'faltam': 'Faltam 4', 'conta': 'Todas com função',
        'itens': [
            ('Passo 1, O que eu li', 'Há valores de spec que esperam a sua confirmação.', '6 valores'),
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '300 x 600 (meia), 640 x 320 (mesma)'),
            ('Passo 1, O que eu li', CONFIRME_OS_VALORES, '300 x 600 (meia)'),
            ('Passo 1, O que eu li', CONFIRME_OS_VALORES, '640 x 320 (mesma)')],
        'arvore': [
            ('solto-sintetico', 'Fora da peça', False),
            ('{APOIO}', 'Texto de apoio', False),
            ('quadrado-sintetico', 'Indeterminado', False),
            ('coberta-invertida', 'Estrutura, camada coberta', False),
            ('coberta-aceita', 'Fora da peça, camada coberta', False),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'Título, da pasta {FORM}', False),
            ('fundo-sintetico', 'Fundo', False)],
        'familias': {'espera': None, 'abas': ['Horizontal, 1 arquivo', 'Vertical, 1 arquivo'],
                     'dica': 'Escolha o giro de cada formato no passo 1.'}}),
]


FOTOS_DO_JOB_COM_BRIEFING = [
    ('aberta', {
        'faltam': 'Faltam 12', 'conta': '6 de 6 sem função',
        'itens': [
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '640 x 320, 400 x 240, 160 x 320, 2048 x 720'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'solto-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{APOIO}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'quadrado-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'linha-sintetica'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{IMG}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'fundo-sintetico'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '2048x720'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '640x320'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '400x240'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '160x320'),
            ('Passo 4, Famílias', ESCOLHA_A_VERSAO, '160x320')],
        'arvore': [
            ('solto-sintetico', 'Sem função', True),
            ('{APOIO}', 'Sem função', True),
            ('quadrado-sintetico', 'Sem função', True),
            ('{FORM}', 'Sem função', False),
            ('linha-sintetica', 'Sem função', True),
            ('{IMG}', 'Sem função', True),
            ('fundo-sintetico', 'Sem função', True)],
        'familias': {'espera': None, 'abas': ['Horizontal, 3 arquivos', 'Vertical, 1 arquivo'],
                     'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('pasta com titulo', {
        'faltam': 'Faltam 12', 'conta': '4 de 6 sem função',
        'itens': [
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '640 x 320, 400 x 240, 160 x 320, 2048 x 720'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'solto-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{APOIO}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'quadrado-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'fundo-sintetico'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Título'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Título'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '2048x720'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '640x320'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '400x240'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '160x320'),
            ('Passo 4, Famílias', ESCOLHA_A_VERSAO, '160x320')],
        'arvore': [
            ('solto-sintetico', 'Sem função', True),
            ('{APOIO}', 'Sem função', True),
            ('quadrado-sintetico', 'Sem função', True),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'Título, da pasta {FORM}', False),
            ('fundo-sintetico', 'Sem função', True)],
        'familias': {'espera': None, 'abas': ['Horizontal, 3 arquivos', 'Vertical, 1 arquivo'],
                     'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('camada da pasta trocada', {
        'faltam': 'Faltam 14', 'conta': '4 de 6 sem função',
        'itens': [
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '640 x 320, 400 x 240, 160 x 320, 2048 x 720'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'solto-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', '{APOIO}'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'quadrado-sintetico'),
            ('Passo 2, Funções', 'Escolha a função da camada.', 'fundo-sintetico'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Título'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'CTA'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Título'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'CTA'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '2048x720'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '640x320'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '400x240'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '160x320'),
            ('Passo 4, Famílias', ESCOLHA_A_VERSAO, '160x320')],
        'arvore': [
            ('solto-sintetico', 'Sem função', True),
            ('{APOIO}', 'Sem função', True),
            ('quadrado-sintetico', 'Sem função', True),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'CTA', False),
            ('fundo-sintetico', 'Sem função', True)],
        'familias': {'espera': None, 'abas': ['Horizontal, 3 arquivos', 'Vertical, 1 arquivo'],
                     'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('funcoes completas', {
        'faltam': 'Faltam 16', 'conta': 'Todas com função',
        'itens': [
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '640 x 320, 400 x 240, 160 x 320, 2048 x 720'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Texto de apoio'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Outra função: quadrado-sintetico'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Título'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'CTA'),
            ('Passo 3, Design system', 'Escolha a regra de escala.', 'Fundo'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Texto de apoio'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Outra função: quadrado-sintetico'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Título'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'CTA'),
            ('Passo 3, Design system', 'Escolha a âncora.', 'Fundo'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '2048x720'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '640x320'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '400x240'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '160x320'),
            ('Passo 4, Famílias', ESCOLHA_A_VERSAO, '160x320')],
        'arvore': [
            ('solto-sintetico', 'Fora da peça', False),
            ('{APOIO}', 'Texto de apoio', False),
            ('quadrado-sintetico', 'Indeterminado', False),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'CTA', False),
            ('fundo-sintetico', 'Fundo', False)],
        'familias': {'espera': None, 'abas': ['Horizontal, 3 arquivos', 'Vertical, 1 arquivo'],
                     'dica': 'Escolha o giro de cada formato no passo 1.'}}),
    ('design completo', {
        'faltam': 'Faltam 6', 'conta': 'Todas com função',
        'itens': [
            ('Passo 1, O que eu li', 'Escolha o giro de cada formato.', '640 x 320, 400 x 240, 160 x 320, 2048 x 720'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '2048x720'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '640x320'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '400x240'),
            ('Passo 4, Famílias', 'Confirme a família quando ela estiver como você quer.', '160x320'),
            ('Passo 4, Famílias', ESCOLHA_A_VERSAO, '160x320')],
        'arvore': [
            ('solto-sintetico', 'Fora da peça', False),
            ('{APOIO}', 'Texto de apoio', False),
            ('quadrado-sintetico', 'Indeterminado', False),
            ('{FORM}', 'Título, passa para dentro', False),
            ('linha-sintetica', 'Título, da pasta {FORM}', False),
            ('{IMG}', 'CTA', False),
            ('fundo-sintetico', 'Fundo', False)],
        'familias': {'espera': None, 'abas': ['Horizontal, 3 arquivos', 'Vertical, 1 arquivo'],
                     'dica': 'Escolha o giro de cada formato no passo 1.'}}),
]


def _como_na_foto(f):
    """A foto lida, com os itens em tuplas, como na foto guardada. A observacao so entra quando o campo esta na tela."""
    fam = dict(f['familias'])
    if fam['espera']:
        fam['espera'] = dict(fam['espera'], lista=[tuple(x) for x in fam['espera']['lista']])
    saida = {'faltam': f['faltam'], 'conta': f['conta'], 'itens': [tuple(x) for x in f['itens']],
             'arvore': [tuple(x) for x in f['arvore']], 'familias': fam}
    if f['observacao'] is not None:
        saida['observacao'] = f['observacao']
    return saida


def _rascunho(job):
    arq = job / tr.ARQUIVO
    return json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else {}


def _laudo_e_ids(job):
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    return laudo, {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}


def _conferir(fotos, guardadas, laudo):
    assert [e for e, _f, _r in fotos] == [e for e, _g in guardadas]
    com_itens = 0
    for (etapa, f, dados), (_e, guardada) in zip(fotos, guardadas):
        assert _como_na_foto(f) == afot.com_nomes(guardada), etapa
        # a paridade item a item com o motor, sobre o rascunho que estava gravado na hora da foto
        na_pagina = afot.itens_do_passo_2(f)
        assert na_pagina == afot.na_ordem_da_pagina(afot.pendencias_na_tela(laudo, dados)), etapa
        com_itens += bool(na_pagina)
    assert com_itens >= 3  # numero-neutro: a paridade confere listas de verdade, e nao so a vazia


def test_foto_do_passo_2_no_job_novo_com_cobertas(pw, tmp_path):
    job, _funcoes = apar.criar(tmp_path, psd=afot.psd_com_cobertas)
    laudo, ids = _laudo_e_ids(job)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        fotos = afot.roteiro_do_job_novo(pg, ids, lambda: _rascunho(job))
    _conferir(fotos, FOTOS_DO_JOB_NOVO, laudo)


def test_foto_do_passo_2_no_job_com_briefing(pw, job_palco):
    laudo, ids = _laudo_e_ids(job_palco)
    navegador.apontar_playwright()
    try:
        with apag.Tela(pw, job_palco) as pg:
            fotos = afot.roteiro_do_job_com_briefing(pg, ids, lambda: _rascunho(job_palco))
    finally:
        (job_palco / tr.ARQUIVO).unlink(missing_ok=True)
    _conferir(fotos, FOTOS_DO_JOB_COM_BRIEFING, laudo)
