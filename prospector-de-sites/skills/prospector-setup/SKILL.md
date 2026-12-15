---
name: prospector-setup
description: Configuração inicial do Prospector de Sites — coleta assinatura, nichos, cidade e a conexão de hospedagem, e instala o painel local. Use quando o usuário disser "configurar prospector", "setup", "começar", "meus dados", ou na primeira vez que rodar qualquer skill do prospector sem um prospector-config.json.
---

# Prospector — configuração inicial

Rode UMA vez. Salva tudo em `prospector-config.json` na pasta de trabalho do projeto.

## 1. Verificar config

Procure `prospector-config.json` na pasta do projeto. Se existir, mostre um resumo (SEM a senha) e pergunte o que atualizar. Se não existir, colete os dados abaixo.

## 2. Dados do usuário (pergunte em blocos curtos)

- **Assinatura da proposta**: nome completo, como se apresenta (ex.: "Designer de páginas de alta conversão") e WhatsApp `55DDDNUMERO`.
- **Nichos padrão**: sugira nutricionistas, psicólogos, advogados, psiquiatras — deixe editar.
- **Cidade/região padrão** e **país** (`pais`, código ISO de 2 letras — padrão `BR`). Fora do Brasil, avise que WhatsApp, idioma da proposta e o template de contrato precisam de ajuste (ver a skill `prospeccao-maps`).
- **Leads por busca**: padrão 10.
- **Modo de envio da proposta**: padrão "rascunho no Gmail para revisão".

## 3. Hospedagem

Pergunte onde as páginas vão morar e grave em `hospedagem.destino`:

- **`vercel`** ou **`cloudflare`** — mais rápido, HTTPS automático, sem credencial nenhuma. Melhor padrão para a demo que vai na proposta.
- **`hostinger`** ou **`hostgator`** — hospedagem compartilhada por FTP. Faz sentido quando o usuário já tem o plano, ou para o site definitivo no domínio próprio do cliente.

Se escolher FTP, colete em `hospedagem.ftp`: `provedor`, `dominio`, `servidor` (host de FTP), `usuario` e `pastaBase` (padrão `clientes`). Onde achar isso: **Hostinger** → hPanel → Websites → Gerenciar → Arquivos → Contas de FTP; **HostGator** → cPanel → Contas FTP.

**Não colete a senha pelo chat.** Oriente a preencher `hospedagem.ftp.senha` direto no `prospector-config.json` (modo `600`) ou na aba Configurações do painel. A senha vive só no arquivo local.

## 4. Salvar

`prospector-config.json` na pasta do projeto:

```json
{
  "assinatura": { "nome": "", "apresentacao": "", "whatsapp": "" },
  "prospeccao": { "nichos": ["nutricionistas","psicologos","advogados","psiquiatras"], "cidade": "", "pais": "BR", "leadsPorBusca": 10 },
  "envio": { "modo": "rascunho" },
  "maps": { "apiKey": "" },
  "hospedagem": {
    "destino": "",
    "ftp": { "provedor": "", "usuario": "", "dominio": "", "servidor": "", "senha": "", "pastaBase": "clientes" }
  }
}
```

## 5. Painel local

O `instalar.py` já deixa o painel pronto na pasta de trabalho. Se faltar, siga a skill `dashboard-leads` para copiar `dashboard-server.py` + o iniciador e criar `prospector.db` e `dashboard.html`. Como abrir: `sh iniciar-dashboard.sh` em qualquer terminal, ou duplo clique no `iniciar-dashboard.command` (Mac) / `.bat` (Windows) — http://localhost:8765. Só precisa de Python no PATH.

## 6. Pré-requisitos (avise o usuário)

O Prospector não depende de IDE nenhuma — roda em qualquer agente de terminal (Claude Code, Codex, Gemini CLI, Cursor) e boa parte funciona sem agente algum. O `instalar.py` registra os MCP em cada CLI que achar na máquina.

1. **MCP do Prospector CRM** (`prospector-mcp.py`) — o coração: busca de negócios, leads, status, follow-ups, financeiro e painel. Registrado pelo instalador; confira se as ferramentas `buscar_negocios` e `listar_leads` aparecem. Se não aparecerem, reinicie o CLI do agente.
2. **Chave da Places API** (recomendada) — deixa a busca oficial e rápida. Pegue em console.cloud.google.com (Places API New, tem cota grátis mensal) e ponha em `maps.apiKey` no `prospector-config.json`, ou exporte `PROSPECTOR_MAPS_KEY`. Sem chave, a prospecção cai sozinha para o modo navegador — funciona, só é mais lento e sujeito a captcha.
3. **MCP de navegador (Playwright)** — abre o site dos leads para avaliar a qualidade e achar o e-mail. Registrado pelo instalador (`npx -y @playwright/mcp@latest`); precisa de Node no PATH. Se o agente já tiver um navegador próprio (Claude in Chrome, Chrome DevTools MCP), pode usar esse no lugar.
4. (Opcional) **Gmail** — para criar o rascunho da proposta, se o agente tiver conector/MCP de Gmail. Sem ele, a skill `proposta-gmail` monta um link de compose do Gmail, que funciona em qualquer navegador.

## 7. Encerrar

Confirme o que foi salvo e explique o ciclo: **prospectar** (skill prospeccao-maps) → **redesenhar** (redesign-premium) → **publicar** (deploy-hospedagem, deploy-vercel ou deploy-cloudflare, conforme `hospedagem.destino`) → **proposta** (proposta-gmail) → **contrato** (contrato-servico), com o `dashboard.html` como painel de tudo.
