# Documentação do código

> Atualizada em 02/12/2026. Explica o que cada arquivo faz. Se o código mudar, o código vale mais que este texto.
> A calculadora de m² não tem mais tela (retirada em 17/11); as rotas `/api/calculo` continuam no backend.

## Como ler este documento

Cada arquivo de código aparece em um quadro com seu caminho, a função que cumpre e os pontos que merecem atenção. O documento vai de dentro para fora: primeiro a visão geral, depois o banco, o backend e o frontend, e por fim scripts e publicação.

- **Visão geral**: estrutura de pastas e fluxo de uma requisição
- **Banco de dados**: tabelas e migrations
- **Backend**: entrada, configuração, middlewares, utilitários, rotas, controllers e serviços
- **Scripts do backend**
- **Frontend**: entrada, rotas, serviços, componentes e telas
- **Estilos, testes e publicação**
- **Pontos de atenção e dívidas técnicas**

> **Convenção de nomes.** O código mistura português (negócio: `orcamento`, `cliente`, `material`) e inglês (infraestrutura e relatórios: `report`, `delivery`). Isso é histórico do projeto, não uma regra.

## 1. Visão geral

### 1.1 Estrutura de pastas

| Pasta | Conteúdo |
|---|---|
| `Grafica-Maxima-Backend/` | API em Node.js 22 e Express 5. Usa `pg` para falar com o PostgreSQL. Roda no Railway. |
| `Grafica-Maxima-Backend/src/` | `app.js` (montagem do Express), `config/`, `middlewares/`, `routes/`, `controllers/`, `services/`, `utils/`. |
| `Grafica-Maxima-Backend/database/migrations/` | 9 arquivos SQL (001 a 009) aplicados em ordem por `scripts/migrate.js`. |
| `Grafica-Maxima-Backend/scripts/` | Migração, criação do administrador, backup, importação de catálogo, seed de preços e roteiros E2E. |
| `Grafica-Maxima-Backend/tests/` | `unit/` (sem banco), `integration/` (PostgreSQL real em schema temporário) e `helpers/`. |
| `Grafica-Maxima-FrontEnd/` | Aplicação React 19 com Vite 8. Roda na Vercel. |
| `Grafica-Maxima-FrontEnd/src/app/` | Provedores globais, sessão e rotas. |
| `Grafica-Maxima-FrontEnd/src/features/` | Uma pasta por área de negócio: `auth`, `budgets`, `catalog`, `customers`, `dashboard`, `reports`, `settings`, `users`. |
| `Grafica-Maxima-FrontEnd/src/shared/` | Componentes reutilizáveis, hooks, serviço HTTP, utilitários e CSS. |
| `docs/`, `qa-evidence/` | Documentação, dumps do MySQL antigo e capturas de tela de acessibilidade. |

### 1.2 O caminho de uma requisição

Exemplo: a atendente salva um orçamento novo.

```text
Tela NewBudgetPage  →  useSalvarOrcamento (TanStack Query)
   →  api.post("/api/orcamentos")   [axios, cookie de sessão, timeout 10 s]
   →  Vercel reescreve /api/* para a API no Railway
   →  src/app.js: id da requisição → CORS → bloqueio de origem → JSON (100 kB)
   →  autenticar (confere o cookie JWT e a conta no banco)
   →  routes/orcamentosRoutes.js  →  orcamentoController.criarOrcamento
   →  quoteCalculation.calcularOrcamento (valida e recalcula o total)
   →  transação no PostgreSQL: orcamento + item + historico_log
   →  resposta {id_orcamento, valor_total, versao}
   →  a tela invalida o cache, mostra o aviso e abre o detalhe
```

Se algo falha no meio, o `errorHandler` converte o erro em resposta com mensagem em português, sem expor detalhes internos.

## 2. Banco de dados

PostgreSQL 17. O schema é definido apenas por migrations SQL versionadas em `Grafica-Maxima-Backend/database/migrations/`.

### 2.1 Tabelas em uso

| Tabela | Para que serve | Colunas e regras relevantes |
|---|---|---|
| `usuario` | Contas do sistema | `login` único; `senha_hash` (scrypt); `tipo` só aceita `admin` ou `atendente`; `ativo`; `token_version` (migration 008). |
| `cliente` | Cadastro de clientes | `nome`, `cpf_cnpj`, `telefone`, `email`, `endereco`; índices por e-mail e por documento só com dígitos. |
| `orcamento` | Cabeçalho do orçamento | `id_cliente` opcional; `valor_total`, `subtotal`, `desconto_tipo` (percentual ou valor), `desconto_valor`; `status`; `data_validade`, `prazo_entrega`, `observacoes`; `data_finalizacao` (migration 002); `versao` (controle de conflito). |
| `item` | Linhas do orçamento | `id_material`, `tipo_produto`, `quantidade`, `valor_unitario`, `valor_total`, `largura`/`altura` (calculadora de m²) e `precificacao_snapshot` (foto do preço no momento da venda). |
| `material` | Catálogo de materiais | `categoria`, `nome`, quatro valores (custo fixo, custo unitário, lucro fixo, lucro unitário); `ativo` para remoção lógica. |
| `preco_m2` | Preço por m² por tipo de serviço | Chave `tipo`; `preco_base_m2`. |
| `historico_log` | Trilha de auditoria | `id_usuario`, `tabela_afetada`, `id_registro`, `acao`, `valor_antigo`/`valor_novo` (JSON em texto), `data_hora`. |
| `relatorio` | Relatórios semanal e mensal salvos | `tipo` (weekly/monthly), `data_inicio`, `data_fim`, `dados` (jsonb), `resumo`; único por (tipo, início, fim). |
| `whatsapp_destinatario` | Números que recebem relatórios | `telefone` único e no formato E.164; `ativo`. |
| `relatorio_envio` | Cada tentativa de envio | `status` (pending, sent, failed, unknown), `modo` (cloud ou mock), `tentativas`, `id_mensagem`, `erro`; único por (relatório, destinatário). |
| `categoria_material` | Categorias de material (migration 009) | `nome` único. |
| `schema_migrations` | Controle das migrations | Nome do arquivo e data de aplicação. |

