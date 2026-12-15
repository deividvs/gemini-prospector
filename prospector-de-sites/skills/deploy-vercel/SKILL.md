---
name: deploy-vercel
description: Esta skill deve ser usada ao publicar as páginas dos clientes na Vercel — demo pública para a proposta e site definitivo com domínio próprio quando o cliente fecha. Acione quando o usuário disser "publica na vercel", "sobe na vercel", "deploy na vercel", "manda a demo" ou citar Vercel ao pedir publicação (skill deploy-vercel).
---

# Deploy na Vercel

Alternativa à skill `deploy-hospedagem` (Hostinger/HostGator por FTP) — as duas coexistem. Se `hospedagem.destino` estiver definido no config, siga ele; se o usuário disser só "publicar" sem dizer onde, **pergunte** antes de agir.

Modelo **híbrido**, em dois estágios. O estágio muda conforme o lead já pagou ou não:

| Estágio | Quando | Onde | URL |
|---|---|---|---|
| **A — Demo** | lead prospectado, ainda não pagou | 1 projeto compartilhado | `https://[urlDemos]/[slug]/` |
| **B — Definitivo** | cliente fechou | 1 projeto por cliente | domínio próprio do cliente |

Nunca pule direto para o B. A demo é o que vai na proposta.

## Configuração

Bloco `vercel` do `prospector-config.json`:

- `projetoDemos` — nome do projeto compartilhado das demos (padrão `prospector-demos`)
- `team` — slug do time na Vercel
- `pastaDemos` — pasta local de staging (padrão `vercel-demos`, dentro da pasta conectada)
- `urlDemos` — **domínio real** do projeto de demos, descoberto no primeiro deploy (ver A5). É esse valor que vai nas propostas.

Não há senha nem token aqui: a CLI usa o login já feito na máquina. Se `vercel whoami` falhar, peça ao usuário rodar `vercel login` no terminal dele — **nunca peça credencial pelo chat**.

## Pré-requisitos (checar uma vez, silenciosamente)

```bash
vercel whoami            # tem que responder o usuário; se falhar, pedir `vercel login`
```

Se a CLI não existir: `npm i -g vercel`.

---

## Estágio A — Demo para a proposta

### A1. Montar a pasta de staging

O `redesign-premium` gera `sites/[slug]/[slug].html`. A Vercel serve diretório por `index.html`, então **renomeie na cópia**:

```bash
mkdir -p [pastaDemos]/[slug]
cp sites/[slug]/[slug].html   [pastaDemos]/[slug]/index.html
cp sites/[slug]/proposta.html [pastaDemos]/[slug]/proposta.html   # se existir a capa
```

**Não publique** `[slug]-editor.html` nem `comparar.html` — são ferramentas internas. O editor exposto publicamente deixa qualquer um alterar a página de demonstração.

### A1b. `.vercelignore` — obrigatório, antes do primeiro deploy

O `vercel link` cria um **`.env.local` com um token OIDC real** na raiz da pasta. Sem proteção, esse arquivo é enviado junto e fica acessível na URL pública. Crie uma vez, na raiz de `[pastaDemos]`:

```
.env*
.vercel
*-editor.html
comparar.html
*.md
```

Depois do primeiro deploy, **confirme** que `https://[urlDemos]/.env.local` responde 404. Se responder 200, tire o site do ar e revogue o token antes de qualquer outra coisa.

### A2. ⚠️ Regra que mais quebra: o deploy substitui o site inteiro

Cada deploy do projeto de demos **substitui todo o conteúdo** pelo que estiver na pasta de staging. Se você subir só o slug novo, **todas as demos anteriores viram 404** — inclusive links de proposta já enviados a leads.

Isso foi **verificado na prática** neste projeto: com dois slugs na pasta, ambos respondem 200; removendo um e republicando, ele passa a 404 imediatamente — enquanto o outro segue no ar.

Portanto: **`[pastaDemos]/` deve conter SEMPRE todos os slugs já publicados.** Nunca limpe essa pasta. Antes de cada deploy, confira que os slugs antigos continuam lá:

```bash
ls [pastaDemos]/
```

Se algum sumiu, restaure de `sites/` antes de publicar.

### A3. Vincular o projeto (só na primeira vez)

```bash
vercel link --yes --project [projetoDemos] --team [team] --cwd [pastaDemos]
```

Isso cria `[pastaDemos]/.vercel/project.json`. Se o projeto ainda não existe na conta, o `--yes` o cria com as defaults. Nas vezes seguintes, pule este passo.

### A4. Publicar

```bash
vercel deploy --prod --yes --cwd [pastaDemos]
```

Sem build, sem framework — é HTML estático. A CLI devolve uma URL **com hash**, diferente a cada deploy (`prospector-demos-qcwt8ibs5-....vercel.app`) — essa NÃO é a URL da proposta.

### A5. Descobrir a URL estável (só na primeira vez)

**Não presuma `[projetoDemos].vercel.app`.** Se o nome já pertencer a outra conta, a Vercel gera um domínio com sufixo aleatório — no caso deste projeto, `prospector-demos-indol.vercel.app`. Descubra o valor real:

```bash
vercel project inspect [projetoDemos] --cwd [pastaDemos]
```

ou leia o campo `domains` do projeto pela API. Pegue o domínio **sem hash de deploy** (o mais curto) e **grave em `vercel.urlDemos`** no `prospector-config.json`. A partir daí, toda proposta usa `https://[urlDemos]/[slug]/`.

---

## Estágio B — Cliente fechou: projeto próprio + domínio

Só depois do pagamento confirmado (status `fechado` no CRM).

### B1. Projeto dedicado

```bash
vercel link --yes --project cliente-[slug] --team [team] --cwd sites/[slug]
cp sites/[slug]/[slug].html sites/[slug]/index.html
vercel deploy --prod --yes --cwd sites/[slug]
```

### B2. Domínio do cliente

```bash
vercel domains add [dominio-do-cliente] cliente-[slug]
```

A CLI devolve os registros DNS a configurar. O domínio normalmente é **do cliente** — ele (ou você, com acesso concedido) aponta o DNS no registrador. Entregue os registros exatos ao usuário; não invente valores. O HTTPS é emitido sozinho assim que o DNS propaga.

---

## Verificação (obrigatória, nos dois estágios)

1. Abra a URL publicada pelo MCP de navegador e confirme que carrega **o conteúdo certo** — não basta status 200, veja a página.
2. Confirme HTTPS com cadeado válido. Na Vercel é automático; se falhar no estágio B, é DNS ainda propagando — aguarde e reteste, não refaça o deploy.
3. Teste a responsividade em pelo menos 375px e 1280px (regra 6 do `redesign-premium`).
4. Atualize `leads.md` e o dashboard com status `publicado` e a URL — via MCP do CRM (`atualizar_status` + `regenerar_dashboard`).

## Cuidados

- **Plano Hobby é não-comercial.** Site de cliente que paga exige plano Pro. Se o usuário ainda está no Hobby, avise uma vez e siga — a decisão é dele.
- **Rollback:** deploy ruim se desfaz em `vercel rollback` ou promovendo um deploy anterior no painel. Nunca conserte apagando o projeto.
- **Preview URLs:** todo deploy sem `--prod` gera URL temporária própria — útil para conferir antes de mandar ao lead, sem tocar na URL que já está na proposta.
- Nunca exponha token da Vercel em log, comando exibido ou arquivo versionado.
