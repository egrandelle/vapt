# -*- coding: utf-8 -*-
# Dono das funções de camada (decisão 232): id, classe e os nomes que o DA lê.
#
# Importe com o apelido fixo: from vapt.vocabulario import funcoes_de_camada as vf.
# A ordem de FUNCOES é a dos botões do passo 2 (ordem B).
from typing import NamedTuple, Optional


class Funcao(NamedTuple):
    id: str
    classe: str
    rotulo: str  # o nome na tela: botões, lista e Design system
    com_artigo: str  # o nome nas frases do histórico de mudanças (derivacao/diferenca)
    curto: Optional[str]  # o nome nas frases da galeria e da transferência de família; None usa CURTO_GERAL
    viaja: bool  # entra na oferta dos apagados entre famílias (decisão 219)


FUNCOES = (
    Funcao('fundo', 'base', 'fundo', 'o fundo', 'o fundo', False),
    Funcao('imagem', 'base', 'imagem', 'a imagem', 'a imagem', False),
    Funcao('sujeito', 'base', 'sujeito', 'o sujeito', 'a foto', False),
    Funcao('veu_de_legibilidade', 'base', 'véu de legibilidade', 'o véu de legibilidade', None, False),
    Funcao('grafismo', 'base', 'grafismo', 'o grafismo', 'o grafismo', True),
    Funcao('titulo', 'texto', 'título', 'o título', 'o título', True),
    Funcao('texto_de_apoio', 'texto', 'texto de apoio', 'o texto de apoio', 'o texto', True),
    Funcao('cta', 'texto', 'CTA', 'o CTA', 'a chamada', True),
    Funcao('icone_de_cta', 'marca', 'ícone de CTA', 'o ícone de CTA', 'o ícone', True),
    Funcao('url_ou_contato', 'texto', 'URL ou contato', 'a URL ou contato', 'o contato', True),
    Funcao('texto_legal', 'texto', 'texto legal', 'o texto legal', 'o legal', False),
    Funcao('informacao_de_evento', 'texto', 'informação de evento', 'a informação de evento', 'a informação', True),
    Funcao('destaque_numerico', 'texto', 'destaque numérico', 'o destaque numérico', 'o destaque', True),
    Funcao('logo_principal', 'marca', 'logo principal', 'o logo principal', 'a marca', False),
    Funcao('assinatura_institucional', 'marca', 'assinatura institucional', 'a assinatura institucional',
           'a assinatura', False),
    Funcao('selo', 'marca', 'selo', 'o selo', 'o selo', False),
    Funcao('logo_de_parceiro', 'marca', 'logo de parceiro', 'o logo de parceiro', 'os logos', False),
    Funcao('ajuste_global', 'global', 'ajuste global', 'o ajuste global', None, False),
    Funcao('estrutura', 'global', 'estrutura', 'a estrutura', None, False),
    Funcao('fora_da_peca', 'fora', 'fora da peça', 'a camada fora da peça', None, False),
    Funcao('indeterminado', 'indeterminado', 'indeterminado', 'a camada sem função definida', None, False),
)

IDS = tuple(f.id for f in FUNCOES)

FORA = 'fora_da_peca'
ESTRUTURA = 'estrutura'
INDETERMINADO = 'indeterminado'
AJUSTE = 'ajuste_global'
# funções sem geometria própria: não pedem regra de escala nem âncora
SEM_GEOMETRIA = (FORA, ESTRUTURA, AJUSTE)
# as duas funções que a sugestão para camada coberta propõe (decisão 10), e a troca de uma pela outra
DECISAO_10 = (ESTRUTURA, FORA)
INVERSA_DECISAO_10 = {ESTRUTURA: FORA, FORA: ESTRUTURA}

CLASSE = {f.id: f.classe for f in FUNCOES}
ROTULO = {f.id: f.rotulo for f in FUNCOES}
COM_ARTIGO = {f.id: f.com_artigo for f in FUNCOES}
CURTO = {f.id: f.curto for f in FUNCOES if f.curto is not None}
COM_ARTIGO_GERAL = 'um elemento'
NOME_GERAL = 'outra função'
CURTO_GERAL = 'o elemento'

# as classes como grupos de botões do passo 2, na ordem da tela
ROTULOS_DAS_CLASSES = (('base', 'Imagem e fundo'), ('texto', 'Texto'), ('marca', 'Marca'), ('global', 'Da peça inteira'),
                       ('fora', 'Fora da peça'), ('indeterminado', 'Outra função'))
# o que fica por cima do fundo na tela: as funções de texto e de marca
CONTEUDO_DA_TELA = tuple(f.id for f in FUNCOES if f.classe in ('texto', 'marca'))
# as funções que viajam na oferta dos apagados entre famílias, na ordem da decisão 219
QUE_VIAJAM = ('titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'destaque_numerico', 'informacao_de_evento',
              'url_ou_contato', 'grafismo')

assert set(QUE_VIAJAM) == {f.id for f in FUNCOES if f.viaja}
