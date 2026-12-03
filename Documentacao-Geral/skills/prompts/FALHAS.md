# Prompts que falharam, como ajustamos e como validamos

## 1. Cadastro com senha forte ([PRM-04](PRM-04-cadastro-senha-forte.md))

- **O que falhou:** um login com acento era recusado pela API sem explicar o motivo.
- **Ajuste:** a regra do login entrou no pedido; a tela passou a avisar e validar antes do envio.
- **Validação:** testes do frontend e revisão da equipe.

## 2. Limpeza de código sem uso ([PRM-06](PRM-06-remover-codigo-morto.md))

- **O que falhou:** arquivos "índice" foram apontados como sem uso (falso positivo).
- **Ajuste:** pedir a remoção só do comprovadamente sem uso, confirmando um arquivo por vez.
- **Validação:** conferência arquivo por arquivo, testes, lint e build.

## 3. Permissão do administrador ([PRM-09](PRM-09-ajustes-do-site.md), item 6)

- **O que falhou:** o pedido não trazia como reproduzir o erro, e a IA não encontrou a causa.
- **Ajuste necessário:** informar o login usado, o perfil exibido no menu e a tela em que a mensagem apareceu.
- **Validação:** ainda pendente. O item não é dado como resolvido.

## 4. Material citando uma função removida

- **O que falhou:** ao montar apresentações e documentação, a IA incluiu a calculadora de m², retirada do site em 17/11. Ela se baseou em capturas e textos antigos.
- **Como foi percebido:** na revisão do histórico do Git (commit `1d9434a`).
- **Ajuste:** o roteiro de apresentação foi corrigido. Conferir cada funcionalidade no código atual antes de documentar.
