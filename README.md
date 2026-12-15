# Prospector de Sites

Prospecção semiautomática de clientes com site fraco → redesign premium → publicação → proposta por e-mail → contrato, com CRM e painel local.

**Roda em qualquer terminal.** Não depende de IDE: o núcleo é um servidor MCP em Python puro + skills em Markdown. Um instalador conecta isso a qualquer CLI de agente que estiver na máquina — Claude Code, Codex, Gemini CLI, Cursor — e a busca de leads roda até sem agente nenhum, direto no shell.

Autor original do plugin: **Helio Arreche**. Esta versão é a adaptação agnóstica de agente.

## Instalação

```sh
git clone https://github.com/ArrecheNeto/gemini-prospector.git prospector
cd prospector
./instalar.sh                    # ou: python3 instalar.py
```

Opções úteis:

```sh
./instalar.sh --dry-run                  # mostra tudo que faria, sem tocar em nada
./instalar.sh --pasta ~/Clientes         # escolhe a pasta de trabalho
./instalar.sh --agentes claude,codex     # limita a esses agentes
./instalar.sh --desinstalar              # remove o núcleo e os links de skill
```

No Windows (PowerShell ou cmd): `python instalar.py`.

O instalador:

1. copia o núcleo para `~/.prospector/prospector-de-sites/`;
2. monta um venv com `mcp>=1.9,<2` (o servidor usa `mcp.server.fastmcp`, que sumiu no 2.0);
3. prepara a pasta de trabalho — `prospector.db`, `dashboard.html`, `prospector-config.json` (modo `600`), iniciador do painel;
4. instala as skills: link simbólico em `~/.claude/skills/` para o Claude Code, e um **`AGENTS.md`** na pasta de trabalho — a convenção que praticamente todo agente de terminal lê;
5. registra os MCP (`prospector-crm` e `playwright`) no formato de cada CLI detectado, com backup `.bak` de qualquer config que já existia.

Depois, preencha `prospector-config.json` (assinatura, cidade, `maps.apiKey`, hospedagem) e reinicie o CLI do agente.

## Onde cada agente é atendido

| Agente | MCP | Skills |
|---|---|---|
| Claude Code | `claude mcp add --scope user` | `~/.claude/skills/` (link simbólico) |
| Codex CLI | `~/.codex/config.toml` → `[mcp_servers.*]` | `AGENTS.md` |
| Gemini CLI | `~/.gemini/settings.json` → `mcpServers` | `AGENTS.md` + `GEMINI.md` |
| Cursor | `~/.cursor/mcp.json` | `AGENTS.md` |
| Qualquer outro | `.mcp.json` na pasta de trabalho | `AGENTS.md` |
| Nenhum | — | modo terminal, abaixo |

## Modo terminal (sem agente)

A busca e a qualificação rodam sozinhas — só biblioteca padrão do Python, funciona até no Python 3.9 do sistema:

```sh
python3 ~/.prospector/prospector-de-sites/prospector-mcp.py \
    --pasta ~/Desktop/Clientes \
    --buscar "nutricionistas em São Paulo" --salvar
```

Flags: `--nota-minima`, `--avaliacoes-minimas`, `--limite`, `--json`, `--cidade`, `--teste`.

O painel também é independente: `sh ~/Desktop/Clientes/iniciar-dashboard.sh` → `http://localhost:8765`.

O que **não** roda sem agente: redesign das páginas, copy da proposta e geração de contrato — essas etapas dependem do modelo.

## Busca no Maps: API com fallback

`buscar_negocios` chama a **Places API (New)** do Google e já aplica os filtros de qualificação (nota ≥ 4.7, ≥ 40 avaliações, site próprio que não seja rede social ou diretório), descartando também quem já está no CRM.

- **Com chave** (`maps.apiKey` no config ou `PROSPECTOR_MAPS_KEY` no ambiente): rápido, oficial, sem captcha. A Places API tem cota grátis mensal.
- **Sem chave**: a ferramenta devolve `erro: sem_chave_maps` com a instrução de fallback, e a skill manda o agente raspar o Google Maps pelo MCP de navegador. Funciona, só é mais lento.

