---
name: contrato-servico
description: Esta skill deve ser usada ao gerar contratos de prestação de serviço para clientes fechados — criação/redesign de site, publicação e manutenção — em português (clientes no Brasil) ou inglês (EUA, Reino Unido e Europa). Acione quando o usuário disser "contrato", "gerar contrato", "formalizar", "cliente fechou", "enviar contrato", "contract" ou pedir o contrato (skill contrato-servico).
---

# Contrato de prestação de serviço

Gerar a minuta do serviço fechado (redesign + publicação, com manutenção opcional), pronta pra virar PDF e ir por e-mail.

## 1. Escolha do idioma — decida ANTES de coletar dados

| Cliente | Template | `IDIOMA` no `dados.json` |
|---|---|---|
| Brasil | `references/contrato-template.html` | `"pt"` (padrão) |
| EUA, Reino Unido, Europa, outros | `references/contract-template-en.html` | `"en"` |

Determine pelo país do lead (`cidade` no banco, ou `prospeccao.pais` do config). Na dúvida, **pergunte** — não deduza pelo idioma da conversa: o usuário fala português mesmo quando o cliente é americano.

**Nunca use o template português para cliente estrangeiro.** Ele é um instrumento brasileiro (CPF/CNPJ, foro de comarca) e não descreve nada que valha nos EUA ou na Europa.

## 2. Fonte dos dados (nesta ordem)

1. **Banco (`prospector.db`)**: nome do cliente, cidade, valor fechado, URL publicada.
2. **Config (`prospector-config.json`)**: dados do PRESTADOR — nome, documento, endereço, cidade (campo `contratante`; se não existir, colete UMA vez e salve).
3. **Usuário** (ele pergunta ao cliente): documento e endereço do cliente, forma de pagamento, prazo, manutenção mensal (sim/não + valor).

### O que o contrato em inglês pede a mais

Colete com o usuário, sem chutar:

- **Forma jurídica do cliente** (`CLIENT_ENTITY_LABEL`): "a Texas limited liability company", "a company registered in England and Wales", "an individual"… e o rótulo do documento (`EIN`, `VAT No.`, `Company No.`). Se nada se aplicar, deixe os dois vazios.
  **Nunca peça SSN de pessoa física americana** — é dado sensível e desnecessário aqui.
- **Moeda** (`CURRENCY` + `CURRENCY_SYMBOL`): USD/`$`, EUR/`€`, GBP/`£`.
- **Lei e foro** (`GOVERNING_LAW`, `VENUE`): decisão comercial, não sua. Pergunte ao usuário se prefere a lei do país dele ou a do cliente — prestador brasileiro atendendo americano costuma aceitar a lei do estado do cliente para facilitar o fechamento. Registre o que ele escolher.
- **`TAX_NOTE`**: vazio nos EUA; na UE/Reino Unido, a nota de VAT do rodapé do template.
- **`DATA_PROTECTION`**: `true` para cliente na UE ou Reino Unido (cláusula de GDPR), `false` para EUA.

## 3. Geração

- Substitua todos os `{{PLACEHOLDERS}}` do template escolhido; confira que nenhum sobrou (busque por `{{`).
- No template em inglês as cláusulas se numeram sozinhas por CSS — ao remover a de manutenção ou a de GDPR, **não renumere nada à mão**. No template português, siga as instruções de `N_*` do comentário no fim do arquivo.
- Salve em `sites/[slug]/contrato-[slug].html` (ou `contract-[slug].html`). PDF: abrir no navegador → Ctrl+P → Salvar como PDF.

## 4. DOCX travado (o arquivo que vai pro cliente)

`references/gerar-docx.py` (requer `python-docx`) gera o .docx somente-leitura com regiões editáveis nos pontos do cliente — documento e endereço quando vierem como `(preencher)`/`(fill in)`, data e assinatura, destacados em amarelo.

```sh
python3 gerar-docx.py dados.json contrato-[slug].docx
```

`dados.json` usa as mesmas chaves do template escolhido, mais:

- **pt**: `"MANUTENCAO": true/false`, `"VALOR_MANUTENCAO"`.
- **en**: `"IDIOMA": "en"`, `"MAINTENANCE": true/false`, `"MAINTENANCE_AMOUNT"`, `"DATA_PROTECTION": true/false`.

Limitação honesta (avise o usuário uma vez): a proteção do Word é dissuasória — guia o preenchimento, mas não impede quem quiser desativá-la. Para validade forte, assinatura eletrônica (gov.br, Autentique, DocuSign).

## 5. E-mail de envio (rascunho)

**No idioma do cliente.** Assunto pt: `Contrato de prestação de serviço — nova página [Nome]`; en: `Service agreement — new website for [Name]`. Corpo: agradecer a confiança, resumir em 2 linhas o combinado (escopo + valor + prazo), pedir que leia a minuta e responda com um "de acordo" / "approved", e fechar com a assinatura do config. Instrua o usuário a ANEXAR o PDF antes de enviar.

## 6. Limites

- **SEMPRE mantenha o aviso do rodapé.** No contrato em inglês ele diz o que precisa dizer: não é aconselhamento jurídico, e o direito contratual muda por país e, nos EUA, por estado — revisão por advogado na jurisdição do cliente antes de assinar.
- Não prometa validade jurídica nem substitua assinatura formal.
- Nunca invente cláusula financeira: tudo vem do banco ou do usuário.
- Contrato internacional tem arestas que este template não resolve (retenção de imposto na fonte, tratado de bitributação, meio de pagamento e câmbio, cobrança fora do país). Se o usuário for fechar valores altos com cliente estrangeiro, diga isso em uma frase e siga — a decisão é dele.
