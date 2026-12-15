---
name: prospeccao-maps
description: Esta skill deve ser usada ao prospectar clientes no Google Maps — buscar negócios bem avaliados com sites ruins, qualificar leads, avaliar qualidade de sites de terceiros e montar a planilha de leads. Acione quando o usuário disser "prospectar", "buscar clientes", "achar leads", "clientes com site ruim" ou pedir para prospectar (skill prospeccao-maps).
---

# Prospecção no Google Maps

Encontrar o cliente ouro: negócio que JÁ fatura bem (nota alta, muitas avaliações) mas perde clientes por causa de um site fraco. Não se cria demanda — conserta-se onde o dinheiro está escapando.

## Fluxo — busca pelo CRM, avaliação via navegador

A busca dos negócios é a ferramenta **`buscar_negocios`** do MCP `prospector-crm`: ela chama a Places API do Google, aplica os Filtros 1 e 2 sozinha e devolve os candidatos já ranqueados. Não depende de IDE nem de plugin — funciona em qualquer agente de terminal. O navegador entra só na etapa de avaliar o site e caçar o e-mail.

1. **Buscar os negócios:** chame `buscar_negocios(nicho, cidade)`. Para buscar fora do país padrão, passe `pais` com o código ISO de 2 letras (`US`, `PT`, `ES`...) — sem isso vale `prospeccao.pais` do config (padrão `BR`). A ferramenta ajusta idioma, região e a preposição da consulta sozinha. Os filtros abaixo já vêm aplicados no retorno, e cada descartado vem com o motivo registrado:
   - **Filtro 1 — potencial financeiro**: nota ≥ 4.7 E ≥ 40 avaliações. Reprovou → próximo.
   - **Filtro 2 — TEM site próprio**: precisa de site preenchido e que NÃO seja Instagram/Facebook/linktree/diretório de terceiros. Sem site ou só rede social → descartado com o motivo.
   - Leads que já estão no CRM são descartados automaticamente — não reavalie.
   > **Fallback do navegador.** Se `buscar_negocios` devolver `erro: sem_chave_maps` (nenhuma chave da Places API configurada) ou `places_indisponivel`, siga o campo `instrucao` do retorno: abra `https://www.google.com/maps` pelo MCP de navegador, busque `[nicho] em [cidade]` e leia nota, nº de avaliações e site de cada perfil na tela, aplicando os mesmos Filtros 1 e 2 à mão. Avise o usuário que a chave (`maps.apiKey` no `prospector-config.json`, ou a variável `PROSPECTOR_MAPS_KEY`) deixa a busca mais rápida e confiável.
   > **Sem agente nenhum**, a mesma busca roda no terminal: `python3 prospector-mcp.py --pasta "<pasta>" --buscar "nutricionistas em São Paulo" --salvar`.
2. **Avaliar o site + achar o e-mail (navegador):** para cada candidato devolvido por `buscar_negocios`, abra o site pelo MCP de navegador e:
   - **Filtro 3 — site ruim**: avalie pelos critérios abaixo. Site bom → descartar. Site ativo porém ruim → candidato.
   - Procure o e-mail público (obrigatório — ver abaixo) e o WhatsApp.
3. Parar ao atingir a meta de leads qualificados (config, padrão 10) ou após avaliar 25 estabelecimentos.
4. Pular estabelecimentos que já estão no CRM (o `buscar_negocios` já faz isso; no fallback do navegador, confira com `listar_leads`).

## Critérios de site ruim (guardar o motivo específico)

Qualifica como lead se o site (ativo) tiver 2 ou mais destes problemas:

- Layout datado (aparência de template de 10+ anos, fontes de sistema, imagens esticadas/pixeladas)
- Sem CTA claro de agendamento/contato (nenhum botão de WhatsApp ou agenda visível na primeira dobra)
- Domínio gratuito ou hospedado em plataforma alheia (Google Sites, Wix grátis, subdomínio de terceiros com marca da plataforma)
- Não responsivo (quebra no mobile)
- Conteúdo desorganizado: serviços escondidos, sem hierarquia, texto corrido sem seções
- Sem prova social (nenhuma avaliação/depoimento, apesar da nota alta no Google)

