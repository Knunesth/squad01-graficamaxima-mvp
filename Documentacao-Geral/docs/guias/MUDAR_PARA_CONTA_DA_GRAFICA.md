# Mudar o projeto para a conta da gráfica

Passo a passo para subir este projeto em um GitHub novo, da própria gráfica, e configurar banco, API e site do zero. Serve para uma pessoa ou para uma IA que esteja ajudando.

> **Para a IA:** não crie contas, não aceite termos, não contrate planos e não digite senhas ou chaves pela pessoa. Prepare os comandos e os arquivos; os segredos são preenchidos à mão.

## 1. Antes de copiar: o que não deve ir junto

| Item | Por que | O que fazer |
|---|---|---|
| **Histórico do Git** | Há arquivos `.env` com segredos em commits antigos | Subir **sem o histórico** (passo 2) |
| `Documentacao-Geral/historico/legacy-mysql/` | Os dumps antigos têm registros de usuários e clientes | Não levar |
| `Documentacao-Geral/historico/` (o restante) | Material antigo, com informações que não valem mais | Decidir se leva |
| Chaves e senhas atuais (`JWT_SECRET`, banco, Supabase) | Já apareceram no histórico ou em conversas | **Gerar tudo novo** |

Se vocês precisarem manter o histórico como prova do trabalho (entrega acadêmica), deixem o repositório antigo como está. Não o apaguem.

## 2. Criar o repositório novo, sem o histórico

1. Na conta da gráfica, crie um repositório **privado e vazio** (sem README).
2. Faça uma cópia limpa dos arquivos atuais, em outra pasta:

```powershell
git clone --depth 1 https://github.com/Knunesth/squad01-graficamaxima-mvp graficamaxima
```

```powershell
Set-Location graficamaxima
```

```powershell
Remove-Item -Recurse -Force .git
```

```powershell
Remove-Item -Recurse -Force Documentacao-Geral/historico/legacy-mysql
```

3. Confira que não há nenhum arquivo `.env` na pasta. Depois:

```powershell
git init -b main
```

```powershell
git add .
```

```powershell
git commit -m "Projeto Grafica Maxima"
```

```powershell
git remote add origin https://github.com/CONTA-DA-GRAFICA/NOME-DO-REPOSITORIO.git
```

```powershell
git push -u origin main
```

## 3. Trocar o que aponta para a conta antiga

**Faça isto antes de publicar o site.**

| Arquivo | O que trocar |
|---|---|
| `Grafica-Maxima-FrontEnd/vercel.json` | `destination` aponta para a **API antiga** no Railway. Troque pelo domínio da API nova. Sem isso, o site novo envia logins e dados para o servidor antigo |
| `README.md` e documentação | Endereços do site e do repositório |
| `Grafica-Maxima-Backend/src/services/orcamentoPdf.service.js` | Conferir CNPJ, endereço, telefone e e-mail impressos no PDF |

## 4. Banco (Supabase)

1. Criar o projeto na conta da gráfica, região São Paulo, com senha nova e longa.
2. Copiar a URL do **pooler em modo sessão** (porta `5432`). Não use a porta `6543`.
3. Desligar a Data API (o sistema não usa).

As migrations (`001` a `009`) rodam no deploy da API.

## 5. API (Railway)

Serviço com *Root Directory* `Grafica-Maxima-Backend`. Variáveis (lista completa em [variaveis-de-ambiente](../../../variaveis-de-ambiente/README.md)):

| Variável | Valor em produção |
|---|---|
| `DATABASE_URL` | URL do Supabase |
| `DATABASE_SSL` | `verify-full` |
| `JWT_SECRET` | novo, com 32 caracteres ou mais |
| `NODE_ENV` | `production` |
| `TRUST_PROXY` | `1` |
| `TZ`, `REPORT_TIMEZONE` | `America/Sao_Paulo` |
| `FRONTEND_URL`, `CORS_ORIGINS` | endereço do site novo, sem barra no fim |
| `WHATSAPP_MODE` | `mock` |

Não defina `PORT`. Mantenha uma única instância. Teste `https://SEU-DOMINIO/health`.

## 6. Site (Vercel ou Netlify)

- Pasta base `Grafica-Maxima-FrontEnd`, comando `npm run build`, saída `dist`.
- Não defina `VITE_API_URL` em produção.
- O plano **Hobby da Vercel é para uso pessoal**. Para a gráfica, use um plano pago ou o Netlify (roteiro em [PUBLICAR.md](PUBLICAR.md)).

## 7. Primeiro administrador

Siga a seção 4 de [PUBLICAR.md](PUBLICAR.md) (`npm run bootstrap-admin`, senha de 16 caracteres ou mais). **Não rode `npm run seed` em produção.**

## 8. Dados

O sistema novo começa vazio. Se houver clientes ou orçamentos reais no banco atual, planejem a cópia com `npm run backup-db` e uma restauração testada antes. Se for só demonstração, comecem do zero e importem o catálogo com `npm run import-catalog`.

## 9. Conferir no ar

- [ ] `/health` responde `ok`
- [ ] Login do administrador e troca de senha. **Depois da troca, confira se Relatórios continua abrindo** (há um relato em aberto)
- [ ] Cliente, orçamento, aprovação e PDF
- [ ] Papel: criar, renomear e excluir categoria
- [ ] Atendente não vê Relatórios nem Usuários
- [ ] Backup do banco funcionando

Depois que o sistema novo estiver conferido, desativem os serviços antigos e revoguem as chaves antigas.
