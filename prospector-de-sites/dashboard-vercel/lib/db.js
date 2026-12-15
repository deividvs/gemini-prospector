// Banco do CRM: Supabase CENTRAL, schema "crm", usuário crm_app (só enxerga esse schema).
import postgres from 'postgres';
export const sql = postgres(process.env.CRM_DB_URL, {
  ssl: 'require', prepare: false, max: 1, idle_timeout: 20, connect_timeout: 10 });
// Campos que o painel edita (mesmos do painel local).
export const CAMPOS = ['nome','nicho','cidade','nota','avaliacoes','email','telefone','whatsapp',
  'siteAntigo','motivo','status','urlNova','dataProposta','valor','obs',
  'contratoStatus','contratoEm','manutencao','pago','docCliente','endCliente'];
// Campos extras que a prospecção pode mandar.
export const EXTRAS = ['bairro','endereco','place_id','maps_url','origem'];
export const json = (obj, status = 200) => Response.json(obj, { status, headers: { 'Cache-Control': 'no-store' } });
export const erro = (e) => {
  console.error(e);
  if (e && e.code === '23505') return json({ erro: 'já existe um lead com esse place_id' }, 409);
  return json({ erro: 'falha no banco' }, 500);
};
