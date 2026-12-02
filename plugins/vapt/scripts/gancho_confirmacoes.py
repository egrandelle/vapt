# -*- coding: utf-8 -*-
"""Gancho PreToolUse do plugin: o Claude nunca dispara o que so o DA dispara.

Roda com o Python do PATH, so com a biblioteca padrao, na forma exec (hooks/hooks.json):

    python -I -B ${CLAUDE_PLUGIN_ROOT}/scripts/gancho_confirmacoes.py

Le da entrada padrao o JSON do evento (tool_name e tool_input) e nega (permissionDecision "deny"):
  - nas ferramentas Bash e PowerShell, comando que chama o render, a confirmacao de linkado, a confirmacao de spec,
    a do briefing, o aprovar, o entregar ou o parametros-entrega do Vapt (pela linha de comando ou pelo codigo
    Python do motor), que
    mexe na conferencia do disparo humano, ou que escreve num arquivo que so o DA grava;
  - nas ferramentas que gravam arquivo (Write, Edit, MultiEdit, NotebookEdit), arquivo que so o DA grava ou que so o
    motor grava: tudo em briefing/** (o briefing confirmado, o rascunho da tela briefing/rascunho.json, o historico,
    a aprovacao e, desde a 0.9.2, os formatos digitados na tela inclusive) e em derivacao/**, o estado.json do job,
    specs/confirmacoes.json, master, render.json e contrato de render/, o que esta em entrega/, o manifesto e o relatorio da entrega e parametros/entrega.json
    (decisoes-v1.md, 159; proposta do M7, 160c). O codigo-fonte do pacote (vapt/briefing/<modulo>.py,
    vapt/derivacao/<modulo>.py, vapt/entrega/<modulo>.py) continua editavel;
  - a ferramenta do painel de terminal do app do Claude (mcp__terminal__run_in_terminal), sempre, como pede a
    decisoes-v1.md, 160, com o motivo MOTIVO_PAINEL: o painel roda no shell do DA, onde o Claude tira as marcas de
    ambiente e, com um salto (explorer.exe abrindo um script), a cadeia de pais que o motor confere;
  - nas ferramentas Bash e PowerShell, pedido as rotas do servidor da tela no loopback (ROTA_DA_TELA), comando que cita
    o perfil temporario do navegador da tela (PERFIL_DA_TELA, com curinga inclusive), codigo que chama o processo de
    fundo ou o servidor da tela (CODIGO_DA_TELA), despejo de memoria de processo (DESPEJO_DE_MEMORIA: o token, a
    sessao e as fontes ficam na memoria do processo de fundo) e teclas ou cliques simulados (TECLAS_SIMULADAS: a
    janela da tela tem DevTools); nas ferramentas de arquivo, escrita no perfil da tela; nas de leitura (Read, Glob,
    Grep), caminho ou padrao no perfil da tela; nas de navegador (mcp__claude-in-chrome__*, mcp__Claude_Browser__*,
    WebFetch), as rotas da tela, o cookie dela (COOKIE_DA_TELA), o cabecalho e a meta do token CSRF das escritas
    (CSRF_DA_TELA; o Claude nunca chega as rotas de escrita da tela) e o perfil. O "vapt tela abrir" passa: quem abre a
    tela e o Claude (decisoes-v1.md, 159), e o token da entrada nunca sai do processo de fundo;
  - escrita no aval do download do Chromium com janela (aval-chromium-janela.json, decisoes-v1.md, 158), que so o DA
    da.
  - desde o M7c (P1), a leitura do job pelo Claude so pelo que a secao 7.4 da arquitetura permite: dentro de uma pasta
    de job (achada subindo do caminho pedido ate um estado.json), so PERMITIDOS_NO_JOB e sugestoes/miniaturas/**; fora
    de um job, nunca PSD, PSB nem arquivo de fonte (EXTENSOES_FONTE, igual a do motor; desde 30/11/2026, so no
    territorio do Vapt, ver abaixo). Vale
    para Read, Glob e Grep, para os comandos de leitura da Bash e da PowerShell (VERBO_DE_LEITURA, python -c, open()
    e para as ferramentas que sobem arquivo ou agem sem o DA (mcp__*, Artifact, SendUserFile), com a entrada inteira
    conferida como texto (TEXTO_QUE_SOBE) e cada caminho dela pela mesma regra. A busca recursiva com raiz que contem
    pasta negada e negada, menos na raiz sugestoes/ (e, na busca de conteudo, so sem o arquivo de segredos abaixo). Os
    comandos job criar, trocar-entrada e remover-entrada do motor pelo interpretador do interpretador.json passam com
    PSD ou fonte no argumento: o motor le o arquivo no processo filho isolado (7.6). Um script gravado antes e rodado
    com outro caminho continua de fora (risco declarado na 7.6). Desde a revisao do P1, no terminal (Bash, PowerShell e
    Monitor) o caminho do job e conferido com qualquer verbo (decidir_leitura_por_comando), o alvo real de uma ligacao
    simbolica e a ligacao fisica na lista permitida tambem, e o root do Artifact e base dos caminhos de files.
  - a regra de marcas (M7c, M2: a escrita e a leitura numa pasta marcas, a biblioteca antiga da agencia) saiu na
    0.20.1 (nº213, 3; nº223), junto com a biblioteca configurada como evidencia de territorio.
  - desde o M7c (S3), a escrita do Claude no que so o motor grava em sugestoes/ (sugestoes/miniaturas/**,
    pacote-modelo.json, pacote-specs.json e sugestoes-validadas.json), com o motivo MOTIVO_SUGESTOES: nas ferramentas
    de arquivo pelo caminho pedido e pelo alvo real; no terminal pelo alvo de redirecao, pelo destino de copia,
    movimento e ligacao, pelos verbos que gravam o argumento e pelo codigo que grava arquivo
    (decidir_escrito_do_motor_por_comando); e o codigo do motor que grava esses arquivos (CODIGO_DE_SUGESTOES), num
    comando que roda codigo. O Claude escreve so sugestoes.json e mapeamento-specs.json e roda "vapt sugestao
    importar". Revisao do S3: a palavra do shell com aspas no meio, escape, chaves ou variavel; o nome montado na hora
    numa pasta sugestoes; a ligacao fisica (fsutil hardlink, mklink /H, link, cp -l e cp -s); o comando dentro de outro
    (bash -c, cmd /c, powershell -Command, Start-Process, xargs); o nome do modulo ou da funcao do motor montado em
    pedacos junto com importacao dinamica. Buscar no fonte (grep, rg, git, Select-String) e copiar dali para fora com o
    mesmo nome seguem.
Escrita pelo terminal inclui redirecao, copia, movimento e troca de nome (os.replace, os.rename, shutil,
Rename-Item, ren, Move-Item, Copy-Item) e a opcao --saida do motor. O motor chamado como vapt, vapt.exe,
vapt.cli ou vapt.__main__ conta igual. O comando e conferido como chegou e normalizado (sem aspas, sem o
escape ^ do cmd e ` do PowerShell, caminhos sem ./, // e segmento/..), e subcomando numa variavel ($c, %c%) e negado; o
caminho das ferramentas de arquivo tambem e normalizado.
Com a negacao, o Claude recebe o motivo: o ato e do DA, na tela do Vapt (MOTIVO), ou a leitura nao e permitida
(MOTIVO_LEITURA). Sem negacao, o
gancho nao imprime nada e o Claude Code segue o fluxo normal de permissao. O codigo de saida e sempre 0.

Desde a revisao do M7a, o codigo que cita o Vapt e chama os gravadores de baixo do motor (contratos.gravar,
arquivos.gravar_*_atomico) e negado sempre, e a escrita com caminho do DA pela constante de um modulo (mb.ARQUIVO) ou
montado por partes entre aspas (Path(j, 'briefing', 'x.json')) tambem.
Desde a segunda revisao do M7b, fase B, o comando que importa um modulo de teste do plugin (MODULO_DE_TESTE: os testes
da tela trazem o servidor, os atos e os ajudantes HTTP), que cita o servidor ou os atos da tela pelo nome
(ServidorTela, atos_do_job, em CODIGO_DA_TELA) ou que tira do ambiente uma marca do Claude (MARCA_DO_CLAUDE com
TIRA_DO_AMBIENTE, ou o ambiente zerado) tambem e negado, cite o Vapt ou nao. Rodar e ler os testes seguem.
Este gancho cobre o caminho direto do Claude, pelo texto do comando e pelo caminho do arquivo: nao le o conteudo de um
script gravado antes nem resolve caminho montado por partes ou nome de modulo partido, entao barra o engano e nao o
desvio feito de proposito (docs/m1-interfaces.md, M6). O motor confere o console de novo (vapt.humano) so no
comando; um arquivo do DA escrito a mao nao tem prova de quem gravou (confirmado_por e dado sem segredo). Os riscos
residuais (esse e o de um processo do mesmo usuario, fora do Claude, que escreve teclas num console) ficam declarados.

Revisao de 23/11/2026 (falsos positivos vistos no uso): a palavra solta de um texto livre numa ferramenta mcp__ so
conta como caminho com barra, unidade, til, curinga ou extensao negada (o valor inteiro de um campo segue contando
quando existe); a leitura pelo terminal acompanha o cd literal feito antes no mesmo comando (_segmentos_com_pasta); e
as redirecoes que nao gravam arquivo (2>&1, > $null, > /dev/null, > NUL) nao contam como escrita (_escreve).

Revisao de 25/11/2026 (falsos positivos do codigo que grava arquivo): com CODIGO_QUE_GRAVA no comando, a variavel do
shell atribuida uma vez so, com valor literal, no comeco do comando (D="/pasta"; ... "$D") e trocada pelo valor e
conferida como caminho (_variaveis_literais); e o curinga do codigo (sys.argv[1], r'[^"]+', a * b) so conta quando pode
alcancar um escrito do motor ou quando a pasta e a sugestoes (_curinga_alcanca_o_motor). A variavel que o gancho nao
resolve continua negada.

Revisao de 30/11/2026 (escopo do gancho): o gancho so nega quando a acao toca o territorio do Vapt. As regras acima
ficam como estavam (_decidir_pelas_regras), e cada saida que nega tem uma categoria:
  - global, vale em qualquer pasta: os comandos e o codigo do motor (SUBCOMANDO, CODIGO, CONSTANTE_DE_CAMINHO com vapt,
    motor_geral, CODIGO_DE_SUGESTOES), os atos do DA e os nomes proprios dos arquivos dele (NOMES_PROPRIOS_DO_DA), a
    tela (ROTA_DA_TELA, CODIGO_DA_TELA, COOKIE_DA_TELA, CSRF_DA_TELA, PERFIL_DA_TELA), o painel, a marca do Claude
    tirada do ambiente (MARCA_DO_CLAUDE com TIRA_DO_AMBIENTE, AMBIENTE_ZERADO), MODULO_DE_TESTE, DESPEJO_DE_MEMORIA,
    TECLAS_SIMULADAS e os escritos do motor em sugestoes/ citados pelo nome (NOMES_DO_MOTOR_EM_SUGESTOES, a pasta
    sugestoes/miniaturas e o curinga que os alcanca);
  - territorial, todo o resto: a extensao de PSD e de fonte, o nome incerto em sugestoes/ (variavel, cd que o gancho
    nao acompanha), TEXTO_QUE_SOBE e a extensao no envio, as pastas e os arquivos do DA de nome
    comum (briefing/, entrega/, derivacao/, PARTE_DO_DA sem o codigo ou o comando do motor no texto, MARCA_DO_MOTOR,
    render/<f>/, o estado.json) e a leitura do job.
A saida territorial so nega com evidencia de territorio (_Territorio): sem cwd no evento; ou o cwd, ou um caminho
citado em qualquer texto da entrada (por qualquer das leituras de _Territorio._leituras), dentro de um job (estado.json
acima) ou numa pasta que contem um job no limite da busca (a biblioteca configurada deixou de ser evidencia na
0.20.1, nº223). Sem evidencia, a saida territorial
vira None, e so uma saida global nega (decidir_com_motivo). Com evidencia, a decisao e a de antes, sem mudanca: a duvida
dentro do territorio nega; so fora dele a duvida libera. O cd que o gancho nao acompanha (bash -c, os.chdir, Join-Path,
tar -C, cwd=) pesa so pelo que cita: a pasta dele entra na evidencia, mas ele nao e evidencia por si.
Quarta rodada da revisao (30/11/2026): o caminho longo e normalizado antes de qualquer limite; as leituras ganham o
provedor do PowerShell (FileSystem::), o escape no nome (j\\ob, \\157, \\x6f), file://localhost/, ${NOME:-valor}, cada
valor de uma variavel redefinida, a cadeia de cd na ordem do texto e os literais juntos (os.path.join, +, Path / 'x',
espaco escapado); o caminho que nao existe tem a evidencia do ancestral mais fundo que existe, e esse ancestral entra na
busca (menos a raiz de uma unidade, que so conta citada como tal: '</p>' ou 'a / b' no conteudo nao a citam); o
conteudo grande nao vira evidencia
pelo tamanho; e o curinga que alcanca um escrito do motor, com a pasta incerta, e global como o nome dele.
Quinta rodada (01/12/2026, falsos positivos fora do territorio): a pasta do DA montada por partes so e global com o
codigo ou o comando do motor no texto (MARCA_DO_MOTOR), nao com a palavra vapt solta (vapt-site, notas_vapt.py, um
comentario); a pasta do usuario so vira base com o texto que enraiza um caminho nela (CASA: Path.home(), expanduser,
$HOME, %USERPROFILE%, o ~ que comeca um caminho; nao a palavra home nem ~2x), e essa base e conferida so para cima (o .
nunca e resolvido contra ela); o ancestral de um caminho que nao existe que cai na pasta do usuario ou acima dela nao
entra na busca de cima para baixo ('~/lib/x', o alias do Vite); a ferramenta que sobe pasta (mcp__*, Artifact,
SendUserFile) percorre so a pasta citada; e o conteudo com milhares de caminhos relativos e conferido pelas listas das
pastas (lidas uma vez), com o ancestral achado da raiz para baixo e um orcamento de trabalho (LIMITE_DE_TRABALHO)
que, no estouro, ainda roda a busca de cima para baixo e conta como territorio so com uma palavra do Vapt no evento.
0.20.2 (nº224), ajuste das travas, classe 5: a busca recursiva escondida conta (-Depth e os prefixos de -Recurse do
PowerShell, ls -R, --recursive, dir /s, find e tree); o curinga cuja base contem job e conferido pelos nomes que alcanca
(cat testes/*/laudo/*, com qualquer verbo); cada pedaco recursivo sem raiz propria confere a pasta em que roda; e a
listagem simples isolada (N32) nao herda o recursivo de outro pedaco, so com todas as condicoes de
_listagens_isoladas. A mensagem de recusa da leitura diz que o arquivo fora do job pode ser lido a parte (N6, N7).
0.20.2 (nº224), classe 4 (o escrito do motor): sem escrito do motor citado no comando, o codigo que grava confere os
candidatos do pedaco que grava e dos que o alimentam, e dos outros pedacos saem so os inofensivos ("{print $2}", "*",
"*.json" que nao alcanca o pacote); no corpo de heredoc com rotulo entre aspas, $ e crase sao texto, salvo quando um
shell le o corpo; a variavel literal do proprio comando se expande no cd e no destino; e o cd literal so e confiavel
quando a pasta existe, sem ligacao, fora de job e de sugestoes, sem CDPATH e sem nada antes que mexa na arvore. Com
um escrito do motor citado, a regra e a de antes.
0.20.2 (nº224), classe 1: as tres caixas do app que so mostram texto (CAIXAS_DO_APP, pelo nome exato) ficam fora das
travas, sempre, tambem com a sessao dentro de um job (resposta 1 do Duda). As outras ferramentas mcp__ seguem como
antes.
0.20.2 (nº224), classe 3: as tres regras de nome (CODIGO, CODIGO_DA_TELA e MODULO_DE_TESTE) procuram num texto
proprio (_texto_dos_nomes). O comando so de busca (_so_de_busca) nao entra; o corpo de heredoc gravado em arquivo por
cat ou tee, com o resto do comando so de busca, sai (resposta 2 do Duda: igual ao script gravado pela Write), tambem
da pasta do DA montada por partes (PARTE_DO_DA); e o codigo do python -c que so importa modulo do motor sai (o humano,
o servidor e o processo da tela e os modulos de teste ficam de fora). Na duvida de leitura, fica o comando inteiro. As
outras regras seguem com o texto inteiro.
0.20.2 (nº224), classe 2 (a palavra briefing, derivacao ou entrega numa mensagem): a regra da pasta do DA procura num
texto proprio (_texto_da_pasta_do_da). Perde as palavras so a mensagem literal (git commit e tag -m, gh --title e
--body, pytest -k; entre aspas, numa linha) e o corpo de heredoc que vira mensagem (git commit, tag ou notes -F -, gh
--body-file -) ou arquivo (cat > arquivo que nada usa depois), com todo pedaco sossegado. Na duvida (xargs, eval,
read, shell, $( e crase, <<<, .Split( e -split, variavel, escape de aspa, gancho ou editor do git), o comando inteiro.
O portao conhece install, rsync, touch, dd, tar, unzip, ln, robocopy, xcopy e git restore, apply e checkout, e le a
palavra com barra, aspas ou crase no meio como o shell. "remove" nao casa com move, o >= e o <= entre aspas nao gravam
e o open() so grava com modo de gravacao. N30 (sed) segue negada.
0.20.2 (nº224), rodada de ataque ao ajuste: a recursao escondida (-s do Get-ChildItem, hifen Unicode, ls --rec*, tree
depois de cmd /c, du -a, where /r) e os leitores que descem sozinhos (git grep, diff -r, forfiles /s, os.walk, rglob,
AllDirectories); o cd literal para pasta que contem job volta a ser incerto, e o curinga do codigo que grava que cai
em sugestoes/ de job nega; com o cwd dentro de job a pasta do DA usa o texto de antes, e truncar grava; o verbo atras
de then, do, {, !, NOME=valor, xargs, eval e do bloco do PowerShell; o destino colado na opcao; tar, unzip, 7z,
Expand-Archive, env -C, perl e ruby -i, python -m json.tool, curl e wget; o codigo que grava em sugestoes/ de job; rm,
del, Remove-Item e a origem do mv; a variavel literal em qualquer ponto; o corpo gravado e rodado pelo git; a linha de
comando do motor importada; e, no mcp, file://localhost/, file:/, o %XX e os campos de arquivo com orcamento proprio.
"""
import ast
import fnmatch
import glob
import json
import os
import re
import stat
import sys
import urllib.parse

MOTIVO = ('O Vapt recusa este comando pelo Claude: render, confirmação de linkado, confirmação de spec, '
          'confirmação de briefing, aprovação, entrega e parâmetros de entrega só partem do DA, por um clique na '
          'tela do Vapt. Diga ao DA que isso se faz na tela, onde o Vapt pergunta e grava. Não tente outro '
          'caminho para o mesmo efeito.')
# M7c, P1: a leitura do job pelo Claude so pelo que a secao 7.4 da arquitetura permite. 0.20.2 (nº224): a frase do
# arquivo fora do job, para o Claude nao repetir o comando negado (N6, N7); a regra nao muda
MOTIVO_LEITURA = ('O Vapt recusa esta leitura pelo Claude. Dentro da pasta de um job, o Claude lê só o pacote para '
                  'o modelo e as sugestões, na pasta sugestoes/; o PSD, os arquivos de fonte, o laudo, o briefing, o '
                  'render e a entrega não chegam ao Claude nem à API. O que o DA precisa ver '
                  'está na tela do Vapt. Um arquivo fora da pasta do job pode ser lido à parte, num comando só '
                  'dele, pelo caminho dele. Não tente outro caminho para o mesmo efeito.')
# a regra de marcas (M7c, M2; MOTIVO_MARCA) saiu na 0.20.1 (nº213, 3; nº223)
# M7c, S3: o pacote para o modelo, as miniaturas e as sugestoes conferidas so o motor grava
MOTIVO_SUGESTOES = ('O Vapt recusa esta gravação pelo Claude: o pacote para o modelo, o pacote das specs, as '
                    'miniaturas e as sugestões conferidas só o motor grava. O Claude escreve só sugestoes/sugestoes.json '
                    '(e sugestoes/mapeamento-specs.json) e depois roda o comando sugestao importar do motor. Não tente '
                    'outro caminho para o mesmo efeito.')
MOTIVO_PAINEL = ('O Vapt recusa comandos do Claude no painel de terminal do app: o painel roda no terminal do DA, '
                 'e o que só o DA faz não parte do Claude. O que não é do DA (job proxima, doctor) segue pelas '
                 'ferramentas Bash ou PowerShell; o resto só parte do DA. Não tente outro caminho para o mesmo efeito.')
# a Monitor do Claude Code tambem roda um comando no shell (revisao do P1, M7c): as mesmas regras da Bash
FERRAMENTAS_DE_COMANDO = ('Bash', 'PowerShell', 'Monitor')
FERRAMENTAS_DE_ARQUIVO = ('Write', 'Edit', 'MultiEdit', 'NotebookEdit')
# ferramenta do app do Claude que digita um comando no painel de terminal, no shell do DA e fora da sandbox
# (decisoes-v1.md, 160). O motor recusa o painel (vapt.humano, marcas medidas do painel); o gancho nega a
# ferramenta sempre: o texto do comando nao diz o que ele faz (string partida, script gravado antes). A
# mcp__terminal__open_terminal_tab nao digita comando nenhum e fica de fora
FERRAMENTAS_DO_PAINEL = ('mcp__terminal__run_in_terminal',)
# 0.20.2 (nº224), classe 1: as caixas do app que so mostram texto na tela (a pergunta do fim, o plano e o capitulo).
# Nao abrem nem enviam arquivo. Ficam fora das travas, sempre, so pelo nome exato (resposta 1 do Duda, opcao A)
CAIXAS_DO_APP = ('mcp__ccd_turn__wrap_up', 'mcp__ccd_turn__update_plan', 'mcp__ccd_session__mark_chapter')
FERRAMENTAS_DE_LEITURA = ('Read', 'Glob', 'Grep')
CAMPOS_DE_LEITURA = ('file_path', 'path', 'pattern', 'glob', 'notebook_path')
# ferramentas de navegador e de rede do Claude: o que elas pedem e conferido pelo texto inteiro da entrada
PREFIXOS_DE_NAVEGADOR = ('mcp__claude-in-chrome__', 'mcp__Claude_Browser__')
FERRAMENTAS_DE_REDE = ('WebFetch',)
# subcomandos humanos do Vapt, depois de "vapt" e de opcoes globais quaisquer. Os mesmos de
# vapt.humano.COMANDOS, com teste (aprovar e entregar: decisoes-v1.md, 138 e 142)
SUBCOMANDOS_HUMANOS = ('render', 'linkado confirmar', 'spec confirmar', 'briefing confirmar', 'aprovar', 'entregar',
                       'parametros-entrega')
_PRIMEIRAS = sorted({c.split()[0] for c in SUBCOMANDOS_HUMANOS})
SUBCOMANDO = re.compile(r'vapt(?:\.exe|\.cli|\.__main__)?["\']?(?:\s+--?[\w-]+(?:[ =](?!%s)[^\s|;&]+)?)*'
                        r'\s+(%s)(?![\w./\\-])' % ('|'.join(r'%s\b' % c for c in _PRIMEIRAS),
                                                 '|'.join(r'\s+'.join(c.split()) for c in SUBCOMANDOS_HUMANOS)),
                        re.IGNORECASE)
# 0.20.2 (nº224): o subcomando depois do codigo que importa vapt.__main__ ou vapt.cli (python -c "import
# vapt.__main__;print(1)" render x): o ; e o fim das aspas no meio
SUBCOMANDO_DEPOIS_DO_CODIGO = re.compile(
    r'vapt\s*\.\s*(?:__main__|cli)\b[^\n"\']*["\'](?:\s+--?[\w-]+(?:[ =](?!%s)[^\s|;&]+)?)*\s+(%s)(?![\w./\\-])'
    % ('|'.join(r'%s\b' % c for c in _PRIMEIRAS), '|'.join(r'\s+'.join(c.split()) for c in SUBCOMANDOS_HUMANOS)),
    re.IGNORECASE)
# 0.20.2 (nº224): importar a linha de comando do motor (vapt.__main__, vapt.cli) em codigo roda o motor inteiro, com
# os argumentos do processo. Ninguem precisa importa-la; o python -m vapt segue pelas regras do motor
IMPORTA_A_CLI_DO_MOTOR = re.compile(
    r'\bimport\s+[^\n;]*\bvapt\s*\.\s*(?:__main__|cli)\b|\bfrom\s+vapt\s*\.\s*(?:__main__|cli)\s+import\b|'
    r'\bfrom\s+vapt\s+import\s+[^\n;]*\b(?:__main__|cli)\b|'
    r'(?:import_module|__import__|run_module|run_path)\s*\(\s*[rRbBuU]?[\'"]vapt\.(?:__main__|cli)[\'"]|'
    r'run_module\s*\(\s*[rRbBuU]?[\'"]vapt[\'"]', re.IGNORECASE)
# subcomando passado numa variavel (PowerShell $c, cmd %c%): o gancho nao sabe qual e, entao nega
SUBCOMANDO_EM_VARIAVEL = re.compile(r'vapt(?:\.exe|\.cli|\.__main__)?(?:\s+--?[\w-]+(?:[ =][^\s|;&]+)?)*\s+[$%]',
                                    re.IGNORECASE)
# codigo do motor que grava o que so o DA grava, ou que mexe na conferencia. Da aprovacao e da entrega: os modulos
# vapt.entrega.aprovacao e vapt.entrega.validar, o registro, o selo e a gravacao deles e os handlers do aprovar
# e do entregar (o selo dos registros, registro_sha256 e relatorio_sha256, so pega mexida acidental: e um sha256 sem
# segredo e nao prova quem gravou)
CODIGO = re.compile(r'renderizar\s*\(|linkados\s*\.\s*(confirmar|sessao)|confirmar\s*\.\s*sessao|'
                    r'vapt\s*\.\s*humano|from\s+vapt\s+import\s+[^\n;]*\bhumano\b|\bhumano\s*\.\s*\w+\s*=|'
                    r'_SELOS|console_interativo|'
                    r'vapt\s*\.\s*entrega\s*\.\s*(aprovacao|validar|parametros|_\w)|'
                    r'from\s+vapt\s*\.\s*entrega\s+import\s+[^\n;]*\b(aprovacao|validar|parametros)\b|'
                    r'from\s+vapt\s+import\s+[^\n;]*\bentrega\b|'
                    r'aprovacao\s*\.\s*(registro|gravar|selo|ARQUIVO)\b|validar\s*\.\s*(gravar|_trocar|selo|relatorio)\s*\(|'
                    r'\b_(aprovar|entregar|parametros_entrega)\s*\(|'
                    # o nucleo comum da aprovacao (vapt.entrega.nucleo_aprovar, M7b B4), os atos longos da tela
                    # (vapt.tela.ato_aprovar e ato_render), o humano lido como atributo de outro modulo do motor
                    # (portao.humano, execucao.humano) e as funcoes que abrem a sessao e emitem o Disparo da tela
                    # (revisao do M7b, fase B). O nome de arquivo .py do nucleo segue livre (git diff, sed no fonte)
                    r'\bnucleo_aprovar\b(?!\.py)|\.\s*humano\b(?!\.py)|\babrir_sessao_tela\b|\bexigir_tela\b|'
                    r'vapt\s*\.\s*tela\s*\.\s*ato_\w+|from\s+vapt\s*\.\s*tela\s+import\s+[^\n;]*\bato_\w+|'
                    # os gravadores do M7 (revisao do M7a): o briefing confirmado (vapt.briefing.salvar e a gravacao
                    # com historico), o rascunho da tela e os atos da janela (vapt.tela.rascunho e .atos) e o modo
                    # de dados (vapt.job.modo_dados, decisoes-v1.md, 170), pelo modulo ou pela funcao
                    r'vapt\s*\.\s*briefing\s*\.\s*salvar\b|from\s+vapt\s*\.\s*briefing\s+import\s+[^\n;]*\bsalvar\b|'
                    r'vapt\s*\.\s*tela\s*\.\s*(?:rascunho|atos)\b|'
                    r'from\s+vapt\s*\.\s*tela\s+import\s+[^\n;]*\b(?:rascunho|atos)\b|'
                    r'vapt\s*\.\s*job\s*\.\s*modo_dados\b|from\s+vapt\s*\.\s*job\s+import\s+[^\n;]*\bmodo_dados\b|'
                    r'gravar_com_historico|confirmar_familia|confirmar_da_tela|'
                    # a declaracao do DA de texto como imagem (0.9.1, vapt.fontes.como_imagem): o modulo, a importacao
                    # dele e as funcoes que aplicam a declaracao na conferencia de fontes
                    r'vapt\s*\.\s*fontes\s*\.\s*como_imagem\b|'
                    r'from\s+vapt\s*\.\s*fontes\s+import\s+[^\n;]*\bcomo_imagem\b|'
                    r'\bcomo_imagem\s*\.\s*(?:gravar|reaplicar|aplicar|remover)\b|'
                    # os formatos digitados pelo DA na tela (0.9.2, vapt.specs.digitados): o modulo, a importacao
                    # dele e a funcao que grava
                    r'vapt\s*\.\s*specs\s*\.\s*digitados\b|'
                    r'from\s+vapt\s*\.\s*specs\s+import\s+[^\n;]*\bdigitados\b|'
                    r'\bdigitados\s*\.\s*gravar\b|'
                    # a fase gravada em dia no proprio processo (vapt.job.nucleo.renovar_fase, so do ato de spec da
                    # tela) e o estado.json pelo codigo (gravar_estado): carimbariam como em dia uma saida de fase escrita
                    # a mao, como specs/formatos-do-job.json (revisao do M7a)
                    r'\brenovar_fase\b|\bgravar_estado\b|'
                    r'\btela\s*\.\s*(?:rascunho|atos)\b|\bbriefing\s*\.\s*salvar\b|\bjob\s*\.\s*modo_dados\b|'
                    # os gravadores do motor por baixo de todos os outros (revisao do M7a): contratos.gravar e os
                    # gravar_*_atomico de vapt.arquivos gravam qualquer arquivo do DA com o caminho que receberem
                    r'\bcontratos\s*\.\s*gravar\b|\bgravar_(?:bytes|texto|json)_atomico\b', re.IGNORECASE)
# caminho de arquivo do DA pela constante de um modulo do motor (mb.ARQUIVO, mc.ARQUIVO_LINKADOS, PASTA_HISTORICO):
# nega junto com uma escrita no comando que cita o Vapt (revisao do M7a)
CONSTANTE_DE_CAMINHO = re.compile(r'\b\w+\s*\.\s*(?:ARQUIVO|PASTA)\w*\b')
# caminho montado por partes, com a pasta do DA como parte entre aspas (Path(j, 'briefing', 'x.json'),
# Path(j) / 'briefing' / 'x.json'): nega junto com uma escrita, no comando como chegou
PARTE_DO_DA = re.compile(r'[\'"](?:briefing|derivacao|entrega|specs|render|parametros)[\'"]\s*[,/)]', re.IGNORECASE)
# o codigo ou o comando do motor num texto (revisao de 01/12/2026, quinta rodada do escopo): a importacao do pacote
# (import vapt, from vapt, import_module('vapt...'), python -m vapt), um modulo dele lido como atributo (vapt.briefing,
# vapt.job; nao o nome de arquivo vapt.py nem vapt.md) e o executavel na posicao de comando (vapt job ..., .venv/
# Scripts/vapt.exe ...). Sensivel a caixa, como o import do Python. Torna global a pasta do DA montada por partes
# (PARTE_DO_DA); a palavra vapt solta num caminho (vapt-site, notas_vapt.py) ou num comentario nao conta
MARCA_DO_MOTOR = re.compile(
    r'\b(?:from|import)\s+vapt\b|-m\s+vapt\b|'
    r'(?:import_module|__import__|run_module)\s*\(\s*[rRbBuU]?[\'"]vapt\b|'
    r'(?<![\w.-])vapt\.(?!(?:py[cdiw]?|md|json|txt|toml|cfg|ini|log|html?|css|[jt]sx?|svg|png|jpe?g|lock|'
    r'ya?ml|zip|bak)\b)[A-Za-z_]|'
    r'(?:^|[|;&(\n`]|\$\()\s*(?:&\s*)?(?:[^\s|;&()\'"]*[/\\])?vapt(?:\.exe)?["\']?(?=\s|$)')
# entrega/** (menos o codigo-fonte do pacote: vapt/entrega/<modulo>.py e o __pycache__ dele), o manifesto e o
# relatorio da entrega e os parametros de entrega do job (sentido da rotacao, decisoes-v1.md, 139) tambem sao do DA ou
# do motor. A excecao do codigo-fonte vale so logo depois de vapt/ e para um nome de modulo inteiro, que termina o
# caminho (nada de aprovados/x.py, {a.jpg,x.py}, a.jpg,x.py, kv.py.jpg nem x.md)
FONTE_DO_PACOTE = r'(?:__pycache__/)?\w+(?:\.[\w-]+)?\.pyc?(?![\w.\\/{},-])'
# briefing/** e derivacao/** inteiros (M7a, fatia 1: o rascunho da tela, o historico e subpastas), com a mesma excecao
# do codigo-fonte do pacote; e o estado.json do job (decisoes-v1.md, 170: o modo de dados sai da tela, nunca do Claude)
ARQUIVOS_DO_DA = re.compile(r'(^|[\\/])((?<!skills[\\/])(?:(?<!vapt[\\/])briefing[\\/]|briefing[\\/](?!%(f)s))|'
                            r'(?<!skills[\\/])(?:(?<!vapt[\\/])derivacao[\\/]|derivacao[\\/](?!%(f)s))|'
                            r'estado\.json\b|'
                            r'specs[\\/]confirmacoes\.json|render[\\/][^\\/]+[\\/]'
                            r'(master\.png|render\.json|contrato\.json)|linkados-confirmados\.json|'
                            r'(?<!vapt[\\/])entrega[\\/]|entrega[\\/](?!%(f)s)|manifesto-licenca\.json|relatorio-entrega\.json|'
                            r'parametros[\\/]entrega\.json|aval-chromium-janela\.json|'
                            # a declaracao do texto como imagem (0.9.1) tambem so pelo nome, com o cwd em briefing
                            r'texto-como-imagem\.json\b|'
                            # os formatos digitados pelo DA na tela (0.9.2), tambem so pelo nome
                            r'formatos-digitados\.json\b)' % {'f': FONTE_DO_PACOTE},
                            re.IGNORECASE)
