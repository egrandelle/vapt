---
description: Prepara e confere o ambiente do Vapt (Python, versões fixadas, psd-tools com o compositor, fontTools, Playwright e pypdfium2, o Chromium fixado com um teste de fonte, o autoteste do render com a fonte gerada pelo motor, isolador de memória e teto do modo de dados) e diz o que fazer quando algo falha. Use quando o DA pedir para conferir a instalação, quando outra skill do Vapt mandar rodar o doctor ou quando o motor não responder.
---

# Doctor do Vapt

Quem prepara e confere o ambiente é o plugin. Você roda a linha do preparo e o comando do motor e explica o resultado ao DA em português simples.

Regras desta skill:
- Nunca calcule geometria, posição, escala ou limite.
- Nunca dispare render nem aprovação.
- Nunca leia PSD, PSB ou arquivo de fonte, nem peça para ver um.
- Nunca instale pacote, nunca mexa na pasta `venv` e nunca edite arquivo do plugin. A única exceção é a linha do preparo do passo 1, que o próprio plugin traz. Fora dela, a correção é sempre a que o motor diz no O QUE FAZER.

## Passos

1. Prepare o ambiente. Rode numa linha só, pela ferramenta Bash, com timeout de 600000 ms:

   ```
   python -I -B "${CLAUDE_PLUGIN_ROOT}/scripts/preparar_ambiente.py" --raiz "${CLAUDE_PLUGIN_ROOT}" --dados "${CLAUDE_PLUGIN_DATA}"
   ```

   Na ferramenta PowerShell, rode a mesma linha. Na primeira vez e depois de uma atualização do plugin, o preparo pode levar alguns minutos. Se a ferramenta mover o comando para segundo plano, espere o aviso de que ele terminou antes de seguir.
   - Se a ferramenta disser que o comando passou do tempo, rode a linha deste passo de novo, uma vez só. O pip reaproveita o que já baixou. Se passar do tempo de novo, diga ao DA que isso é um caso para avisar a Trezion e pare aqui.
   - Se o `python` não for encontrado, inclusive com a mensagem que manda instalar o Python pela Microsoft Store, diga ao DA que o Python 3.14 precisa estar instalado, com a opção de pôr no PATH marcada no instalador. Diga também que, depois de instalar, ele fecha e abre o Claude Code. Pare aqui.
   - Se a saída não for uma linha que começa com `Vapt:`, por exemplo quando o python diz que não achou o arquivo, diga ao DA que a instalação do plugin está incompleta e que ele reinstala o Vapt em `/plugin` ou avisa a Trezion. Pare aqui.
   - Se a linha começar com `Vapt: ambiente Python pronto` ou com `Vapt: ambiente Python criado`, o preparo deu certo: siga ao passo 2. Se a linha trouxer também um aviso, por exemplo do Chromium, explique o aviso ao DA em português simples.
   - Com qualquer outra linha `Vapt:`, explique ao DA, em português simples, o que ela diz, e pare aqui.
2. Leia `${CLAUDE_PLUGIN_DATA}/interpretador.json` com a ferramenta Read.
   - Se ele não existir, o preparo não terminou. Leia `${CLAUDE_PLUGIN_DATA}/preparo.json`, se existir. Se o campo `situacao` for `em_andamento`, diga ao DA que o preparo não terminou: outra sessão pode estar preparando agora, ou ele foi cortado. Peça para esperar alguns minutos e conferir de novo. Senão, diga em que etapa o preparo parou (campo `etapa_que_falhou`). Nos dois casos, diga que o detalhe técnico está em `${CLAUDE_PLUGIN_DATA}/preparo.log`. Se nenhum dos dois arquivos existir, explique a linha do passo 1. Pare aqui.
   - Guarde o campo `python`. Ele é o caminho do Python do ambiente, chamado de PY abaixo.
3. Compare o campo `plugin_root` com `${CLAUDE_PLUGIN_ROOT}`, sem diferenciar maiúsculas de minúsculas nem barra normal de barra invertida. Você só chega aqui quando o passo 1 deu uma linha de sucesso, porque com outra linha o doctor já parou. Se forem diferentes, o ambiente não acompanhou a versão instalada do plugin: diga ao DA que isso é um caso para avisar a Trezion e pare.
4. O teto do modo de dados configurado é `${user_config.teto_modo_dados}`. Chame esse valor de TETO. Se ele não for exatamente `a`, `b` ou `c`, o teto não foi configurado: avise o DA que ele configura em `/plugin`, aba Installed, plugin vapt, opção Configure, e rode o passo 5 sem a parte `--teto-modo-dados TETO`.
5. Rode numa linha só, pela ferramenta Bash:

   ```
   "PY" -I -B -m vapt --envelope --teto-modo-dados TETO doctor
   ```

   Na ferramenta PowerShell, ponha `& ` antes do caminho entre aspas. O teste do isolador, o teste de fonte no navegador e o autoteste do render levam alguns segundos. O autoteste do render desenha uma página de referência com uma fonte que o próprio motor gera e compara com a imagem gravada no plugin: ele não usa fonte do DA nem dispara render de job.
6. A saída é uma linha JSON, o envelope do motor. Explique pelo campo `codigo`:
   - `0`: o ambiente está pronto. Se `contagens.avisos` for maior que zero, conte quantos avisos há.
   - `3`: alguma verificação falhou. Diga ao DA o que está no campo `o_que_fazer`, com as palavras do motor.
   - `9`: este sistema ainda não tem o isolador de memória. O Vapt só lê PSD no Windows por enquanto.
   - `1` ou `2`: erro do motor. Rode o passo 5 de novo uma vez. Se o erro continuar, diga ao DA, sem passar comando a ele, que a conferência da instalação travou e que isso é um caso para avisar a Trezion.
7. Para o detalhe de cada verificação, leia `${CLAUDE_PLUGIN_DATA}/doctor.json`. Ele só tem fatos do ambiente (versões, caminhos da instalação, números do teste do isolador), sem nada de job. Liste ao DA só as verificações com `situacao` igual a `falha` ou `aviso`, com o título e o `o_que_fazer` de cada uma.

Lembre o DA de não usar `/feedback`, `/bug` nem `/share` numa sessão com job de cliente, porque esses comandos enviam a conversa.
