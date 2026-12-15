import { sql, json, erro } from '../lib/db.js';
// Na nuvem a senha da hospedagem NUNCA é guardada: o campo "senha" é ignorado.
const soTexto = o => Object.fromEntries(Object.entries(o || {}).filter(([k, v]) => typeof v === 'string' && k !== 'senha'));
const ler = async chave => ((await sql`select valor from crm.config where chave = ${chave}`)[0] || {}).valor || {};
const gravar = (chave, valor) => sql`insert into crm.config (chave, valor, atualizado) values (${chave}, ${sql.json(valor)}, now())
  on conflict (chave) do update set valor = excluded.valor, atualizado = now()`;
export async function GET() {
  try {
    return json({ contratante: await ler('contratante'), hostgator: { ...(await ler('hostgator')), senhaDefinida: false } });
  } catch (e) { return erro(e); }
}
export async function PUT(request) {
  const c = await request.json().catch(() => ({}));
  try {
    if ('contratante' in c || 'hostgator' in c) {
      if (c.contratante) await gravar('contratante', { ...(await ler('contratante')), ...soTexto(c.contratante) });
      if (c.hostgator) await gravar('hostgator', { ...(await ler('hostgator')), ...soTexto(c.hostgator) });
    } else await gravar('contratante', { ...(await ler('contratante')), ...soTexto(c) });
    return json({ ok: true });
  } catch (e) { return erro(e); }
}