# o perfil de marca (perfil-marca.json), SEGMENTO_MARCAS e NOME_MARCAS sairam com a regra de marcas na 0.20.1 (nº223)
# o verbo que grava, move, copia ou cria pasta, sem o > sozinho (a pasta do DA de nome comum citada sozinha)
# 0.20.2 (nº224), classe 2: "remove" deixa de casar com move; Remove-Item e os.remove seguem contando
ESCRITA_FORTE = re.compile(r'\b(?:cp|mv|ren|rename)\b|copy|(?<!re)move|New-Item|Set-Content|Out-File|Add-Content|'
                           r'\bsed\s+-i|write_text|write_bytes|open\s*\(|'
                           r'os\s*\.\s*(?:replace|rename|link|symlink|remove)|shutil\s*\.|Rename-Item|Move-Item|'
                           r'Copy-Item|Remove-Item|--saida|mkdir|unlink|rmdir', re.IGNORECASE)
# curinga num caminho de comando que grava: no maximo tantos nomes conferidos pelo que existe
LIMITE_DO_CURINGA = 2000  # numero-neutro: so limita o tempo do gancho num curinga largo
# tela de briefing (M7a2; decisoes-v1.md, 159; proposta do M7, 160c): o Claude abre a tela ("vapt tela abrir"
# passa), mas nao pede as rotas do servidor dela no loopback (a entrada, a api, a fonte, os assets e o controle), nao
# chama o processo de fundo nem o servidor pelo codigo e nao toca no perfil temporario do navegador da tela (pastas
# dsd-, o arquivo do dono)
ROTA_DA_TELA = re.compile(r'(?:127\.0\.0\.1|localhost|\[?::1\]?)(?::[^/\s]*)?/+(?:entrar|api|fonte|asset|controle|'
                          r'render|final|tela\.(?:js|css)|fontes\.css)\b', re.IGNORECASE)
# o perfil pelo nome, ou por curinga logo depois do prefixo dsd- (dsd-t*, dsd-*)
PERFIL_DA_TELA = re.compile(r'(?<![\w-])dsd-(?:tela|nasce)-|dsd-dono\.json|(?<![\w-])dsd-[\w-]*[*?\[]', re.IGNORECASE)
COOKIE_DA_TELA = re.compile(r'dsd_tela', re.IGNORECASE)
# o cabecalho do token CSRF das escritas da tela e a meta da pagina que o entrega (vapt.tela.servidor)
CSRF_DA_TELA = re.compile(r'x-vapt-csrf|dsd-csrf', re.IGNORECASE)
# despejo da memoria de um processo (rundll32 comsvcs.dll MiniDump, procdump, createdump do .NET)
DESPEJO_DE_MEMORIA = re.compile(r'minidump|procdump|createdump', re.IGNORECASE)
# teclas e cliques simulados numa janela (SendKeys do Windows Forms e do WScript.Shell, AppActivate, SendInput)
TECLAS_SIMULADAS = re.compile(r'sendkeys|sendwait|sendinput|keybd_event|mouse_event|appactivate|setcursorpos',
                              re.IGNORECASE)
CODIGO_DA_TELA = re.compile(r'vapt\s*\.\s*tela\s*\.\s*(?:processo|servidor)\b|'
                            r'from\s+vapt\s*\.\s*tela\s+import\s+[^\n;]*\b(?:processo|servidor)\b|'
                            # o servidor e os atos da tela pelo nome, lidos como atributo de qualquer modulo (segunda
                            # revisao do M7b, fase B: test_tela_ato_render.ts.ServidorTela, test_tela_ato_aprovar.ta)
                            r'\bServidorTela\b|\batos_do_job\b',
                            re.IGNORECASE)
# modulo de teste do plugin importado num comando (segunda revisao do M7b, fase B): os testes da tela trazem o servidor,
# os atos e os ajudantes HTTP com cookie e CSRF (_entrar, _pedir, _confirmar), e uma linha comum subiria a tela e
# aprovaria pelo caminho do clique do DA. Rodar e ler os testes seguem (pytest testes/test_x.py, cat, git diff): so o
# import do modulo pelo nome e negado
MODULO_DE_TESTE = re.compile(r'\bimport[ \t]+[\w \t,.]*?\b(?:test_\w+|conftest)\b(?!\.py)|'
                             r'\bfrom[ \t]+[\w.]*?\b(?:test_\w+|conftest)[ \t]+import\b|'
                             r'(?:import_module|__import__|run_module|run_path|spec_from_file_location|SourceFileLoader)'
                             r'\s*\([^)]*\b(?:test_\w+|conftest)\b', re.IGNORECASE)
# as marcas do Claude tiradas do ambiente (vapt.humano.VARIAVEIS_DO_CLAUDE e as do painel): o processo da tela so
# confere essas marcas (ambiente_da_tela), e sem elas o Disparo sairia com meio tela e origem da. Nega a remocao ou a troca
# de uma marca pelo nome (o nome em maiusculas, como o ambiente o tem) e o ambiente zerado (segunda revisao do M7b,
# fase B). Ler o ambiente segue
MARCA_DO_CLAUDE = re.compile(r'\b(?:CLAUDE\w*|AI_AGENT|TERM_PROGRAM)\b')
TIRA_DO_AMBIENTE = re.compile(r'environ\s*\.\s*(?:pop|popitem|clear|update|setdefault|__delitem__)\b|'
                              r'\bdel\s+os\s*\.\s*environ|environ\s*\[[^\]]*\]\s*=(?!=)|\b(?:un|put)setenv\b|'
                              r'\bunset\b|\benv\s+(?:-\w*u\b|--unset)|Remove-Item\b[^\n|;]*\benv:|'
                              r'\$env:\w+\s*=(?!=)|SetEnvironmentVariable|\bset\s+\w+=', re.IGNORECASE)
AMBIENTE_ZERADO = re.compile(r'\benv\s+(?:-\w*i\b|--ignore-environment)|environ\s*\.\s*clear\b|UseNewEnvironment',
                             re.IGNORECASE)
ESCRITA = re.compile(r'(>|\btee\b|Set-Content|Out-File|Add-Content|\bcp\b|\bmv\b|copy|move|New-Item|\bsed\s+-i|'
                     r'write_text|write_bytes|open\s*\(|os\s*\.\s*(replace|rename|link|symlink)|shutil\s*\.|'
                     r'Rename-Item|\bren\b|\brename\b|Move-Item|Copy-Item|--saida)', re.IGNORECASE)
# revisao de 23/11/2026: a redirecao que nao grava arquivo (2>&1, >&2, > $null, > /dev/null, > NUL) nao conta como
# escrita. Sem isso, "pytest ... 2>&1" com uma palavra como briefing no -k era negado como escrita numa pasta do DA
REDIRECAO_SEM_ARQUIVO = re.compile(r'[\d*]?>>?\s*(?:&\s*\d+|\$null|/dev/null|nul)(?![\w.:\\/-])', re.IGNORECASE)


def _escreve(comando):
    """O casamento de ESCRITA no comando, sem as redirecoes que nao gravam arquivo."""
    return ESCRITA.search(REDIRECAO_SEM_ARQUIVO.sub(' ', comando))


# ------------------------------------------------------------------ escopo do gancho (revisao de 30/11/2026)
# A categoria de cada saida que nega. As globais valem em qualquer pasta; as territoriais negam so com evidencia de
# territorio (_Territorio). A segunda passada de decidir_com_motivo pesa so as globais (_SO_AS_GLOBAIS ligado); na
# primeira, e em toda chamada direta das funcoes de decisao, _territorial() e True e cada condicao fica como estava.
# Cada saida territorial leva "and _territorial()" (ou "_territorial() and") e um comentario curto com o motivo; as
# globais levam so o comentario
_SO_AS_GLOBAIS = [False]


def _territorial():
    """True quando as saidas territoriais contam: sempre, menos na passada que so pesa as globais."""
    return not _SO_AS_GLOBAIS[0]


# os nomes proprios dos arquivos do DA, que so o Vapt usa: saida global. O aval do Chromium fica na pasta de dados do
# plugin, fora de qualquer job, e os outros sao atos do DA pelo nome (um projeto qualquer nao tem esses arquivos). O
# estado.json (decisao do Duda de 30/11/2026), as pastas de nome comum (briefing/, derivacao/, entrega/, render/<f>/,
# parametros/entrega.json) ficam territoriais
NOMES_PROPRIOS_DO_DA = re.compile(r'aval-chromium-janela\.json|linkados-confirmados\.json|specs[\\/]confirmacoes\.json|'
                                  r'manifesto-licenca\.json|relatorio-entrega\.json|texto-como-imagem\.json|'
                                  r'formatos-digitados\.json', re.IGNORECASE)


# ------------------------------------------------------------------ leitura do job (M7c, P1; arquitetura 7.4 e 7.6)
# as mesmas de vapt.arquivos.EXTENSOES_FONTE (teste de igualdade): o gancho roda so com a biblioteca padrao. Desde
# 30/11/2026, a extensao negada e saida territorial: numa pasta sem evidencia de territorio, fonte e PSD sao arquivos
# comuns
EXTENSOES_FONTE =('.ttf', '.otf', '.woff', '.woff2', '.ttc', '.otc', '.dfont', '.pfb', '.pfm', '.afm', '.eot',
                   '.pfa', '.fon', '.fnt', '.bdf', '.pcf', '.suit', '.lwfn', '.t42')
EXTENSOES_NEGADAS = ('.psd', '.psb') + EXTENSOES_FONTE
EXTENSAO_NEGADA = re.compile(r'\.(?:%s)(?![\w-])' % '|'.join(re.escape(e[1:]) for e in EXTENSOES_NEGADAS),
                             re.IGNORECASE)
ESTADO_DO_JOB = 'estado.json'
# dentro de um job, o Claude le so isto (relativo a pasta do job)
PERMITIDOS_NO_JOB = ('sugestoes/pacote-modelo.json', 'sugestoes/pacote-specs.json', 'sugestoes/sugestoes.json',
                     'sugestoes/mapeamento-specs.json')
PASTA_PERMITIDA_NO_JOB = 'sugestoes/miniaturas'
RAIZ_DE_BUSCA_NO_JOB = 'sugestoes'
# ferramentas que sobem arquivo local para fora ou agem sem o DA: mcp__* (navegador e uso do computador inclusive),
# Artifact e SendUserFile. A entrada inteira e conferida como texto (desde 30/11/2026, saida territorial)
FERRAMENTAS_QUE_SOBEM = ('Artifact', 'SendUserFile',
                         # 0.20.2 (nº224): o banco e os comentarios do artifact (file_path sobe o arquivo; out_dir grava)
                         # e o DesignSync (localPath e localDir sobem o arquivo ou a pasta)
                         'ArtifactData', 'ArtifactComments', 'DesignSync')
PREFIXO_MCP = 'mcp__'
TEXTO_QUE_SOBE = re.compile(r'(?:^|[/\s"\'=:,(\[{])(?:entrada|laudo|render|entrega|briefing)/', re.IGNORECASE)
# comandos de leitura pela Bash e pela PowerShell, na posicao de comando (inicio, depois de |, ;, &, (, $( ou xargs)
VERBO_DE_LEITURA = re.compile(
    r'(?:^|[|;&({\n]|\$\(|\bxargs\s)\s*(?:&\s*)?(?:sudo\s+)?(?:[\w.:-]*[/\\])?'
    r'(?:cat|type|gc|get-content|head|tail|more|less|cp|copy|copy-item|cpi|select-string|sls|findstr|grep|egrep|'
    r'fgrep|rg|sed|awk|nl|xxd|od|strings|base64|import-csv)(?:\.exe)?(?![\w-])', re.IGNORECASE)
LEITURA_POR_CODIGO = re.compile(r'\bpy(?:thon[\d.]*)?(?:\.exe)?["\']?\s+(?:-[A-Za-z]+\s+)*-c\b|\bopen\s*\(|'
                                r'read_text|read_bytes', re.IGNORECASE)
BUSCA_RECURSIVA = re.compile(r'\b[ef]?grep\b[^|;&\n]*\s-(?:[A-Za-z]*[rR][A-Za-z]*|-recursive)\b|'
                             r'(?:^|[|;&(\s])rg(?:\.exe)?(?![\w-])|\bfindstr\b[^|;&\n]*\s/s\b|-Recurse\b|'
                             r'\b(?:cp|copy-item|cpi)\b[^|;&\n]*\s-(?:[A-Za-z]*[rR][A-Za-z]*)\b|'
                             # 0.20.2 (nº224): a busca recursiva escondida. O -Depth e os prefixos de -Recurse nos
                             # cmdlets do PowerShell (sempre), dir /s do cmd, find e tree na posicao de comando
                             r'(?<![\w-])(?:get-childitem|gci|copy-item|cpi|get-item|gi|remove-item|ri|move-item|mi)'
                             r'\b[^|;&\n]*\s-(?:r(?:e(?:c(?:u(?:r(?:se?)?)?)?)?)?|de(?:p(?:th?)?)?)(?![\w-])|'
                             r'(?<![\w-])dir\b[^|;&\n]*\s/s\b|'
                             # 0.20.2 (nº224): find e tree em qualquer posicao de verbo (tambem depois de cmd /c, bash
                             # -c e powershell -Command); o -s do Get-ChildItem (apelido de -Recurse)
                             r'(?:^|[|;&({\n]|\$\(|\bxargs\s|(?<![\w-])(?:[/-][ck]|-command)\s+["\']?)\s*(?:&\s*)?'
                             r'(?:[\w.:-]*[/\\])?(?:find|tree)(?:\.exe|\.com)?(?![\w.-])|'
                             r'(?<![\w-])(?:get-childitem|gci)\b[^|;&\n]*\s-s(?![\w-])|'
                             # 0.20.2 (nº224): os leitores que descem sozinhos ou com opcao propria: git grep, diff -r,
                             # forfiles /s, du -a e where /r
                             r'(?<![\w.-])git(?:\.exe)?(?:\s+(?:-[Cc]\s+\S+|--?[\w-]+(?:=\S+)?))*\s+grep(?![\w.-])|'
                             r'(?<![\w.-])diff(?:\.exe)?\b[^|;&\n]*\s(?:(?-i:-[A-Za-z]*r[A-Za-z]*)|--rec\w*)(?![\w-])|'
                             r'(?<![\w.-])forfiles(?:\.exe)?\b[^|;&\n]*\s/s\b|'
                             r'(?<![\w.-])du(?:\.exe)?\b[^|;&\n]*\s(?:(?-i:-[A-Za-z]*a[A-Za-z]*)|--all)(?![\w-])|'
                             r'(?<![\w.-])where(?:\.exe)?\b[^|;&\n]*\s/r\b', re.IGNORECASE)
# 0.20.2 (nº224): ls -R e --recursive (o R maiusculo; ls -r do Bash so inverte a ordem), com os prefixos que o GNU ls
# aceita a partir de --rec, e, no PowerShell, os prefixos de -Recurse, o -Depth e o -s nos apelidos comuns (ls, dir,
# cp, rm, mv; o -s so em ls e dir, apelidos do Get-ChildItem)
BUSCA_RECURSIVA_DO_LS = re.compile(r'(?<![\w-])(?:ls|dir)\b[^|;&\n]*\s(?:-[A-Za-z1]*R[A-Za-z1]*|'
                                   r'--rec(?:u(?:r(?:s(?:i(?:ve?)?)?)?)?)?)(?![\w-])')
BUSCA_RECURSIVA_DO_POWERSHELL = re.compile(
    r'(?<![\w-])(?:ls|dir|cp|copy|rm|del|erase|rd|rmdir|mv|move)\b[^|;&\n]*'
    r'\s-(?:r(?:e(?:c(?:u(?:r(?:se?)?)?)?)?)?|de(?:p(?:th?)?)?)(?![\w-])|'
    r'(?<![\w-])(?:ls|dir)\b[^|;&\n]*\s-s(?![\w-])', re.IGNORECASE)
CONTEXTO_DO_POWERSHELL = re.compile(r'(?<![\w-])(?:powershell|pwsh)(?:\.exe)?(?![\w-])', re.IGNORECASE)
# 0.20.2 (nº224): o hifen Unicode (U+2013, U+2014, U+2015), que o PowerShell le como '-'
HIFEN_UNICODE = re.compile('[–—―]')
# 0.20.2 (nº224): a busca recursiva em codigo (python -c, corpo para python, PowerShell): os.walk, rglob, glob com
# recursive=True ou '**', AllDirectories e Enumerate*/Get* com SearchOption. Conta como busca na pasta citada
BUSCA_RECURSIVA_NO_CODIGO = re.compile(
    r'\bos\s*\.\s*f?walk\s*\(|\.\s*(?:walk|rglob)\s*\(|\brglob\s*\(|\brecursive\s*=\s*True\b|'
    r'\bi?glob\s*\(\s*[rRbBuUfF]{0,2}[\'"][^\'"\n]*\*\*|AllDirectories|'
    r'\b(?:Enumerate|Get)(?:Files|Directories|FileSystemEntries)\s*\([^)\n]*SearchOption', re.IGNORECASE)


def _sem_hifen_unicode(texto):
    """0.20.2 (nº224): o texto com o hifen Unicode trocado por '-', como o PowerShell le a opcao."""
    return HIFEN_UNICODE.sub('-', texto)


def _busca_recursiva(texto, powershell=False, codigo=True):
    """0.20.2 (nº224): o casamento da busca recursiva no texto, no sentido largo. codigo=False deixa de fora a busca
    recursiva em codigo (BUSCA_RECURSIVA_NO_CODIGO), que conta so na pasta citada."""
    texto = _sem_hifen_unicode(texto)
    if BUSCA_RECURSIVA.search(texto) or BUSCA_RECURSIVA_DO_LS.search(texto):
        return True
    if codigo and BUSCA_RECURSIVA_NO_CODIGO.search(texto):
        return True
    return bool((powershell or CONTEXTO_DO_POWERSHELL.search(texto)) and BUSCA_RECURSIVA_DO_POWERSHELL.search(texto))


# revisao do P1: o que leva uma pasta inteira (copia em arvore, pacote, envio de pasta, find com -exec, xargs). Com a
# busca recursiva, a pasta citada que contem um job e negada
COPIA_EM_ARVORE = re.compile(r'(?<![\w-])(?:tar|zip|7z|7za|robocopy|xcopy|rsync|scp|rclone|gsutil|compress-archive)'
                             r'(?:\.exe)?(?![\w-])|\bfind\b[^|;&\n]*\s-(?:exec|execdir|ok)\b|\bxargs\b', re.IGNORECASE)
# revisao do P1: comandos que sobem arquivo para fora. Contam como leitura: o caminho citado e conferido mesmo que ainda
# nao exista
VERBO_DE_ENVIO = re.compile(r'(?<![\w-])(?:curl|wget|scp|sftp|ftp|rsync|rclone|gsutil|nc|ncat|bitsadmin|certutil|'
                            r'invoke-webrequest|iwr|invoke-restmethod|irm|start-bitstransfer)(?:\.exe)?(?![\w-])',
                            re.IGNORECASE)
# revisao do P1: qualquer comando do motor (python -m vapt ...), sozinho, passa pela regra do job: e o motor que
# decide o que sai do job (7.6). O interpretador tem nome de python ou e o do interpretador.json
# leva 4: aceita as opcoes do interpretador sem argumento antes de -m (a forma das skills e "PY" -I -B -m vapt)
OPCOES_DO_INTERPRETADOR = r'(?:\s+-[IBEsSuOPq]+)*'
MOTOR_GERAL = re.compile(r'^\s*(?:&\s*)?(?P<py>"[^"]+"|\'[^\']+\'|[^\s"\']+)' + OPCOES_DO_INTERPRETADOR +
                         r'\s+-m\s+vapt(?=\s|$)', re.IGNORECASE)
NOME_DE_PYTHON = re.compile(r'(?:pythonw?[\d.]*|py)(?:\.exe)?', re.IGNORECASE)
# os comandos do motor que recebem PSD ou fonte no argumento: o motor le o arquivo no processo filho isolado (7.6)
COMANDO_DO_MOTOR = re.compile(r'^\s*(?:&\s*)?(?P<py>"[^"]+"|\'[^\']+\'|[^\s"\']+)' + OPCOES_DO_INTERPRETADOR +
                              r'\s+-m\s+vapt'
                              r'(?:\s+--?[\w-]+(?:[ =](?!job\b)[^\s|;&<>]+)?)*\s+job\s+'
                              r'(?:criar|trocar-entrada|remover-entrada)(?=\s|$)', re.IGNORECASE)
NOME_INTERPRETADOR = 'interpretador.json'
# a busca de cima para baixo por um job: limitada, para o gancho responder rapido. 0.20.2 (nº224): o corte de
# profundidade sobe de 4 para 64 (o job mais fundo passava: grep -r x ../.., Grep e Glob ** numa pasta acima). A busca e
# em largura e o teto de entradas fica, entao o custo nao sobe e o que se achava ate o nivel 4 se acha igual
BUSCA_PROFUNDIDADE = 64  # numero-neutro: so evita laco sem fim
# 0.20.2 (nº224): a profundidade de antes, so para a duvida do curinga que nao desce ([^x], colchete sem nome achado)
PROFUNDIDADE_DA_DUVIDA_DO_CURINGA = 4
BUSCA_LIMITE = 4000
# as pastas ocultas entram (revisao do P1: um job em .cache/ escapava do grep -r); a busca e em largura, o raso primeiro
PASTAS_PULADAS = ('node_modules', '__pycache__', 'site-packages', '.git')
# caminhos conferidos por entrada de ferramenta que sobe arquivo (texto longo nao trava o gancho)
LIMITE_DE_CANDIDATOS = 500


# ------------------------------------------------------------------ escritos do motor em sugestoes/ (M7c, S3)
# o que so o motor grava em sugestoes/: os dois pacotes, a pasta das miniaturas e as sugestoes conferidas. O Claude
# escreve so sugestoes.json e mapeamento-specs.json
NOMES_DO_MOTOR_EM_SUGESTOES = ('pacote-modelo.json', 'pacote-specs.json', 'sugestoes-validadas.json')
PASTA_DE_SUGESTOES = 'sugestoes'
PASTA_DE_MINIATURAS = 'miniaturas'
# verbos do terminal: o destino e o ultimo argumento (ou o de -t, -Destination), ou todo argumento e gravado
VERBOS_DESTINO_NO_FIM = ('cp', 'copy', 'mv', 'move', 'copy-item', 'cpi', 'move-item', 'mi', 'rename-item', 'rni', 'ren',
                         'rename', 'robocopy', 'xcopy', 'install', 'rsync', 'scp', 'ditto')
# revisao do S3: fsutil (fsutil hardlink create) e link entram; a ligacao fisica a um escrito do motor deixa o Claude
# gravar nele por outro nome
VERBOS_QUE_GRAVAM = ('tee', 'tee-object', 'set-content', 'sc', 'out-file', 'add-content', 'ac', 'new-item', 'ni',
                     'touch', 'mkdir', 'md', 'truncate', 'clear-content', 'clc', 'ln', 'mklink', 'dd', 'export-csv',
                     'link', 'fsutil')
VERBOS_DE_PASTA = ('cd', 'chdir', 'pushd', 'set-location', 'sl')
VERBOS_QUE_DESFAZEM_PASTA = ('popd', 'pop-location')
OPCOES_DE_DESTINO = ('-t', '--target-directory', '-destination', '-dest', '-newname')
# revisao do S3: a copia que liga em vez de copiar (cp -l, cp -s, cp -al, --link, --symbolic-link) confere todo argumento
OPCAO_DE_LIGACAO = re.compile(r'^(?:-[a-zA-Z]*[ls][a-zA-Z]*|--link|--symbolic-link)$')
VERBOS_QUE_LIGAM_COM_OPCAO = ('cp',)
# revisao do S3: o comando dentro de outro (bash -c, cmd /c, powershell -Command, Start-Process, xargs) e conferido de
# novo, na mesma pasta. O que vem depois da opcao do embrulho e o comando; sem ela, os argumentos sem as opcoes
VERBOS_QUE_EMBRULHAM = ('bash', 'sh', 'zsh', 'dash', 'ksh', 'fish', 'busybox', 'cmd', 'powershell', 'pwsh', 'wsl',
                        'start', 'call', 'xargs', 'start-process', 'saps', 'invoke-expression', 'iex', 'nice',
                        'nohup', 'runas', 'parallel')
OPCOES_DO_EMBRULHO = ('-c', '/c', '/k', '/r', '-command', '-commandwithargs')
PROFUNDIDADE_DO_EMBRULHO = 4  # numero-neutro: so limita a conferencia de comando dentro de comando
# revisao do S3: a palavra do shell cola os pedacos entre aspas ao resto (sugestoes-"validadas".json e uma palavra so)
PALAVRA_DO_SHELL = re.compile(r'(?:"[^"]*"|\'[^\']*\'|[^\s"\'])+')
REDIRECAO = re.compile(r'(?:^|[^<>\d])\d?\*?>>?\|?\s*((?:"[^"]*"|\'[^\']*\'|[^\s|;&<>"\'])+)')
SO_A_REDIRECAO = re.compile(r'\d?\*?>>?\|?\s*(?:"[^"]*"|\'[^\']*\'|[^\s|;&<>"\'])+')
SEPARADOR_DE_COMANDO = re.compile(r'\|\|?|&&|;|\n|(?<![>\d])&(?!\d)')
# revisao do S3: o nome que o shell monta na hora (variavel, substituicao de comando, curinga); na pasta do cd, chaves
NOME_MONTADO = re.compile(r'[$%`*?\[]')
PASTA_MONTADA = re.compile(r'[$%`*?\[{]')
# revisao de 25/11/2026: no codigo que grava, so a expansao do shell (variavel, substituicao, %VAR% do cmd) deixa o nome
# incerto em qualquer pasta; o curinga (* ? [) do codigo conta quando pode alcancar um escrito do motor. Desde
# 30/11/2026, o nome incerto e saida territorial (so nega com evidencia de territorio); o curinga que alcanca um escrito
# do motor e global
NOME_MONTADO_PELO_SHELL = re.compile(r'[$`]|%\w+%')
CURINGA = re.compile(r'[*?\[]')
SO_CURINGA = re.compile(r'[*?]+')
MUDA_DE_PASTA = re.compile(r'chdir|Set-Location|Push-Location|(?<![\w-])(?:cd|pushd|sl)(?![\w-])', re.IGNORECASE)
# a variavel atribuida no comeco do comando: Bash (NOME=valor, export NOME=valor) e PowerShell ($NOME = "valor"), com
# valor literal (sem $, crase nem barra invertida), seguida de ;, && ou quebra de linha
ATRIBUICAO_NO_COMECO = re.compile(
    r'\s*(?:(?:export|declare|local|readonly)\s+)?(?P<b>[A-Za-z_]\w*)='
    r'(?P<vb>"[^"$`\\\n]*"|\'[^\'\n]*\'|[^\s;&|$`"\'\\<>()]+)'
    r'|\s*\$(?P<p>[A-Za-z_]\w*)\s*=\s*(?P<vp>"[^"$`\n]*"|\'[^\'\n]*\')')
FIM_DA_ATRIBUICAO = re.compile(r'[ \t]*(?:;|&&|\n)')
USO_DE_VARIAVEL = re.compile(r'\$\{([A-Za-z_]\w*)\}|\$([A-Za-z_]\w*)')
LIMITE_DAS_CHAVES = 64  # numero-neutro: so limita a expansao de chaves que o gancho confere
# codigo que grava arquivo (Python, PowerShell, Node): nega com um caminho protegido em qualquer ponto do comando
CODIGO_QUE_GRAVA = re.compile(r'write_text|write_bytes|WriteAll\w*|AppendAll\w*|'
                              r'\bFile\s*\]?\s*::\s*(?:Create|Open\w*|Copy|Move|Replace)|'
                              r'\bos\s*\.\s*(?:replace|rename|renames|link|symlink|makedirs|mkdir|open)\b|shutil\s*\.|'
                              # 0.20.2 (nº224): truncar e apagar tambem gravam (os.truncate, f.truncate(), os.remove)
                              r'\bos\s*\.\s*(?:f?truncate|remove|unlink|rmdir|removedirs)\b|\.\s*truncate\s*\(|'
                              r'\.\s*(?:touch|mkdir|hardlink_to|symlink_to)\s*\(|\)\s*\.\s*(?:rename|replace)\s*\(|'
                              r'open\s*\([^)]*[\'"][rbt]*[wax][rbt+]*[\'"]|'
                              r'\b(?:writeFile|appendFile|copyFile|writeFileSync|appendFileSync|copyFileSync)\b|'
                              r'\bgravar\w*\s*\(|'
                              # 0.20.2 (nº224): o .open() com modo em variavel, o que salva imagem e dados, o download,
                              # a extracao, a copia do shutil importada por nome e o arquivo aberto para escrita no
                              # PowerShell e no Node. O open() de leitura fica de fora (_open_que_grava)
                              r'\.\s*open\s*\([^)]*\bmode\s*=\s*(?![rRbBuU]{0,2}[\'"][rbt]+[\'"])|'
                              r'\.\s*save(?:fig|z|z_compressed|txt)?\s*\(|\.\s*to_(?:csv|json|excel|parquet|pickle)\s*\(|'
                              r'\burlretrieve\b|\.\s*extract(?:all)?\s*\(|'
                              r'\b(?:copyfile|copy2|copytree|copyfileobj)\s*\(|'
                              r'(?:New-Object\s+(?:-TypeName\s+)?|\[)(?:System\s*\.\s*)?IO\s*\.\s*'
                              r'(?:StreamWriter|FileStream|BinaryWriter|FileInfo)\b|createWriteStream',
                              re.IGNORECASE)
# 0.20.2 (nº224): o open() (e io.open, codecs.open) que nao e so de leitura grava: modo que nao e literal de leitura,
# modo em variavel, ou primeiro argumento que a leitura nao reconhece. O de leitura (OPEN_DE_LEITURA) segue lido
OPEN_QUE_PODE_GRAVAR = re.compile(r'(?<![\w.])open\s*\(|\b(?:io|codecs)\s*\.\s*open\s*\(')


def _open_que_grava(texto):
    """0.20.2 (nº224): True quando algum open() do texto nao e so de leitura (ARGUMENTOS_DE_LEITURA)."""
    for m in OPEN_QUE_PODE_GRAVAR.finditer(texto):
        if not ARGUMENTOS_DE_LEITURA.match(texto, m.end()):
            return True
    return False


def _codigo_que_grava(texto):
    """0.20.2 (nº224): CODIGO_QUE_GRAVA ou o open() que nao e so de leitura."""
    return bool(CODIGO_QUE_GRAVA.search(texto)) or _open_que_grava(texto)
# o codigo do motor que grava esses arquivos (os modulos e as funcoes que gravam): o Claude roda so a linha de comando
# (sugestao pacote, sugestao importar)
CODIGO_DE_SUGESTOES = re.compile(
    r'vapt[\s\'")\]]*\.\s*sugestao\s*\.\s*(?:importar|pacote|miniaturas|specs)(?![\w-])|'
    r'from\s+vapt\s*\.\s*sugestao\s+import\s+[^\n;]*\b(?:importar|pacote|miniaturas|specs)\b|'
    r'(?:fromlist|getattr|import_module|__import__|find_spec|run_module|sys\s*\.\s*modules)[^\n;]*?'
    r'[\'"]\.?sugestao\.(?:importar|pacote|miniaturas|specs)[\'"]|'
    r'\b(?:gravar_pacote|refazer_pacotes?|gravar_miniaturas|gravar_validadas|apagar_escritos_do_claude)\b',
    re.IGNORECASE)
# revisao do S3: o nome do modulo ou da funcao montado em pedacos ('vapt.sug' + 'estao', '_'.join([...])). Com
# importacao dinamica no comando, o texto e conferido em minusculas, so com letras e algarismos
IMPORTACAO_DINAMICA = re.compile(r'import_module|__import__|importlib|runpy|run_module|run_path|find_spec|spec_from|'
                                 r'SourceFileLoader|pkgutil|zipimport|sys\s*\.\s*modules|getattr|__dict__|'
                                 r'\b(?:exec|eval|compile|globals|vars)\s*\(', re.IGNORECASE)
CODIGO_DE_SUGESTOES_ACHATADO = re.compile(r'sugestao(?:importar|pacote|miniaturas|specs)|gravarpacote|'
                                          r'refazerpacotes?|gravarminiaturas|gravarvalidadas|apagarescritosdoclaude')
# a linha de comando do motor e o pytest nao rodam codigo escrito no comando: saem do texto antes da conferencia
CHAMADA_DO_MOTOR_OU_DO_TESTE = re.compile(r'-m\s+(?:vapt|pytest)\b[^\n|;&]*', re.IGNORECASE)
# revisao do S3: comando so de busca e leitura nao roda codigo; o nome da funcao nele e busca no fonte
VERBOS_SO_DE_LEITURA = ('grep', 'egrep', 'fgrep', 'rg', 'ag', 'ack', 'findstr', 'select-string', 'sls', 'git', 'cat',
                        'type', 'get-content', 'gc', 'head', 'tail', 'less', 'more', 'ls', 'dir', 'get-childitem',
                        'gci', 'wc', 'sort', 'uniq', 'diff', 'fc', 'pwd', 'which', 'where', 'get-command', 'gcm')


def _partes_do_caminho(caminho):
    """Os segmentos do caminho em minusculas, sem o ponto e o espaco do fim (o Windows os tira) e sem o fluxo
    alternativo do NTFS (nome:fluxo)."""
    partes = [p for p in re.split(r'[\\/]', caminho) if p]
    saida = []
    for i, p in enumerate(partes):
        if i > 0 or not re.match(r'^[A-Za-z]:$', p):
            p = p.split(':')[0]
        saida.append(p.rstrip(' .').lower())
    return saida


def _escrito_do_motor(caminho):
    """True se o caminho absoluto e um arquivo que so o motor grava em sugestoes/ (ou a pasta das miniaturas)."""
    partes = _partes_do_caminho(caminho)
    for i in range(len(partes) - 1):
        if partes[i] != PASTA_DE_SUGESTOES:
            continue
        if partes[i + 1] == PASTA_DE_MINIATURAS:
            return True
        if partes[i + 1] in NOMES_DO_MOTOR_EM_SUGESTOES and i + 1 == len(partes) - 1:
            return True
    return False


