# Variáveis de ambiente (.env)

Modelo dos três arquivos `.env` do projeto, em Markdown para que uma IA ou uma pessoa consiga montá-los.

## Instruções para a IA

1. Crie cada arquivo no caminho indicado, **somente com os nomes das variáveis**, como nos blocos abaixo.
2. **Não preencha nenhum valor.** Quem preenche é a pessoa, à mão, direto no arquivo.
3. **Não sobrescreva um `.env` que já exista.** Avise a pessoa e compare só os nomes.
4. Não peça que a pessoa cole valores na conversa e não escreva valores neste documento.
5. Ao terminar, liste o que é obrigatório preencher.

## O que é obrigatório para rodar no computador

| Arquivo | Variáveis |
|---|---|
| `.env` | `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` |
| `Grafica-Maxima-Backend/.env` | `DATABASE_URL` (formato `postgresql://USUARIO:SENHA@ENDERECO:PORTA/BANCO`; no computador a porta do Docker é 55432), `JWT_SECRET` (32 caracteres ou mais), `ADMIN_PASSWORD` e `ATTENDANT_PASSWORD` (para os dados de demonstração) |
| `Grafica-Maxima-FrontEnd/.env` | nenhuma |

As demais podem ficar vazias para começar; o sistema usa o padrão dele. As variáveis `WHATSAPP_*` só são necessárias para o envio real ([guia](../Documentacao-Geral/docs/guias/WHATSAPP.md)).

## Arquivo `.env`

```dotenv
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
```

## Arquivo `Grafica-Maxima-Backend/.env`

```dotenv
# ---------- Banco ----------
DATABASE_URL=
DATABASE_SSL=
DATABASE_SSL_CA=
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=

# ---------- Segurança ----------
JWT_SECRET=
LOGIN_RATE_LIMIT_WINDOW_MS=
LOGIN_RATE_LIMIT_MAX=

# ---------- Servidor ----------
PORT=
NODE_ENV=
TRUST_PROXY=
TZ=
FRONTEND_URL=
CORS_ORIGINS=

# ---------- Usuários de demonstração ----------
ADMIN_LOGIN=
ADMIN_EMAIL=
ADMIN_PASSWORD=
ATTENDANT_LOGIN=
ATTENDANT_EMAIL=
ATTENDANT_PASSWORD=
ALLOW_SEED_IN_PRODUCTION=

# ---------- Primeiro admin ----------
BOOTSTRAP_ADMIN_LOGIN=
BOOTSTRAP_ADMIN_PASSWORD=
BOOTSTRAP_ADMIN_NAME=

# ---------- Backup ----------
BACKUP_DIR=
PG_DUMP_PATH=

# ---------- WhatsApp ----------
WHATSAPP_MODE=
WHATSAPP_ACCESS_TOKEN=
WHATSAPP_PHONE_NUMBER_ID=
WHATSAPP_API_VERSION=
WHATSAPP_DEFAULT_RECIPIENT=
WHATSAPP_TEMPLATE_NAME=
WHATSAPP_TEMPLATE_LANGUAGE=
MAX_RECIPIENTS_ACTIVE=
MAX_RECIPIENTS_TOTAL=

# ---------- Relatórios ----------
REPORT_TIMEZONE=
REPORT_WEEKLY_CRON=
REPORT_MONTHLY_CRON=
```

## Arquivo `Grafica-Maxima-FrontEnd/.env`

```dotenv
VITE_API_URL=
```

## Cuidados

- O `.env` é ignorado pelo Git. Não force o envio.
- Este arquivo vai para o GitHub: mantenha só os nomes, sem valores.
