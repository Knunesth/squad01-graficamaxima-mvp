# Documentação do projeto — Gráfica Máxima (Squad 15)

> Atualizada em 02/12/2026. A calculadora de m² foi **retirada da tela** em 17/11 (commit `1d9434a`); a rota `/api/calculo` continua na API, sem uso pelo site.

Residência em Software & IA · Porto Digital
Sistema no ar: https://squad01-graficamaxima-mvp.vercel.app
Repositório: https://github.com/Knunesth/squad01-graficamaxima-mvp

Este documento reúne, em um só lugar, a documentação completa dos requisitos do sistema e as respostas aos itens do modelo "Entrega Final | Residência em Software & IA". Todos os números e comportamentos vêm do código e dos documentos do repositório (`Documentacao-Geral/docs/relatorios/RELATORIO_SISTEMA.md`, `Documentacao-Geral/entregas/ENTREGA_RISEUP.md`, `Documentacao-Geral/docs/projeto/TESTES.md`, `Documentacao-Geral/docs/README.md`, `Documentacao-Geral/docs/guias/DEPLOY.md`). O que não foi verificado ou não existe está dito como tal.

## Mapa do modelo de entrega

| Item do modelo | Onde está |
|---|---|
| 1.1 Código-fonte e integrações de IA | Seção 11.1 |
| 1.2 Integrações de IA e engenharia de prompt | Seção 11.2 |
| 1.3 Guia de implantação (README e variáveis) | Seção 11.3 |
| 1.4 Repositório de prompts com rastreabilidade | Seção 11.4 |
| 1.5 Prompts que falharam (máx. 1 página) | Seção 11.5 |
| 2.1 Problemática, solução e demonstração | Seções 1, 2, 7 e 12 |
| 2.2 Custo e viabilidade econômica | Seção 12.2 |
| 2.3 Limites, qualidade e aprendizados | Seção 12.3 |
| 2.4 Evoluções futuras e equipe | Seção 12.4 |

---

## 1. Visão do produto

### 1.1 Problema

A gráfica faz orçamentos em planilhas e papel. O processo é lento, gera erro de valor, perde histórico e não mostra quanto está em aberto ou vendido. Sem controle de acesso, qualquer pessoa altera dados, e a dona só vê o resultado do mês depois que ele termina.

### 1.2 Solução

Sistema web que centraliza clientes, materiais e orçamentos. Calcula os totais no servidor, gera PDF, controla perfis e versões, mostra o dashboard do mês e envia relatórios semanal e mensal automaticamente à administradora.

### 1.3 Objetivos

1. Reduzir o tempo e o erro na montagem de orçamentos.
2. Dar à administradora visão do mês sem depender de ninguém.
3. Controlar quem acessa e quem altera o quê, com rastro de autoria.
4. Manter o custo de operação previsível (sem IA no cálculo de preço).

### 1.4 Escopo

| Dentro do MVP | Fora do MVP |
|---|---|
| Login, perfis `admin` e `atendente`, gestão de usuários | Login e relatórios para clientes finais |
| Clientes, catálogo de materiais e preços | Confirmação de entrega do WhatsApp por webhook |
| Orçamentos, status e PDF | Integração real com a Meta (exige conta e template aprovado) |
| Dashboard, relatórios semanal e mensal | Importação dos dados do MySQL antigo |
| Envio por WhatsApp em modo simulado, com camada pronta para a Meta | Motor de aproveitamento de folha 66×96 cm e cache em memória (prometidos na primeira apresentação, não implementados) |

---

## 2. Personas e perfis

| | **Marina, administradora** | **Rafael, atendente** | **Cliente final** |
|---|---|---|---|
| Papel | Dona da gráfica; decide preços, libera contas, acompanha o resultado | Atende no balcão e monta o orçamento na hora | Pede o orçamento e recebe o PDF |
| Objetivo | Saber o que está em aberto e vendido sem pedir relatório | Fechar o orçamento com o cliente esperando, sem errar conta | Valor claro, por escrito e rápido |
| Dor antes | Resultado só no fim do mês; preços espalhados; qualquer pessoa mexe nos dados | Conta à mão; trocar de cliente obrigava a refazer | Esperar retorno; valores que mudam |
| Acesso | Perfil `admin` | Perfil `atendente` (conta liberada pela administradora) | Sem login |

As personas são fictícias, mas refletem os dois perfis reais do sistema e o público que recebe o orçamento.

### 2.1 Matriz de permissões

| Ação | Visitante | Atendente | Admin |
|---|---|---|---|
| Entrar / criar conta (nasce inativa) | Sim | — | — |
| Clientes: criar, editar, buscar | Não | Sim | Sim |
| Clientes: excluir (só se não tiver orçamentos) | Não | Sim (decisão de negócio em aberto) | Sim |
| Materiais e preços: consultar | Não | Sim | Sim |
| Materiais e preços: alterar | Não | Não | Sim |
| Orçamentos: criar, editar, mudar status, gerar PDF | Não | Sim | Sim |
| Orçamentos: excluir | Não | Não | Sim |
| Dashboard | Não | Sim | Sim |
| Relatórios e destinatários do WhatsApp | Não | Não | Sim |
| Usuários: liberar, promover, redefinir senha | Não | Não | Sim |