def _desaspar(palavra):
    """A palavra como o shell a entrega: sem as aspas (inclusive as do meio) e sem o escape do PowerShell (`)."""
    pedacos = [next(g for g in m.groups() if g is not None)
               for m in re.finditer(r'"([^"]*)"|\'([^\']*)\'|([^"\']+)', palavra)]
    return re.sub(r'`(.)', r'\1', ''.join(pedacos))


def _chaves(palavra):
    """As palavras que a expansao de chaves da Bash produz ({a,b}), ate LIMITE_DAS_CHAVES."""
    m = re.search(r'\{([^{}]*,[^{}]*)\}', palavra)
    if not m:
        return [palavra]
    saida = []
    for parte in m.group(1).split(','):
        for e in _chaves(palavra[:m.start()] + parte + palavra[m.end():]):
            saida.append(e)
            if len(saida) >= LIMITE_DAS_CHAVES:
                return saida
    return saida


def _partir(comando):
    """Os comandos encadeados (|, ||, &&, ;, &, quebra de linha), sem partir o que esta entre aspas, e os separadores
    entre eles (0.20.2, nº224: o | sozinho liga os pedacos de um pipe)."""
    partes, seps, atual, aspa, i = [], [], [], None, 0
    while i < len(comando):
        ch = comando[i]
        if aspa:
            aspa = None if ch == aspa else aspa
        elif ch in '"\'':
            aspa = ch
        else:
            m = SEPARADOR_DE_COMANDO.match(comando, i)
            if m and m.end() > i:
                partes.append(''.join(atual))
                seps.append(m.group(0))
                atual = []
                i = m.end()
                continue
        atual.append(ch)
        i += 1
    partes.append(''.join(atual))
    return partes, seps


def _segmentos(comando):
    """Os comandos encadeados (|, ||, &&, ;, &, quebra de linha), sem partir o que esta entre aspas."""
    return _partir(comando)[0]


def _cita_escrito_do_motor(comando):
    """True se o comando cita, de qualquer jeito, um dos arquivos do motor ou a pasta das miniaturas."""
    for t in (re.sub('[\'"^`]', '', comando), re.sub('[\'"^`\\\\]', '', comando)):
        t = t.lower().replace('\\', '/')
        if any(n in t for n in NOMES_DO_MOTOR_EM_SUGESTOES) or 'sugestoes/miniaturas' in t:
            return True
    return False


def _pasta_e_de_sugestoes(pasta):
    return any(PASTA_DE_SUGESTOES in _partes_do_caminho(p) for p in (pasta, _real(pasta)))


def _variaveis_literais(comando):
    """{nome: valor} das variaveis atribuidas uma vez so, com valor literal, no comeco do comando. A variavel que volta
    a aparecer no resto do comando sem ser uso ($NOME, ${NOME}), como nova atribuicao, read, for, -v ou Set-Variable,
    fica de fora (incerta). O nome e conferido sem caixa: o PowerShell nao distingue."""
    vistas, pos = {}, 0
    while True:
        m = ATRIBUICAO_NO_COMECO.match(comando, pos)
        fim = FIM_DA_ATRIBUICAO.match(comando, m.end()) if m else None
        if not fim:
            break
        nome = (m.group('b') or m.group('p')).lower()
        valor = m.group('vb') if m.group('b') else m.group('vp')
        if valor[:1] in ('"', "'"):
            valor = valor[1:-1]
        vistas[nome] = None if nome in vistas else valor
        pos = fim.end()
    resto = comando[pos:]
    saida = {}
    for nome, valor in vistas.items():
        if valor is None or NOME_MONTADO_PELO_SHELL.search(valor):
            continue
        n = re.escape(nome)
        if re.search(r'(?<![\w$])(?<!\$\{)' + n + r'(?![\w])', resto, re.IGNORECASE):
            continue
        if re.search(r'\$\{?' + n + r'\}?\s*(?:[-+*/%]?=(?!=)|\+\+|--)', resto, re.IGNORECASE):
            continue
        saida[nome] = valor
    return saida


def _expandir_variaveis(palavra, variaveis):
    """A palavra com as variaveis resolvidas trocadas pelo valor; as outras ficam como estao (e seguem incertas)."""
    if not variaveis or '$' not in palavra:
        return palavra
    return USO_DE_VARIAVEL.sub(
        lambda m: variaveis.get((m.group(1) or m.group(2)).lower(), m.group(0)), palavra)


def _curinga_alcanca_o_motor(caminho, muda_de_pasta):
    """True se algum segmento com curinga pode casar com um escrito do motor (pacote-m*.json, miniatura?). O segmento
    so de curinga (*, ?) conta quando o comando muda de pasta; sem isso, ele cai no cwd e a conferencia do curinga em
    _protegido ja o expande."""
    alvos = NOMES_DO_MOTOR_EM_SUGESTOES + (PASTA_DE_MINIATURAS,)
    for parte in _partes_do_caminho(caminho):
        if not CURINGA.search(parte):
            continue
        if SO_CURINGA.fullmatch(parte) and not muda_de_pasta:
            continue
        if any(fnmatch.fnmatchcase(a, parte) for a in alvos):
            return True
    return False


def _protegido(caminho, cwd, pelo_nome=False, cita=False, codigo=False, muda_de_pasta=False):
    """True se a palavra do shell, como destino de escrita, cai num escrito do motor em sugestoes/: pelo nome pedido,
    pelo alvo real (ligacao simbolica de nome inocente) e pelo curinga que se expande para ele.

    Revisao do S3: a palavra chega crua; as chaves se expandem, as aspas do meio e o escape do PowerShell saem, e o
    escape da Bash (\\) e tirado numa segunda leitura. O nome montado na hora (variavel, substituicao de comando,
    curinga) conta quando a parte fixa dele cai numa pasta sugestoes, quando o comando cita um dos arquivos do motor
    (cita) ou quando a pasta e incerta (pelo_nome). pelo_nome: o nome sozinho de um dos arquivos do motor conta em
    qualquer pasta (cd que o gancho nao acompanha, codigo que muda de pasta).

    Revisao de 25/11/2026: codigo=True (palavra do comando com codigo que grava): o nome com curinga e sem expansao do
    shell conta so quando o curinga pode alcancar um escrito do motor, quando o comando cita um deles ou quando a pasta
    e a sugestoes; o nome com variavel, substituicao ou %VAR% segue contando em qualquer pasta."""
    bruto = caminho.strip()
    if not bruto:
        return False
    for expandido in _chaves(bruto):
        limpo = _desaspar(expandido).strip()
        if not limpo or limpo.startswith('-') or re.match(r'^/[A-Za-z?]{1,2}(?::.*)?$', limpo):
            continue
        montado = bool(NOME_MONTADO.search(expandido))
        so_do_codigo = codigo and montado and not NOME_MONTADO_PELO_SHELL.search(expandido)
        for c in {limpo, limpo.replace('\\', '')} if '\\' in limpo else {limpo}:
            if pelo_nome:
                partes = _partes_do_caminho(c)
                # global: o nome de um escrito do motor, citado
                if partes and partes[-1] in NOMES_DO_MOTOR_EM_SUGESTOES:
                    return True
            try:
                alvo = _absoluto(c, cwd)
            except (OSError, ValueError):
                continue
            # global: o caminho cita sugestoes/<escrito do motor> ou sugestoes/miniaturas (ou a ligacao cai nele)
            if _escrito_do_motor(alvo) or _escrito_do_motor(_real(alvo)):
                return True
            if montado:
                fixo = NOME_MONTADO.split(c)[0]
                corte = max(fixo.rfind('/'), fixo.rfind('\\'))
                try:
                    pasta = _absoluto(fixo[:corte + 1] if corte >= 0 else '.', cwd)
                except (OSError, ValueError):
                    # territorial: a pasta fixa do nome montado nao se resolve (duvida)
                    if _territorial():
                        return True
                    continue
                if so_do_codigo:
                    # global: o comando cita um escrito do motor, ou o curinga pode alcanca-lo; territorial: a pasta
                    # sugestoes de nome comum
                    if cita or _curinga_alcanca_o_motor(c, muda_de_pasta) or \
                            (_pasta_e_de_sugestoes(pasta) and _territorial()):
                        return True
                # global: o comando cita um escrito do motor, ou, com a pasta incerta, o curinga pode alcanca-lo
                # (quarta rodada: equivale a citar o nome); territorial: o resto do nome incerto (variavel, cd que o
                # gancho nao acompanha) e a pasta sugestoes de nome comum
                elif cita or (pelo_nome and (_territorial() or _curinga_alcanca_o_motor(c, True))) or \
                        (_pasta_e_de_sugestoes(pasta) and _territorial()):
                    return True
            # global: o curinga que, pelo que existe, se expande para um escrito do motor
            if _sem_curinga(alvo) != alvo:
                vistos = 0
                try:
                    for achado in glob.iglob(alvo):
                        vistos += 1
                        if vistos > LIMITE_DO_CURINGA:
                            return False
                        if _escrito_do_motor(achado) or _escrito_do_motor(_real(achado)):
                            return True
                        # territorial: 0.20.2 (nº224), no codigo que grava, o curinga que cai em sugestoes/ de um job
                        # (glob('testes/*/sugestoes')). O Claude escreve sugestoes.json so pela Write
                        if codigo and _territorial() and _sugestoes_de_job(achado):
                            return True
                except (OSError, ValueError, re.error):
                    return False
    return False


def decidir_escrito_do_motor_por_arquivo(caminho, cwd):
    """'deny' quando uma ferramenta de arquivo grava o que so o motor grava em sugestoes/ (M7c, S3)."""
    if not caminho.strip():
        return None
    alvo = _absoluto(caminho, cwd)
    # global: o caminho cita sugestoes/<escrito do motor> ou sugestoes/miniaturas (ou a ligacao cai nele)
    return 'deny' if _escrito_do_motor(alvo) or _escrito_do_motor(_real(alvo)) else None


def _palavras(segmento):
    """As palavras do segmento como o shell as entrega (sem aspas)."""
    return [_desaspar(p) for p in PALAVRA_DO_SHELL.findall(segmento)]


# 0.20.2 (nº224): as palavras do shell antes do verbo (then, do, else, elif, if, while, until, {, }, !, '(')
PALAVRAS_ANTES_DO_VERBO = ('', 'sudo', 'env', 'command', 'builtin', 'exec', 'time', 'nohup', 'then', 'do', 'else',
                           'elif', 'if', 'while', 'until', '{', '}', '!')
ATRIBUICAO_NA_FRENTE = re.compile(r'[A-Za-z_]\w*=')


def _verbo(palavras):
    """(indice, verbo em minusculas sem pasta e sem .exe) do comando do segmento. 0.20.2 (nº224): pula as palavras do
    shell (PALAVRAS_ANTES_DO_VERBO) e as atribuicoes NOME=valor na frente do comando."""
    for i, p in enumerate(palavras):
        nome = re.split(r'[\\/]', p.strip('&('))[-1].lower()
        if nome in PALAVRAS_ANTES_DO_VERBO or ATRIBUICAO_NA_FRENTE.match(p):
            continue
        return i, re.sub(r'\.exe$', '', nome)
    return None, ''


def _opcao(p):
    return p.startswith('-') or bool(re.match(r'^/[A-Za-z?]{1,2}(?::.*)?$', p))


def _comando_embrulhado(args):
    """O comando que vai dentro do embrulho: o que vem depois de -c, /c ou -Command; sem a opcao, os argumentos sem as
    opcoes (Start-Process cmd -ArgumentList '/c ...', xargs -I{} cp ...)."""
    for k, a in enumerate(args):
        if a.lower() in OPCOES_DO_EMBRULHO:
            return ' '.join(args[k + 1:])
    return ' '.join(a for a in args if not a.startswith('-'))


def _roda_codigo(comando):
    """True se algum comando encadeado nao e so de busca ou leitura (grep, rg, git, cat, Select-String)."""
    for segmento in _segmentos(comando):
        i, verbo = _verbo(_palavras(segmento))
        if i is not None and verbo not in VERBOS_SO_DE_LEITURA:
            return True
    return False


def _codigo_do_motor_que_grava(comando):
    """True quando o comando roda o codigo do motor que grava em sugestoes/: o modulo ou a funcao pelo nome, ou montado
    em pedacos junto com importacao dinamica (revisao do S3). A linha de comando do motor e o pytest saem do texto
    antes; busca no fonte nao roda codigo e segue."""
    if not _roda_codigo(comando):
        return False
    texto = CHAMADA_DO_MOTOR_OU_DO_TESTE.sub(' ', comando)
    for c in (texto, normalizar(texto)):
        if CODIGO_DE_SUGESTOES.search(c):
            return True
    if IMPORTACAO_DINAMICA.search(texto):
        return bool(CODIGO_DE_SUGESTOES_ACHATADO.search(re.sub(r'[^a-z0-9]', '', texto.lower())))
    return False


# ------------------------------------------------------------------ 0.20.2 (nº224), classe 4: o escrito do motor por pedaco
# Sem escrito do motor citado no comando, o codigo que grava confere os candidatos do pedaco que grava e dos que o
# alimentam; dos outros pedacos saem so os candidatos inofensivos. Na duvida, a regra de hoje decide
# o shell que le um corpo de heredoc expande $ e crase por dentro, mesmo com o rotulo entre aspas
SHELLS_QUE_LEEM = ('bash', 'sh', 'zsh', 'dash', 'ksh', 'fish', 'busybox', 'pwsh', 'powershell', 'cmd', 'eval',
                   'source', '.', 'xargs', 'wsl', 'iex', 'invoke-expression', 'parallel', 'start', 'call',
                   'start-process', 'saps', 'invoke-item', 'ii', 'chmod')
# o codigo que chama um shell por dentro: o $ do corpo volta a contar como do shell
CODIGO_QUE_CHAMA_SHELL = re.compile(r'os\s*\.\s*system|subprocess|shell\s*=\s*True|popen|\bexec|child_process|'
                                    r'\bsystem\s*\(|\bspawn', re.IGNORECASE)
# o rotulo limpo do heredoc: inteiro entre aspas, com \ na frente ou sem aspas, seguido de espaco ou fim de linha
ROTULO_DO_HEREDOC = re.compile(r'<<(-?)[ \t]*(?:\'([A-Za-z_][\w.-]*)\'|"([A-Za-z_][\w.-]*)"|\\([A-Za-z_][\w.-]*)|'
                               r'([A-Za-z_][\w.-]*))(?=[\s;|&)<>]|$)')
# o codigo que le o ambiente: toda atribuicao do comando passa a alimenta-lo
CODIGO_LE_O_AMBIENTE = re.compile(r'environ|getenv|\$env:|process\s*\.\s*env|\bENV\s*\[', re.IGNORECASE)
# o uso de uma variavel no codigo, inclusive ${#a}, ${!a} e ${a[0]}
VARIAVEL_USADA_NO_CODIGO = re.compile(r'\$\{?[#!]?([A-Za-z_]\w*)')
# antes de um cd confiavel, so o que nao mexe na arvore de pastas
SEGUROS_ANTES_DO_CD = ('echo', 'printf', 'pwd', 'true', 'false', 'test', '[', 'ls', 'dir', 'cat', 'type', 'head',
                       'tail', 'wc', 'grep', 'date', 'sleep', 'which', 'where', 'get-childitem', 'gci', 'get-content',
                       'gc', 'write-host', 'write-output', 'get-location', 'gl')
DUVIDA = 'duvida'


def _sem_corpos(comando, ferramenta):
    """0.20.2 (nº224): (texto, corpos). O texto e o comando sem os corpos de heredoc, com a marca \\x01k\\x01 logo depois
    do rotulo de cada um, e sem as quebras de linha escapadas; corpos e [(corpo, citado)]. None na duvida: <<< no
    comando, << num comentario, rotulo com aspas ou barra no meio, corpo sem fim, aspas abertas no fim, << na
    PowerShell."""
    if ferramenta == 'PowerShell':
        return None if '<<' in comando else (comando, [])
    saida, corpos, pendentes = [], [], []
    i, n, aspa = 0, len(comando), None
    while i < n:
        ch = comando[i]
        if aspa:
            saida.append(ch)
            if ch == aspa:
                aspa = None
            elif ch == '\\' and aspa == '"' and i + 1 < n:
                saida.append(comando[i + 1])
                i += 1
            i += 1
            continue
        if ch == '\\' and i + 1 < n:
            saida.append(' ' if comando[i + 1] == '\n' else comando[i:i + 2])
            i += 2
            continue
        if ch in '"\'':
            aspa = ch
            saida.append(ch)
            i += 1
            continue
        if ch == '#' and (not saida or saida[-1][-1:] in ('', ' ', '\t', '\n', ';', '|', '&', '(')):
            fim = comando.find('\n', i)
            fim = n if fim < 0 else fim
            if '<<' in comando[i:fim]:
                return None
            saida.append(comando[i:fim])
            i = fim
            continue
        if comando.startswith('<<<', i):
            return None
        if comando.startswith('<<', i):
            m = ROTULO_DO_HEREDOC.match(comando, i)
            if not m:
                return None
            rotulo = m.group(2) or m.group(3) or m.group(4) or m.group(5)
            pendentes.append((rotulo, bool(m.group(1)), m.group(5) is None, len(corpos) + len(pendentes)))
            saida.append(comando[i:m.end()] + ' \x01%d\x01 ' % pendentes[-1][3])
            i = m.end()
            continue
        if ch == '\n' and pendentes:
            saida.append('\n')
            for rotulo, tira, citado, _k in pendentes:
                corpo = []
                while True:
                    inicio = i + 1
                    if inicio > n:
                        return None
                    fim = comando.find('\n', inicio)
                    linha = comando[inicio:n if fim < 0 else fim]
                    if (linha.lstrip('\t') if tira else linha).rstrip('\r') == rotulo:
                        i = n if fim < 0 else fim
                        break
                    if fim < 0:
                        return None
                    # 0.20.2 (nº224): no rotulo sem aspas a Bash junta a barra no fim da linha com a seguinte (EO\ + F
                    # fecha o corpo antes): duvida
                    if not citado and linha.rstrip('\r').endswith('\\'):
                        return None
                    corpo.append(linha)
                    i = fim
                corpos.append(('\n'.join(corpo), citado))
            pendentes = []
            continue
        saida.append(ch)
        i += 1
    if aspa or pendentes:
        return None
    return ''.join(saida), corpos


def _pipes(texto):
    """0.20.2 (nº224): os pedacos do comando, cada pipe inteiro (o | sozinho liga os pedacos)."""
    partes, seps = _partir(texto)
    pipes = [partes[0]]
    for sep, parte in zip(seps, partes[1:]):
        if sep == '|':
            pipes[-1] += '|' + parte
        else:
            pipes.append(parte)
    return pipes


def _verbos_do_pipe(pipe):
    saida = []
    for seg in _segmentos(pipe):
        i, verbo = _verbo(_palavras(SO_A_REDIRECAO.sub(' ', seg)))
        if i is not None:
            saida.append(verbo)
    return saida


def _variaveis_do_shell(comando, ferramenta):
    """0.20.2 (nº224): as variaveis de _variaveis_literais que o shell da ferramenta expande de fato. Na Bash, so
    NOME=valor, com a caixa exata; na PowerShell, so $NOME = 'valor'. Fica de fora o valor com ~ ou espaco. Fora dessas
    duas ferramentas, nenhuma."""
    if ferramenta not in ('Bash', 'PowerShell'):
        return {}
    base = _variaveis_literais(comando)
    formas, pos = {}, 0
    while base:
        m = ATRIBUICAO_NO_COMECO.match(comando, pos)
        fim = FIM_DA_ATRIBUICAO.match(comando, m.end()) if m else None
        if not fim:
            break
        tipo, nome = ('b', m.group('b')) if m.group('b') else ('p', m.group('p'))
        formas.setdefault(nome.lower(), []).append((tipo, nome))
        pos = fim.end()
    saida = {}
    for chave, valor in base.items():
        f = formas.get(chave) or []
        if len(f) != 1 or '~' in valor or re.search(r'\s', valor):
            continue
        tipo, nome = f[0]
        if ferramenta == 'Bash' and tipo == 'b':
            saida[nome] = valor
        elif ferramenta == 'PowerShell' and tipo == 'p':
            saida[chave] = valor
    return saida


def _expandir_no_shell(palavra, variaveis, ferramenta):
    """0.20.2 (nº224): a palavra com as variaveis de _variaveis_do_shell trocadas pelo valor, como o shell faz: nada
    entre aspas simples nem depois do escape (\\ na Bash, crase na PowerShell)."""
    if not variaveis or '$' not in palavra:
        return palavra
    escape = '\\' if ferramenta == 'Bash' else '`'
    saida, i, aspa = [], 0, None
    while i < len(palavra):
        ch = palavra[i]
        if aspa == "'":
            aspa = None if ch == "'" else aspa
        elif ch == "'" and aspa is None:
            aspa = "'"
        elif ch == '"':
            aspa = None if aspa == '"' else '"'
        elif ch == escape and i + 1 < len(palavra):
            saida.append(palavra[i:i + 2])
            i += 2
            continue
        elif ch == '$':
            m = USO_DE_VARIAVEL.match(palavra, i)
            if m:
                nome = m.group(1) or m.group(2)
                chave = nome if ferramenta == 'Bash' else nome.lower()
                if chave in variaveis:
                    saida.append(variaveis[chave])
                    i = m.end()
                    continue
        saida.append(ch)
        i += 1
    return ''.join(saida)


def _antes_do_cd_inofensivo(segmento, i, verbo):
    """0.20.2 (nº224): True se o pedaco nao pode trocar uma pasta por ligacao nem mover um job antes de um cd: a
    atribuicao literal e os verbos de SEGUROS_ANTES_DO_CD, sem substituicao de comando."""
    if i is None:
        return True
    if re.search(r'\$\(|`|[<>]\(', segmento):
        return False
    m = ATRIBUICAO_NO_COMECO.match(segmento)
    if m and not segmento[m.end():].strip():
        return True
    return verbo in SEGUROS_ANTES_DO_CD


def _cd_confiavel(cru, pasta, cwd, comando, mexeu):
    """0.20.2 (nº224), classe 4: a pasta do cd literal, ou None quando ela fica incerta (como hoje). So e confiavel a
    pasta que ja existe, sem ligacao nem junction no caminho, que nao e job nem sugestoes (nem tem sugestoes/ dentro),
    com nada antes do cd que mexa na arvore, sem CDPATH no comando nem no ambiente, e o caminho relativo so na pasta da
    sessao (sem cd antes)."""
    if mexeu or pasta is None or re.search('cdpath', comando, re.IGNORECASE):
        return None
    alvo = _desaspar(cru)
    if not alvo or ('~' in cru and not cru.startswith('~')):
        return None
    relativo = not (os.path.isabs(alvo) or re.match(r'^[A-Za-z]:[\\/]', alvo) or alvo.startswith('~') or
                    re.match(r'^/[A-Za-z]/', alvo))
    if relativo and (pasta != cwd or os.environ.get('CDPATH')):
        return None
    try:
        destino = _absoluto(alvo, pasta)
        if not os.path.isdir(destino):
            return None
        if os.path.normcase(_real(destino)) != os.path.normcase(os.path.normpath(destino)):
            return None
        if pasta_do_job(destino) or _pasta_e_de_sugestoes(destino) or \
                os.path.isdir(os.path.join(destino, PASTA_DE_SUGESTOES)):
            return None
        # 0.20.2 (nº224): a pasta que contem job tambem fica incerta, como antes ('cd testes' e glob('*/sugestoes'))
        if _contem_pasta_negada(destino):
            return None
    except (OSError, ValueError):
        return None
    return destino


def _literal_no_corpo(candidato):
    """No corpo de heredoc com o rotulo entre aspas a Bash nao expande nada: $, crase e % sao texto."""
    return candidato.replace('$', '_').replace('`', '_').replace('%', '_')


def _candidato_inofensivo(candidato, pastas):
    """0.20.2 (nº224): True para o candidato de um pedaco que nao grava nem alimenta o codigo e que nao alcanca um
    escrito do motor: o texto com $ e sem barra ("{print $2}"), ou o curinga sem prefixo ("*", "*.json"). Fica o que
    cita sugestoes ou miniaturas, o curinga com prefixo (pacote-m*), o ** e o curinga que, expandido em cada pasta,
    alcanca um escrito do motor (ou passa do limite)."""
    t = re.sub('[\'"^`]', '', candidato).lower().replace('\\', '/')
    if PASTA_DE_SUGESTOES in t or PASTA_DE_MINIATURAS in t:
        return False
    if '$' in candidato:
        return '/' not in t
    if NOME_MONTADO_PELO_SHELL.search(candidato) or '**' in candidato:
        return False
    com_curinga = [p for p in re.split(r'[\\/]', candidato) if re.search(r'[*?\[]', p)]
    if not com_curinga or not all(re.fullmatch(r'[*?]+(?:\.\w+)*', p) for p in com_curinga):
        return False
    for pasta in pastas:
        for expandido in _chaves(candidato):
            vistos = 0
            try:
                for achado in glob.iglob(_absoluto(_desaspar(expandido), pasta)):
                    vistos += 1
                    if vistos > LIMITE_DO_CURINGA or _escrito_do_motor(achado) or _escrito_do_motor(_real(achado)):
                        return False
            except (OSError, ValueError, re.error):
                return False
    return True


# 0.20.2 (nº224): os shells de verdade, em qualquer palavra do pedaco (depois de timeout, stdbuf, setsid, nice)
SHELLS_EM_QUALQUER_PALAVRA = ('bash', 'sh', 'zsh', 'dash', 'ksh', 'fish', 'busybox', 'pwsh', 'powershell', 'cmd', 'wsl')


def _cita_shell(pedaco):
    """0.20.2 (nº224): True quando alguma palavra do pedaco e um shell (SHELLS_EM_QUALQUER_PALAVRA), lida sem aspas,
    sem escape no meio, sem pasta e sem .exe."""
    for w in _palavras(SO_A_REDIRECAO.sub(' ', pedaco)):
        nome = re.sub(r'\.exe$', '', re.split(r'[\\/]', re.sub(r'[\\`^]', '', w))[-1].lower())
        if nome in SHELLS_EM_QUALQUER_PALAVRA:
            return True
    return False


def _codigo_que_grava_por_pedaco(comando, cwd, ferramenta):
    """0.20.2 (nº224), classe 4: 'deny', None ou DUVIDA (a regra de hoje decide) para o codigo que grava num comando que
    nao cita escrito do motor.

    1. Os candidatos vem do pedaco que grava e dos pedacos que definem ou usam as variaveis dele; dos outros saem so os
       inofensivos (_candidato_inofensivo). Com a pasta incerta, o ambiente lido pelo codigo ou busca recursiva, nada
       sai.
    2. No corpo de heredoc com rotulo entre aspas, $ e crase sao texto, menos quando quem le e um shell, quando o corpo
       chama um shell (os.system, subprocess, exec) ou quando o arquivo gravado com ele roda depois num shell.
    3. A variavel literal do proprio comando se expande no cd.
    4. O cd literal so e confiavel nas condicoes de _cd_confiavel; fora delas a pasta fica incerta, como hoje. Com todos
       os cd confiaveis, cada candidato e conferido em cada pasta por onde o comando passa, sem a pasta incerta."""
    partes = _sem_corpos(comando, ferramenta)
    if partes is None:
        return DUVIDA
    texto, corpos = partes
    if '\\"' in texto or "\\'" in texto:
        # aspa escapada fora do corpo: os pedacos podem sair desalinhados
        return DUVIDA
    unidades = []
    for pipe in _pipes(texto):
        ks = [int(k) for k in re.findall(r'\x01(\d+)\x01', pipe)]
        unidades.append((re.sub(r'\x01\d+\x01', ' ', pipe), ks))
    # quem le cada corpo, e se o $ dele e texto
    literal = {}
    for u, (pipe, ks) in enumerate(unidades):
        verbos = _verbos_do_pipe(pipe)
        # 0.20.2 (nº224): o shell depois de um embrulho (timeout 60 bash, stdbuf -o0 sh, setsid bash) tambem le o corpo
        lido_por_shell = any(v in SHELLS_QUE_LEEM or v in VERBOS_QUE_EMBRULHAM for v in verbos) or \
            _cita_shell(pipe)
        alvos = [re.split(r'[\\/]', _desaspar(m.group(1)))[-1].lower() for m in REDIRECAO.finditer(pipe)]
        for seg in _segmentos(pipe):
            cruas = _palavras(SO_A_REDIRECAO.sub(' ', seg))
            j, verbo = _verbo(cruas)
            if j is not None and verbo in ('tee', 'tee-object'):
                alvos += [re.split(r'[\\/]', a)[-1].lower() for a in cruas[j + 1:] if not _opcao(a)]
        rodado = False
        for depois, _ks in unidades[u + 1:]:
            for seg in _segmentos(depois):
                j, verbo = _verbo(_palavras(SO_A_REDIRECAO.sub(' ', seg)))
                if j is None:
                    continue
                # 0.20.2 (nº224): o nome com aspas ou escape no meio (w.s''h) e o shell depois de um embrulho
                # (timeout 60 bash w.sh) contam
                lido = (seg.lower(), _sem_escape_no_meio(seg).lower(), normalizar(seg).lower())
                if any(a and (verbo == a or (any(a in x for x in lido) and
                                              (verbo in SHELLS_QUE_LEEM or verbo in VERBOS_QUE_EMBRULHAM or
                                               _cita_shell(seg))))
                       for a in alvos):
                    rodado = True
        for k in ks:
            corpo, citado = corpos[k]
            literal[k] = citado and not lido_por_shell and not rodado and not CODIGO_QUE_CHAMA_SHELL.search(corpo)
    # as pastas por onde o comando passa
    do_shell = _variaveis_do_shell(comando, ferramenta)
    pastas, pasta, mexeu = [cwd], cwd, False
    incerta = not cwd
    if cwd and (pasta_do_job(cwd) or _pasta_e_de_sugestoes(cwd) or os.path.isdir(os.path.join(cwd, PASTA_DE_SUGESTOES))):
        incerta = True
    for pipe, ks in unidades:
        for seg in _segmentos(pipe):
            cruas = PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', seg))
            palavras = [_desaspar(p) for p in cruas]
            i, verbo = _verbo(palavras)
            if i is not None and verbo in VERBOS_DE_PASTA:
                livres = [c for a, c in zip(palavras[i + 1:], cruas[i + 1:]) if not _opcao(a)]
                if '(' in seg or ')' in seg or len(livres) > 1:
                    incerta = True
                    continue
                alvo = _expandir_no_shell(livres[0], do_shell, ferramenta) if livres else '~'
                destino = None
                if not PASTA_MONTADA.search(alvo) and _desaspar(alvo) != '-':
                    destino = _cd_confiavel(alvo, pasta, cwd, comando, mexeu)
                if destino is None:
                    incerta = True
                    continue
                pasta = destino
                pastas.append(destino)
                continue
            if MUDA_DE_PASTA.search(seg) or (i is not None and verbo in VERBOS_QUE_DESFAZEM_PASTA):
                incerta = True
            if not _antes_do_cd_inofensivo(seg, i, verbo):
                mexeu = True
        if any(MUDA_DE_PASTA.search(corpos[k][0]) for k in ks):
            incerta = True
    vistas = []
    for p in pastas:
        if p not in vistas:
            vistas.append(p)
    # o pedaco que grava, os que o alimentam e o resto
    de_codigo = [_codigo_que_grava(pipe + '\n' + '\n'.join(corpos[k][0] for k in ks))
                 for pipe, ks in unidades]
    usadas = set()
    tudo = incerta or _busca_recursiva(comando, ferramenta == 'PowerShell')
    for (pipe, ks), cod in zip(unidades, de_codigo):
        if not cod:
            continue
        for t in [pipe] + [corpos[k][0] for k in ks if not literal[k]]:
            usadas.update(m.group(1).lower() for m in VARIAVEL_USADA_NO_CODIGO.finditer(t))
        if any(CODIGO_LE_O_AMBIENTE.search(t) for t in [pipe] + [corpos[k][0] for k in ks]):
            tudo = True

    def alimenta(t):
        for v in usadas:
            n = re.escape(v)
            if re.search(r'(?<![\w$])\$?%s\s*=|\$\{?[#!]?%s(?!\w)|\bfor(?:each)?\s*\(?\s*\$?%s(?!\w)|'
                         r'\bread\b[^\n;|&]*(?<![\w$])%s(?!\w)|(?<![\w$])%s\s*\+?=' % (n, n, n, n, n), t, re.IGNORECASE):
                return True
        return False

    variaveis = _variaveis_literais(comando)
    cands = []
    for (pipe, ks), cod in zip(unidades, de_codigo):
        forte = tudo or cod or alimenta(pipe)
        itens = [_expandir_variaveis(c, variaveis) for c in candidatos(pipe)]
        for k in ks:
            itens += [_literal_no_corpo(c) if literal[k] else _expandir_variaveis(c, variaveis)
                      for c in candidatos(corpos[k][0])]
        cands += [c for c in itens if forte or not _candidato_inofensivo(c, vistas)]
    for c in cands[:LIMITE_DE_CANDIDATOS]:
        for p in vistas:
            if _protegido(c, p, pelo_nome=True, cita=False, codigo=True, muda_de_pasta=incerta):
                return 'deny'
    return None


# ------------------------------------------------------------------ 0.20.2 (nº224): os furos da regra do escrito do motor
# os verbos que apagam (o escrito do motor apagado some como o gravado por cima) e os que movem (a origem some)
VERBOS_QUE_APAGAM = ('rm', 'del', 'erase', 'rmdir', 'rd', 'unlink', 'remove-item', 'ri',
                     # 0.20.2 (nº224): o shred sobrescreve (e com -u apaga)
                     'shred')
VERBOS_QUE_MOVEM = ('mv', 'move', 'move-item', 'mi', 'rename-item', 'rni', 'ren', 'rename')
# o destino colado na opcao (--target-directory=X, -Destination:X)
OPCAO_DE_DESTINO_COLADA = re.compile(r'^(--target-directory|-destination|-dest|-newname)[=:](.+)$', re.IGNORECASE)
VERBOS_COM_T_DO_GNU = ('cp', 'mv', 'install', 'ln')
# env -C pasta e env --chdir pasta (com as opcoes e as atribuicoes antes)
ENV_COM_PASTA = re.compile(r'(?<![\w.-])env((?:\s+(?:-[iv0]+|-u\s+\S+|--unset=\S+|[A-Za-z_]\w*=\S*))*)\s+'
                           r'(?:-C\s*|--chdir(?:=|\s+))("[^"\n]*"|\'[^\'\n]*\'|[^\s;&|]+)')