O motivo anotado deve ser objetivo e verificável — ele será citado na proposta. Ex.: "domínio redireciona para Google Sites gratuito, template básico, sem CTA de agendamento".

## Coleta por lead

Nome, nota, nº de avaliações, telefone, WhatsApp, e-mail, URL do site, motivo.

**WHATSAPP: capture SEMPRE, separado do telefone.** Fontes, na ordem: botão/link de WhatsApp no site do lead (procure `wa.me/`, `api.whatsapp.com` ou ícone de WhatsApp — extraia o número do link); telefone celular do perfil do Maps (números com 9º dígito são celular no Brasil — assuma WhatsApp). Registre no formato internacional `55 + DDD + número` (ex.: `5511999990000`), pronto pra `wa.me`. O WhatsApp alimenta os botões do dashboard e o plano B de abordagem quando o e-mail não responde.

**E-MAIL É OBRIGATÓRIO.** A proposta vai por e-mail — lead sem e-mail público não fecha o ciclo. Procure nesta ordem: site (rodapé e página de contato), links `mailto:`, home do site da clínica onde atende, busca no Google por "[nome] + email/contato". Se NÃO encontrar e-mail: **descarte o lead, registre na lista de descartados (com o contato que existir, ex. WhatsApp/Instagram) e continue buscando o próximo** até bater a meta. Atenção: "site" que aponta para diretório de terceiros (localtreino, acheioprofissional etc.) não conta como site próprio — descarta pelo Filtro 2.

## Saída — CRM + leads.md local

Destino obrigatório: **o CRM** — grave cada lead qualificado com `salvar_lead` (MCP `prospector-crm`) e rode `regenerar_dashboard` no fim. O banco é a fonte da verdade; nunca deixe lead só no chat.

Se o agente tiver conector de Google Drive/Sheets, ofereça também uma planilha (`create_file` com CSV em `textContent` e `contentMimeType: text/csv` — vira Sheets sozinho), título `Leads Prospector — [nicho] [cidade]`, com qualificados e descartados ranqueados. É um extra: sem conector, siga em frente sem tratar como erro.

Cópia de trabalho local `leads.md` (mesmas colunas), útil para revisão rápida a olho:

```markdown
| # | Nome | Nota | Aval. | E-mail | Telefone | Site atual | Motivo | Status | URL nova |
```

Status possíveis: `novo`, `redesenhado`, `publicado`, `proposta`, `respondeu`, `fechado`, `descartado`. Quando um status mudar, use `atualizar_status` e regenere o painel com `regenerar_dashboard` (skill `dashboard-leads`). Nunca sobrescrever leads antigos — apenas acrescentar e atualizar.

## Prospecção fora do Brasil

A busca funciona em qualquer país (`pais: "US"`, `"PT"`, `"ES"`...), mas três coisas do fluxo são brasileiras e precisam de ajuste consciente — avise o usuário antes de prospectar fora:

- **WhatsApp**: a regra do "9º dígito = celular" e o prefixo `55` só valem no Brasil. Nos EUA, Canadá e boa parte da Europa o WhatsApp é pouco usado em negócios — capture o telefone como veio do Maps, não invente formato internacional, e trate o **e-mail como canal único**.
- **Idioma**: a proposta (`proposta-gmail`) e a página redesenhada (`redesign-premium`) devem sair no idioma do lead, não em português. Diga isso explicitamente ao gerar.
- **Contrato**: o template de `contrato-servico` é um instrumento brasileiro (CPF/CNPJ, foro de comarca, português). **Não serve para cliente estrangeiro** — nesse caso, avise o usuário e não gere o documento sem que ele providencie um modelo do país dele.

Os filtros numéricos também merecem revisão: 40 avaliações é pouco em mercados grandes dos EUA, onde negócios estabelecidos passam de 500. Suba `avaliacoes_minimas` para calibrar.

## Boas práticas

- Trabalhar por região dá vantagem: menos concorrência na oferta e conhecimento local.
- Enquanto o navegador trabalha, não interromper o fluxo com perguntas — só reportar a tabela final.
- No fallback do navegador, se o Google Maps pedir login/captcha, pausar e avisar o usuário — é o sinal de que vale configurar a chave da Places API.
