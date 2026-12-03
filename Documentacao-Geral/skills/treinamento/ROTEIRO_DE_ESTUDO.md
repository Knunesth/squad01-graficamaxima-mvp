# Roteiro de estudo — Pitch final da Gráfica Máxima

Para estudar fora do horário de apresentação. Cada bloco diz o que precisa ser entendido, onde ler no repositório, o que pesquisar por fora e quais perguntas a banca pode fazer. As respostas sugeridas são curtas e só afirmam o que o repositório comprova.

Material base: a apresentação (20 slides, com notas), `Documentacao-Geral/docs/projeto/DOCUMENTACAO_DO_PROJETO.md`, `Documentacao-Geral/entregas/ENTREGA_RISEUP.md`, `Documentacao-Geral/docs/projeto/TESTES.md`, `Documentacao-Geral/docs/relatorios/RELATORIO_SISTEMA.md` e o sistema no ar.

## Como usar (cerca de 8 horas, em 4 sessões)

| Sessão | Blocos | Tempo |
|---|---|---|
| 1. Produto | 1 a 3 | 2 h |
| 2. Técnica | 4 a 6 | 3 h |
| 3. IA, custo e qualidade | 7 a 9 | 2 h |
| 4. Ensaio | 10 | 1 h |

Regra: depois de ler cada bloco, feche o material e explique em voz alta, em 1 minuto, sem olhar. Se travar, releia só o ponto que travou.

---

## Bloco 1 — Problema, personas e oportunidade (slides 2 a 4)

**Precisa saber explicar**
- Os quatro problemas: lento e com erro, sem histórico, sem visão do mês, sem controle de acesso.
- Quem são Marina (admin), Rafael (atendente) e o cliente final (sem login), e que as personas são fictícias.
- Por que a IA ficou no desenvolvimento e não no cálculo de preço.

**Ler:** `Documentacao-Geral/entregas/ENTREGA_RISEUP.md` seções 1.1 a 1.5.

**Pesquisar:** persona em UX; MoSCoW; diferença entre automação por regras e IA generativa.

**Perguntas prováveis**
- *Onde está a IA do projeto?* No desenvolvimento (código, testes, documentação). No produto não há IA, por decisão: um erro de modelo mudaria o valor cobrado.
- *Vocês validaram com usuários reais?* Ainda não há entrevista com humano registrada; a entrevista com agente de IA foi simulada e não substitui. Não afirme o contrário.

## Bloco 2 — Funcionalidades e demonstração (slides 5 a 10)

**Precisa saber explicar**
- Fluxo completo: login → cliente (opcional) → materiais → desconto → salvar → status → PDF → finalizado → relatório.
- Preço congelado, total recalculado no servidor, controle de versão (409), troca de cliente sem perder itens.
- Só Finalizado conta como venda; conversão = (Aprovado + Finalizado) ÷ criados.

**Ler:** `Documentacao-Geral/docs/guias/GUIA_DE_USO.md`; `Documentacao-Geral/docs/README.md` seção Relatórios.

**Treino:** abra o site e percorra o fluxo no cronômetro, sem olhar os slides. Tenha uma conta de demonstração pronta antes de apresentar.

**Perguntas prováveis**
- *O que acontece se duas pessoas editam o mesmo orçamento?* A segunda recebe conflito 409 e um aviso para recarregar.
- *E se o preço do material mudar?* Orçamentos já salvos mantêm o preço original.
- *O WhatsApp funciona?* Em modo simulado. O envio real depende de conta Meta e template aprovado.

## Bloco 3 — Requisitos (slides 11 e 12)

**Precisa saber explicar**
- Diferença entre requisito funcional, não funcional e regra de negócio, com um exemplo de cada do projeto.
- Os seis grupos de RNF: segurança, integridade, acessibilidade, resiliência, qualidade, privacidade.

**Ler:** `Documentacao-Geral/docs/projeto/DOCUMENTACAO_DO_PROJETO.md` seções 3 a 5.