As tabelas `papel`, `impressao`, `acabamento`, `corte`, `servico`, `documento` e de ligação (`acabamento_item`, `item_corte`, `servico_item`) vêm do modelo original. Só o importador de catálogo as alimenta e nenhuma tela as usa. O código de exclusão de orçamento ainda limpa essas tabelas de ligação.

### 2.2 Migrations

| Arquivo | O que faz |
|---|---|
| `001_initial_schema.sql` | Cria as 16 tabelas do modelo original, os índices de cliente, material e orçamento e as chaves estrangeiras. |
| `002_data_finalizacao.sql` | Acrescenta `orcamento.data_finalizacao`, preenche orçamentos já finalizados a partir do histórico e cria o índice de período. |
| `003_relatorios.sql` | Cria `relatorio` com restrição de unicidade por período. |
| `004_whatsapp.sql` | Cria `whatsapp_destinatario` e `relatorio_envio`, com validação do telefone por expressão regular. |
| `005_whatsapp_delivery_idempotency.sql` | Inclui o status `unknown` e a unicidade (relatório, destinatário), o que impede entrega duplicada. |
| `006_report_query_indexes.sql` | Índices parciais para acelerar as consultas de relatório. |
| `007_enable_rls.sql` | Liga a segurança por linha (RLS) em todas as tabelas públicas, exceto `schema_migrations`. Não cria políticas: funciona enquanto a aplicação conecta como dona das tabelas. |
| `008_user_token_version.sql` | Acrescenta `usuario.token_version`, usada para derrubar sessões antigas. |
| `009_categoria_material.sql` | Cria `categoria_material` com as categorias padrão e as já usadas. |

## 3. Backend

### 3.1 Entrada e montagem

#### `server.js`

- Ponto de entrada. Carrega o `.env` e **recusa subir sem `JWT_SECRET`**.
- Inicia o agendador de relatórios e coloca o Express para escutar em `PORT` (padrão 3301).

#### `src/app.js`

- `createApp()` monta e devolve a aplicação, sem escutar porta. Isso permite os testes subirem a API sozinha.
- Ordem dos middlewares: desativa `x-powered-by` → gera `X-Request-Id` e registra tempo e status → CORS com cookies → cabeçalhos `nosniff` e `no-store` → **bloqueia escrita vinda de origem não permitida (403)** → leitura de JSON limitada a 100 kB → garante `req.body` como objeto (no Express 5 ele fica indefinido sem JSON, e isso causava erro 500).
- Rotas públicas: `/`, `/health` (testa o banco e o agendador; responde 503 se algum falhar) e `/api/auth`.
- `app.use('/api', autenticar)`: tudo depois disso exige sessão. Em seguida vêm orçamentos, clientes, materiais, cálculo, relatórios e o dashboard.
- Por último: resposta 404 em JSON e o `errorHandler`.

#### `setup.js · migrate.js (raiz do backend)`

- `setup.js` roda `npm run migrate` e depois `npm run seed`, parando no primeiro erro.
- `migrate.js` apenas chama `scripts/migrate.js`. São atalhos para manter compatibilidade.

### 3.2 Configuração (`src/config/`)

#### `src/config/db.js`

- Cria o `Pool` do `pg` a partir de `DATABASE_URL` (obrigatória).
- Interpreta o SSL (`DATABASE_SSL` ou `sslmode` da URL): `disable`, `require`, `verify-ca` ou `verify-full`. Com SSL ligado, exige certificado válido e aceita uma CA própria em `DATABASE_SSL_CA`.
- Exporta `query(texto, valores)` e `getClient()`, que devolve uma conexão dedicada com `beginTransaction`, `commit`, `rollback` e `release`, usada em todas as transações. Também exporta `end()`.

#### `src/config/cors.js`

- `getAllowedOrigins()` junta as origens de `CORS_ORIGINS` (ou `FRONTEND_URL`) com as de desenvolvimento (`localhost:5173` e `5174`). Em produção as origens de desenvolvimento ficam de fora.

#### `src/config/trustProxy.js`

- `parseTrustProxy()` converte a variável `TRUST_PROXY` (false, true, número de saltos, lista ou nome de sub-rede) no formato que o Express espera. Necessário para o limite de login enxergar o IP real atrás do proxy.

#### `src/config/catalogo.js`

- Lista fixa das categorias padrão de material (Offset, Couchê 64, Supremo, Envelope, Kraft e as demais). A rota de materiais as combina com categorias novas criadas pelo admin.

### 3.3 Middlewares (`src/middlewares/`)

#### `src/middlewares/AuthRole.js`