## Prospecção fora do Brasil

`buscar_negocios(nicho, cidade, pais="US")` — ou `--pais US` no terminal. Sem informar, vale `prospeccao.pais` do config (padrão `BR`); idioma, região e a preposição da consulta se ajustam sozinhos.

O contrato tem duas versões: `contrato-template.html` (Brasil — CPF/CNPJ, foro de comarca) e `contract-template-en.html` (EUA/Reino Unido/Europa — propriedade intelectual, contratante independente, limitação de responsabilidade, e cláusula de GDPR opcional). A skill escolhe pelo país do lead. WhatsApp e o formato `55+DDD` só valem no Brasil — fora dele, e-mail é o canal.

## Ferramentas do MCP `prospector-crm`

`buscar_negocios`, `listar_leads`, `obter_lead`, `salvar_lead`, `atualizar_status`, `registrar_fechamento`, `followups_pendentes`, `registrar_followup`, `resumo_financeiro`, `regenerar_dashboard`.

Autoteste: `python3 prospector-mcp.py --teste`.

## As skills

| Skill | Acione dizendo |
|---|---|
| `prospector-setup` | "configurar prospector", "meus dados" |
| `prospeccao-maps` | "prospecta nutricionistas em São Paulo" |
| `redesign-premium` | "redesenha os 5 melhores" |
| `proposta-gmail` | "manda a proposta" |
| `deploy-hospedagem` / `deploy-vercel` / `deploy-cloudflare` | "publica" (Hostinger/HostGator por FTP, ou Vercel/Cloudflare) |
| `dashboard-leads` | "abre o painel" |
| `contrato-servico` | "gera o contrato" (português para o Brasil, inglês para EUA/Europa) |

## Estrutura

```
prospector/
├── instalar.py / instalar.sh     instalador agnóstico de agente
└── prospector-de-sites/
    ├── prospector-mcp.py         CRM + busca no Places (MCP stdio e CLI)
    ├── skills/                   9 skills em Markdown
    ├── dashboard/                painel local (Python stdlib + HTML)
    ├── plugin.json               \ só para quem ainda usa o Antigravity
    └── mcp_config.json           /
```

`plugin.json` e `mcp_config.json` ficaram no lugar por compatibilidade com o Antigravity — quem não usa a IDE pode ignorar os dois.

## Segurança

- Senha de cPanel/hospedagem vive só no `prospector-config.json` local (modo `600`). Nunca pelo chat.
- A chave da Places API mora no mesmo arquivo (ou no ambiente) — não comite nenhum dos dois.
- Envio de proposta é 1 a 1, a partir da conta Gmail do próprio usuário. Nada de disparo em massa.

## Painel na nuvem (Vercel)

`prospector-de-sites/dashboard-vercel/` é o mesmo painel publicado na Vercel: página estática, API em `api/` e dados no **Supabase (projeto CENTRAL, schema `crm`)**: tabelas `crm.leads`, `crm.config` e `crm.leads_historico` (cada edição ou exclusão guarda a versão anterior). A Vercel conecta com o usuário `crm_app`, que só enxerga o schema `crm` (variável `CRM_DB_URL`, pooler na porta 6543). Tudo fica atrás de uma tela de login própria (`/login`), com usuário e senha nas variáveis `CRM_USUARIO` e `CRM_SENHA` e sessão em cookie HttpOnly assinado de 30 dias. Trocar a senha derruba todas as sessões. A senha da hospedagem nunca é gravada na nuvem.

```sh
cd prospector-de-sites/dashboard-vercel
vercel link
vercel env add CRM_DB_URL production --sensitive
vercel env add CRM_USUARIO production
vercel env add CRM_SENHA production --sensitive
vercel deploy --prod
```

Automação (MCP, n8n): defina `CRM_TOKEN` e mande `Authorization: Bearer <token>`; `POST /api/leads` cria ou substitui um lead pelo `slug`.

O banco da nuvem é separado do `prospector.db` local: as skills continuam gravando no local.
