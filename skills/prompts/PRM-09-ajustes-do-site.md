# PRM-09 · Ajustes mínimos no site

- **Data:** 1º de dezembro de 2026
- **Ferramenta:** Claude Code (Anthropic)
- **Situação:** 5 de 6 itens atendidos; o item 6 continua em aberto
- **Commits:** [`9eb8458`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/9eb8458), [`ebd01ea`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/ebd01ea), [`34a4055`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/34a4055), [`e837a55`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/e837a55)

## Prompt (texto original)

```text
detalhes mínimos:
1 - falta opção para deletar categorias na aba papel.
2 - Não da para editar a categoria
3 - quando clicka no botão novo tipo de papel, deixar selecionado por default +criar nova categoria dentro da seleção da categoria
4 - adicionar ícone do olho para ver a senha nas configurações de mudar a senha
5 - opção de confirmar mudança de senha
6 - usuário administrador não consegue gerar relatório, diz que somente administrador consegue gera-los (conta de administrador não esta conseguindo efetuar ações de administrador)(isso ocorreu após a mudança da senha da conta)

Temos alguns detalhes minimos no site para arrumar, entre elas estao essas ai
```

## Resultado

| Item | Resultado |
|---|---|
| 1 e 2 | Botões Excluir e Renomear em cada categoria, com a migration `009_categoria_material.sql` |
| 3 | "Novo tipo de papel" abre com "Criar nova categoria" selecionada e o foco no nome |
| 4 e 5 | Olho nos campos de senha e campo "Confirmar nova senha" |
| 6 | **Não resolvido.** A causa não foi reproduzida. Só foi corrigida uma ambiguidade na consulta de login |

## Como a saída foi validada

Testes do frontend (90 passando), lint, build e 116 testes unitários do backend. Os testes de integração novos foram escritos, mas **não foram executados**, por falta de banco local. As telas não foram conferidas no navegador.