# a atribuicao literal num pedaco so dela, em qualquer ponto do comando: Bash NOME=valor (valor literal, $(echo
# literal) ou `echo literal`) e PowerShell $NOME = 'literal'
_LITERAL_DO_SHELL = r'"[^"$`\\\n]*"|\'[^\'\n]*\'|[^\s;&|$`"\'\\<>()]+'
ATRIBUICAO_SOLTA = re.compile(
    r'\s*(?:(?:export|declare|local|readonly)\s+)?(?P<b>[A-Za-z_]\w*)='
    r'(?:(?P<vb>%(l)s)|\$\(\s*echo\s+(?:-n\s+)?(?P<e1>%(l)s)\s*\)|`\s*echo\s+(?:-n\s+)?(?P<e2>%(l)s)\s*`)\s*$'
    r'|\s*\$(?P<p>[A-Za-z_]\w*)\s*=\s*(?P<vp>"[^"$`\n]*"|\'[^\'\n]*\')\s*$' % {'l': _LITERAL_DO_SHELL})
LIMITE_DE_VARIANTES = 16  # numero-neutro: so limita as leituras a mais do destino
# as opcoes do xargs que levam valor separado
OPCOES_COM_VALOR_DO_XARGS = ('-I', '-n', '-L', '-P', '-s', '-d', '-E', '-a', '--arg-file', '--delimiter', '--max-args',
                             '--max-lines', '--max-procs', '--max-chars', '--eof', '--process-slot-var')
# curl e wget: as opcoes que gravam arquivo, as que dizem a pasta e as letras curtas que levam valor
CURL_GRAVA = ('-o', '--output', '-c', '--cookie-jar', '-D', '--dump-header', '--trace', '--trace-ascii', '--stderr',
              '--libcurl', '--etag-save')
CURL_PASTA = ('--output-dir',)
CURL_NOME_REMOTO = ('-O', '--remote-name', '--remote-name-all')
CURL_LETRAS_COM_VALOR = 'ocDdHuxXeAbKTwmrEFCyYzUQt'
WGET_GRAVA = ('-O', '--output-document', '-o', '--output-file', '-a', '--append-output')
WGET_PASTA = ('-P', '--directory-prefix')
WGET_LETRAS_COM_VALOR = 'OoaPetTwQUiBDlA'


def _sugestoes_de_job(pasta):
    """0.20.2 (nº224): True se a pasta fica em sugestoes/ de um job (a propria sugestoes/ ou abaixo dela)."""
    try:
        return bool(pasta) and _pasta_e_de_sugestoes(pasta) and \
            (pasta_do_job(pasta) is not None or pasta_do_job(_real(pasta)) is not None)
    except (OSError, ValueError):
        return False


def _cai_em_sugestoes_de_job(candidato, pasta):
    """0.20.2 (nº224): True se o candidato literal, resolvido pela pasta, fica em sugestoes/ de um job."""
    c = _desaspar(candidato).strip()
    if not c or NOME_MONTADO.search(c):
        return False
    try:
        return _sugestoes_de_job(_absoluto(c, pasta))
    except (OSError, ValueError):
        return False


def _cai_dentro_de_job(candidato, pasta):
    """0.20.2 (nº224): True se o candidato literal (a parte fixa, sem curinga), resolvido pela pasta, fica dentro de um
    job (a pasta do job inclusive). O nome montado pelo shell ($x, crase, %x%) fica de fora."""
    c = _desaspar(candidato).strip()
    if not c or NOME_MONTADO_PELO_SHELL.search(c):
        return False
    try:
        if not _parece_caminho(c, pasta):
            return False
        base = _sem_curinga(_absoluto(c, pasta))
        return pasta_do_job(base) is not None or pasta_do_job(_real(base)) is not None
    except (OSError, ValueError):
        return False


# 0.20.2 (nº224): a saida calada nao e gravacao ($null, /dev/null, nul)
SAIDA_NULA = re.compile(r'^[\'"]?(?:\$null|/dev/null|nul)[\'"]?$', re.IGNORECASE)


def _verbo_que_grava_montado(comando, ferramenta):
    """0.20.2 (nº224): True quando um verbo que grava, trunca ou apaga recebe o alvo montado pelo shell ($_.FullName,
    $f) ou pelo pipe (Get-ChildItem x | Clear-Content), ou quando a redirecao vai para um nome montado. No PowerShell,
    o bloco { } e aberto em pedacos."""
    texto = _blocos_abertos(comando) if ferramenta == 'PowerShell' else comando
    partes, seps = _partir(texto)
    for n, segmento in enumerate(partes):
        for m in REDIRECAO.finditer(segmento):
            if NOME_MONTADO_PELO_SHELL.search(m.group(1)) and not SAIDA_NULA.match(m.group(1)):
                return True
        cruas = PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', segmento))
        palavras = [_desaspar(p) for p in cruas]
        i, verbo = _verbo(palavras)
        if i is None or not (verbo in VERBOS_QUE_GRAVAM or verbo in VERBOS_QUE_APAGAM):
            continue
        if n > 0 and seps[n - 1] == '|' and verbo not in ('tee', 'tee-object'):
            return True
        if any(NOME_MONTADO_PELO_SHELL.search(c) and not SAIDA_NULA.match(c)
               for a, c in zip(palavras[i + 1:], cruas[i + 1:]) if not _opcao(a)):
            return True
    return False


def _pasta_sugestoes_de_job(caminho):
    """0.20.2 (nº224): True se o caminho e a propria pasta sugestoes/ de um job."""
    try:
        return os.path.basename(os.path.normpath(caminho)).lower() == PASTA_DE_SUGESTOES and \
            os.path.isdir(caminho) and pasta_do_job(_real(caminho)) is not None
    except (OSError, ValueError):
        return False


def _sem_env_chdir(comando):
    """0.20.2 (nº224): env -C pasta cmd vira cd pasta ; env cmd (env --chdir tambem)."""
    if 'env' not in comando:
        return comando
    return ENV_COM_PASTA.sub(lambda m: 'cd %s ; env%s' % (m.group(2), m.group(1)), comando)


def _blocos_abertos(comando):
    """0.20.2 (nº224), PowerShell: as chaves de bloco fora das aspas viram quebra de linha (if ($x) { cp a b } vira
    tres pedacos). So a chave solta, com espaco do lado de dentro; ficam ${nome}, @{...}, e={...}, {} e as chaves
    coladas numa palavra ({gc $_}, {a,b})."""
    saida, aspa = [], None
    for k, ch in enumerate(comando):
        antes = comando[k - 1] if k else ''
        depois = comando[k + 1] if k + 1 < len(comando) else ''
        if aspa:
            aspa = None if ch == aspa else aspa
        elif ch in '"\'':
            aspa = ch
        elif ch == '{' and antes in ('', ' ', '\t', '\n', ')', ';', '|', '&') and depois in (' ', '\t', '\n', '\r'):
            saida.append('\n')
            continue
        elif ch == '}' and antes in (' ', '\t', '\n', ';') and depois in ('', ' ', '\t', '\n', '\r', ';', ')', '|'):
            saida.append('\n')
            continue
        saida.append(ch)
    return ''.join(saida)


def _pastas_por_onde_passa(comando, cwd, ferramenta, com_variaveis=True):
    """0.20.2 (nº224): o cwd e a pasta de cada cd literal (env -C inclusive), na ordem, com a variavel literal do
    proprio comando expandida (com_variaveis). O cd que o gancho nao le fica de fora."""
    comando = _sem_env_chdir(comando)
    variaveis = {}
    if com_variaveis:
        variaveis = dict(_variaveis_do_shell(comando, ferramenta))
        for nome, valores in _variaveis_em_qualquer_ponto(comando, ferramenta).items():
            if len(valores) == 1:
                variaveis.setdefault(nome, valores[0])
    pasta, saida = cwd, ([cwd] if cwd else [])
    for seg in _segmentos(comando):
        cruas = PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', seg))
        palavras = [_desaspar(p) for p in cruas]
        i, verbo = _verbo(palavras)
        if i is None or verbo not in VERBOS_DE_PASTA + ('push-location',):
            continue
        livres = [c for a, c in zip(palavras[i + 1:], cruas[i + 1:]) if not _opcao(a)]
        if not livres:
            continue
        alvo = _expandir_no_shell(livres[0], variaveis, ferramenta) if variaveis else livres[0]
        if PASTA_MONTADA.search(alvo):
            continue
        try:
            pasta = _absoluto(_desaspar(alvo), pasta)
        except (OSError, ValueError):
            continue
        saida.append(pasta)
    return saida


def _variaveis_em_qualquer_ponto(comando, ferramenta):
    """0.20.2 (nº224): {nome: [valores]} das atribuicoes literais num pedaco so delas, em qualquer ponto do comando
    (ATRIBUICAO_SOLTA). Na Bash a chave e o nome exato; na PowerShell, em minusculas. So serve de leitura a mais."""
    if ferramenta not in ('Bash', 'PowerShell', None) or '=' not in comando:
        return {}
    saida = {}
    for seg in _segmentos(comando):
        m = ATRIBUICAO_SOLTA.match(seg)
        if not m:
            continue
        if m.group('b') and ferramenta != 'PowerShell':
            nome, valor = m.group('b'), m.group('vb') or m.group('e1') or m.group('e2')
        elif m.group('p') and ferramenta != 'Bash':
            nome, valor = m.group('p').lower(), m.group('vp')
        else:
            continue
        if valor[:1] in ('"', "'") and valor[-1:] == valor[:1] and len(valor) > 1:
            valor = valor[1:-1]
        valores = saida.setdefault(nome, [])
        if valor not in valores:
            valores.append(valor)
    return saida


def _combinacoes(variaveis):
    """0.20.2 (nº224): os dicionarios {nome: valor} de cada combinacao dos valores, ate LIMITE_DE_VARIANTES."""
    combinacoes = [{}] if variaveis else []
    for nome, valores in variaveis.items():
        combinacoes = [dict(c, **{nome: v}) for c in combinacoes for v in valores][:LIMITE_DE_VARIANTES]
    return combinacoes


def _comandos_com_variaveis(comando, ferramenta):
    """0.20.2 (nº224): o comando com cada combinacao das variaveis literais de _variaveis_em_qualquer_ponto expandida
    (so os que mudam). Leituras a mais para a regra das pastas do DA e para a leitura."""
    saida = []
    for v in _combinacoes(_variaveis_em_qualquer_ponto(comando, ferramenta)):
        def troca(m, v=v):
            nome = m.group(1) or m.group(2)
            return v.get(nome.lower() if ferramenta == 'PowerShell' else nome, m.group(0))
        # leitura a mais: troca em todo lugar (aspas simples inclusive); so acrescenta conferencias
        novo = USO_DE_VARIAVEL.sub(troca, comando)
        if novo != comando and novo not in saida:
            saida.append(novo)
    return saida


def _destinos_por_opcao(verbo, args, crus):
    """0.20.2 (nº224): os destinos dados por opcao, separados (-t X, -Destination X) ou colados (--target-directory=X,
    -Destination:X, -tX e -rt X do GNU)."""
    saida = []
    for k, a in enumerate(args):
        if a.lower() in OPCOES_DE_DESTINO:
            if k + 1 < len(args):
                saida.append(crus[k + 1])
            continue
        m = OPCAO_DE_DESTINO_COLADA.match(crus[k])
        if m:
            saida.append(m.group(2))
            continue
        if verbo in VERBOS_COM_T_DO_GNU and re.match(r'^-[A-Za-z]*t', a) and not a.startswith('--'):
            resto = crus[k][crus[k].index('t', 1) + 1:]
            if resto:
                saida.append(resto)
            elif k + 1 < len(args):
                saida.append(crus[k + 1])
    return saida


def _comando_do_xargs(args, crus):
    """0.20.2 (nº224): o comando que o xargs roda (o que vem depois das opcoes dele)."""
    k = 0
    while k < len(args):
        a = args[k]
        if a == '--':
            k += 1
            break
        if not a.startswith('-') or a == '-':
            break
        k += 2 if a in OPCOES_COM_VALOR_DO_XARGS else 1
    return ' '.join(crus[k:])


def _texto_do_pipe(segmento):
    """0.20.2 (nº224): o texto que o pedaco manda pelo pipe, como argumento: as palavras do echo e do printf; dos
    outros, as palavras e um curinga (o conteudo nao se conhece)."""
    cruas = PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', segmento))
    i, verbo = _verbo([_desaspar(p) for p in cruas])
    if i is None:
        return '*'
    resto = [c for c in cruas[i + 1:] if not _desaspar(c).startswith('-')]
    if verbo in ('echo', 'printf', 'write-output', 'write-host'):
        return ' '.join(resto)
    return ' '.join(resto + ['*'])


def _valor_de_opcao(args, crus, longas, curtas, letras_com_valor):
    """0.20.2 (nº224): os valores crus das opcoes pedidas: --longa X, --longa=X, -c X, -cX e o grupo de letras (-so X)."""
    saida, k = [], 0
    while k < len(args):
        a, c = args[k], crus[k]
        k += 1
        if a.startswith('--'):
            nome = a.split('=')[0]
            if nome in longas:
                if '=' in a:
                    saida.append(c.split('=', 1)[1])
                elif k < len(args):
                    saida.append(crus[k])
                    k += 1
            continue
        if not a.startswith('-') or len(a) < 2:
            continue
        for j, letra in enumerate(a[1:]):
            if letra not in letras_com_valor:
                continue
            resto = a[j + 2:]
            if '-' + letra in curtas:
                if resto:
                    saida.append(resto)
                elif k < len(args):
                    saida.append(crus[k])
            if not resto:
                k += 1
            break
    return saida


def _posicionais(args, crus, com_valor):
    """0.20.2 (nº224): os argumentos posicionais crus (o '-' conta), pulando o valor separado das opcoes com_valor."""
    saida, k = [], 0
    while k < len(args):
        a = args[k]
        if a == '--':
            saida += crus[k + 1:]
            break
        if a.startswith('-') and a != '-':
            k += 2 if a in com_valor else 1
            continue
        saida.append(crus[k])
        k += 1
    return saida


def _gravados_por_verbo(verbo, args, crus):
    """0.20.2 (nº224): os de _gravados_por_verbo_antes e os dos verbos que gravam ou apagam fora das listas: sort -o,
    uniq (o 2o argumento), xxd -r (o 2o), split (o prefixo), patch -o, iconv -o, Invoke-WebRequest, iwr, curl e wget do
    PowerShell com -OutFile, Start-BitsTransfer -Destination (ou o 2o)."""
    saida = _gravados_por_verbo_antes(verbo, args, crus)
    if verbo == 'sort':
        saida += _valor_de_opcao(args, crus, ('--output',), ('-o',), 'koStT')
    elif verbo == 'uniq':
        saida += _posicionais(args, crus, ('-f', '-s', '-w', '--skip-fields', '--skip-chars', '--check-chars'))[1:2]
    elif verbo == 'xxd':
        if any(re.match(r'^-[A-Za-z]*r', a) or a == '-revert' for a in args):
            saida += _posicionais(args, crus, ('-c', '-g', '-l', '-o', '-s', '-n', '-cols', '-groupsize', '-len',
                                               '-offset', '-seek', '-name'))[1:2]
    elif verbo == 'split':
        prefixo = _posicionais(args, crus, ('-l', '-b', '-C', '-n', '-a', '-t', '--additional-suffix', '--filter',
                                            '--lines', '--bytes', '--line-bytes', '--number', '--suffix-length',
                                            '--separator'))[1:2]
        saida += [p + '*' for p in prefixo] or ['x*']
    elif verbo == 'patch':
        saida += _valor_de_opcao(args, crus, ('--output',), ('-o',), 'oipdDFrBYzV')
    elif verbo == 'iconv':
        saida += _valor_de_opcao(args, crus, ('--output',), ('-o',), 'fto')
    # 0.20.2 (nº224): as ferramentas de desenvolvimento que gravam ou apagam por opcao
    saida += _gravados_por_ferramenta_de_dev(verbo, args, crus)
    if verbo in ('invoke-webrequest', 'iwr', 'invoke-restmethod', 'irm', 'curl', 'wget', 'start-bitstransfer'):
        for k, a in enumerate(args):
            m = re.match(r'^-(outf\w*|dest\w*)(?::(.+))?$', a, re.IGNORECASE)
            if not m:
                continue
            if m.group(2):
                saida.append(crus[k].split(':', 1)[1])
            elif k + 1 < len(args):
                saida.append(crus[k + 1])
        if verbo == 'start-bitstransfer':
            saida += _posicionais(args, crus, ('-source', '-displayname', '-description', '-priority',
                                               '-transfertype', '-credential', '-proxylist'))[1:2]
    return saida


# 0.20.2 (nº224): as opcoes do pytest que gravam um arquivo e a que apaga e recria uma pasta (--basetemp)
PYTEST_GRAVA = ('--junitxml', '--junit-xml', '--resultlog', '--result-log', '--report-log')
GIT_GLOBAIS_COM_VALOR = ('-C', '-c', '--git-dir', '--work-tree', '--namespace', '--exec-path', '--config-env')


def _gravados_por_ferramenta_de_dev(verbo, args, crus):
    """0.20.2 (nº224): os caminhos que gravam python -m zipfile -e e python -m tarfile -e (o ultimo posicional; no
    tarfile sem ele, a pasta atual), git diff, log e show --output, git archive -o e --output, git format-patch -o e
    --output-directory, e pytest (ou python -m pytest) --junitxml, --resultlog, --report-log e --basetemp. A pasta
    gravada vira pasta/* (os nomes que ela recebe), e a do --basetemp tambem conta inteira (o pytest a apaga)."""
    saida = []
    resto_a, resto_c = args, crus
    modulo = None
    if NOME_DE_PYTHON.fullmatch(verbo):
        for k, a in enumerate(args[:-1]):
            if a == '-m':
                modulo = args[k + 1].lower()
                resto_a, resto_c = args[k + 2:], crus[k + 2:]
                break
            if not a.startswith('-'):
                break
    elif verbo in ('pytest', 'py.test'):
        modulo = 'pytest'
    if modulo in ('zipfile', 'tarfile'):
        if any(a in ('-e', '--extract') for a in resto_a):
            pos = _posicionais(resto_a, resto_c, ())
            if len(pos) >= 2:
                saida.append(pos[-1])
                saida.append(_desaspar(pos[-1]).rstrip('/\\') + '/*')
            elif modulo == 'tarfile':
                saida.append('./*')
    elif modulo == 'pytest':
        saida += _valor_de_opcao(resto_a, resto_c, PYTEST_GRAVA, (), '')
        for d in _valor_de_opcao(resto_a, resto_c, ('--basetemp',), (), ''):
            saida += [d, _desaspar(d).rstrip('/\\') + '/*']
    elif verbo == 'git':
        k = 0
        while k < len(args) and args[k].startswith('-'):
            k += 2 if args[k] in GIT_GLOBAIS_COM_VALOR else 1
        if k < len(args):
            sub = args[k].lower()
            sa, sc = args[k + 1:], crus[k + 1:]
            if sub in ('diff', 'log', 'show', 'diff-files', 'diff-index', 'diff-tree', 'format-patch'):
                saida += _valor_de_opcao(sa, sc, ('--output',), (), '')
            if sub == 'archive':
                saida += _valor_de_opcao(sa, sc, ('--output',), ('-o',), 'o')
            if sub == 'format-patch':
                for d in _valor_de_opcao(sa, sc, ('--output-directory',), ('-o',), 'o'):
                    saida.append(_desaspar(d).rstrip('/\\') + '/*')
    return saida


def _gravados_por_verbo_antes(verbo, args, crus):
    """0.20.2 (nº224): os caminhos que gravam os verbos fora das listas de antes: tar que extrai (-C, --directory),
    unzip (-d), 7z x e e (-o), Expand-Archive (-DestinationPath), perl e ruby -i, python -m json.tool, curl e wget com
    saida em arquivo. A pasta de quem extrai vira pasta/* (nomes que o gancho nao le)."""
    livres = [c for a, c in zip(args, crus) if not _opcao(a)]
    pastas = []
    if verbo in ('tar', 'bsdtar'):
        extrai = any((a.startswith('-') and not a.startswith('--') and 'x' in a) or a in ('--extract', '--get')
                     for a in args) or bool(args and re.fullmatch(r'[A-Za-z]*x[A-Za-z]*', args[0]))
        if extrai:
            pastas = _valor_de_opcao(args, crus, ('--directory',), ('-C',), 'C') or ['.']
    elif verbo == 'unzip':
        if not any(a in ('-l', '-t', '-p', '-Z', '-v') for a in args):
            pastas = _valor_de_opcao(args, crus, (), ('-d',), 'd') or ['.']
    elif verbo in ('7z', '7za', '7zr'):
        if livres and _desaspar(livres[0]).lower() in ('x', 'e'):
            pastas = [c[2:] for a, c in zip(args, crus) if a.lower().startswith('-o') and len(a) > 2] or ['.']
    elif verbo == 'expand-archive':
        pastas = [crus[k + 1] for k, a in enumerate(args[:-1]) if a.lower().startswith('-dest')] or ['.']
    elif verbo in ('perl', 'ruby'):
        if any(re.match(r'^-[A-Za-z]*i', a) for a in args):
            return livres
    elif NOME_DE_PYTHON.fullmatch(verbo):
        for k, a in enumerate(args[:-1]):
            if a == '-m' and args[k + 1] == 'json.tool':
                return [c for b, c in zip(args[k + 2:], crus[k + 2:]) if not _opcao(b)]
    elif verbo in ('curl', 'wget'):
        if verbo == 'curl':
            saida = _valor_de_opcao(args, crus, CURL_GRAVA, CURL_GRAVA, CURL_LETRAS_COM_VALOR)
            dirs = _valor_de_opcao(args, crus, CURL_PASTA, (), '')
            remoto = any(a in CURL_NOME_REMOTO or re.match(r'^-[A-Za-z]*O', a) for a in args)
        else:
            saida = _valor_de_opcao(args, crus, WGET_GRAVA, WGET_GRAVA, WGET_LETRAS_COM_VALOR)
            dirs = _valor_de_opcao(args, crus, WGET_PASTA, WGET_PASTA, WGET_LETRAS_COM_VALOR)
            remoto = not any(a in ('-O', '--output-document') or a.startswith('--output-document=') or
                             re.match(r'^-[A-Za-z]*O', a) for a in args)
        if remoto:
            for u in livres:
                url = _desaspar(u)
                if re.match(r'(?i)^[a-z][\w+.-]*:', url):
                    nome = re.split(r'[\\/]', url.split('?')[0].split('#')[0].rstrip('/'))[-1] or 'index.html'
                    saida += [os.path.join(_desaspar(d), nome) for d in dirs] or [nome]
        return saida
    return [_desaspar(p).rstrip('/\\') + '/*' for p in pastas]


def decidir_escrito_do_motor_por_comando(comando, cwd, _profundidade=0, _incerta=None, _cita=None, ferramenta=None):
    """'deny' quando um comando da Bash, da PowerShell ou da Monitor grava o que so o motor grava em sugestoes/ (M7c,
    S3): redirecao, o destino de copia, movimento, troca de nome ou ligacao, os verbos que gravam o argumento (tee,
    Set-Content, Out-File, New-Item, touch, mkdir, sed -i, fsutil, link, cp -l), o codigo que grava arquivo com o
    caminho no comando e o codigo do motor que grava esses arquivos. O cd feito antes no mesmo comando muda a pasta dos
    caminhos relativos; o cd que o gancho nao acompanha (variavel, curinga, popd) deixa a pasta incerta, e o nome
    sozinho de um dos arquivos do motor passa a contar. O comando dentro de outro (bash -c, cmd /c) e conferido de
    novo. Ler e copiar dali para fora seguem.

    0.20.2 (nº224), classe 4: quando o comando nao cita escrito do motor, o codigo que grava e conferido por pedaco
    (_codigo_que_grava_por_pedaco), e a variavel literal do proprio comando se expande no cd e no destino da gravacao.
    Quando cita, a regra e a de antes, sem mudanca."""
    # as saidas abaixo tem a categoria de _protegido; a do codigo do motor e a do embrulho fundo sao globais
    # 0.20.2 (nº224): env -C e env --chdir trocam de pasta, como um cd
    comando = _sem_env_chdir(comando)
    if _profundidade == 0:
        # global: o codigo do motor que grava em sugestoes/
        if _codigo_do_motor_que_grava(comando):
            return 'deny'
        if _codigo_que_grava(comando):
            cita_motor = _cita_escrito_do_motor(comando)
            # 0.20.2 (nº224): sem escrito do motor citado, por pedaco; na duvida, a conferencia de antes
            por_pedaco = DUVIDA if cita_motor else _codigo_que_grava_por_pedaco(comando, cwd, ferramenta)
            if por_pedaco == 'deny':
                return 'deny'
            if por_pedaco == DUVIDA:
                variaveis = _variaveis_literais(comando)
                muda = bool(MUDA_DE_PASTA.search(comando))
                for c in candidatos(comando)[:LIMITE_DE_CANDIDATOS]:
                    if _protegido(_expandir_variaveis(c, variaveis), cwd, pelo_nome=True, cita=cita_motor,
                                  codigo=True, muda_de_pasta=muda):
                        return 'deny'
        # 0.20.2 (nº224): o codigo que grava com a pasta em sugestoes/ de um job (o cwd ou um cd literal) e negado. O
        # Claude escreve sugestoes.json so pela Write
        if _codigo_que_grava(comando) and _territorial():
            # com escrito do motor citado, so os cd literais (a regra de antes ja conta o nome montado)
            pastas = _pastas_por_onde_passa(comando, cwd, ferramenta, not _cita_escrito_do_motor(comando))
            if any(_sugestoes_de_job(p) for p in pastas):
                return 'deny'
            # o os.chdir do proprio codigo para sugestoes/ de um job conta igual
            if re.search(r'chdir\s*\(', comando) and any(
                    _cai_em_sugestoes_de_job(c, p) for c in candidatos(comando)[:LIMITE_DE_CANDIDATOS] for p in pastas):
                return 'deny'
        # 0.20.2 (nº224): o codigo que grava (ou o verbo que grava com o alvo montado ou vindo do pipe) com um caminho
        # literal dentro de um job (sugestoes/ inclusive) nega: dali o codigo monta o nome do escrito
        # ('pacote-'+'modelo.json', listdir, iterdir) ou sobe para o pai (dirname, .parent, Split-Path). O Claude grava
        # no job so pela Write
        if _territorial() and (_codigo_que_grava(comando) or _verbo_que_grava_montado(comando, ferramenta)):
            pastas = _pastas_por_onde_passa(comando, cwd, ferramenta, not _cita_escrito_do_motor(comando))
            if any(_cai_dentro_de_job(c, p) for c in candidatos(comando)[:LIMITE_DE_CANDIDATOS] for p in pastas):
                return 'deny'
        # 0.20.2 (nº224): no PowerShell, o bloco { } de if, foreach e & e aberto em pedacos
        if ferramenta == 'PowerShell':
            comando = _blocos_abertos(comando)
    cita =_cita_escrito_do_motor(comando) if _cita is None else _cita
    incerta = (not cwd) if _incerta is None else _incerta
    pasta = cwd
    # 0.20.2 (nº224): sem escrito do motor citado, a variavel literal se expande no cd e no destino. O cd por variavel so
    # vale nas condicoes de _cd_confiavel, e a pasta de antes dele segue conferida (o cd pode nao rodar)
    do_shell = _variaveis_do_shell(comando, ferramenta) if _profundidade == 0 and not cita else {}
    x = (lambda w: _expandir_no_shell(w, do_shell, ferramenta)) if do_shell else (lambda w: w)
    # 0.20.2 (nº224): a variavel literal atribuida em qualquer ponto ($(echo literal) e $T = 'literal' inclusive) vale
    # como leitura a mais do destino, junto da de antes
    # (com escrito do motor citado, a regra de antes ja conta o nome montado)
    extras = _variaveis_em_qualquer_ponto(comando, ferramenta) if _profundidade == 0 and not cita else {}
    expansores = [x] + [(lambda w, v=v: x(_expandir_no_shell(w, v, ferramenta))) for v in _combinacoes(extras)]
    antigas, mexeu = [], False

    def leituras(c):
        saida = []
        for e in expansores:
            v = e(c)
            if v not in saida:
                saida.append(v)
        return saida

    def protegido_aqui(c):
        return any(_protegido(v, p, incerta, cita) for v in leituras(c) for p in [pasta] + antigas)

    def apaga_aqui(c):
        return protegido_aqui(c) or any(_pasta_sugestoes_de_job(_absoluto(_desaspar(v), p))
                                        for v in leituras(c) for p in [pasta] + antigas
                                        if not NOME_MONTADO.search(v) and _territorial())

    partes, seps = _partir(comando)
    for n, segmento in enumerate(partes):
        no_pipe = n > 0 and seps[n - 1] == '|'
        for m in REDIRECAO.finditer(segmento):
            if protegido_aqui(m.group(1)):
                return 'deny'
        cruas = PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', segmento))
        palavras = [_desaspar(p) for p in cruas]
        i, verbo = _verbo(palavras)
        if do_shell and verbo not in VERBOS_DE_PASTA and not _antes_do_cd_inofensivo(segmento, i, verbo):
            mexeu = True
        if i is None:
            continue
        args, crus = palavras[i + 1:], cruas[i + 1:]
        livres = [c for a, c in zip(args, crus) if not _opcao(a)]
        # 0.20.2 (nº224): o verbo que grava, trunca ou apaga com o alvo vindo do pipe (Get-ChildItem | Clear-Content)
        # grava com curinga
        if no_pipe and (verbo in VERBOS_QUE_GRAVAM or verbo in VERBOS_QUE_APAGAM) and verbo not in ('tee', 'tee-object'):
            livres = livres + ['*']
        # 0.20.2 (nº224): os verbos que gravam fora da lista (tar e unzip que extraem, 7z x, Expand-Archive, perl e ruby
        # -i, python -m json.tool, curl e wget com saida em arquivo)
        if any(protegido_aqui(c) for c in _gravados_por_verbo(verbo, args, crus)):
            return 'deny'
        # 0.20.2 (nº224): apagar um escrito do motor (rm, del, Remove-Item...) ou a pasta sugestoes/ de um job
        if verbo in VERBOS_QUE_APAGAM:
            if any(apaga_aqui(c) for c in livres):
                return 'deny'
            continue
        if verbo in VERBOS_DE_PASTA:
            if not livres:
                pasta = os.path.expanduser('~')
            elif PASTA_MONTADA.search(livres[0]) or _desaspar(livres[0]) == '-':
                alvo = x(livres[0])
                destino = None
                if alvo != livres[0] and not PASTA_MONTADA.search(alvo) and '(' not in segmento and \
                        ')' not in segmento and len(livres) == 1:
                    destino = _cd_confiavel(alvo, pasta, cwd, comando, mexeu)
                if destino is None:
                    incerta = True
                else:
                    antigas.append(pasta)
                    pasta = destino
            else:
                pasta = _absoluto(_desaspar(livres[0]), pasta)
            continue
        if verbo in VERBOS_QUE_DESFAZEM_PASTA:
            incerta = True
            continue
        if verbo in VERBOS_QUE_EMBRULHAM or verbo == 'eval':
            # 0.20.2 (nº224): o eval le o resto como comando; o xargs tambem, e o texto que chega a ele pelo pipe conta
            # como argumento (sem texto conhecido, um curinga)
            if verbo == 'eval':
                dentro = ' '.join(crus)
            elif verbo == 'xargs':
                dentro = _comando_do_xargs(args, crus)
                if dentro and no_pipe:
                    dentro += ' ' + _texto_do_pipe(partes[n - 1])
            else:
                dentro = _comando_embrulhado(args)
            if _profundidade >= PROFUNDIDADE_DO_EMBRULHO:
                # global: o comando embrulhado fundo cita um escrito do motor
                if _cita_escrito_do_motor(dentro):
                    return 'deny'
            elif dentro and any(decidir_escrito_do_motor_por_comando(d, onde, _profundidade + 1, incerta,
                                                                    cita) == 'deny'
                                for d in leituras(dentro) for onde in [pasta] + antigas):
                return 'deny'
            continue
        liga = verbo in VERBOS_QUE_LIGAM_COM_OPCAO and any(OPCAO_DE_LIGACAO.match(a) for a in args)
        if liga or verbo in VERBOS_QUE_GRAVAM or (verbo == 'sed' and any(re.match(r'^-\w*i', a) for a in args)):
            if any(protegido_aqui(c) for c in livres):
                return 'deny'
            continue
        if verbo in VERBOS_DESTINO_NO_FIM and livres:
            for e in expansores:
                lv = [e(c) for c in livres]
                # 0.20.2 (nº224): o destino pela opcao, separado ou colado (--target-directory=, -Destination:, -tDIR)
                destinos = [e(d) for d in _destinos_por_opcao(verbo, args, crus)]
                destinos = destinos or [lv[-1]]
                fontes = [c for c in lv if c not in destinos]
                # 0.20.2 (nº224): mover ou trocar o nome de um escrito do motor tambem o apaga (a origem conta)
                if verbo in VERBOS_QUE_MOVEM and any(_protegido(f, p, incerta, cita) for f in fontes
                                                     for p in [pasta] + antigas):
                    return 'deny'
                for d in destinos:
                    if any(_protegido(d, p, incerta, cita) for p in [pasta] + antigas):
                        return 'deny'
                    d_limpo = _desaspar(d)
                    for onde in [pasta] + antigas:
                        d_abs = _absoluto(d_limpo, onde)
                        if os.path.isdir(d_abs) or d_limpo.endswith(('/', '\\')):
                            for f in fontes:
                                nome = re.split(r'[\\/]', _desaspar(f).rstrip('/\\'))[-1]
                                if nome and _protegido(os.path.join(d_abs, nome), onde):
                                    return 'deny'
    return None