- `autenticar`: lê o token do cookie `grafica_session` (ou do cabeçalho `Authorization: Bearer`) e o valida com `JWT_SECRET`, aceitando só HS256.
- Depois consulta o banco: a conta precisa existir e estar **ativa**, e a versão do token (`ver`) precisa ser igual a `token_version`. Se não for, 401. Por isso trocar a senha encerra as sessões antigas.
- Coloca o usuário (id, nome, login, tipo) em `req.usuario`.
- `apenasAdmin`: responde 403 se `req.usuario.tipo` não for `admin`.

#### `src/middlewares/errorHandler.js`

- Converte erros em resposta JSON. Usa `error.status` (de `HttpError`) ou traduz códigos do PostgreSQL: 22P02 e 23502, 23514 e 22001 viram 422; 23503, 23505 e 40001 viram 409.
- Cada código tem mensagem em português (por exemplo "Já existe um registro com esses dados.").
- Erros 5xx registram só o id da requisição, o status e o código, e devolvem mensagem genérica ao cliente.

#### `src/middlewares/loginRateLimiter.js`

- `createLoginRateLimiter()` usa `express-rate-limit`: por padrão 20 tentativas por janela de 15 minutos (`LOGIN_RATE_LIMIT_MAX` e `LOGIN_RATE_LIMIT_WINDOW_MS`). Passado disso, responde 429 com mensagem em português.
- O contador fica na memória do processo: zera a cada reinício e não é compartilhado entre instâncias.

### 3.4 Utilitários (`src/utils/`)

#### `src/utils/validation.js`

- `HttpError(status, mensagem)`: erro com código HTTP, tratado pelo `errorHandler`.
- `numero()`, `id()`, `texto()` e `data()` validam entradas e lançam 422 com mensagem clara. `data()` aceita `AAAA-MM-DD` e também data-hora ISO (usa só a parte da data), o que corrigiu o defeito de reenviar uma data recebida da própria API.
- `STATUS` e `status()`: valores aceitos pela API: Aberto, Pré-Orçamento, Em análise, Em negociação, Aprovado, Não aprovado, Finalizado e Inativo.
- `dinheiro()` arredonda a 4 casas decimais, evitando erros de ponto flutuante.

#### `src/utils/logger.js`

- Escreve uma linha JSON por evento (`info` e `warn` em stdout, `error` em stderr).
- Só deixa passar campos de uma lista fechada (id da requisição, método, status, duração, código, job, resultado, contagem, telefone mascarado etc.). Dados pessoais não vão para o log.

#### `src/utils/contaProtegida.js`

- `contaProtegida(login)` indica se um login é o da conta administradora principal: `admin`, ou o valor de `PROTECTED_ADMIN_LOGIN`. As rotas de usuários a usam para impedir que outra pessoa altere, desative ou redefina a senha dessa conta.

### 3.5 Rotas (`src/routes/`)

As rotas só definem URL, permissão e validação leve. A regra de negócio fica nos controllers e serviços.

#### `src/routes/AuthRoutes.js`

| Método e caminho | Quem | O que faz |
|---|---|---|
| POST `/login`, `/register` | público, com limite de tentativas | Entrar e criar conta (nasce inativa). |
| POST `/logout` | público | Apaga o cookie de sessão. |
| POST `/password` | logado | Troca a própria senha. |
| GET `/me` | logado | Devolve o usuário da sessão. |
| GET `/usuarios` | admin | Lista contas e marca a conta protegida. |
| PATCH `/usuarios/:id` | admin | Muda perfil e ativo/inativo. Recusa mexer em si mesmo (409) e na conta protegida (403). |
| PATCH `/usuarios/:id/senha` | admin | Redefine a senha (mínimo 12 caracteres), aumenta `token_version` e derruba as sessões. |

#### `src/routes/orcamentosRoutes.js`

- Todas exigem login. POST e GET na raiz; GET e PUT em `/status-orcamento/:id`; GET `/:id/pdf`; GET e PUT `/:id`; DELETE `/:id` só para admin. A ordem importa: as rotas fixas vêm antes de `/:id`.

#### `src/routes/clientesRoutes.js`

- `validarCliente()`: nome, telefone, e-mail e CPF/CNPJ obrigatórios; e-mail com formato válido; documento com 11 ou 14 dígitos; telefone com pelo menos 10 dígitos.
- GET lista; GET `/:id`; POST `/buscar` (por e-mail + documento); POST cria; PUT edita; DELETE exclui.
- O POST usa um **bloqueio consultivo do PostgreSQL** (`pg_advisory_lock`) por documento para que cadastros simultâneos do mesmo CPF criem um só cliente.
- Excluir cliente com orçamentos responde 409 e exige remover os orçamentos antes.

#### `src/routes/materiaisRoutes.js`

- GET devolve os materiais ativos e a lista de categorias (padrão + as criadas). POST, PUT e DELETE só para admin.
- `PUT` e `DELETE /categorias/:nome` renomeiam e excluem categorias (só as sem materiais). DELETE de material é **remoção lógica** (`ativo = false`), o que preserva orçamentos antigos.
- `dados()` valida categoria (2 a 50 caracteres), nome e os quatro valores numéricos.

#### `src/routes/calculoRoutes.js`

- GET `/tipos` (tipos e preços por m²); POST `/metro-quadrado/simulacao` (só simula); POST `/metro-quadrado` (calcula e, com `id_orcamento`, grava o item); PUT `/tipos/atualizar` (altera o preço, só admin).

