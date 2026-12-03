# Repositório de prompts · Gráfica Máxima (Squad 15)

Registro dos pedidos feitos a ferramentas de IA durante o desenvolvimento, ligados às mudanças no código.

**O sistema não usa IA em tempo de execução.** Estes prompts serviram para construir e revisar o projeto; nenhum deles roda junto com a aplicação.

## Índice

| ID | Objetivo | Commits | Situação |
|---|---|---|---|
| [PRM-01](PRM-01-corrigir-falhas-esperadas.md) | Corrigir os defeitos que os testes marcaram como falha esperada | — | Concluído com ressalva |
| [PRM-02](PRM-02-roteiro-de-publicacao.md) | Roteiro de publicação (Supabase, Railway e Vercel) | [`c45f28e`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/c45f28e), [`f182cf5`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/f182cf5) | Concluído com ressalva |
| [PRM-03](PRM-03-desconto-percentual-e-valor.md) | Desconto que converte entre % e R$ | [`b57ad43`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/b57ad43) | Concluído |
| [PRM-04](PRM-04-cadastro-senha-forte.md) | Cadastro com senha forte | [`79ce50a`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/79ce50a), [`e5bac88`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/e5bac88) | Concluído após ajuste |
| [PRM-05](PRM-05-proteger-conta-administradora.md) | Proteger a conta administradora | [`97367d1`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/97367d1) | Concluído com ressalva |
| [PRM-06](PRM-06-remover-codigo-morto.md) | Remover código sem uso | [`4b64aa6`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/4b64aa6) | Concluído após ajuste |
| [PRM-07](PRM-07-frontend-e-dashboard-windsurf.md) | Frontend e dashboard em outra ferramenta (Windsurf) | — | Resultado a registrar |
| [PRM-08](PRM-08-documentacao-de-testes.md) | Documentação de testes e apresentação | [`be35030`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/be35030), [`4808b84`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/4808b84) | Concluído após ajuste |
| [PRM-09](PRM-09-ajustes-do-site.md) | Ajustes mínimos no site (texto original) | [`9eb8458`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/9eb8458), [`ebd01ea`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/ebd01ea), [`34a4055`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/34a4055), [`e837a55`](https://github.com/Knunesth/squad01-graficamaxima-mvp/commit/e837a55) | 5 de 6 itens |

Outros arquivos: [FALHAS.md](FALHAS.md) (prompts que falharam) · [MODELO.md](MODELO.md) (modelo para novos registros) · [PROMPT_WINDSURF.md](PROMPT_WINDSURF.md) (prompt completo do frontend).

## Rastreabilidade

Cada alteração nesta pasta fica no histórico do Git, com autor e data:

```powershell
git log --date=short --format="%h %ad %an %s" -- Documentacao-Geral/skills/prompts
```

## Limites deste registro

- De PRM-01 a PRM-08, os textos são resumos; os prompts originais não foram guardados.
- Os prompts das fases anteriores (junho a outubro de 2026) não estão aqui. Dessas fases, o que se pode verificar é o histórico de commits.
- Nem todo commit tem um prompt registrado.

## Como registrar um novo prompt

1. Copie [MODELO.md](MODELO.md) para `PRM-XX-assunto.md`.
2. Cole o texto original, **sem senhas, chaves ou dados pessoais**.
3. Anote os commits e como a saída foi validada.
4. Acrescente a linha no índice e faça o commit junto com a mudança.