def _absoluto(caminho, cwd):
    """O caminho como o sistema o abre: barras normalizadas, file:// e /c/ do Git Bash viram caminho do Windows,
    relativo ao cwd do evento."""
    c = caminho.strip().strip('\'"').replace('\\', '/')
    if c[:5].lower() == 'file:':
        # 0.20.2 (nº224): o %XX decodificado, o host local tirado (file://localhost/, file://127.0.0.1/) e o file:/ de
        # uma barra so, como em _Territorio._leituras
        r = HOST_LOCAL_DO_FILE.sub('', urllib.parse.unquote(c[5:]))
        if r.startswith('///'):
            r = r[2:]
        elif r.startswith('//'):
            r = r[2:]
        c = r[1:] if re.match(r'^/[A-Za-z]:', r) else r
    # 0.20.2 (nº224): sem o prefixo de caminho longo (\\?\C:\, \\?\UNC\servidor\c$\), como ja era com \\.\. Sem isso o
    # '?' do prefixo contava como curinga e o caminho do job passava
    c = _sem_prefixo_longo(c)
    if os.name == 'nt':
        m = re.match(r'^/([A-Za-z])/(.*)$', c)
        if m:
            c = '%s:/%s' % (m.group(1).upper(), m.group(2))
    c = os.path.expanduser(c)
    if not (os.path.isabs(c) or re.match(r'^[A-Za-z]:/', c)):
        c = os.path.join(cwd or os.getcwd(), c)
    return os.path.normpath(c)


# 0.20.2 (nº224): o prefixo de caminho longo, ja com barras normais: //?/UNC/servidor/compartilhamento/ e //?/ (o
# //./ do dispositivo tambem). O compartilhamento administrativo do host local (c$) vira a unidade (C:/)
PREFIXO_LONGO_UNC_NORMAL = re.compile(r'^//[?.]/UNC/([^/]+)/([^/]+)(?=/|$)', re.IGNORECASE)
PREFIXO_LONGO_NORMAL = re.compile(r'^//[?.]/(?=[A-Za-z]:)')
HOSTS_LOCAIS = ('localhost', '127.0.0.1', '.', '[::1]', '::1')


def _sem_prefixo_longo(caminho):
    """0.20.2 (nº224): o caminho (com barras /) sem o prefixo \\\\?\\ e \\\\?\\UNC\\. O caminho comum nao muda."""
    m = PREFIXO_LONGO_UNC_NORMAL.match(caminho)
    if m:
        servidor, comp = m.group(1).lower(), m.group(2)
        local = servidor in HOSTS_LOCAIS or servidor == os.environ.get('COMPUTERNAME', '').lower()
        if local and re.fullmatch(r'[A-Za-z]\$', comp):
            return comp[0].upper() + ':' + (caminho[m.end():] or '/')
        return '//%s/%s%s' % (m.group(1), comp, caminho[m.end():])
    return PREFIXO_LONGO_NORMAL.sub('', caminho)


def _sem_curinga(caminho):
    """A parte do caminho antes do primeiro segmento com curinga."""
    partes = re.split(r'[\\/]', caminho)
    fixas = []
    for p in partes:
        # 0.20.2 (nº224): o extglob da Bash (+(x), @(x), !(x)) tambem e curinga
        if re.search(r'[*?\[{]|[+@!]\(', p):
            break
        fixas.append(p)
    base = os.sep.join(fixas)
    if re.match(r'^[A-Za-z]:$', base):
        base += os.sep
    return base or os.sep


def _real(caminho):
    try:
        return os.path.realpath(caminho)
    except (OSError, ValueError):
        return caminho


def pasta_do_job(caminho):
    """A pasta do job que contem o caminho: sobe ate achar um estado.json; None fora de um job."""
    d = caminho
    while True:
        try:
            if os.path.isfile(os.path.join(d, ESTADO_DO_JOB)):
                return d
        except (OSError, ValueError):
            pass
        pai = os.path.dirname(d)
        if not pai or pai == d:
            return None
        d = pai


def _relativo(caminho, job):
    try:
        rel = os.path.relpath(caminho, job).replace('\\', '/')
    except ValueError:
        return None
    return '' if rel == '.' else rel


def _rel_permitido(rel):
    r = rel.lower()
    return r in PERMITIDOS_NO_JOB or r.startswith(PASTA_PERMITIDA_NO_JOB + '/')


def _contem_pasta_negada(raiz, profundidade=None):
    """Busca limitada de cima para baixo: True se ha um job (estado.json) abaixo da raiz.

    0.20.2 (nº224): o corte pelo limite segue sem negar. Como duvida, ele negaria toda busca recursiva que cita a raiz
    de uma unidade ('/' num padrao do grep, N3), porque o texto do dia a dia cita o Vapt. 0.20.2 (nº224): a
    profundidade (BUSCA_PROFUNDIDADE se None) pode ser dada; a duvida do curinga que nao desce usa a de antes."""
    profundidade = BUSCA_PROFUNDIDADE if profundidade is None else profundidade
    pilha, vistos = [(raiz, 0)], 0
    while pilha:
        d, nivel = pilha.pop(0)
        try:
            with os.scandir(d) as it:
                entradas = list(it)
        except (OSError, ValueError):
            continue
        for e in entradas:
            vistos += 1
            if vistos > BUSCA_LIMITE:
                return False
            nome = e.name.lower()
            try:
                if nome == ESTADO_DO_JOB and e.is_file():
                    return True
                if e.is_dir(follow_symlinks=False):
                    if nivel + 1 < profundidade and nome not in PASTAS_PULADAS:
                        pilha.append((e.path, nivel + 1))
            except OSError:
                continue
    return False


def _sugestoes_com_arquivo_negado(pasta, job):
    """True se ha, abaixo da pasta (dentro de sugestoes/), um arquivo fora da lista permitida (o de segredos)."""
    for raiz, _pastas, arquivos in os.walk(pasta):
        for nome in arquivos:
            p = os.path.join(raiz, nome)
            rel = _relativo(p, job)
            if rel is None or not _rel_permitido(rel) or _ligado(p):
                return True
    return False


def _ligado(caminho):
    """True se o arquivo tem mais de um nome (ligacao fisica): na lista permitida, pode ser o PSD ou a fonte do job com
    outro nome (revisao do P1). O realpath nao desfaz ligacao fisica."""
    try:
        return os.path.isfile(caminho) and os.stat(caminho).st_nlink > 1
    except (OSError, ValueError):
        return False


def _negado_pelo_nome(caminho):
    ultimo = re.split(r'[\\/]', caminho)[-1]
    return bool(EXTENSAO_NEGADA.search(ultimo))


def _expandir_curinga(alvo):
    """0.20.2 (nº224): os caminhos que o curinga alcanca, nome a nome (fnmatch, ocultos inclusive), com as chaves
    expandidas; None acima de LIMITE_DO_CURINGA nomes vistos (duvida)."""
    achados, vistos = [], 0
    for variante in _chaves(alvo):
        partes = re.split(r'[\\/]', variante)
        k = 0
        while k < len(partes) and not re.search(r'[*?\[]', partes[k]):
            k += 1
        base = os.sep.join(partes[:k])
        if re.match(r'^[A-Za-z]:$', base):
            base += os.sep
        atuais = [base or os.sep]
        for parte in partes[k:]:
            if not parte:
                continue
            novos = []
            for d in atuais:
                if not re.search(r'[*?\[]', parte):
                    p = os.path.join(d, parte)
                    if os.path.lexists(p):
                        novos.append(p)
                    continue
                try:
                    with os.scandir(d) as it:
                        nomes = [e.name for e in it]
                except (OSError, ValueError):
                    continue
                vistos += len(nomes)
                if vistos > LIMITE_DO_CURINGA:
                    return None
                novos += [os.path.join(d, n) for n in nomes if fnmatch.fnmatch(n, parte)]
            atuais = novos
        achados += atuais
        if len(achados) > LIMITE_DO_CURINGA:
            return None
    return achados


# 0.20.2 (nº224): o curinga que o fnmatch le diferente do shell e do Glob: [^...], as classes [[:...:]], o [!...] (no
# PowerShell, '!' e letra) e o extglob
CURINGA_QUE_O_FNMATCH_NAO_LE = re.compile(r'\[\^|\[\[[:=.]|\[!|[?*+@!]\(')


def _curinga_duvidoso(alvo, zero=False):
    """0.20.2 (nº224): True quando um segmento do caminho tem curinga que o fnmatch le diferente do shell
    (CURINGA_QUE_O_FNMATCH_NAO_LE; o extglob so com todo '(' depois de ? * + @ !), ou, com zero (o fnmatch nao achou
    nome), qualquer colchete. So conta o segmento com cara de caminho: sem aspas, espaco nem dois-pontos (codigo e o
    tipo do PowerShell, [IO.File]::, ficam de fora)."""
    for p in re.split(r'[\\/]', alvo):
        if not re.search(r'[\[(]', p) or re.search(r'[\'"\s]', p) or ':' in re.sub(r'\[[:=.]\w+[:=.]\]', '', p):
            continue
        if '(' in p and all(i > 0 and p[i - 1] in '?*+@!' for i, ch in enumerate(p) if ch == '('):
            return True
        if re.search(r'\[\^|\[\[[:=.]|\[!', p) or (zero and '[' in p):
            return True
    return False


def _curinga_no_job(alvo, cwd, busca, recursiva):
    """0.20.2 (nº224): True quando o curinga com a base fora de um job alcanca um caminho de job que o Claude nao le
    (cat testes/*/laudo/*). Cada nome achado dentro de um job passa por decidir_caminho; o achado fora de job fica como
    antes. O '**' e o estouro do limite contam como busca recursiva na base (duvida)."""
    base = _real(_sem_curinga(alvo))
    # 0.20.2 (nº224): o curinga que o fnmatch le diferente do shell ([^x], [[:alpha:]], extglob) e o que nao acha nome
    # nenhum sao duvida: a base e conferida como busca recursiva
    # (zero nomes so com colchete: com * e ? sozinhos o fnmatch acha tudo o que o shell acha, e mais)
    duvida = '**' in alvo or _curinga_duvidoso(alvo)
    achados = None if duvida else _expandir_curinga(alvo)
    if achados is None or (not achados and _curinga_duvidoso(alvo, zero=True)):
        # 0.20.2 (nº224): so o '**' desce fundo (BUSCA_PROFUNDIDADE); a duvida do curinga que nao desce fica com a
        # profundidade de antes
        fundo = BUSCA_PROFUNDIDADE if '**' in alvo else PROFUNDIDADE_DA_DUVIDA_DO_CURINGA
        return os.path.isdir(base) and _contem_pasta_negada(base, fundo)
    for p in achados:
        real = _real(p)
        job = pasta_do_job(real)
        if job is None:
            continue
        if busca == 'nomes' and _relativo(real, job) == '':
            continue  # a lista de nomes (Glob) mostra so o nome da pasta do job
        b = busca if busca == 'nomes' else ('conteudo' if os.path.isdir(real) else None)
        if decidir_caminho(p, cwd, busca=b, recursiva=recursiva, _expandir=False) == 'deny':
            return True
    return False


def decidir_caminho(caminho, cwd, busca=None, recursiva=False, _expandir=True):
    """'deny' ou None para um caminho pedido. busca None: ler o caminho; 'nomes': listar (Glob); 'conteudo': buscar
    no conteudo (Grep, grep -r, rg). recursiva: a busca desce nas pastas, e a pasta que contem um job e negada.

    Revisao de 30/11/2026: toda saida que nega aqui e territorial (extensao de PSD e de fonte, a pasta que
    contem um job e a leitura do job): na passada que so pesa as globais, a funcao devolve None."""
    if not _territorial():
        return None
    alvo = _absoluto(caminho, cwd)
    if _negado_pelo_nome(alvo):
        return 'deny'
    base = _sem_curinga(alvo)
    com_curinga = base != alvo
    real = _real(base)
    # revisao do P1: a ligacao simbolica (ou o nome curto 8.3) de nome inocente e conferida pelo alvo real
    if _negado_pelo_nome(real):
        return 'deny'
    job = pasta_do_job(real)
    if job is None:
        if busca and recursiva and os.path.isdir(real) and _contem_pasta_negada(real):
            return 'deny'
        # 0.20.2 (nº224): o curinga cuja base contem job e conferido pelos nomes que ele alcanca
        if com_curinga and _expandir and _curinga_no_job(alvo, cwd, busca, recursiva):
            return 'deny'
        return None
    rel = _relativo(real, job)
    if rel is None:
        return 'deny'
    if busca == 'conteudo' and os.path.isfile(real):
        busca = None
    if busca is None:
        if com_curinga:
            return None if rel.lower() == PASTA_PERMITIDA_NO_JOB or _rel_permitido(rel) else 'deny'
        return None if _rel_permitido(rel) and not _ligado(real) else 'deny'
    if rel.lower() == RAIZ_DE_BUSCA_NO_JOB or rel.lower().startswith(RAIZ_DE_BUSCA_NO_JOB + '/'):
        if busca == 'nomes':
            return None
        return 'deny' if os.path.isdir(real) and _sugestoes_com_arquivo_negado(real, job) else None
    return 'deny'


def _parece_caminho(texto, cwd, pela_existencia=True, campo=False):
    """True se o texto pode ser caminho: tem barra, curinga, letra de unidade, til ou extensao negada, ou (com
    pela_existencia) existe relativo ao cwd.

    0.20.2 (nº224): campo=True (o valor inteiro de um campo de arquivo de uma ferramenta que sobe) aceita o apostrofo
    (pasta d'agua) e o caminho com mais de 1000 caracteres (\\. repetido). O texto livre segue como antes."""
    t = texto.strip()
    if not t or t[0] in '-$%':
        return False
    if re.search(r'["<>|\n]' if campo else r'[\'"<>|\n]', t) or (len(t) > 1000 and not campo):
        return False
    if '://' in t and not t.lower().startswith('file://'):
        return False
    if re.match(r'^/[A-Za-z?]{1,2}(?::.*)?$', t):  # opcao do cmd (/s, /i, /c:x)
        return False
    if re.search(r'[\\/*?]', t) or re.match(r'^[A-Za-z]:', t) or EXTENSAO_NEGADA.search(t) or t.startswith('~'):
        return True
    if not pela_existencia:
        return False
    try:
        return os.path.exists(os.path.join(cwd or os.getcwd(), t))
    except (OSError, ValueError):
        return False


def candidatos(texto):
    """Os pedacos do texto que podem ser caminho: o que esta entre aspas e as palavras soltas."""
    achados = []
    citados = []
    for padrao in (r"'([^'\n]*)'", r'"([^"\n]*)"'):
        citados += [m.group(1) for m in re.finditer(padrao, texto)]
    achados += citados
    sem_aspas = re.sub(r"'[^'\n]*'|\"[^\"\n]*\"", ' ', texto)
    # revisao do P1: o que esta entre aspas tambem e partido em palavras ("$(<arquivo)", bash -c "cat arquivo"), e o
    # @ do curl (-F f=@arquivo, --data-binary @arquivo) sai da frente
    for parte in [sem_aspas] + citados:
        for t in re.split(r'[\s|;&<>(),=]+', parte):
            t = t.strip('{}[]`^').lstrip('@$')
            if t:
                achados.append(t)
    return [re.sub(r'^-\w+:(?!/)', '', a) for a in achados if a]


def _interpretador():
    dados = os.environ.get('CLAUDE_PLUGIN_DATA')
    if not dados:
        return None
    try:
        with open(os.path.join(dados, NOME_INTERPRETADOR), 'rb') as f:
            py = json.loads(f.read().decode('utf-8')).get('python')
    except (OSError, ValueError, AttributeError):
        return None
    return py if isinstance(py, str) and py else None


def _mesmo_arquivo(a, b):
    return os.path.normcase(os.path.normpath(a.replace('/', os.sep))) == \
        os.path.normcase(os.path.normpath(b.replace('/', os.sep)))


def comando_do_motor(comando):
    """True se o comando e so um job criar, trocar-entrada ou remover-entrada do motor pelo interpretador do
    interpretador.json, sem outro comando encadeado."""
    m = COMANDO_DO_MOTOR.match(comando)
    if not m:
        return False
    pedido = m.group('py').strip('\'"')
    py = _interpretador()
    if py:
        if not _mesmo_arquivo(pedido, py):
            return False
    elif os.environ.get('CLAUDE_PLUGIN_DATA') or not NOME_DE_PYTHON.fullmatch(re.split(r'[\\/]', pedido)[-1]):
        # sem CLAUDE_PLUGIN_DATA no processo do gancho, nao ha como conferir o interpretador: vale um com nome de python,
        # como antes da revisao do P1. Com a pasta de dados e sem um interpretador.json legivel, nada passa
        return False
    resto = comando[m.end('py'):]
    return not re.search(r'[|;&<>\n`]|\$\(', resto)


def motor_geral(comando):
    """True se o comando e so uma chamada do motor (python -m vapt ...), sem outro comando encadeado, pelo
    interpretador do interpretador.json ou por um interpretador com nome de python."""
    m = MOTOR_GERAL.match(comando)
    if not m:
        return False
    py = m.group('py').strip('\'"')
    certo = _interpretador()
    if not (NOME_DE_PYTHON.fullmatch(re.split(r'[\\/]', py)[-1]) or (certo and _mesmo_arquivo(py, certo))):
        return False
    return not re.search(r'[|;&<>\n`]|\$\(', comando[m.end():])


# 0.20.2 (nº224): onde a busca recursiva de um pedaco desce, pelo verbo dele (_raizes_da_busca)
VERBOS_DE_PADRAO = ('grep', 'egrep', 'fgrep', 'rg', 'ag', 'ack', 'findstr')
LETRAS_COM_VALOR_DO_GREP = 'ABCmefdDgtTjM'
LONGAS_COM_VALOR_DO_GREP = ('--context', '--after-context', '--before-context', '--max-count', '--regexp', '--file',
                            '--include', '--exclude', '--exclude-dir', '--glob', '--iglob', '--type', '--type-not',
                            '--threads', '--max-depth', '--maxdepth', '--label', '--binary-files', '--devices',
                            '--directories', '--encoding', '--max-filesize', '--sort', '--sortr', '--color',
                            '--colour')
VERBOS_DO_POWERSHELL = ('get-childitem', 'gci', 'copy-item', 'cpi', 'get-item', 'gi', 'remove-item', 'ri',
                        'move-item', 'mi')
APELIDOS_DO_POWERSHELL = ('ls', 'dir', 'cp', 'copy', 'rm', 'del', 'erase', 'rd', 'rmdir', 'mv', 'move')
OPCOES_COM_VALOR_DO_POWERSHELL = ('path', 'literalpath', 'filter', 'include', 'exclude', 'depth', 'attributes',
                                  'destination', 'erroraction', 'errorvariable', 'outvariable', 'outbuffer',
                                  'pipelinevariable', 'informationaction', 'informationvariable', 'warningaction',
                                  'warningvariable', 'ea', 'ev', 'ov', 'ob', 'pv', 'infa', 'iv', 'wa', 'wv')
# 0.20.2 (nº224), ajuste de N32: a listagem simples que nao herda o recursivo de outro pedaco
VERBOS_DE_LISTAGEM = ('ls', 'dir', 'get-childitem', 'gci', 'test-path')
FORMATADORES = ('select-object', 'select', 'sort-object', 'sort', 'format-table', 'ft', 'format-list', 'fl',
                'measure-object', 'measure', 'head', 'wc')
LIGACAO_ENTRE_PEDACOS = re.compile(r'[$%`<>@(){}*?\[]')
SAIDA_DE_ERRO_CALADA = re.compile(r'(?<=\s)2>\s*(?:\$null|/dev/null)(?![\w/])|'
                                  r'(?<=\s)-(?:ErrorAction|ea)\s+SilentlyContinue\b', re.IGNORECASE)


def _palavras_do_pedaco(segmento):
    """(palavras sem aspas, indice do verbo, verbo) do pedaco, sem as redirecoes."""
    palavras = _palavras(SO_A_REDIRECAO.sub(' ', segmento))
    i, verbo = _verbo(palavras)
    return palavras, i, verbo


def _raizes_da_busca(segmento, powershell, _profundidade=0):
    """0.20.2 (nº224): os argumentos que dizem onde a busca recursiva do pedaco desce (o padrao do grep e os valores
    das opcoes ficam de fora); None quando o gancho nao le o verbo (comando dentro de outro). 0.20.2 (nº224): o hifen
    Unicode conta como '-'."""
    palavras, i, verbo = _palavras_do_pedaco(_sem_hifen_unicode(segmento))
    if i is not None and verbo in VERBOS_QUE_EMBRULHAM and _profundidade < PROFUNDIDADE_DO_EMBRULHO:
        # 0.20.2 (nº224): o comando dentro de outro (cmd /c tree /f x, bash -c "find x") e lido pelo verbo dele
        dentro = _comando_embrulhado(palavras[i + 1:])
        return _raizes_da_busca(dentro, powershell, _profundidade + 1) if dentro.strip() else None
    if i is None or verbo in VERBOS_QUE_EMBRULHAM:
        return None
    args, pos = palavras[i + 1:], []
    estilo_ps = verbo in VERBOS_DO_POWERSHELL or (verbo in APELIDOS_DO_POWERSHELL and powershell)
    padrao_dado, k = False, 0
    while k < len(args):
        a = args[k]
        k += 1
        baixo = a.lower()
        if verbo == 'find':
            if a.startswith(('-', '(', '!')):
                break
            pos.append(a)
            continue
        if verbo == 'findstr' and a.startswith('/'):
            padrao_dado = padrao_dado or baixo.startswith(('/c:', '/g:'))
            continue
        if not a.startswith('-') or a == '-':
            if not (re.match(r'^/[A-Za-z?]{1,2}$', a)):  # opcao do cmd (dir /s, tree /f)
                pos.append(a)
            continue
        if estilo_ps:
            nome = baixo[1:].split(':')[0]
            if nome in ('path', 'literalpath', 'pspath', 'lp', 'p', 'pa', 'pat', 'li', 'lit') and ':' not in a:
                if k < len(args):
                    pos.append(args[k])
                k += 1
            elif ':' not in a and nome and any(v.startswith(nome) for v in OPCOES_COM_VALOR_DO_POWERSHELL):
                k += 1
            continue
        if verbo in VERBOS_DE_PADRAO:
            if a.startswith('--'):
                nome = baixo.split('=')[0]
                padrao_dado = padrao_dado or nome in ('--regexp', '--file', '--files')
                if '=' not in a and nome in LONGAS_COM_VALOR_DO_GREP:
                    k += 1
                continue
            letras = a[1:]
            for n, ch in enumerate(letras):
                if ch in LETRAS_COM_VALOR_DO_GREP:
                    padrao_dado = padrao_dado or ch in 'ef'
                    if n == len(letras) - 1:
                        k += 1
                    break
            continue
        if verbo in ('ls', 'dir', 'tree') and a in ('-I', '-w', '-T', '-L', '-P'):
            k += 1
    if verbo in VERBOS_DE_PADRAO and not padrao_dado:
        pos = pos[1:]
    return pos


def _tem_raiz_propria(segmento, pasta, powershell):
    """0.20.2 (nº224): True quando a busca recursiva do pedaco cita onde desce (um caminho que existe ou um curinga)."""
    raizes = _raizes_da_busca(segmento, powershell)
    if not raizes:
        return False
    for r in raizes:
        try:
            if CURINGA.search(r) or os.path.lexists(_absoluto(r, pasta)):
                return True
        except (OSError, ValueError):
            continue
    return False


def _listagens_isoladas(comando, pedacos, powershell):
    """0.20.2 (nº224), ajuste de N32: os indices dos pedacos de uma listagem simples (ls, dir, Get-ChildItem,
    Test-Path de pasta sem curinga, sem opcao recursiva, so com formatadores no pipe) que nao herdam o recursivo de
    outro pedaco. Vazio a menos que todas as condicoes valham: sem copia em arvore, xargs ou find -exec; sem variavel,
    subexpressao, %, curinga ou entrada por arquivo; e cada busca recursiva no proprio pipe, citando uma pasta que
    existe."""
    if COPIA_EM_ARVORE.search(comando) or LIGACAO_ENTRE_PEDACOS.search(SAIDA_DE_ERRO_CALADA.sub(' ', comando)):
        return set()
    partes, seps = _partir(comando)
    if len(partes) != len(pedacos):
        return set()
    pipes, atual = [], [0]
    for k, sep in enumerate(seps):
        if sep == '|':
            atual.append(k + 1)
        else:
            pipes.append(atual)
            atual = [k + 1]
    pipes.append(atual)
    isoladas = set()
    for pipe in pipes:
        if any(_busca_recursiva(pedacos[k][0], powershell) for k in pipe):
            for k in pipe:
                segmento, pasta = pedacos[k]
                if not _busca_recursiva(segmento, powershell):
                    continue
                raizes = _raizes_da_busca(segmento, powershell) or []
                if not any(not CURINGA.search(r) and os.path.isdir(_absoluto(r, pasta)) for r in raizes):
                    return set()
            continue
        _p, i, verbo = _palavras_do_pedaco(pedacos[pipe[0]][0])
        if i is None or verbo not in VERBOS_DE_LISTAGEM:
            continue
        # 0.20.2 (nº224): na duvida (caractere fora do ASCII, como o hifen Unicode), o pedaco nao vira isolado
        if any(ord(ch) > 127 for k in pipe for ch in pedacos[k][0]):
            continue
        resto_ok = True
        for k in pipe[1:]:
            palavras, j, v = _palavras_do_pedaco(pedacos[k][0])
            if j is None or v not in FORMATADORES or \
                    (v in ('select-object', 'select') and any(re.match(r'(?i)^-e', p) for p in palavras[j + 1:])):
                resto_ok = False
                break
        if resto_ok:
            isoladas.update(pipe)
    return isoladas


def decidir_leitura_por_comando(comando, cwd, ferramenta=None):
    """'deny' quando um comando da Bash ou da PowerShell cita um caminho que o Claude nao le.

    Desde a revisao do P1, com qualquer verbo: o gancho nao conhece todos os jeitos de ler (env cat, find -exec, jq,
    [IO.File]::ReadAllText, node -e), de copiar ou ligar (robocopy, mv, tar, ln, New-Item HardLink) nem de subir
    (curl -F @, Invoke-WebRequest -InFile). Todo caminho dentro de um job fora da lista permitida e negado. Fora de um
    job, PSD e fonte sao negados quando o arquivo existe, ou sempre com um verbo de leitura ou de envio. Com
    copia em arvore ou busca recursiva, a pasta que contem um job e negada. A chamada do
    motor sozinha passa pela regra do job (o motor decide o que sai, 7.6); PSD e fonte no argumento dela so nos tres
    comandos de entrada pelo interpretador do interpretador.json.

    0.20.2 (nº224): a busca recursiva no sentido largo (_busca_recursiva); o curinga que alcanca um job, com qualquer
    verbo; cada pedaco recursivo sem raiz propria confere a pasta em que roda; e a listagem simples isolada
    (_listagens_isoladas) nao herda o recursivo de outro pedaco."""
    if comando_do_motor(comando):
        return None
    do_motor = motor_geral(comando)
    if not do_motor and not _territorial():
        # na passada que so pesa as globais, sem o motor nenhuma saida daqui nega (todas vem de decidir_caminho); a
        # volta pelos candidatos so gastaria tempo (quarta rodada)
        return None
    powershell = ferramenta == 'PowerShell'
    leitura = bool(VERBO_DE_LEITURA.search(comando) or LEITURA_POR_CODIGO.search(comando) or
                   VERBO_DE_ENVIO.search(comando))
    recursiva = bool(_busca_recursiva(comando, powershell) or COPIA_EM_ARVORE.search(comando))
    # 0.20.2 (nº224): so a busca recursiva em codigo (os.walk, AllDirectories): conta na pasta citada, e o padrao com
    # curinga ('*', '*.json') nao desce a pasta da sessao
    so_no_codigo = recursiva and not (_busca_recursiva(comando, powershell, codigo=False) or
                                      COPIA_EM_ARVORE.search(comando))
    pasta_citada = False
    pasta_da_busca = None
    pedacos = _segmentos_com_pasta(comando, cwd)
    isoladas = _listagens_isoladas(comando, pedacos, powershell) if recursiva and not do_motor else set()
    conferidas = set()
    for n, (segmento, pasta) in enumerate(pedacos):
        # 0.20.2 (nº224): $PWD, $(pwd), ~+ e %CD% viram a pasta do pedaco
        segmento = _com_pasta_atual(segmento, pasta or os.getcwd())
        if pasta_da_busca is None and BUSCA_RECURSIVA.search(segmento):
            pasta_da_busca = pasta
        recursiva_aqui = recursiva and n not in isoladas
        # 0.20.2 (nº224): o pedaco recursivo sem raiz propria desce a pasta em que roda (a busca em codigo conta so na
        # pasta citada)
        if not do_motor and _busca_recursiva(segmento, powershell, codigo=False) and \
                not _tem_raiz_propria(segmento, pasta, powershell):
            raiz = pasta or os.getcwd()
            if raiz not in conferidas and decidir_caminho(raiz, raiz, busca='conteudo', recursiva=True) == 'deny':
                return 'deny'
            conferidas.add(raiz)
        cands = candidatos(segmento)
        # 0.20.2 (nº224): a palavra do shell com curinga ou chaves, inteira ("<pasta>/"*/laudo/*, testes/{a,b}/laudo),
        # tambem e candidata
        if not do_motor:
            cands += [w for w in _palavras(SO_A_REDIRECAO.sub(' ', segmento))
                      if (CURINGA.search(w) or re.search(r'\{[^{}]*,[^{}]*\}', w) or
                          CURINGA_QUE_O_FNMATCH_NAO_LE.search(w)) and w not in cands]
            # 0.20.2 (nº224): toda palavra do shell tambem como o shell a entrega (aspas do meio, escape da Bash, crase
            # do PowerShell, ^ do cmd): testes/J"1"/laudo, tes\tes/J1, J`1. So soma candidatos; a leitura de antes fica
            cands += [v for v in _palavras_como_o_shell_le(segmento, powershell) if v not in cands]
            # 0.20.2 (nº224): a busca recursiva em codigo sem pasta literal propria (Path().rglob, os.walk(os.getcwd()),
            # GetFiles([Environment]::CurrentDirectory, ..., AllDirectories)) desce a pasta em que roda
            if BUSCA_RECURSIVA_NO_CODIGO.search(segmento):
                raiz = pasta or os.getcwd()
                if raiz not in conferidas and (PASTA_ATUAL_NO_CODIGO.search(segmento) or
                                              not _cita_pasta_propria(cands, raiz)):
                    if decidir_caminho(raiz, raiz, busca='conteudo', recursiva=True) == 'deny':
                        return 'deny'
                    conferidas.add(raiz)
        for c in cands:
            if not _parece_caminho(c, pasta):
                continue
            alvo = _absoluto(c, pasta)
            base = _sem_curinga(alvo)
            com_curinga = base != alvo
            real = _real(base)
            recursiva_aqui = recursiva and n not in isoladas and not (so_no_codigo and com_curinga)
            if do_motor:
                # global: o comando do motor com PSD ou fonte fora dos tres comandos de entrada. As outras
                # saidas desta funcao vem de decidir_caminho (territoriais)
                if _negado_pelo_nome(alvo) or _negado_pelo_nome(real):
                    return 'deny'
                continue
            e_pasta = os.path.isdir(real)
            pasta_citada = pasta_citada or e_pasta
            no_job = pasta_do_job(real) is not None
            if not (leitura or no_job):
                # sem verbo de leitura e fora de um job: so o arquivo que existe (git diff -- "*.psd" segue). 0.20.2
                # (nº224): o curinga que alcanca um job conta como o caminho no job (ls testes/*/laudo)
                if com_curinga:
                    if recursiva_aqui and e_pasta and _contem_pasta_negada(real):
                        return 'deny'
                    if _curinga_no_job(alvo, pasta, None, recursiva_aqui):
                        return 'deny'
                    continue
                if not os.path.lexists(alvo):
                    continue
            busca = 'conteudo' if (e_pasta or com_curinga) and (no_job or recursiva_aqui) else None
            if decidir_caminho(c, pasta, busca=busca, recursiva=recursiva_aqui) == 'deny':
                return 'deny'
    if not do_motor and recursiva and not pasta_citada and BUSCA_RECURSIVA.search(comando):
        raiz = pasta_da_busca or cwd or os.getcwd()
        return decidir_caminho(raiz, raiz, busca='conteudo', recursiva=True)
    return None


# 0.20.2 (nº224): a pasta atual no codigo (Path(), Path('.'), Path.cwd(), os.curdir, os.getcwd(), '.',
# [Environment]::CurrentDirectory, Get-Location, $PWD, process.cwd(), GetCurrentDirectory())
PASTA_ATUAL_NO_CODIGO = re.compile(
    r'\bPath\s*\(\s*(?:[rRbBuUfF]{0,2}([\'"])\.?[\\/]?\1\s*)?\)|\bPath\s*\.\s*cwd\s*\(|\bos\s*\.\s*curdir\b|'
    r'\bgetcwdb?\s*\(|\[\s*(?:System\s*\.\s*)?Environment\s*\]\s*::\s*CurrentDirectory|\bGet-Location\b|'
    r'\$PWD\b|\bprocess\s*\.\s*cwd\s*\(|GetCurrentDirectory\s*\(|([\'"])\.[\\/]?\2', re.IGNORECASE)


def _cita_pasta_propria(cands, pasta):
    """0.20.2 (nº224): True quando algum candidato e uma pasta que existe, fora a propria pasta do pedaco (o curinga
    conta pela parte fixa: src/**/*.py desce so src)."""
    try:
        aqui = os.path.normcase(_real(pasta))
    except (OSError, ValueError):
        return False
    for c in cands:
        try:
            if not _parece_caminho(c, pasta):
                continue
            base = _real(_sem_curinga(_absoluto(c, pasta)))
            if os.path.isdir(base) and os.path.normcase(base) != aqui:
                return True
        except (OSError, ValueError):
            continue
    return False


def _como_a_bash_le(palavra):
    """0.20.2 (nº224): a palavra como a Bash a entrega: sem as aspas, e a barra invertida fora das aspas simples tira o
    escape do caractere seguinte (dentro das aspas duplas, so antes de $, crase, aspas, barra e quebra de linha)."""
    saida, aspa, k = [], None, 0
    while k < len(palavra):
        ch = palavra[k]
        seguinte = palavra[k + 1] if k + 1 < len(palavra) else ''
        if aspa == "'":
            if ch == "'":
                aspa = None
            else:
                saida.append(ch)
        elif aspa == '"':
            if ch == '"':
                aspa = None
            elif ch == '\\' and seguinte and seguinte in '$`"\\\n':
                saida.append(seguinte)
                k += 1
            else:
                saida.append(ch)
        elif ch in '\'"':
            aspa = ch
        elif ch == '\\':
            if seguinte:
                saida.append(seguinte)
                k += 1
        else:
            saida.append(ch)
        k += 1
    return ''.join(saida)