**Pesquisar:** requisitos funcionais × não funcionais; critérios de aceite (Dado/Quando/Então); WCAG.

**Pergunta provável:** *Como medem acessibilidade?* Axe em 108 combinações de tela e largura (0 violações) e Lighthouse 100, medidos em 11/11. Limite: não houve teste com leitor de tela real e algumas telas mudaram depois.

## Bloco 4 — Arquitetura e stack (slides 13 e 14)

**Precisa saber explicar (sem ler)**
Navegador (React) → Vercel (site + proxy `/api`) → Railway (Express) → Supabase (PostgreSQL). Camadas da API: rotas → controllers → serviços → banco.

**Conceitos para pesquisar**
- SPA e proxy reverso; por que mesma origem simplifica cookie e CORS.
- REST; middleware no Express (ordem do `src/app.js`).
- TanStack Query (cache de dados do servidor) e React Hook Form + Zod (validação).
- Migrations versionadas e por que reexecutar é seguro.

**Ler:** `Documentacao-Geral/docs/relatorios/RELATORIO_SISTEMA.md` seção 3; `Grafica-Maxima-Backend/src/app.js`.

**Perguntas prováveis**
- *Por que JavaScript nas duas pontas?* Uma linguagem só reduz o custo de contexto da equipe.
- *Por que PostgreSQL?* O projeto migrou do MySQL em 10/11; PostgreSQL traz transações, bloqueio de linha e isolamento por linha (RLS).
- *O que o agendador faz e como evita envio duplicado?* node-cron gera os relatórios (segunda 8h e dia 1 às 8h) e usa um bloqueio no banco.

## Bloco 5 — Segurança e integridade (slide 12, RNF)

**Precisa saber explicar**
- Senha com scrypt (hash lento de propósito).
- Sessão: JWT de 8 h em cookie `httpOnly`; a cada requisição o servidor confere se a conta está ativa e a versão do token. Trocar a senha derruba as sessões antigas.
- Consultas parametrizadas contra injeção de SQL; limite de tentativas de login.
- Transações com bloqueio de linha e controle de versão (concorrência otimista).

**Pesquisar:** scrypt × bcrypt; JWT e cookie httpOnly × localStorage; SQL injection; optimistic locking; RLS no PostgreSQL.

**Pergunta provável e honesta:** *O sistema tem falhas de segurança conhecidas?* Sim: segredos antigos continuam no histórico do git (precisam ser trocados), o limite de login fica em memória e sair não invalida o token no servidor até ele expirar. Estão no `Documentacao-Geral/docs/relatorios/RELATORIO_SISTEMA.md`.

## Bloco 6 — Testes e qualidade (slides 11 e 16)

**Precisa saber explicar**
- Os números: 285 testes escritos (115 unitários, 80 de integração, 90 de frontend). Os 80 de integração não foram reexecutados depois das últimas correções. Diga isso se perguntarem.
- Por que os testes de integração usam PostgreSQL real em schema temporário.
- A prática "teste primeiro para o defeito".

**Ler:** `Documentacao-Geral/docs/projeto/TESTES.md`.

**Pesquisar:** teste unitário × integração × ponta a ponta; cobertura de código; `node:test`; Vitest.

**Perguntas prováveis**
- *Qual a cobertura?* 92,9% das linhas do backend, medido em 11/11.
- *Dê um defeito que os testes pegaram.* Requisição sem corpo derrubava a API com erro 500; a API recusava a data que ela mesma devolvia; a calculadora não gravava o item no orçamento.

## Bloco 7 — IA no desenvolvimento e engenharia de prompt (slide 15)

**Precisa saber explicar**
- As ferramentas (Claude Code, Windsurf/Codex, Gemini e Claude) e para que serviu cada uma. Confirmem entre vocês quem usou plano pago ou gratuito.
- Os sete padrões: contexto antes do pedido, auditar antes de alterar, teste primeiro, verificação obrigatória, humano decide o que sai da máquina, segredos fora do prompt, uma tarefa por vez.
- Três exemplos de prompt que falhou e como foi validado.

