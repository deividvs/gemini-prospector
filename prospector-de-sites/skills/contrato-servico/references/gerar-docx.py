#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera o contrato .docx TRAVADO (somente leitura, com regiões editáveis para o cliente).
Uso: python3 gerar-docx.py dados.json saida.docx

dados.json aceita DOIS idiomas, pela chave "IDIOMA":
  "pt" (padrão) — chaves do contrato-template.html (NOME_CLIENTE, VALOR, ...)
                  + "MANUTENCAO": true/false e "VALOR_MANUTENCAO".
  "en"          — chaves do contract-template-en.html (CLIENT_NAME, AMOUNT, ...)
                  + "MAINTENANCE": true/false, "MAINTENANCE_AMOUNT", "DATA_PROTECTION": true/false.

Campos que o CLIENTE preenche (regiões editáveis, destacadas em amarelo): documento e endereço do
cliente quando vierem vazios ou como "(preencher)"/"(fill in)", a data e a assinatura dele."""
import json, sys
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

d = json.load(open(sys.argv[1], encoding='utf-8'))
PID = [100]

def par(doc, texto='', bold=False, center=False, size=11, antes=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(antes)
    p.paragraph_format.space_after = Pt(6)
    if center: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if texto:
        r = p.add_run(texto); r.bold = bold; r.font.size = Pt(size); r.font.name = 'Georgia'
    return p

def run(p, texto, bold=False, size=11):
    r = p.add_run(texto); r.bold = bold; r.font.size = Pt(size); r.font.name = 'Georgia'
    return r

def editavel(p, texto):
    """Insere um trecho que o cliente PODE editar (permStart/permEnd, grupo everyone)."""
    PID[0] += 1; pid = str(PID[0])
    ps = OxmlElement('w:permStart'); ps.set(qn('w:id'), pid); ps.set(qn('w:edGrp'), 'everyone')
    p._p.append(ps)
    r = run(p, texto); r.font.highlight_color = 7  # amarelo: mostra onde preencher
    pe = OxmlElement('w:permEnd'); pe.set(qn('w:id'), pid)
    p._p.append(pe)

def campo(p, valor, rotulo):
    """Valor ausente ou '(preencher)'/'(fill in)' vira região editável; senão, texto normal."""
    v = (valor or '').lower()
    if not v or 'preencher' in v or 'fill in' in v:
        editavel(p, ' [' + rotulo + ': preencher aqui] ')
    else:
        run(p, valor)

def montar_pt(doc, d):

    par(doc, 'CONTRATO DE PRESTAÇÃO DE SERVIÇOS', bold=True, center=True, size=13)
    par(doc, 'CRIAÇÃO E PUBLICAÇÃO DE PÁGINA NA INTERNET', bold=True, center=True, size=11)

    p = par(doc); run(p, 'CONTRATANTE: ', bold=True); run(p, d['NOME_CLIENTE'] + ', ' + d['CPF_CNPJ_CLIENTE_LABEL'] + ' nº ')
    campo(p, d.get('CPF_CNPJ_CLIENTE'), 'CPF/CNPJ'); run(p, ', com endereço em ')
    campo(p, d.get('ENDERECO_CLIENTE'), 'endereço'); run(p, ', ' + d['CIDADE_UF_CLIENTE'] + '.')

    p = par(doc); run(p, 'CONTRATADO(A): ', bold=True)
    run(p, '%s, %s nº %s, com endereço em %s, %s.' % (d['NOME_PRESTADOR'], d['CPF_CNPJ_PRESTADOR_LABEL'], d['CPF_CNPJ_PRESTADOR'], d['ENDERECO_PRESTADOR'], d['CIDADE_UF_PRESTADOR']))

    par(doc, 'As partes acima identificadas celebram o presente contrato de prestação de serviços, que se regerá pelas cláusulas seguintes.')

    def clausula(n, titulo, texto):
        par(doc, 'Cláusula %sª — %s' % (n, titulo), bold=True, antes=12)
        par(doc, texto)

    clausula(1, 'Do objeto', 'O presente contrato tem por objeto a criação de nova versão da página na internet do CONTRATANTE (%s), incluindo: redesign completo do layout com manutenção da identidade visual (logotipo, cores e imagens fornecidas), redação aprimorada do conteúdo existente, adaptação para dispositivos móveis e publicação da página no endereço %s.' % (d['URL_SITE_ANTIGO'], d['URL_PUBLICADA']))
    clausula(2, 'Do valor e forma de pagamento', 'Pelos serviços descritos na Cláusula 1ª, o CONTRATANTE pagará ao CONTRATADO(A) o valor total de R$ %s (%s), na seguinte forma: %s.' % (d['VALOR'], d['VALOR_EXTENSO'], d['FORMA_PAGAMENTO']))
    clausula(3, 'Do prazo de entrega', 'A página em sua versão final será entregue e publicada em até %s a contar da assinatura deste contrato e do fornecimento, pelo CONTRATANTE, dos materiais e aprovações necessários. Está incluída %s rodada(s) de ajustes de texto e imagens após a entrega.' % (d['PRAZO_ENTREGA'], d['RODADAS_AJUSTES']))
    n = 4
    if d.get('MANUTENCAO'):
        clausula(4, 'Da manutenção mensal', 'O CONTRATANTE contrata ainda o serviço de manutenção mensal da página (hospedagem, pequenas atualizações de texto/imagens e suporte), pelo valor de R$ %s mensais, com vigência a partir da publicação e renovação automática mensal.' % d['VALOR_MANUTENCAO'])
        n = 5
    clausula(n, 'Do conteúdo e responsabilidades', 'O CONTRATANTE declara ser titular ou possuir autorização de uso de todos os textos, imagens, logotipo e informações fornecidos, responsabilizando-se pela veracidade das informações profissionais divulgadas. O CONTRATADO(A) compromete-se a não inserir na página informações não fornecidas ou não aprovadas pelo CONTRATANTE.')
    clausula(n+1, 'Da hospedagem e domínio', d['TEXTO_HOSPEDAGEM'])
    clausula(n+2, 'Da rescisão', 'Este contrato poderá ser rescindido por qualquer das partes mediante comunicação por escrito. Em caso de rescisão pelo CONTRATANTE após o início dos trabalhos, será devido o valor proporcional aos serviços já executados. Serviços de manutenção mensal, quando contratados, podem ser cancelados por qualquer parte com aviso prévio de 30 (trinta) dias.')
    clausula(n+3, 'Do foro', 'Fica eleito o foro da comarca de %s para dirimir quaisquer controvérsias oriundas deste contrato.' % d['CIDADE_FORO'])

    p = par(doc, antes=18); run(p, d['CIDADE_ASSINATURA'] + ', ')
    editavel(p, ' [data] '); run(p, '.')

    par(doc, '', antes=24)
    p = par(doc, antes=18); run(p, '__________________________________________'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = par(doc, antes=0); run(p, d['NOME_CLIENTE'] + ' — Contratante  ', bold=True); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    editavel(p, ' [assine aqui] ')
    p = par(doc, antes=18); run(p, '__________________________________________'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = par(doc, antes=0, center=True); run(p, d['NOME_PRESTADOR'] + ' — Contratado(a)', bold=True)

    par(doc, 'Este documento é uma minuta base gerada automaticamente. Recomenda-se a revisão por profissional jurídico antes da assinatura. Gerado pelo plugin Prospector de Sites.', size=8, antes=20)


def montar_en(doc, d):
    cur = d.get('CURRENCY_SYMBOL', '$')
    par(doc, 'WEBSITE DESIGN AND PUBLISHING AGREEMENT', bold=True, center=True, size=13)
    par(doc, 'This Agreement is entered into on %s by and between:' % d['EFFECTIVE_DATE'])

    p = par(doc); run(p, 'CLIENT: ', bold=True)
    run(p, '%s, %s, %s ' % (d['CLIENT_NAME'], d['CLIENT_ENTITY_LABEL'], d.get('CLIENT_TAX_ID_LABEL', '')))
    campo(p, d.get('CLIENT_TAX_ID'), 'tax ID'); run(p, ', with its principal address at ')
    campo(p, d.get('CLIENT_ADDRESS'), 'address'); run(p, ', ' + d['CLIENT_CITY_REGION'] + '.')

    p = par(doc); run(p, 'SERVICE PROVIDER: ', bold=True)
    run(p, '%s, %s, %s %s, with its principal address at %s, %s.'
        % (d['PROVIDER_NAME'], d['PROVIDER_ENTITY_LABEL'], d.get('PROVIDER_TAX_ID_LABEL', ''),
           d.get('PROVIDER_TAX_ID', ''), d['PROVIDER_ADDRESS'], d['PROVIDER_CITY_REGION']))

    par(doc, 'The parties agree as follows.')

    n = [0]
    def clause(titulo, texto):
        n[0] += 1
        par(doc, '%d. %s' % (n[0], titulo), bold=True, antes=12)
        par(doc, texto)

    clause('Scope of Services',
           'The Service Provider will design and publish a new version of the Client\'s website '
           '(currently at %s), including: a complete redesign of the layout while preserving the '
           'Client\'s visual identity (logo, colors and supplied imagery), improved copywriting of the '
           'existing content, responsive adaptation for mobile devices, and publication of the finished '
           'page at %s. Work not described in this clause is outside the scope of this Agreement and '
           'requires a separate written agreement.' % (d['OLD_URL'], d['PUBLISHED_URL']))

    clause('Fees and Payment',
           'In consideration of the services described above, the Client will pay the Service Provider a '
           'total fee of %s%s (%s %s), payable as follows: %s. %s Invoices are due within %s days of '
           'receipt. Amounts not paid when due may accrue interest at %s, or the maximum rate permitted '
           'by applicable law, whichever is lower.'
           % (cur, d['AMOUNT'], d['AMOUNT_WORDS'], d.get('CURRENCY', ''), d['PAYMENT_TERMS'],
              d.get('TAX_NOTE', ''), d.get('PAYMENT_DUE_DAYS', '14'), d.get('LATE_FEE', '1.5% per month')))

    clause('Timeline and Revisions',
           'The final version of the page will be delivered and published within %s from the later of '
           '(a) the date this Agreement is signed and (b) the date the Client supplies all materials and '
           'approvals reasonably required. This fee includes %s round(s) of revisions to text and images '
           'following delivery. Additional revisions may be quoted separately.'
           % (d['DELIVERY_TIME'], d.get('REVISION_ROUNDS', 'one (1)')))

    if d.get('MAINTENANCE'):
        clause('Monthly Maintenance',
               'The Client additionally engages the Service Provider for monthly maintenance of the page '
               '(hosting, minor text and image updates, and support) for %s%s per month, beginning on '
               'publication and renewing automatically each month until cancelled under the Term and '
               'Termination clause.' % (cur, d['MAINTENANCE_AMOUNT']))

    clause('Client Content and Responsibilities',
           'The Client represents and warrants that it owns, or holds valid licenses to use, all text, '
           'images, logos and information it supplies, and is responsible for the accuracy of any '
           'professional or promotional claims published. The Service Provider will not publish content '
           'that has not been supplied or approved by the Client. The Client will indemnify the Service '
           'Provider against third-party claims arising from content the Client supplied.')

    clause('Intellectual Property',
           'Upon receipt of payment in full, the Service Provider assigns to the Client all right, title '
           'and interest in the final deliverables produced under this Agreement. The Service Provider '
           'retains ownership of its pre-existing tools, frameworks, code libraries and know-how, and '
           'grants the Client a perpetual, non-exclusive license to use those elements solely as '
           'incorporated in the deliverables. Third-party assets (fonts, stock imagery, plugins) remain '
           'subject to their own licenses, which the Service Provider will identify to the Client.')

    clause('Hosting and Domain', d['HOSTING_TEXT'])

    clause('Independent Contractor',
           'The Service Provider performs this work as an independent contractor, not as an employee, '
           'partner, agent or joint venturer of the Client. The Service Provider is solely responsible '
           'for its own taxes, insurance and business expenses, and controls the manner and means by '
           'which the services are performed. Nothing in this Agreement creates an employment '
           'relationship between the parties.')

    clause('Warranties and Limitation of Liability',
           'The Service Provider warrants that the services will be performed in a professional and '
           'workmanlike manner. Except as expressly stated, the deliverables are provided without further '
           'warranties of any kind, whether express or implied, including implied warranties of '
           'merchantability or fitness for a particular purpose. Neither party will be liable for '
           'indirect, incidental, special, consequential or punitive damages, including lost profits. The '
           'Service Provider\'s total aggregate liability under this Agreement will not exceed %s. '
           'Nothing in this clause limits liability that cannot be limited under applicable law, '
           'including liability for fraud, willful misconduct, or death or personal injury caused by '
           'negligence.' % d.get('LIABILITY_CAP', 'the total fees paid by the Client under this Agreement'))

    if d.get('DATA_PROTECTION'):
        clause('Data Protection',
               'Where the published page collects personal data of individuals in the European Economic '
               'Area or the United Kingdom, the Client acts as data controller and the Service Provider '
               'as data processor. The Service Provider will process personal data only on the Client\'s '
               'documented instructions, apply appropriate technical and organizational security '
               'measures, impose equivalent obligations on any sub-processor it engages, assist the '
               'Client with data-subject requests to the extent reasonably practicable, and delete or '
               'return personal data on termination. Each party will comply with the EU General Data '
               'Protection Regulation (2016/679) and, where applicable, the UK GDPR and Data Protection '
               'Act 2018. If the arrangement requires a full Data Processing Agreement, the parties will '
               'execute one separately.')

    clause('Term and Termination',
           'Either party may terminate this Agreement on written notice. If the Client terminates after '
           'work has begun, the Client will pay for services performed through the termination date, on a '
           'pro-rata basis. Monthly maintenance services, where contracted, may be cancelled by either '
           'party on thirty (30) days\' written notice. Clauses concerning intellectual property, '
           'confidentiality, limitation of liability and governing law survive termination.')

    clause('Governing Law and Venue',
           'This Agreement is governed by the laws of %s, without regard to its conflict-of-laws rules. '
           'The parties submit to the exclusive jurisdiction of %s for any dispute arising out of or '
           'relating to this Agreement. This Agreement constitutes the entire agreement between the '
           'parties on its subject matter and supersedes all prior discussions; it may be amended only in '
           'writing signed by both parties. It may be executed in counterparts, including by electronic '
           'signature.' % (d['GOVERNING_LAW'], d['VENUE']))

    p = par(doc, antes=18); run(p, 'Signed at %s, on ' % d['SIGNATURE_CITY'])
    editavel(p, ' [date] '); run(p, '.')

    par(doc, '', antes=24)
    p = par(doc, antes=18); run(p, '__________________________________________'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = par(doc, antes=0); run(p, d['CLIENT_NAME'] + ' — Client  ', bold=True); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    editavel(p, ' [sign here] ')
    p = par(doc, antes=18); run(p, '__________________________________________'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = par(doc, antes=0, center=True); run(p, d['PROVIDER_NAME'] + ' — Service Provider', bold=True)

    par(doc, 'This document is an automatically generated draft and is not legal advice. Contract law '
             'differs by country and, in the United States, by state — have a qualified attorney in the '
             "client's jurisdiction review this document before signing. Generated by the Prospector de "
             'Sites plugin.', size=8, antes=20)


doc = Document()
for sec in doc.sections:
    sec.top_margin = sec.bottom_margin = Cm(2.2)
    sec.left_margin = sec.right_margin = Cm(2.2)

if (d.get('IDIOMA') or 'pt').lower().startswith('en'):
    montar_en(doc, d)
else:
    montar_pt(doc, d)

# PROTEÇÃO: somente leitura, exceto as regiões permitidas acima
dp = OxmlElement('w:documentProtection')
dp.set(qn('w:edit'), 'readOnly'); dp.set(qn('w:enforcement'), '1')
doc.settings.element.append(dp)

doc.save(sys.argv[2])
print('docx gerado:', sys.argv[2])