Quem não tem permissão volta ao dashboard, e o menu nem mostra o atalho.

---

## 3. Requisitos funcionais

Prioridade MoSCoW: M = deve ter, S = deveria ter, C = pode ter. Estado: Feito, Parcial.

### RF01 — Autenticação (M, Feito)
- Login com usuário e senha; cadastro público; logout; troca de senha.
- O cadastro público cria somente conta de atendente **inativa**; o admin precisa liberar.
- A senha exige no mínimo 12 caracteres; a tela mostra medidor de força, confirmação e mostrar/ocultar.
- **Aceite:** com credenciais corretas e conta ativa, a pessoa entra e a sessão dura 8 horas; conta inativa não entra; trocar ou redefinir a senha derruba as sessões antigas.

### RF02 — Perfis e gestão de usuários (M, Feito)
- Dois perfis: `admin` e `atendente`. O admin libera contas, promove e redefine senhas.
- A conta administradora principal não pode ser alterada nem desativada (bloqueio na API e na tela).
- **Aceite:** atendente que tenta gerir usuários recebe 403.

### RF03 — Clientes (M, Feito)
- Cadastro, edição, exclusão e busca em tabela. Máscara de CPF/CNPJ e telefone. Documento único.
- **Aceite:** seis cadastros simultâneos do mesmo CPF criam um único cliente.

### RF04 — Catálogo de materiais e preços (M, Feito)
- Materiais, categorias e subcategorias com custo fixo, custo unitário, lucro fixo e lucro unitário. O admin também renomeia e exclui categorias (só as sem materiais).
- Remoção lógica: o material some das novas escolhas e preserva os orçamentos antigos.
- **Aceite:** somente o admin altera; o atendente apenas consulta.

### RF05 — Criar e editar orçamento (M, Feito)
- Tela única: cliente opcional, materiais dinâmicos (**1 a 17 itens**), quantidade, valor unitário, desconto em % ou R$ (com aviso do equivalente), validade, prazo de entrega e observações.
- O cliente pode ser trocado em uma janela sem perder os materiais.
- Campos numéricos no padrão brasileiro, sem aceitar sinal de menos.
- **Aceite:** com subtotal R$ 1.200,00 e desconto de 10%, o campo mostra 120,00, o aviso diz "Equivale a 10% do subtotal" e o total é R$ 1.080,00.

### RF06 — Cálculo e preço congelado (M, Feito)
- O total é sempre recalculado no servidor. O preço de cada item é "fotografado" no momento do orçamento.
- **Aceite:** mudar o preço do material depois não altera orçamentos já salvos.

### RF07 — Status do orçamento (M, Feito)
- A tela oferece os status Não aprovado, Em negociação, Aprovado, Finalizado e Inativo; a API aceita também Aberto, Pré-Orçamento e Em análise (status antigos, ainda exibidos). Todo orçamento novo nasce como "Não aprovado". O status é alterado na própria linha da lista, com filtro automático.
- Só **Finalizado** conta como venda e receita nos relatórios; Aprovado fica separado.
- **Aceite:** a lista se atualiza e um aviso confirma a mudança.

### RF08 — PDF do orçamento (M, Feito)
- Gerado no servidor (pdfkit), apenas após a aprovação.
- **Aceite:** antes da aprovação a geração é bloqueada.

### RF09 — Calculadora por m² (retirada)
- A tela foi removida em 17/11/2026. A API ainda tem a rota de cálculo, que o site não usa.

### RF10 — Dashboard (M, Feito)
- Por mês: valor ativo, novos, aprovados, gráficos por semana, resumo por status e últimos orçamentos, com valores reais do banco.

### RF11 — Relatórios semanal e mensal (S, Feito)
- Métricas: orçamentos criados, conversão, vendas finalizadas, receita de finalizados, aprovados/em produção e ticket médio.
- Conversão = (Aprovado + Finalizado) ÷ orçamentos criados.
- Snapshots persistidos, comparação com o período anterior e resumo em português.
- Agendamento: segunda às 8h (semana anterior) e dia 1 às 8h (mês anterior), no fuso `America/Sao_Paulo`. Ao iniciar, o sistema recupera execuções perdidas.
- **Aceite:** somente admin consulta; atendente recebe 403.

### RF12 — Envio por WhatsApp (C, Parcial)
- Modo simulado (`WHATSAPP_MODE=mock`): registra o envio no banco e no log, sem enviar mensagem real.
- Modo real: WhatsApp Cloud API da Meta, por template, com até três novas tentativas (1, 4 e 15 s), respeito ao `Retry-After` em HTTP 429 e sem repetição de erros 4xx.
- Destinatários cadastrados pela tela de Relatórios (limites configuráveis).
- **Parcial:** a integração real nunca foi exercitada; depende de conta e template aprovado na Meta. "Enviado" significa que o provedor aceitou a requisição.