#### `src/routes/reportRoutes.js`

- Toda a rota exige admin. `GET /` devolve (ou calcula) o relatório do período; `GET /history`; `POST /generate`; `GET /:id`.
- Destinatários: `GET/POST /recipients` (valida telefone E.164, por exemplo +5561999999999) e `DELETE /recipients/:id` (desativa). Envios: `GET /:id/deliveries` e `POST /:id/send`, que responde 409 quando já houve envio e falta confirmar o reenvio.
- `GET /recipients` informa também se o modo é `cloud` ou `mock`.

### 3.6 Controllers (`src/controllers/`)

#### `src/controllers/AuthController.js`

- `login`: busca por login ou e-mail, verifica a senha (sempre gasta tempo de hash, mesmo se o usuário não existir) e só entra se a conta estiver ativa. Assina um JWT de 8 h com o id e `token_version` e o grava em cookie `httpOnly` (`SameSite=Strict` e `Secure` em produção).
- `registrar`: login de 3 a 80 caracteres (letras minúsculas, números, ponto, traço e sublinhado), senha de 12 ou mais, recusa login repetido e **cria sempre atendente inativo**.
- `changePassword`: confere a senha atual, exige senha nova diferente, grava o novo hash, aumenta `token_version` e apaga o cookie.
- `logout`: apaga o cookie (o token em si não é invalidado no servidor).

#### `src/controllers/orcamentoController.js`

O arquivo mais importante do backend.

- `persistir()` serve para criar e editar. Fluxo: valida e calcula (`calcularOrcamento`) → abre transação → na edição, trava a linha (`FOR UPDATE`) e compara `versao`: se diferente, 409 → confere que o cliente existe → para cada item decide o **retrato de preço**: mantém o antigo se o material não mudou, ou fotografa o material atual do catálogo → grava orçamento e itens → remove itens que saíram → registra no histórico → confirma.
- Orçamento novo nasce com status **"Não aprovado"**. Cada edição soma 1 à `versao`.
- `listarOrcamentos`: paginação (padrão 20, máximo 100), busca por número, nome ou e-mail e filtro por status. O filtro "Não aprovado" inclui os status antigos (Aberto, Pré-Orçamento, Em análise); "Aprovado" inclui também Finalizado.
- `obterOrcamento` e `obterStatusOrcamento` devolvem o orçamento com dados do cliente (e os itens, no primeiro).
- `atualizarStatusOrcamento`: exige a `versao` atual (409 se mudou), grava a `data_finalizacao` só ao virar "Finalizado" e limpa se sair dele, e registra no histórico.
- `deletarOrcamento`: em transação, remove itens, documentos e o orçamento e grava a exclusão no histórico.
- `gerarPdfOrcamento`: só para Aprovado ou Finalizado (senão 409); envia o PDF como anexo.

#### `src/controllers/MetroQuadradoController.js`

- `listarTipos` e `atualizarPreco`: lê e altera `preco_m2`.
- `calcular`: lê os preços, chama o serviço de cálculo e, se vier `id_orcamento`, grava o item numa transação: trava o orçamento, limita a 17 itens, insere o item com o resultado como retrato de preço, recalcula subtotal e total aplicando o desconto já existente, soma 1 à versão e registra no histórico.
- `simular` recusa `id_orcamento` e reaproveita `calcular`.

#### `src/controllers/DashBoardController.js`

- Responde a `GET /api/dashboard?mes=AAAA-MM` (padrão: mês atual em `America/Sao_Paulo`; formato inválido responde 422).
- Calcula: orçamentos novos do mês e seu valor; aprovados (Aprovado ou Finalizado); orçamentos ativos agora (tudo menos Inativo e Finalizado); 5 semanas do mês (dias 1–7, 8–14… com o resto na quinta); contagem e valor por status; os 4 últimos e até 50 do período.
- `resumoPeriodo()` repete a conta para o mês atual e o anterior (campo `totais` e `anterior`), incluindo finalizados por `data_finalizacao`.
- `precisamAtencao`: até 6 orçamentos em aberto com validade vencida ou vencendo em 3 dias, ou "Em negociação" há mais de 7 dias.

### 3.7 Serviços (`src/services/`)

#### `src/services/quoteCalculation.js`

- `calcularOrcamento(body)` é a **fonte da verdade do total**. Exige de 1 a 17 itens; valida quantidade (inteiro de 1 a 10 milhões) e valor unitário; calcula total de cada item e subtotal.
- Desconto percentual (até 100) ou em valor (até o subtotal). Devolve itens, subtotal, desconto e `valor_total`, tudo arredondado com `dinheiro()`.

#### `src/services/MetroQuadradoService.js`

- `calcularMetroQuadrado(dados, preços)`: área = largura × altura; custo = área × preço por m² × quantidade; total = custo × (1 + acréscimo%). Devolve área por peça, área total, custo por peça, valor da margem, valor unitário e total.
- Nunca lança exceção: devolve `{sucesso: false, erros}` para a tela exibir.

#### `src/services/password.js`

- `hashPassword`: sal aleatório de 16 bytes e `scrypt` de 64 bytes; grava no formato `scrypt$sal$hash`.
- `verifyPassword`: compara com `timingSafeEqual` (tempo constante). Com hash inválido ou usuário inexistente, ainda faz uma derivação "de mentira" para não revelar, pelo tempo de resposta, se o usuário existe.

