---
name: deploy-cloudflare
description: Esta skill deve ser usada ao publicar as demos das páginas dos clientes na Cloudflare Pages — deploy por CLI, HTTPS automático e URL pública para mandar na proposta. Acione quando o usuário disser "publica a demo", "sobe na cloudflare", "manda a demo", "deploy da demo" ou pedir para publicar uma página de prospecção (skill deploy-cloudflare).
---

# Deploy das demos na Cloudflare Pages

Publicar as páginas redesenhadas numa URL pública para mandar na proposta, de graça e sem problema de licença.

**Divisão de responsabilidade** — respeite os dois estágios:

| Estágio | Quando | Onde | Skill |
|---|---|---|---|
| **A — Demo** | lead prospectado, ainda não pagou | Cloudflare Pages | esta |
| **B — Definitivo** | cliente fechou e pagou | hospedagem do cliente (Hostinger/HostGator), domínio próprio | `deploy-hospedagem` |

Quando o cliente aprovar, **não** promova a demo a site definitivo aqui: passe para a `deploy-hospedagem`.

## Por que Cloudflare e não Vercel

O plano Hobby da Vercel proíbe uso comercial, e a definição deles alcança a demo: *"any Deployment used for the purpose of financial gain of anyone involved in any part of the production, including a paid employee or consultant writing the code"*, com "advertising the sale of a product or service" na lista de exemplos. O plano grátis da Cloudflare não tem essa restrição.

Única cláusula comercial relevante no plano grátis da Cloudflare: **não processar dados de cartão** na propriedade. As demos mandam para o WhatsApp e não cobram nada — dentro da regra. Se algum dia uma página passar a receber pagamento, ela sai da Cloudflare grátis.

Limites do grátis: 500 deploys/mês, 100 projetos, 20.000 arquivos por site, 25 MiB por arquivo, 100 domínios próprios.

## Configuração

Bloco `cloudflare` do `prospector-config.json`:

- `projetoDemos` — nome do projeto Pages (padrão `prospector-demos`)
- `pastaDemos` — pasta local de staging (padrão `cf-demos`, dentro da pasta conectada)
- `urlDemos` — **domínio real**, confirmado no primeiro deploy (ver A4). É o que vai nas propostas.

Sem token no config: a CLI usa o login da máquina. Se `wrangler whoami` não responder, peça ao usuário rodar `wrangler login` no terminal dele (abre o navegador para autorizar) — **nunca peça credencial pelo chat**.

## Pré-requisitos

```bash
wrangler whoami     # se falhar, pedir `wrangler login` ao usuário
```

Se a CLI não existir: `npm i -g wrangler`.

---

## Estágio A — Demo para a proposta

### A1. Montar a pasta de staging

O `redesign-premium` gera `sites/[slug]/[slug].html`. O Pages serve diretório por `index.html`, então **renomeie na cópia**:

```bash
mkdir -p [pastaDemos]/[slug]
cp sites/[slug]/[slug].html   [pastaDemos]/[slug]/index.html
cp sites/[slug]/proposta.html [pastaDemos]/[slug]/proposta.html   # se existir a capa
```

**Nunca copie** `[slug]-editor.html`, `comparar.html` nem qualquer arquivo de credencial para dentro de `[pastaDemos]`. O editor exposto publicamente deixa qualquer um alterar a demo.

> Regra geral: a pasta de staging é **só** HTML público. Nada de `.env`, config ou token lá dentro — nem confiando em regra de ignore. O que não entra na pasta não vaza.

### A2. ⚠️ O deploy substitui o site inteiro

Cada deploy publica **exatamente** o conteúdo da pasta de staging. Se você subir só o slug novo, **as demos anteriores viram 404** — inclusive links de proposta já enviados.

Confirmado na prática **neste projeto Pages**: com dois slugs na pasta, ambos respondem 200; removendo um e republicando, ele vira 404.

⚠️ **O cache de borda esconde isso.** No teste, a URL removida continuou devolvendo **200 do cache** por vários minutos depois de já não existir no deploy. Só com cache-buster (`?cb=123`) apareceu o 404 real. Ou seja: conferir sem cache-buster dá falso positivo — você vê 200 e acha que está tudo certo, enquanto o lead recebe 404.

Portanto: **`[pastaDemos]/` deve conter SEMPRE todos os slugs já publicados.** Nunca limpe essa pasta. Antes de cada deploy:

```bash
ls [pastaDemos]/
```

Se algum slug sumiu, restaure de `sites/` antes de publicar.

### A3. Criar o projeto (só na primeira vez)

```bash
wrangler pages project create [projetoDemos] --production-branch main
```

Se o nome já estiver em uso, a CLI recusa — escolha outro (ex.: `prospector-demos-[seunome]`) e **grave o nome escolhido** em `cloudflare.projetoDemos`.

### A4. Publicar e confirmar a URL real

```bash
wrangler pages deploy [pastaDemos] --project-name [projetoDemos] --branch main
```

A saída traz a URL. **Não presuma o domínio** — leia o que a CLI devolveu. Na Vercel, um nome já tomado gerou silenciosamente `prospector-demos-indol.vercel.app` em vez de `prospector-demos.vercel.app`, e todo link de proposta teria dado 404. Confirme o valor, grave em `cloudflare.urlDemos` e use `https://[urlDemos]/[slug]/` daí em diante.

⚠️ **A URL que o wrangler imprime em "Deployment complete" é a de preview com hash (`<hash>.[projeto].pages.dev`) e NÃO serve para mandar a ninguém.** Testado: ela falha no handshake TLS (`sslv3 alert handshake failure`), porque o certificado wildcard `*.pages.dev` não cobre subdomínio de dois níveis. O lead veria erro de certificado — pior que 404, parece golpe.

A URL boa é a de produção, `https://[projeto].pages.dev/`, que o `wrangler pages project create` informa. É essa que vai em `urlDemos` e nas propostas.

---

## Verificação (obrigatória)

1. Abra `https://[urlDemos]/[slug]/` pelo MCP de navegador e confirme que carrega **o conteúdo certo** — status 200 não basta, veja a página.
1b. **Sempre com cache-buster ao conferir por `curl`** (`?cb=<aleatório>`), senão o cache da Cloudflare devolve 200 de página que já saiu do ar. Confira assim TODOS os slugs anteriores após cada deploy, não só o novo.
2. Confirme HTTPS com cadeado válido (automático no Pages).
3. Cheque que nenhum arquivo interno subiu:
   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" https://[urlDemos]/.env.local
   ```
   Tem que dar 404. Se der 200, tire do ar e troque a credencial exposta antes de qualquer outra coisa.
4. Teste a responsividade em 375px e 1280px (regra 6 do `redesign-premium`).
5. Atualize `leads.md` e o dashboard com status `publicado` e a URL — via MCP do CRM (`atualizar_status` + `regenerar_dashboard`).

## Cuidados

- **Demo não é entrega final.** Cliente que pagou vai para a hospedagem dele, com domínio próprio, pela `deploy-hospedagem`.
- **Rollback:** o painel do Pages guarda os deploys anteriores e permite voltar. Nunca conserte apagando o projeto.
- Depois que o site definitivo do cliente estiver no ar na hospedagem dele, o slug pode sair da pasta de staging no próximo deploy — mas só depois de confirmar que o definitivo está funcionando.
- Nunca exponha token da Cloudflare em log, comando exibido ou arquivo versionado.