### RF13 — Histórico de alterações (S, Feito)
- Cada operação em orçamento é gravada com o autor (tabela `historico_log`).

### RF14 — Edição simultânea protegida (M, Feito)
- Controle de versão: a segunda pessoa a salvar recebe conflito 409 e um aviso para recarregar; a versão sobe uma vez.

---

## 4. Regras de negócio

| ID | Regra |
|---|---|
| RN01 | O total do orçamento é sempre calculado no servidor; o valor enviado pela tela não é confiável. |
| RN02 | Um orçamento tem de 1 a 17 itens. |
| RN03 | O desconto não pode ser negativo nem maior que o subtotal. |
| RN04 | O preço do item fica congelado no orçamento no momento em que ele é salvo. |
| RN05 | Material removido é desativado (remoção lógica) e não afeta orçamentos antigos. |
| RN06 | O PDF só é gerado para orçamento aprovado. |
| RN07 | Só orçamentos Finalizados contam como venda e receita. |
| RN08 | O cadastro público cria conta inativa; só o admin ativa. |
| RN09 | Somente o admin exclui orçamentos, altera catálogo e preços, consulta relatórios e gere usuários. |
| RN10 | Cliente final não tem login nem acesso ao sistema. |
| RN11 | Documento (CPF/CNPJ) de cliente é único. |
| RN12 | Editar um orçamento aprovado mantém o status aprovado (comportamento atual, a confirmar com a cliente). |
| RN13 | Cada destinatário recebe uma entrega por relatório; o reenvio exige confirmação. |

---

## 5. Requisitos não funcionais

| ID | Categoria | Requisito | Como é atendido / medido |
|---|---|---|---|
| RNF01 | Segurança | Senhas protegidas | Hash scrypt; senha mínima de 12 caracteres |
| RNF02 | Segurança | Sessão | JWT HS256 de 8 h em cookie `httpOnly` (`SameSite=Strict` e `Secure` em produção); cada requisição confere conta ativa e versão do token |
| RNF03 | Segurança | Abuso | Limite de tentativas de login (429); corpo de requisição de até 100 kB; CORS por variável; bloqueio de escrita de origem desconhecida |
| RNF04 | Segurança | Injeção | Consultas parametrizadas; erros internos nunca chegam ao cliente |
| RNF05 | Privacidade | Logs | Só campos de uma lista fechada; telefone mascarado; segredos fora do repositório |
| RNF06 | Integridade | Concorrência | Transações com bloqueio de linha e controle de versão |
| RNF07 | Integridade | Banco | 9 migrations SQL versionadas, reexecutáveis sem efeito; RLS habilitada |
| RNF08 | Desempenho / resiliência | Latência | Frontend espera no máximo 10 s e diferencia "tempo esgotado" de "falha de conexão" |
| RNF09 | Resiliência | Disponibilidade | `/health` responde 503 indicando `database` ou `scheduler`; bloqueio no banco evita relatório duplicado com várias instâncias |
| RNF10 | Resiliência | Integração externa | Limite de 15 s, até três novas tentativas com espera progressiva |
| RNF11 | Acessibilidade | Uso inclusivo | Axe: 0 violações em 108 combinações de tela e largura; Lighthouse 100; teclado; foco visível; alvos de 44 px; `prefers-reduced-motion` |
| RNF12 | Usabilidade | Responsivo | Telas testadas de 320 a 1920 px, sem rolagem horizontal; textos em português do Brasil |
| RNF13 | Qualidade | Testes | Ver seção 9 |
| RNF14 | Operação | Implantação | Vercel, Railway e Supabase; backup por `pg_dump`; variáveis por serviço |
| RNF15 | Custo | Previsibilidade | Nenhuma chamada de IA em tempo de execução (R$ 0,00 por orçamento) |

Limite declarado: o axe e o Lighthouse foram medidos em 11/11/2026; telas alteradas em 17/11 precisam de nova medição. Não houve teste com leitor de tela real.

---

## 6. Histórias de usuário (resumo)

| Épico | História | Pri. | Estado |
|---|---|---|---|
| E1 Acesso | US-01 Entrar com login e senha · US-02 Liberar contas novas · US-03 Criar senha forte · US-04 Proteger a conta principal | M/M/S/S | Feito |
| E2 Clientes | US-05 Cadastrar e escolher clientes em tabela com busca | M | Feito |
| E3 Catálogo | US-06 Manter materiais, categorias e preços | M | Feito |
| E4 Orçamentos | US-07 Montar com total em tempo real · US-08 Desconto em % ou R$ · US-09 Trocar cliente sem perder o orçamento · US-10 Mudar status na lista · US-11 Gerar PDF · US-12 Edições simultâneas sem sobreposição | M/S/S/M/M/M | Feito |
| E5 Calculadora | US-13 Calcular por m² | S | Retirada da tela em 17/11 |
| E6 Dashboard | US-14 Ver valores e status do mês | M | Feito |
| E7 Relatórios | US-15 Relatório semanal e mensal automáticos · US-16 Receber por mensagem | S/C | Feito / Parcial |
| E8 Qualidade | US-17 Testes e acessibilidade verificados · US-18 Sistema no ar | M/M | Feito |

