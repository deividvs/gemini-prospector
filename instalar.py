#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prospector de Sites — instalador agnóstico de agente.

Instala o núcleo (CRM MCP + skills + painel) num lugar só e conecta ele a
qualquer CLI de agente que estiver na máquina: Claude Code, Codex, Gemini CLI,
Cursor. Para os que não têm formato próprio de skill, gera um AGENTS.md na
pasta de trabalho — a convenção que praticamente todo agente de terminal lê.

Uso:
    python3 instalar.py                          # instala com os padrões
    python3 instalar.py --pasta ~/Clientes        # escolhe a pasta de trabalho
    python3 instalar.py --dry-run                 # mostra o que faria, sem tocar em nada
    python3 instalar.py --agentes claude,codex    # só nesses agentes
    python3 instalar.py --desinstalar             # remove o que foi instalado

Só usa a biblioteca padrão. Python 3.8+.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NUCLEO = RAIZ / 'prospector-de-sites'
HOME = Path.home()
CASA_PADRAO = HOME / '.prospector'
PASTA_PADRAO = HOME / 'Desktop' / 'Clientes'
MCP_PIN = 'mcp>=1.9,<2'  # 1.x: o servidor usa mcp.server.fastmcp, removido no 2.0

SKILLS = [
    ('prospector-setup', 'configurar prospector, setup, meus dados'),
    ('prospeccao-maps', 'prospectar, buscar clientes, achar leads, clientes com site ruim'),
    ('redesign-premium', 'redesenhar, refazer o site, nova versão da página'),
    ('proposta-gmail', 'mandar proposta, escrever o e-mail, abordar o lead'),
    ('deploy-hospedagem', 'publicar na Hostinger/HostGator, subir por FTP, cPanel/hPanel'),
    ('deploy-vercel', 'publicar na Vercel'),
    ('deploy-cloudflare', 'publicar na Cloudflare Pages'),
    ('dashboard-leads', 'painel, dashboard, kanban, financeiro'),
    ('contrato-servico', 'contrato, fechar cliente, gerar o documento'),
]


# ------------------------------------------------------------------ utilidades

class Log:
    def __init__(self, dry):
        self.dry = dry
        self.feitos = []
        self.avisos = []

    def passo(self, msg):
        print(('  [dry-run] ' if self.dry else '  ') + msg)
        self.feitos.append(msg)

    def aviso(self, msg):
        print('  ! ' + msg)
        self.avisos.append(msg)

    def titulo(self, msg):
        print('\n' + msg)


def escrever(caminho: Path, conteudo: str, log: Log, modo=None):
    """Escreve um arquivo, guardando .bak do original quando havia conteúdo."""
    if log.dry:
        log.passo('escreveria %s' % caminho)
        return
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if caminho.exists() and caminho.stat().st_size:
        shutil.copy2(caminho, caminho.with_suffix(caminho.suffix + '.bak'))
    caminho.write_text(conteudo, encoding='utf-8')
    if modo:
        caminho.chmod(modo)
    log.passo('escrito %s' % caminho)


def ler_json(caminho: Path):
    try:
        txt = caminho.read_text(encoding='utf-8').strip()
        return json.loads(txt) if txt else {}
    except (OSError, ValueError):
        return {}


# ------------------------------------------------------------------ 1. núcleo

def instalar_nucleo(casa: Path, log: Log):
    """Copia prospector-de-sites/ para a casa canônica (~/.prospector)."""
    log.titulo('1. Núcleo')
    if log.dry:
        log.passo('copiaria %s -> %s' % (NUCLEO, casa / 'prospector-de-sites'))
        return casa / 'prospector-de-sites'
    destino = casa / 'prospector-de-sites'
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(NUCLEO, destino, ignore=shutil.ignore_patterns('.venv', '__pycache__', '.DS_Store'))
    log.passo('núcleo em %s' % destino)
    return destino


# ------------------------------------------------------------------ 2. python