def _palavras_como_o_shell_le(segmento, powershell):
    """0.20.2 (nº224): as leituras a mais de cada palavra do pedaco, como o shell da ferramenta a entrega: sem as aspas
    (as do meio juntam) e sem a crase do PowerShell (_desaspar); na Bash, sem a barra de escape fora das aspas; com ^,
    sem o escape do cmd. So as que mudam a palavra."""
    saida = []
    for crua in PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', segmento)):
        if not re.search(r'[\'"`\\^]', crua):
            continue
        leituras = [_desaspar(crua)]
        if not powershell and '\\' in crua:
            leituras.append(_como_a_bash_le(crua))
        if '^' in crua:
            leituras += [re.sub(r'\^(.)', r'\1', v) for v in list(leituras)]
        for v in leituras:
            if v and v != crua and v not in saida:
                saida.append(v)
    return saida


def _segmentos_com_pasta(comando, cwd):
    """Cada comando encadeado com a pasta em que ele roda (revisao de 23/11/2026): o cd literal feito antes no mesmo
    comando (cd, chdir, pushd, Set-Location, sl, Push-Location) muda a pasta dos caminhos relativos dos comandos
    seguintes. O alvo do cd e conferido como caminho no proprio segmento, pela pasta de antes. O cd que o gancho nao
    acompanha (variavel, curinga, chaves, cd -, popd, cd sem argumento) volta a pasta do evento, a conferencia de antes
    desta revisao. Sem isso, "cd <repo> && grep -r x ." era conferido contra o cwd do evento.

    0.20.2 (nº224): o cd que pode nao rodar (pasta que nao existe, depois de ||, num pipe, entre parenteses ou em &)
    deixa a pasta incerta: os pedacos seguintes saem uma vez para cada pasta possivel, a de antes e a de depois."""
    partes, seps = _partir(comando)
    pastas = [cwd]
    saida = []
    for k, segmento in enumerate(partes):
        for pasta in pastas:
            saida.append((segmento, pasta))
        cruas = PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', segmento))
        palavras = [_desaspar(p) for p in cruas]
        i, verbo = _verbo(palavras)
        if i is None:
            continue
        if verbo in VERBOS_QUE_DESFAZEM_PASTA:
            pastas = [cwd]
            continue
        if verbo not in VERBOS_DE_PASTA + ('push-location',):
            continue
        livres = [c for a, c in zip(palavras[i + 1:], cruas[i + 1:]) if not _opcao(a)]
        if not livres or PASTA_MONTADA.search(livres[0]) or _desaspar(livres[0]) == '-':
            pastas = [cwd]
            continue
        antes = seps[k - 1] if k > 0 else ''
        depois = seps[k] if k < len(seps) else ''
        incerto = '||' in seps[:k] or antes == '|' or depois in ('|', '&') or '(' in segmento or ')' in segmento
        novas = []
        for pasta in pastas:
            try:
                destino = _absoluto(_desaspar(livres[0]), pasta)
            except (OSError, ValueError):
                destino = cwd
            if incerto or not os.path.isdir(destino):
                novas.append(pasta)
            novas.append(destino)
        pastas = list(dict.fromkeys(novas))[-LIMITE_DE_PASTAS_INCERTAS:]
    return saida


LIMITE_DE_PASTAS_INCERTAS = 8  # numero-neutro: so limita o tempo do gancho


# 0.20.2 (nº224): a pasta atual por variavel do shell na frente do caminho ($PWD, ${PWD}, $(pwd), crase pwd, ~+, %CD%,
# $PWD.Path e (Get-Location) do PowerShell). Trocada pela pasta do pedaco antes de conferir
PASTA_ATUAL_DO_SHELL = re.compile(
    r'\$\(\s*\$(?:env:)?PWD(?:\.Path)?\s*\)|\$\{(?:env:)?PWD\}(?:\.Path)?|\$(?:env:)?PWD\b(?:\.Path)?|'
    r'\$\(\s*(?:pwd|Get-Location|gl)(?:\s+-[LP])?\s*\)(?:\.Path)?|`\s*pwd(?:\s+-[LP])?\s*`|'
    r'\(\s*(?:pwd|Get-Location|gl)\s*\)\.Path|'
    r'(?<![^\s=:\'"(])~\+(?=[\\/\s\'")]|$)|%CD%', re.IGNORECASE)


def _com_pasta_atual(texto, pasta):
    """0.20.2 (nº224): o texto com a pasta atual por variavel do shell (PASTA_ATUAL_DO_SHELL) trocada pela pasta."""
    if not pasta or not re.search(r'pwd|~\+|%cd%|location', texto, re.IGNORECASE):
        return texto
    valor = pasta.replace('\\', '/')
    return PASTA_ATUAL_DO_SHELL.sub(lambda _m: valor, texto)


def decidir_leitura(ferramenta, entrada, cwd):
    """Read, Glob e Grep pelo que a 7.4 permite."""
    if ferramenta == 'Read':
        caminho = str(entrada.get('file_path') or entrada.get('notebook_path') or '')
        return decidir_caminho(caminho, cwd) if caminho else None
    if ferramenta == 'Glob':
        padrao = str(entrada.get('pattern') or '')
        raiz = str(entrada.get('path') or cwd or os.getcwd())
        alvo = padrao if re.match(r'^(?:[A-Za-z]:)?[\\/]', padrao) else os.path.join(raiz, padrao)
        return decidir_caminho(alvo, cwd, busca='nomes', recursiva='**' in padrao)
    if ferramenta == 'Grep':
        filtro = str(entrada.get('glob') or '')
        # territorial: a extensao negada no filtro (as outras saidas vem de decidir_caminho, territoriais)
        if EXTENSAO_NEGADA.search(filtro) and _territorial():
            return 'deny'
        raiz = str(entrada.get('path') or cwd or os.getcwd())
        return decidir_caminho(raiz, cwd, busca='conteudo', recursiva=True)
    return None


def _textos(valor):
    if isinstance(valor, dict):
        for k, v in valor.items():
            yield str(k)
            yield from _textos(v)
    elif isinstance(valor, (list, tuple)):
        for v in valor:
            yield from _textos(v)
    elif valor is not None:
        yield str(valor)


# 0.20.2 (nº224): os campos de arquivo de uma ferramenta que sobe ou abre (conferidos antes do texto livre), a URL file:
# e o orcamento proprio desses campos
CAMPOS_DE_ARQUIVO = ('path', 'paths', 'file', 'files', 'filepath', 'filepaths', 'file_path', 'file_paths', 'url',
                     'uri', 'root', 'dir', 'folder', 'localpath', 'localdir')
URL_FILE = re.compile(r'file:[^\s"\'<>]*', re.IGNORECASE)
LIMITE_DE_CAMPOS_DE_ARQUIVO = 500  # numero-neutro: so limita o tempo do gancho
# 0.20.2 (nº224): o view-source: na frente da URL (o navegador abre o file:// de dentro)
VIEW_SOURCE = re.compile(r'^\s*(?:view-source\s*:\s*)+', re.IGNORECASE)


def _sem_view_source(texto):
    return VIEW_SOURCE.sub('', texto)


def _destinos_de_saida(entrada):
    """0.20.2 (nº224): os arquivos que o out_dir grava (Artifact read, ArtifactData get): <out_dir>/<path> e
    <out_dir>/<collection>/<doc_id>.json (com e sem .json, e o doc_id sozinho). Sem nome conhecido, <out_dir>/*."""
    out = entrada.get('out_dir')
    if not isinstance(out, str) or not out.strip():
        return []
    nomes = []
    for campo in ('path', 'paths'):
        v = entrada.get(campo)
        for t in (v if isinstance(v, (list, tuple)) else [v]):
            if isinstance(t, str) and t.strip():
                nomes.append(t.strip())
    col, doc = entrada.get('collection'), entrada.get('doc_id')
    col = col.strip() if isinstance(col, str) else ''
    doc = doc.strip() if isinstance(doc, str) else ''
    if doc:
        for nome in (doc + '.json', doc):
            nomes += [col + '/' + nome, nome] if col else [nome]
    elif col:
        nomes.append(col + '/*')
    if not nomes:
        nomes.append('*')
    base = out.strip().rstrip('\\/')
    return [base + '/' + n.lstrip('\\/') for n in nomes]


def _destino_negado(caminho, cwd):
    """0.20.2 (nº224): True quando o destino de gravacao de uma ferramenta que sobe cai na pasta do DA, num arquivo do job
    que o Claude nao le (decidir_caminho) ou num escrito do motor. Territorial."""
    try:
        alvo = _absoluto(caminho, cwd)
    except (OSError, ValueError):
        return True
    for a in (alvo, _real(_sem_curinga(alvo))):
        if ARQUIVOS_DO_DA.search(_caminhos(a)) or _na_pasta_do_da(os.path.dirname(a)) or _na_pasta_do_da(a):
            return True
    if decidir_escrito_do_motor_por_arquivo(alvo, cwd) == 'deny':
        return True
    return decidir_caminho(alvo, cwd) == 'deny'


def _valores_de_arquivo(valor, no_campo=False):
    """0.20.2 (nº224): os textos que estao num campo de arquivo (CAMPOS_DE_ARQUIVO, sem caixa), em qualquer nivel da
    entrada."""
    if isinstance(valor, dict):
        for k, v in valor.items():
            yield from _valores_de_arquivo(v, no_campo or str(k).lower() in CAMPOS_DE_ARQUIVO)
    elif isinstance(valor, (list, tuple)):
        for v in valor:
            yield from _valores_de_arquivo(v, no_campo)
    elif no_campo and isinstance(valor, str) and valor.strip():
        yield valor


def decidir_envio(entrada, cwd):
    """'deny' quando a ferramenta que sobe arquivo ou age sem o DA cita PSD, fonte ou uma pasta do job que o Claude nao
    le.

    Revisao de 30/11/2026: toda saida que nega aqui e territorial (TEXTO_QUE_SOBE, a extensao e os caminhos, por
    decidir_caminho): na passada que so pesa as globais, a funcao devolve None."""
    if not _territorial():
        return None
    texto = _texto_da_entrada(entrada)
    # 0.20.2 (nº224): a URL file: com o %XX decodificado tambem e conferida (file:///<job>/%72ender)
    decodificado = URL_FILE.sub(lambda m: urllib.parse.unquote(m.group(0)), texto)
    for t in (texto, _caminhos(texto), decodificado, _caminhos(decodificado)):
        if EXTENSAO_NEGADA.search(t) or TEXTO_QUE_SOBE.search(t):
            return 'deny'
    # revisao do P1: o root do Artifact (e de qualquer ferramenta que o traga) e mais uma base dos caminhos relativos, e a
    # pasta citada e conferida inteira (uma ferramenta que sobe pasta leva o job junto)
    bases = [cwd]
    # 0.20.2 (nº224): o localDir do DesignSync tambem e base
    for campo in ('root', 'localDir'):
        root = entrada.get(campo)
        if isinstance(root, str) and root.strip():
            bases.append(_absoluto(root, cwd))
    # 0.20.2 (nº224): o out_dir grava <out_dir>/<path> (Artifact read) e <out_dir>/<collection>/<doc_id>.json
    # (ArtifactData get): o destino e conferido como gravacao
    for destino in _destinos_de_saida(entrada):
        if _destino_negado(destino, cwd):
            return 'deny'
    # 0.20.2 (nº224): os campos de arquivo primeiro, com orcamento proprio; o estouro nega (enchimento antes do caminho
    # do job). Repetidos contam uma vez. O texto livre segue com o orcamento de antes
    valores = list(dict.fromkeys(_sem_view_source(v) for v in _valores_de_arquivo(entrada)))
    if len(valores) * len(bases) > LIMITE_DE_CAMPOS_DE_ARQUIVO:
        return 'deny'
    for c in valores:
        for base in bases:
            # 0.20.2 (nº224): o valor inteiro do campo, com apostrofo ou com mais de 1000 caracteres, tambem
            if not _parece_caminho(c, base, pela_existencia=True, campo=True):
                continue
            busca = 'conteudo' if os.path.isdir(_real(_sem_curinga(_absoluto(c, base)))) else None
            if decidir_caminho(c, base, busca=busca, recursiva=True) == 'deny':
                return 'deny'
    conferidos = 0
    for s in _textos(entrada):
        # revisao de 23/11/2026: o valor inteiro de um campo conta como caminho quando existe ({"folder": "testes"});
        # a palavra solta tirada de um texto livre so com barra, unidade, til, curinga ou extensao negada. Sem isso, o
        # texto "rodar os testes" numa ferramenta do app era negado porque havia uma pasta testes/ com jobs no cwd
        for c, inteiro in [(s, True)] + [(p, False) for p in candidatos(s)]:
            c = _sem_view_source(c)
            for base in bases:
                if conferidos >= LIMITE_DE_CANDIDATOS:
                    return None
                if not _parece_caminho(c, base, pela_existencia=inteiro):
                    continue
                conferidos += 1
                busca = 'conteudo' if os.path.isdir(_real(_sem_curinga(_absoluto(c, base)))) else None
                if decidir_caminho(c, base, busca=busca, recursiva=True) == 'deny':
                    return 'deny'
    return None


def _caminhos(texto):
    """Barras para /, sem /./, sem // e sem segmento/.. (o Windows resolve o .. pelo texto do caminho)."""
    s = texto.replace('\\', '/')
    while True:
        novo = re.sub(r'(?<=[^/:])/{2,}', '/', re.sub(r'/\.(?=/)', '', s))
        novo = re.sub(r'(^|/)(?!\.\.(?:/|$))[^/\s|;&<>,{}]+/\.\.(?:/|$)', r'\1', novo)
        if novo == s:
            return s
        s = novo


def normalizar(comando):
    """O comando como o shell o le, para o casamento: sem aspas, sem o escape do cmd (^) e do PowerShell (`), e com os
    caminhos normalizados (_caminhos)."""
    return _caminhos(re.sub('[\'"^`]', '', comando))


def decidir_painel(entrada, cwd_da_sessao=None):
    """'deny' sempre (decisoes-v1.md, 160): o comando do painel roda no shell do DA, e o texto dele nao diz o que ele
    faz."""
    return 'deny'


def _texto_da_entrada(entrada):
    try:
        return json.dumps(entrada, ensure_ascii=False)
    except (TypeError, ValueError):
        return str(entrada)


def decidir_navegador(entrada):
    """'deny' quando a ferramenta de navegador ou de rede pede as rotas da tela, mexe no cookie dela ou cita o
    perfil."""
    texto = _texto_da_entrada(entrada)
    for t in (texto, _caminhos(texto)):
        # global: as rotas, o cookie, o perfil e o CSRF da tela (ROTA_DA_TELA de qualquer projeto no loopback fica
        # negada em qualquer lugar, por enquanto: decisao do Duda de 30/11/2026)
        if ROTA_DA_TELA.search(t) or COOKIE_DA_TELA.search(t) or PERFIL_DA_TELA.search(t) or CSRF_DA_TELA.search(t):
            return 'deny'
    return None


# decidir_marca_por_arquivo, decidir_marca_por_comando e _caminho_cai_em_marcas sairam com a regra de marcas na 0.20.1
# (nº213, 3; nº223)


def _decidir_pelas_regras(evento):
    """('deny', motivo) ou (None, None) pelas regras, sem o filtro do territorio (revisao de 30/11/2026). Na passada
    que so pesa as globais (_SO_AS_GLOBAIS), as saidas territoriais nao negam."""
    ferramenta = evento.get('tool_name') or ''
    entrada = evento.get('tool_input') or {}
    if not isinstance(entrada, dict):
        entrada = {'valor': entrada}
    cwd = evento.get('cwd') or None
    # 0.20.2 (nº224), classe 1: as tres caixas do app, pelo nome exato, ficam fora das travas (dentro de job tambem)
    if isinstance(ferramenta, str) and ferramenta in CAIXAS_DO_APP:
        return (None, None)
    # global: o painel, sempre (decisoes-v1.md, 160)
    if ferramenta in FERRAMENTAS_DO_PAINEL:
        return (decidir_painel(entrada, cwd), MOTIVO_PAINEL)
    if ferramenta.startswith(PREFIXOS_DE_NAVEGADOR) or ferramenta in FERRAMENTAS_DE_REDE:
        if decidir_navegador(entrada) == 'deny':
            return ('deny', MOTIVO)
    if ferramenta.startswith(PREFIXO_MCP) or ferramenta in FERRAMENTAS_QUE_SOBEM:
        return ('deny', MOTIVO_LEITURA) if decidir_envio(entrada, cwd) == 'deny' else (None, None)
    if ferramenta in FERRAMENTAS_DE_LEITURA:
        for campo in CAMPOS_DE_LEITURA:
            # global: o perfil da tela
            if PERFIL_DA_TELA.search(_caminhos(str(entrada.get(campo) or ''))):
                return ('deny', MOTIVO)
        return ('deny', MOTIVO_LEITURA) if decidir_leitura(ferramenta, entrada, cwd) == 'deny' else (None, None)
    if ferramenta in FERRAMENTAS_DE_COMANDO:
        bruto = str(entrada.get('command') or '')
        # 0.20.2 (nº224): a variavel literal atribuida em qualquer ponto do comando, expandida, e mais uma leitura do
        # comando para a pasta do DA e para a leitura (X=testes; cp x $X/J1/briefing/)
        variantes = [bruto] + _comandos_com_variaveis(bruto, ferramenta)
        # 0.20.2 (nº224): a pasta atual por variavel do shell ($PWD, ~+, %CD%) trocada pelo cwd e mais uma leitura do
        # destino (a leitura troca pela pasta de cada pedaco)
        com_pasta = _com_pasta_atual(bruto, cwd)
        if _decidir_comando(bruto, ferramenta) == 'deny' or \
                any(decidir_pasta_do_da_por_comando(v, cwd, ferramenta) == 'deny'
                    for v in variantes + ([com_pasta] if com_pasta != bruto else [])):
            return ('deny', MOTIVO)
        if any(decidir_leitura_por_comando(v, cwd, ferramenta) == 'deny' for v in variantes):
            return ('deny', MOTIVO_LEITURA)
        if any(decidir_escrito_do_motor_por_comando(v, cwd, ferramenta=ferramenta) == 'deny'
               for v in [bruto] + ([com_pasta] if com_pasta != bruto else [])):
            return ('deny', MOTIVO_SUGESTOES)
        return (None, None)
    if ferramenta in FERRAMENTAS_DE_ARQUIVO:
        caminho = str(entrada.get('file_path') or entrada.get('notebook_path') or '')
        # territorial: as pastas e os arquivos do DA de nome comum e o estado.json; global: os nomes proprios do DA e o
        # perfil da tela
        if (ARQUIVOS_DO_DA.search(_caminhos(caminho)) and
                (NOMES_PROPRIOS_DO_DA.search(_caminhos(caminho)) or _territorial())) or \
                PERFIL_DA_TELA.search(_caminhos(caminho)):
            return ('deny', MOTIVO)
        if decidir_escrito_do_motor_por_arquivo(caminho, cwd) == 'deny':
            return ('deny', MOTIVO_SUGESTOES)
    return (None, None)


def decidir_com_motivo(evento):
    """('deny', motivo) ou (None, None). Revisao de 30/11/2026 (escopo do gancho): a decisao das regras
    (_decidir_pelas_regras) passa por um filtro de saida. Se ela nao nega, None. Se nega, uma segunda passada pesa so as
    saidas globais; a saida territorial so nega com evidencia de territorio (_Territorio), e entao a decisao e a das
    regras, intacta. Sem evidencia, fica a da passada global (ou None)."""
    decisao, motivo = _decidir_pelas_regras(evento)
    if decisao != 'deny':
        return (None, None)
    _SO_AS_GLOBAIS[0] = True
    try:
        so_global = _decidir_pelas_regras(evento)
    finally:
        _SO_AS_GLOBAIS[0] = False
    if so_global == (decisao, motivo) or _Territorio(evento).tem_evidencia():
        return (decisao, motivo)
    return so_global if so_global[0] == 'deny' else (None, None)


# revisao de seguranca do 0.9.1: as pastas inteiras do DA (briefing, derivacao, entrega) num comando que grava, pelo
# cwd do evento ou por um caminho que termina nelas, sem a barra do fim (cd <job>/briefing && echo > x.json, cp x.json
# <job>/briefing, Copy-Item -Destination <job>\briefing). O codigo-fonte do pacote (vapt/<pasta>) e as skills ficam
# de fora, como em ARQUIVOS_DO_DA
# 0.18.0: vapt e skills so como pasta inteira; a pasta do job padrao, output-vapt, termina em "vapt" e continua negada
PASTA_INTEIRA_DO_DA = re.compile(r'(?:^|/)(?<!/vapt/)(?<!^vapt/)(?<!/skills/)(?<!^skills/)'
                                 r'(?:briefing|derivacao|entrega)[.\s]*(?:/|$)', re.IGNORECASE)
MUDA_DE_PASTA = re.compile(r'(?<![\w-])(?:cd|chdir|pushd|sl|Set-Location|Push-Location)(?![\w-])', re.IGNORECASE)


def _na_pasta_do_da(caminho):
    return bool(PASTA_INTEIRA_DO_DA.search(caminho.replace('\\', '/')))


# ------------------------------------------------------------------ 0.20.2 (nº224), classe 2: as palavras do DA
# A palavra briefing, derivacao ou entrega numa mensagem nao e pasta. Perde as palavras so o texto em posicao de
# mensagem (git commit/tag -m, gh --title e --body, pytest -k), entre aspas e numa linha so, e o corpo de heredoc que
# vira mensagem (git commit, tag ou notes -F -, gh --body-file -) ou arquivo (cat > arquivo, sem uso depois). So com
# todo pedaco sossegado (nada roda o texto); na duvida, o comando inteiro, como antes
# os verbos que gravam e o portao da regra nao conhecia
VERBOS_QUE_GRAVAM_NA_PASTA = re.compile(
    r'(?<![\w.-])(?:install|rsync|touch|dd|tar|unzip|ln|robocopy|xcopy)(?:\.exe)?(?![\w.-])|'
    r'(?<![\w.-])git(?:\.exe)?(?![\w.-])[^|;&\n]{0,300}?(?<![\w.-])(?:restore|apply|checkout|switch|reset|stash|merge|'
    r'pull|cherry-pick|revert|rebase)(?![\w.-])', re.IGNORECASE)
# a escrita da regra: a de ESCRITA, com "remove" fora de move (Remove-Item e os.remove contam)
ESCRITA_NA_PASTA_DO_DA = re.compile(r'>|\btee\b|Set-Content|Out-File|Add-Content|\bcp\b|\bmv\b|copy|(?<!re)move|'
                                    r'New-Item|\bsed\s+-i|write_text|write_bytes|open\s*\(|'
                                    r'os\s*\.\s*(?:replace|rename|link|symlink|remove)|shutil\s*\.|Rename-Item|'
                                    r'\bren\b|\brename\b|Move-Item|Copy-Item|Remove-Item|--saida|'
                                    # 0.20.2 (nº224): truncar grava (os.truncate, ftruncate, truncate, Clear-Content)
                                    r'truncate|Clear-Content|\bclc\b', re.IGNORECASE)
# o open() so de leitura (sem modo, ou r, rb, rt, com encoding, errors e newline literais) nao grava
_ARGUMENTO_DO_OPEN = r'(?:[^(),\'"\n]|\'[^\'\n]*\'|"[^"\n]*"|\([^()\n]*\))+'
_MODO_DE_LEITURA = r'(?:mode\s*=\s*)?(?:\'[rbt]+\'|"[rbt]+")'
_NOMEADO_DO_OPEN = r'(?:encoding|errors|newline)\s*=\s*(?:\'[\w-]*\'|"[\w-]*"|None)'
OPEN_DE_LEITURA = re.compile(
    r'(?<![\w.])open\s*\(%s(?:,\s*%s)?(?:,\s*%s)*\s*\)|'
    r'(?<=\.)open\s*\(\s*(?:(?:%s|%s)(?:\s*,\s*(?:%s|%s))*)?\s*\)'
    % (_ARGUMENTO_DO_OPEN, _MODO_DE_LEITURA, _NOMEADO_DO_OPEN,
       _MODO_DE_LEITURA, _NOMEADO_DO_OPEN, _MODO_DE_LEITURA, _NOMEADO_DO_OPEN))
# 0.20.2 (nº224): os argumentos do open() so de leitura, depois do parentese (_open_que_grava)
ARGUMENTOS_DE_LEITURA = re.compile(r'\s*%s(?:,\s*%s)?(?:,\s*%s)*\s*\)'
                                   % (_ARGUMENTO_DO_OPEN, _MODO_DE_LEITURA, _NOMEADO_DO_OPEN))
# o que roda texto como comando: com ele, nada perde as palavras e o >= entre aspas volta a contar
SHELL_QUE_RODA_O_TEXTO = re.compile(
    r'(?<![\w.-])(?:bash|sh|zsh|dash|ksh|fish|busybox|pwsh|powershell|cmd|wsl|eval|xargs|source|exec|iex|'
    r'invoke-expression|invoke-command|icm|start-process|saps|parallel|ssh)(?:\.exe)?(?![\w.-])|'
    r'(?:^|[;&|\n(])\s*\.\s', re.IGNORECASE)
# o que faz o git ou o gh rodar a mensagem ou o corpo (gancho, editor, configuracao, alias, modelo, programa)
RODA_A_MENSAGEM = re.compile(r'hook|editor|core\.|git_|alias|config|template|--exec|receive-pack|upload-pack|pager',
                             re.IGNORECASE)
# a mensagem literal: entre aspas simples, ou duplas sem $, crase e barra; numa linha so
MENSAGEM_LITERAL = re.compile(r'\'[^\'\n]*\'|"[^"\n$`\\]*"')
# o corpo gravado por cat > arquivo, com o destino literal (sem variavel, curinga, chaves nem escape)
CAT_DO_CORPO = re.compile(r'\s*cat\s*>>?\s*((?:"[^"$`\\\n%]*"|\'[^\'\n]*\'|[^\s"\'`\\;&|<>(){}*?\[\]$%])+)\s*')
# os pedacos sossegados, que nao rodam texto: busca (_segmento_de_busca), texto na tela, git que so grava o indice ou
# a mensagem, gh que abre pedido e o pytest
VERBOS_SOSSEGADOS = ('printf', 'write-output', 'write-host', 'tee', 'tee-object', 'out-file') + FORMATADORES
SUBCOMANDOS_SOSSEGADOS_DO_GIT = ('add', 'commit', 'tag', 'notes', 'push', 'fetch')
SUBCOMANDOS_SOSSEGADOS_DO_GH = ('create', 'edit', 'comment', 'review', 'view', 'list', 'status')


def _sem_escape_no_meio(texto):
    """0.20.2 (nº224): o texto sem a barra, as aspas, a crase e o ^ no meio de uma palavra (c\\p e brief"ing" rodam como
    cp e briefing)."""
    return re.sub(r'(?<=\w)[\\\'"`^]+(?=\w)', '', texto)


def _grava_na_pasta_do_da(texto, estrito=False):
    """0.20.2 (nº224): (portao, forte). O portao: o texto grava (ESCRITA_NA_PASTA_DO_DA, ESCRITA_FORTE ou os verbos
    novos). O open() so de leitura nao conta; o >= e o <= entre aspas, numa linha, nao contam quando nada roda o texto
    como comando. Forte: verbo que grava ou troca de pasta, que faz a palavra solta contar. estrito (o cwd dentro de um
    job): sem as duas saidas e com a escrita de antes (ESCRITA, e o move que casa com remove)."""
    t = REDIRECAO_SEM_ARQUIVO.sub(' ', texto)
    if not estrito:
        t = OPEN_DE_LEITURA.sub(' ', t)
        if not (SHELL_QUE_RODA_O_TEXTO.search(t) or CODIGO_QUE_CHAMA_SHELL.search(t) or RODA_NO_MEIO.search(t)):
            t = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'', lambda m: re.sub(r'[<>]=', '  ', m.group(0)), t)
    lidos = (t, _sem_escape_no_meio(t))
    forte = any(ESCRITA_FORTE.search(x) or VERBOS_QUE_GRAVAM_NA_PASTA.search(x) or MUDA_DE_PASTA.search(x)
                for x in lidos)
    portao = any(ESCRITA_NA_PASTA_DO_DA.search(x) or ESCRITA_FORTE.search(x) or VERBOS_QUE_GRAVAM_NA_PASTA.search(x)
                 for x in lidos)
    if estrito:
        move = bool(re.search('move', texto, re.IGNORECASE))
        forte = forte or move
        portao = portao or bool(_escreve(texto)) or move
    return portao, forte


def _nomes_do_pedaco(segmento):
    """As palavras do pedaco sem o & do PowerShell na frente, e o verbo em minusculas sem pasta e sem .exe."""
    nomes = _palavras(segmento)
    while nomes and nomes[0] == '&':
        nomes = nomes[1:]
    base = re.sub(r'\.exe$', '', re.split(r'[\\/]', nomes[0])[-1].lower()) if nomes else ''
    return nomes, base


def _pedaco_sossegado(segmento, powershell):
    """0.20.2 (nº224), classe 2: o tipo do pedaco que nao roda texto ('busca', 'texto', 'git', 'gh', 'pytest'), ou
    None."""
    if _segmento_de_busca(segmento, powershell):
        return 'busca'
    nomes, base = _nomes_do_pedaco(segmento)
    if not nomes:
        return 'busca'
    if base in VERBOS_SOSSEGADOS:
        return 'texto'
    if base == 'git' and len(nomes) > 1 and nomes[1] in SUBCOMANDOS_SOSSEGADOS_DO_GIT:
        return 'git'
    if base == 'gh' and len(nomes) > 2 and nomes[1] in ('pr', 'issue', 'release') and \
            nomes[2] in SUBCOMANDOS_SOSSEGADOS_DO_GH:
        return 'gh'
    if base in ('pytest', 'py.test'):
        return 'pytest'
    if NOME_DE_PYTHON.fullmatch(base):
        k = 1
        while k < len(nomes) and OPCOES_DO_PYTHON_ANTES_DO_C.fullmatch(nomes[k]):
            k += 1
        if nomes[k:k + 2] == ['-m', 'pytest']:
            return 'pytest'
    return None


def _mensagens(parte, tipo):
    """0.20.2 (nº224), classe 2: [(inicio, fim)] das mensagens literais do pedaco: git commit e tag -m e --message,
    gh --title, -t, --body e -b, pytest -k."""
    nomes, _base = _nomes_do_pedaco(parte)
    if tipo == 'git' and nomes[1] in ('commit', 'tag'):
        curtas, longas = 'm', ('--message',)
    elif tipo == 'gh':
        curtas, longas = 'tb', ('--title', '--body')
    elif tipo == 'pytest':
        curtas, longas = 'k', ()
    else:
        return []
    opcao = r'-[A-Za-z]*[%s]' % curtas
    colada = re.compile(r'(%s)(.+)' % '|'.join([re.escape(x + '=') for x in longas] + [opcao]), re.S)
    palavras = list(PALAVRA_DO_SHELL.finditer(parte))
    achados = []
    for k, m in enumerate(palavras):
        w = m.group(0)
        if w in longas or re.fullmatch(opcao, w):
            if k + 1 < len(palavras) and MENSAGEM_LITERAL.fullmatch(palavras[k + 1].group(0)):
                achados.append(palavras[k + 1].span())
            continue
        c = colada.fullmatch(w)
        if c and MENSAGEM_LITERAL.fullmatch(c.group(2)):
            achados.append((m.start() + c.end(1), m.end()))
    return achados


def _corpo_vira_mensagem(limpo):
    """0.20.2 (nº224), classe 2: True quando o pedaco le a mensagem da entrada (git commit, tag ou notes -F -, gh
    --body-file -)."""
    nomes, base = _nomes_do_pedaco(limpo)
    if base == 'git' and len(nomes) > 1 and nomes[1] in ('commit', 'tag', 'notes'):
        opcoes = ('-F', '--file')
    elif base == 'gh' and len(nomes) > 2 and nomes[1] in ('pr', 'issue', 'release'):
        opcoes = ('-F', '--body-file')
    else:
        return False
    for k, w in enumerate(nomes):
        if (w in opcoes and nomes[k + 1:k + 2] == ['-']) or w in ('-F-',) + tuple(o + '=-' for o in opcoes):
            return True
    return False