O detalhamento (tarefas por história) está em `Documentacao-Geral/entregas/ENTREGA_RISEUP.md`, seção 2.1.

---

## 7. Arquitetura

### 7.1 Visão geral

```
Navegador (React 19 + Vite)
   │  axios, cookie de sessão
   ▼
Vercel  ── site estático + proxy /api (mesma origem)
   ▼
Railway ── API Node.js + Express 5
   │        routes → controllers → services → db
   │        node-cron (relatórios) · pdfkit (PDF) · WhatsApp Cloud API (Meta)
   ▼
Supabase ── PostgreSQL 17 (9 migrations)
```

Em desenvolvimento a API fica em `localhost:3301` e o site em `localhost:5173`.

### 7.2 Camadas e tecnologias

| Camada | Tecnologia | Pasta |
|---|---|---|
| Frontend | JavaScript (JSX), React 19, Vite, React Router 7, TanStack Query 5, React Hook Form + Zod, Tailwind 4 | `Grafica-Maxima-FrontEnd/` |
| Backend | Node.js 22, Express 5, `pg`, `jsonwebtoken`, `pdfkit`, `node-cron`, `express-rate-limit` | `Grafica-Maxima-Backend/` |
| Banco | SQL, PostgreSQL 17 | `Grafica-Maxima-Backend/database/migrations/` |
| Publicação | Vercel, Railway, Supabase; Docker Compose em desenvolvimento | raiz, `Documentacao-Geral/docs/guias/DEPLOY.md` |
| Testes | `node:test`, Vitest, Testing Library, axe, Lighthouse | `tests/` de cada pasta |

Ordem de processamento no `src/app.js`: identificador de requisição e log, CORS, bloqueio de escrita vinda de origem desconhecida, leitura de JSON (100 kB), rotas públicas (`Documentacao-Geral/docs/projeto/`, `/health`, `/api/auth`), autenticação e rotas protegidas.

### 7.3 Rotas da API

| Prefixo | O que faz | Quem pode |
|---|---|---|
| `/api/auth` | login, cadastro, logout, troca de senha, `/me`, gestão de usuários | público / logado / admin (usuários) |
| `/api/orcamentos` | criar, listar, consultar, editar, mudar status, gerar PDF, excluir | logado; excluir só admin |
| `/api/clientes` | CRUD e busca por e-mail + documento | logado |
| `/api/materiais` | catálogo de materiais | leitura: logado; escrita: admin |
| `/api/calculo` | tipos e cálculo por m² (simulação ou vínculo ao orçamento) | logado; alterar preço: admin |
| `/api/dashboard` | indicadores do mês e do funil | logado |
| `/api/reports` | relatórios, destinatários e envios por WhatsApp | admin |
| `/health` | estado da aplicação, banco e agendador | público |

### 7.4 Modelo de dados

Tabelas em uso: `usuario`, `cliente`, `orcamento`, `item`, `material`, `preco_m2`, `historico_log`, `relatorio`, `relatorio_envio`, `whatsapp_destinatario`, `schema_migrations`. As tabelas `papel`, `impressao`, `acabamento`, `corte`, `servico`, `documento` e as de ligação vêm do modelo original e só são alimentadas pelo importador de catálogo.

| Migration | Conteúdo |
|---|---|
| 001 | Schema inicial |
| 002 | Data de finalização do orçamento |
| 003 | Relatórios |
| 004 | WhatsApp |
| 005 | Idempotência de entrega do WhatsApp |
| 006 | Índices das consultas de relatório |
| 007 | Segurança por linha (RLS) |
| 008 | Versão do token do usuário |
| 009 | Categorias de material no banco |

### 7.5 Navegação (rotas do site)

| Rota | Tela | Quem acessa |
|---|---|---|
| `/login`, `/cadastro` | Acesso | Visitante |
| `Documentacao-Geral/docs/projeto/` | Dashboard | Logado |
| `/orcamentos` | Lista e filtros | Logado |
| `/orcamentos/novo` → `/cliente` → `/cadastro` → `/producao` | Escolha do cliente e montagem | Logado |
| `/orcamentos/:id/editar` | Edição | Logado |
| `/status-orcamento/:id` | Detalhe, status e PDF | Logado |
| `/clientes`, `/papel`, `/configuracao` | Cadastros e preços | Logado (alterar: admin) |
| `Documentacao-Geral/docs//relatorios`, `/usuarios` | Relatórios e contas | Somente admin |

### 7.6 Fluxo de criar um orçamento

Entrada na tela → validação no navegador → API recalcula o total e salva → resposta (sucesso, conflito 409 ou erro com mensagem) → aviso no canto da tela → detalhe com aprovação, PDF e finalização. O diagrama em Mermaid está em `Documentacao-Geral/entregas/ENTREGA_RISEUP.md`, seção 3.3.

### 7.7 Estados e erros

