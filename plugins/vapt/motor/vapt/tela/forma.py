# -*- coding: utf-8 -*-
"""A forma da tela de briefing: a familia (Familia) e o estado servido (Estado).

O estado segue o esquema tela-estado/1 (motor/schemas/tela-estado-1.json). Estado espelha as chaves dele: as
obrigatorias sao as que montar() sempre poe, e as opcionais (NotRequired) sao as que o servidor acrescenta. O motor
nao valida o estado em producao; os testes conferem o esquema e este espelho.

A familia e o registro que montar() poe em conteudo['familias'] por id.

Os atos da tela, o servidor e o "Salvar e seguir" leem a familia deste registro. Ele e montado num lugar so (familia),
e o servidor guarda o mapa {id: Familia} do conteudo, sem copiar campo a campo. O conteudo continua dict: o servidor
troca o mapa no lugar quando a tela se monta de novo (vapt.tela.servidor, _atualizar).

A frase de cada familia para o DA (aviso) fica fora do registro. Ela muda a cada recarregar e so a pagina a le, no
grupo de estado['orientacoes']."""
from typing import NotRequired, TypedDict


class Familia(TypedDict):
    # os formatos da familia como a tela mostra agora
    formatos: list[str]
    # os ids da galeria da familia (vazio na espera do motor)
    versoes: list[str]
    # a versao de onde a familia parte sem escolha, a 1a sem falha (n 216, 4); None na espera
    partida: str | None
    # a impressao das pecas que a tela mostra (vapt.tela.estado.impressao_das_pecas)
    pecas: str
    # os formatos com valor de spec a espera do DA: a familia nao se confirma as cegas
    por_confirmar: list[str]
    # decisao 199: o arquivo de edicao (o gravado ou a regra) e os separados dela
    arquivo_de_edicao: str | None
    separados: list[str]
    # a familia de onde ela saiu, quando o DA a separou; decisao 208: o motivo, quando foi a regra do tamanho
    separado_de: str | None
    separado_por_tamanho: dict | None
    # decisao 215: a orientacao da aba e as familias de onde ela pode copiar o layout, [{'familia', 'arquivo'}]
    orientacao: str | None
    copiar_de: list[dict]


def familia(grupo, orientacao, formatos, *, versoes, partida, pecas, por_confirmar, copiar_de):
    """O registro da familia a partir do grupo da aba (vapt.tela.estado.abas, com o arquivo de edicao e a estrutura)
    e do que montar() calcula para ela. por_confirmar: os formatos do job com spec a espera do DA; o registro guarda
    so os da familia."""
    return Familia(formatos=list(formatos), versoes=list(versoes), partida=partida, pecas=pecas,
                   por_confirmar=sorted(set(formatos) & set(por_confirmar)),
                   arquivo_de_edicao=grupo.get('arquivo_de_edicao'),
                   separados=list(grupo.get('separados') or []),
                   separado_de=grupo.get('separado_de'),
                   separado_por_tamanho=grupo.get('separado_por_tamanho'),
                   orientacao=orientacao, copiar_de=list(copiar_de or []))


class Estado(TypedDict):
    """O estado da tela (tela-estado/1). lido, funcoes, painel e aprovacoes ficam soltos: a forma deles e da pagina."""
    esquema: str
    job_id: str
    somente_leitura: bool
    briefing_origem: str
    # a medida do KV: {'largura', 'altura'}
    mestre: dict
    # as abas: [{'id', 'rotulo', 'grupos'}]; cada grupo leva os campos da familia que a pagina le
    orientacoes: list[dict]
    fontes: list[dict]
    assets: list[dict]
    devolucoes: int
    funcoes: dict
    edicao: dict
    lido: dict
    # o que falta no passo 2 e no Design system, item a item, e as escolhas do rascunho de onde a lista saiu
    passo_2: dict
    passo_3: dict
    faltam: list[dict]
    briefing: dict
    painel: dict
    aprovacoes: dict
    confirmadas: list[str]
    # o servidor que grava: a ultima tarefa longa (ou None) e se uma esta rodando
    tarefa: NotRequired[dict | None]
    edicao_bloqueada: NotRequired[bool]
    # o processo da tela: o render que a janela anterior deixou pela metade
    render_inacabado: NotRequired[dict]
    # o servidor: a tela nao conseguiu se atualizar
    aviso_atualizacao: NotRequired[str]