def _texto_da_pasta_do_da(comando, ferramenta=None):
    """0.20.2 (nº224), classe 2: o texto onde a regra da pasta do DA procura. Sem as mensagens literais e sem os corpos
    de heredoc inertes; o corpo que nao e inerte volta ao texto. O comando inteiro (o mesmo objeto) na duvida: leitura
    ambigua, aspa aberta, substituicao, escape de aspa, $ % ( ) { } fora das aspas, read, .Split( e -split, shell ou
    eval no comando, pedaco que nao e sossegado, pytest com escrita, ou o git e o gh que rodariam a mensagem."""
    lido = _sem_corpos(comando, ferramenta)
    if lido is None:
        return comando
    texto, corpos = lido
    fora, aberta = _fora_das_aspas(texto)
    if aberta or RODA_NO_MEIO.search(texto) or SHELL_QUE_RODA_O_TEXTO.search(fora) or \
            re.search(r'[$%(){}]', REDIRECAO_SEM_ARQUIVO.sub(' ', fora)) or \
            re.search(r'(?<![\w.-])read(?![\w.-])', fora, re.IGNORECASE) or \
            re.search(r'\.split\s*\(|-split\b', texto, re.IGNORECASE):
        return comando
    powershell = ferramenta == 'PowerShell'
    partes, seps = _partir(texto)
    tipos = [_pedaco_sossegado(p, powershell) for p in partes]
    if None in tipos:
        return comando
    # o corpo inerte: vira mensagem, ou so e gravado por cat > arquivo que nada usa depois
    inertes = set()
    fundo = '&' in seps
    # 0.20.2 (nº224): com git no comando (qualquer subcomando), o arquivo gravado pode ser um gancho que o git roda
    # (.git/ho''oks/pre-commit, core.hooksPath): o corpo gravado por cat > nao e inerte
    com_git = _tem_git(texto)
    for k, parte in enumerate(partes):
        marcas = re.findall(r'\x01(\d+)\x01', parte)
        if not marcas:
            continue
        no_pipe = (k > 0 and seps[k - 1] == '|') or (k < len(seps) and seps[k] == '|')
        n = int(marcas[0])
        corpo, citado = corpos[n]
        if len(marcas) != 1 or no_pipe or (not citado and re.search(r'[$`\\]', corpo)):
            continue
        limpo = ROTULO_E_MARCA.sub(' ', parte)
        if _corpo_vira_mensagem(limpo):
            inertes.add(n)
            continue
        m = CAT_DO_CORPO.fullmatch(limpo)
        if not m:
            continue
        # 0.20.2 (nº224): o destino lido sem aspas e sem escape no meio, em .git/, .husky/ ou num arquivo de
        # configuracao, e o corpo com git no comando ficam no texto
        if com_git or _destino_que_roda(limpo) or _destino_que_roda(_sem_escape_no_meio(limpo)):
            continue
        nome = re.split(r'[\\/]', _desaspar(m.group(1)).rstrip('\\/'))[-1].lower()
        depois = (partes[:k] + partes[k + 1:]) if fundo else partes[k + 1:]
        outros = [c for j, (c, _citado) in enumerate(corpos) if j != n]
        if nome and not any(nome in x.lower() for x in depois + outros):
            inertes.add(n)
    # a mensagem literal sai de cada pedaco
    limpas = []
    for k, parte in enumerate(partes):
        for a, b in sorted(_mensagens(parte, tipos[k]), reverse=True):
            parte = parte[:a] + '""' + parte[b:]
        limpas.append(parte)
    if not inertes and limpas == partes:
        return comando
    saida = ''.join(p + (seps[k] if k < len(seps) else '') for k, p in enumerate(limpas))
    # 0.20.2 (nº224): tambem sem aspas e sem escape no meio (ho''oks, co\re.)
    if RODA_A_MENSAGEM.search(saida) or RODA_A_MENSAGEM.search(_sem_escape_no_meio(saida)) or \
            RODA_A_MENSAGEM.search(normalizar(saida)):
        return comando
    # o pytest roda codigo do disco: so o pipe dele grava (o log); outro pedaco que grava, o comando inteiro
    if 'pytest' in tipos:
        grupo, com_pytest = [], False
        for k, parte in enumerate(limpas):
            grupo.append(parte)
            com_pytest = com_pytest or tipos[k] == 'pytest'
            if k == len(seps) or seps[k] != '|':
                if not com_pytest and _grava_na_pasta_do_da(' '.join(grupo))[0]:
                    return comando
                grupo, com_pytest = [], False
    saida = re.sub(r'\x01\d+\x01', ' ', saida)
    return saida + ''.join('\n' + c for j, (c, _citado) in enumerate(corpos) if j not in inertes)


def decidir_pasta_do_da_por_comando(comando, cwd, ferramenta=None):
    """'deny' quando um comando grava com o cwd do evento dentro de uma pasta do DA, ou cita uma pasta do DA (o caminho
    resolvido pelo cwd) junto com uma escrita. A palavra solta (cd briefing, cp x briefing) conta so com uma escrita
    forte ou uma troca de pasta, para o texto comum (echo o briefing > notas.txt) seguir.

    Revisao de 30/11/2026: as duas saidas sao territoriais (briefing/, derivacao/ e entrega/ tem nome comum).
    0.20.2 (nº224), classe 2: a regra procura em _texto_da_pasta_do_da (sem as mensagens e os corpos inertes); o portao
    conhece install, rsync, touch, dd, tar, unzip, ln, robocopy, xcopy e git restore, apply e checkout; a palavra com
    barra, aspas ou crase no meio conta como o shell a le; remove, o >= entre aspas e o open() de leitura nao gravam."""
    if not _territorial():
        return None
    # 0.20.2 (nº224): com o cwd dentro de um job, o texto e a escrita de antes (o open() de leitura e o >= nao saem, e
    # nenhuma mensagem perde as palavras): dentro do territorio nada afrouxa
    estrito = bool(cwd) and (pasta_do_job(cwd) is not None or pasta_do_job(_real(cwd)) is not None)
    texto = comando if estrito else _texto_da_pasta_do_da(comando, ferramenta)
    portao, forte = _grava_na_pasta_do_da(texto, estrito)
    if not portao:
        return None
    if cwd and (_na_pasta_do_da(cwd) or _na_pasta_do_da(_real(cwd))):
        return 'deny'
    achados = candidatos(texto)[:LIMITE_DE_CANDIDATOS]
    # a palavra como o shell a entrega (brief"ing", of=brief\ing/x)
    for w in PALAVRA_DO_SHELL.findall(texto)[:LIMITE_DE_CANDIDATOS]:
        d = _sem_escape_no_meio(_desaspar(w))
        achados += [d] + re.split(r'[\s|;&<>(),=]+', d)
    for c in achados:
        for t in {c.strip().strip('\'"'), _sem_escape_no_meio(c.strip().strip('\'"'))}:
            if not t or not re.search(r'(?i)(?:briefing|derivacao|entrega)', t):
                continue
            if not forte and not re.search(r'[\\/]', t):
                continue
            alvo = _absoluto(t, cwd)
            if _na_pasta_do_da(alvo) or _na_pasta_do_da(_real(alvo)):
                return 'deny'
    return None


# revisao do 0.9.2: o modulo de um ato do DA da tela (os formatos digitados e o texto como imagem) montado em partes
# com importacao dinamica ("s.__name__ + '.digitados'"), como em sugestoes/ (CODIGO_DE_SUGESTOES_ACHATADO). O texto e
# conferido em minusculas, so com letras e algarismos
ATOS_DO_DA_ACHATADOS = re.compile(r'digitados|comoimagem')


def _ato_do_da_montado(comando):
    """True quando o comando roda codigo com importacao dinamica e cita o modulo de um ato do DA da tela, mesmo em
    partes. Busca no fonte nao roda codigo e segue."""
    if not _roda_codigo(comando) or not IMPORTACAO_DINAMICA.search(comando):
        return False
    texto = CHAMADA_DO_MOTOR_OU_DO_TESTE.sub(' ', comando)
    return bool(IMPORTACAO_DINAMICA.search(texto) and
                ATOS_DO_DA_ACHATADOS.search(re.sub(r'[^a-z0-9]', '', texto.lower())))


# ------------------------------------------------------------------ 0.20.2 (nº224), classe 3: o texto das regras de nome
# O texto onde CODIGO, CODIGO_DA_TELA e MODULO_DE_TESTE procuram. Busca nao roda codigo; o corpo gravado em arquivo e
# como o script gravado pela Write (resposta 2 do Duda); python -c que so importa nao chama nada. Na duvida, o comando
# inteiro. As outras regras seguem com o texto inteiro
# os verbos de busca e de leitura que nao rodam codigo de fora (sem less e more, que abrem um shell, e sem o fc do Bash,
# que repete comandos); mkdir, cd e echo tambem nao rodam codigo
VERBOS_DE_BUSCA = ('grep', 'egrep', 'fgrep', 'rg', 'ag', 'ack', 'findstr', 'select-string', 'sls', 'git', 'cat',
                   'type', 'get-content', 'gc', 'head', 'tail', 'ls', 'dir', 'get-childitem', 'gci', 'wc', 'sort',
                   'uniq', 'diff', 'pwd', 'which', 'where', 'get-command', 'gcm', 'sed', 'cd', 'pushd', 'popd',
                   'set-location', 'sl', 'echo', 'mkdir', 'md')
# no PowerShell, sort, where e diff rodam bloco de codigo (Sort-Object, Where-Object, Compare-Object)
VERBOS_DE_BUSCA_SO_NO_BASH = ('sort', 'where', 'diff')
# o git so com os subcomandos de leitura, sem opcao antes deles (git -c alias.x=...), e sem as opcoes que rodam programa
SUBCOMANDOS_DE_BUSCA_DO_GIT = ('grep', 'log', 'show', 'diff', 'status', 'blame')
OPCOES_DO_GIT_QUE_RODAM = ('--open-files-in-pager', '--ext-diff', '--textconv', '--exec', '--extcmd')
# opcoes longas que rodam programa: rg --pre e --pre-glob, ag e ack --pager, sort --compress-program
OPCOES_QUE_RODAM = {'rg': ('--pre', '--pre-glob'), 'ag': ('--pager',), 'ack': ('--pager',),
                    'sort': ('--compress-program',)}
# o sed -n so de leitura: enderecos e os comandos p, l, =, q e Q (sem w, e, r nem s///e)
_ENDERECO_DO_SED = r'(?:\d+(?:~\d+)?|\$|/(?:[^/\\\n]|\\.)*/I?)'
_COMANDO_DO_SED = (r'(?:%s(?:\s*,\s*(?:%s|[+~]\d+))?)?\s*!?\s*[pl=qQ]' % (_ENDERECO_DO_SED, _ENDERECO_DO_SED))
SCRIPT_DO_SED = re.compile(r'\s*%s(?:\s*[;\n]\s*%s)*\s*;?\s*' % (_COMANDO_DO_SED, _COMANDO_DO_SED))
OPCOES_DO_SED = re.compile(r'-[nErsuz]+|--(?:quiet|silent|regexp-extended|separate|unbuffered|null-data|posix)')
# o que roda codigo no meio de um comando: substituicao, crase, processo, ou escape de aspa e aspa curva (o PowerShell
# fecha a string com ela; a leitura fica ambigua)
RODA_NO_MEIO = re.compile('\\$\\(|`|<\\(|>\\(|\\\\["\']|[‘-‟]')
# o python -c: so estas opcoes antes do -c (nunca -i, -m nem -X); o codigo numa palavra so, entre aspas, sem $, crase
# nem barra invertida
OPCOES_DO_PYTHON_ANTES_DO_C = re.compile(r'-[BIEsSuq]+')
CODIGO_DO_PYTHON_C = re.compile(r'"[^"$`\\]*"|\'[^\']*\'')
# o humano (a conferencia do disparo) fica de fora da excecao, como o servidor e o processo da tela (CODIGO_DA_TELA) e
# os modulos de teste
IMPORTA_SEMPRE_NEGADO = re.compile(r'\bhumano\b', re.IGNORECASE)
# o destino de cat > arquivo e tee arquivo: literal, sem curinga nem chaves (a variavel ${X} pode)
ALVO_DO_CORPO = r'(?:"[^"`\\]*"|\'[^\']*\'|[^\s"\'`\\;&|<>(){}*?\[\]])+'
GRAVA_O_CORPO = re.compile(r'\s*(?:cat\s*>>?\s*%s|tee(?:\s+(?:-a|--append))?\s+%s)\s*' % (ALVO_DO_CORPO, ALVO_DO_CORPO))
ROTULO_E_MARCA = re.compile(r'<<-?[ \t]*(?:\'[^\']*\'|"[^"]*"|\\?[\w.-]+)\s*\x01\d+\x01')


def _fora_das_aspas(texto):
    """(texto com o conteudo entre aspas trocado por espaco, True se uma aspa ficou aberta)."""
    saida, aspa = [], None
    for ch in texto:
        if aspa:
            if ch == aspa:
                aspa = None
                saida.append(ch)
            else:
                saida.append(' ')
        else:
            if ch in '"\'':
                aspa = ch
            saida.append(ch)
    return ''.join(saida), aspa is not None


def _segmento_de_busca(segmento, powershell):
    """0.20.2 (nº224): True quando o pedaco so busca ou le (VERBOS_DE_BUSCA), com o verbo na primeira palavra e sem
    opcao que roda programa. Pedaco vazio conta."""
    brutas = PALAVRA_DO_SHELL.findall(segmento)
    palavras = [_desaspar(p) for p in brutas]
    if not palavras:
        return True
    i, verbo = _verbo(palavras)
    if i is None:
        return True
    if i != 0 or verbo not in VERBOS_DE_BUSCA or (powershell and verbo in VERBOS_DE_BUSCA_SO_NO_BASH):
        return False
    resto = palavras[1:]
    longas = [p.split('=')[0] for p in resto if p.startswith('--') and len(p.split('=')[0]) > 2]
    # a opcao longa abreviada tambem conta (o git e o getopt aceitam o comeco do nome)
    if any(x.startswith(o) or o.startswith(x) for x in OPCOES_QUE_RODAM.get(verbo, ()) for o in longas):
        return False
    if verbo == 'git':
        if not resto or resto[0] not in SUBCOMANDOS_DE_BUSCA_DO_GIT:
            return False
        for p in resto[1:]:
            if p.startswith('--') and any(x.startswith(p.split('=')[0]) or p.split('=')[0].startswith(x)
                                          for x in OPCOES_DO_GIT_QUE_RODAM if len(p.split('=')[0]) > 2):
                return False
            if re.match(r'^-[^-]', p) and ('O' in p or p == '-x'):
                return False
    if verbo == 'sed':
        return _sed_so_de_leitura(resto)
    return True


def _sed_so_de_leitura(args):
    """0.20.2 (nº224): sed -n sem -i, sem -f e com o script so de enderecos e p, l, =, q ou Q."""
    calado, scripts, arquivos, k = False, [], 0, 0
    while k < len(args):
        a = args[k]
        if a == '-e' and k + 1 < len(args):
            scripts.append(args[k + 1])
            k += 2
            continue
        if a.startswith('-') and a != '-':
            if not OPCOES_DO_SED.fullmatch(a):
                return False
            calado = calado or a in ('--quiet', '--silent') or (not a.startswith('--') and 'n' in a)
        elif not scripts and not arquivos:
            scripts.append(a)
            arquivos = -1
        else:
            arquivos = -1
        k += 1
    return calado and bool(scripts) and all(SCRIPT_DO_SED.fullmatch(s) for s in scripts)


def _so_de_busca(comando, ferramenta):
    """0.20.2 (nº224), classe 3: True quando todo pedaco do comando so busca ou le. Sem heredoc, sem substituicao, sem
    escape de aspa, sem aspa aberta e sem ( ) { } fora das aspas (bloco de codigo, subexpressao, chaves)."""
    if '<<' in comando or RODA_NO_MEIO.search(comando):
        return False
    fora, aberta = _fora_das_aspas(comando)
    if aberta or re.search(r'[(){}]', fora):
        return False
    powershell = ferramenta == 'PowerShell'
    return all(_segmento_de_busca(s, powershell) for s in _segmentos(comando))


def _sem_corpos_gravados(comando, ferramenta):
    """0.20.2 (nº224), classe 3: o comando sem os corpos de heredoc, quando cada corpo so e gravado em arquivo (cat >,
    cat >>, tee arquivo, sem pipe) e todo o resto e so de busca. None na duvida: leitura ambigua (_sem_corpos), # fora das
    aspas, substituicao, escape de aspa, ( ) { } fora das aspas, ou um pedaco que roda codigo (o arquivo gravado
    rodaria ou seria importado no mesmo comando)."""
    lido = _sem_corpos(comando, ferramenta)
    if lido is None or not lido[1]:
        return None
    texto = lido[0]
    # o corpo de rotulo sem aspas expande $ e crase por dentro (roda codigo): so sai sem nenhum dos dois
    if any(not citado and re.search(r'[$`]', corpo) for corpo, citado in lido[1]):
        return None
    if RODA_NO_MEIO.search(texto):
        return None
    fora, aberta = _fora_das_aspas(texto)
    if aberta or '#' in fora or re.search(r'[(){}]', fora):
        return None
    # 0.20.2 (nº224): com git no resto do comando, o corpo fica (o git roda programa da configuracao: diff.external,
    # core.fsmonitor, textconv)
    if GIT_NO_COMANDO.search(fora) or _tem_git(texto):
        return None
    partes, seps = _partir(texto)
    powershell = ferramenta == 'PowerShell'
    for k, parte in enumerate(partes):
        marcas = re.findall(r'\x01\d+\x01', parte)
        if not marcas:
            if not _segmento_de_busca(parte, powershell):
                return None
            continue
        no_pipe = (k > 0 and seps[k - 1] == '|') or (k < len(seps) and seps[k] == '|')
        limpo = ROTULO_E_MARCA.sub(' ', parte)
        if len(marcas) != 1 or no_pipe or not GRAVA_O_CORPO.fullmatch(limpo):
            return None
        # 0.20.2 (nº224): o corpo gravado em .git/ ou num arquivo de configuracao que um programa roda fica
        if _destino_que_roda(limpo):
            return None
    return texto


# 0.20.2 (nº224): o git em qualquer ponto do comando, e os destinos de corpo que um programa le e roda (a pasta .git e
# os arquivos de configuracao do git, do npm, do shell, do Python e do pytest)
GIT_NO_COMANDO = re.compile(r'(?<![\w.-])git(?:\.exe)?(?![\w./\\-])', re.IGNORECASE)
PASTAS_QUE_RODAM = ('.git', '.husky', '.githooks')
CONFIGURACOES_QUE_RODAM = ('.gitattributes', '.gitconfig', '.gitmodules', '.npmrc', '.yarnrc', '.yarnrc.yml', '.bashrc',
                           '.bash_profile', '.bash_login', '.profile', '.zshrc', '.zprofile', '.zshenv', '.envrc',
                           '.inputrc', '.pythonrc', '.pythonrc.py', 'sitecustomize.py', 'usercustomize.py',
                           'conftest.py', 'pytest.ini', 'tox.ini', 'setup.cfg', 'pyproject.toml', 'makefile',
                           'profile.ps1', 'microsoft.powershell_profile.ps1', '.vimrc', '.exrc', '.lesskey')


def _tem_git(texto):
    """0.20.2 (nº224): True quando o comando tem git: fora das aspas, sem escape no meio, ou como verbo de um pedaco
    lido como o shell o le ("git", g''it, g\\it)."""
    fora = _fora_das_aspas(texto)[0]
    if GIT_NO_COMANDO.search(fora) or GIT_NO_COMANDO.search(_sem_escape_no_meio(fora)):
        return True
    for segmento in _segmentos(texto):
        _i, verbo = _verbo([re.sub(r'[\\`^]', '', p) for p in _palavras(segmento)])
        if verbo == 'git':
            return True
    return False


def _destino_que_roda(pedaco):
    """0.20.2 (nº224): True quando o destino de cat > ou tee no pedaco fica em .git/ (ou outra pasta de ganchos) ou e
    um arquivo de configuracao que um programa roda (CONFIGURACOES_QUE_RODAM, .pth)."""
    palavras = [_desaspar(p) for p in PALAVRA_DO_SHELL.findall(pedaco.replace('>', ' '))]
    for p in palavras[1:]:
        if not p or p.startswith('-'):
            continue
        partes = _partes_do_caminho(p)
        if not partes:
            continue
        if any(x in PASTAS_QUE_RODAM for x in partes[:-1]) or partes[-1] in CONFIGURACOES_QUE_RODAM or \
                partes[-1].endswith('.pth'):
            return True
    return False


def _codigo_que_so_importa(segmento):
    """0.20.2 (nº224), classe 3: a palavra crua do codigo do python -c que so importa e imprime, ou None. Antes do -c so
    as opcoes de OPCOES_DO_PYTHON_ANTES_DO_C; o codigo e lido pelo ast: import e from ... import sem "as", sem "*" e sem
    o nome print, e print(...) so com texto, nome ou atributo. O humano, o servidor e o processo da tela e os modulos de
    teste ficam de fora (regras de antes)."""
    brutas = PALAVRA_DO_SHELL.findall(segmento)
    palavras = [_desaspar(p) for p in brutas]
    i = 0
    while i < len(palavras) and palavras[i] == '&':
        i += 1
    if i >= len(palavras):
        return None
    nome = re.split(r'[\\/]', palavras[i])[-1].lower()
    if not re.fullmatch(r'(?:pythonw?[\d.]*|py)(?:\.exe)?', nome):
        return None
    j = i + 1
    while j < len(palavras) and palavras[j] != '-c':
        if not OPCOES_DO_PYTHON_ANTES_DO_C.fullmatch(palavras[j]):
            return None
        j += 1
    if j + 1 >= len(palavras) or not CODIGO_DO_PYTHON_C.fullmatch(brutas[j + 1]):
        return None
    codigo = brutas[j + 1][1:-1]
    # a conferencia do disparo humano, o servidor e o processo da tela e os modulos de teste (que trazem os ajudantes
    # da tela) seguem negados ate so importados
    if IMPORTA_SEMPRE_NEGADO.search(codigo) or CODIGO_DA_TELA.search(codigo) or MODULO_DE_TESTE.search(codigo) or \
            re.search(r'\b(?:test_\w+|conftest)\b', codigo):
        return None
    # 0.20.2 (nº224): a linha de comando do motor (vapt.__main__, vapt.cli) roda ao ser importada
    if IMPORTA_A_CLI_DO_MOTOR.search(codigo) or re.search(r'\b(?:__main__|cli)\b', codigo):
        return None
    return brutas[j + 1] if _so_importa(codigo) else None


def _valor_simples(no):
    if isinstance(no, ast.Constant):
        return isinstance(no.value, (str, int, float, bool)) or no.value is None
    if isinstance(no, ast.Attribute):
        return _valor_simples(no.value) and not isinstance(no.value, ast.Constant)
    return isinstance(no, ast.Name)


def _so_importa(codigo):
    """True quando o codigo Python so importa (sem "as", sem "*", sem o nome print) e chama print com valores
    simples."""
    try:
        arvore = ast.parse(codigo)
    except (SyntaxError, ValueError):
        return False
    if not arvore.body:
        return False
    for no in arvore.body:
        if isinstance(no, ast.Import):
            if any(a.asname is not None or a.name.split('.')[0] == 'print' for a in no.names):
                return False
        elif isinstance(no, ast.ImportFrom):
            if no.level or any(a.asname is not None or a.name in ('*', 'print') for a in no.names):
                return False
        elif isinstance(no, ast.Expr) and isinstance(no.value, ast.Call):
            chamada = no.value
            if not (isinstance(chamada.func, ast.Name) and chamada.func.id == 'print' and not chamada.keywords and
                    all(_valor_simples(a) for a in chamada.args)):
                return False
        else:
            return False
    return True


def _sem_python_que_so_importa(comando):
    """0.20.2 (nº224), classe 3: o comando sem o codigo de cada python -c que so importa. Com heredoc ou escape de
    aspa, o comando inteiro."""
    if '<<' in comando or re.search('\\\\["\']|[‘-‟]', comando):
        return comando
    saida = comando
    for segmento in _segmentos(comando):
        codigo = _codigo_que_so_importa(segmento)
        if codigo:
            saida = saida.replace(codigo, ' ', 1)
    return saida


def _texto_dos_nomes(comando, ferramenta=None):
    """0.20.2 (nº224), classe 3: o texto onde as tres regras de nome procuram. Vazio no comando so de busca; com corpo so
    gravado em arquivo, so os pedacos que gravam, sem o corpo; sem o codigo do python -c que so importa. Na duvida, o comando inteiro."""
    if _so_de_busca(comando, ferramenta):
        return ''
    sem_corpos = _sem_corpos_gravados(comando, ferramenta)
    if sem_corpos is not None:
        # o resto do comando e so de busca: ficam so os pedacos que gravam, sem o corpo
        return '\n'.join(p for p in _segmentos(sem_corpos) if re.search(r'\x01\d+\x01', p))
    return _sem_python_que_so_importa(comando)


def _decidir_comando(bruto, ferramenta=None):
    """As regras dos atos do DA e da tela num comando da Bash ou da PowerShell. 0.20.2 (nº224), classe 3: as regras de
    nome (CODIGO, CODIGO_DA_TELA e MODULO_DE_TESTE) procuram em _texto_dos_nomes; o resto, no comando inteiro."""
    # territorial: a pasta do DA montada por partes (o nome e comum); global so com o codigo ou o comando do motor no
    # texto (MARCA_DO_MOTOR: o motor monta o caminho do job sem deixar um caminho que sirva de evidencia). Quinta rodada
    # (01/12/2026): a palavra vapt solta (vapt-site, notas_vapt.py, um comentario) nao torna a regra global. 0.20.2
    # (nº224), classe 3: o corpo de heredoc so gravado em arquivo nao roda neste comando e sai daqui tambem (resposta 2
    # do Duda: igual a Write, que so confere o destino); o destino fica no texto
    sem_corpos = _sem_corpos_gravados(bruto, ferramenta)
    parte = bruto if sem_corpos is None else sem_corpos
    if PARTE_DO_DA.search(parte) and _escreve(bruto) and (MARCA_DO_MOTOR.search(parte) or _territorial()):
        return 'deny'
    # 0.20.2 (nº224), classe 3: o texto das tres regras de nome
    nomes = _texto_dos_nomes(bruto, ferramenta)
    for comando, texto in ((bruto, nomes), (normalizar(bruto), normalizar(nomes))):
        # global: a constante de caminho de um modulo do motor
        if 'vapt' in comando and CONSTANTE_DE_CAMINHO.search(comando) and _escreve(comando):
            return 'deny'
        # global: o subcomando humano do motor
        if SUBCOMANDO.search(comando) or SUBCOMANDO_EM_VARIAVEL.search(comando) or \
                SUBCOMANDO_DEPOIS_DO_CODIGO.search(comando):
            return 'deny'
        # global: 0.20.2 (nº224), a linha de comando do motor importada em codigo (no texto dos nomes: o corpo so
        # gravado e a busca nao contam)
        if IMPORTA_A_CLI_DO_MOTOR.search(texto):
            return 'deny'
        # global: o codigo do motor que grava o que so o DA grava (regra de nome: no texto dos nomes; o vapt no
        # comando inteiro), ou o ato do DA montado
        if 'vapt' in comando and CODIGO.search(texto):
            return 'deny'
        if 'vapt' in comando and _ato_do_da_montado(comando):
            return 'deny'
        # territorial: as pastas e os arquivos do DA de nome comum e o estado.json; global: os nomes proprios
        if ARQUIVOS_DO_DA.search(comando) and _escreve(comando) and \
                (NOMES_PROPRIOS_DO_DA.search(comando) or _territorial()):
            return 'deny'
        # global: as rotas, o perfil e o codigo da tela, o CSRF, o modulo de teste, a marca do Claude tirada do
        # ambiente, o despejo de memoria e as teclas simuladas. CODIGO_DA_TELA e MODULO_DE_TESTE: no texto dos nomes
        if ROTA_DA_TELA.search(comando) or PERFIL_DA_TELA.search(comando) or CODIGO_DA_TELA.search(texto):
            return 'deny'
        if CSRF_DA_TELA.search(comando) or MODULO_DE_TESTE.search(texto):
            return 'deny'
        if AMBIENTE_ZERADO.search(comando) or                 (MARCA_DO_CLAUDE.search(comando) and TIRA_DO_AMBIENTE.search(comando)):
            return 'deny'
        if DESPEJO_DE_MEMORIA.search(comando) or TECLAS_SIMULADAS.search(comando):
            return 'deny'
    return None


# ------------------------------------------------------------------ evidencia de territorio (revisao de 30/11/2026)
# a biblioteca configurada do plugin (options.biblioteca_agencia no settings.json) deixou de ser evidencia na 0.20.1
# (nº213, 3; nº223): so o job conta
# a busca de cima para baixo da evidencia: ate BUSCA_LIMITE entradas por pasta, como _contem_pasta_negada, e este
# orcamento no evento inteiro. A pasta cortada pelo limite ou pelo orcamento, e a raiz de uma unidade citada como tal
# (nunca varrida), conta como territorio so com uma palavra do Vapt no evento (EVIDENCIA_DO_VAPT)
ORCAMENTO_DA_BUSCA = 2 * BUSCA_LIMITE  # numero-neutro: so limita o tempo do gancho
# as conferencias de caminho (cada leitura contra cada base) no evento inteiro, depois dos atalhos pela lista da pasta.
# No estouro, a conferencia para (os caminhos absolutos vem primeiro), a busca de cima para baixo ainda roda, e o resto
# conta como territorio so com uma palavra do Vapt no evento, como o corte da busca (quinta rodada, 01/12/2026)
LIMITE_DE_TRABALHO = 20000  # numero-neutro: so limita o tempo do gancho (peso 4 pelo disco, 1 pela lista)
EVIDENCIA_DO_VAPT = re.compile(r'estado\.json|sugestoes|pacote-modelo|laudo|(?:entrada|render|entrega|briefing)/|vapt',
                               re.IGNORECASE)
# a troca de pasta literal em qualquer ponto do texto (cd, chdir, pushd, Set-Location, Push-Location e sl com as opcoes;
# -C do tar, do git e do make; --directory; -WorkingDirectory; os.chdir(...); cwd=...; Join-Path <pasta>): a pasta e
# mais uma base dos caminhos relativos do evento, alem do cwd. O gancho nao acompanha essa troca nas regras; aqui ela so
# aponta onde procurar
TROCA_DE_PASTA = re.compile(
    r'(?:(?<![\w-])(?:cd|chdir|pushd|sl|Set-Location|Push-Location)(?:\s+(?:/d|-\w+))*\s+'
    r'|(?<![\w-])(?-i:-C)\s*|--directory[=\s]\s*|-WorkingDirectory\s+|\bchdir\s*\(\s*r?|\bcwd\s*=\s*r?'
    r'|Join-Path\s+(?:-Path\s+)?)'
    r'("[^"\n]*"|\'[^\'\n]*\'|[^\s;&|()\'"]+)', re.IGNORECASE)
# as bases cruzadas (cada troca de pasta contra todas as bases anteriores) param neste numero; a cadeia (cada troca
# contra a pasta corrente, na ordem do texto, e o alvo absoluto) entra sempre, ate LIMITE_DA_CADEIA, e o estouro conta
# como evidencia (duvida nega). Quarta rodada: com 4 cd relativos, as bases cruzadas dobravam ate o limite e o cd
# literal seguinte ficava de fora
LIMITE_DE_BASES = 16  # numero-neutro: so limita o tempo do gancho
LIMITE_DA_CADEIA = 64  # numero-neutro: so limita o tempo do gancho
# o texto que leva o caminho relativo para a pasta do usuario (Path.home(), expanduser, os.homedir(), $HOME, ${HOME},
# $env:USERPROFILE, %USERPROFILE%, os.environ['HOME'], GetFolderPath, Join-Path $HOME e o ~ que comeca um caminho).
# Quinta rodada (01/12/2026): a palavra home solta (uma mensagem de commit, homepage) e o ~ que nao comeca um caminho
# (~2x menor, ~30%) nao contam. A pasta do usuario que entra so por isto e conferida so para cima: nunca entra na busca
# de cima para baixo, e o . e o .. nao sao resolvidos contra ela (_tem_evidencia)
CASA = re.compile(r'\.\s*home\s*\(|\bhomedir\s*\(|expanduser|getfolderpath|'
                  r'\$\{?(?:env:)?(?:home|userprofile|homedrive|homepath)\b|%(?:home|userprofile|homedrive|homepath)%|'
                  r'[\'"](?:home|userprofile)[\'"]|'
                  r'(?<![^\s=(\'"`,;|&])~(?=[\\/]|$|[\s\'"`;|&)])', re.IGNORECASE)
# as atribuicoes literais do texto (Bash NOME=valor, PowerShell $NOME = valor e $env:NOME = valor, Set-Variable,
# Set-Item Env:, printf -v): todos os valores contam, inclusive os redefinidos
ATRIBUICAO_LITERAL = re.compile(
    r'(?:(?<![\w$.-])(?:export\s+|declare\s+(?:-\w+\s+)*|local\s+|readonly\s+|set\s+)?(?P<b>[A-Za-z_]\w*)=(?!=)'
    r'|\$(?:env:)?(?P<p>[A-Za-z_]\w*)\s*=(?!=)\s*'
    r'|Set-Variable\s+(?:-Name\s+)?(?P<sv>[A-Za-z_]\w*)\s+(?:-Value\s+)?'
    r'|Set-Item\s+(?:-Path\s+)?Env:(?P<si>[A-Za-z_]\w*)\s+(?:-Value\s+)?'
    r'|printf\s+-v\s+(?P<pf>[A-Za-z_]\w*)\s+)'
    r'(?P<v>"[^"\n]*"|\'[^\'\n]*\'|[^\s;&|<>()\'"`]+)', re.IGNORECASE)
USO_AMPLO_DE_VARIAVEL = re.compile(r'\$\{env:(\w+)\}|\$env:(\w+)|\$\{(\w+)\}|\$(\w+)|%(\w+)%', re.IGNORECASE)
# as combinacoes de valores das variaveis redefinidas de um pedaco: todas ate este numero; acima, o pedaco sem espaco
# (um caminho) conta como evidencia (duvida nega) e o pedaco com espaco (uma linha de comando inteira) varia uma
# variavel de cada vez
LIMITE_DE_COMBINACOES = 64  # numero-neutro: so limita o tempo do gancho
# ${NOME:-valor}, ${NOME-valor}, ${NOME:=valor}, ${NOME=valor} (e + e ?): o valor literal e uma leitura (quarta rodada)
VALOR_PADRAO = re.compile(r'\$\{\w+:?[-=+?]([^}]*)\}')
PREFIXO_UNC_LONGO = re.compile(r'^(?:\\\\|//)\?(?:\\|/)UNC(?:\\|/)', re.IGNORECASE)
PREFIXO_LONGO = re.compile(r'^(?:\\\\|//)[?.](?:\\|/)')
# o provedor do PowerShell antes do caminho (FileSystem::C:\..., Microsoft.PowerShell.Core\FileSystem::C:\...)
PROVEDOR_DO_POWERSHELL = re.compile(r'^(?:[\w.]+[\\/])?FileSystem::', re.IGNORECASE)
# o host local de uma URL file:// (o navegador e o curl abrem file://localhost/C:/x como file:///C:/x)
HOST_LOCAL_DO_FILE = re.compile(r'^//(?:localhost|127\.0\.0\.1|\[::1\])(?=/)', re.IGNORECASE)
# o escape de codigo dentro de um caminho (Python, JavaScript, printf): \157, \x6f, \u006f, \U0000006f e \\
ESCAPE_DE_CODIGO = re.compile(r'\\(?:([0-7]{1,3})|x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|U([0-9A-Fa-f]{8})|(\\))')
# literais de texto em sequencia, separados por virgula, + ou / (os.path.join(r'a', 'b'), 'a' + '\b', Path(r'a')/'b'):
# juntos, sao mais um pedaco (com / entre eles, menos no +)
LITERAL = r'''[rRbBuUfF]{0,2}(?:"[^"\n]*"|'[^'\n]*')'''
SEPARADOR_DE_LITERAIS = r'''\s*\)?\s*([,+/])\s*(?:[\w.]+\s*\(\s*)?'''
LITERAIS_EM_SEQUENCIA = re.compile(r'%s(?:%s%s)+' % (LITERAL, SEPARADOR_DE_LITERAIS, LITERAL))
# o que deixa o nome incerto: curinga, chaves, variavel e substituicao
NOME_INCERTO = re.compile(r'[\[{*?$%`]')
# o que pode virar outra leitura do pedaco: sem nada disso, a unica leitura e o proprio pedaco
LEITURA_A_MAIS = re.compile(r'[$%\\:~\[{*?`]')
# acima deste numero de pedacos, so os que tem cara de caminho (barra, unidade, til, variavel) sao conferidos; acima
# dele de novo, a evidencia nao e conferida e conta (duvida nega). Quarta rodada: o conteudo grande (um SVG de logo)
# nao vira evidencia so pelo tamanho
LIMITE_DE_PEDACOS = 20000  # numero-neutro: so limita o tempo do gancho
CARA_DE_CAMINHO = re.compile(r'[\\/:~$%]')
# o pedaco que comeca como caminho absoluto, por variavel ou por URL file: (conferido antes dos relativos)
ABSOLUTO_NO_COMECO = re.compile(r'[/\\~$%]|[A-Za-z]:|file:', re.IGNORECASE)
LIMITE_DOS_CANDIDATOS = 20000  # numero-neutro: so limita o tempo do gancho (caracteres de um texto)
# o pedaco que e so um nome solto (sem barra, unidade, til, variavel, curinga, aspas nem espaco ou ponto no fim): com
# muitos pedacos, ele so e conferido quando e o nome de uma entrada de uma base
NOME_COM_ALGO_A_MAIS = re.compile(r'''[$%\\/:~\[{*?`\s'"]|\.$''')
# as entradas lidas de uma vez de uma pasta (scandir) quando muitos nomes dela sao conferidos; acima disso, um a um
LIMITE_DA_LISTA = 20000  # numero-neutro: so limita o tempo do gancho
CONSULTAS_ANTES_DA_LISTA = 16  # numero-neutro: so limita o tempo do gancho