| Situação | Comportamento |
|---|---|
| Carregando | Indicador e botões desabilitados com `aria-busy` |
| Lista vazia | Mensagem explicando e sugerindo limpar o filtro |
| Erro de validação | Mensagem junto ao campo, anunciada ao leitor de tela |
| Falha da API | Aviso no canto da tela; formulário preservado |
| Servidor lento ou fora do ar | "Tempo esgotado" ou "falha de conexão" |
| Sessão expirada | Aviso e retorno ao login |
| Conflito de edição | Aviso de que outra pessoa alterou o orçamento |
| Banco fora do ar | Resposta genérica; `/health` responde 503 |

---

## 8. Telas (prints reais)

Capturas em `Documentacao-Geral/entregas/entrega-riseup/` e `Documentacao-Geral/evidencias/qa-evidence/design/` (320, 390, 768, 1024, 1440 e 1920 px). A apresentação usa essas mesmas imagens.

| Tela | Arquivo |
|---|---|
| Login | `Documentacao-Geral/entregas/entrega-riseup/depois-login.png` |
| Dashboard | `Documentacao-Geral/evidencias/qa-evidence/design/depois/dashboard__1440x900.png` |
| Montar orçamento | `Documentacao-Geral/evidencias/qa-evidence/design/depois/montar-orcamento__1440x900.png` |
| Lista de orçamentos | `Documentacao-Geral/entregas/entrega-riseup/depois-lista-orcamentos.png` |
| Detalhe do orçamento | `Documentacao-Geral/entregas/entrega-riseup/depois-detalhe-orcamento.png` |
| Relatórios | `Documentacao-Geral/entregas/entrega-riseup/depois-relatorios.png` |
| Papéis e acabamentos | `Documentacao-Geral/evidencias/qa-evidence/design/depois/catalogo__1440x900.png` |
| Usuários | `Documentacao-Geral/entregas/entrega-riseup/depois-usuarios.png` |

---

## 9. Qualidade e testes

Fonte: `Documentacao-Geral/docs/projeto/TESTES.md` (17/11/2026).

| Camada | Ferramenta | Testes | Última execução |
|---|---|---|---|
| Backend, unitários | `node:test` | 116 | 116 passaram (01/12) |
| Backend, integração (PostgreSQL real, schema temporário) | `node:test` | inclui os novos de categorias | **Não executados** em 01/12 (sem banco local) |
| Backend, ponta a ponta | `scripts/e2e-phase7.js` | 1 roteiro | Aprovado em 11/11/2026 |
| Frontend | Vitest + Testing Library | 90 | 90 passaram (01/12) |

Execução de 01/12/2026: 116 testes unitários do backend e 90 do frontend passaram. Os testes de integração não foram executados nessa data. Cobertura do backend medida em 11/11: 92,9% das linhas. Lint e build do frontend passam; `npm audit` do backend em produção: 0 vulnerabilidades.

Casos de borda com teste: edição simultânea (409), cadastros simultâneos do mesmo CPF, sessão expirada, requisição sem corpo (422/400, nunca 500), banco fora do ar, valores negativos, mais de 17 itens, preço alterado após salvar, material desativado, permissões de atendente, proteção da conta principal, limite de login, falhas do WhatsApp.

---

## 10. Riscos e pendências conhecidas

| Item | Situação |
|---|---|
| Entrevista com humanos (mínimo uma) | Falta realizar e anexar; o roteiro está em `Documentacao-Geral/entregas/ENTREGA_RISEUP.md`, seção 1.5. A entrevista com agente de IA foi simulada e não substitui. |
| Testes de integração | Reexecutar com Docker ou PostgreSQL local. |
| Segredos | O histórico do git contém `.env` antigo em quatro commits; trocar `JWT_SECRET` e a senha do banco, e a chave `sb_secret_` do Supabase. |
| Hospedagem | Supabase Free (sem backup automático, pausa por inatividade), Railway em período de teste, Vercel Hobby (uso pessoal). |
| WhatsApp | Só em modo simulado. |
| Preço livre | O valor unitário é livre (aceita abaixo do custo); a tela destaca, sem bloquear. Decisão de negócio. |
| Permissões | Qualquer atendente exclui clientes; decidir com a cliente. |
| Orçamento aprovado editado | Mantém a aprovação (RN12). |
| Acessibilidade | Repetir axe e Lighthouse nas telas alteradas em 17/11. |
| Relatório antigo de arquitetura | O PDF em `Documentacao-Geral/historico/Documentacoes-Basicas/` descreve funções inexistentes (Copilot Drawer, OCR, circuit breaker de IA); não entregar. |
| Promessas da primeira apresentação | Motor de folha 66×96 e cache em memória: não implementados. |

---

## 11. Itens do modelo de entrega

### 11.1 Código-fonte e integrações de IA

Repositório: https://github.com/Knunesth/squad01-graficamaxima-mvp

**Integrações de IA no código: nenhuma.** O frontend fala somente com a API própria, e o backend não chama nenhum serviço de IA. A decisão é deliberada (seção 11.2). A única integração externa é a do WhatsApp Cloud API (Meta), que não é IA.

