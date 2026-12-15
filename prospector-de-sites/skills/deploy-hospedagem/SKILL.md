---
name: deploy-hospedagem
description: Esta skill deve ser usada ao publicar páginas em hospedagem compartilhada por FTP — Hostinger (hPanel), HostGator (cPanel) ou qualquer host com FTP e public_html. Cria as pastas por cliente, sobe página e capa, e verifica a URL pública com HTTPS. Acione quando o usuário disser "publicar", "subir o site", "colocar no ar", "deploy", "hostinger", "hostgator", "cpanel", "ftp" ou pedir para publicar (skill deploy-hospedagem).
---

# Deploy em hospedagem compartilhada (FTP)

Publicar em `public_html/[pastaBase]/[slug]/` e garantir a URL pública `https://[dominio]/[pastaBase]/[slug]/` no ar.

Vale para **Hostinger**, **HostGator** e qualquer hospedagem compartilhada com FTP — a mecânica é a mesma; muda só o painel e onde pegar as credenciais.

## Credenciais

De `prospector-config.json`, bloco `hospedagem.ftp`: `provedor`, `usuario`, `dominio`, `servidor`, `senha`, `pastaBase` (padrão `clientes`). Config antiga com bloco `hostgator` na raiz continua valendo — leia esse como fallback.

**A senha vive SÓ nesse arquivo, na máquina do usuário — nunca é digitada no chat, nunca aparece em saída, log ou comando exibido.** Se estiver vazia, oriente: dashboard → aba Configurações → Conexão, colar a senha e salvar (ou editar o arquivo na mão, modo `600`). Nunca pelo chat.

### Onde achar cada coisa, por provedor

| | **Hostinger** (hPanel) | **HostGator** (cPanel) |
|---|---|---|
| Credenciais de FTP | Websites → Gerenciar → **Arquivos → Contas de FTP** (mostra host, usuário e porta 21) | cPanel → **Contas FTP** |
| `servidor` | o host/IP que a tela de FTP mostra (às vezes `ftp.seudominio.com`) | `ftp.seudominio.com` ou o servidor do e-mail de boas-vindas |
| `usuario` | costuma vir no formato `u123456789.algo` | o usuário do cPanel |
| Raiz do site | `public_html` | `public_html` |
| SSL grátis | Websites → Gerenciar → **Segurança → SSL** (Let's Encrypt automático) | cPanel → **SSL/TLS Status** → marcar domínio → **Run AutoSSL** |
| SFTP/SSH | planos Business+ (porta 65002) | conforme plano |

Os nomes de menu mudam de tempos em tempos: se a tela não bater com a tabela, procure por "FTP" e por "SSL" no painel e siga o que estiver ali — não invente caminho.

## Método 1 — FTP direto (padrão)

Rodando em terminal local, o FTP sai direto da máquina do usuário. É o caminho normal:

```sh
curl -sS --connect-timeout 20 -T "[arquivo local]" \
  "ftp://[servidor]/public_html/[pastaBase]/[slug]/index.html" \
  --user "[usuario]:[senha]" --ftp-create-dirs
```

Regras:

- Leia usuário e senha do config **por script** (ex.: `python3 -c "import json;..."`), montando o comando sem nunca imprimir a senha. Não escreva a senha em nenhum comando que apareça para o usuário.
- `--ftp-create-dirs` cria a árvore de pastas sozinho — não precisa criar pasta antes.
- Suba **página (`index.html`) e capa (`proposta.html`)** de cada cliente.
- Se o provedor exigir FTPS, troque para `--ssl-reqd`. Se só houver SFTP (Hostinger Business+), use `sftp://[servidor]:65002/...` com a mesma sintaxe do curl.

Falhou com timeout ou conexão recusada? Pode ser bloqueio de FTP na rede do usuário (alguns provedores de internet e VPNs corporativas bloqueiam a porta 21). Vá para o Método 2 sem insistir em repetir a tentativa.

## Método 2 — Publicador agendado local

Para quando o agente roda em sandbox sem rede de FTP, ou quando o usuário quer publicação automática em segundo plano: um publicador instalado no agendador do sistema verifica a fila a cada minuto e sobe o que houver.

1. Copie de `references/` desta skill para a pasta de trabalho, conforme o sistema (na dúvida, copie todos — cada sistema ignora os do outro):
   - **Mac**: `publicar-agora.command`, `instalar-publicador.command` (registra no launchd a cada 60s; desinstalar = `launchctl unload` do plist `com.prospector.publicador`).
   - **Windows**: `publicar-agora.ps1`, `publicar-agora.bat`, `publicador-oculto.vbs`, `instalar-publicador.bat` (cria a tarefa "ProspectorPublicador"; erro de permissão = botão direito → Executar como administrador).
2. **Uma vez na vida**: um duplo clique no instalador do sistema dele. No Mac, se o sistema bloquear por segurança, botão direito → Abrir na primeira vez.
3. **Monte a fila**: `fila-publicacao.txt` na pasta de trabalho, uma linha por arquivo:
   `caminho/local/arquivo.html|public_html/[pastaBase]/[slug]/index.html`
4. Aguarde ~90s: o publicador sobe tudo e renomeia a fila para `fila-publicada-[data].txt` (log em `publicador-log.txt`). Sem a tarefa instalada, o fallback é duplo clique no `publicar-agora.command` / `.bat`.

## Método 3 — Navegador (último recurso)

Se 1 e 2 falharem: gerenciador de arquivos do painel (hPanel → Arquivos → Gerenciador de Arquivos, ou cPanel → File Manager) pelo MCP de navegador. **O usuário faz o login dele** — nunca peça a senha no chat. Você navega, cria as pastas e faz o upload pela interface.

## Verificação (obrigatória, depois de qualquer método)

1. Abra `https://[dominio]/[pastaBase]/[slug]/` e a capa `.../proposta.html`; confirme que carregam com o conteúdo certo.
2. **HTTPS obrigatório**: tem que carregar com cadeado válido. Erro de certificado → guie o usuário pelo caminho de SSL do provedor (tabela acima); os dois oferecem SSL grátis e leva alguns minutos para propagar. **Enquanto o HTTPS não validar, a publicação não está concluída — link `http://` NUNCA vai para o cliente.**
3. Atualize o CRM: `atualizar_status(slug, 'publicado')`, grave a URL nova com `salvar_lead` e rode `regenerar_dashboard`.

## Teste de conexão (usado pela skill prospector-setup)

Publique um `teste.html` simples ("Funcionou!") em `public_html/[pastaBase]/teste/index.html` pelo Método 1. Se o FTP estiver bloqueado, deixe os scripts do Método 2 na pasta, monte a fila com o teste e peça os dois cliques — assim o usuário já aprende o fluxo no setup.

## Quando não usar esta skill

Se `hospedagem.destino` for `vercel` ou `cloudflare`, use `deploy-vercel` / `deploy-cloudflare` — são mais rápidas, dão HTTPS automático e não pedem credencial de FTP. Hospedagem compartilhada faz sentido quando o cliente já tem o plano, ou quando o site definitivo vai morar no domínio próprio dele.