#### `src/services/orcamentoPdf.service.js`

- `renderOrcamentoPdf(orcamento, stream)` desenha o PDF A4 com `pdfkit`: faixa colorida e logotipo, dados da empresa, cartão do cliente, validade, prazo e situação, tabela de itens (com quebra de página e cabeçalho repetido), resumo (subtotal, desconto, total), observações e rodapé "Página X de Y".
- Os dados da empresa (nome, CNPJ, endereço, telefone, e-mail e site) estão **fixos no código**.
- Datas e moeda saem no padrão brasileiro. O desconto mostrado é calculado como subtotal menos total.

#### Relatórios (`src/services/reporting/`)

#### `src/services/reporting/period.js`

- `getPeriod(tipo, data)`: calcula início e fim da semana (segunda a domingo) ou do mês, o período anterior e os limites em UTC correspondentes à meia-noite do fuso configurado, com tratamento de horário de verão.
- `todayAtTimezone()` dá a data de hoje no fuso. `isPeriodOpen()` diz se o período ainda não terminou.

#### `src/services/reporting/reportService.js`

- `collectMetrics()`: orçamentos criados, conversão, vendas finalizadas, receita, aprovados/em produção, ticket médio e os 5 produtos mais vendidos entre os finalizados.
- `calculateReport()` lê o período atual e o anterior numa transação somente leitura de isolamento `REPEATABLE READ` (os dois números veem o mesmo instante), calcula as variações e gera o **resumo em português**. Grava com `INSERT ... ON CONFLICT DO UPDATE`, de modo que gerar de novo atualiza em vez de duplicar.
- `getReport()`: período fechado devolve o relatório salvo; período aberto recalcula. `refreshIfOpen()` atualiza antes de enviar. Também há `listReports` e `getReportById`.

#### `src/services/reporting/reportScheduler.js`

- `startReportScheduler()` agenda com `node-cron` o relatório semanal (padrão `0 8 * * 1`) e o mensal (`0 8 1 * *`) no fuso configurado.
- Ao iniciar, `runReportCatchup()` recupera execuções perdidas, por exemplo se o servidor estava desligado na segunda às 8h.
- `withReportLock()` usa `pg_try_advisory_lock` para que, com várias instâncias, só uma processe. O envio ignora quem já recebeu.
- `getSchedulerStatus()` alimenta o `/health`.

#### WhatsApp (`src/services/whatsapp/`)

#### `src/services/whatsapp/WhatsAppProvider.js`

- `WhatsAppProvider.sendReport()`: em modo **mock** só registra no log (telefone mascarado) e devolve um id falso. Em modo **cloud** chama a Graph API da Meta com uma mensagem de **template** e cinco variáveis (tipo, período, vendas finalizadas, receita, conversão), com limite de 15 s.
- Marca o erro como "repetível" para falha de rede, HTTP 429 e 5xx. Em 429 respeita o cabeçalho `Retry-After`. Erros 4xx não são repetidos.
- O modo cloud só vale se `WHATSAPP_MODE=cloud`, o token e o id do número estiverem definidos.

#### `src/services/whatsapp/deliveryService.js`

- Gerencia destinatários (listar, criar com limite de 5 ativos e 10 no total, desativar) e o destino padrão do `.env`.
- `sendReport()` reserva uma linha em `relatorio_envio` por destinatário (a unicidade evita envio duplicado), tenta até 4 vezes com esperas de 1, 4 e 15 s, e grava o resultado (`sent` ou `failed`). Se já existe envio, pede confirmação antes de reenviar.
- Envios presos em `pending` por mais de 5 minutos viram `unknown`.

## 4. Scripts do backend (`scripts/` e raiz)

| Arquivo | Função |
|---|---|
| `scripts/migrate.js` | Aplica as migrations em ordem, cada uma em transação, registrando em `schema_migrations`. Usa um bloqueio consultivo para que duas execuções não colidam. Rodar de novo é seguro. |
| `scripts/bootstrap-admin.js` | Cria o primeiro administrador a partir de `BOOTSTRAP_ADMIN_LOGIN` e `BOOTSTRAP_ADMIN_PASSWORD` (mínimo de 16 caracteres). Recusa criar um segundo admin. |
| `seed.js` | Dados de demonstração: usuários, seis clientes, materiais, preços e 36 orçamentos de três meses. Só roda em banco sem usuários e exige `ADMIN_PASSWORD` e `ATTENDANT_PASSWORD`. |
| `scripts/guard-seed.js` | Bloqueia o seed em produção, salvo `ALLOW_SEED_IN_PRODUCTION=true`. |
| `scripts/seed-prices.js` | Cadastra os preços por m² padrão (banner, adesivo, lona, papel) sem sobrescrever os existentes. |
| `scripts/import-catalog.js` | Importa catálogos por CSV (materiais, papéis, impressões, acabamentos, cortes e preços por m²), validando campos e atualizando por chave natural. Modelos em `Grafica-Maxima-Backend/docs/modelos-catalogo/`. |
| `scripts/backup-db.js` | Gera um backup com `pg_dump` em `private-backups/` (ignorada pelo Git). A senha vai por variável de ambiente, não por argumento. |
| `scripts/check-syntax.js` | É o `npm run build` do backend: roda `node --check` em todos os `.js`. |
| `scripts/e2e-connection.js` · `e2e-phase7.js` | Roteiros ponta a ponta contra um backend e banco reais: login, clientes, orçamento, status, PDF, m², dashboard, relatórios e permissões. |