### 11.2 Integrações de IA e engenharia de prompt

#### Onde a IA entra

| Tipo de valor | Situação | Como aparece |
|---|---|---|
| Geração de conteúdo | Em uso, no desenvolvimento | Código-base, testes, documentação e roteiros, escritos com apoio de IA e revisados por pessoas |
| Automação | Em uso, **sem IA** | Totais, descontos, m², PDF, relatórios agendados e WhatsApp são regras determinísticas |
| Predição | Planejada, não implementada | Previsão de demanda e de custo de material |

**Decisão de projeto.** A IA não calcula preço. Um erro de modelo mudaria o valor cobrado do cliente, e o custo por orçamento seria variável. Com regras, o custo de IA em produção é R$ 0,00 por orçamento e a mesma entrada gera sempre a mesma saída.

#### Serviços de IA usados no desenvolvimento

| Ferramenta | Uso | Plano |
|---|---|---|
| Claude Code (Anthropic) | Auditoria, testes, correções, documentação, publicação | A confirmar pela equipe (pago ou gratuito) |
| Windsurf / Codex | Execução dos prompts de frontend e dashboard | A confirmar |
| Gemini e Claude (versão gratuita), fase anterior | Documentação e código-base, segundo a apresentação original | Gratuitos, segundo o documento original |

#### Padrões de engenharia de prompt

1. **Contexto antes do pedido:** o prompt cita a pasta, os padrões existentes e o que não pode mudar (autenticação, migrations, arquivos de deploy).
2. **Auditar antes de alterar:** a IA lê o código e lista achados; só então se escolhe o que corrigir.
3. **Teste primeiro para o defeito:** cada defeito virou teste de "falha esperada" e só depois foi corrigido.
4. **Verificação obrigatória:** toda entrega roda lint, testes e build e informa o resultado, inclusive o que **não** foi verificado.
5. **Humano decide o que sai da máquina:** commit, push e publicação só com autorização.
6. **Segredos nunca no prompt.**
7. **Uma tarefa por vez**, com entrega descrita (o que mudou, arquivos tocados, pendências).

#### Estrutura de um prompt de sistema/tarefa usada no projeto

O prompt completo do frontend está em `Documentacao-Geral/skills/prompts/PROMPT_WINDSURF.md`. A estrutura se repete:

1. Papel e público do sistema ("sistema interno de orçamentos para uma gráfica de Brasília; quem usa são atendentes e a dona").
2. Onde fica cada coisa (pastas, bibliotecas, onde escrever estilo novo).
3. Padrões que devem ser mantidos (avisos com `useToast`, `NumericInput`, ícones, textos em português, acessibilidade).
4. Tarefas numeradas, com arquivos e critérios.
5. Restrições (não criar cores soltas, não adicionar biblioteca, não mexer em autenticação).

#### Plano para uma função de IA futura (não implementado)

- A chamada passaria **pelo backend**, que guarda a chave; o navegador nunca a vê.
- A saída seria só uma **sugestão**, com botão "Revisar e aplicar"; a pessoa decide.
- Limite de 10 s, circuito aberto após 3 falhas e retorno às regras: o sistema continua funcionando sem a IA.
- Variáveis previstas (ainda inexistentes): `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`, `AI_TIMEOUT_MS`.

### 11.3 Documentação e guia de implantação

O guia principal é o [README.md](../../../README.md); a alternativa com PostgreSQL local está em [EXECUCAO_LOCAL.md](../guias/EXECUCAO_LOCAL.md), e a publicação em [DEPLOY.md](../guias/DEPLOY.md) e [docs/PUBLICAR.md](../guias/PUBLICAR.md).

**Chaves de IA necessárias: nenhuma**, porque o sistema não usa IA em tempo de execução.

Passo a passo (Windows, PowerShell), na raiz do repositório:

```powershell
Copy-Item .env.example .env -Force
Copy-Item Grafica-Maxima-Backend/.env.example Grafica-Maxima-Backend/.env -Force
docker compose up -d postgres
```

Depois, no backend:

```powershell
Set-Location Grafica-Maxima-Backend
npm ci
npm run migrate
npm run seed
npm run dev
```

E, em outro terminal, o frontend:

```powershell
Set-Location Grafica-Maxima-FrontEnd
npm ci
Copy-Item .env.example .env -Force
npm run dev
```

Acesse `http://localhost:5173`. Pré-requisitos: Node.js 22 ou superior e Docker Desktop (ou PostgreSQL 16+).

#### Variáveis de ambiente do backend

