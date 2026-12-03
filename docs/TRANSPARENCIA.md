# Transparência

Atualizado em 02/12/2026.

## Equipe (Squad 15)

| Integrante | Função |
|---|---|
| Luis G | Liderança |
| Kauã | Back-end |
| Leonardo | Banco de dados |
| Marco Antonio e Maria | Front-end e design |
| Marcelo, Luis e Lucas | Documentação |

O repositório se chama `squad01-graficamaxima-mvp` por razões históricas.

## Uso de inteligência artificial

- **O sistema não usa IA em funcionamento.** Preços, totais e relatórios seguem regras escritas no código.
- **A IA foi usada para construir e documentar:** Claude Code (auditoria, testes, correções, documentação, publicação), Windsurf e Codex (frontend e dashboard), Gemini e a versão gratuita do Claude (primeira fase).
- Parte dos commits foi preparada com apoio de IA; alguns trazem essa indicação na mensagem.
- Boa parte desta documentação foi redigida com apoio de IA. Confiram antes de citar como fato.
- Os pedidos registrados estão em [skills/prompts](../skills/prompts/README.md), inclusive [os que falharam](../skills/prompts/FALHAS.md).

## O que foi verificado

| Verificação | Resultado | Data |
|---|---|---|
| Testes do frontend | 90 passaram | 01/12 |
| Testes unitários do backend | 116 passaram | 01/12 |
| Lint e build do frontend | Passaram | 01/12 |

## O que não foi verificado

- Testes de integração do backend depois das mudanças de categorias (falta banco local).
- Se a migration `009_categoria_material.sql` já foi aplicada no banco publicado. Sem ela, a tela Papel não carrega as categorias.
- As telas novas (categorias e troca de senha) no site publicado.
- Envio real pelo WhatsApp: só o modo de demonstração foi exercitado.
- Acessibilidade das telas alteradas depois de 11/11.
- Validação com usuários reais: não há entrevista com pessoas registrada.

## Problemas conhecidos

| Problema | Situação |
|---|---|
| Conta administradora sem permissão depois de trocar a senha | **Em aberto.** Causa não reproduzida |
| Segredos antigos no histórico do Git | Trocar `JWT_SECRET`, senha do banco e chaves expostas |
| Valor unitário livre, inclusive abaixo do custo | Decisão de negócio pendente |
| Qualquer usuário logado exclui clientes sem orçamentos | Decisão de negócio pendente |
| Sair não invalida o token no servidor | Vale até expirar (8 h) |
| Limite de tentativas de login fica em memória | Zera ao reiniciar |
| Sem integração contínua (CI) | Testes rodados à mão |

## O que saiu ou não foi feito

- **Calculadora de m²:** retirada da tela em 17/11. A rota na API continua.
- **Motor de aproveitamento de folha e cache em memória:** prometidos na primeira apresentação e não implementados.
- Materiais em [Documentacao-Geral](../Documentacao-Geral/README.md) podem citar a calculadora ou números antigos.

## Como manter esta página honesta

Ao entregar algo, atualize as tabelas acima. Se não foi testado, escreva que não foi.