#### Comandos do `package.json` (backend)

| Comando | Faz |
|---|---|
| `npm run dev` / `start` | Sobe com nodemon / sobe normalmente. |
| `migrate`, `seed`, `bootstrap-admin`, `import-catalog`, `backup-db` | Executam os scripts acima. |
| `test` | Testes unitários, sem banco. |
| `test:integration` · `test:all` · `test:coverage` | Integração (precisa de PostgreSQL local), tudo, e cobertura. |

## 5. Frontend

### 5.1 Entrada e infraestrutura

#### `index.html · src/main.jsx`

- `index.html` é a página única; `main.jsx` monta o React em modo estrito, carrega a fonte Inter (400 a 700) e o CSS global.

#### `src/app/App.jsx`

- Envolve tudo em `AppProviders`. Troca o título da aba a cada rota ("Dashboard | Gráfica Máxima") e, ao mudar de página, move o foco para o título, o que ajuda leitores de tela.

#### `src/app/AppProviders.jsx · SessionContext.js`

- Ao abrir o site, chama `GET /api/auth/me` para saber se há sessão ativa, mostrando "Carregando sessão…" até responder.
- Cria o `QueryClient` (sem recarregar ao focar a janela, dados frescos por 5 min), o contexto de sessão (`usuario` e `setUsuario`), o provedor de avisos e o roteador.
- Escuta o evento `session-expired` (disparado pelo serviço HTTP): limpa a sessão e o cache. `SessionContext.js` só cria o contexto.

#### `src/app/AppRoutes.jsx`

- Sem usuário: só `/login` e `/cadastro`; qualquer outra rota vai ao login.
- Com usuário: tudo dentro de `AppShell`. `/relatorios` e `/usuarios` só abrem para admin (senão voltam ao dashboard). Relatórios é carregado sob demanda (`React.lazy`) para reduzir o pacote inicial.

#### `src/shared/services/api.js`

- Instância do `axios` com `withCredentials` (envia o cookie) e timeout de 10 s. Em desenvolvimento usa `VITE_API_URL` (padrão `localhost:3301`); em produção usa a mesma origem.
- Se qualquer resposta for 401 fora das rotas de acesso, dispara `session-expired`.
- `mensagemErro(erro)` devolve a mensagem da API ou, sem resposta, texto diferente para "demorou demais" e "sem conexão".

#### `src/shared/utils/`

- `cn.js`: junta classes CSS (`clsx` + `tailwind-merge`).
- `format.js`: `moeda`, `decimal`, `inteiro`, `dataBR`, `dataISO`, `aprovado`, e as máscaras `documentoBR` (CPF ou CNPJ) e `telefoneBR`.
- `password.js`: `avaliarSenha()` avalia a senha (12 caracteres, maiúscula e minúscula, número, símbolo recomendado), dá nível de Fraca a Forte e derruba a nota se contiver o login.

#### `src/shared/hooks/useToast.js`

- Dá acesso a `toast.success()`, `toast.error()` e `toast.dismiss()`. Sem provedor (em testes), as funções não fazem nada.

### 5.2 Componentes compartilhados (`src/shared/components/`)

| Arquivo | Função |
|---|---|
| `ui/Button.jsx` | Botão com variantes (primário, sutil etc.) e estado de carregamento. |
| `ui/InputField.jsx` | Campo com rótulo ligado por `id` automático, mensagem de erro anunciada e suporte ao React Hook Form. |
| `ui/PasswordField.jsx` | Campo de senha com mostrar/ocultar e o componente `PasswordStrength` (medidor e lista de requisitos). |
| `ui/NumericInput.jsx` | Campo numérico no padrão brasileiro (1.234,50). Aceita só dígitos e uma vírgula, nunca o sinal de menos, respeita `max` e `decimals` (0 para inteiros). |
| `ui/Modal.jsx` | Janela modal sobre o `<dialog>` nativo: foco preso, Esc fecha, clique fora fecha. |
| `ui/Toast.jsx` | `ToastProvider`: avisos no canto da tela (5 s para sucesso, 8 s para erro) com botão de fechar. |
| `ui/Table.jsx` | Tabela com região rolável acessível por teclado. |
| `ui/Badge.jsx`, `Feedback.jsx`, `Spinner.jsx` | Etiqueta colorida, bloco de erro ou mensagem e indicador de carregamento. |
| `ui/index.js` | Reexporta os componentes acima. |
| `domain/status.js` | Opções de status oferecidas (Não aprovado, Em negociação, Aprovado, Finalizado, Inativo) e a cor de cada um. Status antigos (Aberto, Pré-Orçamento, Em análise) ainda são exibidos, mas não oferecidos. |
| `domain/StatusBadge.jsx`, `StatusSelect.jsx` | Etiqueta de status e lista de opções que troca o status. |
| `layout/AppShell.jsx` | Estrutura da página: link "Pular para o conteúdo", menu lateral e área principal. |
| `layout/Sidebar.jsx` | Menu lateral com os atalhos conforme o perfil, dados do usuário e botão Sair (chama `/api/auth/logout`). No celular vira menu recolhível. |
| `layout/PageHeader.jsx` | Cabeçalho com título (que recebe o foco), subtítulo e ação (voltar ou novo orçamento). |