def achar_python(log: Log):
    """Um Python 3.10+ para o venv do servidor MCP (o pacote mcp exige 3.10)."""
    if shutil.which('uv'):
        return ('uv', shutil.which('uv'))
    for nome in ('python3.13', 'python3.12', 'python3.11', 'python3.10'):
        exe = shutil.which(nome)
        if exe:
            return ('venv', exe)
    if sys.version_info >= (3, 10):
        return ('venv', sys.executable)
    return (None, None)


def preparar_venv(casa: Path, log: Log):
    """Cria o venv do MCP e instala o pacote mcp na faixa 1.x."""
    log.titulo('2. Ambiente Python do servidor MCP')
    venv = casa / '.venv'
    py = venv / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')

    if py.exists():
        log.passo('venv já existe em %s' % venv)
        return py

    modo, exe = achar_python(log)
    if not modo:
        log.aviso('Nenhum Python 3.10+ encontrado — o pacote mcp exige 3.10. '
                  'Instale um (brew install python@3.12, ou uv) e rode o instalador de novo. '
                  'O modo terminal (--buscar) e o painel funcionam mesmo sem isso.')
        return None

    if log.dry:
        log.passo('criaria venv em %s com %s e instalaria %s' % (venv, exe, MCP_PIN))
        return py

    try:
        if modo == 'uv':
            subprocess.run([exe, 'venv', '--python', '3.12', str(venv)], check=True,
                           capture_output=True, text=True)
            subprocess.run([exe, 'pip', 'install', '--python', str(py), MCP_PIN], check=True,
                           capture_output=True, text=True)
        else:
            subprocess.run([exe, '-m', 'venv', str(venv)], check=True, capture_output=True, text=True)
            subprocess.run([str(py), '-m', 'pip', 'install', '-q', '--upgrade', 'pip'], check=True,
                           capture_output=True, text=True)
            subprocess.run([str(py), '-m', 'pip', 'install', '-q', MCP_PIN], check=True,
                           capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        log.aviso('Falha ao montar o venv: %s' % (e.stderr or e.stdout or e)[:400])
        return None

    log.passo('venv pronto (%s, %s)' % (venv, MCP_PIN))
    return py


# ------------------------------------------------------------------ 3. pasta de trabalho

def preparar_pasta(pasta: Path, nucleo: Path, log: Log):
    """Pasta de trabalho: banco, config, painel e o iniciador do painel."""
    log.titulo('3. Pasta de trabalho — %s' % pasta)
    if not log.dry:
        pasta.mkdir(parents=True, exist_ok=True)

    # painel
    for nome in ('dashboard-server.py', 'dashboard-template.html'):
        origem = nucleo / 'dashboard' / nome
        if origem.exists() and not log.dry:
            shutil.copy2(origem, pasta / nome)
    log.passo('painel copiado (dashboard-server.py + template)')

    iniciador = pasta / 'iniciar-dashboard.sh'
    escrever(iniciador, '#!/bin/sh\ncd "$(dirname "$0")" || exit 1\n'
                        'exec python3 dashboard-server.py\n', log, modo=0o755)

    # config pessoal (nunca sobrescrever uma existente — tem senha dentro)
    cfg = pasta / 'prospector-config.json'
    if cfg.exists():
        log.passo('prospector-config.json já existe — preservado')
    else:
        modelo = {
            'assinatura': {'nome': '', 'apresentacao': '', 'whatsapp': ''},
            'prospeccao': {'nichos': ['nutricionistas', 'psicologos', 'advogados', 'psiquiatras'],
                           'cidade': '', 'pais': 'BR', 'leadsPorBusca': 10},
            'envio': {'modo': 'rascunho'},
            'maps': {'apiKey': ''},
            'hospedagem': {
                'destino': '',  # vercel | cloudflare | hostinger | hostgator
                'ftp': {'provedor': '', 'usuario': '', 'dominio': '', 'servidor': '',
                        'senha': '', 'pastaBase': 'clientes'},
            },
        }
        escrever(cfg, json.dumps(modelo, ensure_ascii=False, indent=2) + '\n', log, modo=0o600)

    # banco + dashboard.html
    if not log.dry:
        import sqlite3
        con = sqlite3.connect(pasta / 'prospector.db')
        con.execute('''CREATE TABLE IF NOT EXISTS leads(
            slug TEXT PRIMARY KEY, nome TEXT, nicho TEXT, cidade TEXT, nota REAL,
            avaliacoes INTEGER, email TEXT, telefone TEXT, whatsapp TEXT, siteAntigo TEXT,
            motivo TEXT, status TEXT DEFAULT 'novo', urlNova TEXT, dataProposta TEXT,
            valor REAL, obs TEXT, contratoStatus TEXT DEFAULT 'pendente', contratoEm TEXT,
            manutencao REAL, pago INTEGER DEFAULT 0, docCliente TEXT, endCliente TEXT,
            atualizado TEXT)''')
        con.commit()
        con.close()
    log.passo('banco prospector.db pronto')
    return pasta


# ------------------------------------------------------------------ 4. skills

def texto_agents(nucleo: Path, pasta: Path):
    """AGENTS.md — a camada universal: qualquer agente que leia AGENTS.md acha as skills."""
    linhas = [
        '# Prospector de Sites',
        '',
        'Prospecção de clientes com site fraco → redesign → publicação → proposta → contrato.',
        'Pasta de trabalho: `%s` (banco `prospector.db`, painel `dashboard.html`,' % pasta,
        'config `prospector-config.json`).',
        '',
        '## Como usar estas skills',
        '',
        'Cada skill é um arquivo Markdown com o procedimento completo. **Leia o SKILL.md inteiro',
        'antes de agir** quando a conversa bater com um dos gatilhos abaixo — não trabalhe de memória.',
        '',
        '| Skill | Acione quando o usuário disser | Arquivo |',
        '|---|---|---|',
    ]
    for nome, gatilhos in SKILLS:
        arq = nucleo / 'skills' / nome / 'SKILL.md'
        if arq.exists():
            linhas.append('| `%s` | %s | `%s` |' % (nome, gatilhos, arq))
    linhas += [
        '',
        '## Ferramentas',
        '',
        '- **CRM (MCP `prospector-crm`)** — `buscar_negocios`, `listar_leads`, `salvar_lead`,',
        '  `atualizar_status`, `registrar_fechamento`, `followups_pendentes`, `registrar_followup`,',
        '  `resumo_financeiro`, `regenerar_dashboard`. É a fonte da verdade dos leads; nunca',
        '  mantenha estado só no chat.',
        '- **Navegador (MCP `playwright`)** — avaliar o site do lead e caçar e-mail/WhatsApp.',
        '  Também é o plano B da busca, quando não há chave da Places API.',
        '- **Terminal, sem agente** — a busca também roda sozinha:',
        '  ```sh',
        '  python3 %s \\' % (nucleo / 'prospector-mcp.py'),
        '      --pasta "%s" --buscar "nutricionistas em São Paulo" --salvar' % pasta,
        '  ```',
        '',
        '## Regras que valem para todas as skills',
        '',
        '- Senha de cPanel/hospedagem vive só no `prospector-config.json` local (modo 600).',
        '  Nunca peça nem repita senha no chat.',
        '- Lead sem e-mail público não fecha o ciclo: descarte e siga para o próximo.',
        '- Status do funil: `novo` → `redesenhado` → `publicado` → `proposta` → `respondeu` →',
        '  `fechado`/`descartado`. Nunca marque `fechado` sem o usuário confirmar valor.',
        '- Ao terminar qualquer sequência de mudanças, chame `regenerar_dashboard`.',
        '',
    ]
    return '\n'.join(linhas)


def instalar_skills(nucleo: Path, pasta: Path, agentes, log: Log):
    log.titulo('4. Skills')

    # camada universal
    escrever(pasta / 'AGENTS.md', texto_agents(nucleo, pasta), log)

    # Claude Code tem formato nativo de skill: link simbólico, sem duplicar arquivo
    if 'claude' in agentes:
        destino = HOME / '.claude' / 'skills'
        for nome, _ in SKILLS:
            origem = nucleo / 'skills' / nome
            if not origem.exists():
                continue
            alvo = destino / nome
            if log.dry:
                log.passo('linkaria %s -> %s' % (alvo, origem))
                continue
            destino.mkdir(parents=True, exist_ok=True)
            if alvo.is_symlink() or alvo.exists():
                if alvo.is_symlink():
                    alvo.unlink()
                else:
                    shutil.rmtree(alvo)
            alvo.symlink_to(origem, target_is_directory=True)
        log.passo('%d skills linkadas em ~/.claude/skills/' % len(SKILLS))

    # Gemini CLI lê GEMINI.md; Codex/Cursor/demais leem AGENTS.md
    if 'gemini' in agentes:
        gemini_md = pasta / 'GEMINI.md'
        if log.dry:
            log.passo('apontaria GEMINI.md para AGENTS.md')
        elif not gemini_md.exists():
            escrever(gemini_md, '@AGENTS.md\n', log)


# ------------------------------------------------------------------ 5. MCP por agente

def blocos_mcp(py_mcp, script, pasta):
    """Definição dos servidores, no formato JSON que quase todo agente usa."""
    return {
        'prospector-crm': {
            'command': str(py_mcp),
            'args': [str(script), '--pasta', str(pasta)],
        },
        'playwright': {
            'command': 'npx',
            'args': ['-y', '@playwright/mcp@latest'],
        },
    }


def mcp_claude(servidores, log: Log):
    """Claude Code: usa o próprio CLI, que sabe onde fica a config dele."""
    exe = shutil.which('claude')
    if not exe:
        return
    try:
        atual = subprocess.run([exe, 'mcp', 'list'], capture_output=True, text=True, timeout=60).stdout
    except (subprocess.SubprocessError, OSError):
        atual = ''
    for nome, cfg in servidores.items():
        if re.search(r'^\s*%s\b' % re.escape(nome), atual, re.M):
            log.passo('claude: %s já registrado' % nome)
            continue
        cmd = [exe, 'mcp', 'add', '--scope', 'user', nome, '--', cfg['command']] + cfg['args']
        if log.dry:
            log.passo('claude: rodaria `%s`' % ' '.join(cmd))
            continue
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            log.aviso('claude: falha ao registrar %s — %s' % (nome, (r.stderr or r.stdout).strip()[:200]))
        else:
            log.passo('claude: %s registrado (escopo user)' % nome)


def mcp_codex(servidores, log: Log):
    """Codex CLI: ~/.codex/config.toml, tabelas [mcp_servers.<nome>]."""
    cfg = HOME / '.codex' / 'config.toml'
    if not cfg.parent.exists():
        return
    texto = cfg.read_text(encoding='utf-8') if cfg.exists() else ''
    novo = texto
    for nome, s in servidores.items():
        if '[mcp_servers.%s]' % nome in texto or '[mcp_servers."%s"]' % nome in texto:
            log.passo('codex: %s já registrado' % nome)
            continue
        args = ', '.join(json.dumps(a) for a in s['args'])
        novo += ('\n[mcp_servers.%s]\ncommand = %s\nargs = [%s]\n'
                 % (nome, json.dumps(s['command']), args))
    if novo != texto:
        escrever(cfg, novo, log)
        log.passo('codex: servidores adicionados em %s' % cfg)


def mcp_json_generico(caminho: Path, servidores, log: Log, rotulo):
    """Gemini CLI, Cursor e o .mcp.json de projeto: merge no campo mcpServers."""
    dados = ler_json(caminho)
    servers = dados.setdefault('mcpServers', {})
    mudou = False
    for nome, s in servidores.items():
        if nome in servers:
            log.passo('%s: %s já registrado' % (rotulo, nome))
            continue
        servers[nome] = s
        mudou = True
    if mudou:
        escrever(caminho, json.dumps(dados, ensure_ascii=False, indent=2) + '\n', log)
        log.passo('%s: servidores adicionados' % rotulo)


def conectar_agentes(servidores, pasta: Path, agentes, log: Log):
    log.titulo('5. Conexão com os agentes')
    if 'claude' in agentes:
        mcp_claude(servidores, log)
    if 'codex' in agentes:
        mcp_codex(servidores, log)
    if 'gemini' in agentes:
        mcp_json_generico(HOME / '.gemini' / 'settings.json', servidores, log, 'gemini')
    if 'cursor' in agentes:
        mcp_json_generico(HOME / '.cursor' / 'mcp.json', servidores, log, 'cursor')
    # fallback universal: qualquer agente que leia .mcp.json do projeto
    mcp_json_generico(pasta / '.mcp.json', servidores, log, 'projeto')


def detectar_agentes():
    achados = []
    for nome, exe, dir_ in (('claude', 'claude', '.claude'),
                            ('codex', 'codex', '.codex'),
                            ('gemini', 'gemini', '.gemini'),
                            ('cursor', 'cursor-agent', '.cursor')):
        if shutil.which(exe) or (HOME / dir_).exists():
            achados.append(nome)
    return achados


# ------------------------------------------------------------------ desinstalar

def desinstalar(casa: Path, log: Log):
    log.titulo('Removendo')
    for nome, _ in SKILLS:
        alvo = HOME / '.claude' / 'skills' / nome
        if alvo.is_symlink():
            if not log.dry:
                alvo.unlink()
            log.passo('link removido: %s' % alvo)
    if casa.exists():
        if not log.dry:
            shutil.rmtree(casa)
        log.passo('removido %s' % casa)
    log.aviso('As entradas de MCP nas configs dos agentes NÃO foram removidas — tire à mão '
              '(`claude mcp remove prospector-crm`, bloco [mcp_servers.prospector-crm] do '
              '~/.codex/config.toml, etc.). A pasta de trabalho e o banco foram preservados.')


# ------------------------------------------------------------------ main

def main():
    p = argparse.ArgumentParser(description='Instalador agnóstico do Prospector de Sites')
    p.add_argument('--pasta', default=str(PASTA_PADRAO), help='Pasta de trabalho (leads, banco, painel)')
    p.add_argument('--casa', default=str(CASA_PADRAO), help='Onde instalar o núcleo')
    p.add_argument('--agentes', help='Lista separada por vírgula: claude,codex,gemini,cursor')
    p.add_argument('--dry-run', action='store_true', help='Mostra o que faria, sem alterar nada')
    p.add_argument('--desinstalar', action='store_true')
    a = p.parse_args()

    log = Log(a.dry_run)
    casa = Path(a.casa).expanduser().resolve()
    pasta = Path(a.pasta).expanduser().resolve()

    if a.desinstalar:
        desinstalar(casa, log)
        return 0

    agentes = ([x.strip() for x in a.agentes.split(',') if x.strip()]
               if a.agentes else detectar_agentes())

    print('Prospector de Sites — instalação')
    print('  núcleo:  %s' % casa)
    print('  trabalho: %s' % pasta)
    print('  agentes: %s' % (', '.join(agentes) or 'nenhum detectado (só AGENTS.md + modo terminal)'))

    nucleo = instalar_nucleo(casa, log)
    py_mcp = preparar_venv(casa, log)
    preparar_pasta(pasta, nucleo, log)
    instalar_skills(nucleo, pasta, agentes, log)

    if py_mcp:
        servidores = blocos_mcp(py_mcp, nucleo / 'prospector-mcp.py', pasta)
        conectar_agentes(servidores, pasta, agentes, log)
    else:
        log.aviso('Sem venv, o MCP do CRM não foi registrado em agente nenhum.')

    print('\nPronto.')
    if log.avisos:
        print('\nAtenção:')
        for x in log.avisos:
            print('  - %s' % x)
    print('\nPróximos passos:')
    print('  1. Preencha %s (assinatura, cidade, maps.apiKey, hospedagem).' % (pasta / 'prospector-config.json'))
    print('  2. Reinicie o CLI do agente para ele carregar o MCP.')
    print('  3. Abra a pasta %s no agente e diga "configurar o prospector".' % pasta)
    print('  4. Painel: sh %s → http://localhost:8765' % (pasta / 'iniciar-dashboard.sh'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