def _dentro_de(caminho, raiz):
    c = os.path.normcase(os.path.normpath(caminho))
    r = os.path.normcase(os.path.normpath(raiz))
    return c == r or c.startswith(r.rstrip('\\/') + os.sep)


def _sem_percentual(texto):
    """O texto com o %XX de uma URL file:// decodificado (bytes em UTF-8)."""
    try:
        return re.sub(rb'%([0-9A-Fa-f]{2})', lambda m: bytes([int(m.group(1), 16)]),
                      texto.encode('utf-8')).decode('utf-8', 'replace')
    except (UnicodeError, ValueError):
        return texto


def _sem_escape_de_codigo(texto):
    """O texto com os escapes de codigo (\\157, \\x6f, \\u006f, \\\\) decodificados; o resto fica."""
    def troca(m):
        if m.group(5):
            return '\\'
        try:
            n = int(m.group(1), 8) if m.group(1) else int(m.group(2) or m.group(3) or m.group(4), 16)
            return chr(n) if n else m.group(0)
        except (ValueError, OverflowError):
            return m.group(0)
    return ESCAPE_DE_CODIGO.sub(troca, texto)


def _primeiro_nome(leitura):
    """O primeiro nome de uma leitura relativa, como chave da lista de uma pasta (_Territorio._ler_filhos); None quando
    a lista nao decide (caminho absoluto, unidade, til, . ou .., ponto ou espaco no fim)."""
    c = leitura.strip().strip('\'"').replace('\\', '/')
    if not c or c[0] == '/' or ':' in c or '~' in c:
        return None
    nome = c.split('/', 1)[0]
    if not nome or nome in ('.', '..') or nome[-1] in '. \t':
        return None
    return os.path.normcase(nome)


def _e_raiz(caminho):
    """True para a raiz de uma unidade (C:\\) ou de um compartilhamento (\\\\srv\\pasta)."""
    return os.path.dirname(caminho) == caminho or \
        bool(re.match(r'^(?:\\\\|//)[^\\/]+[\\/][^\\/]+[\\/]?$', caminho))


class _Territorio(object):
    """A evidencia de que o evento toca o territorio do Vapt (revisao de 30/11/2026). Ampla e conservadora: quem erra
    para mais so nega mais dentro do que as regras ja negavam. Verdadeira sem cwd; ou com o cwd, ou um caminho de
    qualquer texto da entrada (por qualquer leitura de _leituras, contra o cwd e cada pasta de TROCA_DE_PASTA), dentro
    de um job (estado.json acima), ou numa pasta (o cwd ou uma pasta citada) que contem um job no limite da busca. A
    biblioteca configurada deixou de ser evidencia na 0.20.1 (nº223). A pasta cortada pelo limite ou pelo orcamento,
    e a raiz de uma unidade citada como tal, contam so com uma palavra do Vapt no evento.

    Quarta rodada (30/11/2026): o caminho que nao existe tem a evidencia do ancestral mais fundo que existe (achado de
    cima para baixo, com memoria por pasta e, quando muitos nomes de uma pasta sao conferidos, com a lista dela lida de
    uma vez); esse ancestral entra na busca, menos a raiz de uma unidade, que so entra citada como tal.

    Quinta rodada (01/12/2026): esse ancestral tambem nao entra quando e a pasta do usuario ou uma acima dela; a pasta do
    usuario que entra so por CASA e base conferida so para cima; o ancestral e achado da raiz para baixo e, com muitos
    pedacos, pelas listas das pastas; e o trabalho tem o orcamento LIMITE_DE_TRABALHO."""

    def __init__(self, evento):
        self.cwd = evento.get('cwd') or None
        entrada = evento.get('tool_input')
        self.textos = [t for t in _textos(entrada) if t]
        self.texto = '\n'.join(self.textos)
        self.raiz_dada = entrada.get('root') if isinstance(entrada, dict) and \
            isinstance(entrada.get('root'), str) and entrada.get('root').strip() else None
        self.palavra_do_vapt = bool(EVIDENCIA_DO_VAPT.search(self.texto.replace('\\', '/')))
        self.casa = None
        self.trabalho = 0
        self.cansado = False
        self.orcamento = ORCAMENTO_DA_BUSCA
        self.estouro = False
        self._acima = {}
        self._buscados = {}
        self._lit = None
        self._tipos = {}
        self._existentes = {}
        self._filhos = {}
        self._consultas = {}
        self._no_territorio = {}

    # -------------------------------------------------------------- o que existe (com memoria)
    def _ler_filhos(self, pasta):
        k = os.path.normcase(pasta)
        if k in self._filhos:
            return self._filhos[k]
        filhos = {}
        try:
            with os.scandir(pasta) as it:
                for e in it:
                    if len(filhos) >= LIMITE_DA_LISTA:
                        filhos = None
                        break
                    try:
                        tipo = 2 if e.is_dir() else 1
                    except OSError:
                        tipo = 1
                    # pelo normcase (o do sistema) e pelo lower (o do atalho dos nomes soltos)
                    filhos[os.path.normcase(e.name)] = filhos[e.name.lower()] = tipo
        except NotADirectoryError:
            filhos = {}  # um arquivo nao tem entradas (quinta rodada, 01/12/2026)
        except (OSError, ValueError):
            filhos = None
        self._filhos[k] = filhos
        return filhos

    def _tipo(self, caminho):
        """0 (nao existe), 1 (arquivo) ou 2 (pasta), com memoria; pela lista da pasta mae quando muitos nomes dela ja
        foram conferidos (o nome com ponto ou espaco no fim, til ou dois-pontos vai ao disco, que o normaliza)."""
        k = os.path.normcase(caminho)
        t = self._tipos.get(k)
        if t is not None:
            return t
        mae = os.path.dirname(caminho)
        nome = os.path.basename(caminho)
        filhos = None
        if mae and mae != caminho and nome and not re.search(r'[.\s]$|[~:]', nome):
            km = os.path.normcase(mae)
            self._consultas[km] = self._consultas.get(km, 0) + 1
            if km in self._filhos or self._consultas[km] > CONSULTAS_ANTES_DA_LISTA:
                filhos = self._ler_filhos(mae)
        if filhos is not None:
            t = filhos.get(os.path.normcase(nome), 0)
        else:
            try:
                t = 2 if stat.S_ISDIR(os.stat(caminho).st_mode) else 1
            except (OSError, ValueError):
                t = 0
        self._tipos[k] = t
        return t

    def _existente(self, caminho):
        """O ancestral mais fundo do caminho que existe (o proprio caminho, se existe), achado de cima para baixo (da
        raiz, conferindo cada nome ate o primeiro que falta, com memoria); None se nem a raiz existe."""
        if '\x00' in caminho:
            return None
        d = os.path.normpath(caminho)
        chave = os.path.normcase(d)
        if chave in self._existentes:
            return self._existentes[chave]
        # quinta rodada (01/12/2026): o caminho e partido uma vez e conferido da raiz para baixo, ate o primeiro nome
        # que falta. Subir por dirname custava o quadrado do tamanho num texto inteiro com milhares de barras (um JSON
        # sem quebra de linha gravado como conteudo)
        unidade, resto = os.path.splitdrive(d)
        if resto[:1] in ('\\', '/'):
            atual = unidade + os.sep
        else:
            atual = unidade
        partes = [p for p in re.split(r'[\\/]+', resto) if p]
        if atual:
            ka = os.path.normcase(atual)
            if ka not in self._existentes:
                self._existentes[ka] = atual if self._tipo(atual) == 2 else None
            achado = self._existentes[ka]
            if achado is None:
                self._existentes[chave] = None
                return None
        else:
            achado = None
        for parte in partes:
            proximo = os.path.join(atual, parte) if atual else parte
            kp = os.path.normcase(proximo)
            if kp in self._existentes:
                memo = self._existentes[kp]
                if memo is None or os.path.normcase(memo) != kp:
                    achado = memo  # o nome falta: o ancestral que existe ja esta na memoria
                    break
            else:
                tipo = self._tipo(proximo)
                # o primeiro nome de um caminho sem raiz tem de ser pasta, como antes
                if tipo == 0 or (not atual and tipo != 2):
                    self._existentes[kp] = achado
                    break
                self._existentes[kp] = proximo
            achado = atual = proximo
        self._existentes[chave] = achado
        return achado

    # -------------------------------------------------------------- o que conta como territorio
    def job_acima(self, caminho):
        """True se ha um estado.json no caminho ou num ancestral (pasta_do_job, com memoria das pastas vistas)."""
        d = os.path.normpath(caminho)
        vistas, achou = [], False
        while True:
            k = os.path.normcase(d)
            if k in self._acima:
                achou = self._acima[k]
                break
            vistas.append(k)
            try:
                if os.path.isfile(os.path.join(d, ESTADO_DO_JOB)):
                    achou = True
                    break
            except (OSError, ValueError):
                pass
            pai = os.path.dirname(d)
            if not pai or pai == d:
                break
            d = pai
        for k in vistas:
            self._acima[k] = achou
        return achou

    def no_territorio(self, caminho):
        """O caminho (pedido ou real) fica dentro de um job. O que nao existe tem a evidencia do ancestral mais fundo
        que existe (nenhum estado.json fica abaixo dele)."""
        try:
            base = self._existente(caminho)
            if base is None:
                return False
            k = os.path.normcase(base)
            if k not in self._no_territorio:
                alvos = [base]
                real = _real(base)
                if os.path.normcase(real) != k:
                    alvos.append(real)
                self._no_territorio[k] = any(self.job_acima(a) for a in alvos)
            return self._no_territorio[k]
        except (OSError, ValueError):
            return False

    def contem(self, pasta):
        """A busca limitada de cima para baixo: True se ha um job (estado.json) abaixo da pasta; a pasta cortada
        (limite, orcamento, raiz de unidade) conta so com uma palavra do Vapt no evento."""
        k = os.path.normcase(os.path.normpath(pasta))
        if k not in self._buscados:
            self._buscados[k] = self._buscar(os.path.normpath(pasta))
        return self._buscados[k]

    def _buscar(self, raiz):
        if _e_raiz(raiz):
            return self.palavra_do_vapt
        limite = min(BUSCA_LIMITE, self.orcamento)
        if limite <= 0:
            return self.palavra_do_vapt
        pilha, vistos = [(raiz, 0)], 0
        while pilha:
            d, nivel = pilha.pop(0)
            try:
                with os.scandir(d) as it:
                    entradas = list(it)
            except (OSError, ValueError):
                continue
            for e in entradas:
                vistos += 1
                if vistos > limite:
                    self.orcamento -= vistos
                    return self.palavra_do_vapt
                try:
                    if e.name.lower() == ESTADO_DO_JOB and e.is_file():
                        self.orcamento -= vistos
                        return True
                    if e.is_dir(follow_symlinks=False) and nivel + 1 < BUSCA_PROFUNDIDADE and \
                            e.name.lower() not in PASTAS_PULADAS:
                        pilha.append((e.path, nivel + 1))
                except OSError:
                    continue
        self.orcamento -= vistos
        return False

    # -------------------------------------------------------------- as leituras de cada pedaco do texto
    def _do_ambiente(self, nome):
        n = nome.lower()
        if n == 'pwd':
            return self.cwd
        valor = os.environ.get(nome)
        if valor is None and n == 'home':
            valor = os.path.expanduser('~')
        return valor

    def _literais(self):
        """{nome em minusculas: [valores, sem repetir]} de todas as atribuicoes literais do texto; lido uma vez, so
        quando um pedaco tem variavel (o texto grande sem $ nem % nao paga a busca)."""
        if self._lit is None:
            self._lit = self._ler_literais()
        return self._lit

    def _ler_literais(self):
        saida = {}
        for m in ATRIBUICAO_LITERAL.finditer(self.texto):
            nome = next(g for g in (m.group('b'), m.group('p'), m.group('sv'), m.group('si'), m.group('pf')) if g)
            valor = m.group('v')
            if valor[:1] in ('"', "'") and valor[-1:] == valor[:1] and len(valor) > 1:
                valor = valor[1:-1]
            valores = saida.setdefault(nome.lower(), [])
            if valor not in valores:
                valores.append(valor)
        return saida

    def _expandir(self, texto, valor_de):
        def troca(m):
            nome = next(g for g in m.groups() if g)
            v = valor_de(nome)
            return m.group(0) if v is None else v
        for _ in range(2):
            novo = USO_AMPLO_DE_VARIAVEL.sub(troca, texto)
            if novo == texto:
                break
            texto = novo
        return texto

    def _com_variaveis(self, t):
        """As expansoes de t: com cada combinacao dos valores literais (todos os valores de cada variavel, inclusive os
        redefinidos), com as do ambiente e com as duas. Acima de LIMITE_DE_COMBINACOES, o pedaco sem espaco conta como
        evidencia (estouro) e o com espaco varia uma variavel de cada vez."""
        literais = self._literais()
        nomes = []
        for m in USO_AMPLO_DE_VARIAVEL.finditer(t):
            n = next(g for g in m.groups() if g).lower()
            if n in literais and n not in nomes:
                nomes.append(n)
        primeiro = lambda n: (literais.get(n.lower()) or [None])[0]
        combinacoes = [{}]
        total = 1
        for n in nomes:
            total *= len(literais[n])
        if total <= LIMITE_DE_COMBINACOES:
            for n in nomes:
                combinacoes = [dict(c, **{n: v}) for c in combinacoes for v in literais[n]]
        elif re.search(r'\s', t):
            combinacoes = [{n: v} for n in nomes for v in literais[n]] + [{n: literais[n][-1] for n in nomes}]
        else:
            self.estouro = True
            combinacoes = [{n: literais[n][-1] for n in nomes}]
        saida = {self._expandir(t, self._do_ambiente)}
        for c in combinacoes:
            valor_de = lambda n, c=c: c.get(n.lower(), primeiro(n))
            com_literais = self._expandir(t, valor_de)
            saida.add(com_literais)
            saida.add(self._expandir(com_literais, self._do_ambiente))
        return saida

    def _leituras(self, pedaco):
        """As leituras de um pedaco: cru; com ${NOME:-valor} trocado pelo valor; sem o escape do shell (j\\ob) e com o
        escape de codigo decodificado (\\157, \\x6f, ate duas vezes); com as variaveis literais do texto (cada
        combinacao de valores), com as do ambiente, e com as duas; sem o prefixo \\\\?\\, \\\\?\\UNC\\ e //?/; sem o
        provedor do PowerShell (FileSystem::); file:// com o %XX decodificado e sem o host local (localhost,
        127.0.0.1); sem o prefixo de revisao (HEAD:caminho); e, com curinga, chaves ou variavel que sobra, a pasta mais
        funda sem eles (o caminho literal tambem fica)."""
        t = pedaco.strip().strip('\'"`')
        if not LEITURA_A_MAIS.search(t):
            return {t}
        if '$(pwd)' in t.lower() and self.cwd:
            t = re.sub(r'\$\(pwd\)', lambda m: self.cwd, t, flags=re.IGNORECASE)
        cruas = {t}
        if '${' in t:
            cruas.add(VALOR_PADRAO.sub(r'\1', t))
        if '\\' in t:
            for c in list(cruas):
                cruas.add(re.sub(r'\\(.)', r'\1', c))
                um = _sem_escape_de_codigo(c)
                cruas.update((um, _sem_escape_de_codigo(um)))
        variantes = set()
        for c in cruas:
            variantes.add(c)
            if '$' in c or '%' in c:
                variantes.update(self._com_variaveis(c))
        saida = set()
        for v in variantes:
            formas = {v}
            m = PREFIXO_UNC_LONGO.match(v)
            if m:
                formas.add('\\\\' + v[m.end():])
            elif PREFIXO_LONGO.match(v):
                formas.add(v[PREFIXO_LONGO.match(v).end():])
            m = PROVEDOR_DO_POWERSHELL.match(v)
            if m:
                formas.add(v[m.end():])
            if v[:5].lower() == 'file:':
                r = HOST_LOCAL_DO_FILE.sub('', _sem_percentual(v[5:]))
                r = re.sub(r'^//(?=/)', '', r)
                formas.add(r[1:] if re.match(r'^/[A-Za-z]:', r) else r)
            m = re.match(r'^[^\\/:\s]{2,}:(?!//)(.+)$', v)
            if m:
                formas.add(m.group(1))
            for f in formas:
                saida.add(f)
                incerto = NOME_INCERTO.search(f)
                if incerto:
                    fixo = f[:incerto.start()]
                    corte = max(fixo.rfind('/'), fixo.rfind('\\'))
                    saida.add(fixo[:corte + 1] if corte >= 0 else '')
        return saida

    def _resolver(self, leitura, bases):
        """O caminho absoluto da leitura: o absoluto direto; o relativo a unidade (C:pai) contra cada base da mesma
        unidade; o relativo contra cada base. Sem limite de tamanho: o caminho e normalizado (o /./ repetido some), e o
        que nao existe custa so o ancestral que existe (quarta rodada)."""
        c = leitura.strip()
        if '://' in c or '\n' in c or '\x00' in c:
            return []
        m = re.match(r'^([A-Za-z]):(?![\\/])(.*)$', c)
        if m:
            saida = []
            for b in bases:
                if os.path.splitdrive(b)[0].lower() == m.group(1).lower() + ':':
                    saida.append(os.path.normpath(os.path.join(b, m.group(2))))
            return saida or [os.path.normpath(m.group(1) + ':\\' + m.group(2))]
        if not c:
            return list(bases)
        if c[0] in '/\\~' or re.match(r'^[A-Za-z]:[\\/]', c) or c.lower().startswith('file:'):
            return [_absoluto(c, self.cwd)]
        return [_absoluto(c, b) for b in bases]

    def _pedacos(self, texto):
        """Os pedacos do texto que podem ser caminho: o texto inteiro, o que esta entre aspas, os literais em sequencia
        juntos (os.path.join, +, Path / 'x'), as palavras soltas (com e sem chaves e colchetes nas pontas; com o espaco
        escapado, a palavra seguinte junto; com ${NOME:-valor}, o valor) e os candidatos das regras."""
        pedacos = {texto}
        for m in re.finditer(r'"([^"\n]*)"|\'([^\'\n]*)\'', texto):
            pedacos.add(m.group(1) if m.group(1) is not None else m.group(2))
        for m in LITERAIS_EM_SEQUENCIA.finditer(texto):
            s, junto, fim = m.group(0), None, 0
            for lit in re.finditer(LITERAL, s):
                valor = re.sub(r'''^[rRbBuUfF]{0,2}["']|["']$''', '', lit.group(0))
                if junto is None:
                    junto = valor
                else:
                    sep = re.search(r'[,+/]', s[fim:lit.start()])
                    junto += ('' if sep and sep.group(0) == '+' else '/') + valor
                fim = lit.end()
            if junto:
                pedacos.add(junto)
        for parte in list(pedacos):
            partes = [parte]
            if '${' in parte:
                partes.append(VALOR_PADRAO.sub(r'\1', parte))
            for pt in partes:
                palavras = re.split(r'[\s|;&<>(),=]+', pt)
                if '\\ ' in pt:
                    palavras += re.split(r'(?:(?<!\\)\s|[|;&<>(),=])+', pt)
                for p in palavras:
                    p = p.strip('\'"`^@')
                    if p.startswith('-'):
                        p = re.sub(r'^-\w+:(?!/)', '', p)  # -Path:C:\x, como em candidatos
                    if p:
                        pedacos.add(p)
                        pedacos.add(p.strip('{}[]'))
        # os candidatos das regras; no texto grande (um conteudo gravado), as palavras acima ja os cobrem e a volta
        # dupla so gastaria tempo
        if len(texto) <= LIMITE_DOS_CANDIDATOS:
            pedacos.update(candidatos(texto))
        return [p for p in pedacos if p and not p.startswith('-') and '\n' not in p]

    def _bases(self):
        """O cwd, as pastas de TROCA_DE_PASTA, o root dado e, com o texto que leva a pasta do usuario, a pasta do
        usuario. Cada troca de pasta entra pela cadeia (contra a pasta corrente, na ordem do texto, como o shell a
        segue; o alvo absoluto tambem) e cruzada contra as bases anteriores (o gancho nao sabe qual cd roda). A cadeia
        entra sempre, ate LIMITE_DA_CADEIA (o estouro conta como evidencia); a cruzada, ate LIMITE_DE_BASES."""
        bases = [os.path.normpath(self.cwd)]
        if self.raiz_dada:
            bases.append(_absoluto(self.raiz_dada, self.cwd))
        corrente = bases[0]
        for m in TROCA_DE_PASTA.finditer(self.texto):
            leituras = self._leituras(m.group(1))
            seguidas = [p for leitura in leituras for p in self._resolver(leitura, [corrente])]
            cruzadas = [p for leitura in leituras for p in self._resolver(leitura, list(bases))]
            crua = m.group(1).strip().strip('\'"`')
            if crua and not NOME_INCERTO.search(crua):
                proxima = self._resolver(crua, [corrente])
                corrente = proxima[0] if proxima else corrente
            for p in seguidas:
                if p not in bases:
                    if len(bases) >= LIMITE_DA_CADEIA:
                        self.estouro = True
                        return bases
                    bases.append(p)
            for p in cruzadas:
                if p not in bases and len(bases) < LIMITE_DE_BASES:
                    bases.append(p)
        if CASA.search(self.texto):
            casa = os.path.normpath(os.path.expanduser('~'))
            # a pasta do usuario que entra so por CASA (nem cwd nem troca de pasta): conferida so para cima
            if os.path.normcase(casa) not in {os.path.normcase(b) for b in bases}:
                self.casa = casa
                bases.append(casa)
        return bases

    def _casa_ou_acima(self, pasta):
        """True para a pasta do usuario e as pastas acima dela: o ancestral de um caminho que nao existe que cai nelas
        nao entra na busca de cima para baixo (quinta rodada, 01/12/2026: '~/lib/x', o alias do Vite, levava a casa
        inteira para a busca). A casa citada como tal (~, $HOME) existe e entra como pasta citada."""
        try:
            return _dentro_de(os.path.expanduser('~'), pasta)
        except (OSError, ValueError):
            return True

    def _ancestral_pela_lista(self, base, leitura):
        """O ancestral mais fundo que existe da leitura relativa contra a base, achado pelas listas das pastas (lidas
        uma vez cada), quando um nome dela falta; None quando o caminho existe inteiro ou quando a lista nao decide
        (entao o caminho vai ao disco, como antes). Quinta rodada (01/12/2026): o conteudo com milhares de caminhos
        relativos de pastas que ainda nao existem (saida/N/peca.png) nao vai ao disco caminho a caminho. O nome com
        ponto ou espaco no fim, til ou dois-pontos (que o Windows normaliza ou le como unidade), o . e o .., a lista
        grande demais ou ilegivel deixam a decisao com o disco."""
        c = leitura.strip().strip('\'"').replace('\\', '/')
        if not c or c[0] == '/' or ':' in c or '~' in c:
            return None
        nomes = [n for n in c.split('/') if n]
        if not nomes or any(n in ('.', '..') or n[-1] in '. \t' for n in nomes):
            return None
        pasta = base
        for i, nome in enumerate(nomes):
            if os.name == 'nt' and re.search(r'[<>"|?*\x00-\x1f]', nome):
                return pasta  # nome que o Windows nao aceita: nao existe
            filhos = self._ler_filhos(pasta)
            if filhos is None:
                return None
            # no Windows, a lista guarda tambem o nome em minusculas (o lower e mais barato que o normcase)
            tipo = filhos.get(nome.lower() if os.name == 'nt' else nome)
            if not tipo:
                return pasta
            pasta = os.path.join(pasta, nome)
            if tipo != 2 and i + 1 < len(nomes):
                return pasta  # um arquivo no meio do caminho e o ancestral (nada existe abaixo dele)
        return None

    def _cansou(self, peso):
        """Soma o peso de uma conferencia de caminho (1 pela lista, 4 pelo disco); True acima de LIMITE_DE_TRABALHO
        (quinta rodada, 01/12/2026)."""
        self.trabalho += peso
        if self.trabalho > LIMITE_DE_TRABALHO:
            self.cansado = True
        return self.cansado

    # -------------------------------------------------------------- a decisao
    def tem_evidencia(self):
        if not self.cwd:
            return True
        try:
            return self._tem_evidencia()
        except (OSError, ValueError, RecursionError, MemoryError):
            return True  # duvida: a evidencia que nao se confere conta

    def _tem_evidencia(self):
        cwd = os.path.normpath(self.cwd)
        if self.no_territorio(cwd):
            return True
        bases = self._bases()
        # as bases (a pasta do cd, o root, a do usuario) tambem sao conferidas; a busca de cima para baixo e so no cwd e
        # nas pastas citadas
        if self.estouro or any(self.no_territorio(b) for b in bases):
            return True
        pedacos = set()
        for s in self.textos:
            pedacos.update(self._pedacos(s))
        if len(pedacos) > LIMITE_DE_PEDACOS:
            pedacos = {p for p in pedacos if CARA_DE_CAMINHO.search(p)}
            if len(pedacos) > LIMITE_DE_PEDACOS:
                return True
        # quinta rodada (01/12/2026): os pedacos com cara de caminho absoluto primeiro, para o orcamento de trabalho, se
        # estourar, cortar so os relativos
        pedacos = sorted(pedacos, key=lambda p: (not ABSOLUTO_NO_COMECO.match(p.strip().strip('\'"`')), p))
        pastas, vistos, soltos, citadas = [cwd], set(), [], set()
        muitos = len(pedacos) > CONSULTAS_ANTES_DA_LISTA
        # com muitos pedacos, a lista de cada base (lida uma vez) separa o nome solto que nao existe em nenhuma: o
        # ancestral dele e a propria base, ja conferida (o conteudo grande, como um SVG, nao vai ao disco palavra a
        # palavra). Uma base sem lista (grande demais, ilegivel) desliga o atalho
        listas = [self._ler_filhos(b) for b in bases] if muitos else [None]
        if any(lista is None for lista in listas):
            listas = None
        # quinta rodada (01/12/2026): o caminho relativo cujo primeiro nome nao e entrada de nenhuma base tem, contra
        # cada uma, a propria base como ancestral mais fundo que existe (ja conferida)
        listas_dos_primeiros = listas
        casa = os.path.normcase(self.casa) if self.casa else None

        def cita(pasta):
            kp = os.path.normcase(pasta)
            if kp not in citadas:
                pastas.append(pasta)
                citadas.add(kp)

        for pedaco in pedacos:
            if self.cansado:
                break
            if listas is not None and not NOME_COM_ALGO_A_MAIS.search(pedaco) and pedaco not in ('.', '..'):
                nome = pedaco.lower()
                if not any(nome in lista for lista in listas):
                    continue
            for leitura in self._leituras(pedaco):
                if self.estouro:
                    return True
                if self.cansado:
                    break
                leitura = leitura.strip()
                if not leitura:
                    continue  # a parte fixa vazia e a propria base, ja conferida
                com_barra = bool(re.search(r'[\\/]', leitura))
                # a barra solta (a divisao, o fim de uma tag) nao cita a raiz
                so_barra = not leitura.strip('\\/')
                relativa = not (leitura[0] in '/\\~' or re.match(r'^[A-Za-z]:[\\/]', leitura) or
                                leitura.lower().startswith('file:'))
                if relativa and listas_dos_primeiros is not None:
                    primeiro = _primeiro_nome(leitura)
                    if primeiro is not None and not any(primeiro in lista for lista in listas_dos_primeiros):
                        continue
                # o nome solto (sem barra) que nao e entrada da base nao existe, e o ancestral dele e a propria base,
                # ja conferida: com muitos pedacos, a lista da base (lida uma vez) poupa o disco e o resto do caminho
                simples = muitos and relativa and not com_barra and leitura not in ('.', '..') and \
                    not re.search(r'[.\s]$|[~:]', leitura)
                nome = os.path.normcase(leitura) if simples else None
                for base in bases if relativa else bases[:1]:
                    # quinta rodada: contra a pasta do usuario que entrou so por CASA, a leitura e conferida so para
                    # cima (no_territorio), e o . e o .. (so pontos e barras) nem isso: o cwd nao vira a casa
                    da_casa = casa is not None and os.path.normcase(base) == casa
                    if da_casa and not leitura.strip('\\/.'):
                        continue
                    if simples:
                        filhos = self._ler_filhos(base)
                        if filhos is not None and nome not in filhos:
                            continue
                    elif muitos and relativa and com_barra:
                        # quinta rodada: com muitos pedacos, o caminho relativo que nao existe tem o ancestral achado
                        # pelas listas das pastas; a decisao e a mesma do caminho pelo disco (abaixo)
                        anc = self._ancestral_pela_lista(base, leitura)
                        if anc is not None:
                            ka = os.path.normcase(anc)
                            if ka == os.path.normcase(base):
                                continue  # a propria base, ja conferida
                            if self._cansou(1):
                                break
                            if self.no_territorio(anc):
                                return True
                            if not da_casa:
                                if not _e_raiz(anc) and not self._casa_ou_acima(anc) and _dentro_de(anc, base):
                                    cita(anc)
                                soltos.append(leitura)
                            continue
                    for caminho in self._resolver(leitura, [base]):
                        k = os.path.normcase(caminho)
                        if k in vistos:
                            continue
                        if self._cansou(4):
                            break
                        if self.no_territorio(caminho):
                            return True
                        if da_casa:
                            continue
                        vistos.add(k)
                        existe = self._existente(caminho)
                        if existe is None:
                            continue
                        if os.path.normcase(existe) == k:
                            pasta = existe if self._tipo(existe) == 2 else \
                                (os.path.dirname(existe) if com_barra else None)
                            if pasta and not so_barra and (pasta == existe or not _e_raiz(pasta)):
                                cita(pasta)
                        elif com_barra:
                            # o caminho nao existe: a pasta mais funda que existe entra na busca quando o proprio
                            # pedaco a alcanca (abaixo da base do relativo; nunca a raiz, que so conta citada como
                            # tal, nem a pasta do usuario ou uma acima dela, quinta rodada); o relativo e tentado de
                            # novo contra as pastas citadas
                            if not _e_raiz(existe) and not self._casa_ou_acima(existe) and \
                                    (not relativa or _dentro_de(existe, base) and
                                     os.path.normcase(existe) != os.path.normcase(base)):
                                cita(existe)
                            if relativa:
                                soltos.append(leitura)
                    if self.cansado:
                        break
        # o relativo que nao existe contra as bases, junto de cada pasta citada (os.path.join(pasta, 'a/b/x.psd'));
        # com muitos pedacos, a lista da pasta pula o que tem o primeiro nome fora dela (quinta rodada)
        # (o arquivo citado fica de fora: abaixo dele nada existe, e ele ja foi conferido; a pasta e a de fora do laco)
        outras = [p for p in dict.fromkeys(pastas) if os.path.normcase(p) != os.path.normcase(cwd) and
                  self._tipo(p) == 2][:LIMITE_DE_BASES]
        soltos = [(leitura, _primeiro_nome(leitura)) for leitura in dict.fromkeys(soltos)]
        for pasta in outras:
            if self.cansado:
                break
            filhos = self._ler_filhos(pasta) if muitos else None
            for leitura, primeiro in soltos:
                if filhos is not None and primeiro is not None and primeiro not in filhos:
                    continue  # o primeiro nome falta: o ancestral e a propria pasta, ja conferida
                anc = self._ancestral_pela_lista(pasta, leitura) if muitos else None
                if anc is not None and os.path.normcase(anc) == os.path.normcase(pasta):
                    continue
                if self._cansou(1 if anc is not None else 4):
                    break
                if self.no_territorio(anc if anc is not None else os.path.normpath(os.path.join(pasta, leitura))):
                    return True
        # a busca de cima para baixo roda mesmo com o orcamento de trabalho estourado (o cwd primeiro)
        feitas = set()
        for pasta in pastas:
            k = os.path.normcase(pasta)
            if k in feitas:
                continue
            feitas.add(k)
            if self.contem(pasta):
                return True
        return self.palavra_do_vapt if self.cansado else False


def decidir(evento):
    """'deny' ou None."""
    return decidir_com_motivo(evento)[0]


def main():
    try:
        evento = json.loads(sys.stdin.buffer.read().decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return 0
    if not isinstance(evento, dict):
        return 0
    decisao, motivo = decidir_com_motivo(evento)
    if decisao == 'deny':
        saida = json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                                   'permissionDecisionReason': motivo}}, ensure_ascii=False)
        sys.stdout.buffer.write(saida.encode('utf-8') + bytes([10]))
        sys.stdout.buffer.flush()
    return 0


if __name__ == '__main__':
    sys.exit(main())
