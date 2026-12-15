# Prospector de Sites — registro da instalação

Instalado em **2026-08-20** (Antigravity) e **adaptado em 2026-08-21** para rodar em qualquer terminal, em macOS (Darwin 25.5.0).

- Repositório de origem: `https://github.com/ArrecheNeto/gemini-prospector`
- Commit base: `ee914da` (2026-07-27)
- Autor do plugin original: Helio Arreche

---

## 1. O que mudou na adaptação

O plugin era do Antigravity: dependia do `~/.gemini/config/plugins/`, do plugin bundled **Google Maps Platform** para a busca de Places e dos conectores Google da IDE. Agora nada disso é obrigatório.

| Antes (Antigravity) | Agora (qualquer terminal) |
|---|---|
| Busca no Maps via plugin bundled da IDE | Ferramenta `buscar_negocios` no próprio MCP, chamando a Places API (New) direto |
| Sem chave = sem busca oficial | Sem chave = fallback automático para o navegador, com instrução no retorno |
| Instalação manual em `~/.gemini/config/plugins/` | `./instalar.sh` — detecta o CLI e configura sozinho |
| Skills só carregavam no Antigravity | Link nativo no Claude Code + `AGENTS.md` para todo o resto |
| Tudo dependia da IDE | Busca, CRM e painel também rodam sem agente nenhum |

Arquivos adicionados/alterados nesta adaptação:

- `instalar.py` + `instalar.sh` — instalador agnóstico (stdlib, `--dry-run`, `--desinstalar`).
- `prospector-mcp.py` — nova ferramenta `buscar_negocios` (Places API New, via `urllib`, sem dependência nova) e novo modo terminal `--buscar / --salvar / --json`.
- `skills/prospeccao-maps`, `prospector-setup`, `proposta-gmail`, `dashboard-leads` — reescritas sem menção a Antigravity, com o caminho de fallback explícito.
- `dashboard/iniciar-dashboard.sh` — iniciador POSIX, ao lado do `.command` e do `.bat`.
- `plugin.json` e `mcp_config.json` — mantidos, só para quem ainda abrir no Antigravity.

## 2. Onde ficou cada coisa

| O quê | Caminho |
|---|---|
| Repositório de trabalho | `~/Desktop/claude_code/prospector` |
| Núcleo instalado | `~/.prospector/prospector-de-sites/` |
| Venv do MCP (`mcp>=1.9,<2`, Python 3.12) | `~/.prospector/.venv/` |
| Pasta de trabalho (CRM + sites) | `~/Desktop/Clientes` |
| Banco de leads | `~/Desktop/Clientes/prospector.db` |
| Painel | `~/Desktop/Clientes/dashboard.html` |
| Config pessoal (modo `600`) | `~/Desktop/Clientes/prospector-config.json` |
| Índice universal de skills | `~/Desktop/Clientes/AGENTS.md` |
| Instalação antiga do Antigravity | `~/.gemini/config/plugins/prospector-de-sites/` — **não foi removida** |

## 3. Como os agentes foram conectados

Comando usado: `./instalar.sh --pasta ~/Desktop/Clientes --agentes claude,codex`

| Agente | O que foi feito | Verificado |
|---|---|---|
| **Claude Code** | `claude mcp add --scope user` para `prospector-crm` e `playwright`; 9 skills linkadas em `~/.claude/skills/` | `claude mcp list` → ambos **✔ Connected**; as 9 skills aparecem na lista da sessão |
| **Codex CLI** | Blocos `[mcp_servers.prospector-crm]` e `[mcp_servers.playwright]` anexados ao `~/.codex/config.toml` (backup em `.bak`) | TOML conferido |
| **Projeto (qualquer agente)** | `.mcp.json` na pasta de trabalho | JSON válido |

Gemini CLI e Cursor não estão instalados nesta máquina. Para conectar depois: `./instalar.sh --agentes gemini,cursor`.

## 4. Verificações feitas

| Teste | Resultado |
|---|---|
| Autoteste do CRM (`--teste`) | OK — salvar, listar, status, follow-ups, fechar, financeiro, status inválido |
| Handshake MCP stdio | OK — **10 ferramentas** (as 9 antigas + `buscar_negocios`) |
| `buscar_negocios` sem chave | OK — devolve `sem_chave_maps` com a instrução de fallback, sem quebrar |
| Modo terminal `--buscar` no Python 3.9 do sistema | OK — não precisa do venv |
| `claude mcp list` | `prospector-crm` e `playwright` conectados |
| Skills no Claude Code | 9 links resolvendo para `~/.prospector/...` |
| `instalar.py --dry-run` | Lista todas as ações sem tocar em disco |

## 5. Pendências (dependem de você)

1. **Chave da Places API** — pegue no Google Cloud Console (habilite *Places API (New)*, tem cota grátis mensal) e ponha em `maps.apiKey` no `prospector-config.json`, ou exporte `PROSPECTOR_MAPS_KEY`. Sem ela a prospecção funciona, mas cai no modo navegador.
2. **Preencher `~/Desktop/Clientes/prospector-config.json`**: `assinatura.nome`, `assinatura.apresentacao`, `assinatura.whatsapp` (`55DDDNUMERO`), `prospeccao.cidade`, e os dados da hospedagem. **A senha do cPanel só neste arquivo, nunca pelo chat.**
3. **Reiniciar o CLI** do agente para ele carregar o MCP novo (o Claude Code já está conectado nesta sessão).
4. **Antigravity** — se não for mais usar, dá para apagar `~/.gemini/config/plugins/prospector-de-sites/` e a entrada duplicada em `~/.gemini/config/mcp_config.json` (backup original em `.bak`). Ficou intacto por enquanto.

## 6. Ciclo de uso

Abra `~/Desktop/Clientes` no agente e converse em linguagem natural:

1. `"configurar o prospector"` → `prospector-setup`
2. `"prospecta nutricionistas em São Paulo"` → `prospeccao-maps` (usa `buscar_negocios`)
3. `"redesenha os 5 melhores"` → `redesign-premium`
4. `"publica"` → `deploy-hostgator` / `deploy-vercel` / `deploy-cloudflare`
5. `"manda a proposta"` → `proposta-gmail`
6. `"gera o contrato"` → `contrato-servico`; o `dashboard.html` administra tudo.

Sem agente, no terminal puro:

```sh
python3 ~/.prospector/prospector-de-sites/prospector-mcp.py \
    --pasta ~/Desktop/Clientes --buscar "nutricionistas em São Paulo" --salvar
sh ~/Desktop/Clientes/iniciar-dashboard.sh     # http://localhost:8765
```
