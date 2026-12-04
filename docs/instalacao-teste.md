# Teste de instalação do plugin a partir do repositório privado

Este roteiro instala o plugin `vapt` de um marketplace adicionado por URL git (HTTPS). Ele serve para o critério de pronto do M1 (arquitetura-v1.md, 9.2):
- o plugin instala do marketplace git;
- é copiado para o cache da versão;
- o doctor cria o ambiente Python na primeira vez que uma skill do Vapt roda;
- o doctor mínimo passa;
- cada passo manual é contado;
- a primeira criação do ambiente é medida contra o timeout de 600 s da linha de preparo do doctor.

O plugin não tem ganchos desde a 0.22.0 (decisão 226, item 5). Abrir uma sessão do Claude Code não roda nada do Vapt. O ambiente é preparado pelo doctor (`/vapt:doctor`), que as outras skills chamam quando o ambiente falta ou quando o plugin foi atualizado.

Um marketplace adicionado por caminho local carrega o plugin no lugar, sem cópia para o cache e sem fixar a versão (https://code.claude.com/docs/en/plugins/loading.md, In-place and copied plugins). Por isso o teste usa a URL git, e nunca a pasta local do repositório.

Nada aqui foi executado ainda. Adicionar o marketplace e instalar o plugin muda a configuração do usuário e depende do push do repositório, que precisa de autorização.

## O que já vale nesta máquina

| Item | Situação conferida |
|---|---|
| Claude Code | 2.1.300 (`claude --version`). O `/plugin install ... --marketplace` pede 2.1.275 ou mais novo, o `claude plugin install ... --marketplace` pede 2.1.292, e campo `options` em `userConfig` pede 2.1.271 |
| Python no PATH | `C:\Python314\python.exe`, Python 3.14.2. Também existe o atalho `python3` da Microsoft Store em `WindowsApps`; o doctor chama `python`, sem o 3 |
| Remoto do repositório | `https://github.com/egrandelle/vapt.git`, ramo `main` |
| Credencial do git | `credential.helper = manager` (Git Credential Manager). Não há chave SSH, então o caminho é HTTPS |

## Passos manuais

Cada passo numerado é uma ação de quem instala. Anote o tempo e o que aparecer na tela em cada um.

### Uma vez, antes de instalar (Trezion)

1. **Publicar o repositório.** Fazer commit e push do `main` com o M1 para `https://github.com/egrandelle/vapt.git`. O repositório continua privado.
2. **Guardar a credencial do GitHub no git.** O Claude Code clona com as credenciais que o git já tem e desliga os pedidos de senha do git, então a clonagem falha em vez de perguntar (https://code.claude.com/docs/en/plugins/install.md, Add a private marketplace). Num terminal comum, rode:

   ```
   git ls-remote https://github.com/egrandelle/vapt.git
   ```

   Se o Git Credential Manager abrir o navegador, entre na conta do GitHub. O passo termina quando o comando lista o `HEAD` sem pedir nada.

### Na máquina de teste

3. **Conferir o Python no PATH do usuário.** No PowerShell, rode `python --version` e confira `Python 3.14.x`. O app desktop no Windows não lê o perfil do PowerShell, então o Python tem de estar no PATH das variáveis de ambiente do usuário ou do sistema, e o app precisa ser reaberto depois de qualquer mudança (https://code.claude.com/docs/en/desktop.md).
4. **Adicionar o marketplace.** Numa sessão do Claude Code:

   ```
   /plugin marketplace add https://github.com/egrandelle/vapt.git
   ```

   O esperado é `Successfully added marketplace: vapt`. O nome vem do campo `name` de `.claude-plugin/marketplace.json`. A URL vai com `https://`, porque sem o prefixo o Claude Code lê `owner/repo` do GitHub (mesma página, Add a marketplace).
5. **Instalar o plugin.** Na mesma sessão:

   ```
   /plugin install vapt@vapt
   ```

   Escolha o escopo do usuário. O diálogo de configuração abre e pede o **Teto do modo de dados**. Para o teste interno sem autorização de envio de material de cliente, escolha `c` (arquitetura-v1.md, 7.4).

   Pelo terminal, os passos 4 e 5 viram um comando só, que não abre o diálogo e recebe o teto por `--config` (https://code.claude.com/docs/en/plugins/components.md, Ask the user for configuration values):

   ```
   claude plugin install vapt --marketplace https://github.com/egrandelle/vapt.git --config teto_modo_dados=c
   ```

6. **Abrir uma sessão nova, Local, numa pasta de trabalho.** Plugins não funcionam em sessão na nuvem nem em WSL (https://code.claude.com/docs/en/desktop.md). Abrir a sessão não prepara nada, porque o plugin não tem ganchos.
7. **Rodar o doctor.** Na sessão:

   ```
   /vapt:doctor
   ```

   Na primeira vez, o doctor prepara o ambiente antes de conferir. O Claude roda o `preparar_ambiente.py` pela ferramenta Bash, numa linha só, com timeout de 600000 ms, e mostra a linha de situação do preparo, que começa por `Vapt: `. Se a ferramenta mandar o comando para segundo plano, o Claude espera o aviso de que terminou. Marque o tempo do pedido até a linha do preparo.

   Aprove cada pedido de permissão e conte quantos foram. O esperado é um pedido do Bash para o preparo, um de leitura do `interpretador.json`, um do Bash para o motor e um de leitura do `doctor.json`.

   Rodar outra skill do Vapt primeiro dá no mesmo: sem o `interpretador.json`, a skill chama o doctor, que prepara o ambiente, e depois volta ao que o DA pediu.

**Total: 7 passos manuais na primeira instalação.** Os passos 1 e 2 são da Trezion e acontecem uma vez. Os passos 3 a 7 se repetem em cada máquina, e numa máquina com o Python já no PATH o passo 3 é só a conferência. Em cada sessão nova depois disso, o único passo manual é aprovar os pedidos de permissão das skills.

## O que conferir depois do passo 7

Os caminhos abaixo saem de https://code.claude.com/docs/en/plugins/loading.md (Find plugins on disk). O id da pasta de dados troca por `-` todo caractere que não seja letra, número, `_` ou `-` (https://code.claude.com/docs/en/plugins/components.md, Reference plugin paths and store data), então `vapt@vapt` vira `vapt-vapt`.

| Conferência | Onde | Esperado |
|---|---|---|
| Clone do marketplace | `~/.claude/plugins/marketplaces/vapt/` | o repositório inteiro |
| Cópia da versão no cache | `~/.claude/plugins/cache/vapt/vapt/0.1.0/` | só a pasta `plugins/vapt`, sem `dev/` nem `docs/`, e sem pasta `hooks/` |
| Ambiente Python | `~/.claude/plugins/data/vapt-vapt/venv/` | venv com os pacotes do lock |
| Interpretador | `~/.claude/plugins/data/vapt-vapt/interpretador.json` | `plugin_root` aponta para a pasta do cache, e nunca para o repositório (defeito b do predecessor) |
| Tempo da primeira criação | `~/.claude/plugins/data/vapt-vapt/preparo.json`, campos `tempo_s` e `etapas` | anotar o total e o tempo de cada etapa. Se o total chegar perto de 600 s, o preparo encosta no timeout da linha de preparo do doctor, e o caso volta para a Trezion |
| Saída do pip | `~/.claude/plugins/data/vapt-vapt/preparo.log` | sem erro de hash |
| Doctor | `~/.claude/plugins/data/vapt-vapt/doctor.json` | `codigo` 0. Os dois testes do isolador com `situacao` ok e o filho que estoura com o pico abaixo do teto |
| Linha do preparo no doctor | a resposta do doctor no passo 7 | uma linha só, começando por `Vapt: ambiente Python criado em` |
| Doctor seguinte | rodar `/vapt:doctor` de novo, na mesma sessão ou em outra | a linha do preparo diz `sem mudança`, e o preparo leva menos de um segundo |
| Sessão sem o Vapt | abrir uma sessão em outra pasta e mandar uma mensagem sem chamar skill do Vapt | nenhuma linha `Vapt:` na sessão, e o `preparo.json` não muda |

## Teste de versão fixada e de atualização

1. Faça um commit qualquer no repositório (por exemplo, numa doc) sem mudar o `version` de `plugin.json`, e faça push.
2. Rode `claude plugin update vapt@vapt`. O esperado é `vapt is already at the latest version (0.1.0).`, porque a versão do manifesto vem primeiro (https://code.claude.com/docs/en/plugins/loading.md, How Claude Code computes the version).
3. Mude o `version` para `0.1.1` sem mexer no lock, faça push e rode `claude plugin update vapt@vapt`. O esperado é uma pasta nova `cache/vapt/vapt/0.1.1/`.
4. Rode a primeira skill do Vapt depois da atualização, sem abrir sessão nova (por exemplo, `/vapt:doctor`). Se o Claude Code avisar que a atualização só vale depois de recarregar os plugins, siga o aviso dele. Uma skill que não seja o doctor vê o `plugin_root` diferente e chama o doctor, que religa. A linha do preparo tem de dizer que o motor foi religado à versão instalada, sem recriar o ambiente. O `preparo.json` mostra `acao: religar`, com só as etapas `motor` e `conferir`.
5. Mude uma linha do lock (por exemplo, numa versão nova autorizada de um pacote), faça push, atualize e rode a primeira skill do Vapt, do mesmo jeito do passo 4. O esperado é `acao: recriar` e o ambiente recriado do zero.
6. Anote o tempo de cada caso.

## Limpeza depois do teste

- `claude plugin uninstall vapt@vapt` apaga também a pasta de dados, a não ser que se passe `--keep-data` (https://code.claude.com/docs/en/plugins/manifest-reference.md, Environment variables).
- `/plugin marketplace remove vapt` tira o marketplace.

As duas ações mudam a configuração do usuário e só rodam com autorização.

## O que pode dar errado e como reconhecer

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| A clonagem falha sem pedir senha | o git não tem credencial guardada para o GitHub | refazer o passo 2 |
| O doctor diz que o `python` não foi encontrado e que o Python 3.14 precisa estar instalado e no PATH do usuário | o `python` não está no PATH que o app enxerga, ou o PATH aponta para o atalho da Microsoft Store | conferir `where python` no PowerShell, pôr o 3.14 no PATH do usuário, reabrir o app e rodar `/vapt:doctor` de novo |
| A linha do preparo diz que o Python do PATH é outro | o primeiro `python` do PATH não é o 3.14 | pôr o 3.14 antes no PATH do usuário, reabrir o app e rodar `/vapt:doctor` de novo |
| A linha do preparo diz que outra sessão está preparando | duas sessões rodaram uma skill do Vapt juntas na primeira vez | esperar alguns minutos e rodar `/vapt:doctor` de novo; uma trava mais velha que `ambiente.trava_preparo_max_s` é retomada sozinha |
| A linha do preparo diz que faltou a pasta de dados | o preparo rodou sem `--dados` e sem `CLAUDE_PLUGIN_DATA` | caso para a Trezion: a skill doctor passa a pasta de dados do plugin na linha do preparo |
| `preparo.json` com `etapa_que_falhou: pip_lock` | rede, proxy ou hash | ler o `preparo.log`; um erro de hash nunca se contorna, e a Trezion confere o lock |
