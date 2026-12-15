#!/bin/bash
# Prospector de Sites — publica a fila por FTP (Mac). Hostinger, HostGator ou qualquer host com public_html.
# Manual: duplo clique. Automatico (launchd): chamado com --auto (log em publicador-log.txt, sem pause).
cd "$(dirname "$0")"
AUTO=0; [ "$1" = "--auto" ] && AUTO=1
log(){ if [ $AUTO -eq 1 ]; then echo "[$(date '+%d/%m %H:%M:%S')] $1" >> publicador-log.txt; else echo "$1"; fi; }
fim(){ [ $AUTO -eq 0 ] && read -p "Pressione Enter para fechar..."; exit $1; }
[ -f fila-publicacao.txt ] || { [ $AUTO -eq 0 ] && log "Nada na fila — peca a publicacao ao agente primeiro."; fim 0; }
CFG=prospector-config.json
[ -f $CFG ] || { log "ERRO: prospector-config.json nao encontrado."; fim 1; }
# Le hospedagem.ftp; se faltar, cai no bloco antigo hostgator.
cred(){ python3 -c "
import json,sys
d=json.load(open('$CFG'))
b=(d.get('hospedagem') or {}).get('ftp') or {}
print(b.get(sys.argv[1]) or (d.get('hostgator') or {}).get(sys.argv[1],''))" "$1"; }
U=$(cred usuario); P=$(cred senha); SRV=$(cred servidor)
[ -n "$U" ] && [ -n "$P" ] && [ -n "$SRV" ] || { log "ERRO: preencha a conexao de hospedagem no dashboard (Configuracoes), incluindo a senha."; fim 1; }
OK=0; FALHA=0
while IFS='|' read -r LOCAL REMOTO; do
  LOCAL=$(echo "$LOCAL" | xargs); REMOTO=$(echo "$REMOTO" | xargs)
  [ -z "$LOCAL" ] && continue
  if [ ! -f "$LOCAL" ]; then log "PULOU (nao existe): $LOCAL"; FALHA=$((FALHA+1)); continue; fi
  log "Subindo $LOCAL -> $REMOTO ..."
  if curl -sS --connect-timeout 20 -T "$LOCAL" "ftp://$SRV/$REMOTO" --user "$U:$P" --ftp-create-dirs; then
    log "  OK"; OK=$((OK+1))
  else
    log "  FALHOU"; FALHA=$((FALHA+1))
  fi
done < fila-publicacao.txt
log "Concluido: $OK enviados, $FALHA falhas."
if [ $FALHA -eq 0 ] && [ $OK -gt 0 ]; then
  mv fila-publicacao.txt "fila-publicada-$(date '+%Y%m%d-%H%M').txt"
  log "Fila concluida. Avise o agente ('publiquei') para verificar as URLs."
fi
fim 0