### 5.3 Áreas de negócio (`src/features/`)

#### Autenticação

#### `features/auth/pages/AccessPage.jsx`

- Tela única de **login** e **cadastro** (a propriedade `cadastro` escolhe). Validação com `zod`: login de 3 ou mais caracteres; no cadastro, senha de 12 ou mais, confirmação igual e medidor de força.
- No login chama `POST /api/auth/login`, guarda o usuário no contexto e vai ao dashboard. No cadastro avisa que a conta aguarda liberação.

#### Orçamentos

#### `features/budgets/hooks/useBudgets.js`

- Hooks do TanStack Query: `useOrcamentos` (lista com paginação mantendo a página anterior), `useOrcamento`, `useSalvarOrcamento` (POST ou PUT), `useAlternarStatusOrcamento` e `useDeletarOrcamento`. Cada mutação invalida o cache de listas e do dashboard.

#### `features/budgets/quoteCustomer.js`

- Guarda o cliente escolhido na primeira etapa em `sessionStorage` até o orçamento ser salvo, com tratamento para navegadores sem armazenamento.

#### `features/budgets/pages/CustomerStepPages.jsx`

- `EscolherCliente` (`/orcamentos/novo`): tabela de clientes com busca e opção de seguir sem cliente. `CadastrarCliente`: formulário de novo cliente. Ambos seguem para `/orcamentos/novo/producao`. O componente `Etapas` mostra o passo atual.

#### `features/budgets/pages/NewBudgetPage.jsx`

A tela mais complexa (506 linhas); serve para criar e editar.

- Carrega o catálogo e, na edição, o orçamento. O formulário usa `react-hook-form` com `useFieldArray` para as linhas de material (máximo 17).
- Ao escolher um material, sugere o valor unitário = custo unitário + lucro unitário, coloca quantidade 1 e abre a próxima linha em branco.
- Calcula na hora subtotal, desconto e total. Lista os problemas (sem material, quantidade menor que 1, valor ausente, desconto acima de 100% ou do subtotal) e só envia quando não há nenhum.
- Monta o corpo da requisição com a `versao` lida, o que ativa a proteção contra edição simultânea. No sucesso, avisa, limpa o cliente guardado e abre o detalhe.
- `TrocarCliente` é uma janela para trocar ou cadastrar cliente sem perder os materiais. Uma barra fixa embaixo mostra subtotal, desconto, total e o botão Salvar.

#### `features/budgets/pages/BudgetsPage.jsx`

- Lista de orçamentos: busca com atraso (filtra ao digitar), filtro por status em botões, status alterado na própria linha (com `versao`), ações Ver e Editar e paginação.

#### `features/budgets/pages/BudgetStatusPage.jsx`

- Detalhe do orçamento: cliente, itens, subtotal, desconto e total. Botões para alterar status, editar, **gerar PDF** (baixa o arquivo pela API como `blob`) e excluir (apenas admin).

#### Catálogo e clientes

#### `features/catalog/hooks/useCatalog.js · pages/PapersPage.jsx`

- Hooks do catálogo (cache de 30 min) e da gravação e remoção de material.
- A tela "Papel" mostra um cartão por categoria com tabela de materiais. Só o admin vê Adicionar, Renomear, Excluir categoria e a edição de materiais. `MaterialModal` permite criar material, escolher ou criar categoria e remover.

#### `features/customers/…`

- `hooks/useCustomers.js`: listar, salvar (POST ou PUT) e excluir; salvar também invalida a lista de orçamentos.
- `components/CustomerForm.jsx`: formulário com `zod` (nome de 3 letras ou mais, e-mail válido), máscaras de documento e telefone. Usado na tela Clientes e no fluxo de orçamento.
- `components/CustomerTable.jsx`: tabela com busca instantânea; as ações da última coluna vêm por parâmetro (selecionar, editar, excluir).
- `pages/CustomersPage.jsx`: tela Clientes: formulário de novo cliente, lista e edição em janela.

#### Dashboard

#### `features/dashboard/…`

- `hooks/useDashboard.js`: busca o dashboard do mês (cache de 5 min).
- `pages/DashboardPage.jsx`: escolhe o mês e monta as partes. `components/DashboardHeader.jsx`: seletor de período e botão "Este mês".
- `components/DashboardKPIs.jsx`: cartões de indicadores e `WeeklyChart`, gráfico de barras ou linha em **SVG puro** (sem biblioteca), com eixo "redondo", rótulos e texto alternativo; faixa de contagem por status.
- `components/DashboardTable.jsx`: tabela "Últimos orçamentos".

#### Relatórios, configurações e usuários

#### `features/reports/pages/ReportsPage.jsx (+ reports.css)`

- Escolhe semanal ou mensal e a data de referência, mostra os indicadores com a variação ante o período anterior (seta e percentual), o resumo em português, o gráfico de tendência de receita (SVG), os produtos mais vendidos e o histórico.
- `RecipientsPanel`: lista, cadastra e remove destinatários do WhatsApp, mostra o modo (teste ou real) e o histórico de envios, e permite "Enviar por WhatsApp agora" (com confirmação se já houve envio). Também há "Imprimir / salvar PDF".

#### `features/settings/pages/SettingsPage.jsx`

- "Minha conta" (dados), "Senha" (senha atual, nova e confirmação, com o olho para mostrar) e, para admin, atalhos de "Administração".