| Grupo | Variáveis |
|---|---|
| Banco | `DATABASE_URL`, `DATABASE_SSL`, `DATABASE_SSL_CA`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` |
| Sessão e acesso | `JWT_SECRET` (mínimo de 32 caracteres), `BOOTSTRAP_ADMIN_LOGIN`, `BOOTSTRAP_ADMIN_PASSWORD`, `BOOTSTRAP_ADMIN_NAME`, `ADMIN_*`, `ATTENDANT_*` (seed) |
| Servidor | `PORT`, `NODE_ENV`, `TRUST_PROXY`, `TZ`, `FRONTEND_URL`, `CORS_ORIGINS`, `LOGIN_RATE_LIMIT_WINDOW_MS`, `LOGIN_RATE_LIMIT_MAX`, `ALLOW_SEED_IN_PRODUCTION` |
| Backup | `BACKUP_DIR`, `PG_DUMP_PATH` |
| Relatórios | `REPORT_TIMEZONE`, `REPORT_WEEKLY_CRON`, `REPORT_MONTHLY_CRON` |
| WhatsApp | `WHATSAPP_MODE` (`mock` ou `cloud`), `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_API_VERSION`, `WHATSAPP_DEFAULT_RECIPIENT`, `WHATSAPP_TEMPLATE_NAME`, `WHATSAPP_TEMPLATE_LANGUAGE`, `MAX_RECIPIENTS_ACTIVE`, `MAX_RECIPIENTS_TOTAL` |

Frontend: `VITE_API_URL`. Nunca versionar `.env`; segredos ficam no cofre de cada serviço.

#### Verificação depois de subir

- `GET /health` responde `ok`.
- `npm test` (backend e frontend), `npm run lint` e `npm run build` (frontend).
- `node scripts/e2e-connection.js` (com banco, backend e frontend ativos) exercita login, clientes, orçamento, status, PDF, m², dashboard, relatórios, bloqueio de atendente e envio simulado.

### 11.4 Repositório de prompts com rastreabilidade

O repositório Git é o histórico de modificações: **74 commits entre 11/06/2026 e 01/12/2026**, de cinco identidades de autor (Knunesth, Luis Felipe, Ilannkkj/ilankkj e Kauã Thierry). Para consultar:

```powershell
git log --date=short --format="%ad %an %s"
git log --follow -p -- docs/PROMPT_WINDSURF.md
```

Prompts desta fase (o texto completo do PRM-07 está em `Documentacao-Geral/skills/prompts/PROMPT_WINDSURF.md`):

| ID | Objetivo | Problemas encontrados |
|---|---|---|
| PRM-01 | Corrigir os defeitos marcados como falha esperada | A suíte de integração não pôde ser reexecutada (disco cheio, Docker parado) |
| PRM-02 | Roteiro de publicação (Supabase, Railway, Vercel) | Confusão entre as chaves do Supabase; segredos informados no chat precisam ser trocados |
| PRM-03 | Desconto que converte entre % e R$ | O teste no site mostrou o comportamento antigo porque o envio ao GitHub ainda não tinha sido feito |
| PRM-04 | Cadastro com senha forte | Login com acento era recusado sem aviso |
| PRM-05 | Proteger a conta administradora | O teste de integração não rodou sem banco local |
| PRM-06 | Remover código morto | Falsos positivos na primeira varredura |
| PRM-07 | Frontend e dashboard em outra ferramenta (Windsurf) | Resultado da execução a registrar pela equipe |
| PRM-08 | Documentação de testes e apresentação | Números mudaram a cada alteração; recontagem antes de publicar |

**Lacuna:** os prompts das fases anteriores (junho a outubro) não estão no repositório. A equipe precisa anexá-los ao mesmo repositório (por exemplo, em `Documentacao-Geral/skills/prompts/`) para que a rastreabilidade cubra o projeto todo.

### 11.5 Exemplos de prompts que falharam (máx. 1 página)

> Os três primeiros exemplos vêm do registro de problemas dos prompts (`Documentacao-Geral/entregas/ENTREGA_RISEUP.md`, seção 5.1). A equipe deve completar, com a sua própria lembrança, o texto do prompt original e o que foi mudado nele.

**Exemplo 1 — Remoção de código morto (PRM-06).**
*O que falhou:* a primeira varredura da IA apontou arquivos "índice" como não usados. Era falso positivo.
*Ajuste:* a remoção passou a ser confirmada um arquivo por vez, só do que fosse comprovadamente sem uso.
*Como validamos:* conferência arquivo por arquivo, mais lint, testes e build.

**Exemplo 2 — Cadastro com senha forte (PRM-04).**
*O que falhou:* a API recusava login com acento sem avisar a pessoa.
*Ajuste:* a tela ganhou o aviso e a validação antes do envio, além do medidor de força, confirmação de senha e mostrar/ocultar.
*Como validamos:* testes de frontend e conferência no site.

**Exemplo 3 — Desconto em % e R$ (PRM-03).**
*O que falhou:* o teste no site publicado mostrou o comportamento antigo, porque o envio ao GitHub ainda não tinha sido feito; o site no ar era outra versão.
*Ajuste:* conferir qual versão está no ar antes de testar.
*Como validamos:* teste `budgets.test.jsx`, "converte o desconto entre % e R$", e conferência no navegador.

**Exemplo 4 — Auditoria que encontrou defeitos reais.**
*O que a IA errou antes:* código plausível e incorreto (requisição sem corpo derrubava a API; a API recusava a data que ela mesma devolvia; a calculadora não gravava o item).
*Como validamos:* cada defeito virou teste de falha esperada antes da correção; depois da correção o teste foi promovido a teste normal.

---

## 12. Roteiro do pitch de 10 minutos

Apresentação publicada junto com este documento ("Pitch Final — Gráfica Máxima"), com 20 slides e notas do apresentador. Os tempos das notas somam cerca de 9 min 10 s, deixando cerca de 50 s de folga.

| Slide | Tempo | Critério do modelo |
|---|---|---|
| Capa | 15 s | — |
| A dor | 30 s | 2.1 Problemática |
| Personas | 30 s | 2.1 |
| Contexto e oportunidade de IA | 40 s | 2.1 Valor da IA |
| Solução e dashboard | 25 s | 2.1 Demonstração |
| Demo: orçamento | 40 s | 2.1 |
| Demo: lista e detalhe | 20 s | 2.1 |
| Demo: relatórios | 30 s | 2.1 |
| Demo: catálogo | 15 s | 2.1 |
| Demo: acesso e celular | 15 s | 2.1 |
| Requisitos funcionais | 25 s | — |
| Requisitos não funcionais | 25 s | — |
| Arquitetura | 40 s | 2.1 |
| Linguagens e tecnologias | 20 s | 2.1 Ferramentas |
| IA no desenvolvimento | 40 s | 2.1 Serviços de IA e impactos |
| Custo e viabilidade | 45 s | 2.2 |
| Limites, qualidade e aprendizados | 45 s | 2.3 |
| Antes e depois | 15 s | — |
| Evoluções e equipe | 25 s | 2.4 |
| Encerramento | 10 s | — |

### 12.1 Problemática, solução e demonstração (2,5 pts)
Dor, personas, oportunidade de IA, ferramentas usadas, impacto no desenvolvimento (de nenhum teste versionado a uma suíte com testes de backend e frontend), diferenciais (total no servidor, preço congelado, controle de versão, relatórios automáticos, acessibilidade medida) e demonstração com prints reais.

### 12.2 Custo e viabilidade econômica (1,0 pt)

| Tema | Resposta |
|---|---|
| Custo de IA em produção | R$ 0,00 por orçamento: não há chamada de modelo |
| Custo de infraestrutura hoje | Planos gratuitos ou de teste (Supabase Free, Railway em teste, Vercel Hobby) |
| Trade-off custo × qualidade | Regras dão previsibilidade e custo fixo; perdem a flexibilidade de um modelo para sugerir preços |
| Escala | O custo cresce com infraestrutura, não com o número de orçamentos. Uso comercial exige planos pagos ou outro provedor |
| Se entrar IA | Custo mensal ≈ chamadas × tokens × preço do modelo. **Não foi medido; não há estimativa em reais neste documento.** A equipe deve medir em um piloto antes de prometer um número |

### 12.3 Limites, qualidade e aprendizados (1,0 pt)

- **E se a IA falhasse?** O produto não depende dela. No desenvolvimento, o teste pega o erro.
- **Garantia de qualidade:** teste que reproduz o defeito antes da correção, lint, build, revisão humana do diff, conferência do `/health`.
- **O que deixamos de fazer porque a IA não era confiável o bastante:** IA no cálculo de preço.
- **Aprendizados:** a IA erra regra de negócio e detalhes de ambiente; documentos antigos podem prometer o que o sistema não faz; segredos colados em conversa devem ser trocados.

### 12.4 Evoluções futuras e equipe (0,5 pt)

Evoluções não implementadas: sugestão de preço e previsão de demanda com IA (com "Revisar e aplicar"), WhatsApp real com confirmação de entrega, motor de aproveitamento de folha, CI/CD, aviso antecipado de expiração de sessão, acesso do cliente final.

Equipe do Squad 15 e responsabilidades:

| Integrante | Função |
|---|---|
| Luis G | Liderança |
| Kauã | Back-end |
| Leonardo | Banco de dados |
| Marco Antonio e Maria | Front-end e design |
| Marcelo, Luis e Lucas | Documentação |

Os autores que aparecem no histórico do Git (Knunesth, Luis Felipe, Ilannkkj e Kauã Thierry) são contas de usuário e não indicam, por si, a função de cada pessoa.

---

## 13. Documentos relacionados

`Documentacao-Geral/docs/README.md` · `Documentacao-Geral/docs/guias/EXECUCAO_LOCAL.md` · `Documentacao-Geral/docs/guias/DEPLOY.md` · `Documentacao-Geral/docs/relatorios/BLOCKERS.md` · `Documentacao-Geral/docs/relatorios/RELATORIO_SISTEMA.md` · `Documentacao-Geral/docs/relatorios/RELATORIO_DESIGN_ACESSIBILIDADE.md` · `Documentacao-Geral/entregas/ENTREGA_RISEUP.md` · `Documentacao-Geral/docs/guias/GUIA_DE_USO.md` · `Documentacao-Geral/docs/projeto/TESTES.md` · `Documentacao-Geral/docs/guias/WHATSAPP.md` · `Documentacao-Geral/skills/prompts/PROMPT_WINDSURF.md`