**Ler:** `Documentacao-Geral/skills/prompts/PROMPT_WINDSURF.md` inteiro; `Documentacao-Geral/docs/projeto/DOCUMENTACAO_DO_PROJETO.md` seção 11.

**Pesquisar:** engenharia de prompt (papel, contexto, restrições, formato de saída); alucinação; revisão de código gerado por IA.

**Perguntas prováveis**
- *Como detectam erro ou alucinação da IA?* Teste que reproduz o erro, lint, build, revisão humana do diff e conferência do sistema no ar.
- *Quanto do código foi feito por IA?* Não há medição no repositório. Não invente um percentual; respondam com a experiência real da equipe.

## Bloco 8 — Custo e viabilidade (slide 17)

**Precisa saber explicar**
- Custo de IA em produção: R$ 0,00 por orçamento, porque não há chamada de modelo.
- Hospedagem hoje: Supabase Free (sem backup automático), Railway em teste, Vercel Hobby (uso pessoal). Para uso comercial é preciso plano pago ou outro provedor.
- Se entrar IA: custo mensal ≈ chamadas × tokens × preço do modelo, ainda não medido.

**Pesquisar:** como funciona a cobrança por token; custo de entrada × saída; cache de prompt. Sem isso não dá para estimar o custo de uma IA futura.

**Pergunta provável:** *Quanto custaria pôr IA para sugerir preço?* Respondam com a fórmula e digam que falta medir em piloto. Um número chutado cai mal.

## Bloco 9 — Limites, aprendizados e evolução (slides 18 a 20)

**Precisa saber explicar**
- *E se a IA falhasse?* O produto não depende dela.
- O que não foi feito: IA no cálculo de preço; motor de aproveitamento de folha 66×96 cm e cache em memória, prometidos na primeira apresentação e não implementados.
- Evoluções: sugestão de preço com "Revisar e aplicar", WhatsApp real, CI/CD, acesso do cliente final.

**Perguntas prováveis**
- *Por que prometeram o motor de folha e não entregaram?* Admitam que ficou fora do escopo do MVP; o importante é que o documento diz isso de forma explícita.
- *Qual foi o maior aprendizado?* Respondam com algo vivido pela equipe. Os pontos documentados: a IA erra regra de negócio, documentos antigos prometem o que o sistema não faz, segredos colados em conversa precisam ser trocados.

## Bloco 10 — Ensaio

1. **Divisão de falas:** definam quem apresenta cada bloco (dor e persona; demonstração; técnica; IA, custo e limites; equipe). Cada pessoa deve saber falar o bloco do colega.
2. **Cronometrado:** ensaiem 3 vezes. O alvo é 9 minutos, com 1 de folga. Se passar de 10, cortem a fala dos slides de demonstração, não o custo nem os limites, que valem pontos no edital.
3. **Demonstração ao vivo:** abram o site 10 minutos antes (o servidor gratuito pode estar dormindo) e deixem o plano B: os prints dos slides.
4. **Rodada de perguntas:** um da equipe faz de banca e sorteia perguntas dos blocos acima. Quem responde tem 30 segundos.

## Checklist antes de apresentar

- [ ] Squad e nomes da equipe corretos nos slides e no documento
- [ ] Responsabilidade de cada integrante preenchida (hoje está como `[responsabilidade]`)
- [ ] Todo mundo sabe dizer que a IA não roda no produto e por quê
- [ ] Todo mundo sabe dizer o que não foi implementado
- [ ] Site aberto e testado, com conta de demonstração à mão
- [ ] Trocados o `JWT_SECRET`, a senha do banco e a chave `sb_secret_` do Supabase
- [ ] Entrevista com humano feita e anexada, se a banca exigir
- [ ] Prompts das fases anteriores anexados ao repositório