#### `features/users/hooks/useUsers.js · pages/UsersPage.jsx`

- Hooks: listar, salvar perfil e ativo, redefinir senha e trocar a própria senha.
- Tela de usuários (admin): lista com perfil e ativo editáveis, liberar ou desativar acesso e `RedefinirSenhaModal`. Os controles da conta protegida e da própria conta ficam bloqueados.

### 6. Estilos, testes e publicação

### 6.1 Estilos (`src/shared/styles/`)

| Arquivo | Papel |
|---|---|
| `global.css` | Importa os demais em ordem; `experience.css` vem por último. |
| `reset.css`, `base.css`, `document.css` | Reinício do navegador e regras básicas do documento. |
| `tokens.css` | Variáveis de design: cores da marca (ciano, magenta, amarelo, índigo), espaçamento, raios, sombras e foco. |
| `components.css`, `wireframe.css`, `screens.css`, `brand.css` | Estilo dos componentes e das telas, derivado dos wireframes de 1440 px. |
| `accessibility.css` | Foco visível, alvos de toque de 44 px e redução de movimento. |
| `experience.css` | Camada de novembro de 2026: espaçamento entre ações, formulários e ajustes de leitura. Estilo novo deve ir aqui. |
| `features/reports/reports.css` | Estilo da tela de relatórios. |

### 6.2 Testes

| Onde | O que cobre |
|---|---|
| `Backend/tests/unit/` | `validation`, `quoteCalculation`, `metroQuadrado`, `period`, `reportScheduler`, `seguranca` (senha, CORS, proxy, limite de login, log), `whatsappProvider`, `scripts` e `app`. |
| `Backend/tests/integration/` | `auth`, `cadastros`, `orcamentos` (inclui edição simultânea), `operacao` (m², dashboard, migrations) e `relatorios`. Usam PostgreSQL real em schema temporário. |
| `Backend/tests/helpers/` | `env.js` e `integracao.js`: preparam o ambiente e o schema temporário. |
| `FrontEnd/tests/` | `api`, `budgets`, `dashboard-period`, `pages`, `routes`, `ui`, `utils`; `helpers/` monta os provedores. Usa Vitest e Testing Library. |
| `FrontEnd/scripts/qa-a11y.js` | Verificação de acessibilidade: sobe backend e frontend, navega com Playwright, roda axe e Lighthouse e grava capturas em `Documentacao-Geral/evidencias/qa-evidence/`. |

### 6.3 Configuração e publicação

| Arquivo | Papel |
|---|---|
| `FrontEnd/vite.config.js` | Plugins React e Tailwind, atalho `@` para `src`, porta 5173. |
| `FrontEnd/vercel.json` | Reescreve `/api/*` para a API no Railway e as demais rotas para `index.html` (SPA). |
| `FrontEnd/netlify.toml` | Alternativa de hospedagem (build e redirecionamento SPA). |
| `FrontEnd/eslint.config.js`, `vitest.config.js`, `jsconfig.json` | Lint, testes e atalhos de importação. |
| `Backend/railway.json`, `.railwayignore` | Configuração de execução e arquivos ignorados no envio ao Railway. |
| `docker-compose.yml` (raiz) | PostgreSQL local para desenvolvimento. |
| `variaveis-de-ambiente/README.md` | Modelos dos arquivos `.env`. O `.env` real nunca é versionado. |

## 7. Pontos de atenção e dívidas técnicas

Observados ao ler o código. Os itens seguem a ordem de importância.

| # | Ponto | Onde |
|---|---|---|
| 1 | **Dados da empresa fixos no PDF** (CNPJ, endereço, telefone, e-mail, site). Mudar um dado exige alterar o código. | `orcamentoPdf.service.js` |
| 2 | **Preço livre**: o valor unitário de cada item é definido por quem chama a API; não há trava contra preço abaixo do custo. | `quoteCalculation.js` |
| 3 | **Limite de login em memória**: zera no reinício e não vale entre instâncias. | `loginRateLimiter.js` |
| 4 | **Logout não invalida o token** no servidor; só apaga o cookie. | `AuthController.js` |
| 5 | **Qualquer usuário logado exclui cliente** sem orçamentos; só excluir orçamento exige admin. | `clientesRoutes.js` |
| 6 | **Cliente sem campo de endereço na API**, embora o PDF o imprima quando existe. | `clientesRoutes.js` |
| 7 | **RLS ligada sem políticas**: com outro usuário de banco que não seja dono das tabelas, as consultas voltariam vazias. | migration 007 |
| 8 | **Dashboard** tem trechos com nomes enganosos (`semanas[].ativos` soma valores, não conta) e consultas repetidas. | `DashBoardController.js` |
| 9 | **Tabelas do modelo original sem uso** (papel, impressão, acabamento, corte, serviço, documento) e código de limpeza delas. | migration 001, `orcamentoController.js` |
| 10 | **Estilos extensos** (`brand.css` e `experience.css` passam de 1.000 linhas cada) e camadas sobrepostas. | `shared/styles/` |
| 11 | **Falta CI**: nenhum fluxo roda lint, build e testes a cada alteração. | sem `.github/` |

> **Limites desta documentação.** Os arquivos de teste, CSS e dados foram descritos em grupo. As telas do frontend foram documentadas pela estrutura, pelos hooks e pelas chamadas de API, sem execução no navegador. O comportamento de cada tela foi conferido nas capturas do repositório.
