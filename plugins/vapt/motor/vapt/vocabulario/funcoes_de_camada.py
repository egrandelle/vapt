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
# o que cada funcao faz, em palavras de designer: a linha que a tela mostra em cima da grade do passo 2, ao passar o
# mouse e com o foco (F5 da critica da tela, S10), como o TEXTO das regras de escala
TEXTO = {
    'fundo': 'Para a cor ou a foto que preenche a peça atrás de tudo. Onde encosta na borda no KV, continua passando '
             'dela nos outros formatos.',
    'imagem': 'Para foto ou ilustração de cena. Se for recorte em foco, use sujeito. Onde encosta na borda no KV, '
              'continua passando dela.',
    'sujeito': 'Para pessoa, produto ou personagem recortado. O Vapt evita pôr texto ou marca sobre ele e não o deixa '
               'encolher demais.',
    'veu_de_legibilidade': 'Para degradê, sombra ou véu que dá contraste ao texto. O texto pode ficar sobre ele. '
                           'Onde encosta na borda no KV, continua passando dela.',
    'grafismo': 'Para forma, ornamento ou textura sem texto. Onde encosta na borda no KV, continua passando dela. A '
                'galeria pode tirá-lo, e você o devolve com um clique.',
    'titulo': 'Para a mensagem principal. O Vapt não o deixa passar da borda. Na galeria, quando sobra espaço, cresce '
              'mais que os outros textos.',
    'texto_de_apoio': 'Para subtítulo, complemento ou texto corrido. O Vapt não o deixa passar da borda e tenta '
                      'manter a proporção de tamanho com os outros textos.',
    'cta': 'Para o texto que pede uma ação, mesmo sem botão e mesmo com URL dentro. O desenho do botão vai em ícone de '
           'CTA. O Vapt não o deixa passar da borda.',
    'icone_de_cta': 'Para seta, ícone ou botão ligado ao CTA. O Vapt não o deixa passar da borda. Muda de tamanho só '
                    'por igual, sem achatar nem esticar.',
    'url_ou_contato': 'Para site, @, telefone ou QR code. O Vapt não o deixa passar da borda. Na galeria, cresce menos '
                      'que o título e o texto de apoio.',
    'texto_legal': 'Para condições ou advertência obrigatória. O Vapt não o deixa passar da borda. Em camada de texto, '
                   'se a letra ficar pequena demais, o Vapt avisa.',
    'informacao_de_evento': 'Para data, local, horário ou serviço. O Vapt não o deixa passar da borda e tenta manter a '
                            'proporção de tamanho com os outros textos.',
    'destaque_numerico': 'Para preço, porcentagem ou número em destaque. O Vapt não o deixa passar da borda.',
    'logo_principal': 'Para a marca do anunciante. O Vapt não o deixa passar da borda. Não achata nem estica. Na '
                      'galeria, cresce menos que o título e o texto de apoio.',
    'assinatura_institucional': 'Para a assinatura de governo, ministério, holding ou da campanha. O Vapt não a deixa '
                                'passar da borda. Não achata nem estica.',
    'selo': 'Para selo ou certificação. O Vapt não o deixa passar da borda. Muda de tamanho só por igual, sem achatar '
            'nem esticar.',
    'logo_de_parceiro': 'Para logo de patrocinador, correalizador ou parceiro. O Vapt não o deixa passar da borda. Não '
                        'achata nem estica.',
    'ajuste_global': 'Para cor, luz ou grão sobre a imagem. Não pede tamanho nem âncora. Se cobrir texto, marca ou '
                     'sujeito, o Vapt devolve o formato para você.',
    'estrutura': 'Para camada sem desenho visível ou só de organização. O Vapt não a desenha nos outros formatos.',
    'fora_da_peca': 'Para camada oculta, rascunho ou guia. Ela fica fora de todos os outros formatos.',
    'indeterminado': 'Quando nenhuma função serve. Escreva o motivo na observação. Você escolhe tamanho e âncora só '
                     'para ela. Sem o tamanho, o formato volta para você.',
}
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
assert tuple(TEXTO) == IDS
